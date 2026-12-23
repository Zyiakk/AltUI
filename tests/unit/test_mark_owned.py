"""Context menu "Mark as owned" on clothes and hairstyle tiles: the game's own ownership (wardrobe / hairstyle set), saved at once."""
import json, os, unittest
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")


def mgr():
    return next(a for a in json.load(open(os.path.join(A, "50_manager_ui.json")))["assets"] if a["path"].endswith("/BP_AltUIManager"))


def graph(name):
    return next(f["graph"] for f in mgr()["functions"] if f["name"] == name)


def nodes(g):
    return {n["id"]: n for n in g["nodes"]}


class ClothesRow(unittest.TestCase):
    def test_row_only_when_not_owned(self):
        g = graph("On Item Context"); n = nodes(g)
        self.assertEqual(n["mi26"]["in"]["action"], "MarkOwned")
        self.assertEqual(n["nio"]["in"]["A"], "@io.yes")   # real ownership (Is Owned), not "Shown Owned"
        self.assertEqual(n["bmown"]["in"]["Condition"], "@nio.ReturnValue")
        self.assertTrue(any("bmown" in c and "mr26_cr" in c for c in g["exec"]))
        self.assertIn(["bmown:else", "cr3_cr"], g["exec"]); self.assertIn(["bpb:else", "bmown"], g["exec"])

    def test_mark_owned_adds_to_wardrobe(self):
        g = graph("Mark Owned"); n = nodes(g)
        self.assertEqual(n["add"]["function"], "Add Item And Save"); self.assertEqual(n["add"]["in"]["name"], "@entry.name")
        self.assertIn(["entry", "wd", "add", "rs", "bo", "rl"], g["exec"])
        self.assertEqual(n["rs"]["function"], "Refresh State")


class HairRow(unittest.TestCase):
    def test_row_conditional(self):
        g = graph("On Hair Context"); n = nodes(g)
        acts = [x["in"]["action"] for x in g["nodes"] if x.get("function") == "Init" and "action" in x.get("in", {})]
        self.assertIn("HairMarkOwned", acts)
        self.assertEqual(n["hown_ge"]["in"]["B"], "3")   # the option "Not owned items" never counts as owned here

    def test_hair_mark_owned_saves(self):
        g = graph("Hair Mark Owned"); n = nodes(g)
        self.assertEqual(n["add"]["function"], "Add Hairstyles"); self.assertEqual(n["sv"]["function"], "Save Hairstyles File")
        self.assertIn(["entry", "add", "sv", "bh", "rh"], g["exec"])


class Actions(unittest.TestCase):
    def test_actions(self):
        import sys; sys.path.insert(0, os.path.join(A, "gen"))
        import gen_manager_ui
        self.assertIn(("MarkOwned", "Mark Owned", "ContextItem"), gen_manager_ui.MENU_ACTIONS)
        self.assertIn(("HairMarkOwned", "Hair Mark Owned", "ContextItem"), gen_manager_ui.MENU_ACTIONS)


if __name__ == "__main__":
    unittest.main()
