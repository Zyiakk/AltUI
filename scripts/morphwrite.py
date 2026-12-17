#!/usr/bin/env python3
"""morphwrite – read and append MorphTarget exports of a cooked USkeletalMesh package (UE 4.27).

A cooked morph target is its own export, outer = the mesh, class = import Class MorphTarget, template = import
Default__MorphTarget, flags 0, not an asset. Its data:

  tags: BaseSkelMesh (ObjectProperty -> the mesh export), None | bGuid i32 (0) | StripFlags u8[2] (01 00)
  | MorphLODModels: n i32, per LOD: deltas n i32 x 28 B (f32 dpos[3], f32 dTangentZ[3], u32 SourceIdx; sorted by index),
    NumBaseMeshVerts i32 (in cooked chips: the number of deltas), SectionIndices i32[], bGeneratedByEngine i32

The mesh lists its morphs in the tagged property MorphTargets (ArrayProperty of ObjectProperty); its preload dependencies
"create before serialize" name every morph export, each morph names Class/Default__MorphTarget ("serialize before create")
and the mesh ("create before create"). New morphs are appended at the end of the export list, so existing indices stay valid.
"""
import math, struct
from dataclasses import dataclass
from uasset_pkg import Export
from uasset_props import Reader
import skelmesh_read as sr

RECORD = 28    # FMorphTargetDelta: f32 dpos[3], f32 dTangentZ[3], u32 SourceIdx
ENGINE = "/Script/Engine"


@dataclass
class MorphLod:
    deltas: list          # [(vertex index in this LOD, (dx,dy,dz), (nx,ny,nz))], sorted by index
    num_base_verts: int
    sections: list        # section indices the deltas touch


def lod_bytes(lod):
    ds = sorted(lod.deltas, key=lambda x: x[0])
    out = [struct.pack("<i", len(ds))]
    for i, d, n in ds:
        out.append(struct.pack("<6fI", d[0], d[1], d[2], n[0], n[1], n[2], i))
    out.append(struct.pack("<ii", lod.num_base_verts, len(lod.sections)))
    out.append(struct.pack("<%di" % len(lod.sections), *lod.sections))
    out.append(struct.pack("<i", 0))                                 # bGeneratedByEngine
    return b"".join(out)


def morph_data(tags, lods):
    """tags: the tagged properties (bytes up to and incl. 'None')."""
    return tags + struct.pack("<i", 0) + b"\x01\0" + struct.pack("<i", len(lods)) + b"".join(lod_bytes(l) for l in lods)


def _tags_end(pkg, data):
    r = Reader(data, pkg.names, pkg.imports, pkg.exports)
    while True:
        t = r.tag()
        if t is None: return r.p
        r.p += t["size"]


def _is_morph(pkg, e):
    if e.class_index >= 0: return False
    im = pkg.imports[-e.class_index - 1]
    return im.class_name == "Class" and im.object_name == "MorphTarget"


def parse_morph(pkg, e):
    d = e.data; p = _tags_end(pkg, d) + 4 + 2
    n = struct.unpack_from("<i", d, p)[0]; p += 4; lods = []
    for _ in range(n):
        nd = struct.unpack_from("<i", d, p)[0]; p += 4; deltas = []
        for k in range(nd):
            v = struct.unpack_from("<6fI", d, p + RECORD * k); deltas.append((v[6], v[0:3], v[3:6]))
        p += RECORD * nd
        nb, ns = struct.unpack_from("<ii", d, p); p += 8
        secs = list(struct.unpack_from("<%di" % ns, d, p)); p += 4 * ns + 4
        lods.append(MorphLod(deltas, nb, secs))
    if p != len(d):
        raise sr.MeshFormatError("morph %s: %d bytes read of %d" % (e.object_name, p, len(d)))
    return lods


def read_morphs(pkg):
    """{morph name: [MorphLod per LOD]} for every MorphTarget export of the package."""
    return {e.object_name: parse_morph(pkg, e) for e in pkg.exports if _is_morph(pkg, e)}


def _morph_tag(pkg, mesh_tags_data):
    """(offset of the MorphTargets tag, offset of its value, offset of the closing None) in the mesh export's data."""
    r = Reader(mesh_tags_data, pkg.names, pkg.imports, pkg.exports); found = None
    while True:
        pos = r.p; t = r.tag()
        if t is None: return found, pos
        if t["name"] == "MorphTargets":
            if t["type"] != "ArrayProperty" or t.get("inner") != "ObjectProperty":
                raise sr.MeshFormatError("MorphTargets is %s of %s" % (t["type"], t.get("inner")))
            found = (pos, r.p)
        r.p += t["size"]


