#!/usr/bin/env python3
"""facefield – deformation fields for the face shape sliders.

A slider has one field file assets/face/<Area>_<Kind>.json (the slider list and its order: assets/face/order.json):

  {"area": "Nose", "kind": "Width", "note": "what it does, one line",
   "pos": [anchor, ...], "neg": [anchor, ...]}
  anchor = {"center": [x, y, z], "radius": r | [rx, ry, rz], "mirror": true,
            "move": [x, y, z], "scale": [sx, sy, sz], "rotate": {"axis": [x, y, z], "deg": d}, "bone": "Mouth"}

"pos" is the shape at slider +1, "neg" at -1. move/scale/rotate are optional (at least one). All measures are centimetres
in the head space of the reference head: the space of the bone `head` in the reference pose, +X up, +Y front, +Z the
character's right side. An anchor acts inside its (ellipsoid) radius with a smooth falloff, 1 at the centre and 0 at the
rim; `bone` (optional) scales the anchor per vertex by its skin weight on that bone, "!<bone>" by 1 minus it (Lips_Open:
upper and lower lip touch at the same positions, only the jaw bone `Mouth` tells them apart); `mirror` (default true) adds the same anchor mirrored at the head's middle plane (z -> -z), centre anchors set it
false. On another head the anchors are scaled with the head's measures (HeadFrame.scale) and centred on its middle plane.

Head family (full effect): head, Eye_L, Eye_R, Mouth, HeadTarget; the neck (neck_01) fades out towards its bone. Eye_L and
Eye_R are the lid bones: for the eye sliders vertices weighted to them get only the share 1 - w(Eye_L) - w(Eye_R) of the
morph, the rest follows the lid bones, which the animation moves by lid_move().
"""
import json, math, os

FACE_VERSION = 2             # raise when a published field changes (older chips then count as stale: --add-face rebuilds them)
MORPH_PREFIX = "AUIFace_"
HEAD_FAMILY = ("head", "Eye_L", "Eye_R", "Mouth", "HeadTarget")
NECK = "neck_01"
LID_BONES = ("Eye_L", "Eye_R")
LID_DEG = 40.0               # the game's blink angle (assets/gen/rag_detail.LID_DEG, same value): limit of a field's lid_close
MIN_DELTA = 0.001            # cm; smaller moves count as none
MAX_DELTA = 2.5              # cm; a field moving a vertex further is an error
SEAM_GAP = 0.02              # cm; how far touching lip vertices may part for a slider that does not open the mouth
REF_HEIGHT = 21.269          # cm, head height of the reference head (a converted body measured 2026-12-10)
REF_WIDTH = 16.827           # cm, head width at eye height of the reference head (a converted body measured 2026-12-10)

NOTHING = 0.05               # cm; a field whose largest move stays below this does nothing
LIP_RADIUS = 4.0             # cm around the lip point (HeadFrame.lip) where touching vertices are checked
LIP_TOUCH = 0.05             # cm; vertices closer than this count as touching (upper and lower lip)

H = os.path.dirname(os.path.abspath(__file__))
_DEV = os.path.normpath(os.path.join(H, "..", "assets", "face"))
FACE_DIR = _DEV if os.path.isdir(_DEV) else os.path.join(H, "face")     # repo: assets/face, single-file app: face/
_BUNDLED = not os.path.isdir(_DEV)    # face files next to this module (face/), maybe inside a zip (.pyz)


class FieldError(Exception):
    pass


def _read(path, face_dir=None):
    """Bytes of a face asset. Inside the single-file app (.pyz) through the zip loader with the archive-relative name:
    zipimport only strips the archive prefix when the path starts with the archive path exactly as Python got it, which
    fails for a pyz started as `python ../x.pyz` (or with `..\\`, another drive-letter case on Windows)."""
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except OSError:
        ld = globals().get("__loader__")
        get = getattr(ld, "get_data", None)
        if face_dir is not None or not _BUNDLED or get is None:
            raise
        prefix = getattr(ld, "prefix", "") or ""
        rel = os.path.join(prefix, "face", os.path.basename(path))
        try:
            return get(rel)
        except OSError:
            return get(path)


