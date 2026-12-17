#!/usr/bin/env python3
"""gazemeasure – how far the gaze morphs turn a body's eyeballs, in degrees (standard library only, part of bodypak.pyz).

The look-at driver turns Jodi's eyes with the morphs Face_Eye2Left/Right/Up/Down. One full morph turns the eyeballs by a
different angle on every body (JodiHD: 35.15 / 36.45 / 25.0 / 24.8, the game's own body 25 / 25 / 25 / 24.8 - averages of
both eyes; first measured by BenenG47 with numpy for the look-at, 2026-12-12), so bodypak
measures them per body and stores them in the body's Body_Scale table (S_BodyScale, members GAZE_MEMBERS).

Method (LOD 0 of the cooked mesh, the morphs' LOD 0 deltas):
  1. Eyeball pieces: the mesh is split into pieces connected by triangles. A piece is a candidate for an eye when every
     vertex lies within EYE_RADIUS of that eye's bone (Eye_L / Eye_R, component space) and each of the four morphs moves
     it (some vertex by more than MOVED) as a rigid body: the largest deviation from the best rigid motion is at most
     RIGID_REL of the piece's largest movement. Lids, lashes, skin and the shell over the eye are moved by the morphs
     too (JodiHD: ~10 000 skin vertices), but not rigidly, and the head's skin reaches far beyond the eye: neither
     passes. Material slots are not used - they are numbered differently from body to body.
     A side's largest candidate is taken with every other candidate that moves with it as one rigid body (the eyeball
     is split into pieces at UV seams). Fewer than MIN_VERTS vertices on a side -> that eye is not measured.
  2. Rotation per morph and eye: Horn's quaternion method (closed-form absolute orientation, 1987) on the centred
     points before and after the morph: the unit quaternion is the eigenvector of the largest eigenvalue of a symmetric
     4x4 matrix, found with Jacobi rotations (exact for a 4x4, no convergence trouble with close eigenvalues, unlike a
     power iteration). Angle = 2 acos(|w|). The angle of a rotation does not depend on its centre, so no sphere fit is
     needed for the stored numbers.
  3. Stored per morph: the average of both eyes (one morph turns both). When only one eye passes (a body mod that moved
     or reshaped one eyeball under the game's morph, so that eye no longer turns as one body), that eye's angles are
     stored and the detail says so; with neither eye there is no measurement.

Measured (2026-12-12): rigid eyeballs deviate <= 0.005 cm per ~1 cm of movement (JodiHD, game body), eyeballs a body mod
rescaled ~6 % (Dv1); lashes, lids and shell >= 24 %, an eyeball moved off its morph ~75 % (left eye of OGMORPH 0.6).
"""
import math

MORPHS = [("GazeLeftDeg", "Face_Eye2Left"), ("GazeRightDeg", "Face_Eye2Right"), ("GazeUpDeg", "Face_Eye2Up"), ("GazeDownDeg", "Face_Eye2Down")]
EYES = ("Eye_L", "Eye_R")
EYE_RADIUS = 4.0     # cm: an eyeball piece lies entirely this close to its eye bone
MOVED = 0.005        # cm: a morph moves a piece when it shifts one of its vertices further than this
RIGID_REL = 0.1      # largest deviation from the fitted rigid motion / the piece's largest movement (see the numbers above)
MIN_VERTS = 20       # per eye


def measure(mesh_pkg):
    """{GazeLeftDeg, GazeRightDeg, GazeUpDeg, GazeDownDeg} (average of both eyes, or the single measurable eye, degrees), or None
    when the body has no measurable gaze morphs (measure_why gives the reason)."""
    return measure_why(mesh_pkg)[0]


def measure_why(mesh_pkg):
    """(angles, detail): angles as measure(); detail = the reason (str) when angles is None, else
    {"eyes": {Eye_L/Eye_R: {member: degrees}}, "vertices": {Eye_L/Eye_R: count}} (only the measured eyes), plus
    "note" when one eye alone gave the angles."""
    import skelmesh_read as sr
    import morphwrite as mw
    mesh = sr.read_mesh(mesh_pkg)
    wanted = {m for _, m in MORPHS}
    morphs = {e.object_name: mw.parse_morph(mesh_pkg, e) for e in mesh_pkg.exports if e.object_name in wanted and mw._is_morph(mesh_pkg, e)}
    deltas = {}
    for _, m in MORPHS:
        if m not in morphs or not morphs[m]:
            return None, "missing morph " + m
        deltas[m] = {i: d for i, d, _ in morphs[m][0].deltas}
    if not all(e in mesh.bones for e in EYES):
        return None, "no eye bones (Eye_L / Eye_R)"
    comp = sr.bone_component_transforms(mesh)
    eyes = {e: comp[mesh.bones.index(e)][1] for e in EYES}
    lod = mesh.lods[0]
    return measure_geometry(lod.positions, lod.indices, eyes, deltas)


