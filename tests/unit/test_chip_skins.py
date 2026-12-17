"""Own skins of body chips in AltUI: Apply Chip Skin after every skin AltUI sets, the watch on the game's own changes, the
switch per chip, the extra entries' names and the followers' mutated skin."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(H, "..", "..", "assets")
sys.path.insert(0, os.path.join(ASSETS, "gen")); sys.path.insert(0, os.path.join(H, "..", "..", "scripts"))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)


def load(name):
    with open(os.path.join(ASSETS, name), encoding="utf-8") as f:
        return json.load(f)


def exec_has(graph, *ids):
    """ids follow each other directly in one exec chain of the graph."""
    for ch in graph["exec"]:
        for i in range(len(ch) - len(ids) + 1):
            if tuple(ch[i:i + len(ids)]) == ids: return True
    return False


def node(graph, id):
    return next(n for n in graph["nodes"] if n["id"] == id)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ui = load("50_manager_ui.json"); cls.mgr = load("30_manager.json")
        cls.fns = {o["name"]: o for o in walk(cls.ui) if isinstance(o.get("graph"), dict) and "name" in o}
        cls.fns.update({o["name"]: o for o in walk(cls.mgr) if isinstance(o.get("graph"), dict) and "name" in o and o["name"] not in cls.fns})

    def g(self, name):
        return self.fns[name]["graph"]


class Apply(Base):
    def test_setting_and_variables(self):
        import gen_manager as gm
        self.assertIn(("ChipSkinsOff", "ChipSkinsOff", "copy", None), gm.SETTINGS)
        sg = next(o for o in walk(self.mgr) if str(o.get("path", "")).endswith("/SG_AltUI"))
        self.assertIn("ChipSkinsOff", [v["name"] for v in sg["variables"]])

    def test_chip_skin_row_loads_the_chips_table_once(self):
        g = self.g("Chip Skin Row"); js = json.dumps(g)
        self.assertIn('"_Skins."', js); self.assertIn("ChipSkinTableOf", js); self.assertIn("ChipSkinsOff", js)
        self.assertTrue(exec_has(g, "bsame", "bvt")); self.assertTrue(exec_has(g, "ld", "stb", "sof", "bvt"))
        self.assertEqual(node(g, "row")["in"]["RowName"], "@entry.skin")
        self.assertTrue(exec_has(g, "bgo", "bhcs", "bsame"))   # a chip not in ChipSkinMods never loads a table
        self.assertEqual(node(g, "hcs")["in"]["ItemToFind"], "@entry.body")

    def test_apply_chip_skin_calls_change_skin_textures(self):
        g = self.g("Apply Chip Skin"); cst = node(g, "cst")
        self.assertEqual((cst["function"], cst["in"]["diffuse"], cst["in"]["normal"]), ("Change Skin Textures", "@row.diffuse", "@row.normal"))
        self.assertTrue(exec_has(g, "row", "bok", "cst"))

    def test_called_after_every_skin_altui_sets_and_before_the_mutation(self):
        self.assertTrue(exec_has(self.g("Look Clicked"), "cs", "acsL", "ajms"))
        self.assertTrue(exec_has(self.g("Finish Apply Snapshot"), "ues", "acsS", "aecS"))
        self.assertTrue(exec_has(self.g("Apply Body"), "lpm", "acsB", "rcp"))
        self.assertTrue(exec_has(self.g("Apply Saved Colors"), "aic", "acsC", "aec"))
        for f, i in (("Look Clicked", "acsL"), ("Finish Apply Snapshot", "acsS"), ("Apply Body", "acsB"), ("Apply Saved Colors", "acsC")):
            self.assertEqual(node(self.g(f), i)["function"], "Apply Chip Skin", f)

    def test_stub_and_check(self):
        import gen_stubs  # noqa: F401  (the stub list is built on import)
        src = open(os.path.join(H, "..", "..", "assets", "gen", "gen_stubs.py"), encoding="utf-8").read()
        self.assertIn('fn("Change Skin Textures", [param("diffuse", "object:/Script/Engine.Texture"), param("normal", "object:/Script/Engine.Texture")])', src)
        vs = open(os.path.join(H, "..", "..", "scripts", "verify_stubs.py"), encoding="utf-8").read()
        self.assertIn('"Change Skin Textures"', vs)


if __name__ == "__main__":
    unittest.main()


class Watch(Base):
    def test_watch_rides_on_mutation_watch_before_the_mutation(self):
        g = self.g("Mutation Watch"); self.assertTrue(exec_has(g, "oil", "csw", "ba"))
        self.assertEqual(node(g, "csw")["function"], "Chip Skin Watch")

    def test_watch_applies_when_maintex_is_neither_the_chip_skin_nor_a_target(self):
        g = self.g("Chip Skin Watch"); js = json.dumps(g)
        self.assertIn('"MainTex"', js); self.assertIn("TextureRenderTarget2D", js)
        self.assertTrue(exec_has(g, "bkeep:else", "acs")); self.assertEqual(node(g, "acs")["function"], "Apply Chip Skin")
        self.assertEqual(node(g, "same")["in"], {"A": "@mt.ReturnValue", "B": "@row.diffuse"})

    def test_body_of_mesh_path(self):
        g = self.g("Body Of Mesh Path"); js = json.dumps(g)
        self.assertIn('"/Game/Mod/"', js); self.assertIn('"Split"', js); self.assertEqual(node(g, "rc")["in"]["Count"], "10")

    def test_follower_mutation_uses_the_chip_skin(self):
        mm = self.g("Mutate Mesh"); self.assertTrue(exec_has(mm, "row", "cs_r", "rf"))
        self.assertEqual(node(mm, "cs_r")["in"], {"body": "@cs_gb.MutChipBody", "skin": "@bm.Skin"})
        self.assertEqual(node(mm, "bsel")["in"]["B"], "@cs_d.ReturnValue")
        st = self.g("Mutation Skin Tex"); self.assertTrue(exec_has(st, "bc", "scb", "mm", "so", "rcb"))
        sig = next(o for o in walk(self.mgr) if o.get("name") == "Mutation Skin Tex" and "inputs" in o)
        self.assertEqual([p["name"] for p in sig["inputs"]], ["mut", "body"])
        self.assertEqual(node(self.g("Fol Spawn"), "mst")["in"]["body"], "@cs_bm.body")
        self.assertEqual(node(self.g("Finish Look Follower"), "rmst")["in"]["body"], "@cs_rbm.body")


class Switch(Base):
    def test_scan_body_mods_notes_chips_with_skins(self):
        g = self.g("Scan Body Mods"); js = json.dumps(g)
        self.assertIn("ChipSkinMods", js); self.assertTrue(exec_has(g, "ma", "bhsk", "acsm"))

    def test_menu_row_only_for_chips_with_skins(self):
        g = self.g("SubTab Context"); js = json.dumps(g)
        import chipskins as cs
        self.assertIn('"%s"' % cs.MENU_ACTION, js); self.assertIn("ChipSkinMods", js); self.assertIn("ChipSkinsOff", js)
        self.assertEqual(node(g, "bisp")["in"]["Condition"], "@ismenu2.ReturnValue")

    def test_menu_action_and_toggle(self):
        import gen_manager_ui as ui, chipskins as cs
        self.assertIn((cs.MENU_ACTION, "Toggle Chip Skins", "ContextItem"), ui.MENU_ACTIONS)
        g = self.g("Toggle Chip Skins")
        self.assertTrue(exec_has(g, "bh", "rm", "sv")); self.assertTrue(exec_has(g, "bh:else", "ad", "sv"))
        self.assertTrue(exec_has(g, "bcur", "md", "srow", "cs", "acs", "ajm"))
        self.assertEqual((node(g, "cs")["function"], node(g, "cs")["in"]["self"]), ("Change Skin Textures", "@gpl.Wearer"))   # the same figure as Apply Chip Skin

    def test_chip_skin_name_and_display_name(self):
        g = self.g("Chip Skin Name"); js = json.dumps(g)
        self.assertIn("Body_", js); self.assertIn("BodyAltUI_", js)   # both prefixes
        self.assertIn('"skin_"', js); self.assertIn('"ToUpper"', js); self.assertIn("Mod Caption", js)
        d = self.g("Display Name"); self.assertEqual(node(d, "csn")["function"], "Chip Skin Name")
        self.assertEqual(node(d, "sn")["in"]["default"], "@dsel2.ReturnValue")

    def test_texts_in_all_languages(self):
        from strings import STRINGS, LANGS
        import chipskins as cs
        for k in (cs.STR_ON, cs.STR_OFF):
            self.assertEqual(len(STRINGS[k]), len(LANGS), k); self.assertTrue(all(STRINGS[k]), k)
