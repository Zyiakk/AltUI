#!/usr/bin/env python3
"""skelmesh_read – read a cooked USkeletalMesh export (UE 4.27, LODs inlined) without the engine.

Reads the bone list and reference pose and, per LOD, the render sections, the index buffer, positions, normals (TangentZ),
UV0 and skin weights, and remembers where each block starts in the export data (for writers that patch or extend the mesh).
Every LOD stored inline is read; a LOD that is cooked out or kept in bulk data (.ubulk) raises MeshFormatError, as does
every place that does not follow the layout below (the message names the byte offset).

Layout of the export data (cooked, as found in body chips and the game's own meshes):

  tagged properties (bHasVertexColors among them) | bGuid i32 | StripFlags u8[2] | bounds 7 f32
  | Materials: n i32, n x 40 B (object i32, slot FName, i32, UV channel data: 2 i32 + 4 f32)
  | RefSkeleton: n i32, n x (FName 8, parent i32) | poses n i32, n x 10 f32 (quat xyzw, trans xyz, scale xyz)
  | NameToIndex m i32, m x 12 B | bCooked i32 | LODs n i32, n x LOD | NumInlinedLODs u8 | NumNonOptionalLODs u8 | rest
  LOD: StripFlags 2, bCookedOut i32, bInlined i32, RequiredBones u16[], sections n i32 x Section, ActiveBoneIndices u16[],
       BuffersSize u32 (bytes from here to the end of the LOD), StripFlags 2 (class flag 1 = no adjacency buffer),
       indices (size u8 2|4, bulk), positions (stride u32 12, n u32, bulk 12 B),
       StaticMeshVertexBuffer (StripFlags 2, NumTexCoords u32, n u32, FullPrecisionUVs i32, HighPrecisionTangents i32,
         tangent bulk: per vertex TangentX, TangentZ as 4 x snorm8 (/127) or 4 x snorm16 (/32767),
         UV bulk: per vertex NumTexCoords x (2 f16 | 2 f32)),
       SkinWeight (StripFlags 2, bVariableBonesPerVertex i32, MaxBoneInfluences i32, NumBones i32 (= n x influences),
         NumVertices i32, bUse16BitBoneIndex i32, bulk of bytes: per vertex MaxBoneInfluences bone indices u8|u16,
         then as many weights u8),
       SkinWeightLookup (StripFlags 2, NumVertices i32 (0 without variable bones per vertex), bulk u32 (empty)),
       [bHasVertexColors: ColorVertexBuffer (StripFlags 2, stride u32 4, n u32, bulk 4 B only if n > 0)],
       [no class flag 1: adjacency indices (size u8 2|4, bulk)],
       [a section with cloth mapping data: cloth vertex buffer (StripFlags 2, bulk, ClothIndexMapping u64[])],
       skin weight profiles (map count i32, must be 0), ray tracing data (u8 array: n i32, n bytes)
  Section: flags u8 u8 (class flag 1 = no duplicated vertices), MaterialIndex u16, BaseIndex u32, NumTriangles u32,
       bRecomputeTangent i32, mask channel u8, bCastShadow i32, BaseVertexIndex u32, ClothMappingData n x 64 B, BoneMap u16[],
       NumVertices i32, MaxBoneInfluences i32, CorrespondClothAssetIndex i16, ClothingData 20 B,
       [DuplicatedVertices: i32 n + 4n, i32 n + 8n], bDisabled i32
  bulk = element size i32, count i32, data. A weight's bone index counts in its section's BoneMap; weight = u8 / 255.
  Triangles are wound so that cross(c - a, b - a) points out of the mesh (the stored TangentZ side).
"""
import math, struct
from dataclasses import dataclass, field
from uasset_props import Reader


class MeshFormatError(Exception):
    pass


@dataclass
class Section:
    material: int
    first_index: int
    triangles: int
    base_vertex: int
    num_vertices: int
    bone_map: list