def measure_geometry(positions, indices, eyes, deltas):
    """The measurement on plain data: positions [(x,y,z)], triangle indices, eyes {Eye_L/Eye_R: bone position},
    deltas {morph name: {vertex: (dx,dy,dz)}} -> (angles | None, detail | reason)."""
    for _, m in MORPHS:
        if m not in deltas:
            return None, "missing morph " + m
    r2 = EYE_RADIUS * EYE_RADIUS
    near = {}
    for i, p in enumerate(positions):
        for e, c in eyes.items():
            if (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2 <= r2:
                near[i] = e
                break
    pieces = _pieces(indices, near)
    found = {e: [] for e in EYES}
    for vs in pieces:
        side = near.get(vs[0])
        if side is None or len(vs) < 3 or any(near.get(v) != side for v in vs):
            continue                                             # reaches beyond the eye (skin, head) or spans both eyes
        P = [positions[v] for v in vs]
        ok = True
        for _, m in MORPHS:
            d = deltas[m]
            if max(_len(d.get(v, (0.0, 0.0, 0.0))) for v in vs) <= MOVED:
                ok = False; break
            Q = [_add(p, d.get(v, (0.0, 0.0, 0.0))) for p, v in zip(P, vs)]
            if not _rigid(rotation(P, Q)[1], P, Q):
                ok = False; break
        if ok:
            found[side].append(vs)
    out_eyes, counts, short = {}, {}, {}
    for e in EYES:
        vs = _choose(found[e], positions, deltas)
        if len(vs) < MIN_VERTS:
            short[e] = len(vs)
            continue
        P = [positions[v] for v in vs]
        out_eyes[e] = {}
        for key, m in MORPHS:
            d = deltas[m]
            out_eyes[e][key] = rotation(P, [_add(p, d.get(v, (0.0, 0.0, 0.0))) for p, v in zip(P, vs)])[0]
        counts[e] = len(vs)
    if not out_eyes:
        return None, "no eyeball vertices (%s)" % ", ".join("%s: %d" % kv for kv in sorted(short.items()))
    angles = {key: sum(a[key] for a in out_eyes.values()) / len(out_eyes) for key, _ in MORPHS}
    detail = {"eyes": out_eyes, "vertices": counts}
    if short:
        (e, n), = short.items()
        detail["note"] = "%s only, %s does not turn as one body" % (next(iter(out_eyes)), e)
    return angles, detail


def line(angles, note=None):
    """The converter's console line; note = the reason when angles is None, else an optional remark."""
    if angles is None:
        return "gaze angles: skipped (%s)" % note
    return "gaze angles: L %.2f R %.2f U %.2f D %.2f" % tuple(angles[k] for k, _ in MORPHS) + (" (%s)" % note if note else "")


def _rigid(dev, P, Q):
    """A deviation from the fitted rigid motion small against the piece's largest movement P -> Q."""
    return dev <= RIGID_REL * max(math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2) for p, q in zip(P, Q))


def _choose(cands, positions, deltas):
    """The largest candidate piece of one eye plus every other candidate that moves with it as one rigid body under all
    four morphs (the eyeball split into pieces at UV seams); a piece that moves otherwise (a stray bit of lid) stays out."""
    if not cands:
        return []
    cands = sorted(cands, key=len, reverse=True)
    base = cands[0]
    P = [positions[v] for v in base]
    fits = []
    for _, m in MORPHS:
        d = deltas[m]
        fits.append((d, _fit(P, [_add(p, d.get(v, (0.0, 0.0, 0.0))) for p, v in zip(P, base)])))
    out = list(base)
    for vs in cands[1:]:
        if all(_rigid(_apply_dev(R, t, positions, vs, d), [positions[v] for v in vs],
                      [_add(positions[v], d.get(v, (0.0, 0.0, 0.0))) for v in vs]) for d, (R, t) in fits):
            out += vs
    return sorted(out)


def _apply_dev(R, t, positions, vs, d):
    dev = 0.0
    for v in vs:
        p = positions[v]; q = _add(p, d.get(v, (0.0, 0.0, 0.0)))
        r = [R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] + t[i] for i in range(3)]
        dev = max(dev, math.sqrt((r[0] - q[0]) ** 2 + (r[1] - q[1]) ** 2 + (r[2] - q[2]) ** 2))
    return dev


