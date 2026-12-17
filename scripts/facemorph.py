#!/usr/bin/env python3
"""facemorph – the face shape morphs of a body mesh and its table Face_Morphs.

build(pkg, field_dir) evaluates every slider field (facefield, assets/face/<Area>_<Kind>.json, order from order.json) on
every LOD of the cooked mesh in `pkg` and appends two morph targets per slider, AUIFace_<Area>_<Kind>_Pos and _Neg
(morphwrite). A slider without a field file yet is left out ("skipped"). Every morph side runs the self-check
(facefield.check). "nothing moves" (on every LOD) is a warning: that morph is left out (SetMorphTarget on a missing name
does nothing in game) and listed in "no_effect". Any other message (on any LOD) fails that morph side alone: it is left out
the same way, its messages stay in "checks", it is listed in "failed" and it gets no lid row (Apply Face Shape On skips a
morph without a row, so its lids do not move either). The chip is "ok" as long as at least one morph is written; with none
written because of failures (or because nothing moves anywhere) it is "failed" and nothing is written. The report:

  {"version": FACE_VERSION, "morphs": n, "sliders": n, "lods": n, "skipped": [Area_Kind], "checks": {morph: [error msg]},
   "no_effect": [morph], "failed": [morph],
   "lid_rows": {morph: {LidMoveL, LidMoveR, LidGrowL, LidGrowR, LidRollL, LidRollR, LidCloseL, LidCloseR}}, "status": "ok"|"failed"|"skipped",
   "reason": str}

The table Face_Morphs (row struct S_FaceMorph of AltUI.pak) carries the version in row "Default" and, per morph of an eye
slider, what the lid bones Eye_L / Eye_R do (move in head space cm, grow = scale - 1, roll in degrees about head +Y, close = degrees about the lid's closing axis, + closes): the
morph leaves the vertices on the lid bones to them (facefield.mask).
"""
import hashlib, math, struct
import facefield as ff
import morphwrite as mw
import skelmesh_read as sr

FACE_VERSION = ff.FACE_VERSION
MORPH_PREFIX = ff.MORPH_PREFIX
STRUCT_PATH = "/Game/Mod/AltUI/S_FaceMorph"
TABLE_NAME = "Face_Morphs"
ROW_DEFAULT = "Default"
MEMBERS = [("Version", "int"), ("LidMoveL", "vector"), ("LidMoveR", "vector"), ("LidGrowL", "float"), ("LidGrowR", "float"),
           ("LidRollL", "float"), ("LidRollR", "float"), ("LidCloseL", "float"), ("LidCloseR", "float")]   # append only: member_internal indices
NOTHING_MSG = "nothing moves"   # facefield.check's message for a side that stays below facefield.NOTHING
NORMAL_EPS = 1e-4            # a delta that neither moves (MIN_DELTA) nor turns the normal by more than this is not written


def member_internal(i, name):
    """Internal name of member i of S_FaceMorph (bpdsl.struct: <Name>_<2+2i>_<MD5(path/name)>)."""
    return "%s_%d_%s" % (name, 2 + 2 * i, hashlib.md5((STRUCT_PATH + "/" + name).encode()).hexdigest().upper())


def report(**kw):
    r = {"version": FACE_VERSION, "morphs": 0, "sliders": 0, "lods": 0, "skipped": [], "checks": {}, "no_effect": [], "failed": [], "lid_rows": {},
         "status": "ok", "reason": ""}
    r.update(kw); return r


