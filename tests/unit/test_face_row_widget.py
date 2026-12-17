"""W_FaceRow: one entry of the face tab. Its tick reports a moved slider (which also ticks the box) or a flipped box
to Manager.Face Row Changed; Set State takes the manager's value without echoing it back."""
import unittest, os, json
import bp_eval
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")


def widget():
    with open(os.path.join(ASSETS, "40_widgets.json")) as f:
        for a in json.load(f)["assets"]:
            if a.get("path") == "/Game/Mod/AltUI/W_FaceRow": return a
    raise AssertionError("W_FaceRow missing")


class FaceRow(unittest.TestCase):
    def test_functions(self):
        names = {f["name"] for f in widget()["functions"]}
        self.assertTrue({"Init", "Set State", "Slider Pos", "Slider Value", "Update Look", "Tick", "Compute Colors"} <= names)

    def test_tick_reports(self):
        tk = next(f for f in widget()["functions"] if f["name"] == "Tick")["graph"]
        rep = [n for n in tk["nodes"] if n.get("function") == "Face Row Changed"]
        self.assertEqual(len(rep), 1)
        moved = [n for n in tk["nodes"] if n.get("function") == "Set State" and n["in"].get("fixed") == "true"]
        self.assertEqual(len(moved), 1)   # a moved slider ticks the box


    def test_shape_mode(self):
        a = widget(); names = {f["name"] for f in a["functions"]}
        self.assertTrue({"Mark Shape", "Set Support Tip"} <= names)
        vs = {v["name"]: v for v in a["variables"]}
        self.assertEqual(vs["Shape"]["type"], "bool"); self.assertEqual(vs["SupportTip"]["type"], "text")
        ms = next(f for f in a["functions"] if f["name"] == "Mark Shape")["graph"]
        hid = [n for n in ms["nodes"] if n.get("function") == "SetVisibility"]
        self.assertEqual([n["in"]["InVisibility"] for n in hid], ["Hidden"])
        # Mark Shape(since): the slider's first face morph version, kept for Apply Body Support (face shape v2)
        sig = next(f for f in a["functions"] if f["name"] == "Mark Shape"); self.assertEqual([(p["name"], p["type"]) for p in sig["inputs"]], [("since", "int")])
        self.assertEqual(vs["Since"]["type"], "int")
        self.assertTrue([n for n in ms["nodes"] if n.get("kind") == "set" and n.get("var") == "Since" and n["in"]["Since"] == "@entry.since"])
        # a moved slider of a shape row reports fixed = |v| >= 0.005
        tk = next(f for f in a["functions"] if f["name"] == "Tick")["graph"]
        ge = [n for n in tk["nodes"] if n.get("function") == "GreaterEqual_FloatFloat" and n["in"].get("B") == "0.005"]; self.assertEqual(len(ge), 1)
        self.assertTrue([n for n in tk["nodes"] if n.get("function") == "Set State" and n["in"].get("fixed") == "@%s.ReturnValue" % ge[0]["id"]])
        # Set Supported reads SupportTip; Update Look shows the value of a shape row
        su = next(f for f in a["functions"] if f["name"] == "Set Supported")["graph"]
        self.assertTrue([n for n in su["nodes"] if n.get("kind") == "get" and n.get("var") == "SupportTip"])
        ul = next(f for f in a["functions"] if f["name"] == "Update Look")["graph"]
        self.assertTrue([n for n in ul["nodes"] if n.get("kind") == "get" and n.get("var") == "Shape"])

    def _eval(self, fname, arg, val, bipolar, rng):
        """Slider Pos / Slider Value run with bp_eval: the entry pin as a literal, Bipolar and Range as members."""
        f = next(f for f in widget()["functions"] if f["name"] == fname)
        out = f["outputs"][0]["name"]
        gr = json.loads(json.dumps(f["graph"]).replace('"@entry.%s"' % arg, '"%r"' % float(val)))
        src = next(a for a, b in gr["links"] if b == "return." + out)
        return bp_eval.Run(gr, {"Bipolar": bipolar, "Range": rng}).pin("@" + src)

    def test_range(self):
        """Range (face shape v2): a bipolar row maps -Range..+Range onto the whole bar, the centre stays 0; the default 1.0
        keeps every other row (gaze, oil, mutation) exactly as before."""
        vs = {v["name"]: v for v in widget()["variables"]}
        self.assertEqual(vs["Range"]["type"], "float"); self.assertEqual(float(vs["Range"]["default"]), 1.0)
        pos = lambda v, b=True, r=1.25: self._eval("Slider Pos", "value", v, b, r)
        val = lambda p, b=True, r=1.25: self._eval("Slider Value", "pos", p, b, r)
        self.assertAlmostEqual(pos(1.25), 1.0); self.assertAlmostEqual(pos(-1.25), 0.0); self.assertAlmostEqual(pos(0.0), 0.5)
        self.assertAlmostEqual(val(1.0), 1.25); self.assertAlmostEqual(val(0.0), -1.25); self.assertAlmostEqual(val(0.5), 0.0)
        self.assertAlmostEqual(val(pos(0.37)), 0.37); self.assertAlmostEqual(val(pos(-1.1)), -1.1)
        # Range 1.0: the old mapping (bipolar -1..1, plain 0..1)
        for v in (-1.0, -0.5, 0.0, 0.25, 1.0): self.assertAlmostEqual(pos(v, True, 1.0), (v + 1.0) * 0.5)
        for v in (0.0, 0.3, 1.0): self.assertAlmostEqual(pos(v, False, 1.0), v); self.assertAlmostEqual(val(v, False, 1.0), v)
        for p in (0.0, 0.25, 0.75, 1.0): self.assertAlmostEqual(val(p, True, 1.0), p * 2.0 - 1.0)
        # the value shows as N % from Value x 100: 1.25 -> "125 %" (no clamp at 100)
        ul = next(f for f in widget()["functions"] if f["name"] == "Update Look")["graph"]
        self.assertFalse([n for n in ul["nodes"] if n.get("function") in ("FClamp", "FMin", "FMax")])


if __name__ == "__main__":
    unittest.main()