def _pieces(indices, near):
    """Vertex sets connected by triangles, for every triangle that touches a vertex in `near` (a piece that leaves the
    eye region keeps its first vertex outside it, which is enough to reject it)."""
    parent = {}

    def find(a):
        root = a
        while parent[root] != root:
            root = parent[root]
        while parent[a] != root:
            parent[a], a = root, parent[a]
        return root
    for t in range(0, len(indices) - 2, 3):
        a, b, c = indices[t], indices[t + 1], indices[t + 2]
        if a not in near and b not in near and c not in near:
            continue
        for v in (a, b, c):
            if v not in parent:
                parent[v] = v
        ra = find(a)
        for v in (b, c):
            rv = find(v)
            if rv != ra:
                parent[rv] = ra
    groups = {}
    for v in parent:
        groups.setdefault(find(v), []).append(v)
    return [sorted(vs) for vs in groups.values()]


def rotation(P, Q):
    """(angle in degrees, largest deviation in cm) of the rigid motion that best maps the points P onto Q."""
    (R, t), w = _fit(P, Q, True)
    dev = 0.0
    for p, q in zip(P, Q):
        r = [R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] + t[i] for i in range(3)]
        dev = max(dev, math.sqrt((r[0] - q[0]) ** 2 + (r[1] - q[1]) ** 2 + (r[2] - q[2]) ** 2))
    return math.degrees(2.0 * math.acos(min(1.0, abs(w)))), dev


def _fit(P, Q, with_w=False):
    """Best rigid motion q = R p + t (least squares) - Horn 1987: about the centroids, the unit quaternion of R is the
    eigenvector of the largest eigenvalue of the symmetric 4x4 matrix N built from the cross-covariance S."""
    n = float(len(P))
    pc = [sum(p[k] for p in P) / n for k in range(3)]
    qc = [sum(q[k] for q in Q) / n for k in range(3)]
    S = [[0.0] * 3 for _ in range(3)]
    for p, q in zip(P, Q):
        a = (p[0] - pc[0], p[1] - pc[1], p[2] - pc[2]); b = (q[0] - qc[0], q[1] - qc[1], q[2] - qc[2])
        for i in range(3):
            for j in range(3):
                S[i][j] += a[i] * b[j]
    (xx, xy, xz), (yx, yy, yz), (zx, zy, zz) = S
    N = [[xx + yy + zz, yz - zy, zx - xz, xy - yx],
         [yz - zy, xx - yy - zz, xy + yx, zx + xz],
         [zx - xz, xy + yx, -xx + yy - zz, yz + zy],
         [xy - yx, zx + xz, yz + zy, -xx - yy + zz]]
    vals, vecs = jacobi_eigen(N)
    k = max(range(4), key=lambda i: vals[i])
    w, x, y, z = (vecs[r][k] for r in range(4))
    s = math.sqrt(w * w + x * x + y * y + z * z); w, x, y, z = w / s, x / s, y / s, z / s
    R = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    t = [qc[i] - (R[i][0] * pc[0] + R[i][1] * pc[1] + R[i][2] * pc[2]) for i in range(3)]
    return ((R, t), w) if with_w else (R, t)


def jacobi_eigen(A, sweeps=50):
    """Eigenvalues and eigenvectors (columns of V) of a small symmetric matrix by cyclic Jacobi rotations."""
    n = len(A)
    A = [list(r) for r in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    scale = sum(abs(A[i][j]) for i in range(n) for j in range(n)) or 1.0
    for _ in range(sweeps):
        off = sum(A[i][j] * A[i][j] for i in range(n) for j in range(n) if i != j)
        if off <= (1e-15 * scale) ** 2:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if A[p][q] == 0.0:
                    continue
                theta = (A[q][q] - A[p][p]) / (2.0 * A[p][q])
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0); s = t * c
                for k in range(n):                                   # A <- A J (columns p, q)
                    akp, akq = A[k][p], A[k][q]
                    A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq
                for k in range(n):                                   # A <- J^T A (rows p, q)
                    apk, aqk = A[p][k], A[q][k]
                    A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = V[k][p], V[k][q]
                    V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq
    return [A[i][i] for i in range(n)], V


def _len(d):
    return math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])


def _add(p, d):
    return (p[0] + d[0], p[1] + d[1], p[2] + d[2])