def mesh_morph_refs(pkg):
    """The object references (export index + 1) in the mesh's MorphTargets property ([] without it)."""
    d = pkg.exports[sr.mesh_export(pkg)].data
    found, _ = _morph_tag(pkg, d)
    if not found: return []
    n = struct.unpack_from("<i", d, found[1])[0]
    return list(struct.unpack_from("<%di" % n, d, found[1] + 4))


def _fname(pkg, s):
    return struct.pack("<ii", pkg.name_index(s), 0)


def add_morphs(pkg, specs):
    """Append one MorphTarget export per (name, [MorphLod per LOD]) and list it in the mesh. Returns the new export indices."""
    xi = sr.mesh_export(pkg); mesh = pkg.exports[xi]
    names = [n for n, _ in specs]
    counts = [len(l.positions) for l in sr.read_mesh(pkg).lods]
    for name, lods in specs:                                   # validate everything before the package is touched
        if len(lods) != len(counts):
            raise ValueError("morph %s: %d LODs given, the mesh has %d" % (name, len(lods), len(counts)))
        for li, (ml, nv) in enumerate(zip(lods, counts)):
            idx = [d[0] for d in ml.deltas]
            bad = [i for i in idx if not 0 <= i < nv]
            if bad: raise ValueError("morph %s LOD %d: vertex index %d outside 0..%d" % (name, li, bad[0], nv - 1))
            if len(set(idx)) != len(idx): raise ValueError("morph %s LOD %d: duplicate vertex indices" % (name, li))
    have = {e.object_name for e in pkg.exports if _is_morph(pkg, e)}
    if len(set(names)) != len(names) or have & set(names):
        raise ValueError("morph name already present: %s" % sorted((have & set(names)) or names))
    ref = next((e for e in pkg.exports if _is_morph(pkg, e)), None)
    if ref is not None:
        cls, tmpl, flags, nal, deps = ref.class_index, ref.template_index, ref.object_flags, ref.not_always_loaded, \
            (list(ref.deps_ser_before_ser), list(ref.deps_create_before_ser), list(ref.deps_ser_before_create), list(ref.deps_create_before_create))
    else:
        eng = pkg.find_import("Package", ENGINE) or pkg.add_import("/Script/CoreUObject", "Package", 0, ENGINE)
        cls = pkg.find_import("Class", "MorphTarget") or pkg.add_import("/Script/CoreUObject", "Class", eng, "MorphTarget")
        tmpl = pkg.find_import("MorphTarget", "Default__MorphTarget") or pkg.add_import(ENGINE, "MorphTarget", eng, "Default__MorphTarget")
        flags, nal, deps = 0, 1, ([], [], [cls, tmpl], [xi + 1])
    tags = _fname(pkg, "BaseSkelMesh") + _fname(pkg, "ObjectProperty") + struct.pack("<ii", 4, 0) + b"\0" \
        + struct.pack("<i", xi + 1) + _fname(pkg, "None")
    new = []
    for name, lods in specs:
        pkg.name_index(name)
        e = Export(cls, 0, tmpl, xi + 1, name, 0, flags, morph_data(tags, lods), not_always_loaded=nal, is_asset=0,
                   deps_ser_before_ser=list(deps[0]), deps_create_before_ser=list(deps[1]),
                   deps_ser_before_create=list(deps[2]), deps_create_before_create=list(deps[3]))
        pkg.exports.append(e); new.append(len(pkg.exports) - 1)
    refs = [i + 1 for i in new]
    # MorphTargets property of the mesh
    d = mesh.data; found, none_pos = _morph_tag(pkg, d)
    if found:
        tpos, vpos = found
        size = struct.unpack_from("<i", d, tpos + 16)[0]; n = struct.unpack_from("<i", d, vpos)[0]
        end = vpos + size
        d = d[:tpos + 16] + struct.pack("<i", size + 4 * len(refs)) + d[tpos + 20:vpos] + struct.pack("<i", n + len(refs)) \
            + d[vpos + 4:end] + struct.pack("<%di" % len(refs), *refs) + d[end:]
    else:
        val = struct.pack("<i", len(refs)) + struct.pack("<%di" % len(refs), *refs)
        tag = _fname(pkg, "MorphTargets") + _fname(pkg, "ArrayProperty") + struct.pack("<ii", len(val), 0) \
            + _fname(pkg, "ObjectProperty") + b"\0" + val
        d = d[:none_pos] + tag + d[none_pos:]
    mesh.data = d
    # preload dependencies: the mesh creates its morphs before it serializes (after the morphs already listed)
    cbs = list(mesh.deps_create_before_ser)
    pos = max((k + 1 for k, v in enumerate(cbs) if v > 0), default=min(1, len(cbs)))
    mesh.deps_create_before_ser = cbs[:pos] + refs + cbs[pos:]
    if pkg.depends:
        pkg.depends += [[] for _ in new]
    if pkg.generations:
        pkg.generations[-1] = (len(pkg.exports), len(pkg.names))
    return new