def load_order(face_dir=None):
    """Slider entries {"area", "kind", "lids", "open", "since"} (since: first face morph version that has it, default 1) in slider order (face_dir: another folder than FACE_DIR)."""
    d = json.loads(_read(os.path.join(face_dir or FACE_DIR, "order.json"), face_dir))
    return [{"area": a["area"], "kind": k["kind"], "lids": bool(k.get("lids", False)), "open": bool(k.get("open", False)),
             "since": int(k.get("since", 1))}
            for a in d["areas"] for k in a["kinds"]]


def morph_names(entry):
    base = "%s%s_%s" % (MORPH_PREFIX, entry["area"], entry["kind"])
    return base + "_Pos", base + "_Neg"


def field_path(entry, face_dir=None):
    return os.path.join(face_dir or FACE_DIR, "%s_%s.json" % (entry["area"], entry["kind"]))


def load_field(entry, face_dir=None):
    """The field dict of a slider, None when it has no file yet."""
    try:
        raw = _read(field_path(entry, face_dir), face_dir)
    except (OSError, KeyError):
        return None
    d = json.loads(raw)
    for side in ("pos", "neg"):
        for a in d.get(side, []):
            if not any(k in a for k in ("move", "scale", "rotate")) or "center" not in a or "radius" not in a:
                raise FieldError("%s: %s anchor needs center, radius and move, scale or rotate" % (field_path(entry, face_dir), side))
            r = a["radius"]
            if not all(isinstance(x, (int, float)) and x > 0 for x in (r if isinstance(r, list) else [r])):
                raise FieldError("%s: %s anchor radius must be above 0: %r" % (field_path(entry, face_dir), side, r))
    lc = d.get("lid_close")
    if lc is not None:
        ok = isinstance(lc, dict) and set(lc) <= {"pos", "neg"} and all(
            isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x) <= LID_DEG for x in lc.values())
        if not ok:
            raise FieldError("%s: lid_close must be {\"pos\": deg, \"neg\": deg} with |deg| <= %g: %r" % (
                field_path(entry, face_dir), LID_DEG, lc))
    return d


# ---------------------------------------------------------------------------------------------------------------- math