@dataclass
class Lod:
    sections: list = field(default_factory=list)
    indices: list = field(default_factory=list)
    positions: list = field(default_factory=list)
    normals: list = field(default_factory=list)      # TangentZ per vertex, normalised
    uv0: list = field(default_factory=list)          # UV channel 0 per vertex
    weights: list = field(default_factory=list)      # per vertex {skeleton bone index: weight 0..1}
    offsets: dict = field(default_factory=dict)      # where blocks start in the export data


@dataclass
class Mesh:
    bones: list
    parents: list
    ref_local: list                                  # [((qx,qy,qz,qw), (tx,ty,tz), (sx,sy,sz))]
    lods: list
    export_index: int
    tags_end: int = 0
    lods_end: int = 0                                # where the data after the LOD array starts


class _Cur:
    def __init__(self, d, p=0):
        self.d = d; self.p = p

    def _u(self, fmt, n):
        if self.p + n > len(self.d):
            raise MeshFormatError("data ends at %d (need %d bytes)" % (self.p, n))
        v = struct.unpack_from(fmt, self.d, self.p)[0]; self.p += n; return v

    def i32(self): return self._u("<i", 4)
    def u32(self): return self._u("<I", 4)
    def u16(self): return self._u("<H", 2)
    def i16(self): return self._u("<h", 2)
    def u8(self): return self._u("<B", 1)

    def skip(self, n):
        if n < 0 or self.p + n > len(self.d):
            raise MeshFormatError("bad skip %d at %d" % (n, self.p))
        self.p += n

    def u16_array(self):
        n = self.i32()
        if n < 0 or n > 1 << 20: raise MeshFormatError("u16 array of %d at %d" % (n, self.p))
        if self.p + 2 * n > len(self.d): raise MeshFormatError("u16 array of %d ends beyond the data at %d" % (n, self.p))
        v = list(struct.unpack_from("<%dH" % n, self.d, self.p)); self.skip(2 * n); return v

    def bulk(self):
        """(element size, count, offset of the data)."""
        es, n = self.i32(), self.i32()
        if es <= 0 or n < 0: raise MeshFormatError("bulk header %d x %d at %d" % (es, n, self.p))
        off = self.p; self.skip(es * n); return es, n, off


def mesh_export(pkg):
    for i, e in enumerate(pkg.exports):
        if e.class_index < 0 and pkg.imports[-e.class_index - 1].object_name == "SkeletalMesh":
            return i
    raise MeshFormatError("no SkeletalMesh export")


def _half(h):
    return struct.unpack("<e", struct.pack("<H", h))[0]


def _tags(pkg, d):
    """(end of the tagged properties, bHasVertexColors)."""
    r = Reader(d, pkg.names, pkg.imports, pkg.exports); colors = False
    while True:
        t = r.tag()
        if t is None: return r.p, colors
        if t["name"] == "bHasVertexColors": colors = t["bool"]
        r.p += t["size"]


def _tangent_z(d, off, hp, nv):
    """TangentZ per vertex, normalised (tangent record: TangentX, TangentZ; snorm8 x4 or snorm16 x4 each)."""
    raw = struct.unpack_from("<%d%s" % (8 * nv, "h" if hp else "b"), d, off); s = 32767.0 if hp else 127.0
    out = []
    for i in range(nv):
        x, y, z = raw[8 * i + 4] / s, raw[8 * i + 5] / s, raw[8 * i + 6] / s
        l = math.sqrt(x * x + y * y + z * z) or 1.0
        out.append((x / l, y / l, z / l))
    return out


