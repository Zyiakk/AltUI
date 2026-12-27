"""The game has only chest and waist morphs (Female_Morph_Breasts / Female_Morph_Waist); Makeup_Save.Hip and the
mirror's OptionRow_Hip are unused remnants. AltUI 1.1.0 showed a hip slider that changed nothing (Steam comment
2026-09-17). The UI must not offer it any more; the Hip field stays in S_Snapshot so 1.1.0 look saves still load."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
from strings import STRINGS
ASSETS = os.path.join(H, "..", "..", "assets")


def asset(file, suffix):
    return next(a for a in json.load(open(os.path.join(ASSETS, file)))["assets"] if a["path"].endswith(suffix))


def widget_names(node):
    yield node["name"]
    for c in node.get("children", []): yield from widget_names(c)


class BodyRows(unittest.TestCase):
    def test_panel_has_no_hip_row(self):
        names = set(widget_names(asset("40_widgets.json", "/W_AltUI")["widget_tree"]))
        self.assertTrue({"RowBreast", "SldBreast", "RowWaist", "SldWaist"} <= names)
        self.assertEqual({n for n in names if "Hip" in n}, set())

    def test_body_values_are_breast_and_waist(self):
        fns = {f["name"]: f for f in asset("40_widgets.json", "/W_AltUI")["functions"]}
        self.assertEqual([p["name"] for p in fns["Get Body Values"]["outputs"]], ["breast", "waist"])
        self.assertEqual([p["name"] for p in fns["Set Body Values"]["inputs"]], ["breast", "waist"])

    def test_new_shape_rows(self):
        names = set(widget_names(asset("40_widgets.json", "/W_AltUI")["widget_tree"]))
        for k in ("BreastAngle", "BreastJiggle", "Nipple", "Pelvis", "LegSpacing", "GlutesAngle", "GlutesJiggle"):
            self.assertIn("SldSc" + k, names); self.assertIn("Lbl_Sc" + k, STRINGS)
        self.assertTrue({"LblScGrpBreast", "LblScGrpGlutes", "LblScGrpHead", "LblScGrpBody", "SldScHead", "SldScNeckLength", "SldScNeckThick"} <= names); self.assertIn("Lbl_ScGrpBreast", STRINGS)
        fns = {f["name"]: f for f in asset("40_widgets.json", "/W_AltUI")["functions"]}
        self.assertEqual(len(fns["Get Body Scales"]["outputs"]), 19)   # 21 factors, two retired (softness)
        self.assertFalse({"SldScBreastSoft", "SldScGlutesSoft"} & names)

    def test_follower_factors_are_padded(self):
        """A follower's record from before a new slider keeps its values: the slider's neutral value is added, the record is not ignored."""
        fns = {f["name"]: f for f in asset("50_manager_ui.json", "/BP_AltUIManager")["functions"]}
        text = json.dumps(fns["Apply Body Scales On"])
        self.assertIn("PadFloats", text); self.assertIn("Array_Add", text); self.assertNotIn("EqualEqual_IntInt", text)
        ex = fns["Apply Body Scales On"]["graph"]["exec"]   # entry -> length check -> pad -> height ...: the padded array is what gets read
        self.assertIn(["entry", "fac"], ex); self.assertIn(["fac", "spf", "pb8"], ex)
        self.assertIn(["pb20", "pa20", "srs"], ex); self.assertIn(["pb20:else", "srs"], ex)

    def test_rows_alternate(self):
        """Every second slider row on the light surface; the first one tinted again below the hint and below each group heading."""
        def order(node):
            yield node["name"]
            for c in node.get("children", []): yield from order(c)
        names = list(order(asset("40_widgets.json", "/W_AltUI")["widget_tree"]))
        js = json.dumps([f for f in asset("40_widgets.json", "/W_AltUI")["functions"] if f["name"] != "Set Body Scales Enabled"])   # that one names every stripe (its tooltip)
        tinted = None
        for n in names[names.index("BodySliders"):]:
            if n in ("LblScaleHint",) or n.startswith("LblScGrp"): tinted = True
            if n.startswith("RowBg") and n[5:] in ("Breast", "Waist") or n.startswith("RowBgSc"):
                tinted = True if tinted is None else tinted
                self.assertEqual('"%s"' % n in js, tinted, n); tinted = not tinted
        self.assertIn("RowBgBreast", names); self.assertNotIn('"RowBgWaist"', js); self.assertIn('"RowBgBreast"', js)

    def test_no_hip_string(self):
        self.assertNotIn("Lbl_Hip", STRINGS); self.assertIn("Lbl_Waist", STRINGS)

    def test_snapshot_keeps_hip_field(self):
        members = [m["name"] for m in asset("30_manager.json", "/S_Snapshot")["members"]]
        self.assertEqual(members[6:9], ["Boobs", "Waist", "Hip"])   # save compatibility with 1.1.0 AltUI_Looks.sav


if __name__ == "__main__": unittest.main()


def find(node, name):
    if node["name"] == name: return node
    for c in node.get("children", []):
        r = find(c, name)
        if r: return r


class OptionLabelsWrap(unittest.TestCase):
    """ui-test-228 4 (2026-12-15): long slider labels on the Options pages (it "Sollevamento ragdoll per scatto di rotellina",
    de "Neigung (%, 0 = aufrecht, 100 = normal)" ...) ran into the slider. They wrap now: box fixed in width, at least one row high."""
    def test_option_slider_labels_wrap(self):
        tree = asset("40_widgets.json", "/W_AltUI")["widget_tree"]
        for key in ("RagWheel", "Scroll", "FlyLean", "MiniZoom", "GroupLen"):
            box = find(tree, "Lbl%sBox" % key); lbl = find(tree, "Lbl" + key)
            self.assertIsNotNone(box, key); self.assertIsNotNone(lbl, key)
            self.assertTrue(lbl["props"].get("AutoWrapText"), key)
            self.assertNotIn("bOverride_HeightOverride", box["props"], key)
            self.assertTrue(box["props"].get("bOverride_MinDesiredHeight"), key)
