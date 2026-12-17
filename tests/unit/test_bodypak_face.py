import os, sys, unittest, tempfile, json, shutil
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "scripts"), os.path.dirname(__file__)]
import realmods, bodypak, morphwrite as mw, facemorph
from pakio import open_pak
from uasset_pkg import Package
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "build", "face", "test")   # not /tmp (RAM)

def _write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def _dump(path, obj):
    _write(path, json.dumps(obj))



def morphs(pak):
    pk = open_pak(pak); k = next(k for k in pk.files if k.lstrip("/") == "Female.uasset")
    return mw.read_morphs(Package.from_bytes(pk.read(k), pk.read(k[:-7] + ".uexp"))), set(pk.files)


def face_version(pak):
    pk = open_pak(pak)
    return facemorph.table_version(pk.read("/Face_Morphs.uasset"), pk.read("/Face_Morphs.uexp"))


@unittest.skipUnless(realmods.have("Jodithicctest4_P.pak"), "Thicc not in the store")
class Thicc(unittest.TestCase):
    def test_convert_adds_face(self):
        os.makedirs(OUT, exist_ok=True)
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceT", out_dir=OUT, force=True)
        self.assertEqual(log["face"]["status"], "ok")
        m, files = morphs(out)
        self.assertEqual(len([n for n in m if n.startswith("AUIFace_")]), 2 * log["face"]["sliders"])
        self.assertIn("Face_Morphs.uasset", {f.lstrip("/") for f in files})

    def test_version_0_without_morphs_else_current(self):
        """0 morphs (no field files) -> Face_Morphs Version 0 (sliders stay greyed); a field -> FACE_VERSION."""
        d = os.path.join(OUT, "nofields"); os.makedirs(d, exist_ok=True)
        _dump(os.path.join(d, "order.json"), {"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}]}]})
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceV0", out_dir=OUT, force=True, face_dir=d)
        self.assertEqual((log["face"]["status"], log["face"]["morphs"]), ("ok", 0))
        self.assertEqual(face_version(out), 0)

    def test_no_face(self):
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceN", out_dir=OUT, force=True, face=False)
        self.assertEqual(log["face"]["status"], "skipped"); self.assertEqual(morphs(out)[0], {})
        self.assertNotIn("Face_Morphs.uasset", {f.lstrip("/") for f in morphs(out)[1]})

    def test_keep_abp_has_no_face(self):
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceK", out_dir=OUT, force=True, keep_abp=True)
        self.assertEqual((log["face"]["status"], log["face"]["reason"]), ("skipped", "--keep-abp"))

    def test_convert_with_fields_writes_morphs(self):
        """Synthetic fields (a real-size nose push) on a real mesh: morphs written, table version 1, chip verified."""
        d = os.path.join(OUT, "fields"); os.makedirs(d, exist_ok=True)
        _dump(os.path.join(d, "order.json"), {"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}]}]})
        _dump(os.path.join(d, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, 0.4, 0]}],
                   "neg": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, -0.3, 0]}]})
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceF", out_dir=OUT, force=True, face_dir=d)
        self.assertEqual(log["face"]["status"], "ok", log["face"]); self.assertEqual(log["face"]["sliders"], 1)
        m, _ = morphs(out)
        self.assertEqual(sorted(m), ["AUIFace_Nose_Length_Neg", "AUIFace_Nose_Length_Pos"])
        self.assertGreater(len(m["AUIFace_Nose_Length_Pos"][0].deltas), 10)
        self.assertEqual(face_version(out), facemorph.FACE_VERSION)


    def test_field_without_effect_listed(self):
        """One field outside the head: status ok, the other slider written with FACE_VERSION, the idle one named in the line;
        --add-face on the result then sees it as up to date."""
        d = os.path.join(OUT, "fields_idle"); os.makedirs(d, exist_ok=True)
        _dump(os.path.join(d, "order.json"), {"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}, {"kind": "Width"}]}]})
        _dump(os.path.join(d, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, 0.4, 0]}],
                   "neg": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, -0.3, 0]}]})
        _dump(os.path.join(d, "Nose_Width.json"), {"area": "Nose", "kind": "Width", "note": "test: outside the head",
                   "pos": [{"center": [3, 300, 0], "radius": 2.5, "mirror": False, "move": [0, 0, 0.4]}],
                   "neg": [{"center": [3, 300, 0], "radius": 2.5, "mirror": False, "move": [0, 0, -0.3]}]})
        out, log = bodypak.convert(realmods.find("Jodithicctest4_P.pak"), name="BodyAltUI_FaceI", out_dir=OUT, force=True, face_dir=d)
        self.assertEqual(log["face"]["status"], "ok", log["face"])
        self.assertEqual(bodypak.face_line(log["face"]), "face shape morphs: 2 sliders (version %d), no effect on this head: Nose_Width"
                         % facemorph.FACE_VERSION)
        m, _ = morphs(out)
        self.assertEqual(sorted(m), ["AUIFace_Nose_Length_Neg", "AUIFace_Nose_Length_Pos"])
        self.assertEqual(face_version(out), facemorph.FACE_VERSION)
        self.assertEqual(bodypak.add_face(out, face_dir=d)["status"], "skipped")