def _inv3(m):
    a, b, c = m[0]; d, e, f = m[1]; g, h, i = m[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-12:
        raise FieldError("head bone transform is singular")
    return [[(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det],
            [(f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det],
            [(d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det]]


def _mv(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
            m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
            m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2])


def _rotate(v, axis, ang):
    """Rodrigues: v turned by `ang` radians about `axis` (right hand)."""
    l = math.sqrt(sum(x * x for x in axis))
    if l == 0.0:
        return list(v)
    k = [x / l for x in axis]; c, s = math.cos(ang), math.sin(ang)
    kxv = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
    kv = k[0] * v[0] + k[1] * v[1] + k[2] * v[2]
    return [v[i] * c + kxv[i] * s + k[i] * kv * (1.0 - c) for i in range(3)]


def _bone_index(mesh, name):
    low = name.lower()
    return next((i for i, b in enumerate(mesh.bones) if b.lower() == low), -1)


# ------------------------------------------------------------------------------------------------------------ head frame

class HeadFrame:
    """Head space of a mesh: transform to/from component space, head measures and the bones of the head in head space."""

    def __init__(self, rot, origin, bones):
        self.rot = rot                       # 3x3, head -> component
        self.origin = tuple(origin)          # head bone in component space
        self._inv = _inv3(rot)
        self.bones = bones                   # name -> head-space position (head family and neck present in the mesh)
        self.height = self.width = self.mid_z = 0.0
        self.scale = (1.0, 1.0, 1.0)
        self.lip = None                      # head space: where the lips meet in the middle (None: no Mouth bone)
        self._cache = {}

    def to_head(self, p):
        return _mv(self._inv, (p[0] - self.origin[0], p[1] - self.origin[1], p[2] - self.origin[2]))

    def to_comp_vec(self, v):
        return _mv(self.rot, v)

    def head_positions(self, lod):
        """All vertex positions of `lod` in head space (cached per LOD object)."""
        k = id(lod)
        if k not in self._cache:
            self._cache[k] = (lod, [self.to_head(p) for p in lod.positions])
        return self._cache[k][1]

    @classmethod
    def from_mesh(cls, mesh, lod_index=0):
        import skelmesh_read as sr
        hi = _bone_index(mesh, "head")
        if hi < 0:
            raise FieldError("mesh has no bone 'head'")
        tr = sr.bone_component_transforms(mesh)
        rot, origin = tr[hi]
        f = cls([list(r) for r in rot], origin, {})
        for name in HEAD_FAMILY + (NECK,):
            i = _bone_index(mesh, name)
            if i >= 0:
                f.bones[name] = f.to_head(tr[i][1])
        if "Eye_L" not in f.bones:
            raise FieldError("mesh has no bone 'Eye_L'")
        lod = mesh.lods[lod_index]
        fam = _family(mesh)
        hp = f.head_positions(lod)
        pts = [hp[i] for i, w in enumerate(lod.weights) if sum(w.get(b, 0.0) for b in fam) >= 0.5]
        if not pts:
            raise FieldError("no vertex belongs to the head")
        xs = [p[0] for p in pts]; zs = [p[2] for p in pts]
        f.height = max(xs) - min(xs)
        f.mid_z = (min(zs) + max(zs)) / 2.0
        ex = f.bones["Eye_L"][0]
        band = [p[2] for p in pts if abs(p[0] - ex) < 1.0]
        if not band:
            raise FieldError("no head vertex at eye height")
        f.width = max(band) - min(band)
        sh, sw = f.height / REF_HEIGHT, f.width / REF_WIDTH
        f.scale = (sh, (sh + sw) / 2.0, sw)
        f.lip = _lip_point(mesh, lod, f, hp)
        return f


def _lip_point(mesh, lod, f, hp):
    """Where the lips meet on the middle plane: of the vertices in front of the Mouth bone that the Mouth bone (the jaw)
    carries at least half, the ones within 1 cm of the front-most (the lower lip, not the teeth or gums behind it), and of
    these the highest (the top of the lower lip). The Mouth bone itself sits deep inside the head (about 9 cm behind the
    lips on the reference head), so it cannot be the centre of the lip check. Falls back to the bone."""
    mb = f.bones.get("Mouth")
    if mb is None:
        return None
    mi = _bone_index(mesh, "Mouth")
    pts = [hp[v] for v, w in enumerate(lod.weights)
           if w.get(mi, 0.0) >= 0.5 and abs(hp[v][2] - f.mid_z) < 0.5 and hp[v][1] > mb[1]]
    if not pts:
        return mb
    front = max(p[1] for p in pts)
    return tuple(max((p for p in pts if p[1] > front - 1.0), key=lambda p: p[0]))


def _family(mesh):
    return [i for i in (_bone_index(mesh, n) for n in HEAD_FAMILY) if i >= 0]


# ------------------------------------------------------------------------------------------------------------------ mask

def mask(mesh, lod, frame, lids):
    """Share of the morph per vertex (0..1): head family full, the neck fading out from the head bone down to its own
    bone; lids=True leaves the lid bones' share to the lid bones."""
    fam = _family(mesh)
    ni = _bone_index(mesh, NECK)
    lid = [i for i in (_bone_index(mesh, n) for n in LID_BONES) if i >= 0] if lids else []
    xn = frame.bones.get(NECK, (0.0,))[0]
    hp = frame.head_positions(lod)
    out = []
    for v, w in enumerate(lod.weights):
        m = sum(w.get(b, 0.0) for b in fam)
        wn = w.get(ni, 0.0) if ni >= 0 else 0.0
        if wn > 0.0 and xn < 0.0:
            m += wn * min(1.0, max(0.0, (hp[v][0] - xn) / (0.0 - xn)))
        if lid:
            m *= 1.0 - sum(w.get(b, 0.0) for b in lid)
        out.append(min(1.0, max(0.0, m)))
    return out


# ------------------------------------------------------------------------------------------------------------ evaluation

def _falloff(t):                      # 1 at the centre, 0 at and beyond the radius, smooth (smoothstep)
    if t >= 1.0: return 0.0
    return 1.0 - t * t * (3.0 - 2.0 * t)


def _place(a, f, mirrored):
    """Centre and radii of an anchor on this head (scaled, centred on the middle plane, mirrored if asked)."""
    sx, sy, sz = f.scale
    c = list(a["center"]); r = a["radius"] if isinstance(a["radius"], list) else [a["radius"]] * 3
    c = [c[0] * sx, c[1] * sy, c[2] * sz]; r = [r[0] * sx, r[1] * sy, r[2] * sz]
    c[2] += f.mid_z
    if mirrored: c[2] = 2 * f.mid_z - c[2]
    return c, r


def _weight(a, f, p, mirrored):
    c, r = _place(a, f, mirrored)
    q = [p[i] - c[i] for i in range(3)]
    return _falloff(math.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3)))), q


