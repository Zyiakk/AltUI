"""bpdsl.blueprint(reparent=True): only with mode augment and a parent; without it the entry carries no "reparent" key (existing
augments stay as they were)."""
import os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
from bpdsl import blueprint


class Reparent(unittest.TestCase):
    def test_default_has_no_key(self):
        self.assertNotIn("reparent", blueprint("/Game/X/A", "/Game/X/B", mode="augment"))
        self.assertNotIn("reparent", blueprint("/Game/X/A", mode="augment"))

    def test_opt_in(self):
        d = blueprint("/Game/X/A", "/Game/X/B", mode="augment", reparent=True)
        self.assertIs(d["reparent"], True)
        self.assertEqual(d["parent"], "/Game/X/B")

    def test_needs_augment_and_parent(self):
        with self.assertRaises(ValueError): blueprint("/Game/X/A", "/Game/X/B", reparent=True)
        with self.assertRaises(ValueError): blueprint("/Game/X/A", mode="augment", reparent=True)


if __name__ == "__main__":
    unittest.main()
