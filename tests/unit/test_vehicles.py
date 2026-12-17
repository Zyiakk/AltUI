# tests/unit/test_vehicles.py
"""Rules of vehicles for followers (internal design notes)."""
import unittest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import vehicles as vh


class Formation(unittest.TestCase):
    def test_wedge(self):
        a = 1500.0
        self.assertEqual(vh.wedge_offset(0, a), (-1500.0, 1500.0, 0.0))    # behind right
        self.assertEqual(vh.wedge_offset(1, a), (-1500.0, -1500.0, 0.0))   # behind left
        self.assertEqual(vh.wedge_offset(2, a), (-3000.0, 3000.0, 0.0))
        self.assertEqual(vh.wedge_offset(3, a), (-3000.0, -3000.0, 0.0))

    def test_spacing_is_the_largest_in_cm(self):
        self.assertEqual(vh.spacing_cm([10.0, 22.0]), 2200.0)
        self.assertEqual(vh.spacing_cm([0.0, -3.0]), 1500.0)   # <= 0: the default 15 m
        self.assertEqual(vh.spacing_cm([]), 1500.0)


class Choice(unittest.TestCase):
    V = ["A|Ship", "B|Car"]

    def test_like_jodi(self):
        self.assertEqual(vh.resolve_choice("", "A|Ship", "", self.V, False), "A|Ship")
        self.assertIsNone(vh.resolve_choice("", "", "A|Ship", self.V, False))       # Jodi on foot, automatic: nothing
        self.assertEqual(vh.resolve_choice("", "", "A|Ship", self.V, True), "A|Ship")   # command on foot: her last vehicle
        self.assertIsNone(vh.resolve_choice("", "", "", self.V, True))

    def test_fixed(self):
        self.assertEqual(vh.resolve_choice("B|Car", "A|Ship", "", self.V, False), "B|Car")

    def test_fixed_but_mod_gone_acts_like_jodi(self):
        self.assertEqual(vh.resolve_choice("C|Gone", "A|Ship", "", self.V, False), "A|Ship")

    def test_none(self):
        self.assertIsNone(vh.resolve_choice("-", "A|Ship", "", self.V, False))
        self.assertEqual(vh.resolve_choice("-", "A|Ship", "", self.V, True), "A|Ship")   # a command: like Jodi

    def test_broken_jodi_key_is_nothing(self):
        self.assertIsNone(vh.resolve_choice("", "C|Gone", "", self.V, False))


class Contract(unittest.TestCase):
    def test_states(self):
        self.assertEqual((vh.ST_ARRIVING, vh.ST_FOLLOWING, vh.ST_LANDING, vh.ST_PARKED, vh.ST_GONE), (0, 1, 2, 3, 4))

    def test_interface_functions(self):
        a = vh.interface_asset(); self.assertEqual(a["path"], "/Game/Mod/AltUI/BPI_AltUIVehicle")
        f = {x["name"]: x for x in a["functions"]}
        self.assertEqual(set(f), {vh.FN_SUMMON, vh.FN_FOLLOW, vh.FN_DISEMBARK, vh.FN_BOARD, vh.FN_DISMISS, vh.FN_STATE, vh.FN_FIGHT})   # FN_FIGHT optional (2026-12-15)
        self.assertEqual([p["name"] for p in f[vh.FN_SUMMON]["inputs"]], ["Pilot"])
        self.assertEqual([p["name"] for p in f[vh.FN_SUMMON]["outputs"]], ["Accepted"])
        self.assertEqual([p["name"] for p in f[vh.FN_FOLLOW]["inputs"]], ["Target", "Offset"])
        self.assertEqual([(p["name"], p["type"]) for p in f[vh.FN_STATE]["outputs"]], [("State", "int")])


if __name__ == "__main__": unittest.main()