def _read_lod(c, d, li, colors):
    lod = Lod(); lod.offsets["start"] = c.p
    c.skip(2)
    cooked_out, inlined = c.i32(), c.i32()
    if cooked_out or not inlined: raise MeshFormatError("LOD %d not inlined (at %d)" % (li, c.p))
    c.u16_array()                                                         # RequiredBones
    nsec = c.i32()
    if not 0 < nsec < 1000: raise MeshFormatError("LOD %d: %d sections at %d" % (li, nsec, c.p))
    cloth = False
    for _ in range(nsec):
        _gf, cf = c.u8(), c.u8()
        mat = c.u16(); bi = c.u32(); nt = c.u32(); c.skip(4 + 1 + 4); bv = c.u32()
        ncm = c.i32(); cloth |= ncm > 0; c.skip(64 * ncm)
        bm = c.u16_array(); nv = c.i32(); c.i32(); c.i16(); c.skip(20)
        if not (cf & 1):
            for es in (4, 8): c.skip(es * c.i32())
        c.i32()
        lod.sections.append(Section(mat, bi, nt, bv, nv, bm))
    c.u16_array()                                                         # ActiveBoneIndices
    bsize = c.u32(); bstart = c.p; _gs, class_strip = c.u8(), c.u8()      # BuffersSize, strip flags
    isz = c.u8()
    if isz not in (2, 4): raise MeshFormatError("LOD %d: index size %d at %d" % (li, isz, c.p - 1))
    es, cnt, off = c.bulk()
    if es != isz: raise MeshFormatError("LOD %d: index bulk element %d != %d at %d" % (li, es, isz, off))
    lod.indices = list(struct.unpack_from("<%d%s" % (cnt, "H" if isz == 2 else "I"), d, off)); lod.offsets["indices"] = off
    stride, nv = c.u32(), c.u32()
    es, cnt, off = c.bulk()
    if stride != 12 or es != 12 or cnt != nv: raise MeshFormatError("LOD %d: position buffer %d/%d/%d/%d at %d" % (li, stride, nv, es, cnt, off))
    flat = struct.unpack_from("<%df" % (3 * nv), d, off)
    lod.positions = [flat[3 * i:3 * i + 3] for i in range(nv)]; lod.offsets["positions"] = off
    if lod.indices and max(lod.indices) >= nv: raise MeshFormatError("LOD %d: index %d >= %d vertices" % (li, max(lod.indices), nv))
    c.skip(2); ntc, nv2, full_uv, hp_tan = c.u32(), c.u32(), c.i32(), c.i32()
    if nv2 != nv or not 1 <= ntc <= 8: raise MeshFormatError("LOD %d: vertex buffer %d/%d vertices, %d UV channels at %d" % (li, nv2, nv, ntc, c.p))
    es, cnt, off = c.bulk(); lod.offsets["tangents"] = off; lod.offsets["tangent_size"] = es * cnt // max(nv, 1)
    if es * cnt != (16 if hp_tan else 8) * nv: raise MeshFormatError("LOD %d: tangent bulk %d x %d at %d" % (li, es, cnt, off))
    lod.normals = _tangent_z(d, off, hp_tan, nv)
    es, cnt, off = c.bulk(); lod.offsets["uvs"] = off
    per = (8 if full_uv else 4)
    if es * cnt != per * ntc * nv: raise MeshFormatError("LOD %d: UV bulk %d x %d for %d vertices x %d channels at %d" % (li, es, cnt, nv, ntc, off))
    if full_uv:
        lod.uv0 = [struct.unpack_from("<2f", d, off + per * ntc * i) for i in range(nv)]
    else:
        lod.uv0 = [tuple(_half(h) for h in struct.unpack_from("<2H", d, off + per * ntc * i)) for i in range(nv)]
    c.skip(2); var, mbi, _nb, nv3, b16 = c.i32(), c.i32(), c.i32(), c.i32(), c.i32()
    if var or nv3 != nv or not 1 <= mbi <= 12: raise MeshFormatError("LOD %d: skin weights var=%d max=%d n=%d at %d" % (li, var, mbi, nv3, c.p))
    es, cnt, off = c.bulk(); lod.offsets["weights"] = off
    ib = 2 if b16 else 1; vstride = mbi * (ib + 1)
    if es * cnt != vstride * nv: raise MeshFormatError("LOD %d: skin weight bulk %d x %d != %d x %d at %d" % (li, es, cnt, vstride, nv, off))
    sec_of = [None] * nv
    for s in lod.sections:
        if s.base_vertex + s.num_vertices > nv: raise MeshFormatError("LOD %d: section vertices beyond %d" % (li, nv))
        for v in range(s.base_vertex, s.base_vertex + s.num_vertices):
            sec_of[v] = s
    if any(s is None for s in sec_of): raise MeshFormatError("LOD %d: vertices outside every section" % li)
    for v in range(nv):
        q = off + vstride * v
        bi = struct.unpack_from("<%d%s" % (mbi, "H" if b16 else "B"), d, q); w = d[q + ib * mbi:q + vstride]
        bm = sec_of[v].bone_map; out = {}
        for b, x in zip(bi, w):
            if x:
                if b >= len(bm): raise MeshFormatError("LOD %d: vertex %d: bone index %d beyond bone map of %d at %d" % (li, v, b, len(bm), q))
                k = bm[b]; out[k] = out.get(k, 0.0) + x / 255.0
        lod.weights.append(out)
    lod.offsets["after_weights"] = c.p
    # FSkinWeightLookupVertexBuffer: strip flags, NumVertices (0 without variable bones per vertex), bulk u32
    c.skip(2); c.i32(); es, cnt, off = c.bulk()
    if es != 4 or cnt: raise MeshFormatError("LOD %d: skin weight lookup %d x %d at %d" % (li, es, cnt, off))
    if colors:                                                            # FColorVertexBuffer
        c.skip(2); stride, ncol = c.u32(), c.u32()
        if stride != 4 or ncol not in (0, nv): raise MeshFormatError("LOD %d: colour buffer %d/%d at %d" % (li, stride, ncol, c.p))
        if ncol:
            es, cnt, off = c.bulk(); lod.offsets["colors"] = off
            if es != 4 or cnt != nv: raise MeshFormatError("LOD %d: colour bulk %d x %d at %d" % (li, es, cnt, off))
    if not (class_strip & 1):                                             # adjacency index buffer (CDSF_AdjacencyData)
        asz = c.u8()
        if asz not in (2, 4): raise MeshFormatError("LOD %d: adjacency index size %d at %d" % (li, asz, c.p - 1))
        es, cnt, off = c.bulk()
        if es != asz: raise MeshFormatError("LOD %d: adjacency bulk element %d != %d at %d" % (li, es, asz, off))
    if cloth:                                                             # cloth vertex buffer (skipped)
        c.skip(2); c.bulk(); nmap = c.i32()
        if not 0 <= nmap < 1 << 20: raise MeshFormatError("LOD %d: cloth index mapping of %d at %d" % (li, nmap, c.p - 4))
        c.skip(8 * nmap)
    nprof = c.i32()                                                       # skin weight profiles (map count)
    if nprof: raise MeshFormatError("LOD %d: %d skin weight profiles at %d" % (li, nprof, c.p - 4))
    nrt = c.i32()                                                         # ray tracing data (u8 array, 4.27)
    if nrt < 0: raise MeshFormatError("LOD %d: ray tracing data of %d bytes at %d" % (li, nrt, c.p - 4))
    c.skip(nrt)
    if c.p - bstart != bsize: raise MeshFormatError("LOD %d: buffers end at %d, BuffersSize says %d" % (li, c.p, bstart + bsize))
    lod.offsets["end"] = c.p
    return lod


