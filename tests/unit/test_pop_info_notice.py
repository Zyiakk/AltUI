"""The game's notice has a type (AttentionPanel.Pop Attention: 0 = warning triangle, 1 = the "i" of its tips, each with its own
tint and click sound). AltUI used 0 for everything, so "Imported: 1 custom pose." showed a warning (ui-test-232, 2026-12-15).
Messages that report success go through Pop Info Notice (type 1)."""
import unittest, os, json
H = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(H, "..", "..", "assets")


def manager_functions():
    a = next(x for x in json.load(open(os.path.join(ASSETS, "50_manager_ui.json")))["assets"] if x["path"].endswith("/BP_AltUIManager"))
    return {f["name"]: f for f in a["functions"]}


def pop_type(fn):
    return [n["in"]["type"] for n in fn["graph"]["nodes"] if n.get("function") == "Pop Attention"]


class PopInfoNotice(unittest.TestCase):
    def test_types(self):
        f = manager_functions()
        self.assertEqual(pop_type(f["Pop Notice"]), ["0"])
        self.assertEqual(pop_type(f["Pop Info Notice"]), ["1"])

    def test_share_import_reports_with_info(self):
        f = manager_functions()
        for name in ("Share Import All", "Share Import Clean"):
            calls = [n["function"] for n in f[name]["graph"]["nodes"] if n.get("kind") == "call_self" and "Notice" in n.get("function", "")]
            self.assertEqual(calls, ["Pop Info Notice"], name)


if __name__ == "__main__":
    unittest.main()
