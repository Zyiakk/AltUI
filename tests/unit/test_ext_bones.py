import os, sys, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
import ext_bones as eb
import pose_bones as pb
import bodyscale_groups as bg
import footik


class ExtBones(unittest.TestCase):
    def test_bones(self):
        self.assertEqual(len(eb.EXT_BONES), 19); self.assertEqual(len(set(eb.EXT_BONES)), 19)
        for b in ["spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_r", "lowerarm_l", "hand_r", "thigh_l", "calf_r", "foot_l"]:
            self.assertIn(b, eb.EXT_BONES)

    def test_bones_of_the_skeleton_parents_first(self):
        """Every bone is one the custom pose turns too (so it is in Female_Skeleton), and a bone's parent - where it is in the list -
        comes before it."""
        parent = dict(pb.POSE_BONES); seen = set()
        for b in eb.EXT_BONES:
            self.assertIn(b, parent)
            p = parent[b]
            while p is not None and p not in eb.EXT_BONES: p = parent[p]
            self.assertTrue(p is None or p in seen, b)
            seen.add(b)

    def test_nodes(self):
        nodes = eb.abp_nodes()
        self.assertEqual([n["bone"] for n in nodes], eb.EXT_BONES)
        self.assertEqual(nodes[0], {"bone": "spine_01", "kind": "rotate", "var": "Ext_spine_01", "alpha_var": "AExt"})
        self.assertTrue(all(n["kind"] == "rotate" and n["alpha_var"] == "AExt" and n["var"] == "Ext_" + n["bone"] for n in nodes))

    def test_variables_off_by_default(self):
        self.assertEqual(eb.ABP_VARS[0], ("AExt", "float", "0.0"))
        self.assertEqual(eb.ABP_VARS[1:20], [("Ext_" + b, "struct:/Script/CoreUObject.Rotator", "(P=0,Y=0,R=0)") for b in eb.EXT_BONES])
        self.assertEqual(eb.ABP_VARS[20:], [("Ext_HandL", "struct:/Script/CoreUObject.Vector", "(X=0,Y=0,Z=0)"), ("Ext_HandR", "struct:/Script/CoreUObject.Vector", "(X=0,Y=0,Z=0)"),
                                            ("AExt_HandL", "float", "0.0"), ("AExt_HandR", "float", "0.0")])

    def test_hand_nodes(self):
        """A component-space target per hand, each on its own weight; elbow as animated (the joint target is the lowerarm itself)."""
        self.assertEqual(eb.hand_nodes(), [
            {"bone": "hand_l", "kind": "twoboneik", "joint_bone": "lowerarm_l", "var": "Ext_HandL", "alpha_var": "AExt_HandL", "effector_space": "component"},
            {"bone": "hand_r", "kind": "twoboneik", "joint_bone": "lowerarm_r", "var": "Ext_HandR", "alpha_var": "AExt_HandR", "effector_space": "component"}])

    def test_no_name_clash_with_the_abp(self):
        taken = ({v for v, _, _ in bg.GROUPS} | {v for v, _ in bg.SHIFTS + bg.LATE_SHIFTS} | {v for v, _ in bg.ROTATIONS}
                 | {n for n, _, _ in footik.ABP_VARS} | {n for n, _, _ in pb.ABP_VARS} | {"EyeClosedL", "EyeClosedR"})
        self.assertFalse(taken & {n for n, _, _ in eb.ABP_VARS})


if __name__ == "__main__":
    unittest.main()
