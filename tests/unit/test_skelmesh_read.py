import os, sys, unittest, math
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "scripts"), os.path.dirname(__file__)]
from uasset_pkg import Package
import skelmesh_read as sr
import morphwrite as mw
import meshfixture


class Sphere(unittest.TestCase):
    def test_round_trip_is_byte_identical(self):
        ua, ux = meshfixture.sphere_head()
        self.assertEqual(Package.from_bytes(ua, ux).write(), (ua, ux))

    def test_reads_all_lods(self):
        m = sr.read_mesh(Package.from_bytes(*meshfixture.sphere_head(lods=2)))
        self.assertEqual(len(m.lods), 2)
        self.assertGreater(len(m.lods[0].positions), len(m.lods[1].positions))
        for lod in m.lods:
            self.assertEqual(len(lod.indices) % 3, 0)
            self.assertTrue(all(abs(sum(w.values()) - 1.0) < 0.01 for w in lod.weights))
            self.assertTrue(all(abs(math.sqrt(sum(c * c for c in n)) - 1.0) < 0.02 for n in lod.normals))

    def test_head_transform(self):
        m = sr.read_mesh(Package.from_bytes(*meshfixture.sphere_head()))
        _, t = sr.bone_component_transforms(m)[m.bones.index("head")]
        self.assertAlmostEqual(t[2], meshfixture.HEAD_Z, places=3)

    def test_two_lod_morph(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head(lods=2)); m = sr.read_mesh(pkg)
        lods = [mw.MorphLod([(0, (0.0, 0.0, 1.0), (0.0, 0.0, 0.0))], len(l.positions), [0]) for l in m.lods]
        mw.add_morphs(pkg, [("AUIFace_T_Pos", lods)])
        self.assertEqual(len(mw.read_morphs(Package.from_bytes(*pkg.write()))["AUIFace_T_Pos"]), 2)

    def test_normal_delta_of_a_bump(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head()); lod = sr.read_mesh(pkg).lods[0]
        top = max(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        nd = mw.normal_deltas(lod, {top: (0.0, 0.0, 0.0)})
        self.assertTrue(all(abs(c) < 1e-6 for v in nd.values() for c in v))
        nd = mw.normal_deltas(lod, {top: (3.0, 0.0, 0.0)})
        self.assertGreater(max(abs(c) for v in nd.values() for c in v), 0.05)


class Validation(unittest.TestCase):
    def pkg(self): return Package.from_bytes(*meshfixture.sphere_head(lods=2))

    def check(self, specs, text):
        pkg = self.pkg(); before = pkg.write()
        with self.assertRaises(ValueError) as cm: mw.add_morphs(pkg, specs)
        self.assertIn(text, str(cm.exception)); self.assertEqual(pkg.write(), before)

    def test_wrong_lod_count(self):
        self.check([("M", [mw.MorphLod([(0, (0, 0, 1.0), (0, 0, 0))], 1, [0])])], "LODs")

    def test_index_out_of_range(self):
        ns = [len(l.positions) for l in sr.read_mesh(self.pkg()).lods]
        lods = [mw.MorphLod([(n, (0, 0, 1.0), (0, 0, 0))], n, [0]) for n in ns]
        self.check([("M", lods)], "outside")

    def test_duplicate_index(self):
        ns = [len(l.positions) for l in sr.read_mesh(self.pkg()).lods]
        lods = [mw.MorphLod([(0, (0, 0, 1.0), (0, 0, 0))] * 2, n, [0]) for n in ns]
        self.check([("M", lods)], "duplicate")


class Truncated(unittest.TestCase):
    def test_truncated_exports_raise_only_mesh_format_error(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head()); xi = sr.mesh_export(pkg); full = pkg.exports[xi].data
        for cut in range(len(full) - 1, 0, -max(1, len(full) // 400)):
            pkg.exports[xi].data = full[:cut]
            try: sr.read_mesh(pkg)
            except sr.MeshFormatError: pass

    def test_bad_bone_name_index(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head()); xi = sr.mesh_export(pkg)
        pkg.names = pkg.names[:2]
        with self.assertRaises(sr.MeshFormatError): sr.read_mesh(pkg)


class SphereDetails(unittest.TestCase):
    """Beyond the brief: the fixture's own promises and the reader's details."""

    def setUp(self):
        self.m = sr.read_mesh(Package.from_bytes(*meshfixture.sphere_head(lods=2)))

    def test_bones_sections_uv(self):
        m = self.m
        self.assertEqual(m.bones, meshfixture.BONES)
        l0, l1 = m.lods
        self.assertEqual((len(l0.positions), len(l1.positions)), (17 * 25, 9 * 13))
        for lod in m.lods:
            s = lod.sections[0]
            self.assertEqual((s.material, s.first_index, s.triangles), (0, 0, len(lod.indices) // 3))
            self.assertEqual(len(lod.uv0), len(lod.positions))
            self.assertTrue(all(0.0 <= u <= 1.0 and 0.0 <= v <= 1.0 for u, v in lod.uv0))
            self.assertEqual(max(lod.indices) + 1, len(lod.positions))
        self.assertGreater(m.lods_end, m.lods[1].offsets["end"] - 1)

    def test_weights_follow_the_brief(self):
        lod = self.m.lods[0]; b = self.m.bones
        used = set(k for w in lod.weights for k in w)
        self.assertEqual(used, {b.index(x) for x in ("head", "neck_01", "Eye_L", "Eye_R")})
        bottom = min(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        self.assertGreater(lod.weights[bottom].get(b.index("neck_01"), 0), 0.5)
        for i, w in enumerate(lod.weights):
            if b.index("Eye_L") in w: self.assertGreater(lod.positions[i][0], 0)    # Jodi's left = component +X
            if b.index("Eye_R") in w: self.assertLess(lod.positions[i][0], 0)

    def test_head_frame_like_the_game(self):
        M, t = sr.bone_component_transforms(self.m)[self.m.bones.index("head")]
        col = lambda k: tuple(round(M[r][k], 6) for r in range(3))
        self.assertEqual(col(0), (0.0, 0.0, 1.0))     # head +X = up
        self.assertEqual(col(1), (0.0, 1.0, 0.0))     # head +Y = front
        self.assertEqual(col(2), (-1.0, 0.0, 0.0))    # head +Z = Jodi's right = component -X

    def test_stored_normals_point_out_and_match_computed(self):
        lod = self.m.lods[0]; c = (0.0, 0.0, meshfixture.HEAD_Z)
        calc = sr.vertex_normals(lod.positions, lod.indices)
        for p, n, k in zip(lod.positions, lod.normals, calc):
            out = [a - b for a, b in zip(p, c)]
            self.assertGreater(sum(a * b for a, b in zip(out, n)), 0)
            self.assertGreater(sum(a * b for a, b in zip(n, k)), 0.97)

    def test_vertex_normals_average_equal_positions(self):
        lod = self.m.lods[0]; n = sr.vertex_normals(lod.positions, lod.indices)
        seam = [i for i in range(len(lod.positions)) if lod.positions[i] == lod.positions[25 * 8]]
        self.assertGreater(len(seam), 1)
        self.assertTrue(all(n[i] == n[seam[0]] for i in seam))

    def test_vertex_colours_are_read(self):
        ua, ux = meshfixture.sphere_head(lods=2, colors=True)
        self.assertEqual(Package.from_bytes(ua, ux).write(), (ua, ux))
        m = sr.read_mesh(Package.from_bytes(ua, ux))
        self.assertEqual([len(l.positions) for l in m.lods], [len(l.positions) for l in self.m.lods])
        self.assertIn("colors", m.lods[1].offsets)

    def test_broken_lod_names_the_offset(self):
        ua, ux = meshfixture.sphere_head(lods=2)
        pkg = Package.from_bytes(ua, ux); xi = sr.mesh_export(pkg); e = pkg.exports[xi]
        p = self.m.lods[1].offsets["start"] + 6                  # bInlined of LOD 1
        e.data = e.data[:p] + b"\0\0\0\0" + e.data[p + 4:]
        with self.assertRaisesRegex(sr.MeshFormatError, r"LOD 1 not inlined \(at \d+\)"):
            sr.read_mesh(pkg)

    def test_normal_deltas_reach_neighbours_only(self):
        lod = self.m.lods[0]
        v = 25 * 8 + 5                                            # a vertex on the equator
        nd = mw.normal_deltas(lod, {v: tuple(0.5 * c for c in lod.normals[v])})
        self.assertIn(v, nd)
        moved = [i for i, d in nd.items() if max(abs(c) for c in d) > 1e-4]
        far = [i for i in moved if math.dist(lod.positions[i], lod.positions[v]) > 4.0]
        self.assertEqual(far, [])
        self.assertGreater(len(moved), 4)


if __name__ == "__main__":
    unittest.main()
