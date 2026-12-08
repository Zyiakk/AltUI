"""See-through clothes (spec internal design notes, assets/gen/sheer.py): SlotSheer at
every place that carries SlotMats, the order swap -> see-through -> colour, the save entries and the material."""
import json
import os
import sys
import unittest
from tests.unit.test_slot_colors_per_save import fn_graph, calls
from tests.unit.test_fol_tab import asset

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"))
import sheer as shr
import share_format as sf


def nodes(g):
    return {n["id"]: n for n in g["nodes"]}


def all_calls(g):
    return [n.get("function") for n in g["nodes"] if n.get("kind") == "call_self"]


def ids_of(g, function):
    return [n["id"] for n in g["nodes"] if n.get("function") == function]


def follows(g, a, b):
    """Some exec chain runs node a and then node b."""
    return any(a in c and b in c and c.index(a) < c.index(b) for c in g["exec"])


def var_of(g, pin):
    return nodes(g)[pin.lstrip("@").split(".")[0]].get("var")


class Runtime(unittest.TestCase):
    def test_apply_item_colors_order(self):
        cs = [c for c in calls(fn_graph("Apply Item Colors")) if c != "Log Line"]
        self.assertEqual(cs[:2], ["Apply Item Mats On", "Apply Item Sheer On"])   # swaps, then see-through, then the colours

    def test_new_instance_never_the_games(self):
        g = fn_graph("Set Slot Sheer On"); fs = [n.get("function") for n in g["nodes"]]
        self.assertNotIn("CreateDynamicMaterialInstance", [n.get("function") for n in g["nodes"] if n.get("class", "").endswith("PrimitiveComponent")])
        mk = [n for n in g["nodes"] if n.get("function") == "CreateDynamicMaterialInstance"]
        self.assertTrue(mk and all(n["class"].endswith("KismetMaterialLibrary") for n in mk))
        self.assertIn(shr.M_SHEER, [n["in"].get("Parent") for n in mk])
        for p in shr.TEXTURES + shr.VECTORS + ("UseOrm", "Opacity", "KeepPattern"):
            self.assertIn(p, [n.get("in", {}).get("ParameterName") for n in g["nodes"]], p)
        self.assertIn("SetMaterial", fs); self.assertIn("Array_Add", fs)   # joins Materials for Color: the mirror colours it

    def test_current_material_kept_before_set_material(self):
        g = fn_graph("Set Slot Sheer On"); b = nodes(g)
        self.assertEqual(var_of(g, b["curm"]["in"]["Object"]), "SheerCur")   # GetMaterial is pure: read again after SetMaterial it would be the new one

    def test_only_shader_clothes(self):
        g = fn_graph("Set Slot Sheer On"); b = nodes(g)
        self.assertEqual(b["isc"]["in"]["B"], shr.SHADER_CLOTHES)

    def test_unsheer_puts_swap_or_game_instance_back(self):
        self.assertEqual(set(all_calls(fn_graph("Unsheer Slot On"))) & {"Set Slot Mat On", "Restore Slot Mat On"}, {"Set Slot Mat On", "Restore Slot Mat On"})

    def test_slot_entry_wins_over_piece(self):
        g = fn_graph("Sheer In"); b = nodes(g)
        self.assertEqual(b["sel"]["in"]["bPickA"], "@f1.ReturnValue")
        self.assertEqual(b["ka"]["in"]["InString"], "@kac.ReturnValue"); self.assertEqual(b["kac"]["in"]["B"], "*")

    def test_zero_amount_is_off(self):
        """0 %: the slot keeps the game's material (the translucent one lit it brighter, play test 2026-12-07)."""
        g = fn_graph("Sheer In"); b = nodes(g)
        self.assertEqual(b["ga"]["in"], {"A": "@bc.A", "B": "0.001"}); self.assertEqual(b["on"]["in"]["B"], "@gta.ReturnValue")

    def test_row_changed_undo_and_amount(self):
        g = fn_graph("Sheer Row Changed"); b = nodes(g)
        self.assertEqual(b["ph"]["function"], "Push History"); self.assertEqual(b["cl"]["in"]["Max"], str(shr.AMOUNT_MAX))
        self.assertIn(["bp2", "aic", "ss"], g["exec"]); self.assertIn(["bp2:else", "ais", "ss"], g["exec"])