def _one(a, f, p, mirrored):
    sx, sy, sz = f.scale
    w, q = _weight(a, f, p, mirrored)
    if w == 0.0: return (0.0, 0.0, 0.0)
    d = [0.0, 0.0, 0.0]
    if "move" in a:
        m = [a["move"][0] * sx, a["move"][1] * sy, a["move"][2] * sz]
        if mirrored: m[2] = -m[2]
        d = [d[i] + m[i] for i in range(3)]
    if "scale" in a:
        d = [d[i] + q[i] * (a["scale"][i] - 1.0) for i in range(3)]
    if "rotate" in a:
        ax = list(a["rotate"]["axis"]); deg = a["rotate"]["deg"]
        if mirrored: ax = [-ax[0], -ax[1], ax[2]]          # an axial vector under the reflection z -> -z
        rq = _rotate(q, ax, math.radians(deg))
        d = [d[i] + rq[i] - q[i] for i in range(3)]
    return tuple(w * x for x in d)


def _sides(a):
    return (False, True) if a.get("mirror", True) else (False,)


def _share(a, share, n):
    """Per-point factor of a "bone" anchor (None: the anchor has none)."""
    b = a.get("bone")
    if b is None:
        return None
    if share is None:
        raise FieldError("anchor with bone %r needs skin weights" % b)
    ws = share(b.lstrip("!"))
    if len(ws) != n:
        raise FieldError("bone %r: %d weights for %d points" % (b, len(ws), n))
    return [1.0 - w for w in ws] if b.startswith("!") else list(ws)


def evaluate(anchors, f, points, share=None):
    """Displacement (head space, cm) of each head-space point under the anchors, without the mask.
    share(bone name) -> skin weight of every point on that bone; needed only by anchors with "bone".
    Same sum as _one() over every anchor side; the placement is worked out once per anchor side and a point outside
    an anchor's box is skipped (its weight is 0 there), which keeps fields with many anchors fast on dense heads."""
    placed = []
    for a in anchors:
        for mir in _sides(a):
            c, r = _place(a, f, mir)
            placed.append((a, mir, c[0] - r[0], c[0] + r[0], c[1] - r[1], c[1] + r[1], c[2] - r[2], c[2] + r[2]))
    fac = {id(a): _share(a, share, len(points)) for a in anchors}
    out = []
    for k, p in enumerate(points):
        x, y, z = p[0], p[1], p[2]
        s = [0.0, 0.0, 0.0]
        for a, mir, x0, x1, y0, y1, z0, z1 in placed:
            if x <= x0 or x >= x1 or y <= y0 or y >= y1 or z <= z0 or z >= z1:
                continue
            d = _one(a, f, p, mir)
            m = fac[id(a)]
            if m is not None:
                d = (d[0] * m[k], d[1] * m[k], d[2] * m[k])
            s[0] += d[0]; s[1] += d[1]; s[2] += d[2]
        out.append(tuple(s))
    return out


