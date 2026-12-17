import os, sys, unittest, math, shutil, json, tempfile
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "scripts"), os.path.dirname(__file__)]
SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "..", "scripts")
from uasset_pkg import Package
import skelmesh_read as sr
import facefield as ff
import meshfixture


def frame():
    m = sr.read_mesh(Package.from_bytes(*meshfixture.sphere_head())); return m, ff.HeadFrame.from_mesh(m)


class Fields(unittest.TestCase):
    def test_order(self):
        o = ff.load_order()
        self.assertEqual(o[0], {"area": "Eyes", "kind": "Size", "lids": True, "open": False, "since": 1})
        self.assertEqual(ff.morph_names(o[0]), ("AUIFace_Eyes_Size_Pos", "AUIFace_Eyes_Size_Neg"))
        self.assertEqual(len({ff.morph_names(e) for e in o}), len(o))

    def test_since(self):
        self.assertEqual(ff.load_order()[0]["since"], 1)
        o = ff.load_order(os.path.join(os.path.dirname(__file__), "fixtures", "face_since"))
        self.assertEqual([e["since"] for e in o], [1, 2])

    def test_lid_close_validated(self):
        d = tempfile.mkdtemp()
        try:
            e = {"area": "Eyes", "kind": "Shape"}
            base = {"area": "Eyes", "kind": "Shape", "pos": [], "neg": []}
            def put(extra):
                with open(os.path.join(d, "Eyes_Shape.json"), "w") as fh:
                    json.dump(dict(base, **extra), fh)
            put({"lid_close": {"pos": "x"}})
            self.assertRaises(ff.FieldError, ff.load_field, e, d)
            put({"lid_close": {"pos": 99.0, "neg": 0}})
            self.assertRaises(ff.FieldError, ff.load_field, e, d)
            put({"lid_close": {"pos": 7.0, "neg": -3}})
            self.assertEqual(ff.load_field(e, d)["lid_close"]["neg"], -3)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_move_falls_off_smoothly(self):
        _, f = frame(); f.scale = (1.0, 1.0, 1.0); f.mid_z = 0.0
        a = [{"center": [0, 5, 0], "radius": 2.0, "mirror": False, "move": [0, 1, 0]}]
        d = ff.evaluate(a, f, [(0, 5, 0), (0, 6, 0), (0, 7, 0), (0, 8, 0)])
        self.assertAlmostEqual(d[0][1], 1.0); self.assertAlmostEqual(d[2][1], 0.0); self.assertTrue(0 < d[1][1] < 1)
        self.assertEqual(d[3], (0.0, 0.0, 0.0))

    def test_mirror(self):
        _, f = frame(); f.scale = (1.0, 1.0, 1.0); f.mid_z = 0.0
        a = [{"center": [0, 5, 3], "radius": 1.0, "move": [0, 0, 1]}]
        d = ff.evaluate(a, f, [(0, 5, 3), (0, 5, -3)])
        self.assertAlmostEqual(d[0][2], 1.0); self.assertAlmostEqual(d[1][2], -1.0)

    def test_scale_and_rotate(self):
        _, f = frame(); f.scale = (1.0, 1.0, 1.0); f.mid_z = 0.0
        d = ff.evaluate([{"center": [0, 0, 0], "radius": 100.0, "mirror": False, "scale": [2, 2, 2]}], f, [(1, 0, 0)])
        self.assertAlmostEqual(d[0][0], 1.0, places=3)
        d = ff.evaluate([{"center": [0, 0, 0], "radius": 100.0, "mirror": False, "rotate": {"axis": [0, 1, 0], "deg": 90}}], f, [(1, 0, 0)])
        self.assertAlmostEqual(math.dist((1 + d[0][0], d[0][1], d[0][2]), (0, 0, -1)), 0.0, places=2)

    def test_bone_share(self):
        """An anchor with "bone" acts by the point's skin weight on that bone ("!" = 1 - weight): Lips_Open parts the
        touching lips by the jaw bone Mouth."""
        _, f = frame(); f.scale = (1.0, 1.0, 1.0); f.mid_z = 0.0
        a = [{"center": [0, 0, 0], "radius": 100.0, "mirror": False, "move": [-1, 0, 0], "bone": "Mouth"},
             {"center": [0, 0, 0], "radius": 100.0, "mirror": False, "move": [1, 0, 0], "bone": "!Mouth"}]
        d = ff.evaluate(a, f, [(0, 0, 0), (0, 0, 0)], lambda b: [0.0, 1.0] if b == "Mouth" else None)
        self.assertAlmostEqual(d[0][0], 1.0); self.assertAlmostEqual(d[1][0], -1.0)
        with self.assertRaises(ff.FieldError):
            ff.evaluate(a, f, [(0, 0, 0)])

    def test_head_scale_moves_anchor(self):
        _, f = frame(); f.mid_z = 0.0; f.scale = (2.0, 2.0, 2.0)
        d = ff.evaluate([{"center": [0, 5, 0], "radius": 1.0, "mirror": False, "move": [0, 1, 0]}], f, [(0, 10, 0), (0, 5, 0)])
        self.assertAlmostEqual(d[0][1], 2.0); self.assertEqual(d[1], (0.0, 0.0, 0.0))

    def test_mask(self):
        m, f = frame(); lod = m.lods[0]; mk = ff.mask(m, lod, f, lids=False)
        hi = max(range(len(lod.positions)), key=lambda i: lod.positions[i][2]); lo = min(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        self.assertAlmostEqual(mk[hi], 1.0); self.assertLess(mk[lo], 0.5)
        ml = ff.mask(m, lod, f, lids=True)
        eye = next(i for i, w in enumerate(lod.weights) if m.bones.index("Eye_L") in w)
        self.assertLess(ml[eye], mk[eye])

    def test_check_flags_far_moves_and_outside(self):
        m, f = frame(); lod = m.lods[0]; mk = ff.mask(m, lod, f, lids=False)
        lo = min(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        self.assertTrue(any("outside" in e for e in ff.check(lod, f, {lo: (0, 0, 1.0)}, [0.0] * len(mk), False)))
        hi = max(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        self.assertTrue(any("max" in e for e in ff.check(lod, f, {hi: (0, 0, 9.0)}, mk, False)))
        self.assertTrue(any("nothing" in e for e in ff.check(lod, f, {}, mk, False)))

    def test_lid_move_mirrors(self):
        _, f = frame(); f.scale = (1.0, 1.0, 1.0); f.mid_z = 0.0
        a = [{"center": list(f.bones["Eye_L"]), "radius": 2.0, "move": [0, 0, -0.5], "scale": [1.2, 1.2, 1.2],
              "rotate": {"axis": [0, 1, 0], "deg": 10}}]
        l, r = ff.lid_move(a, f, None, "L"), ff.lid_move(a, f, None, "R")
        self.assertAlmostEqual(l["move"][2], -0.5); self.assertAlmostEqual(r["move"][2], 0.5)
        self.assertAlmostEqual(l["grow"], 0.2); self.assertAlmostEqual(r["grow"], 0.2)
        self.assertAlmostEqual(l["roll"], 10.0); self.assertAlmostEqual(r["roll"], -10.0)
        self.assertEqual(l["close"], 0.0)
        self.assertEqual(ff.lid_move(a, f, None, "L", close=7.0)["close"], 7.0)
        self.assertEqual(ff.lid_move(a, f, None, "R", close=7.0)["close"], 7.0)

    def test_check_seam_split(self):
        m, f = frame(); lod = m.lods[0]; mk = ff.mask(m, lod, f, lids=False)
        hi = max(range(len(lod.positions)), key=lambda i: lod.positions[i][2])
        twins = [i for i, p in enumerate(lod.positions) if p == lod.positions[hi]]
        self.assertGreater(len(twins), 1)
        self.assertTrue(any("seam split" in e for e in ff.check(lod, f, {hi: (0.5, 0, 0)}, mk, False)))
        self.assertEqual(ff.check(lod, f, {i: (0.5, 0, 0) for i in twins}, mk, False), [])


if __name__ == "__main__":
    unittest.main()


class Pyz(unittest.TestCase):
    """facefield inside a single-file app (.pyz) finds face/ also when the pyz is started through a "../" path."""
    def test_relative_pyz_path(self):
        import subprocess, zipapp
        root = os.path.join(os.path.dirname(__file__), "..", "..", "build", "face", "test_pyz")   # not /tmp (RAM)
        shutil.rmtree(root, ignore_errors=True)
        app = os.path.join(root, "app"); os.makedirs(os.path.join(app, "face")); os.makedirs(os.path.join(root, "sub"))
        shutil.copy(os.path.join(SCRIPTS, "facefield.py"), app)
        fix = os.path.join(os.path.dirname(__file__), "fixtures", "face")
        for f in ("order.json", "Nose_Length.json"):
            shutil.copy(os.path.join(fix, f), os.path.join(app, "face"))
        with open(os.path.join(app, "__main__.py"), "w") as fh:
            fh.write("import facefield as ff\no = ff.load_order()\n"
                     "print(len(o), [ff.load_field(e) is not None for e in o])\n")
        zipapp.create_archive(app, os.path.join(root, "t.pyz"))
        try:
            r = subprocess.run([sys.executable, os.path.join("..", "t.pyz")], cwd=os.path.join(root, "sub"),
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), "2 [True, False]")     # Eyes_Spacing has no file: None, not an error
        finally:
            shutil.rmtree(root, ignore_errors=True)
