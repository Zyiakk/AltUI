import os, sys, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
import pose_bones as pb
import bodyscale_groups as bg
from rag_detail import FINGER_BONES, LID_BONES


class PoseBones(unittest.TestCase):
    def test_parents_come_first(self):
        seen = set()
        for bone, parent in pb.POSE_BONES:
            self.assertTrue(parent is None or parent in seen, bone)
            seen.add(bone)

    def test_unique_and_complete(self):
        names = pb.BONE_NAMES
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(names), 62)
        self.assertEqual(names[0], "pelvis")
        for b in FINGER_BONES + LID_BONES + ["head", "ball_l", "ball_r", "clavicle_l", "clavicle_r"]:
            self.assertIn(b, names)

    def test_no_physics_or_helper_bones(self):
        for b in pb.BONE_NAMES:
            self.assertFalse(b.startswith(("Breast", "Hip_", "Prop_", "Morph_", "eyeBall", "FootSize", "BallSize")) or b in ("root", "Cam", "Bag", "Mouth"), b)
            self.assertFalse("Weight" in b, b)

    def test_nodes(self):
        nodes = pb.abp_nodes()
        self.assertEqual(nodes[0], {"bone": "pelvis", "kind": "pose_translate", "var": "PosePelvis", "alpha_var": "APose"})
        self.assertEqual(nodes[1], {"bone": "pelvis", "kind": "pose_rotate", "space": "component", "var": "Pose_pelvis", "alpha_var": "APose"})
        self.assertEqual(len(nodes), 63)
        self.assertTrue(all(n["kind"] == "pose_rotate" and n["space"] == "parent" and n["alpha_var"] == "APose" for n in nodes[2:]))
        self.assertEqual([n["bone"] for n in nodes[1:]], pb.BONE_NAMES)

    def test_no_name_clash_with_the_abp(self):
        import footik
        taken = {v for v, _, _ in bg.GROUPS} | {v for v, _ in bg.SHIFTS + bg.LATE_SHIFTS} | {v for v, _ in bg.ROTATIONS} | {n for n, _, _ in footik.ABP_VARS}
        self.assertFalse(taken & {n for n, _, _ in pb.ABP_VARS})


if __name__ == "__main__":
    unittest.main()
