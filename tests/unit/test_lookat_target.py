"""Look-at, "look at this point" (plan Task 7, spec internal design notes "Schau auf diesen Punkt"):
BP_AltUILookAt's SetExternalTarget / ClearExternalTarget for other mods - one owner at a time, the target instead of the camera in
Geometry (DW = target - eye middle), the camera situations / cone / distance not applied, smile / tilt / glances / saccades off, Weight
scales FollowStrength, the player's switch and the hard stops (cutscene, aiming, dead, hidden, first person) still win.

The driver runs in lookat_bp_eval against lookat_fakes (as test_lookat_gen), with BenenG47's v0.3 values (the defaults)."""
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import lookat_fakes as fakes  # noqa: E402
from lookat_fakes import advance, point_at, miss_deg_to  # noqa: E402
import gen_lookat as GL  # noqa: E402

BP = GL.driver()
FADE = float(GL.VALUES["FadeTime"])


def new(world=None, **vals):
    w = world or fakes.World(); r = fakes.start(BP, w, vals)
    return r, w


def set_target(r, owner, location=(0.0, 0.0, 0.0), target=None, socket="None", weight=1.0):
    return r.function("SetExternalTarget", Owner=owner, Location=tuple(location), Target=target, Socket=socket, Weight=weight)["ok"]


def clear_target(r, owner):
    return r.function("ClearExternalTarget", Owner=owner)["ok"]


class Interface(unittest.TestCase):
    def test_functions_and_variables(self):
        fns = {f["name"]: f for f in BP["functions"]}
        self.assertEqual([(p["name"], p["type"]) for p in fns["SetExternalTarget"]["inputs"]],
                         [("Owner", GL.OBJ_T), ("Location", GL.VEC), ("Target", "object:" + GL.E_ACTOR), ("Socket", "name"),
                          ("Weight", "float")])
        self.assertEqual([(p["name"], p["type"]) for p in fns["SetExternalTarget"]["outputs"]], [("ok", "bool")])
        self.assertEqual([(p["name"], p["type"]) for p in fns["ClearExternalTarget"]["inputs"]], [("Owner", GL.OBJ_T)])
        self.assertEqual([(p["name"], p["type"]) for p in fns["ClearExternalTarget"]["outputs"]], [("ok", "bool")])
        vs = {v["name"]: v for v in BP["variables"]}
        self.assertEqual(vs["ExtOwner"]["type"], GL.OBJ_T)
        self.assertEqual(vs["ExtLocation"]["type"], GL.VEC)
        self.assertEqual(vs["ExtActor"]["type"], "object:" + GL.E_ACTOR)
        self.assertEqual(vs["ExtSocket"]["type"], "name")
        self.assertEqual((vs["ExtWeight"]["type"], float(vs["ExtWeight"]["default"])), ("float", 0.0))

    def test_invalid_owner_refused(self):
        r, w = new()
        self.assertFalse(set_target(r, None, (100.0, 0.0, 150.0)))
        gone = fakes.Owner(); gone.destroyed = True
        self.assertFalse(set_target(r, gone, (100.0, 0.0, 150.0)))
        self.assertIsNone(r.v["ExtOwner"])

    def test_second_owner_refused_first_may_change(self):
        r, w = new(); a, b = fakes.Owner(), fakes.Owner()
        self.assertTrue(set_target(r, a, (100.0, 50.0, 150.0), weight=0.5))
        self.assertFalse(set_target(r, b, (-100.0, 0.0, 150.0)))
        self.assertIs(r.v["ExtOwner"], a); self.assertEqual(r.v["ExtLocation"], (100.0, 50.0, 150.0)); self.assertEqual(r.v["ExtWeight"], 0.5)
        self.assertTrue(set_target(r, a, (10.0, 20.0, 30.0), weight=3.0))                 # same owner: new target, weight clamped
        self.assertEqual(r.v["ExtLocation"], (10.0, 20.0, 30.0)); self.assertEqual(r.v["ExtWeight"], 1.0)

    def test_clear_only_by_the_owner(self):
        r, w = new(); a, b = fakes.Owner(), fakes.Owner()
        set_target(r, a, (100.0, 50.0, 150.0))
        self.assertFalse(clear_target(r, b)); self.assertIs(r.v["ExtOwner"], a)
        self.assertTrue(clear_target(r, a)); self.assertIsNone(r.v["ExtOwner"]); self.assertIsNone(r.v["ExtActor"])
        self.assertTrue(set_target(r, b, (1.0, 2.0, 3.0)))                                  # free again

    def test_a_gone_owner_frees_the_slot(self):
        r, w = new(); a, b = fakes.Owner(), fakes.Owner()
        set_target(r, a, (100.0, 50.0, 150.0)); a.destroyed = True
        self.assertTrue(set_target(r, b, (1.0, 2.0, 3.0)))

    def test_set_wakes_the_driver(self):
        r, w = new(On=True, Play=False, Moving=False, Panel=False, FreeCam=False, Photo=False, RagCam=False, Poses=False, Closeup=False,
                   Scoot=False, Flying=False)                                                             # every situation off: master off, asleep
        w.cam_at(10.0, 0.0, 150.0); advance(r, w, 1.0); self.assertFalse(r.me.tick_enabled)
        p = point_at(w, -40.0, 0.0, 150.0); self.assertTrue(set_target(r, fakes.Owner(), p))
        self.assertTrue(r.me.tick_enabled)
        advance(r, w, 3.0); self.assertEqual(r.v["S_o_on"], 1.0)                             # the camera situations do not apply
        self.assertLess(miss_deg_to(w, p), 1.0)


