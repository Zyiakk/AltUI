import os, sys, json, shutil, tempfile, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "scripts"), os.path.dirname(__file__)]
from uasset_pkg import Package
import facemorph, morphwrite as mw, meshfixture
import uasset_datatable as udt
FIX = os.path.join(os.path.dirname(__file__), "fixtures", "face")

def _write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def _dump(path, obj):
    _write(path, json.dumps(obj))



class Build(unittest.TestCase):
    def test_sphere(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head(lods=2))
        rep = facemorph.build(pkg, FIX)
        self.assertEqual(rep["status"], "ok"); self.assertEqual(rep["skipped"], ["Eyes_Spacing"])
        m = mw.read_morphs(Package.from_bytes(*pkg.write()))
        self.assertEqual(sorted(m), ["AUIFace_Nose_Length_Neg", "AUIFace_Nose_Length_Pos"])
        self.assertEqual(len(m["AUIFace_Nose_Length_Pos"]), 2)
        self.assertTrue(all(rep["checks"][k] == [] for k in rep["checks"]))

    def test_failed_side_is_left_out(self):
        """face_bad: the + side moves 9 cm (self-check error), the - side is fine: the chip is ok, only the - morph is
        written, the + morph is listed in "failed" with its messages kept."""
        pkg = Package.from_bytes(*meshfixture.sphere_head())
        rep = facemorph.build(pkg, os.path.join(FIX, "..", "face_bad"))
        self.assertEqual(rep["status"], "ok", rep); self.assertEqual(rep["morphs"], 1)
        self.assertEqual(rep["failed"], ["AUIFace_Nose_Length_Pos"]); self.assertTrue(rep["checks"]["AUIFace_Nose_Length_Pos"])
        self.assertEqual(rep["checks"]["AUIFace_Nose_Length_Neg"], [])
        self.assertEqual(sorted(mw.read_morphs(Package.from_bytes(*pkg.write()))), ["AUIFace_Nose_Length_Neg"])

    def test_all_failed_leaves_mesh(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        shutil.copy(os.path.join(FIX, "order.json"), d)
        _dump(os.path.join(d, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
               "pos": [{"center": [0, 9, 0], "radius": 3, "mirror": False, "move": [0, 9, 0]}],
               "neg": [{"center": [0, 9, 0], "radius": 3, "mirror": False, "move": [0, -9, 0]}]})
        pkg = Package.from_bytes(*meshfixture.sphere_head()); before = pkg.write()
        rep = facemorph.build(pkg, d)
        self.assertEqual(rep["status"], "failed"); self.assertIn("max", rep["reason"]); self.assertEqual(pkg.write(), before)
        self.assertEqual(rep["failed"], ["AUIFace_Nose_Length_Pos", "AUIFace_Nose_Length_Neg"]); self.assertEqual(rep["lid_rows"], {})

    def test_table_members(self):
        self.assertEqual(facemorph.member_internal(0, "Version")[:10], "Version_2_")


class Details(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); shutil.copy(os.path.join(FIX, "order.json"), self.tmp)
        shutil.copy(os.path.join(FIX, "Nose_Length.json"), self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_deltas_forward_in_component_space(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head())
        self.assertEqual(facemorph.build(pkg, FIX)["morphs"], 2)
        m = mw.read_morphs(Package.from_bytes(*pkg.write()))
        pos = m["AUIFace_Nose_Length_Pos"][0]
        top = max(pos.deltas, key=lambda d: d[1][1])
        self.assertGreater(top[1][1], 0.5); self.assertLess(abs(top[1][2]), 0.05)       # head +Y = component +Y
        self.assertEqual(pos.num_base_verts, len(pos.deltas)); self.assertEqual(pos.sections, [0])
        self.assertLess(min(d[1][1] for d in m["AUIFace_Nose_Length_Neg"][0].deltas), -0.3)
        self.assertEqual([d[0] for d in pos.deltas], sorted(d[0] for d in pos.deltas))

    def test_seam_duplicates_get_one_delta(self):
        """Co-located vertices with different mask values (skin weights) must still move together (no torn seam)."""
        import collections, skelmesh_read as sr, facefield as ff
        pkg = Package.from_bytes(*meshfixture.sphere_head())
        lod = sr.read_mesh(pkg).lods[0]
        at = collections.defaultdict(list)
        for v, p in enumerate(lod.positions):
            at[tuple(p)].append(v)
        seams = [g for g in at.values() if len(g) > 1]
        self.assertTrue(seams)
        _dump(os.path.join(self.tmp, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",   # wide: reaches the seam
                   "pos": [{"center": [0, 0, 0], "radius": 400, "mirror": False, "move": [0, 0.8, 0]}],
                   "neg": [{"center": [0, 0, 0], "radius": 400, "mirror": False, "move": [0, -0.5, 0]}]})
        real = ff.mask
        def skewed(*a, **k):
            m = list(real(*a, **k))
            for g in seams:
                for u in g[1:]:
                    m[u] *= 0.5
            return m
        ff.mask = skewed
        try:
            self.assertEqual(facemorph.build(pkg, self.tmp)["status"], "ok")
        finally:
            ff.mask = real
        pos = {d[0]: d[1] for d in mw.read_morphs(Package.from_bytes(*pkg.write()))["AUIFace_Nose_Length_Pos"][0].deltas}
        checked = 0
        for g in seams:
            if any(u in pos for u in g):
                checked += 1
                for u in g:
                    self.assertEqual(pos.get(u), pos.get(g[0]))
        self.assertGreater(checked, 0)

    def test_lid_rows(self):
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), {"area": "Eyes", "kind": "Spacing", "note": "test",
                   "pos": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, 0.4]}],
                   "neg": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, -0.4]}]})
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["status"], "ok", rep); self.assertEqual(rep["skipped"], [])
        self.assertEqual(sorted(rep["lid_rows"]), ["AUIFace_Eyes_Spacing_Neg", "AUIFace_Eyes_Spacing_Pos"])
        row = rep["lid_rows"]["AUIFace_Eyes_Spacing_Pos"]
        self.assertEqual(sorted(row), ["LidCloseL", "LidCloseR", "LidGrowL", "LidGrowR", "LidMoveL", "LidMoveR", "LidRollL", "LidRollR"])
        self.assertGreater(row["LidMoveR"][2], 0.1); self.assertLess(row["LidMoveL"][2], -0.1)   # mirrored: apart

    def test_lid_close_rows(self):
        field = {"area": "Eyes", "kind": "Spacing", "note": "test", "lid_close": {"pos": 7.0, "neg": -3.0},
                 "pos": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, 0.4]}],
                 "neg": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, -0.4]}]}
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), field)
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["status"], "ok", rep)
        p, n = rep["lid_rows"]["AUIFace_Eyes_Spacing_Pos"], rep["lid_rows"]["AUIFace_Eyes_Spacing_Neg"]
        self.assertEqual((p["LidCloseL"], p["LidCloseR"], n["LidCloseL"], n["LidCloseR"]), (7.0, 7.0, -3.0, -3.0))
        del field["lid_close"]
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), field)
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["lid_rows"]["AUIFace_Eyes_Spacing_Pos"]["LidCloseL"], 0.0)

    def test_field_without_effect_is_left_out(self):
        """A field that moves nothing on this head (here: far outside it) is a warning: that slider's morphs are not
        written and listed in no_effect, the other sliders are written, status ok."""
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), {"area": "Eyes", "kind": "Spacing", "note": "test",
                   "pos": [{"center": [0, 300, 0], "radius": 2, "move": [0, 0, 0.4]}],
                   "neg": [{"center": [0, 300, 0], "radius": 2, "move": [0, 0, -0.4]}]})
        pkg = Package.from_bytes(*meshfixture.sphere_head(lods=2))
        rep = facemorph.build(pkg, self.tmp)
        self.assertEqual(rep["status"], "ok", rep); self.assertEqual((rep["sliders"], rep["morphs"]), (2, 2))
        self.assertEqual(rep["no_effect"], ["AUIFace_Eyes_Spacing_Pos", "AUIFace_Eyes_Spacing_Neg"])
        self.assertEqual(rep["checks"]["AUIFace_Eyes_Spacing_Pos"], [])
        self.assertEqual(sorted(mw.read_morphs(Package.from_bytes(*pkg.write()))), ["AUIFace_Nose_Length_Neg", "AUIFace_Nose_Length_Pos"])

    def test_nothing_moves_anywhere_fails(self):
        _dump(os.path.join(self.tmp, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [0, 300, 0], "radius": 2, "mirror": False, "move": [0, 0.4, 0]}],
                   "neg": [{"center": [0, 300, 0], "radius": 2, "mirror": False, "move": [0, -0.4, 0]}]})
        pkg = Package.from_bytes(*meshfixture.sphere_head()); before = pkg.write()
        rep = facemorph.build(pkg, self.tmp)
        self.assertEqual(rep["status"], "failed"); self.assertEqual(pkg.write(), before)

    def test_error_next_to_no_effect(self):
        """An error on one side (here: moves too far) next to a field without effect: only the good side is written."""
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), {"area": "Eyes", "kind": "Spacing", "note": "test",
                   "pos": [{"center": [0, 300, 0], "radius": 2, "move": [0, 0, 0.4]}],
                   "neg": [{"center": [0, 300, 0], "radius": 2, "move": [0, 0, -0.4]}]})
        shutil.copy(os.path.join(FIX, "..", "face_bad", "Nose_Length.json"), self.tmp)
        pkg = Package.from_bytes(*meshfixture.sphere_head())
        rep = facemorph.build(pkg, self.tmp)
        self.assertEqual(rep["status"], "ok", rep); self.assertEqual(rep["failed"], ["AUIFace_Nose_Length_Pos"])
        self.assertEqual(rep["no_effect"], ["AUIFace_Eyes_Spacing_Pos", "AUIFace_Eyes_Spacing_Neg"])
        self.assertEqual(sorted(mw.read_morphs(Package.from_bytes(*pkg.write()))), ["AUIFace_Nose_Length_Neg"])

    def test_failed_eye_side_has_no_lid_row(self):
        """A failing eye morph side gets no Face_Morphs row (Apply Face Shape On skips a morph without one: lids stay);
        the other side keeps its row."""
        _dump(os.path.join(self.tmp, "Eyes_Spacing.json"), {"area": "Eyes", "kind": "Spacing", "note": "test",
                   "pos": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, 0.4]}],
                   "neg": [{"center": [3.5, 8, 3], "radius": 3, "move": [0, 0, -9.0]}]})
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["status"], "ok", rep); self.assertEqual(rep["failed"], ["AUIFace_Eyes_Spacing_Neg"])
        self.assertEqual(sorted(rep["lid_rows"]), ["AUIFace_Eyes_Spacing_Pos"])

    def test_zero_radius_is_refused(self):
        _dump(os.path.join(self.tmp, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [0, 9, 0], "radius": [2, 0, 2], "mirror": False, "move": [0, 0.4, 0]}], "neg": []})
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["status"], "failed"); self.assertIn("radius", rep["reason"])

    def test_no_field_files(self):
        os.remove(os.path.join(self.tmp, "Nose_Length.json"))
        pkg = Package.from_bytes(*meshfixture.sphere_head()); before = pkg.write()
        rep = facemorph.build(pkg, self.tmp)
        self.assertEqual((rep["status"], rep["morphs"], rep["sliders"]), ("ok", 0, 0))
        self.assertEqual(rep["skipped"], ["Nose_Length", "Eyes_Spacing"]); self.assertEqual(pkg.write(), before)

    def test_repo_fields_load(self):
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()))   # assets/face of the repo
        self.assertIn(rep["status"], ("ok", "failed"))
        self.assertEqual(rep["version"], facemorph.FACE_VERSION)

    def test_twice_is_skipped(self):
        pkg = Package.from_bytes(*meshfixture.sphere_head())
        facemorph.build(pkg, FIX); before = pkg.write()
        rep = facemorph.build(pkg, FIX)
        self.assertEqual((rep["status"], rep["reason"]), ("skipped", "already has face morphs")); self.assertEqual(pkg.write(), before)

    def test_unreadable_mesh_is_skipped(self):
        ua, ux = meshfixture.sphere_head(); pkg = Package.from_bytes(ua, ux)
        pkg.exports[0].data = pkg.exports[0].data[:200]
        self.assertEqual(facemorph.build(pkg, FIX)["status"], "skipped")

    def test_broken_field_fails(self):
        _write(os.path.join(self.tmp, "Nose_Length.json"), '{"pos": [{"center": [0, 9, 0]}], "neg": []}')
        rep = facemorph.build(Package.from_bytes(*meshfixture.sphere_head()), self.tmp)
        self.assertEqual(rep["status"], "failed"); self.assertIn("Nose_Length", rep["reason"])


