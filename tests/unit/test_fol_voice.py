"""Voice of a follower / NPC / enemy figure: gear menu "Voice ›" (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_options_cats import graph, calls
import followers as fol

def g(name): return graph("50_manager_ui.json", name)
def node(gr, nid): return [n for n in gr["nodes"] if n["id"] == nid][0]


class GearMenu(unittest.TestCase):
    def test_entry(self):
        m = g("Fol Menu"); inits = [n for n in m["nodes"] if n.get("function") == "Init" and n["in"].get("action") == "FolVoice:Sub"]
        self.assertEqual(len(inits), 1)
        cap = node(m, inits[0]["in"]["caption"][1:].split(".")[0]); self.assertEqual(cap["in"]["key"], "Fol_Voice")
        # hidden for a Jason (own voice) and a fallen figure: the row hangs on a branch, its else goes on with the menu
        js = json.dumps([n for n in m["nodes"] if n["id"] in ("voj", "vof", "voc")])
        for x in ("Kind", "Fallen", '"%d"' % fol.KIND_JASON): self.assertIn(x, js, x)
        self.assertTrue([c for c in m["exec"] if c[0] == "bvoc:else"], "hidden otherwise, the menu goes on")

    def test_after_vehicle_row(self):
        m = g("Fol Menu"); flat = [x for c in m["exec"] for x in c]
        veh = [n["id"] for n in m["nodes"] if n.get("function") == "Init" and n["in"].get("action") == "FolVeh:Sub"][0]
        voc = [n["id"] for n in m["nodes"] if n.get("function") == "Init" and n["in"].get("action") == "FolVoice:Sub"][0]
        self.assertLess(flat.index(veh), flat.index(voc))

    def test_entry_opens_submenu_and_keeps_the_menu(self):
        d = g("On Menu Action"); f = [n for n in d["nodes"] if n.get("function") == "EqualEqual_StrStr" and n["in"].get("B") == "FolVoice:Sub"]
        self.assertEqual(len(f), 1); self.assertTrue(calls(d, "Voice Submenu"))
        chain = [c for c in d["exec"] if "fvo_a" in c][0]; self.assertNotIn("cm", chain)   # before Close Menu, as FolVeh:Sub
        pre = [n for n in d["nodes"] if n.get("function") == "StartsWith" and n["in"].get("InPrefix") == "FolVoice:"]
        self.assertEqual(len(pre), 1)   # its rows go to Fol Menu Action


class Submenu(unittest.TestCase):
    def test_rows(self):
        m = g("Voice Submenu"); js = json.dumps(m)
        for v in fol.VOICES: self.assertIn('"FolVoice:%s"' % v, js, v)
        for i in range(1, 5): self.assertIn('"Fol_Voice%d"' % i, js)
        import gen_manager_ui as ui; self.assertIn('"%s"' % ui.VEH_MARK, js)   # the current voice marked
        self.assertNotIn("Menu_Cancel", js); self.assertIn("FolMenuIdx", js)

    def test_vehicle_submenu_uses_the_same_placement(self):
        for name in ("Veh Submenu", "Voice Submenu"):
            self.assertTrue([n for n in g(name)["nodes"] if n.get("function") == "LocalToViewport"], name)


class SetChoice(unittest.TestCase):
    def test_action_routes(self):
        a = g("Fol Menu Action"); self.assertTrue(calls(a, "Voice Set Choice"))
        self.assertTrue([n for n in a["nodes"] if n.get("function") == "StartsWith" and n["in"].get("InPrefix") == "FolVoice:"])

    def test_set_choice(self):
        s = g("Voice Set Choice"); js = json.dumps(s)
        for x in ("Voice", "Save Fol Save", "Fol Refresh", "FolActors", "Npc Name", "Play Voice With Name", '"Okay"'): self.assertIn(x, js, x)


class Strings(unittest.TestCase):
    def test_all_languages(self):
        from strings import STRINGS, LANGS; import strings_fr, strings_ja, strings_ko, strings_pt, strings_it
        for k in ["Fol_Voice"] + ["Fol_Voice%d" % i for i in range(1, 5)]:
            self.assertEqual(len(STRINGS[k]), len(LANGS), k)
            for mod, d in ((strings_fr, "FR"), (strings_ja, "JA"), (strings_ko, "KO"), (strings_pt, "PT"), (strings_it, "IT")):
                self.assertIn(k, getattr(mod, d), (k, d))
        self.assertTrue(all(v.endswith(" ›") for v in STRINGS["Fol_Voice"]))