class Looking(unittest.TestCase):
    def test_looks_at_the_target_not_the_camera_behind(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0); advance(r, w, 1.0)
        self.assertEqual(r.v["S_o_on"], 0.0)                                                   # the camera behind: no look
        p = point_at(w, -60.0, 0.0, 150.0); self.assertTrue(set_target(r, fakes.Owner(), p))   # to her left
        advance(r, w, 3.0)
        m = w.player.Mesh
        self.assertEqual(r.v["S_o_on"], 1.0); self.assertEqual(m.pp.AHead, 1.0)
        self.assertLess(miss_deg_to(w, p), 1.0, miss_deg_to(w, p))
        hf = m.head_fwd_world(); self.assertLess(hf[1], -0.3)                                  # the head turned left (world -Y)

    def test_outside_the_cone_and_beyond_max_dist(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0)
        p = point_at(w, 130.0, 0.0, 2000.0)                                                     # Cone 120, MaxDist 350
        set_target(r, fakes.Owner(), p); advance(r, w, 3.0)
        self.assertEqual(r.v["S_o_on"], 1.0)

    def test_change_of_target_followed(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0); o = fakes.Owner()
        set_target(r, o, point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0)
        p = point_at(w, 35.0, 10.0, 200.0); self.assertTrue(set_target(r, o, p)); advance(r, w, 3.0)
        self.assertLess(miss_deg_to(w, p), 1.0)

    def test_an_actor_and_its_socket(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0)
        base = point_at(w, -40.0, -20.0, 150.0); head = point_at(w, -40.0, 15.0, 150.0)
        mesh = fakes.PropMesh(base, {"head": head}); prop = fakes.Prop(base, root=fakes.Capsule(), comps=(mesh,))   # a character
        set_target(r, fakes.Owner(), target=prop, socket="head"); advance(r, w, 3.0)
        self.assertLess(miss_deg_to(w, head), 1.0)
        prop2 = fakes.Prop(base, root=fakes.PropMesh(base, {"head": head}))                    # the mesh as root
        r2, w2 = new(); w2.cam_at(180.0, 0.0, 150.0); set_target(r2, fakes.Owner(), target=prop2, socket="head"); advance(r2, w2, 3.0)
        self.assertLess(miss_deg_to(w2, head), 1.0)
        r3, w3 = new(); w3.cam_at(180.0, 0.0, 150.0); set_target(r3, fakes.Owner(), target=prop); advance(r3, w3, 3.0)   # no socket
        self.assertLess(miss_deg_to(w3, base), 1.0)

    def test_an_actor_that_moves(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0)
        prop = fakes.Prop(point_at(w, -40.0, 0.0, 150.0)); set_target(r, fakes.Owner(), target=prop); advance(r, w, 3.0)
        prop.loc = point_at(w, 30.0, 0.0, 150.0); advance(r, w, 3.0)
        self.assertLess(miss_deg_to(w, prop.loc), 1.0)

    def test_owner_destroyed_back_to_the_camera_over_fade_time(self):
        r, w = new(Saccades=False, Glances=False); w.cam_at(180.0, 0.0, 150.0); o = fakes.Owner()
        set_target(r, o, point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0); self.assertEqual(r.v["S_o_on"], 1.0)
        o.destroyed = True; advance(r, w, FADE * 0.5)
        self.assertEqual(r.v["S_mode"], 3.0); self.assertEqual(r.v["S_o_on"], 1.0)             # fading, not snapped
        advance(r, w, FADE * 0.5 + 0.3)
        self.assertEqual(r.v["S_o_on"], 0.0); self.assertEqual(w.player.Mesh.pp.AHead, 0.0)
        w.cam_at(15.0, 0.0, 150.0); advance(r, w, 3.0)                                          # the camera as before
        self.assertEqual(r.v["S_o_on"], 1.0); self.assertLess(w.miss_deg(), 1.5)

    def test_clear_back_to_the_camera_in_front(self):
        r, w = new(Saccades=False, Glances=False); w.cam_at(20.0, 0.0, 150.0); o = fakes.Owner()
        set_target(r, o, point_at(w, -50.0, 0.0, 150.0)); advance(r, w, 3.0)
        clear_target(r, o); advance(r, w, 3.0)
        self.assertLess(w.miss_deg(), 1.5)

    def test_player_values_kept(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0)
        before = {k: r.v[k] for k in GL.VALUES}
        set_target(r, fakes.Owner(), point_at(w, -40.0, 0.0, 150.0), weight=0.5); advance(r, w, 2.0)
        self.assertEqual({k: r.v[k] for k in GL.VALUES}, before)


