import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", "..")
sys.path.insert(0, os.path.join(W, "assets", "gen")); sys.path.insert(0, os.path.join(W, "scripts"))
import bodyscale_groups as bg
import footik
import pose_bones as pb
import ext_bones as eb
import hold_legs as hl
import lookat
import face_shape as fsh


class GenBodyScale(unittest.TestCase):
    def setUp(self):
        import gen_bodyscale   # writes assets/25_bodyscale.json on import
        assets = json.load(open(os.path.join(W, "assets", "25_bodyscale.json")))["assets"]
        self.a = next(a for a in assets if a["type"] == "animblueprint"); self.stubs = [a for a in assets if a["type"] == "animsequence_stub"]
        # the custom pose (pose_bones.py): its nodes in front of the chain, its variables behind the others - taken off here, the
        # tests below look at the rest as before
        self.all_nodes = list(self.a["nodes"]); self.all_vars = list(self.a["variables"])   # complete, for the look-at order tests
        n = len(pb.abp_nodes()); self.pose_nodes = self.a["nodes"][:n]; self.a["nodes"] = self.a["nodes"][n:]
        k = len(pb.ABP_VARS); e = len(eb.ABP_VARS); hv = len(hl.ABP_VARS)
        # the held legs for other mods (hold_legs.py): nodes right behind the custom pose, variables between the pose's and Ext's - taken off too
        hn = len(hl.abp_nodes()); self.hold_nodes = self.a["nodes"][:hn]; self.a["nodes"] = self.a["nodes"][hn:]
        # the held upper body for other mods (hold_legs.upper_nodes): right behind the held legs, before Ext - taken off too
        u = len(hl.upper_nodes()); self.hold_upper = self.a["nodes"][:u]; self.a["nodes"] = self.a["nodes"][u:]
        # the rotations for other mods (ext_bones.py): nodes right behind the custom pose, variables at the very end - taken off too
        m = len(eb.abp_nodes()); self.ext_nodes = self.a["nodes"][:m]; self.a["nodes"] = self.a["nodes"][m:]
        # BenenG47's look-at (lookat.py): 7 nodes right behind the Ext block, 8 variables behind everything - taken off too
        l = len(lookat.abp_nodes()); self.look_nodes = self.a["nodes"][:l]; self.a["nodes"] = self.a["nodes"][l:]
        h = len(eb.hand_nodes()); self.ext_hands = self.a["nodes"][-h:]; self.a["nodes"] = self.a["nodes"][:-h]   # their hand targets: last
        lv = len(lookat.ABP_VARS); self.look_vars = self.a["variables"][-lv:]; self.a["variables"] = self.a["variables"][:-lv]
        self.ext_vars = self.a["variables"][-e:]; self.a["variables"] = self.a["variables"][:-e]
        self.hold_vars = self.a["variables"][-hv:]; self.a["variables"] = self.a["variables"][:-hv]
        self.pose_vars = self.a["variables"][-k:]; self.a["variables"] = self.a["variables"][:-k]

    def test_custom_pose_first(self):
        self.assertEqual(self.pose_nodes, pb.abp_nodes())
        self.assertEqual([(v["name"], v["type"], v["default"]) for v in self.pose_vars], pb.ABP_VARS)
        self.assertFalse([n for n in self.a["nodes"] if n.get("kind", "").startswith("pose_")])

    def test_held_legs_right_behind_the_pose(self):
        """Hold legs (2026-12-15, BenenG47, hold_legs.py): pelvis + legs replaced on AHoldLegs, between the custom pose and Ext."""
        self.assertEqual(self.hold_nodes, hl.abp_nodes())
        self.assertEqual([(v["name"], v["type"], v["default"]) for v in self.hold_vars], hl.ABP_VARS)
        self.assertFalse([n for n in self.a["nodes"] if n.get("alpha_var") == hl.ALPHA])

    def test_held_upper_right_behind_the_held_legs(self):
        """Hold upper (BenenG47, hold_legs.py): torso, neck, head + left arm on AHoldUpper, right arm on AHoldArmR - after the held legs,
        BEFORE Ext and the look-at (the look-at still turns spine_03 / neck_01 / head last, README 3.1)."""
        self.assertEqual(self.hold_upper, hl.upper_nodes())
        self.assertFalse([n for n in self.a["nodes"] if n.get("alpha_var") in (hl.UPPER_ALPHA, hl.ARM_R_ALPHA)])
        order = [n.get("alpha_var") for n in self.all_nodes]
        last_hold = max(i for i, a in enumerate(order) if a in (hl.UPPER_ALPHA, hl.ARM_R_ALPHA))
        self.assertLess(last_hold, order.index(eb.ALPHA))
        self.assertLess(last_hold, min(i for i, n in enumerate(self.all_nodes) if n in lookat.abp_nodes()))

    def test_other_mods_rotations_behind_the_pose(self):
        self.assertEqual(self.ext_nodes, eb.abp_nodes())
        self.assertEqual([(v["name"], v["type"], v["default"]) for v in self.ext_vars], eb.ABP_VARS)
        self.assertFalse([n for n in self.a["nodes"] if n.get("alpha_var") == eb.ALPHA])
        self.assertEqual(self.ext_hands, eb.hand_nodes())   # behind Foot IK
        self.assertFalse([n for n in self.a["nodes"] if n.get("effector_space")])

    def test_look_at_after_ext(self):
        """Look-at (2026-12-12): BenenG47's 7 nodes directly after the Ext block (Scoot / Flight lean and she looks)."""
        n0 = len(pb.abp_nodes()) + len(hl.abp_nodes()) + len(hl.upper_nodes()) + len(eb.abp_nodes())
        self.assertEqual(self.all_nodes[n0:n0 + 7], lookat.abp_nodes())
        self.assertEqual(self.look_nodes, lookat.abp_nodes())

    def test_nothing_turns_head_chain_after_look_at(self):
        """README section 3.1: the driver takes its own last turn off the shown head - a later turn of these bones breaks that."""
        n0 = len(pb.abp_nodes()) + len(hl.abp_nodes()) + len(hl.upper_nodes()) + len(eb.abp_nodes()) + 7
        late = [x for x in self.all_nodes[n0:] if x["bone"] in lookat.TURNED and x.get("kind", "scale") != "scale"]
        self.assertEqual(late, [])

    def test_look_at_vars_zero(self):
        names = {v["name"]: v for v in self.all_vars}
        for n, t, d in lookat.ABP_VARS:
            self.assertIn(n, names); self.assertEqual(names[n]["type"], t)
            if d is None: self.assertNotIn("default", names[n])   # his rule A3: rotators without default text
            else: self.assertEqual(names[n]["default"], d)
        self.assertEqual([v["name"] for v in self.look_vars], [n for n, _, _ in lookat.ABP_VARS])   # behind everything

    def test_asset(self):
        self.assertEqual(self.a["type"], "animblueprint"); self.assertEqual(self.a["path"], bg.ABP_PATH)
        self.assertEqual(self.a["skeleton"], "/Game/Project/Character/Jodi/Body/Female_Skeleton")
        variables = self.a["variables"][:-len(footik.ABP_VARS)]
        self.assertEqual([v["name"] for v in variables], [v for v, _, _ in bg.ALL_GROUPS] + [v for v, _ in bg.SHIFTS] + [v for v, _ in bg.LATE_SHIFTS] + [v for v, _ in bg.ROTATIONS] + ["EyeClosedL", "EyeClosedR"] + [n for n, _, _ in fsh.ABP_VARS])
        fv = {n: (t, d) for n, t, d in fsh.ABP_VARS}
        for v in variables:
            if v["name"] in fv:
                self.assertEqual((v["type"], v["default"]), fv[v["name"]]); continue
            if v["name"] in ("EyeClosedL", "EyeClosedR"):
                self.assertEqual((v["type"], v["default"]), ("float", "0.0")); continue
            if v["name"] in dict(bg.ROTATIONS):
                self.assertEqual(v["type"], "struct:/Script/CoreUObject.Rotator"); self.assertEqual(v["default"], "(P=0,Y=0,R=0)"); continue
            self.assertEqual(v["type"], "struct:/Script/CoreUObject.Vector")
            self.assertEqual(v["default"], "(X=0,Y=0,Z=0)" if v["name"] in dict(bg.SHIFTS + bg.LATE_SHIFTS) else "(X=1,Y=1,Z=1)")

    def test_foot_ik_last(self):
        """Foot IK (2026-11-09): BenenG47's 15 nodes after the rotations; IK reads the scaled, shifted pose."""
        n = len(footik.abp_nodes())
        self.assertEqual(n, 15)
        self.assertEqual(self.a["nodes"][-n:], footik.abp_nodes())
        self.assertEqual(self.a["nodes"][-n - len(fsh.abp_nodes()):-n], fsh.abp_nodes())   # face shape: the lid bones, right before Foot IK
        self.assertEqual(self.a["nodes"][-n - len(fsh.abp_nodes()) - len(bg.ROTATIONS) * 2:-n - len(fsh.abp_nodes())], [{"bone": b, "kind": "rotate", "var": v} for v, bs in bg.ROTATIONS for b in bs])
        ik = {v["name"]: v for v in self.a["variables"][-len(footik.ABP_VARS):]}
        self.assertEqual([(k, v["type"], v["default"]) for k, v in ik.items()], footik.ABP_VARS)
        self.assertTrue(all(d in ("(X=0,Y=0,Z=0)", "(P=0,Y=0,R=0)", "0.0") for _, _, d in footik.ABP_VARS))

    def test_eyes_closed(self):
        """Face tab "Eyes closed" / one eye: the game's additive blink animation on top of the pose, once per lid (limited to its bone),
        alpha = EyeClosedL / R; its kit stand-in is additive."""
        eye = "/Game/Project/Character/Jodi/Animations/Female_EyeClosed"
        self.assertEqual(self.a["additive"], [{"asset": eye, "alpha": "EyeClosedL", "time": 1.0, "bones": ["Eye_L"]},
                                              {"asset": eye, "alpha": "EyeClosedR", "time": 1.0, "bones": ["Eye_R"]}])   # held on the closed frame, never played
        self.assertEqual(self.stubs, [{"type": "animsequence_stub", "path": eye, "skeleton": self.a["skeleton"], "additive": True}])

    def test_nodes(self):
        # floor compensation first, then the scale nodes (23), the leg shift, the rotation nodes (4)
        nodes = self.a["nodes"][:-15 - len(fsh.abp_nodes())]; late = nodes[-len(bg.ROTATIONS) * 2 - 2:-len(bg.ROTATIONS) * 2]
        self.assertEqual(late, [{"bone": "thigh_l", "kind": "translate", "var": "LegShiftL"}, {"bone": "thigh_r", "kind": "translate", "var": "LegShiftR"}])   # behind pelvis' scale, which would scale the shift
        nodes = [n for n in nodes if n not in late]; shifts = [n for n in nodes if n.get("kind") == "translate"]; rots = [n for n in nodes if n.get("kind") == "rotate"]
        scales = [n for n in nodes if n.get("kind") not in ("translate", "rotate")]
        self.assertEqual(nodes[:len(shifts)], shifts); self.assertEqual(len(scales), 25); self.assertEqual(nodes[-len(rots):], rots)
        self.assertEqual([(n["bone"], n["var"]) for n in shifts], [(b, v) for v, bs in bg.SHIFTS for b in bs])
        self.assertEqual([n["bone"] for n in scales], [b for _, bs, _ in bg.ALL_GROUPS for b in bs])
        self.assertEqual([(n["bone"], n["var"]) for n in rots], [(b, v) for v, bs in bg.ROTATIONS for b in bs])
        for n in scales:
            self.assertEqual(n["var"], {b: v for v, bs, _ in bg.ALL_GROUPS for b in bs}[n["bone"]]); self.assertEqual(n["mode"], dict((v, m) for v, _, m in bg.ALL_GROUPS)[n["var"]])

    def test_shift_formulas(self):
        # root: sole S below the mesh origin scaled by h -> component-space shift S(1 - 1/h) keeps it on the floor; feet: A(f - 1) keeps the heel down
        self.assertAlmostEqual(bg.root_shift(1.0), 0.0); self.assertLess(bg.root_shift(0.9), 0); self.assertGreater(bg.root_shift(1.2), 0)
        self.assertAlmostEqual(bg.root_shift(0.9) * 0.9, -(1 - 0.9) * bg.SOLE_BELOW_ORIGIN)   # world shift = component shift x h
        self.assertAlmostEqual(bg.feet_shift(1.0), 0.0); self.assertAlmostEqual(bg.feet_shift(0.8), -0.2 * bg.ANKLE_TO_SOLE); self.assertAlmostEqual(bg.feet_shift(1.1), 0.1 * bg.ANKLE_TO_SOLE)


if __name__ == "__main__": unittest.main()