def _len(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _section_of(lod):
    out = {}
    for si, s in enumerate(lod.sections):
        for v in range(s.base_vertex, s.base_vertex + s.num_vertices):
            out[v] = si
    return out


def _side(mesh, lod, frame, anchors, msk, groups, sec_of):
    """(MorphLod, head-space deltas) of one morph side on one LOD."""
    hp = frame.head_positions(lod)
    boxes = []                               # every anchor acts only inside its ellipsoid: test its bounding box first
    for a in anchors:
        for mir in ff._sides(a):
            c, r = ff._place(a, frame, mir)
            boxes.append([(c[i] - abs(r[i]), c[i] + abs(r[i])) for i in range(3)])
    live = [v for v, m in enumerate(msk) if m > 0.0
            and any(b[0][0] <= hp[v][0] <= b[0][1] and b[1][0] <= hp[v][1] <= b[1][1] and b[2][0] <= hp[v][2] <= b[2][1] for b in boxes)]
    bidx = {}

    def share(verts):
        def get(name):
            if name not in bidx:
                bidx[name] = ff._bone_index(mesh, name)
            bi = bidx[name]
            return [lod.weights[v].get(bi, 0.0) if bi >= 0 else 0.0 for v in verts]
        return get
    dh = {}
    for v, d in zip(live, ff.evaluate(anchors, frame, [hp[v] for v in live], share(live))):
        d = (d[0] * msk[v], d[1] * msk[v], d[2] * msk[v])
        if _len(d) >= ff.MIN_DELTA:
            dh[v] = d
    for key in {tuple(lod.positions[v]) for v in dh}:   # whole seam groups: normal_deltas needs every duplicate of a moved position,
        grp = groups[key]                               # and all of them get the delta of the group's max-mask vertex (no torn seam)
        rep = max(grp, key=lambda u: (msk[u], -u))
        d = dh.get(rep)
        if d is None:
            e = ff.evaluate(anchors, frame, [hp[rep]], share([rep]))[0]
            d = (e[0] * msk[rep], e[1] * msk[rep], e[2] * msk[rep])
        for u in grp:
            dh[u] = d
    dc = {v: frame.to_comp_vec(d) for v, d in dh.items()}
    dn = mw.normal_deltas(lod, dc) if dc else {}
    zero = (0.0, 0.0, 0.0)
    deltas = []
    for v in sorted(set(dc) | set(dn)):
        p, n = dc.get(v, zero), dn.get(v, zero)
        if _len(p) < ff.MIN_DELTA and _len(n) < NORMAL_EPS:
            continue
        deltas.append((v, tuple(p), tuple(n)))
    secs = sorted({sec_of[v] for v, _, _ in deltas if v in sec_of})
    return mw.MorphLod(deltas, len(deltas), secs), dh


def build(pkg, field_dir=None):
    """Append the face shape morphs to the mesh in `pkg` (see module doc). pkg stays untouched unless status is "ok"."""
    try:
        mesh = sr.read_mesh(pkg)
    except sr.MeshFormatError as e:
        return report(status="skipped", reason="mesh not readable: %s" % e)
    have = [n for n in mw.read_morphs(pkg) if n.startswith(MORPH_PREFIX)]
    if have:
        return report(status="skipped", reason="already has face morphs", lods=len(mesh.lods))
    try:
        frame = ff.HeadFrame.from_mesh(mesh)
        order = ff.load_order(field_dir)
    except (ff.FieldError, OSError, ValueError, KeyError) as e:
        return report(status="skipped" if isinstance(e, ff.FieldError) else "failed", reason=str(e), lods=len(mesh.lods))
    rep = report(lods=len(mesh.lods))
    masks = {}
    groups = [mw._adjacency(l)[1] for l in mesh.lods]
    secs = [_section_of(l) for l in mesh.lods]
    specs = []
    for entry in order:
        key = "%s_%s" % (entry["area"], entry["kind"])
        try:
            field = ff.load_field(entry, field_dir)
        except (ff.FieldError, ValueError) as e:
            return report(status="failed", reason="%s: %s" % (key, e), lods=len(mesh.lods))
        if field is None:
            rep["skipped"].append(key); continue
        rep["sliders"] += 1
        for side, name in zip(("pos", "neg"), ff.morph_names(entry)):
            anchors = field.get(side) or []
            msgs, lods = [], []
            for li, lod in enumerate(mesh.lods):
                mk = (li, entry["lids"])
                if mk not in masks:
                    masks[mk] = ff.mask(mesh, lod, frame, entry["lids"])
                ml, dh = _side(mesh, lod, frame, anchors, masks[mk], groups[li], secs[li])
                pre = "LOD %d: " % li if len(mesh.lods) > 1 else ""
                msgs += [pre + m for m in ff.check(lod, frame, dh, masks[mk], entry["open"])]
                lods.append(ml)
            idle = [m for m in msgs if m.endswith(NOTHING_MSG)]
            msgs = [m for m in msgs if not m.endswith(NOTHING_MSG)]
            rep["checks"][name] = msgs
            if msgs:                                 # self-check failed: this morph side alone is left out, no lid row
                rep["failed"].append(name); continue
            if len(idle) == len(mesh.lods):          # nothing moves on any LOD: not written (warning, not an error)
                rep["no_effect"].append(name)
            else:                                    # moves on some LOD: a LOD where it barely moves is harmless
                specs.append((name, lods))
            if entry["lids"]:
                row = {}
                for s in ("L", "R"):
                    lm = ff.lid_move(anchors, frame, frame.bones.get("Eye_" + s), s, (field.get("lid_close") or {}).get(side, 0.0))
                    row["LidMove" + s] = [float(x) for x in lm["move"]]
                    row["LidGrow" + s] = float(lm["grow"]); row["LidRoll" + s] = float(lm["roll"])
                    row["LidClose" + s] = float(lm["close"])
                rep["lid_rows"][name] = row
    bad = {k: v for k, v in rep["checks"].items() if v}
    if not specs and bad:                            # every morph that would be written failed its self-check
        rep["status"] = "failed"
        first = list(bad.items())[:3]
        rep["reason"] = "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in first) + ("; and %d more morphs" % (len(bad) - 3) if len(bad) > 3 else "")
        rep["lid_rows"] = {}
        return rep
    if not specs and rep["no_effect"]:
        rep["status"] = "failed"; rep["reason"] = "no slider moves anything on this head"; rep["lid_rows"] = {}
        return rep
    if specs:
        try:
            mw.add_morphs(pkg, specs)
        except (ValueError, sr.MeshFormatError) as e:      # validated before anything is touched
            return report(status="failed", reason=str(e), lods=len(mesh.lods), skipped=rep["skipped"], checks=rep["checks"], failed=rep["failed"])
    rep["morphs"] = len(specs)
    return rep


def face_morph_names(pkg):
    """The AUIFace_ morphs of the mesh in pkg, in export order."""
    return [n for n in mw.read_morphs(pkg) if n.startswith(MORPH_PREFIX)]


def expected_names(field_dir=None):
    """The morph names build() would write with the field files there are now (order of order.json)."""
    out = []
    for e in ff.load_order(field_dir):
        try:
            if ff.load_field(e, field_dir) is not None:
                out += list(ff.morph_names(e))
        except (ff.FieldError, ValueError):
            pass
    return out


def read_table(ua, ux):
    """{row: {member: value}} of a Face_Morphs table (members by their short name; vectors as [x, y, z])."""
    from uasset_pkg import Package
    from uasset_props import Reader
    pkg = Package.from_bytes(ua, ux)
    d = pkg.exports[0].data
    imps = [(im.class_package, im.class_name, im.outer, im.object_name) for im in pkg.imports]
    r = Reader(d, pkg.names, imps, [(e.object_name,) for e in pkg.exports])
    r.props(); r.i32()
    out = {}
    for _ in range(r.i32()):
        ni, _num = struct.unpack_from("<ii", d, r.p); r.p += 8
        vals = {}
        for k, v in r.props().items():
            short = k.split("_")[0]
            if isinstance(v, dict) and set(v) >= {"x", "y", "z"}:
                v = [v["x"], v["y"], v["z"]]
            vals[short] = v
        for n, t in MEMBERS:
            vals.setdefault(n, 0 if t == "int" else [0.0, 0.0, 0.0] if t == "vector" else 0.0)
        out[pkg.names[ni]] = vals
    return out


def table_version(ua, ux):
    """Face morph version of a Face_Morphs table (0 when it has no Default row)."""
    return int(read_table(ua, ux).get(ROW_DEFAULT, {}).get("Version", 0))