class Lines(unittest.TestCase):
    def test_no_effect_sliders(self):
        rep = facemorph.report(sliders=30, no_effect=["AUIFace_Nose_Width_Pos", "AUIFace_Nose_Width_Neg", "AUIFace_Lips_Open_Pos"])
        self.assertEqual(bodypak.face_line(rep), "face shape morphs: 30 sliders (version %d), no effect on this head: "
                         "Lips_Open (+), Nose_Width" % facemorph.FACE_VERSION)
        self.assertEqual(bodypak.face_line(facemorph.report(sliders=30)), "face shape morphs: 30 sliders (version %d)" % facemorph.FACE_VERSION)

    def test_failed_sliders_line(self):
        rep = facemorph.report(sliders=40, no_effect=["AUIFace_Nose_Width_Pos", "AUIFace_Nose_Width_Neg"], failed=["AUIFace_Lips_Height_Neg"])
        self.assertEqual(bodypak.face_line(rep), "face shape morphs: 40 sliders (version %d), no effect on this head: Nose_Width; "
                         "warning: left out, self-check failed on this head: Lips_Height (-)" % facemorph.FACE_VERSION)

    def test_add_face_unreadable_fields_is_one_line(self):
        """A broken order.json: a failed report (main prints one line, exit 1), no traceback."""
        if not realmods.have("BodyAltUI_JodiHD.pak"):
            self.skipTest("JodiHD chip not in the store")
        d = os.path.join(OUT, "fields_broken"); os.makedirs(d, exist_ok=True)
        _write(os.path.join(d, "order.json"), "{not json")
        p = os.path.join(OUT, "BodyAltUI_JodiHD3.pak"); shutil.copy2(realmods.find("BodyAltUI_JodiHD.pak"), p)
        rep = bodypak.add_face(p, face_dir=d)
        self.assertEqual(rep["status"], "failed"); self.assertIn("not readable", rep["reason"])


