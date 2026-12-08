"""A piece of clothing moved to another slot, per piece also worn there (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_options_cats import graph, after, calls
from strings import STRINGS, LANGS
import gen_manager, gen_manager_ui as ui, slotmove as sm


def by_id(g): return {n["id"]: n for n in g["nodes"]}
def js(g): return json.dumps(g)


class Data(unittest.TestCase):
    def test_file(self):
        self.assertEqual(gen_manager.SLOTMOVE_SLOT, "AltUI_SlotOverrides")
        a = next(x for x in json.load(open(os.path.join(H, "..", "..", "assets", "30_manager.json")))["assets"] if x["path"] == gen_manager.SG_SLOTMOVE)
        self.assertEqual({v["name"] for v in a["variables"]}, {"Slots", "Worn"})

    def test_load_keeps_only_slots_of_the_type_table(self):
        g = mgr_graph("Sm Load"); b = by_id(g)
        self.assertEqual(b["ok"]["function"], "Array_Contains"); self.assertEqual(b["ok"]["in"]["TargetArray"], "@rn.OutRowNames")
        self.assertIn("add", after(g, "bok")); self.assertNotIn("add", after(g, "bok:else"))

    def test_lookups(self):
        b = by_id(mgr_graph("Ov Wear Slot")); self.assertEqual(b["both"]["function"], "BooleanAND")
        self.assertEqual(b["both"]["in"], {"A": "@fs.ReturnValue", "B": "@fw.ReturnValue"})
        b = by_id(mgr_graph("Wear Slot")); self.assertEqual(b["only"]["in"], {"A": "@fo.ReturnValue", "B": "@nw.ReturnValue"})   # listed only: the original slot
        self.assertEqual(b["sel"]["in"]["bPickA"], "@only.ReturnValue")

    def test_catalog_lists_the_piece_in_its_new_slot(self):
        g = mgr_graph("Catalog Begin"); b = by_id(g)
        self.assertEqual(b["sm_f"]["in"]["TargetMap"], "@sm_g.SmSlot"); self.assertEqual(b["sm_b"]["in"]["Condition"], "@sm_f.ReturnValue")
        self.assertEqual(b["sm_ai"]["in"]["Value"], "@sm_f.Value"); self.assertEqual(b["sm_ao"]["in"]["TargetMap"], "@sm_go.SmOrig")
        self.assertIn("madd", after(g, "sm_b:else")); self.assertNotIn("madd", after(g, "sm_b"))
        self.assertIn("sm_ld", after(g, "entry")); self.assertIn("SmOrig", gen_manager.CAT_CLEARED)
        # the per-slot lists take the same slot (editor test 2026-11-23: they read the table again and kept a moved piece in its old list)
        b = by_id(mgr_graph("Catalog Rows")); self.assertEqual(b["so_is"]["function"], "Item Slot"); self.assertEqual(b["sslot"]["in"], {"TmpName": "@so_is.slot"})


class Wearing(unittest.TestCase):
    def test_wear_kept_wears_in_the_given_slot(self):
        g = mgr_graph("Wear Kept"); b = by_id(g)
        self.assertEqual(b["sm_ne"]["in"], {"A": "@entry.slot", "B": "None"}); self.assertEqual(b["sm_b"]["in"]["Condition"], "@sm_ne.ReturnValue")
        mv = after(g, "sm_b"); self.assertLessEqual({"sm_hs", "sm_w", "sm_rh", "sm_rt"}, mv)
        self.assertEqual(b["sm_to"]["function"], "Take Off Slot All"); self.assertEqual(b["sm_to"]["in"]["slot"], "@entry.slot")
        self.assertNotIn("sm_to", after(g, "sm_bk"))          # keep: what is worn in the slot stays
        self.assertIn("sm_rt", after(g, "sm_biw")); self.assertNotIn("sm_w", after(g, "sm_biw"))   # worn already: only the slot field
        self.assertEqual(b["sm_rt"]["in"]["slot"], "@entry.slot"); self.assertIn("bk", after(g, "sm_b:else"))   # no slot: as before

    def test_retag(self):
        g = mgr_graph("Retag Worn"); b = by_id(g); self.assertEqual(b["st"]["var"], "Type"); self.assertEqual(b["st"]["in"]["Type"], "@entry.slot")
        self.assertEqual(b["eq"]["in"]["B"], "@entry.name")

    def test_every_caller_passes_the_slot(self):
        for name in ("Wear", "Wear Queue Step", "Finish Look Follower", "Restore Multi Worn"):
            ws = [n for n in mgr_graph(name)["nodes"] if n.get("function") == "Wear Kept"]; self.assertTrue(ws, name)
            for n in ws: self.assertTrue(n["in"]["slot"].endswith(".slot"), name)

    def test_wear_logic_goes_by_the_wear_slot(self):
        for name in ("Wear", "Conflicting Slots", "Keep In Slot", "Wear Queue Step"):
            g = mgr_graph(name); self.assertTrue(calls(g, "Wear Slot"), name); self.assertFalse(calls(g, "Item Slot"), name)


class Menu(unittest.TestCase):
    def test_strings(self):
        for k in ("Menu_SlotMove", "Menu_SlotWorn", "Menu_SlotReset", "Tip_SlotOrig"): self.assertEqual(len(STRINGS[k]), len(LANGS), k)

    def test_row_in_the_piece_menu_and_routing(self):
        self.assertIn('"Slm:Sub"', js(mgr_graph("On Item Context")))
        g = mgr_graph("On Menu Action"); b = by_id(g); self.assertEqual(b["slm_p"]["in"]["InPrefix"], "Slm:"); self.assertIn("slm_a", after(g, "bslm")); self.assertTrue(calls(g, "Sm Menu Action"))

    def test_submenu_rows(self):
        g = mgr_graph("Sm Submenu"); s = js(g)
        for a in ("Slm:S:", "Slm:Worn", "Slm:Reset"): self.assertIn(a, s)
        b = by_id(g); self.assertEqual(b["fe"]["in"]["Array"], "@gsl.Slots")          # a row per slot, in the order of the slot bar
        self.assertIn("r_w_a", after(g, "bmv")); self.assertNotIn("r_w_a", after(g, "bmv:else"))   # "also wear" / "original" only for a moved piece

    def test_actions(self):
        g = mgr_graph("Sm Menu Action")
        for f in ("Sm Submenu", "Sm Move", "Sm Set Worn", "Sm Reset", "Close Menu"): self.assertTrue(calls(g, f), f)
        g = mgr_graph("Sm Move"); b = by_id(g)
        self.assertIn("rm", after(g, "bsame")); self.assertIn("add", after(g, "bsame:else"))   # back to the table's slot = no entry
        g = mgr_graph("Sm Reset"); self.assertEqual(len(calls(g, "Map_Remove")), 3)   # SmSlot, SmWorn, the file
        g = mgr_graph("Sm Changed")
        for f in ("Sm Save", "Build Catalog", "Sm Rewear", "Refresh State", "Drawer Rebuild Clothes"): self.assertTrue(calls(g, f), f)

    def test_rewear_only_a_worn_piece(self):
        g = mgr_graph("Sm Rewear"); self.assertIn("to", after(g, "bw")); self.assertNotIn("to", after(g, "bw:else")); self.assertTrue(calls(g, "Wear"))

    def test_tooltip_names_the_original_slot(self):
        self.assertIn("Tip_SlotOrig", js(mgr_graph("Item Tip"))); self.assertIn("SmOrig", js(mgr_graph("Item Tip")))


class Usage(unittest.TestCase):
    def test_a_moved_piece_counts_as_use_of_its_mod(self):
        self.assertIn("Usage_SlotMove", ui.USAGE_CATS); self.assertEqual(len(STRINGS["Usage_SlotMove"]), len(LANGS))
        g = mgr_graph("Scan Usage"); b = by_id(g); self.assertEqual(b["sm_ks"]["in"]["TargetMap"], "@sm_g.SmSlot"); self.assertEqual(b["sm_ua"]["in"]["kind"], "item")
        self.assertIn("sm_ua", after(g, "sm_fe")); self.assertIn("wk", after(g, "sm_fe:Completed"))


class AfterLoad(unittest.TestCase):
    def test_restore(self):
        g = mgr_graph("Restore Slot Moves"); b = by_id(g)
        self.assertTrue(calls(g, "Sm Load")); self.assertTrue(calls(g, "Loaded Worn")); self.assertTrue(calls(g, "Retag Worn"))
        wk = next(n for n in g["nodes"] if n.get("function") == "Wear Kept"); self.assertEqual(wk["in"]["keep"], "true")   # next to the others: all were worn together when the list was saved; self.assertTrue(wk["in"]["slot"].endswith(".slot"))
        self.assertNotIn(wk["id"], after(g, "bany:else"))            # no moved piece in the list: nothing is touched

    def test_called_after_restore_multi_worn(self):
        s = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json"))))
        self.assertGreaterEqual(s.count('"function": "Restore Slot Moves"'), 2)

    def test_follower_gets_its_slots(self):
        g = mgr_graph("Sm Look Slots"); self.assertTrue(calls(g, "Ov Wear Slot")); self.assertIn("SmTmpMap", js(g))
        fa = next(x for x in json.load(open(os.path.join(H, "..", "..", "assets", "29b_follower.json")))["assets"] if x["path"].endswith("/BP_AltUIFollower"))
        ca = next(x for x in fa["functions"] if x["name"] == "Check Appearence")["graph"]
        self.assertIn("LookSlots", js(ca)); self.assertTrue([n for n in ca["nodes"] if n.get("function") == "Retag Worn"])
        self.assertIn("LookSlots", {v["name"] for v in fa["variables"]})


if __name__ == "__main__": unittest.main()