class Data(unittest.TestCase):
    def test_struct_fields_appended(self):
        for path in ("/Game/Mod/AltUI/S_Snapshot", "/Game/Mod/AltUI/S_ShareOutfit", "/Game/Mod/AltUI/S_Follower"):
            self.assertEqual(asset(path)["members"][-1]["name"], "SlotSheer", path)
        self.assertEqual(sf.SNAP_SCHEMA[-1], ("SlotSheer", "map_color")); self.assertEqual(sf.OUTFIT_SCHEMA[-1], ("SlotSheer", "map_color"))

    def test_settings_hold_outfit_sheer(self):
        self.assertIn("OutfitSheer", [v["name"] for v in asset("/Game/Mod/AltUI/SG_AltUI")["variables"]])

    def test_save_prefix(self):
        self.assertEqual(shr.SAVE_PREFIX, "AltUISheer#")
        self.assertIn("Sync Save Slot Sheer", all_calls(fn_graph("Sync Save Slot Colors")))
        self.assertIn("Load Save Slot Sheer", all_calls(fn_graph("Load Save Slot Colors")))

    def test_snapshot_round_trip(self):
        mk = [n for n in fn_graph("Take Snapshot")["nodes"] if n.get("kind") == "make"][0]
        self.assertIn("SlotSheer", mk["in"])
        self.assertIn("Look Sheer", all_calls(fn_graph("Finish Apply Snapshot")))

    def test_carried_everywhere(self):
        for name, fn_ in (("Remember Outfit Colors", "OutfitSheer"), ("Outfit Slot Colors", "OutfitSheer"), ("Rekey Outfit Ids", "OutfitSheer"),
                          ("Delete Outfit In Array", "OutfitSheer"), ("Replace Outfit With Last", "OutfitSheer"), ("Share Outfit Data", "OutfitSheer"),
                          ("Share Import", "OutfitSheer"), ("Clean Snap", "CsSheer"), ("Share Look Snap", "ShLkSheer")):
            self.assertIn(fn_, [n.get("var") for n in fn_graph(name)["nodes"]], name)

    def test_followers(self):
        for name in ("Finish Look Follower", "Fol Spawn", "Fol Sync", "Fol Clothes Give", "Fol Restore Outfit"):
            g = fn_graph(name); m, h = ids_of(g, "Fol Apply Slot Mats"), ids_of(g, "Fol Apply Slot Sheer")
            self.assertTrue(h, name)
            self.assertTrue(any(follows(g, a, b) for a in m for b in h), name)

    def test_reset_material_drops_slot_entries(self):
        self.assertIn("Drop Slot Sheer", all_calls(fn_graph("Slot Reset Mat")))
        self.assertIn("Drop Slot Sheer", all_calls(fn_graph("Item Reset Mats")))
        self.assertIn("Has Slot Sheer", all_calls(fn_graph("Item Has Own Mat")))