@unittest.skipUnless(realmods.have("BodyAltUI_JodiHD.pak"), "JodiHD chip not in the store")
class AddFace(unittest.TestCase):
    def test_add_face_to_converted_chip(self):
        os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, "BodyAltUI_JodiHD.pak"); shutil.copy2(realmods.find("BodyAltUI_JodiHD.pak"), p)
        for x in (p + ".bak",):
            if os.path.exists(x): os.remove(x)
        rep = bodypak.add_face(p)
        self.assertEqual(rep["status"], "ok"); self.assertTrue(os.path.exists(p + ".bak"))
        m, _ = morphs(p); self.assertIn("Face_Smile", m)
        self.assertEqual(len(m), 21 + 2 * rep["sliders"])                 # 0 sliders until the field files exist (tasks 6-9)
        self.assertEqual(face_version(p), facemorph.FACE_VERSION if rep["morphs"] else 0)   # 0 morphs -> Version 0 (inert sliders stay greyed)
        self.assertEqual(bodypak.add_face(p)["status"], "skipped")        # second time: already there, same version

    def test_new_fields_rebuild_from_backup(self):
        """A chip with face morphs whose field set changed is rebuilt from the .bak, not stacked."""
        d = os.path.join(OUT, "fields_hd"); os.makedirs(d, exist_ok=True)
        _dump(os.path.join(d, "order.json"), {"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}]}]})
        _dump(os.path.join(d, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, 0.4, 0]}],
                   "neg": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, -0.3, 0]}]})
        p = os.path.join(OUT, "BodyAltUI_JodiHD2.pak"); shutil.copy2(realmods.find("BodyAltUI_JodiHD.pak"), p)
        if os.path.exists(p + ".bak"): os.remove(p + ".bak")
        self.assertEqual(bodypak.add_face(p, face_dir=d)["status"], "ok")
        synth = morphs(p)[0]
        self.assertIn("AUIFace_Nose_Length_Pos", synth)
        rep = bodypak.add_face(p)                                           # repo fields: different set -> rebuilt
        self.assertEqual(rep["status"], "ok", rep)
        m, _ = morphs(p)
        self.assertEqual(len([n for n in m if not n.startswith("AUIFace_")]), 21)
        self.assertEqual(len([n for n in m if n.startswith("AUIFace_")]), 2 * rep["sliders"])
        if "AUIFace_Nose_Length_Pos" in m:                                  # the repo has its own Nose_Length: not the synthetic one
            self.assertNotEqual(m["AUIFace_Nose_Length_Pos"][0].deltas, synth["AUIFace_Nose_Length_Pos"][0].deltas)

    def test_older_version_is_stale(self):
        """Face shape v2: a chip whose Face_Morphs version is below FACE_VERSION counts as stale even with the same morph
        names and is rebuilt from its .bak (like missing morphs); afterwards it carries FACE_VERSION and is up to date."""
        from unittest import mock
        self.assertGreaterEqual(facemorph.FACE_VERSION, 2)
        d = os.path.join(OUT, "fields_old"); os.makedirs(d, exist_ok=True)
        _dump(os.path.join(d, "order.json"), {"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}]}]})
        _dump(os.path.join(d, "Nose_Length.json"), {"area": "Nose", "kind": "Length", "note": "test",
                   "pos": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, 0.4, 0]}],
                   "neg": [{"center": [3, 10, 0], "radius": 2.5, "mirror": False, "move": [0, -0.3, 0]}]})
        p = os.path.join(OUT, "BodyAltUI_JodiHD3.pak"); shutil.copy2(realmods.find("BodyAltUI_JodiHD.pak"), p)
        if os.path.exists(p + ".bak"): os.remove(p + ".bak")
        old = facemorph.FACE_VERSION - 1
        with mock.patch.object(facemorph, "FACE_VERSION", old):
            self.assertEqual(bodypak.add_face(p, face_dir=d)["status"], "ok")
        self.assertEqual(face_version(p), old)
        rep = bodypak.add_face(p, face_dir=d)                               # same field set, older version -> rebuilt
        self.assertEqual(rep["status"], "ok", rep); self.assertTrue(rep["from_backup"])
        self.assertEqual(face_version(p), facemorph.FACE_VERSION)
        self.assertEqual([n for n in morphs(p)[0] if n.startswith("AUIFace_")], facemorph.expected_names(d))
        self.assertEqual(bodypak.add_face(p, face_dir=d)["status"], "skipped")


if __name__ == "__main__":
    unittest.main()