def lid_move(anchors, f, pivot_head, side, close=0.0):
    """What the lid bone of `side` ('L' -> Eye_L, 'R' -> Eye_R) does under the anchors: move (head space, cm), grow
    (scale - 1) and roll (degrees about +Y), close (degrees about the lid's closing axis, + closes; the same for both
    sides, the caller passes field.get("lid_close", {}).get("pos" | "neg", 0.0)). pivot_head overrides the bone position from the frame when given."""
    p = tuple(pivot_head) if pivot_head is not None else f.bones["Eye_" + side.upper()]
    move = evaluate(anchors, f, [p])[0]
    grow = roll = 0.0
    for a in anchors:
        for mir in _sides(a):
            w, _ = _weight(a, f, p, mir)
            if w == 0.0:
                continue
            if "scale" in a:
                grow += w * (sum(a["scale"]) / 3.0 - 1.0)
            if "rotate" in a:
                ay = a["rotate"]["axis"][1]
                roll += w * a["rotate"]["deg"] * (-ay if mir else ay)
    return {"move": move, "grow": grow, "roll": roll, "close": float(close)}


# ------------------------------------------------------------------------------------------------------------ self-check

def _len(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def check(lod, frame, deltas_head, mask, open_kind):
    """Problems of one morph side (empty list = fine). deltas_head: vertex -> displacement (head space, cm), missing = 0."""
    errs = []
    zero = (0.0, 0.0, 0.0)
    top = max((_len(d) for d in deltas_head.values()), default=0.0)
    if top < NOTHING:
        errs.append("nothing moves")
    if top > MAX_DELTA:
        errs.append("max %.2f cm" % top)
    out = sum(1 for v, d in deltas_head.items() if mask[v] <= 0.0 and _len(d) > MIN_DELTA)
    if out:
        errs.append("outside head/neck: %d vertices" % out)
    hp = frame.head_positions(lod)
    groups = {}
    for v in deltas_head:
        groups.setdefault(tuple(lod.positions[v]), None)
    split = 0
    if groups:
        members = {}
        for v, p in enumerate(lod.positions):
            t = tuple(p)
            if t in groups:
                members.setdefault(t, []).append(v)
        for vs in members.values():
            if len(vs) < 2:
                continue
            d0 = deltas_head.get(vs[0], zero)
            if any(math.dist(d0, deltas_head.get(v, zero)) > MIN_DELTA for v in vs[1:]):
                split += len(vs)
    if split:
        errs.append("seam split: %d vertices" % split)
    mouth = frame.lip
    if not open_kind and mouth is not None and deltas_head:
        near = [v for v, p in enumerate(hp) if math.dist(p, mouth) < LIP_RADIUS]
        cell = {}
        for v in near:
            p = hp[v]
            cell.setdefault((int(math.floor(p[0] / LIP_TOUCH)), int(math.floor(p[1] / LIP_TOUCH)),
                             int(math.floor(p[2] / LIP_TOUCH))), []).append(v)
        worst = 0.0
        for (cx, cy, cz), vs in cell.items():
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for j in cell.get((cx + dx, cy + dy, cz + dz), ()):
                            for i in vs:
                                if i >= j:
                                    continue
                                d0 = math.dist(hp[i], hp[j])
                                if d0 == 0.0 or d0 >= LIP_TOUCH:
                                    continue                         # identical positions: see "seam split"
                                di, dj = deltas_head.get(i, zero), deltas_head.get(j, zero)
                                d1 = math.dist([hp[i][k] + di[k] for k in range(3)], [hp[j][k] + dj[k] for k in range(3)])
                                worst = max(worst, abs(d1 - d0))
        if worst > SEAM_GAP:
            errs.append("lip seam opens %.3f cm" % worst)
    return errs
