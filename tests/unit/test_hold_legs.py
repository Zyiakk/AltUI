import os, sys, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
import hold_legs as hl
import ext_bones as eb
import pose_bones as pb
import bodyscale_groups as bg
import footik
import lookat


class HoldLegs(unittest.TestCase):
    def test_bones_pelvis_and_legs_only(self):
        self.assertEqual(hl.BONE_NAMES[0], "pelvis")
        self.assertEqual(len(hl.LEG_BONES), 12)
        for b in hl.LEG_BONES:
            self.assertTrue(b.split("_")[0] in ("thigh", "calf", "foot", "ball"), b)
            self.assertIn(b, pb.BONE_NAMES)                                  # bones of Female_Skeleton (the custom pose turns them too)

    def test_parents_first(self):
        parent = dict(pb.POSE_BONES); seen = {"pelvis"}
        for b in hl.LEG_BONES:
            self.assertIn(parent[b], seen, b); seen.add(b)

    def test_nodes(self):
        n = hl.abp_nodes()
        self.assertEqual(n[0], {"bone": "pelvis", "kind": "pose_translate", "var": "HoldLegsPelvis", "alpha_var": "AHoldLegs"})
        self.assertEqual(n[1], {"bone": "pelvis", "kind": "pose_rotate", "space": "component", "var": "HoldLegs_pelvis", "alpha_var": "AHoldLegs"})
        self.assertEqual([x["bone"] for x in n[2:]], hl.LEG_BONES)
        self.assertTrue(all(x["kind"] == "pose_rotate" and x["space"] == "parent" and x["alpha_var"] == "AHoldLegs" for x in n[2:]))
        self.assertEqual(len(n), 14)

    def test_variables_off_by_default(self):
        self.assertEqual(hl.ABP_VARS[0], ("AHoldLegs", "float", "0.0"))
        self.assertEqual(hl.ABP_VARS[1], ("HoldLegsPelvis", "struct:/Script/CoreUObject.Vector", "(X=0,Y=0,Z=0)"))
        self.assertEqual(len(hl.ABP_VARS), 2 + 13 + 2 + 11 + 6)
        self.assertIn(("AHoldUpper", "float", "0.0"), hl.ABP_VARS)
        self.assertIn(("AHoldArmR", "float", "0.0"), hl.ABP_VARS)

    def test_no_name_clash_with_the_abp(self):
        taken = ({v for v, _, _ in bg.GROUPS} | {v for v, _ in bg.SHIFTS + bg.LATE_SHIFTS} | {v for v, _ in bg.ROTATIONS}
                 | {n for n, _, _ in footik.ABP_VARS} | {n for n, _, _ in pb.ABP_VARS} | {n for n, _, _ in eb.ABP_VARS})
        self.assertFalse(taken & {n for n, _, _ in hl.ABP_VARS})

    def test_in_the_abp_after_the_custom_pose_before_ext(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen", "gen_bodyscale.py"), encoding="utf-8").read()
        self.assertIn("pb.abp_nodes() + hl.abp_nodes() + hl.upper_nodes() + eb.abp_nodes()", src)
        self.assertIn("hl.ABP_VARS", src)

    def test_upper_bones_parents_first(self):
        parent = dict(pb.POSE_BONES)
        parent.update({"upperarm_twist_01_l": "upperarm_l", "lowerarm_twist_01_l": "lowerarm_l",
                       "upperarm_twist_01_r": "upperarm_r", "lowerarm_twist_01_r": "lowerarm_r"})
        seen = {"pelvis"}
        for b in hl.UPPER_BONES + hl.ARM_R_BONES:
            self.assertIn(parent[b], seen, b); seen.add(b)
        self.assertTrue(all(b.endswith("_r") for b in hl.ARM_R_BONES))
        self.assertFalse([b for b in hl.UPPER_BONES if b.endswith("_r")])
        for b in hl.UPPER_BONES + hl.ARM_R_BONES: self.assertIn(b, pb.BONE_NAMES + ["upperarm_twist_01_l", "lowerarm_twist_01_l",
                                                                                  "upperarm_twist_01_r", "lowerarm_twist_01_r"])

    def test_upper_nodes(self):
        n = hl.upper_nodes()
        self.assertEqual([x["bone"] for x in n], hl.UPPER_BONES + hl.ARM_R_BONES)
        for x in n:
            alpha = "AHoldArmR" if x["bone"] in hl.ARM_R_BONES else "AHoldUpper"
            self.assertEqual(x, {"bone": x["bone"], "kind": "pose_rotate", "space": "parent", "var": "HoldUpper_" + x["bone"], "alpha_var": alpha})

    def test_upper_hold_before_ext_and_the_look_at(self):
        """the mod feeds its own riding pose: Ext (lean, head turn, arm aim) and the look-at act on top (README 3.1: the look-at turns last)"""
        src = open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen", "gen_bodyscale.py"), encoding="utf-8").read()
        self.assertIn("hl.abp_nodes() + hl.upper_nodes() + eb.abp_nodes() + lookat.abp_nodes()", src)

if __name__ == "__main__":
    unittest.main()
