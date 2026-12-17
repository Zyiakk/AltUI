"""ui-test-238 1.1 (2026-12-15): a 16-bit PNG imports as a valid but all-zero texture (ImportFileAsTexture2D), the chip showed an empty
preview and the empty preview file stayed for good. thumb_core reads five pixels of the drawn preview back; all empty -> no preview file,
the key into ThumbBad, None returned. The theme chips and the Picture field chips then name the cause in their tooltip."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(H, "..", "..", "assets"); sys.path.insert(0, os.path.join(ASSETS, "gen"))
from strings import STRINGS


def manager():
    a = next(x for x in json.load(open(os.path.join(ASSETS, "50_manager_ui.json")))["assets"] if x["path"].endswith("/BP_AltUIManager"))
    return a, {f["name"]: f for f in a["functions"]}


def pairs(g):
    return {tuple(c[i:i + 2]) for c in g["exec"] for i in range(len(c) - 1)}


class ThumbUnreadable(unittest.TestCase):
    def test_probe_before_export(self):
        _, f = manager()
        for name in ("Write User Thumb", "Write Thumb To"):
            g = f[name]["graph"]; n = {x["id"]: x for x in g["nodes"]}; p = pairs(g)
            self.assertEqual(sum(1 for x in g["nodes"] if x.get("function") == "ReadRenderTargetRawPixel"), 5, name)
            self.assertIn(("bemp", "abd"), p); self.assertIn(("abd", "return"), p)           # empty: into ThumbBad, nothing returned
            self.assertIn(("bemp:else", "rbd"), p); self.assertIn(("rbd", "ex"), p)          # readable: out of ThumbBad, then exported
            self.assertNotIn(("bemp", "ex"), p)
            self.assertEqual(n["abd"]["function"], "Array_AddUnique"); self.assertEqual(n["rbd"]["function"], "Array_RemoveItem")

    def test_only_alpha_counts(self):
        """2026-12-16 (owner): the 16-bit PNG came in with only green filled and alpha 0 - the colours fooled the check. Only the alpha of
        the five probes is summed now: a picture with nothing visible is unreadable."""
        _, f = manager()
        for name in ("Write User Thumb", "Write Thumb To"):
            g = f[name]["graph"]; n = {x["id"]: x for x in g["nodes"]}
            absn = [x for x in g["nodes"] if x.get("function") == "Abs" and x["id"].startswith("ab")]
            self.assertEqual(len(absn), 5, name); self.assertTrue(all(x["in"]["A"].endswith(".A") for x in absn), name)

    def test_variable_and_tooltips(self):
        a, f = manager()
        self.assertIn("ThumbBad", {v["name"] for v in a["variables"]})
        for name in ("Chip Thumb", "Mod Pic Chips"):
            g = f[name]["graph"]
            self.assertTrue(any(x.get("function") == "Array_Contains" and "ThumbBad" in json.dumps(x) or
                                (x.get("kind") == "get" and x.get("var") == "ThumbBad") for x in g["nodes"]), name)

    def test_text_in_all_languages(self):
        self.assertIn("Lbl_PicUnreadable", STRINGS)
        self.assertTrue(all(t.strip() for t in STRINGS["Lbl_PicUnreadable"]))


if __name__ == "__main__":
    unittest.main()