class Ui(unittest.TestCase):
    def test_context_menu_row_before_material(self):
        g = fn_graph("On Item Context"); b = nodes(g)
        self.assertEqual(b["ashr"]["function"], "Add Sheer Row"); self.assertTrue(follows(g, "ashr", "mr23_cr"))

    def test_pick_bar_row(self):
        self.assertIn("Add Sheer Row", all_calls(fn_graph("Rebuild Mat Pick Bar")))

    def test_strings_everywhere(self):
        import strings
        for k in ("Menu_Sheer", "Menu_SheerKeep", "Tip_Sheer", "Tip_SheerKeep", "Tip_SheerNa"):
            self.assertEqual(len(strings.STRINGS[k]), len(strings.LANGS), k)

    def test_probe_gone(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen", "gen_manager_ui.py")).read()
        self.assertNotIn("SHEERPROBE", src)


class FrontLayer(unittest.TestCase):
    """Translucency writes no depth: the inside of a collar or sleeve was drawn over its outside (play test 2026-12-04). The piece
    draws into Custom Depth while a slot is see-through, M_Sheer keeps only what is not behind that depth."""
    def test_piece_writes_custom_depth(self):
        g = fn_graph("Apply Item Sheer On"); b = nodes(g)
        self.assertEqual(b["rcd"]["function"], "SetRenderCustomDepth"); self.assertEqual(var_of(g, b["rcd"]["in"]["bValue"]), "SheerAnyOn")
        self.assertTrue(follows(g, "dss", "rcd")); self.assertTrue(follows(g, "set", "an1")); self.assertTrue(follows(g, "an0", "fe"))

    def test_material_compares_custom_depth(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "quickmenu", "material.py")).read()
        body = src[src.index("def sheer():"):src.index("MAPTILE =")]
        self.assertIn("BLEND_TRANSLUCENT", body); self.assertIn("allow_translucent_custom_depth_writes", body); self.assertIn("PPI_CUSTOM_DEPTH", body)
        code = src[src.index("SHEER_CODE = {"):src.index("def sheer():")]
        self.assertNotIn("#if", code.split('"opacity":')[1]); self.assertIn("step(PD, CD.r", code)   # a preprocessor pass switch left the piece opaque
        self.assertIn('"opacity_mask_clip_value", 0.01', body)
        self.assertIn("PPI_AMBIENT_OCCLUSION", body); self.assertIn("* SA.r", code.split('"ao":')[1].split("\n")[0])   # no SSAO for translucency otherwise


class OwnOutline(unittest.TestCase):
    """The game's focus outline outlines all of Custom Depth: Jodi's see-through piece got the yellow item outline (play test
    2026-12-07). The piece is marked by stencil, M_SheerOutline takes the game's outline's place and skips the mark."""
    def test_piece_marked_and_outline_switched(self):
        g = fn_graph("Apply Item Sheer On"); b = nodes(g)
        self.assertEqual(b["rcs"]["function"], "SetCustomDepthStencilValue"); self.assertEqual(b["rcs"]["in"]["Value"], "@gsc.SheerStencilCur")
        self.assertEqual(b["sol"]["function"], "Sheer Outline On"); self.assertTrue(follows(g, "rcd", "rcs")); self.assertTrue(follows(g, "bao", "sol"))

    def test_outline_on(self):
        g = fn_graph("Sheer Outline On"); b = nodes(g)
        self.assertEqual(b["cc"]["in"]["Command"], "r.CustomDepth 3")
        self.assertEqual(b["w0"]["function"], "AddOrUpdateBlendable"); self.assertEqual(b["w0"]["in"]["InWeight"], "0.0")
        self.assertEqual(b["md"]["in"]["Parent"], shr.M_SHEER_OUTLINE); self.assertEqual(b["rd"]["in"]["Parent"], shr.GAME_OUTLINE)
        self.assertEqual(b["su"]["in"]["bUnbound"], "true"); self.assertTrue(follows(g, "sp", "ad"))
        # never SelectionColor: a failed read gave (0,0,0,1) and painted the whole picture black (play test 2026-12-07)
        self.assertNotIn("SelectionColor", json.dumps(g))

    def test_material_skips_same_stencil(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "quickmenu", "material.py")).read()
        self.assertIn("SHEER_STENCIL = %d" % shr.SHEER_STENCIL, src); self.assertIn("MD_POST_PROCESS", src)
        self.assertIn("sheer_outline()", src.split("def main():")[1].split("def ")[0])
        self.assertNotIn("SelectionColor", src.split("SHEER_OUTLINE_CODE")[1].split("def sheer_outline")[0])
        self.assertIn("GetDefaultSceneTextureUV(Parameters, 14)", src)
        sh = open(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "quickmenu", "material.sh")).read()
        self.assertEqual(sh.count("M_SheerOutline"), 3)


