"""bpdsl.var(save_game=True): the entry carries "save_game": true; without it no "save_game" key (existing variables stay as they were)."""
import os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
from bpdsl import var


class SaveGame(unittest.TestCase):
    def test_default_has_no_key(self):
        self.assertNotIn("save_game", var("A", "bool"))
        self.assertNotIn("save_game", var("A", "bool", default="false", save_game=False))

    def test_opt_in(self):
        d = var("TeddyDead", "bool", default="false", save_game=True)
        self.assertIs(d["save_game"], True)
        self.assertEqual((d["name"], d["default"]), ("TeddyDead", "false"))

    def test_bpgen_reads_the_key(self):
        src = open(os.path.join(H, "..", "..", "bpgen", "Source", "TKA_BPGen", "Private", "BPGenAssets.cpp")).read()
        self.assertIn('if (JBool(V, TEXT("save_game"))) FBlueprintEditorUtils::SetVariableSaveGameFlag(BP, VName, true);', src)


if __name__ == "__main__":
    unittest.main()
