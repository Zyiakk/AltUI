"""Looks keep the damage of their pieces (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_options_cats import after, calls
from strings import STRINGS, LANGS
import gen_manager, gen_manager_ui as ui, gen_widgets as gw, share_format as sf


def by_id(g): return {n["id"]: n for n in g["nodes"]}
def js(g): return json.dumps(g)


class Data(unittest.TestCase):
    def test_field_is_last_and_shared(self):
        self.assertEqual(ui.SNAP_FIELDS[-2:], ["Damage", "SlotSheer"]); self.assertEqual(sf.SNAP_SCHEMA[-2:], [("Damage", "map_num"), ("SlotSheer", "map_color")])   # appended: older looks / files bring none

    def test_setting(self):
        self.assertIn(("LookDamage", "LookDamage", "copy", None), gen_manager.SETTINGS)
        self.assertIn(("lookdamage", "Lbl_LookDamage"), ui.PANEL_STRINGS); self.assertIn(("lookdamage", "LblLookDamage"), gw.PANEL_TEXTS)
        self.assertIn("RowLookDamage", gw.OPT_CAT_ROWS["General"])

    def test_texts(self):
        for k in ("Lbl_LookDamage", "Tip_LookDamage"):
            self.assertEqual(len(STRINGS[k]), len(LANGS)); self.assertTrue(all(STRINGS[k]))


class Snapshot(unittest.TestCase):
    def test_take_only_for_the_pieces_asked_for(self):
        g = mgr_graph("Take Snapshot"); b = by_id(g)
        self.assertEqual(b["sdk"]["in"], {"SnapDamageKeys": "@dww.Worn"}); self.assertIn("sdk", after(g, "bdw")); self.assertNotIn("sdk", after(g, "bdw:else"))
        self.assertEqual(b["fd"]["in"]["Array"] if "Array" in b["fd"]["in"] else list(b["fd"]["in"].values())[0], "@gdk.SnapDamageKeys")
        self.assertEqual(b["gdm"]["function"], "Get Clothes Damage"); self.assertEqual(b["dadd"]["in"]["Value"], "@gdm.damage")
        self.assertIn("kclr", after(g, "fd:Completed")); self.assertIn("sdf", after(g, "bdw"))   # both requests are used up
        self.assertEqual(b["mk"]["in"]["Damage"], "@gtd3.TmpDamage")

    def test_saved_with_the_option_only(self):
        for name in ("Add Look", "Update Look"):
            g = mgr_graph(name); b = by_id(g)
            self.assertEqual(b["bld"]["in"], {"Condition": "@gld.LookDamage"}); self.assertIn("sdw", after(g, "bld")); self.assertNotIn("sdw", after(g, "bld:else"))
            self.assertIn("ts", after(g, "sdw")); self.assertIn("ts", after(g, "bld:else")); self.assertEqual(b["sdw"]["in"], {"SnapDamageWorn": "true"})

    def test_applied_before_the_pieces_go_on(self):
        g = mgr_graph("Apply Snapshot"); b = by_id(g)
        self.assertEqual(b["sdm"]["function"], "Set Item Damage"); self.assertEqual(b["sdm"]["in"], {"name": "@fdm.Array Element", "v": "@dmf.Value"})
        self.assertIn("f1", after(g, "fdm:Completed")); self.assertIn("fdm", after(g, "rs")); self.assertNotIn("fdm", after(g, "f1"))   # before anything is taken off or put on

    def test_undo_keeps_what_the_look_sets(self):
        g = mgr_graph("Apply Look"); ch = next(c for c in g["exec"] if c[0] == "entry"); self.assertEqual(ch, ["entry", "bhd", "dk", "sdk", "ph", "bhd2", "smg", "ap"])
        self.assertEqual(by_id(g)["dk"]["in"], {"TargetMap": "@bsn.Damage"})

    def test_a_look_without_damage_goes_on_intact(self):
        g = mgr_graph("Apply Look"); b = by_id(g)
        self.assertEqual(b["sdw"]["in"], {"SnapDamageKeys": "@bsn.Worn"}); self.assertIn("ph", after(g, "sdw"))   # undo takes what the pieces had
        self.assertEqual(b["heal"]["in"], {"name": "@fw.Array Element", "v": "0.0"}); self.assertIn(["bhd2:else", "fw"], g["exec"]); self.assertNotIn("heal", after(g, "bhd2"))
        self.assertIn("ap", after(g, "fw:Completed"))
        for name in ("Undo", "Redo"):
            g = mgr_graph(name); self.assertIn("ts", after(g, "sdk")); self.assertEqual(by_id(g)["dk"]["in"], {"TargetMap": "@bt0.Damage"})

    def test_other_snapshots_ask_for_none(self):
        for name in ("Push History", "On Outfit Clicked"):
            self.assertNotIn("SnapDamage", js(mgr_graph(name)))


class Kept(unittest.TestCase):
    """Jodi's damage kept in the settings: for the main menu's figure and, by option, for the next level."""
    def test_settings(self):
        for k in ("DamagePersist", "KeptDamage"): self.assertIn((k, k, "copy", None), gen_manager.SETTINGS)
        self.assertIn(("damagepersist", "Lbl_DamagePersist"), ui.PANEL_STRINGS); self.assertIn(("damagepersist", "LblDamagePersist"), gw.PANEL_TEXTS)
        self.assertIn("RowDamagePersist", gw.OPT_CAT_ROWS["General"]); self.assertEqual(len(STRINGS["Lbl_DamagePersist"]), len(LANGS))

    def test_kept_only_when_it_differs_and_after_the_restore(self):
        g = mgr_graph("Keep Damage"); b = by_id(g)
        self.assertEqual(b["br"]["in"], {"Condition": "@gr.KeptDamageReady"}); self.assertNotIn("sk", after(g, "br:else")); self.assertNotIn("sk", after(g, "bp:else"))
        self.assertIn("sv", after(g, "bc")); self.assertNotIn("sv", after(g, "bc:else")); self.assertEqual(b["sk"]["in"], {"KeptDamage": "@pm.Save Clothes Damaged"})
        self.assertEqual(b["c0"]["in"], {"DmgChanged": "@ne.ReturnValue"}); self.assertIn("c1", after(g, "bd"))

    def test_option_off_keeps_nothing(self):
        g = mgr_graph("Keep Damage"); b = by_id(g); ch = next(c for c in g["exec"] if c[0] == "entry"); self.assertEqual(ch[:2], ["entry", "bo"])
        self.assertEqual(b["bo"]["in"], {"Condition": "@go.DamagePersist"}); self.assertNotIn("sk", after(g, "bo:else"))
        self.assertIn("clr", after(g, "bh")); self.assertNotIn("sv0", after(g, "bh:else"))   # what was kept is dropped once, then no more writes

    def test_next_level_gets_it_by_option_only(self):
        g = mgr_graph("Restore Kept Damage"); b = by_id(g)
        self.assertEqual(b["do"]["in"], {"A": "@go.DamagePersist", "B": "@none.ReturnValue"})   # and only when the level brought no damage of its own
        self.assertIn("sid", after(g, "b")); self.assertNotIn("sid", after(g, "b:else")); self.assertEqual(b["sid"]["function"], "Set Item Damage")
        for e in ("b", "b:else"): self.assertIn("rdy", after(g, e))
        self.assertEqual(b["tm"]["in"]["FunctionName"], "Keep Damage"); self.assertEqual(b["tm"]["in"]["bLooping"], "true")

    def test_hooks(self):
        ev = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json"))))
        self.assertIn('"sm_rsm", "kd_rs"', ev); self.assertIn('"ep", "kd_ep"', ev)   # level start after the game's load; the level being left
        g = mgr_graph("Find Menu Wearer"); self.assertIn("kd_md", after(g, "sm_rsm")); self.assertEqual(by_id(g)["kd_md"]["function"], "Menu Damage")
        gm = mgr_graph("Menu Damage"); m = by_id(gm); self.assertEqual(m["bo"]["in"], {"Condition": "@go.DamagePersist"}); self.assertNotIn("cd", after(gm, "bo:else"))   # the option switches the menu too
        self.assertEqual(m["cd"]["in"]["save"], "false"); self.assertEqual(m["fc"]["in"]["self"], "@gw.Wearer")


class Elsewhere(unittest.TestCase):
    def test_follower_gets_the_looks_damage(self):
        g = mgr_graph("Finish Look Follower"); self.assertIn('"damage": "@lks.Damage"', js(g)); self.assertNotIn("FolDamage0", js(g))

    def test_tooltip(self):
        g = mgr_graph("Look Date Tip"); b = by_id(g); self.assertEqual(b["dg_n"]["in"], {"TargetMap": "@dg_b.Damage"}); self.assertIn("Tip_LookDamage", js(g))


if __name__ == "__main__": unittest.main()
