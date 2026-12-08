"""Options > Groups: drawers / group chips can be switched off; Options > Map: minimap hidden in the camera modes;
actions "Clean Jodi" / "Dry Jodi" (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_options_cats import graph, after, calls
from strings import STRINGS, LANGS
import gen_manager, gen_widgets as gw, gen_manager_ui as ui


def by_id(g): return {n["id"]: n for n in g["nodes"]}
def wfn(name): return graph("40_widgets.json", name)
def js(g): return json.dumps(g)


class Drawers(unittest.TestCase):
    def test_data(self):
        rows = {m for m, _, _, _ in gen_manager.SETTINGS}; self.assertLessEqual({"DrawersHidden", "DrawerKept"}, rows)
        self.assertIn("RowDrawers", gw.OPT_CAT_ROWS["Groups"]); self.assertEqual(len(STRINGS["Lbl_Drawers"]), len(LANGS))

    def test_bar_hidden_and_not_built(self):
        g = mgr_graph("Rebuild Drawer Bar"); b = by_id(g)
        self.assertEqual(b["dwh_v"]["function"], "Set Drawer Bar Visible"); self.assertEqual(b["dwh_v"]["in"]["visible"], "@dwh_n.ReturnValue")
        self.assertEqual(b["dwh_b"]["in"]["Condition"], "@dwh_n.ReturnValue")
        self.assertIn("cl", after(g, "dwh_b")); self.assertNotIn("cl", after(g, "dwh_b:else"))

    def test_hide_keeps_the_drawer_and_shows_default(self):
        g = mgr_graph("Set Drawers Hidden"); b = by_id(g)
        self.assertEqual(b["kp"]["in"], {"DrawerKept": "@gcd.CurrentDrawer"}); self.assertEqual(b["z0"]["in"], {"CurrentDrawer": "0"})
        self.assertEqual(b["rs"]["in"], {"CurrentDrawer": "@gkp.DrawerKept"})
        self.assertIn(["entry", "bh", "kp", "z0", "sh"], g["exec"]); self.assertIn(["bh:else", "rs", "zk", "sh"], g["exec"])
        self.assertEqual([c for c in g["exec"] if c[0] == "sh"][0], ["sh", "sv", "rf", "rb", "rc"])

    def test_option_roundtrip(self):
        self.assertIn("@gv.drawers", js(mgr_graph("Poll Options"))); self.assertTrue(calls(mgr_graph("Poll Options"), "Set Drawers Hidden"))
        self.assertIn("OptDrawers", js(wfn("Get Option Values"))); self.assertIn("OptDrawers", js(wfn("Set Option Checks")))

    def test_widget(self):
        g = wfn("Set Drawer Bar Visible"); self.assertEqual(len(calls(g, "SetVisibility")), 2); self.assertIn("DrawerTabs", js(g))


class Chips(unittest.TestCase):
    def test_data(self):
        self.assertIn("ChipsHidden", {m for m, _, _, _ in gen_manager.SETTINGS})
        self.assertEqual(gw.OPT_CAT_ROWS["Groups"][-2:], ["RowDrawers", "RowChips"]); self.assertEqual(len(STRINGS["Lbl_Chips"]), len(LANGS))

    def test_three_chip_areas_follow(self):
        for name, many in (("Rebuild SubTabs", "gt1"), ("Rebuild Look Chips", "gt1"), ("Rebuild Manage Chips", "many")):
            b = by_id(mgr_graph(name))
            self.assertEqual(b[many]["function"], "BooleanAND", name); self.assertEqual(b[many]["in"]["B"], "@chh_n.ReturnValue", name)
            self.assertEqual(b[many + "0"]["function"], "Greater_IntInt", name); self.assertEqual(b["chh_n"]["in"], {"A": "@chh_g.ChipsHidden"}, name)

    def test_clothes_box_collapses(self):
        b = by_id(mgr_graph("Rebuild SubTabs")); self.assertEqual(b["chh_v"]["function"], "Set SubTabs Visible")
        self.assertEqual(b["chh_v"]["in"]["visible"], "@chh_n.ReturnValue")
        self.assertEqual(len(calls(wfn("Set SubTabs Visible"), "SetVisibility")), 2)

    def test_hiding_clears_every_filter(self):
        g = mgr_graph("Set Chips Hidden"); b = by_id(g)
        for i, v in (("cg", "CurrentGroup"), ("lg", "LookGroup"), ("mg", "ManageGroup")): self.assertEqual(b[i]["in"], {v: "None"})
        for f in ("Clear Chip Search", "Clear Look Chip Search", "Clear Manage Chip Search"): self.assertTrue(calls(g, f), f)
        hid = after(g, "bh"); self.assertLessEqual({"cg", "lg", "mg"}, hid); self.assertNotIn("cg", after(g, "bh:else"))
        for f in ("Rebuild SubTabs", "Rebuild Look Chips", "Rebuild List", "Save Settings"): self.assertTrue(calls(g, f), f)

    def test_only_this_group_needs_the_chips(self):
        g = mgr_graph("On Item Context"); b = by_id(g)
        self.assertEqual(b["chh_b"]["in"]["Condition"], "@chh_n.ReturnValue"); self.assertIn("chh_b", after(g, "bog"))

    def test_rows_greyed(self):
        g = wfn("Set Chip Opts Enabled"); self.assertEqual(len(calls(g, "SetIsEnabled")), 2); self.assertEqual(len(calls(g, "SetRenderOpacity")), 2)
        self.assertIn("RowChipSearch", js(g)); self.assertIn("RowChipH", js(g))
        self.assertTrue(calls(mgr_graph("Set Chips Hidden"), "Set Chip Opts Enabled")); self.assertTrue(calls(mgr_graph("Rebuild Options"), "Set Chip Opts Enabled"))


MINI_MODES = (("Free", "hidefree", 1), ("Photo", "hidephoto", 2), ("Rag", "hiderag", 3))


class MiniModes(unittest.TestCase):
    def test_data(self):
        import navmap as nm
        for k, _, _ in MINI_MODES:
            self.assertIn(("MiniIn" + k, "bool", None), nm._PERSIST); self.assertEqual(len(STRINGS["Lbl_MiniHide" + k]), len(LANGS))
        rows = gw.OPT_CAT_ROWS["Map"]; i = rows.index("RowMiniOn")
        self.assertEqual(rows[i + 1:i + 4], ["RowMiniHideFree", "RowMiniHidePhoto", "RowMiniHideRag"])

    def test_tick_hides_per_mode(self):
        g = mgr_graph("Mini Tick"); b = by_id(g)
        for k, _, mode in MINI_MODES:
            self.assertEqual(b["mm_is%d" % mode]["in"]["B"], str(mode)); self.assertEqual(b["mm_n%d" % mode]["in"], {"A": "@mm_g%d.MiniIn%s" % (mode, k)})
        self.assertEqual(b["mm_ph"]["function"], "BooleanOR"); self.assertEqual(b["mm_ph"]["in"], {"A": "@mm_is2.ReturnValue", "B": "@mm_gp.MiniGamePhoto"})
        self.assertEqual(b["mm_ipm"]["function"], "Is In Photo Mode"); self.assertEqual(b["mm_sp"]["in"], {"MiniGamePhoto": "@mm_ipm.yes"})
        self.assertIn(["entry", "mm_z", "mm_zu", "mm_cgs", "mm_ipm", "mm_sp", "mm_uiv", "mm_su", "bsh"], g["exec"]); self.assertIn(["mm_cgs:CastFailed", "bsh"], g["exec"])   # no TKA game state: not in its photo mode
        self.assertEqual(b["mm_h2"]["in"], {"A": "@mm_ph.ReturnValue", "B": "@mm_n2.ReturnValue"})
        self.assertEqual(b["show"]["in"]["B"], "@mm_vis.ReturnValue"); self.assertEqual(b["mm_vis"]["function"], "Not_PreBool")

    def test_goes_with_the_games_hud(self):
        # "Hide / show the game's UI" (Show UI(false)) hides the minimap too - except in the photo mode, which hides the HUD itself
        b = by_id(mgr_graph("Mini Tick")); self.assertEqual(b["mm_uiv"]["function"], "Is UI Visible"); self.assertEqual(b["mm_su"]["in"], {"MiniUiOff": "@mm_nuv.ReturnValue"})
        self.assertEqual(b["mm_uh"]["in"], {"A": "@mm_guo.MiniUiOff", "B": "@mm_nph.ReturnValue"}); self.assertEqual(b["mm_nph"]["in"], {"A": "@mm_ph.ReturnValue"})
        self.assertEqual(b["mm_hu"]["function"], "BooleanOR"); self.assertEqual(b["mm_vis"]["in"], {"A": "@mm_hu.ReturnValue"})

    def test_tick_runs_while_paused(self):
        # the photo mode pauses the game: without the tick there the minimap kept its state from before (play test 2026-11-22)
        eg = next(x for x in json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json")))["assets"] if x["path"].endswith("/BP_AltUIManager"))["event_graph"]
        b = by_id(eg); self.assertEqual(b["tpzm"]["function"], "Mini Tick"); self.assertIn("tpzm", after(eg, "tpzt"))
        self.assertNotIn("tpzm", after(eg, "tbpz:else"))

    def test_hidden_wins_over_the_options_page(self):
        # Options > Map shows the minimap behind the panel (onmap), but a mode that hides it wins: show = ... AND not hidden
        b = by_id(mgr_graph("Mini Tick")); self.assertEqual(b["show"]["function"], "BooleanAND"); self.assertEqual(b["show"]["in"]["B"], "@mm_vis.ReturnValue")

    def test_panel_counts_as_closed_in_a_camera_mode(self):
        b = by_id(mgr_graph("Mini Tick")); self.assertEqual(b["mm_cam"]["function"], "NotEqual_IntInt")
        self.assertEqual(b["npo"]["in"], {"A": "@mm_npc.ReturnValue", "B": "@onmap.ReturnValue"})
        self.assertEqual(b["mm_npc"]["in"], {"A": "@npo0.ReturnValue", "B": "@mm_cam.ReturnValue"})

    def test_options_roundtrip(self):
        s, p = js(wfn("Set Map Options")), js(mgr_graph("Poll Map Options")); r = by_id(mgr_graph("Rebuild Map Options"))
        for k, pin, _ in MINI_MODES:
            self.assertIn("OptMiniHide" + k, s); self.assertIn("@gv." + pin, p); self.assertIn("MiniIn" + k, p)
            self.assertEqual(r["smo"]["in"][pin], "@mm_n%s.ReturnValue" % k)

    def test_rows_greyed_without_minimap(self):
        g = wfn("Set Mini Mode Opts Enabled"); self.assertEqual(len(calls(g, "SetIsEnabled")), 3)
        for f in ("Rebuild Map Options", "Poll Map Options"): self.assertTrue(calls(mgr_graph(f), "Set Mini Mode Opts Enabled"), f)


class CleanDry(unittest.TestCase):
    def test_actions_listed(self):
        for k, key in (("cleanjodi", "Quick_CleanJodi"), ("dryjodi", "Quick_DryJodi")):
            self.assertIn(k, ui.QUICK_FIXED); self.assertEqual(ui.QUICK_FIXED_TEXT[k], key); self.assertIn(k, ui.QUICK_FIXED_ICON)
            self.assertEqual(len(STRINGS[key]), len(LANGS))
        r = mgr_graph("Run Quick Item"); self.assertTrue(calls(r, "Clean Jodi")); self.assertTrue(calls(r, "Dry Jodi"))

    def test_links_bottom_left_on_the_appearance_page(self):
        g = mgr_graph("Rebuild Status"); b = by_id(g)
        self.assertEqual(b["sl_is"]["in"], {"A": "@sl_pg.Page", "B": "Look"}); self.assertEqual(b["sl_c"]["function"], "Clear Status Left")
        self.assertEqual([b["sl_i%d" % i]["in"]["action"] for i in (0, 1)], ["CleanJodi", "DryJodi"])
        on = after(g, "sl_b"); self.assertLessEqual({"sl_a0", "sl_a1", "bbd"}, on); off = after(g, "sl_b:else"); self.assertNotIn("sl_a0", off); self.assertIn("bbd", off)
        self.assertIn("sl_c", after(g, "clr"))   # cleared on every page
        acts = {a: f for a, f, _ in ui.MENU_ACTIONS}; self.assertEqual((acts["CleanJodi"], acts["DryJodi"]), ("Clean Jodi", "Dry Jodi"))
        for k in ("Btn_CleanJodi", "Btn_DryJodi"): self.assertEqual(len(STRINGS[k]), len(LANGS))
        self.assertIn(("StatusLeft", gw.W_TXT), gw.THEME_REFRESH)

    def test_clean_only_takes_the_blood_off(self):
        g = mgr_graph("Clean Jodi"); b = by_id(g)
        self.assertEqual(b["cbs"]["function"], "Change Body Scars"); self.assertEqual(b["cbs"]["in"]["Value"], "0.0")
        self.assertNotIn("Wanna Shower", js(g)); self.assertNotIn("Wet", js(g))

    def test_dry_skin_and_story_hair(self):
        g = mgr_graph("Dry Jodi"); b = by_id(g)
        self.assertEqual(b["ws"]["function"], "Wet Skin"); self.assertEqual(b["ws"]["in"]["wet"], "false")
        self.assertEqual(b["hw"]["function"], "Change Hair Wet State"); self.assertEqual(b["hw"]["in"]["wet"], "false")
        self.assertIn("hw", after(g, "ws")); self.assertNotIn("Wanna Shower", js(g))
        # only with wet hair: the game's dry branch puts the saved hairstyle on again (internal design notes)
        self.assertEqual(b["bwh"]["in"]["Condition"], "@gwh.is wet hair"); self.assertIn("hw", after(g, "bwh")); self.assertNotIn("hw", after(g, "bwh:else"))


if __name__ == "__main__": unittest.main()