class Suppressed(unittest.TestCase):
    def test_gaze_off(self):
        r, w = new(On=False); w.cam_at(180.0, 0.0, 150.0)
        set_target(r, fakes.Owner(), point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0)
        self.assertEqual(r.v["S_o_on"], 0.0); self.assertEqual(w.player.Mesh.pp.AHead, 0.0); self.assertEqual(w.player.Mesh.morph_log, [])

    def test_aiming(self):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0); w.player.aiming = True
        set_target(r, fakes.Owner(), point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0)
        self.assertEqual(r.v["S_o_on"], 0.0)

    def test_dead_and_hidden(self):
        for setup in (lambda w: setattr(w.player, "Health", 0.0), lambda w: setattr(w.mgr, "JodiHidden", True)):
            r, w = new(); w.cam_at(180.0, 0.0, 150.0); setup(w)
            set_target(r, fakes.Owner(), point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0)
            self.assertEqual(r.v["S_o_on"], 0.0)

    def test_first_person_checks_the_real_camera(self):
        r, w = new(); w.cam_at(0.0, 0.0, 10.0)                                                  # the camera in her head
        set_target(r, fakes.Owner(), point_at(w, -40.0, 0.0, 150.0)); advance(r, w, 3.0)
        self.assertEqual(r.v["S_o_on"], 0.0)

    def test_no_smile_tilt_glances_saccades(self):
        r, w = new(NoticeSmile=True, SmileChance=100.0, Tilt=True, TiltAfter=1.0, Glances=True, GlanceMin=0.5, GlanceMax=0.6,
                   Saccades=True, SaccadeMin=0.1, SaccadeMax=0.2)
        w.cam_at(180.0, 0.0, 150.0); set_target(r, fakes.Owner(), point_at(w, -30.0, 0.0, 150.0))
        for _ in range(int(6.0 * 60)):
            advance(r, w, 1 / 60)
            self.assertEqual(r.v["S_smile_t"], -1.0); self.assertEqual(r.v["S_o_smile"], 0.0)
            self.assertEqual(r.v["S_glance_t"], -1.0); self.assertEqual((r.v["S_sacc_y"], r.v["S_sacc_p"]), (0.0, 0.0))
        self.assertEqual(r.v["S_o_on"], 1.0); self.assertEqual(r.v["S_o_tilt"], 0.0)
        self.assertFalse([x for x in w.player.Mesh.morph_log if x[0] == "Face_Smile" and x[1] > 0.0])
        self.assertTrue(r.v["NoticeSmile"] and r.v["Tilt"] and r.v["Glances"] and r.v["Saccades"])   # the player's values untouched
        # the same without a target: the camera in front brings them (the check above is not vacuous); the tilt needs steady eye
        # contact, so it runs without glances
        for glances, want in ((True, ("smile", "glance", "sacc")), (False, ("tilt",))):
            r2, w2 = new(NoticeSmile=True, SmileChance=100.0, Tilt=True, TiltAfter=1.0, Glances=glances, GlanceMin=0.5, GlanceMax=0.6,
                         Saccades=True, SaccadeMin=0.1, SaccadeMax=0.2)
            w2.cam_at(-30.0, 0.0, 150.0); seen = set()
            for _ in range(int(6.0 * 60)):
                advance(r2, w2, 1 / 60)
                if r2.v["S_o_smile"] > 0.0: seen.add("smile")
                if r2.v["S_glance_t"] >= 0.0: seen.add("glance")
                if (r2.v["S_sacc_y"], r2.v["S_sacc_p"]) != (0.0, 0.0): seen.add("sacc")
                if r2.v["S_o_tilt"] != 0.0: seen.add("tilt")
            self.assertTrue(set(want) <= seen, (want, seen))


class Weight(unittest.TestCase):
    def head_turn(self, weight):
        r, w = new(); w.cam_at(180.0, 0.0, 150.0)
        set_target(r, fakes.Owner(), point_at(w, -50.0, 0.0, 150.0), weight=weight); advance(r, w, 4.0)
        return abs(r.v["S_o_hy"]), r

    def test_weight_scales_follow_strength(self):
        full, _ = self.head_turn(1.0); half, _ = self.head_turn(0.5); none, r0 = self.head_turn(0.0)
        self.assertGreater(full, half + 5.0); self.assertGreater(half, 1.0)
        self.assertLess(none, 1e-6); self.assertEqual(r0.v["S_o_on"], 1.0)                      # eyes only
        self.assertAlmostEqual(abs(r0.v["S_o_ey"]), GL.VALUES["EyeSideMax"], places=3)


if __name__ == "__main__":
    unittest.main()
