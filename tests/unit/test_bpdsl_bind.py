"""bpdsl: bind_event (target.<delegate> += custom event with the delegate's signature)."""
import unittest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
from bpdsl import G


class Bind(unittest.TestCase):
    def test_node(self):
        g = G(); g.bind("bj", "/Script/Engine.Character", "MovementModeChangedDelegate", "On Jodi Movement Mode", "@pl.Player")
        n = [x for x in g.nodes if x["id"] == "bj"][0]
        self.assertEqual(n["kind"], "bind_event"); self.assertEqual(n["class"], "/Script/Engine.Character")
        self.assertEqual(n["delegate"], "MovementModeChangedDelegate"); self.assertEqual(n["event"], "On Jodi Movement Mode")
        self.assertEqual(n["in"]["self"], "@pl.Player")


if __name__ == "__main__": unittest.main()