def read_mesh(pkg):
    """Read the mesh; raises only MeshFormatError for malformed data (message names the offset where known)."""
    try:
        return _read_mesh(pkg)
    except MeshFormatError:
        raise
    except (struct.error, IndexError, ValueError, OverflowError, MemoryError) as e:
        raise MeshFormatError("malformed mesh data (%s: %s)" % (type(e).__name__, e)) from e


def _read_mesh(pkg):
    xi = mesh_export(pkg); d = pkg.exports[xi].data
    tags_end, colors = _tags(pkg, d)
    c = _Cur(d, tags_end)
    c.skip(4 + 2 + 28)                                                       # bGuid, strip flags, bounds
    nmat = c.i32(); c.skip(40 * nmat)
    n = c.i32(); bones, parents = [], []
    for _ in range(n):
        ni, num, par = c.i32(), c.i32(), c.i32()
        if not 0 <= ni < len(pkg.names): raise MeshFormatError("bone name index %d beyond %d names at %d" % (ni, len(pkg.names), c.p - 12))
        bones.append(pkg.names[ni] + ("_%d" % (num - 1) if num else "")); parents.append(par)
    if c.i32() != n: raise MeshFormatError("RawRefBonePose count")
    ref = []
    for _ in range(n):
        v = struct.unpack_from("<10f", d, c.p); c.skip(40); ref.append((v[0:4], v[4:7], v[7:10]))
    m = c.i32(); c.skip(12 * m)
    cooked, nlod = c.i32(), c.i32()
    if cooked != 1: raise MeshFormatError("not a cooked mesh")
    if not 0 < nlod <= 16: raise MeshFormatError("%d LODs at %d" % (nlod, c.p - 4))
    lods = [_read_lod(c, d, li, colors) for li in range(nlod)]
    lods_end = c.p
    inl, _nonopt = c.u8(), c.u8()                                           # NumInlinedLODs, NumNonOptionalLODs
    if inl != nlod: raise MeshFormatError("NumInlinedLODs %d of %d LODs at %d" % (inl, nlod, c.p - 2))
    return Mesh(bones, parents, ref, lods, xi, tags_end, lods_end)