def _adjacency(lod):
    """(triangles per vertex, vertices per position) of a LOD, built once and kept on the LOD."""
    adj = getattr(lod, "_adjacency", None)
    if adj is None:
        tris = [[] for _ in lod.positions]; ix = lod.indices
        for t in range(len(ix) // 3):
            tris[ix[3 * t]].append(t); tris[ix[3 * t + 1]].append(t); tris[ix[3 * t + 2]].append(t)
        groups = {}
        for i, p in enumerate(lod.positions):
            groups.setdefault(tuple(p), []).append(i)
        adj = (tris, groups); lod._adjacency = adj
    return adj


def normal_deltas(lod, dpos):
    """TangentZ deltas for moving the vertices in dpos ({vertex: (dx,dy,dz)}) of a LOD (skelmesh_read.Lod).

    Normals before and after come from skelmesh_read.vertex_normals' rule (area-weighted, vertices at the same original
    position averaged), evaluated only around the change: the triangles touching a moved vertex, their vertices and every
    vertex sharing a position with those. Returns {vertex: n_after - n_before} for all of them (unmoved neighbours turn
    with the moved ones).

    Every vertex of a position group (seam duplicates at one position) must be in dpos with the same delta, otherwise the
    seam splits. Entries may be zero; the caller must filter them out before writing a morph."""
    tris, groups = _adjacency(lod); P = lod.positions; ix = lod.indices
    touched = {t for v in dpos for t in tris[v]}
    near = set(dpos) | {ix[3 * t + k] for t in touched for k in range(3)}
    verts = set()
    for v in near:
        verts.update(groups[tuple(P[v])])
    ring = {t for v in verts for t in tris[v]}

    def moved(i):
        d = dpos.get(i)
        return P[i] if d is None else (P[i][0] + d[0], P[i][1] + d[1], P[i][2] + d[2])

    acc_b = {v: [0.0, 0.0, 0.0] for v in verts}; acc_a = {v: [0.0, 0.0, 0.0] for v in verts}
    for t in ring:
        a, b, c = ix[3 * t], ix[3 * t + 1], ix[3 * t + 2]
        nb = sr.face_normal(P[a], P[b], P[c])
        na = sr.face_normal(moved(a), moved(b), moved(c)) if (a in dpos or b in dpos or c in dpos) else nb
        for i in (a, b, c):
            if i in acc_b:
                q = acc_b[i]; q[0] += nb[0]; q[1] += nb[1]; q[2] += nb[2]
                q = acc_a[i]; q[0] += na[0]; q[1] += na[1]; q[2] += na[2]

    def unit(acc, members):
        x = sum(acc[m][0] for m in members); y = sum(acc[m][1] for m in members); z = sum(acc[m][2] for m in members)
        l = math.sqrt(x * x + y * y + z * z)
        return (x / l, y / l, z / l) if l > 0.0 else (0.0, 0.0, 0.0)

    out = {}
    for key in {tuple(P[v]) for v in verts}:
        members = groups[key]
        b, a = unit(acc_b, members), unit(acc_a, members)
        for m in members:
            out[m] = (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    return out


def rename_export(pkg, old, new):
    e = [x for x in pkg.exports if x.object_name == old]
    if len(e) != 1: raise ValueError("%d exports named %s" % (len(e), old))
    pkg.name_index(new); e[0].object_name = new
    if pkg.generations:
        pkg.generations[-1] = (len(pkg.exports), len(pkg.names))
