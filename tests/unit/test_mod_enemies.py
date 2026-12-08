"""Enemies of other mods in the Enemies tab: /Game/Mod/<Pak>/AltUI_Enemies on S_AltUIModEnemy (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_options_cats import graph, calls
import modui as mu

ASSETS = os.path.join(H, "..", "..", "assets")


def g(name): return graph("50_manager_ui.json", name)


def assets(f): return {a.get("path"): a for a in json.load(open(os.path.join(ASSETS, f)))["assets"]}


def nodes(gr, function): return [n for n in gr["nodes"] if n.get("function") == function]


import gen_manager_ui as ui
N = len(ui.RAG_CLASSES)


class Contract(unittest.TestCase):
    def test_struct_and_table_names(self):
        self.assertEqual(mu.ENEMY_STRUCT, "/Game/Mod/AltUI/S_AltUIModEnemy"); self.assertEqual(mu.ENEMIES_TABLE, "AltUI_Enemies")
        self.assertEqual([m[0] for m in mu.ENEMY_MEMBERS], ["Enemy", "Caption", "Icon", "Order"])
        s = assets("30_manager.json")[mu.ENEMY_STRUCT]
        self.assertEqual([(m["name"], m["type"]) for m in s["members"]],
                         [("Enemy", "softclass:/Script/Engine.Actor"), ("Caption", "text"), ("Icon", "softobject:/Script/Engine.Texture2D"), ("Order", "int")])

    def test_stub_mod_table(self):
        t = assets("30_manager.json")["/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.ENEMIES_TABLE)]
        self.assertEqual(t["row_struct"], mu.ENEMY_STRUCT); self.assertEqual(set(t["rows"]), set(mu.TEST_ENEMIES))

    def test_in_the_file_index_before_the_weapon_tables(self):
        import gen_manager as gm
        self.assertIn(mu.ENEMIES_TABLE, gm.MOD_FILES)
        self.assertLess(gm.MOD_FILES.index(mu.ENEMIES_TABLE), gm.MOD_FILES.index(gm.WEAPON_FILES[0]))   # weapon files: WeaponAltUI_* only

    def test_text_id_check_reads_it(self):
        sys.path.insert(0, os.path.join(H, "..", "..", "scripts")); import mod_ui_check
        self.assertIn(mu.ENEMIES_TABLE, mod_ui_check.TABLES)

    def test_not_in_the_pak(self):
        """the stub mod's table is an editor fixture; the cook only takes Mod/AltUI"""
        self.assertFalse(mu.TEST_MOD.startswith("AltUI/"))


class ShippedStruct(unittest.TestCase):
    """uassets/S_AltUIModEnemy.uasset: the editor copy mod authors put at Content/Mod/AltUI/ (checked by content, see test_uassets)"""
    def test_members_and_references(self):
        import re
        b = open(os.path.join(H, "..", "..", "uassets", "S_AltUIModEnemy.uasset"), "rb").read()
        self.assertIn(b"UserDefinedStructEditorData", b)
        self.assertEqual(sorted(set(re.sub(r"_\d+_[0-9A-F]{32}$", "", m.decode()) for m in re.findall(rb"\w+_\d+_[0-9A-F]{32}", b))), sorted(m[0] for m in mu.ENEMY_MEMBERS))
        self.assertEqual(set(re.findall(rb"/Game/[\w/.]+", b)), {mu.ENEMY_STRUCT.encode()})   # no game content: opens in any project


class Scan(unittest.TestCase):
    def test_once_per_level_by_file_index(self):
        s = g("Scan Mod Enemies"); js = json.dumps(s)
        self.assertIn('"ModEnemiesScanned"', js)
        self.assertIn("ModFilesEnemies", js)   # only the mods that have the file (Mod File Index)
        self.assertTrue([n for n in nodes(s, "Concat_StrStr") if n.get("in", {}).get("B") == "/AltUI_Enemies.AltUI_Enemies"])
        self.assertTrue([n for n in s["nodes"] if n.get("kind") == "get_row"])
        for v in ("ModEnemyKeys", "ModEnemies", "ModEnemyNames", "ModEnemyIcon", "ModEnemyOk", "ModEnemyOrd", "ModEnemyK1", "ModEnemyK2"): self.assertIn(v, js, v)

    def test_sorted_by_order_then_name(self):
        s = g("Scan Mod Enemies"); self.assertTrue(calls(s, "Mod Enemy Pos")); self.assertTrue(calls(s, "Sort Key"))
        self.assertTrue(nodes(s, "TextIsEmpty"), "an empty Caption falls back to the row name")
        p = json.dumps(g("Mod Enemy Pos"))
        for v in ("ModEnemyOrd", "ModEnemyK1", "ModEnemyK2", "Less_Int64Int64"): self.assertIn(v, p)

    def test_validity_through_enemy_class(self):
        self.assertTrue(calls(g("Scan Mod Enemies"), "Enemy Class"))

    def test_rescan_forgets_it(self):
        r = g("Mod Rescan"); self.assertTrue([n for n in r["nodes"] if n.get("var") == "ModEnemiesScanned"])


class Class(unittest.TestCase):
    def test_both_ranges(self):
        c = g("Enemy Class"); js = json.dumps(c)
        ge = [n for n in nodes(c, "GreaterEqual_IntInt") if n.get("in", {}).get("B") == str(N)]
        self.assertTrue(ge, "index >= len(RAG_CLASSES) is a mod enemy")
        self.assertTrue([n for n in nodes(c, "Subtract_IntInt") if n.get("in", {}).get("B") == str(N)])
        self.assertEqual(len(nodes(c, "LoadClassAsset_Blocking")), 2)
        self.assertTrue([n for n in c["nodes"] if n.get("kind") == "class_cast" and n.get("class") == ui.P_ZOMBIE], "a mod enemy must be a Zombie_Base")
        self.assertIn("ModEnemyKeys", js); self.assertTrue(nodes(c, "Array_IsValidIndex"))

    def test_spawn_resolves_through_it(self):
        s = g("Enemy Spawn"); self.assertTrue(calls(s, "Enemy Class")); self.assertFalse(nodes(s, "LoadClassAsset_Blocking"))
        self.assertTrue(calls(s, "Enemy Spawn One"))

    def test_name_of_a_mod_index(self):
        r = json.dumps(g("Rag Kind Name")); self.assertIn("ModEnemyNames", r); self.assertIn('"%d"' % N, r)


class Tiles(unittest.TestCase):
    def test_after_the_game_kinds(self):
        r = g("Rebuild Enemies"); js = json.dumps(r)
        self.assertTrue(calls(r, "Scan Mod Enemies")); self.assertIn("ModEnemyKeys", js)
        inits = [n for n in nodes(r, "Init") if n.get("class", "").endswith("W_EnemyTile")]
        self.assertGreater(len(inits), len(ui.ENEMY_KINDS))   # one more Init: the mod tiles' loop

    def test_placeholder_greyed_and_tip(self):
        js = json.dumps(g("Rebuild Enemies"))
        self.assertIn("T_TabEnemies", js); self.assertIn("ModEnemyIcon", js); self.assertIn("ModEnemyOk", js)
        self.assertIn("SetIsEnabled", js); self.assertIn("Set Tip", js); self.assertIn("En_ModBroken", js)

    def test_strings(self):
        from strings import STRINGS, LANGS
        import strings_fr
        self.assertEqual(len(STRINGS["En_ModBroken"]), len(LANGS)); self.assertIn("En_ModBroken", strings_fr.FR)


if __name__ == "__main__": unittest.main()