class StencilPerPiece(unittest.TestCase):
    """A see-through top under a see-through jacket vanished behind the jacket's back: both share Custom Depth (play test
    2026-12-07). Each piece gets its own stencil; M_Sheer drops a layer only behind its own piece; the outline skips the range."""
    def test_ids_and_material(self):
        g = fn_graph("Apply Item Sheer On"); b = nodes(g)
        self.assertEqual(b["sia"]["in"]["B"], str(shr.SHEER_STENCIL)); self.assertEqual(b["sim"]["in"]["B"], str(shr.SHEER_STENCIL_N))
        self.assertTrue(follows(g, "bsif:else", "sad")); self.assertTrue(follows(g, "ssc", "an0"))
        self.assertEqual(b["ssc"]["in"]["SheerStencilCur"], "@sif2.Value")
        ss = nodes(fn_graph("Set Slot Sheer On")); self.assertTrue(any(n.get("in", {}).get("ParameterName") == "StencilId" for n in ss.values()))
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "quickmenu", "material.py")).read()
        self.assertIn("SHEER_STENCIL_N = %d" % shr.SHEER_STENCIL_N, src); self.assertIn("PPI_CUSTOM_STENCIL", src.split("def sheer():")[1].split("SHEER_OUTLINE =")[0])
        self.assertIn("abs(CS.r - SI) < 0.5", src); self.assertNotIn("abs(s0 - Skip)", src)


class SortByLayer(unittest.TestCase):
    """A see-through top and the see-through Harly jacket swapped places by view angle (translucency sorts per object): the
    piece's Type gives its draw order, inner to outer, below hair and effects; 0 when not see-through."""
    def test_order(self):
        g = fn_graph("Apply Item Sheer On"); b = nodes(g)
        self.assertTrue(follows(g, "rcs", "tsp")); self.assertTrue(follows(g, "tsp", "bao"))
        self.assertEqual(b["tsp"]["in"]["NewTranslucentSortPriority"], "@lyo.ReturnValue"); self.assertEqual(b["lyo"]["in"]["B"], "0")
        L = shr.SHEER_LAYERS
        self.assertLess(L["Bra"], L["Shirt"]); self.assertLess(L["Shirt"], L["Sweater"]); self.assertLess(L["Corset"], L["Coat"])
        self.assertLess(max(L.values()) + shr.SORT_BASE, 0)
        names = [n["in"]["B"] for n in b.values() if n.get("function") == "EqualEqual_NameName" and n.get("in", {}).get("A") == "@gty.Type"]
        self.assertEqual(sorted(names), sorted(L))


class BodyUnder(unittest.TestCase):
    """The game hides the body under a piece (Body Mask): under a see-through jacket the skin was missing, holes under the arms
    (play test 2026-12-07). From BODY_FROM on the piece's mask is neutral, below it gets its own back."""
    def test_mask_neutral_and_restored(self):
        g = fn_graph("Apply Item Sheer On"); b = nodes(g)
        self.assertEqual(b["ge"]["in"]["B"], str(shr.BODY_FROM)); self.assertTrue(follows(g, "an1", "bh")); self.assertTrue(follows(g, "bh", "hi1"))
        self.assertEqual(b["sbw"]["in"]["Body Mask"], "@nbm.ReturnValue"); self.assertEqual(b["mah"]["function"], "Map_Add")
        # R (nipple tips, and the flat-nipple morph while R < 1) stays the piece's own; G, B, A neutral
        self.assertEqual(b["nbm"]["in"], {"R": "@bor.R", "G": "1.0", "B": "1.0", "A": "1.0"}); self.assertEqual(b["bor"]["in"]["InColor"], "@mfr.Value")
        self.assertTrue(follows(g, "sbw", "ubm1")); self.assertTrue(follows(g, "sbo", "ubm2")); self.assertEqual(b["ubm1"]["function"], "update body mask")
        self.assertTrue(follows(g, "sol", "bhi"))


if __name__ == "__main__":
    unittest.main()


class SlotInfoReadsOwnInstance(unittest.TestCase):
    """Keep pattern opaque stayed grey on a piece never see-through: a child of the game's dynamic instance answered MetallicTex
    None (play test 2026-12-08). Sheer Slot Info reads the slot's own dynamic instance like Set Slot Sheer On."""
    def test_reads_cast_first(self):
        import sheer as shr
        f = shr.f_sheer_slot_info()
        txt = json.dumps(f)
        self.assertIn('"SheerInfoSrc"', txt)
        self.assertIn("CastFailed", txt)