def _quat_mat(q):
    x, y, z, w = q
    s = x * x + y * y + z * z + w * w
    s = 2.0 / s if s else 0.0
    return [[1 - s * (y * y + z * z), s * (x * y - z * w), s * (x * z + y * w)],
            [s * (x * y + z * w), 1 - s * (x * x + z * z), s * (y * z - x * w)],
            [s * (x * z - y * w), s * (y * z + x * w), 1 - s * (x * x + y * y)]]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def bone_component_transforms(mesh):
    """Per bone (3x3 matrix incl. scale, translation) in component space: T_comp(child) = T_comp(parent) o T_local(child)."""
    out = []
    for i, (q, t, s) in enumerate(mesh.ref_local):
        R = _quat_mat(q); L = [[R[r][k] * s[k] for k in range(3)] for r in range(3)]
        p = mesh.parents[i]
        if p < 0:
            out.append((L, tuple(t)))
        else:
            M, T = out[p]
            out.append((_mm(M, L), tuple(a + b for a, b in zip(_mv(M, t), T))))
    return out


def face_normal(a, b, c):
    """Outward face normal of triangle (a, b, c) in the game's winding, length = 2 x area."""
    ux, uy, uz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    vx, vy, vz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    return (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)


def vertex_normals(positions, indices):
    """Area-weighted vertex normals with the game's winding (outward = cross(c - a, b - a)); vertices at the same position
    (UV seams, split normals) share the averaged normal. Vertices in no triangle get (0, 0, 0)."""
    acc = [[0.0, 0.0, 0.0] for _ in positions]
    for t in range(0, len(indices) - 2, 3):
        ia, ib, ic = indices[t], indices[t + 1], indices[t + 2]
        n = face_normal(positions[ia], positions[ib], positions[ic])
        for i in (ia, ib, ic):
            q = acc[i]; q[0] += n[0]; q[1] += n[1]; q[2] += n[2]
    group = {}
    for i, p in enumerate(positions):
        g = group.setdefault(tuple(p), [0.0, 0.0, 0.0]); q = acc[i]
        g[0] += q[0]; g[1] += q[1]; g[2] += q[2]
    out = []
    for p in positions:
        x, y, z = group[tuple(p)]; l = math.sqrt(x * x + y * y + z * z)
        out.append((x / l, y / l, z / l) if l > 0.0 else (0.0, 0.0, 0.0))
    return out
