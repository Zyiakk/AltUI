"""Synthetic cooked USkeletalMesh package (UE 4.27 layout as read by scripts/skelmesh_read.py): a sphere "head".

sphere_head() builds a complete, minimal .uasset/.uexp pair with uasset_pkg.Package: one SkeletalMesh export "Female"
(tags: Skeleton, None), the bones root, pelvis, spine_03, neck_01, head, Eye_L, Eye_R, Mouth and per LOD a UV sphere of
radius `radius` around the head bone. The head bone has the game's frame (head space +X up, +Y front, +Z Jodi's right;
component space +Z up, +Y front, -X Jodi's right) and sits at component (0, 0, HEAD_Z).

Weights: the sphere belongs to `head`; the lowest rings blend into `neck_01` (more towards the bottom pole); one ring in
front at eye height belongs half to Eye_L (left side, component +X) or Eye_R (right side). Every further LOD halves rings
and segments. The seam column and the pole rows are duplicated vertices (same position, different UV), as in real meshes.
Triangles have the game's winding: cross(b - a, c - a) points into the mesh, TangentZ points out.
"""
import math, struct
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from uasset_pkg import Package, Export

HEAD_Z = 160.0
BONES = ["root", "pelvis", "spine_03", "neck_01", "head", "Eye_L", "Eye_R", "Mouth"]
PARENTS = [-1, 0, 1, 2, 3, 4, 4, 4]
_S = math.sqrt(0.5)
# local reference pose: (quat xyzw, translation); the head turns -90 degrees about Y (its +X points up)
REF = [((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0)),
       ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 100.0)),
       ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 40.0)),
       ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 12.0)),
       ((0.0, -_S, 0.0, _S), (0.0, 0.0, HEAD_Z - 152.0)),
       ((0.0, 0.0, 0.0, 1.0), (3.5, 8.0, -3.0)),            # head space: up, front, Jodi's left
       ((0.0, 0.0, 0.0, 1.0), (3.5, 8.0, 3.0)),
       ((0.0, 0.0, 0.0, 1.0), (-4.0, 8.5, 0.0))]
SKELETON_PKG = "/Game/Project/Character/Jodi/Body/Female_Skeleton"


def _fn(pkg, s):
    return struct.pack("<ii", pkg.name_index(s), 0)