class Table(unittest.TestCase):
    def test_roundtrip(self):
        rows = {"AUIFace_Eyes_Spacing_Pos": {"LidMoveL": [0.0, 0.0, -0.4], "LidMoveR": [0.0, 0.0, 0.4], "LidGrowL": 0.1,
                                             "LidGrowR": 0.1, "LidRollL": 2.0, "LidRollR": -2.0,
                                             "LidCloseL": 6.5, "LidCloseR": -3.0}}
        ua, ux = udt.make_face_morphs_table("/Game/Mod/BodyAltUI_X", 1, rows).write()
        t = facemorph.read_table(ua, ux)
        self.assertEqual(t["Default"]["Version"], 1)
        r = t["AUIFace_Eyes_Spacing_Pos"]
        self.assertEqual(r["Version"], 0); self.assertAlmostEqual(r["LidMoveR"][2], 0.4, places=5)
        self.assertAlmostEqual(r["LidRollR"], -2.0, places=5); self.assertAlmostEqual(r["LidGrowL"], 0.1, places=5)
        self.assertAlmostEqual(r["LidCloseL"], 6.5, places=5); self.assertAlmostEqual(r["LidCloseR"], -3.0, places=5)
        self.assertEqual(r["LidCloseL"], t["AUIFace_Eyes_Spacing_Pos"]["LidCloseL"])
        self.assertEqual(facemorph.MEMBERS[-2:], [("LidCloseL", "float"), ("LidCloseR", "float")])
        self.assertEqual(facemorph.table_version(ua, ux), 1)
        pkg = Package.from_bytes(ua, ux)
        self.assertEqual(pkg.imports[3].object_name, facemorph.STRUCT_PATH)
