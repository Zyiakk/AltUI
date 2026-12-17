"""Jodi's Flight: Options > Fly (flight_ui.py): the seven options, saved with AltUI's settings, their rows, texts and the poll."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
import gen_manager, gen_manager_ui, gen_widgets as gw, flight_ui as flu, flight_model as fm
from strings import STRINGS, LANGS
from test_play_zoom import load, walk

# variable, type, default (the spec's table)
OPTS = (("FlyLook", "bool", "true"), ("FlyDoubleTap", "bool", None), ("FlyMouseSteer", "bool", "true"), ("FlyLooseness", "float", "75.0"),
        ("FlyLean", "float", "150.0"), ("FlyHairFloat", "bool", "true"), ("FlyClothFloat", "bool", "true"))
ROWS = ["RowFlyLook", "RowFlyDoubleTap", "HintFlyDoubleTap", "RowFlyMouseSteer", "RowFlyLooseness", "RowFlyLean", "RowFlyHairFloat", "RowFlyClothFloat"]
KEYS = ("OptCat_Fly", "Lbl_FlyLook", "Lbl_FlyDoubleTap", "Hint_FlyDoubleTap", "Lbl_FlyMouseSteer", "Lbl_FlyLooseness", "Lbl_FlyLean", "Lbl_FlyHairFloat", "Lbl_FlyClothFloat")


def fns(name="50_manager_ui.json"): return {o["name"]: o for o in walk(load(name)) if isinstance(o.get("graph"), dict) and "name" in o}


class Data(unittest.TestCase):
    def test_defaults_and_settings(self):
        rows = {m: (k, d) for m, _, k, d in gen_manager.SETTINGS}
        for v, t, d in OPTS:
            self.assertIn(v, rows, v); self.assertEqual(rows[v][0], "copy")
        for group in (flu.SG_VARS, flu.MGR_VARS):
            got = {x["name"]: x for x in group}
            for v, t, d in OPTS: self.assertEqual(got[v].get("default"), d, v)
        self.assertEqual(len([x for x in flu.MGR_VARS if x["name"] == "FlyDoubleTap"]), 1)

    def test_in_save_game_and_manager(self):
        names = set(); 
        for o in walk(load("30_manager.json")):
            for x in o.get("variables", []) if isinstance(o, dict) else []: names.add(x["name"])
        for v, _, _ in OPTS: self.assertIn(v, names, v)

    def test_ranges_are_bens(self):
        got = {k: (lo, hi, st) for k, lo, hi, st in flu.FLY_SLIDERS}
        self.assertEqual(got["FlyLooseness"], fm.RANGES["Looseness"] + (1.0,)); self.assertEqual(got["FlyLean"], fm.RANGES["LeanAll"] + (1.0,))


class Page(unittest.TestCase):
    def test_category_after_move(self):
        c = gw.OPT_CATS; self.assertEqual(c[c.index("Move") + 1], "Fly"); self.assertEqual(gw.OPT_CAT_ROWS["Fly"], ROWS)

    def test_strings(self):
        for k in KEYS: self.assertEqual(len(STRINGS[k]), len(LANGS), k); self.assertTrue(all(STRINGS[k]), k)
        self.assertEqual(STRINGS["Hint_FlyDoubleTap"][0], "Space jumps too: off by default so a quick double jump does not lift her off.")
        for k in KEYS: self.assertNotIn("…", STRINGS[k][0])   # the font has no such glyph in en
        for pin, widget, key in (("flylook", "LblFlyLook", "Lbl_FlyLook"), ("flydoubletaphint", "HintFlyDoubleTap", "Hint_FlyDoubleTap"), ("flylean", "LblFlyLean", "Lbl_FlyLean"),
                                 ("flyclothfloat", "LblFlyClothFloat", "Lbl_FlyClothFloat")):
            self.assertIn((pin, widget), gw.PANEL_TEXTS); self.assertIn((pin, key), gen_manager_ui.PANEL_STRINGS)

    def test_widgets_and_panel_functions(self):
        w = fns("40_widgets.json")
        for fnname in ("Set Fly Options", "Get Fly Options"): self.assertIn(fnname, w)
        outs = [p["name"] for p in w["Get Fly Options"]["outputs"]]
        self.assertEqual(outs, [k.lower() for k in flu.FLY_CHECKS] + ["flylooseness", "flylean"])
        txt = open(os.path.join(H, "..", "..", "assets", "40_widgets.json")).read()
        for n in ("RowFlyLook", "RowFlyDoubleTap", "RowFlyMouseSteer", "RowFlyLooseness", "RowFlyLean", "RowFlyHairFloat", "RowFlyClothFloat", "HintFlyDoubleTap", "SldFlyLean", "ValFlyLooseness"):
            self.assertIn('"%s"' % n, txt, n)


class Wiring(unittest.TestCase):
    def test_poll_applies_and_saves(self):
        g = fns()["Poll Fly Options"]["graph"]; nodes = {n["id"]: n for n in g["nodes"]}
        for v in flu.FLY_CHECKS:
            s = next(i for i, n in nodes.items() if n.get("kind") == "set" and n.get("var") == v)
            a = next(i for i, n in nodes.items() if n.get("function") == "Apply Flight" and any(s in ch and i in ch and ch.index(i) == ch.index(s) + 1 for ch in g["exec"]))
            self.assertTrue(any(a in ch and ch.index(a) + 1 < len(ch) and nodes[ch[ch.index(a) + 1]].get("function") == "Save Settings" for ch in g["exec"]), v)
        fs = [n.get("function") for n in nodes.values()]
        self.assertIn("Range Value", fs); self.assertIn("Save Settings Soon", fs); self.assertGreaterEqual(fs.count("Apply Flight"), 6)

    def test_rebuild_and_tick_call_them(self):
        f = fns(); calls = lambda name: [n.get("function") for n in f[name]["graph"]["nodes"]]
        self.assertIn("Rebuild Fly Options", calls("Rebuild Options Body"))
        self.assertIn("Set Fly Options", calls("Rebuild Fly Options")); self.assertIn("Range Slider", calls("Rebuild Fly Options"))
        tick = next(n for n in walk(load("50_manager_ui.json")) if isinstance(n.get("nodes"), list) and any(x.get("function") == "Poll Fly Options" for x in n["nodes"]))
        self.assertTrue(any(x.get("function") == "Poll Map Options" for x in tick["nodes"]))


CTX_KEYS = ["Menu_Fly%s%s" % (n, s) for n in ("Look", "Steer", "Tap", "Float") for s in ("On", "Off")] + ["Menu_FlyMore", "Quick_FlySteer"]


class ContextMenu(unittest.TestCase):
    def test_right_click_opens_fly_menu_left_click_unchanged(self):
        f = fns(); g = f["On Link Context"]["graph"]; b = {n["id"]: n for n in g["nodes"]}
        self.assertEqual(b["isf"]["in"]["B"], "NavFly"); self.assertEqual(b["fcm"]["function"], "Fly Context Menu")
        self.assertIn(["b:else", "bf", "fcm"], g["exec"]); self.assertIn(["bf:else", "oma"], g["exec"])
        self.assertIn(("NavFly", "Fly Toggle", None), gen_manager_ui.MENU_ACTIONS)   # left click

    def test_menu_actions_reach_their_functions(self):
        acts = {a: fn for a, fn, _ in gen_manager_ui.MENU_ACTIONS}
        for a, fn in (("FlyCtxLook", "Toggle Fly Look"), ("FlyCtxSteer", "Toggle Fly Steer"), ("FlyCtxTap", "Toggle Fly Tap"), ("FlyCtxFloat", "Toggle Fly Float"), ("FlyCtxMore", "Open Fly Options")):
            self.assertEqual(acts[a], fn); self.assertIn(fn, fns())
        txt = json.dumps(fns()["Fly Context Menu"]["graph"])
        for a in ("FlyCtxLook", "FlyCtxSteer", "FlyCtxTap", "FlyCtxFloat", "QuickCtx", "FlyCtxMore", "Cancel"): self.assertIn(a, txt)

    def test_toggles_apply_and_save(self):
        f = fns()
        for name, v in (("Toggle Fly Look", "FlyLook"), ("Toggle Fly Steer", "FlyMouseSteer"), ("Toggle Fly Tap", "FlyDoubleTap"), ("Toggle Fly Float", "FlyHairFloat")):
            g = f[name]["graph"]; calls = [n.get("function") for n in g["nodes"]]
            self.assertIn("Apply Flight", calls); self.assertIn("Save Settings", calls); self.assertTrue(any(n.get("var") == v for n in g["nodes"]), name)
        self.assertTrue(any(n.get("var") == "FlyClothFloat" for n in f["Toggle Fly Float"]["graph"]["nodes"]))
        self.assertTrue(any(n.get("function") == "BooleanAND" for n in f["Toggle Fly Float"]["graph"]["nodes"]))

    def test_strings(self):
        for k in CTX_KEYS:
            self.assertEqual(len(STRINGS[k]), len(LANGS), k); self.assertTrue(all(STRINGS[k]), k); self.assertNotIn("\u2026", "".join(STRINGS[k]))
        import strings_fr, strings_ja, strings_ko, strings_pt, strings_it
        for m in (strings_fr, strings_ja, strings_ko, strings_pt, strings_it):
            d = next(v for k, v in vars(m).items() if isinstance(v, dict) and "Lbl_FlyLook" in v)
            for k in CTX_KEYS: self.assertTrue(d.get(k), (m.__name__, k))

    def test_value_texts_are_whole_numbers(self):
        for name in ("Rebuild Fly Options", "Poll Fly Options"):
            fs = [n.get("function") for n in fns()[name]["graph"]["nodes"]]
            self.assertIn("Round", fs); self.assertIn("Conv_IntToString", fs); self.assertNotIn("Conv_FloatToString", fs)
            self.assertEqual(fs.count("Concat_StrStr"), 1)   # only Lean gets " %"


if __name__ == "__main__": unittest.main()