def _bulk(es, data):
    return struct.pack("<ii", es, len(data) // es) + data


def _sphere(rings, segments, radius):
    """(positions, normals, uvs, weights {bone: w}, indices) in component space."""
    pos, nrm, uv, wts = [], [], [], []
    eye_row = round(rings * 70.0 / 180.0)                  # ~20 degrees above the equator
    neck_rows = max(1, rings // 5)
    for r in range(rings + 1):
        th = math.pi * r / rings                             # 0 = top pole
        for s in range(segments + 1):
            ph = 2.0 * math.pi * (s % segments) / segments
            n = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            if r in (0, rings): n = (0.0, 0.0, 1.0 if r == 0 else -1.0)
            pos.append((radius * n[0], radius * n[1], HEAD_Z + radius * n[2])); nrm.append(n)
            uv.append((s / segments, r / rings))
            w = {4: 1.0}
            k = r - (rings - neck_rows)                      # 1..neck_rows on the lowest rows
            if k > 0:
                f = k / (neck_rows + 1.0); w = {4: 1.0 - f, 3: f}
            elif r == eye_row and n[1] > 0.3 and abs(n[0]) > 1e-6:
                w = {4: 0.5, 5 if n[0] > 0 else 6: 0.5}
            wts.append(w)
    idx = []
    row = segments + 1
    for r in range(rings):
        for s in range(segments):
            a, b, c, d = r * row + s, r * row + s + 1, (r + 1) * row + s, (r + 1) * row + s + 1
            # outward normal = cross(c - a, b - a) (game winding)
            if r != 0: idx += [a, b, d]
            if r != rings - 1: idx += [a, d, c]
    return pos, nrm, uv, wts, idx


def _snorm8(v):
    return [max(-127, min(127, int(round(x * 127.0)))) for x in v]


def _quantise(w):
    """{bone: w} -> 4 (bone, u8) pairs, heaviest first, summing to 255."""
    items = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    q = [int(round(x * 255.0)) for _, x in items]
    q[0] += 255 - sum(q)
    pairs = [(b, x) for (b, _), x in zip(items, q)]
    return pairs + [(0, 0)] * (4 - len(pairs))


def _lod(pkg, rings, segments, radius, colors, extra=()):
    pos, nrm, uv, wts, idx = _sphere(rings, segments, radius)
    for ep, ei in extra:                                  # further parts (own triangles, on head, normal up, UV 0)
        base = len(pos)
        pos += [tuple(p) for p in ep]; nrm += [(0.0, 0.0, 1.0)] * len(ep); uv += [(0.0, 0.0)] * len(ep)
        wts += [{4: 1.0}] * len(ep); idx += [base + i for i in ei]
    nv = len(pos)
    out = [b"\x01\0", struct.pack("<ii", 0, 1)]                                       # StripFlags, bCookedOut, bInlined
    out.append(struct.pack("<i%dH" % len(BONES), len(BONES), *range(len(BONES))))       # RequiredBones
    # one section: flags, material, BaseIndex, NumTriangles, bRecomputeTangent, mask channel, bCastShadow, BaseVertexIndex,
    # ClothMappingData, BoneMap, NumVertices, MaxBoneInfluences, CorrespondClothAssetIndex, ClothingData,
    # DuplicatedVertices (two empty arrays), bDisabled
    out.append(struct.pack("<i", 1))
    out.append(struct.pack("<BBHIIiBiIi", 1, 0, 0, 0, len(idx) // 3, 0, 1, 1, 0, 0))
    out.append(struct.pack("<i%dH" % len(BONES), len(BONES), *range(len(BONES))))
    out.append(struct.pack("<iih", nv, 4, -1) + b"\0" * 16 + struct.pack("<i", 0))
    out.append(struct.pack("<iii", 0, 0, 0))
    out.append(struct.pack("<i%dH" % len(BONES), len(BONES), *range(len(BONES))))       # ActiveBoneIndices
    buf = [b"\x01\0", b"\x02", _bulk(2, struct.pack("<%dH" % len(idx), *idx))]       # strip flags, 16-bit indices
    buf.append(struct.pack("<II", 12, nv) + _bulk(12, b"".join(struct.pack("<3f", *p) for p in pos)))
    tan = b""
    for n, p in zip(nrm, pos):
        tx = (-n[1], n[0], 0.0) if abs(n[2]) < 0.999 else (1.0, 0.0, 0.0)
        tan += struct.pack("<4b", *_snorm8(tx), 0) + struct.pack("<4b", *_snorm8(n), 127)
    buf.append(b"\x01\0" + struct.pack("<IIii", 1, nv, 1, 0))                          # NumTexCoords 1, full UVs, 8-bit tangents
    buf.append(_bulk(8, tan) + _bulk(8, b"".join(struct.pack("<2f", *t) for t in uv)))
    sw = b""
    for w in wts:
        pairs = _quantise(w)
        sw += bytes(b for b, _ in pairs) + bytes(x for _, x in pairs)
    buf.append(b"\x01\0" + struct.pack("<iiiii", 0, 4, 4 * nv, nv, 0) + _bulk(1, sw))  # skin weights, 8-bit bone indices
    buf.append(b"\x01\0" + struct.pack("<i", 0) + struct.pack("<ii", 4, 0))           # FSkinWeightLookupVertexBuffer
    if colors:                                                                         # FColorVertexBuffer, white
        buf.append(b"\x01\0" + struct.pack("<II", 4, nv) + _bulk(4, b"\xff" * (4 * nv)))
    buf.append(b"\x02" + struct.pack("<ii", 2, 0))                                     # adjacency: 16 bit, empty
    buf.append(struct.pack("<ii", 0, 0))                                               # skin weight profiles, ray tracing data
    body = b"".join(buf)
    out.append(struct.pack("<I", len(body)))                                           # BuffersSize
    return b"".join(out) + body


def sphere_head(lods=1, rings=16, segments=24, radius=10.0, colors=False, extra=()):
    """(uasset bytes, uexp bytes) of the synthetic mesh package; colors=True adds bHasVertexColors and white colours;
    extra = further parts [(positions in component space, triangle indices into them)], added to every LOD after the sphere."""
    pkg = Package()
    for s in ("/Game/Project/Character/Jodi/Body/Female", "None", "ObjectProperty", "Skeleton", "Female", "Skin") \
            + (("bHasVertexColors", "BoolProperty") if colors else ()):
        pkg.name_index(s)
    for b in BONES: pkg.name_index(b)
    eng = pkg.add_import("/Script/CoreUObject", "Package", 0, "/Script/Engine")
    cls = pkg.add_import("/Script/CoreUObject", "Class", eng, "SkeletalMesh")
    tmpl = pkg.add_import("/Script/Engine", "SkeletalMesh", eng, "Default__SkeletalMesh")
    skp = pkg.add_import("/Script/CoreUObject", "Package", 0, SKELETON_PKG)
    skel = pkg.add_import("/Script/Engine", "Skeleton", skp, "Female_Skeleton")
    for im in pkg.imports:
        for s in (im.class_package, im.class_name, im.object_name): pkg.name_index(s)
    tags = _fn(pkg, "Skeleton") + _fn(pkg, "ObjectProperty") + struct.pack("<ii", 4, 0) + b"\0" + struct.pack("<i", skel) \
        + (_fn(pkg, "bHasVertexColors") + _fn(pkg, "BoolProperty") + struct.pack("<ii", 0, 0) + b"\x01\0" if colors else b"") \
        + _fn(pkg, "None")
    d = [tags, struct.pack("<i", 0), b"\x01\0"]                                         # bGuid, StripFlags
    d.append(struct.pack("<7f", 0.0, 0.0, HEAD_Z, radius, radius, radius, radius * math.sqrt(3.0)))
    # Materials: one slot without a material (object 0, slot name, 4 B, UV channel data: bInitialized, bOverride, 4 f32)
    d.append(struct.pack("<ii", 1, 0) + _fn(pkg, "Skin") + struct.pack("<iii4f", 0, 1, 0, 100.0, 0.0, 0.0, 0.0))
    d.append(struct.pack("<i", len(BONES)) + b"".join(_fn(pkg, b) + struct.pack("<i", p) for b, p in zip(BONES, PARENTS)))
    d.append(struct.pack("<i", len(BONES)) + b"".join(struct.pack("<10f", *q, *t, 1.0, 1.0, 1.0) for q, t in REF))
    d.append(struct.pack("<i", len(BONES)) + b"".join(_fn(pkg, b) + struct.pack("<i", i) for i, b in enumerate(BONES)))
    d.append(struct.pack("<ii", 1, lods))                                               # bCooked, LOD count
    for k in range(lods):
        d.append(_lod(pkg, max(4, rings >> k), max(6, segments >> k), radius, colors, extra))
    d.append(struct.pack("<BB", lods, lods) + struct.pack("<i", 0))                    # NumInlinedLODs, NumNonOptionalLODs, rest
    pkg.exports.append(Export(cls, 0, tmpl, 0, "Female", 0, 11, b"".join(d), is_asset=1, not_always_loaded=0,
                              deps_ser_before_ser=[skel], deps_ser_before_create=[cls, tmpl]))
    pkg.depends = [[]]
    pkg.generations = [(1, len(pkg.names))]
    return pkg.write()
