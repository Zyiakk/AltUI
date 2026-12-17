"""BP_AltUILookAt (gen_lookat.py) run by lookat_bp_eval against the fake game (lookat_fakes.py): BenenG47's driver tests of the look-at
test chip, ported from his test_gen.py (v0.1), test_v02_gen.py (v0.2) and test_v03.py (v0.3) in
internal design notes/, plus AltUI's own checks at the end (no manager, CPoseHeld, Wake, the asset).
The v0.1 / v0.2 tests run under his old defaults (lookat_funcs.OLD, his conftest.py), the v0.3 ones with his values.

Port: pytest.approx / parametrize -> lookat_funcs.approx / parametrize; the driver's Manager is set by the test as AltUI's manager
does (his chip looked it up: FindMgr); "a page change" -> the value set + Wake; his nodes and their variables are ABP_BodyScale's
(lookat.py); the lid axes are the constants GL.LID_AXES (his lid_axes() values).

Left out (chip-only, the parts this port drops - page, save game, debug window, loader, FindMgr, test toggles):
  test_gen.py:      test_page_rows (his AltUI page), test_get_value_every_key (his page's Get AltUI Value), test_save_and_load
                    (his SaveGame), test_reset_one_tab (his page's reset buttons), test_f4_debug_off_stops_its_timer (debug window);
                    halves of: test_no_world_scans_in_tick (no AltUI: FindMgr retries and she looks anyway - here she lets go,
                    test_no_manager_*), test_lids_follow_eyes_down (LidFlip, his test toggle).
  test_v02_gen.py:  test_page_v02_rows (page), test_gain_slider_is_live (a page change; the gain itself: test_k17_*),
                    test_debug_line_shows_smile_and_tilt (debug window).
  test_v03.py:      test_page_rows (page).
  Whole files: test_build.py (his chip's build / pak), test_body.py (his chip's body copy), test_engine_names.py (needs the UE
  sources), test_model.py / test_sim.py / test_v02_model.py (ported in Task 2: test_lookat_model.py, test_lookat_sim.py),
  test_lint.py (-> test_lookat_lint.py, without the kit test).
"""
import math
import os
import sys

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import lookat_bp_eval as bp_eval  # noqa: E402
import lookat_fakes as fakes  # noqa: E402
from lookat_fakes import advance  # noqa: E402
from lookat_funcs import approx, parametrize  # noqa: E402
import gen_lookat as GL  # noqa: E402
import lookat  # noqa: E402
import lookat_model as M  # noqa: E402
import lookat_model as LM  # noqa: E402
import lookat_sim  # noqa: E402

BP = GL.driver()


def new(world=None, **vals):
    w = world or fakes.World(); r = fakes.start(BP, w, vals)      # the manager sets Manager (his chip looked it up: FindMgr)
    return r, w


def idle_rate(r):
    """Back to the low-rate checks: RealTime on (default) = tick every frame, paced by the real clock in the event graph (review F2:
    UE counts tick intervals in world time); RealTime off = the 1 / CheckRate tick interval (T3-4)."""
    ci = 1.0 / float(r.v["CheckRate"])
    return r.v["S_mode"] == 0.0 and r.me.tick_interval == approx(0.0 if r.v["RealTime"] else ci)


def quiet(**kw):
    """The v0.1 checks: no random life, and (v0.2) no notice blink / smile / tilt moving things after she settled."""
    d = dict(Saccades=False, Glances=False, NoticeBlink=False, NoticeSmile=False, Tilt=False); d.update(kw); return d


# ---------------------------------------------------------------- assets
def test_abp_nodes():
    n = lookat.abp_nodes()                                  # his nodes live in ABP_BodyScale now (lookat.py, Task 4)
    assert [(x["bone"], x["kind"], x["var"], x["alpha_var"], x.get("space", "component")) for x in n] == [
        ("spine_03", "rotate", "SpineRot", "AHead", "component"), ("neck_01", "rotate", "NeckRot", "AHead", "component"),
        ("head", "rotate", "HeadRot", "AHead", "component"),
        ("upperarm_l", "rotate", "ArmRot", "AHead", "component"), ("upperarm_r", "rotate", "ArmRot", "AHead", "component"), ("Eye_L", "rotate", "LidRotL", "ALid", "bone"),
        ("Eye_R", "rotate", "LidRotR", "ALid", "bone")]


def test_abp_defaults_zero():
    vs = {n: {"type": t, "default": d} for n, t, d in lookat.ABP_VARS}      # ABP_BodyScale's look-at variables (lookat.py)
    for v in GL.ABP_ROTS:                                   # T5-2: no text = the rotator type default (zero); "(Pitch=..)" fails in BPGen
        assert vs[v]["type"] == GL.ROT and not vs[v].get("default")
    for v in ("AHead", "ALid"): assert float(vs[v]["default"]) == 0.0


def test_lid_axes_in_bone_space():
    """AltUI's lid delta is in the eye's PARENT space; a bone-space node needs R_ref^T axis (T3-6): Eye_L -> -Z, Eye_R -> +Z. His
    lid_axes() computed them; the port keeps the values his chip used (GL.LID_AXES)."""
    ax = GL.LID_AXES
    assert ax["Eye_L"] == approx((0.0, 0.0, -1.0), abs=0.002) and ax["Eye_R"] == approx((0.0, 0.0, 1.0), abs=0.002)


# ---------------------------------------------------------------- the compiled model in the Blueprint
def test_compiled_step_matches_model():
    r, w = new(); s = M.new_state(); P = dict(M.DEFAULTS); P.update(quiet())
    for k, v in quiet().items(): r.v[k] = v
    seq = [(True, 15.0, 5.0, 0.0, 0.0, 150.0)] * 60 + [(True, -35.0, -12.0, 4.0, 2.0, 150.0)] * 60 + [(False, -35.0, -12.0, 4.0, 2.0, 150.0)] * 50
    for allowed, cy, cp, py, pp, dist in seq:
        inp = M.inputs(dt=1 / 60, allowed=allowed, cam=(cy, cp), ph=(py, pp), eye=(cy - py - s.h_y, cp - pp - s.h_p), face=(2.0, -1.0),
                       dist=dist, rnd=(0.5,) * 9)
        for k, v in inp.items(): r.v["In_" + k] = v
        r.function("Look_step"); M.step(s, inp, P)
        for k in ("mode", "h_y", "h_p", "e_y", "e_p", "o_lid", "o_on", "sleep"):
            assert r.v["S_" + k] == approx(getattr(s, k), abs=1e-6), k


# ---------------------------------------------------------------- the driver against the fake game
def test_off_sleeps_and_writes_nothing():
    r, w = new(On=False); w.cam_at(10, 0, 150)
    advance(r, w, 1.0)
    assert not r.me.tick_enabled
    assert w.player.Mesh.morph_log == [] and w.player.Mesh.pp.AHead == 0.0


def test_toggle_wakes():
    """His page change woke the tick; in AltUI the manager sets the value and calls Wake (plan Task 6)."""
    r, w = new(On=False); advance(r, w, 0.5); assert not r.me.tick_enabled
    r.v["On"] = True; r.function("Wake")
    assert r.me.tick_enabled and r.v["On"] is True


def test_idle_low_rate_no_writes():
    r, w = new(); w.cam_at(170, 0, 150)                                 # behind her
    advance(r, w, 2.0)
    assert idle_rate(r)
    assert w.player.Mesh.morph_log == [] and w.player.Mesh.pp.AHead == 0.0
    n = sum(1 for c in r.calls if c[0] == "GetPostProcessInstance")
    assert n <= 2.0 * GL.VALUES["CheckRate"] + 2                         # ~8 checks a second, not 60


@parametrize("side,up", [(30.0, 10.0), (-25.0, -8.0), (40.0, 0.0), (-30.0, 30.0), (0.0, 0.0)])
def test_looks_at_the_camera(side, up):
    """K1: after settling, her eyes look at the camera (head turned toward it, eyes the rest), whatever side."""
    r, w = new(**quiet()); w.cam_at(side, up, 150.0)
    advance(r, w, 3.0)
    m = w.player.Mesh
    assert r.me.tick_interval == 0.0 and m.pp.AHead == 1.0
    assert w.miss_deg() < 1.0, w.miss_deg()
    hf = m.head_fwd_world()
    if abs(side) > 5: assert math.copysign(1, math.degrees(math.atan2(hf[1], hf[0]))) == math.copysign(1, side)   # the head turned that way


def test_pose_head_reference():
    """A playing pose: the turn is added on top of the pose's own head and she still looks at the camera."""
    r, w = new(**quiet()); w.player.Mesh.anim_yaw = 20.0; w.player.Mesh.anim_pitch = -10.0
    setattr(w.player, "Action Animation Name Current", "SomePose")
    w.cam_at(-10.0, 5.0, 150.0)
    advance(r, w, 3.0)
    assert r.v["S_ref_pose"] == 1.0 and w.miss_deg() < 1.0


def test_play_body_reference():
    """Play (HeadFromPlay = Body): the angles are measured from her body, so a turned animation head is replaced."""
    r, w = new(**quiet()); w.player.Mesh.anim_yaw = 20.0
    w.cam_at(0.0, 0.0, 150.0)
    advance(r, w, 3.0)
    assert r.v["S_ref_pose"] == 0.0 and w.miss_deg() < 1.0
    assert r.v["In_ph_y"] == approx(20.0, abs=0.5)


def test_actor_turned():
    r, w = new(**quiet()); w.player.yaw = 130.0; w.cam_at(20.0, 0.0, 150.0)
    advance(r, w, 3.0)
    assert w.miss_deg() < 1.0


def test_morph_writes_only_on_change():
    r, w = new(**quiet()); w.cam_at(20.0, 5.0, 150.0)
    advance(r, w, 4.0)
    m = w.player.Mesh; n0 = len(m.morph_log)
    advance(r, w, 0.5)
    assert len(m.morph_log) == n0                                        # settled: nothing rewritten
    m.morphs["Face_Eye2Right"] = 0.0                                     # AltUI's Apply Face wiped it
    advance(r, w, 1 / 60)
    assert m.morphs["Face_Eye2Right"] > 0.0


def test_release_restores_face_values():
    w = fakes.World(); w.mgr.FaceValues = {"Face_Eye2Right": 0.3, "Face_Eye2Up": 0.1}
    r, w = new(w, **quiet()); w.cam_at(-20.0, 0.0, 150.0)
    advance(r, w, 2.0)
    m = w.player.Mesh; assert m.morphs["Face_Eye2Left"] > 0.1
    w.cam_at(175.0, 0.0, 150.0)
    advance(r, w, 2.0)
    assert m.pp.AHead == 0.0 and m.pp.ALid == 0.0 and m.pp.HeadRot == (0.0, 0.0, 0.0)
    assert m.morphs["Face_Eye2Right"] == approx(0.3) and m.morphs["Face_Eye2Up"] == approx(0.1)
    assert m.morphs["Face_Eye2Left"] == 0.0 and m.morphs["Face_Eye2Down"] == 0.0
    assert idle_rate(r)


def test_face_tab_gaze_while_fading():
    """Outside the cone the eyes go back to the Face tab gaze (AltUI's FaceValues), not to straight ahead."""
    w = fakes.World(); w.mgr.FaceValues = {"Face_Eye2Right": 0.4}
    r, w = new(w, **quiet())
    advance(r, w, 0.5)
    assert r.v["In_face_y"] == approx(0.4 * w.mgr.BodyGazeRightDeg)          # v0.2: the measured angle (A7), was 25; AltUI: the body's (manager)


def test_no_world_scans_in_tick():
    """No lookups at all: the manager sets Manager. His second half (no AltUI: a lookup every 5 s, she still looks) is chip-only - in
    AltUI the driver without a manager lets go and stops ticking (test_no_manager_*)."""
    r, w = new(**quiet()); w.cam_at(10.0, 0.0, 150.0)
    advance(r, w, 2.0)
    assert len(w.class_lookups) == 0 and w.miss_deg() < 1.0


def test_no_lookat_body():
    w = fakes.World(); w.player.Mesh.pp = fakes.OtherABP()
    r, w = new(w); w.cam_at(10.0, 0.0, 150.0)
    advance(r, w, 1.0)
    assert w.player.Mesh.morph_log == [] and r.v["Reason"] == "no look-at body"


def test_body_swap_while_looking():
    r, w = new(**quiet()); w.cam_at(-20.0, 0.0, 150.0); advance(r, w, 2.0)
    w.player.Mesh.pp = fakes.OtherABP(); advance(r, w, 0.5)
    assert r.v["Written"] is False and r.v["S_mode"] == 0.0
    m = w.player.Mesh; assert m.morphs["Face_Eye2Left"] == 0.0


@parametrize("setup,switch", [
    (lambda w: setattr(w, "photo", True), "Photo"),
    (lambda w: setattr(w.mgr, "CamMode", 2), "Photo"),
    (lambda w: setattr(w.mgr, "CamMode", 1), "FreeCam"),
    (lambda w: setattr(w.mgr, "CamMode", 3), "RagCam"),
    (lambda w: setattr(w.mgr, "PanelOpen", True), "Panel"),
    (lambda w: setattr(w.mgr, "IdlePoseOn", True), "Poses"),
    (lambda w: setattr(w.player, "vel", (200.0, 0.0, 0.0)), "Moving"),
    (lambda w: setattr(w, "view_target", fakes.Closeup()), "Closeup"),
    (lambda w: None, "Play"),
])
def test_each_switch_blocks(setup, switch):
    r, w = new(**quiet()); setup(w); w.cam_at(15.0, 0.0, 150.0)
    advance(r, w, 2.0); assert r.v["S_allowed"] == 1.0 and w.player.Mesh.pp.AHead == 1.0, switch
    r2, w2 = new(**quiet(**{switch: False})); setup(w2); w2.cam_at(15.0, 0.0, 150.0)
    advance(r2, w2, 2.0)
    assert r2.v["S_allowed"] == 0.0 and w2.player.Mesh.pp.AHead == 0.0, switch


@parametrize("setup", [
    lambda w: setattr(w, "view_target", fakes.Other()),                  # a cutscene camera
    lambda w: setattr(w.player, "Health", 0.0),
    lambda w: setattr(w.mgr, "JodiHidden", True),
    lambda w: setattr(w.mgr, "CPRecOn", True),                           # AltUI's recorder: the turn must not end up in the recording
])
def test_always_off(setup):
    r, w = new(**quiet()); setup(w); w.cam_at(15.0, 0.0, 150.0)
    advance(r, w, 2.0)
    assert r.v["S_allowed"] == 0.0 and w.player.Mesh.pp.AHead == 0.0


def test_first_person_off():
    r, w = new(**quiet()); w.cam = tuple(w.player.Mesh.GetSocketLocation({"InSocketName": "head"}))
    advance(r, w, 1.0)
    assert r.v["In_first_person"] is True and w.player.Mesh.pp.AHead == 0.0


def test_lids_follow_eyes_down():
    """Looking down lowers the lids: a positive angle about each eye's bone-space axis (T3-6). (His LidFlip half is gone with the
    chip's test toggle.)"""
    r, w = new(**quiet()); w.cam_at(0.0, -25.0, 150.0)
    advance(r, w, 3.0)
    m = w.player.Mesh; assert m.pp.ALid == 1.0
    lid = r.v["S_o_lid"]; assert lid > 3.0
    assert m.pp.LidRotL == approx(bp_eval._axis_rot(GL.LID_AXES["Eye_L"], lid), abs=1e-6)
    assert m.pp.LidRotR == approx(bp_eval._axis_rot(GL.LID_AXES["Eye_R"], lid), abs=1e-6)


def test_saccades_move_eyes_only_a_little():
    r, w = new(); w.cam_at(10.0, 0.0, 150.0)
    worst = 0.0
    for _ in range(300):
        advance(r, w, 1 / 30)
        if w.t > 2.0 and not r.v["S_glance_t"] >= 0.0: worst = max(worst, w.miss_deg())
    assert worst < GL.VALUES["SaccadeSize"] + 1.0


def test_no_struct_text_on_variables_or_pins():
    """BPGen dry run 1 (2026-12-11): "Can't parse default value '(Pitch=0.0,Yaw=0.0,Roll=0.0)' ... Property: HeadRot" x9 - variable
    defaults and pin values go through Unreal's K2 text (P,Y,R), not ImportText. Zero rotators: no default / a MakeRotator node."""
    bad = []
    for a in GL.build():
        for v in a.get("variables", []):
            if "Pitch=" in str(v.get("default", "")): bad.append((a["path"], "var", v["name"]))
        gs = [f["graph"] for f in a.get("functions", [])] + ([a["event_graph"]] if a.get("event_graph") else [])
        for g in gs:
            for n in g["nodes"]:
                for k, val in (n.get("inp") or n.get("in") or {}).items():   # AltUI's bpdsl: "in"
                    if isinstance(val, str) and "Pitch=" in val: bad.append((a["path"], n["id"], k))
    assert not bad, bad


# ---------------------------------------------------------------- final review findings (2026-12-11)
def test_f1_play_cone_from_her_body_not_the_turned_head():
    """Review F1: in play the game's aim offset turns her head AWAY from a camera 30 deg off her front (ledger T0: ~2x the angle).
    The cone must be measured from her body then (HeadFromPlay = Body), or a camera plainly in front is 'outside'."""
    r, w = new(**quiet()); w.player.Mesh.anim_yaw = -60.0          # the game turned her head 60 deg to her left
    w.cam_at(30.0, 0.0, 150.0)                                      # camera 30 deg to her right: inside a 60 deg cone of her body
    advance(r, w, 3.0)
    assert r.v["S_mode"] == 2.0 and w.miss_deg() < 1.0, (r.v["S_mode"], w.miss_deg())


def test_f1_pose_cone_still_from_the_pose_head():
    r, w = new(**quiet()); w.player.Mesh.anim_yaw = -60.0
    setattr(w.player, "Action Animation Name Current", "SomePose")
    w.cam_at(30.0, 0.0, 150.0)                                      # 90 deg from the pose's head: outside
    advance(r, w, 3.0)
    assert r.v["S_mode"] == 0.0 and w.player.Mesh.pp.AHead == 0.0


@parametrize("real", [True, False])
def test_f2_frozen_time(real):
    """Review F2: AltUI's Freeze (global dilation 0.0001). With RealTime on (default) the actor runs at real speed (CustomTimeDilation
    1/dilation, idle interval scaled) - she still notices and looks; off: game speed (nothing in practice)."""
    w = fakes.World(); w.dilation = 0.0001
    r, w = new(w, **quiet(RealTime=real)); w.cam_at(20.0, 0.0, 150.0)
    advance(r, w, 3.0)
    if real:
        assert r.me.CustomTimeDilation == approx(10000.0) and w.miss_deg() < 1.0
    else:
        assert r.me.CustomTimeDilation == approx(1.0) and w.player.Mesh.pp.AHead == 0.0


def test_f2_frozen_idle_checks_at_real_rate():
    w = fakes.World(); w.dilation = 0.0001
    r, w = new(w, RealTime=True); w.cam_at(170.0, 0.0, 150.0)          # v0.2: RealTime is off by default now (Ben), tested on
    advance(r, w, 2.0)
    n = sum(1 for c in r.calls if c[0] == "GetPostProcessInstance")
    assert GL.VALUES["CheckRate"] <= n <= 2.0 * GL.VALUES["CheckRate"] + 3, n


@parametrize("real", [True, False])
def test_f2_normal_time_untouched(real):
    r, w = new(RealTime=real); w.cam_at(170.0, 0.0, 150.0); advance(r, w, 2.0)
    assert r.me.CustomTimeDilation == approx(1.0) and idle_rate(r)
    n = sum(1 for c in r.calls if c[0] == "GetPostProcessInstance")
    assert 2 * GL.VALUES["CheckRate"] - 2 <= n <= 2 * GL.VALUES["CheckRate"] + 2, n     # ~8 full checks a second either way


def test_f3_body_reference_follows_the_mesh():
    """Review F3: AltUI's panel drag turns the MESH 40 deg; 'Body' = her mesh's facing, so a camera 20 deg to her (mesh) right turns
    the head HeadShare x 20 to her right of the mesh - not measured from the capsule."""
    r, w = new(**quiet(HeadFromPlay=0.0)); m = w.player.Mesh; m.rel_yaw = 40.0
    w.mesh_cam_at(20.0, 0.0, 150.0)
    advance(r, w, 3.0)
    hf = m.head_fwd_world(); hy = math.degrees(math.atan2(hf[1], hf[0])) - (w.player.yaw + m.rel_yaw)
    assert r.v["S_ref_pose"] == 0.0 and w.miss_deg() < 1.0
    assert hy == approx(GL.VALUES["HeadShare"] / 100.0 * 20.0, abs=2.5), hy


def test_f5_off_on_a_normal_body_sleeps():
    """Review F5: another body chip (no look-at AnimBP) with the mod Off: the tick switches off, not 8 checks a second forever."""
    r, w = new(On=False); w.player.Mesh.pp = fakes.OtherABP()
    advance(r, w, 1.0)
    assert not r.me.tick_enabled
    r2, w2 = new(); w2.player.Mesh.pp = fakes.OtherABP()            # On: keeps checking (a chip switch has no event)
    advance(r2, w2, 1.0)
    assert r2.me.tick_enabled



# ================================================================ v0.2 (his test_v02_gen.py)
# ---------------------------------------------------------------- the page
# ---------------------------------------------------------------- A7 / K17: the measured gains in the driver
@parametrize("side,up", [(30.0, 10.0), (-25.0, -8.0), (40.0, 0.0), (-30.0, 30.0), (12.0, -20.0)])
def test_k17_eyes_land_on_the_camera_with_the_real_morph_angles(side, up):
    """The fake mesh turns the eyes by the REAL measured angles (fakes.MESH_GAZE); v0.1's 25 / 20 missed by 4-7 deg here."""
    r, w = new(**quiet()); w.cam_at(side, up, 150.0)
    advance(r, w, 3.0)
    assert w.miss_deg() < 1.0, w.miss_deg()


def test_k17_face_tab_reading_uses_the_same_angles():
    w = fakes.World(); w.mgr.FaceValues = {"Face_Eye2Right": 0.4, "Face_Eye2Down": 0.5}
    r, w = new(w, **quiet()); advance(r, w, 0.5)
    assert r.v["In_face_y"] == approx(0.4 * w.mgr.BodyGazeRightDeg)
    assert r.v["In_face_p"] == approx(-0.5 * w.mgr.BodyGazeDownDeg)
    w.mgr.FaceValues = {"Face_Eye2Left": 0.2, "Face_Eye2Up": 0.3}; advance(r, w, 0.5)
    assert r.v["In_face_y"] == approx(-0.2 * w.mgr.BodyGazeLeftDeg)
    assert r.v["In_face_p"] == approx(0.3 * w.mgr.BodyGazeUpDeg)


def test_k17_angles_are_the_bodys_from_the_manager():
    """AltUI (plan Task 9): the four angles are Jodi's body's - the manager's BodyGaze*Deg (Apply Body Gaze), read by ReadSit and Push;
    the driver has no gaze angle variables of its own."""
    w = fakes.World(); w.mgr.BodyGazeLeftDeg, w.mgr.BodyGazeRightDeg, w.mgr.BodyGazeUpDeg, w.mgr.BodyGazeDownDeg = 50.0, 45.0, 40.0, 30.0
    w.mgr.FaceValues = {"Face_Eye2Left": 0.2, "Face_Eye2Down": 0.5}
    r, w = new(w, **quiet()); advance(r, w, 0.5)
    assert r.v["In_face_y"] == approx(-0.2 * 50.0) and r.v["In_face_p"] == approx(-0.5 * 30.0)
    w.mgr.FaceValues = {}
    for side, up, dirs in ((12.0, 8.0, ("Face_Eye2Right", "Face_Eye2Up")), (-12.0, -8.0, ("Face_Eye2Left", "Face_Eye2Down"))):
        w.cam_at(side, up, 150.0); advance(r, w, 3.0); m = w.player.Mesh
        ey, ep = r.v["S_o_ey"], r.v["S_o_ep"]
        assert abs(ey) > 1.0 and abs(ep) > 1.0, (ey, ep)
        want = {"Face_Eye2Right": max(0.0, ey) / 45.0, "Face_Eye2Left": max(0.0, -ey) / 50.0, "Face_Eye2Up": max(0.0, ep) / 40.0,
                "Face_Eye2Down": max(0.0, -ep) / 30.0}
        for n in GL.EYE_MORPHS: assert m.morphs[n] == approx(min(1.0, want[n]), abs=1.5e-3), (n, m.morphs[n], want[n])   # WriteMorph skips < 0.001
        assert all(m.morphs[n] > 0.0 for n in dirs)
    assert not any(k in r.v for k in GL.BODY_GAZE)


# ---------------------------------------------------------------- notice reaction: the smile
def test_smile_on_top_of_the_face_tab_and_given_back():
    w = fakes.World(); w.mgr.FaceValues = {"Face_Smile": 0.1}
    r, w = new(w, **quiet(NoticeSmile=True, SmileChance=100.0)); w.cam_at(10.0, 0.0, 150.0)
    m = w.player.Mesh; peak = 0.0
    for _ in range(int(3.0 * 60)):
        advance(r, w, 1 / 60); peak = max(peak, m.morphs.get("Face_Smile", 0.0))
    assert peak == approx(0.1 + GL.VALUES["SmileAmount"] / 100.0, abs=1e-6)
    assert m.morphs["Face_Smile"] == approx(0.1, abs=1e-6)                      # envelope over: the Face tab's value
    w.cam_at(175.0, 0.0, 150.0); advance(r, w, 2.0)
    assert m.morphs["Face_Smile"] == approx(0.1)


def test_smile_without_altui_value_is_removed_after():
    r, w = new(**quiet(NoticeSmile=True, SmileChance=100.0, SmileHold=10.0)); w.cam_at(10.0, 0.0, 150.0)
    advance(r, w, 2.0)
    m = w.player.Mesh; assert m.morphs["Face_Smile"] == approx(GL.VALUES["SmileAmount"] / 100.0, abs=1e-6)
    w.cam_at(175.0, 0.0, 150.0); advance(r, w, 2.0)
    assert m.morphs.get("Face_Smile", 0.0) == 0.0
    assert ("Face_Smile", 0.0, "true") in [(n, v, str(b).lower()) for n, v, b in m.morph_log]


def test_no_smile_writes_when_switched_off():
    r, w = new(**quiet()); w.cam_at(10.0, 0.0, 150.0); advance(r, w, 3.0)
    assert not [x for x in w.player.Mesh.morph_log if x[0] == "Face_Smile" and x[1] > 0.0]


# ---------------------------------------------------------------- head tilt
def _head_up(w): return fakes.rmat(w.player.Mesh.ctw_rot()) @ w.player.Mesh.head()[:, 0]


def test_tilt_rolls_the_head_and_eyes_stay_on_the_camera():
    ra, wa = new(**quiet()); wa.cam_at(15.0, 0.0, 150.0); advance(ra, wa, 6.0)
    rb, wb = new(**quiet(Tilt=True)); wb.cam_at(15.0, 0.0, 150.0); advance(rb, wb, 6.0)
    ua, ub = _head_up(wa), _head_up(wb)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(ua, ub) / (np.linalg.norm(ua) * np.linalg.norm(ub)))))))
    assert ang == approx(GL.VALUES["TiltDeg"], abs=1.0)
    assert abs(rb.v["S_o_tilt"]) == approx(GL.VALUES["TiltDeg"])
    assert wb.miss_deg() < 1.0


# ---------------------------------------------------------------- cutscenes
class SeqPlayer:
    def __init__(self, playing): self.playing = playing
    def IsPlaying(self, a): return self.playing


class LevelSeq:
    classes = ("/Script/LevelSequence.LevelSequenceActor", "/Script/Engine.Actor")
    cls_name = "LevelSequenceActor"
    def __init__(self, playing): self.player = SeqPlayer(playing)
    def GetSequencePlayer(self, a): return self.player


def _looking(**vals):
    r, w = new(**quiet(**vals)); w.cam_at(20.0, 5.0, 150.0); advance(r, w, 3.0)
    assert r.v["S_mode"] == 2.0 and w.player.Mesh.pp.AHead == 1.0
    return r, w


def test_level_sequence_without_camera_cut_ends_the_look_at_once():
    r, w = _looking()
    w.sequences = [LevelSeq(False)]; advance(r, w, 0.5)
    assert r.v["S_mode"] == 2.0                                       # a sequence that is not playing changes nothing
    w.sequences[0].player.playing = True                              # the view stays on Jodi's camera (no cut)
    advance(r, w, 1.0 / GL.VALUES["CheckRate"] + 2 / 60)
    m = w.player.Mesh
    assert r.v["In_cutscene"] is True and m.pp.AHead == 0.0 and m.pp.ALid == 0.0
    assert m.morphs.get("Face_Eye2Right", 0.0) == 0.0


def test_cutscene_camera_cut_no_fade():
    r, w = _looking(FadeTime=3.0)
    w.view_target = fakes.Other()
    advance(r, w, 1.0 / GL.VALUES["CheckRate"] + 2 / 60)              # a 3 s fade would still be at ~95 %
    assert w.player.Mesh.pp.AHead == 0.0 and r.v["S_mode"] == 0.0


def test_sequence_lookup_only_at_check_rate():
    r, w = new(); w.sequences = []; w.cam_at(170.0, 0.0, 150.0); advance(r, w, 2.0)
    assert 1 <= len(w.seq_lookups) <= 2 * GL.VALUES["CheckRate"] + 2


def test_leaving_the_cone_still_fades():
    r, w = _looking(FadeTime=1.0)
    w.cam_at(175.0, 0.0, 150.0); advance(r, w, 0.4)
    assert w.player.Mesh.pp.AHead == 1.0 and r.v["S_mode"] == 3.0     # normal look-away keeps its fade


# ---------------------------------------------------------------- AltUI time stop / slow motion (RealTime off = the default)
def test_time_stop_she_does_not_start_looking():
    w = fakes.World(); w.dilation = 0.0001
    r, w = new(w, **quiet()); w.cam_at(20.0, 0.0, 150.0); advance(r, w, 3.0)
    assert w.player.Mesh.pp.AHead == 0.0 and r.v["S_mode"] == 0.0 and r.me.CustomTimeDilation == approx(1.0)


def test_time_stop_while_looking_freezes_her_look():
    r, w = _looking()
    m = w.player.Mesh; rot0 = m.pp.HeadRot; n0 = len(m.morph_log)
    w.dilation = 0.0001; w.cam_at(-30.0, 10.0, 150.0); advance(r, w, 2.0)
    assert m.pp.HeadRot == rot0 and len(m.morph_log) == n0 and m.pp.AHead == 1.0     # frozen like the rest, nothing updates
    n = sum(1 for c in r.calls[-400:] if c[0] == "call_self" and "Geometry" in str(c))
    assert n == 0                                                     # no work while frozen
    w.dilation = 1.0; advance(r, w, 3.0)
    assert w.miss_deg() < 1.0                                         # time back: she follows again


def test_slow_motion_follows_slower():
    w = fakes.World(); w.dilation = 0.25
    r, w = new(w, **quiet()); w.cam_at(25.0, 0.0, 150.0)
    advance(r, w, 1.0)
    assert r.v["S_mode"] in (1.0, 2.0) and w.miss_deg() > 3.0           # 0.25 s of game time: not there yet
    advance(r, w, 14.0)
    assert w.miss_deg() < 1.0


# ---------------------------------------------------------------- debug line


# ================================================================ v0.3 (his test_v03.py): his values, no OLD
BEN = dict(Cone=120.0, ConeMargin=30.0, MinDist=0.0, MaxDist=350.0, HeadShare=85.0, SpineShare=25.0, HeadYawMax=75.0, HeadUpMax=60.0,
           HeadDownMax=60.0, EyeSideMax=25.0, EyeUpMax=15.0, EyeDownMax=15.0, EyeSpeed=15.0, NoticeDelay=0.25, FadeTime=1.0)
CALM = dict(BEN, Saccades=False, Glances=False, NoticeBlink=False, NoticeSmile=False, Tilt=False)


def new3(fps=90, **vals):
    w = fakes.World(dt=1.0 / fps); r = fakes.start(BP, w, dict(CALM, **vals)); return r, w


def ang(a, b): return math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(a.T @ b) - 1) / 2))))


def nod(t): return 10.0 * math.sin(2 * math.pi * t / 1.5), 8.0 * math.sin(2 * math.pi * t / 1.1)


def worst_step(r, w, secs, anim=None, skip=1.5):
    m = w.player.Mesh; last = None; worst = 0.0; n = int(secs / w.dt)
    for i in range(n):
        if anim: m.anim_yaw, m.anim_pitch = anim(i * w.dt)
        advance(r, w, w.dt); now = m.written()
        if last is not None and i * w.dt > skip: worst = max(worst, ang(last, now))
        last = now
    return worst


# ---------------------------------------------------------------- K18 / K19: no twitch
@parametrize("side,up", [(20, 5), (50, 20), (70, 40), (90, 30), (-90, -45), (60, 60)])
def test_k18_no_twitch_in_a_lively_pose(side, up):
    r, w = new3(); w.mgr.CPose = "x"; w.cam_at(side, up, 150.0)
    assert worst_step(r, w, 5.0, nod) < 3.0


def test_k18_the_mesh_waits_for_the_driver_once_per_body():
    r, w = new3(); w.cam_at(20.0, 0.0, 150.0); advance(r, w, 2.0); m = w.player.Mesh
    assert m.prereqs == [r.me]
    m.pp = fakes.FakeABP(); advance(r, w, 1.0)                # the chip put on again: her mesh got a new AnimBP instance
    assert m.prereqs == [r.me, r.me]


def test_k18_safety_net_without_the_order():
    """Fix b alone: should the mesh skip a frame, the eased pose axes keep the loop from growing."""
    r, w = new3(); m = w.player.Mesh; m.AddTickPrerequisiteActor = lambda a: None
    w.mgr.CPose = "x"; w.cam_at(70.0, 40.0, 150.0)
    assert worst_step(r, w, 6.0, nod) < 6.0


@parametrize("side,up", [(178, 60), (-178, 60), (172, 50)])
def test_k19_camera_behind_and_high_no_side_swap(side, up):
    r, w = new3(); w.mgr.CPose = "x"; w.cam_at(math.copysign(90.0, side), up, 150.0); advance(r, w, 2.0)     # in through the side
    w.cam_at(side, up, 150.0); assert worst_step(r, w, 6.0, nod) < 3.0 and r.v["S_o_on"] == 1.0


def test_k19_clearly_on_the_other_side_she_changes_side():
    r, w = new3(); w.mgr.CPose = "x"; w.cam_at(90.0, 50.0, 150.0); advance(r, w, 2.0); w.cam_at(170.0, 50.0, 150.0); advance(r, w, 3.0)
    assert r.v["S_o_hy"] > 60.0
    w.cam_at(-170.0, 50.0, 150.0); advance(r, w, 3.0); assert r.v["S_o_hy"] > 60.0
    w.cam_at(-130.0, 40.0, 150.0); advance(r, w, 3.0); assert r.v["S_o_hy"] < -60.0


# ---------------------------------------------------------------- K10 / K17 with Ben's values, K4 at his cone's edge
@parametrize("side,up,d", [(0, 0, 60), (30, 10, 100), (-45, 20, 300), (60, -30, 150), (-80, 40, 150), (20, 55, 90)])
@parametrize("pose", [False, True])
def test_k10_eyes_on_the_camera_with_bens_values(side, up, d, pose):
    r, w = new3(); w.mgr.CPose = "x" if pose else ""; w.cam_at(side, up, d); advance(r, w, 4.0); assert w.miss_deg() < 1.0


# ---------------------------------------------------------------- K20: arms
def test_k20_arms_stay_at_0_and_follow_at_100():
    r, w = new3(ArmFollow=0.0, EyeUpMax=0.0); w.cam_at(25.0, 50.0, 150.0); advance(r, w, 3.0); m = w.player.Mesh
    assert ang(np.eye(3), fakes.rmat(m.pp.SpineRot)) > 8.0             # the chest does turn
    assert ang(np.eye(3), m.arm()) < 0.05
    r, w = new3(ArmFollow=100.0); w.cam_at(25.0, 50.0, 150.0); advance(r, w, 3.0); m = w.player.Mesh
    assert ang(fakes.rmat(m.pp.SpineRot), m.arm()) < 0.05
    r, w = new3(ArmFollow=50.0); w.cam_at(0.0, 50.0, 150.0); advance(r, w, 3.0); m = w.player.Mesh
    assert ang(np.eye(3), m.arm()) == approx(ang(np.eye(3), fakes.rmat(m.pp.SpineRot)) / 2, abs=0.05)


def test_k20_the_animbp_turns_both_upper_arms_after_the_chest():
    n = [(x["bone"], x["var"], x.get("space")) for x in lookat.abp_nodes()]
    assert ("upperarm_l", "ArmRot", None) in n and ("upperarm_r", "ArmRot", None) in n
    assert [b for b, *_ in n].index("upperarm_l") > [b for b, *_ in n].index("spine_03")


# ---------------------------------------------------------------- K21: aiming
def test_k21_aiming_ends_the_look_quickly_and_blocks_it():
    r, w = new3(); w.cam_at(20.0, 30.0, 150.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 1.0
    turn = ang(np.eye(3), w.player.Mesh.written())
    w.player.aiming = True; advance(r, w, 0.1)
    assert 0.0 < ang(np.eye(3), w.player.Mesh.written()) < turn * 0.8          # a short fade, not a snap
    advance(r, w, 0.15); assert r.v["S_o_on"] == 0.0 and w.player.Mesh.pp.AHead == 0.0
    advance(r, w, 2.0); assert r.v["S_o_on"] == 0.0
    w.player.aiming = False; advance(r, w, 2.0); assert r.v["S_o_on"] == 1.0


def test_k21_aiming_while_already_looking_away():
    r, w = new3(); w.cam_at(20.0, 30.0, 150.0); advance(r, w, 3.0)
    w.cam_at(179.0, 0.0, 150.0); advance(r, w, 0.3); assert r.v["S_mode"] == 3.0
    before = ang(np.eye(3), w.player.Mesh.written()); w.player.aiming = True; advance(r, w, w.dt)
    assert abs(ang(np.eye(3), w.player.Mesh.written()) - before) < 8.0
    advance(r, w, 0.25); assert r.v["S_o_on"] == 0.0


# ---------------------------------------------------------------- K22: Jodi's Scoot
def ride(w): s = fakes.Scooter(); w.player.ride = s; w.view_target = s; w.player.vel = (900.0, 0.0, 0.0); return s


def test_k22_looks_on_her_scoot():
    r, w = new3(Moving=False); ride(w); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0)      # its own switch, not "walks or runs"
    assert r.v["S_o_on"] == 1.0 and w.miss_deg() < 1.0
    w.view_target = w.player; advance(r, w, 1.0); assert r.v["S_o_on"] == 1.0               # Jodi's own camera while riding


def test_k22_the_switch():
    r, w = new3(Scoot=False); ride(w); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 0.0


def test_k22_a_cutscene_camera_still_ends_it():
    r, w = new3(); ride(w); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 1.0
    w.view_target = fakes.Other(); advance(r, w, 0.3); assert r.v["S_o_on"] == 0.0


def test_the_scoots_camera_without_riding_is_not_a_look():
    r, w = new3(); w.view_target = fakes.Scooter(); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 0.0


# ---------------------------------------------------------------- while she flies (AltUI's Fly; BenenG47 2026-12-13)
def fly(w): w.mgr.FlyOn = True; w.player.vel = (900.0, 0.0, 0.0)


def test_flying_no_look_by_default():
    assert GL.VALUES["Flying"] is False
    r, w = new3(); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 1.0
    fly(w); turn = [w.player.Mesh.written()]
    for _ in range(int(3.0 / w.dt)): advance(r, w, w.dt); turn.append(w.player.Mesh.written())
    assert r.v["S_o_on"] == 0.0 and max(ang(a, b) for a, b in zip(turn, turn[1:])) < 1.0                                  # she lets go over FadeTime, no snap
    assert ang(np.eye(3), w.player.Mesh.written()) < 1e-3


def test_flying_no_look_with_any_camera():
    for k, v in (("CamMode", 1), ("CamMode", 2), ("CamMode", 3), ("PanelOpen", True), ("IdlePoseOn", True)):
        r, w = new3(); fly(w); setattr(w.mgr, k, v); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 0.0, k


def test_flying_until_she_stands_again():
    """Fly off high up: FlyOn ends at once, she falls - no look before her feet are on the ground; a jump without Fly is none of it."""
    r, w = new3(); fly(w); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 2.0); assert r.v["S_o_on"] == 0.0
    w.mgr.FlyOn = False; w.player.CharacterMovement.falling = True; advance(r, w, 3.0); assert r.v["S_o_on"] == 0.0
    w.player.CharacterMovement.falling = False; w.player.vel = (0.0, 0.0, 0.0); advance(r, w, 3.0); assert r.v["S_o_on"] == 1.0
    w.player.CharacterMovement.falling = True; advance(r, w, 3.0); assert r.v["S_o_on"] == 1.0


def test_flying_switched_on_is_its_own_switch():
    r, w = new3(Flying=True, Play=False, Moving=False); fly(w); w.cam_at(30.0, 10.0, 200.0); advance(r, w, 3.0)
    assert r.v["S_o_on"] == 1.0 and w.miss_deg() < 1.0


# ---------------------------------------------------------------- Ben's values, the page
def test_bens_values_are_the_defaults():
    ben = dict(Cone=120, ConeMargin=30, MinDist=0, MaxDist=350, HeadShare=85, SpineShare=25, HeadYawMax=75, HeadUpMax=60, HeadDownMax=60,
               EyeSideMax=25, EyeUpMax=15, EyeDownMax=15, EyeSpeed=15, NoticeDelay=0.25, FadeTime=1, SaccadeSize=3.5, SaccadeMin=0.1,
               SaccadeMax=1, GlanceMax=16, GlanceFor=1.5, GlanceSize=33, SmileAmount=20, TiltDeg=15.5, TiltAfter=5, ShyDown=30, Boldness=50,
               HeadFromPanel=0, HeadFromFreeCam=0, HeadFromPhoto=0, HeadFromRagCam=0, HeadFromCloseup=0, HeadFromPlay=0, ArmFollow=0)
    assert {k: GL.VALUES[k] for k in ben} == {k: float(v) for k, v in ben.items()}
    assert GL.VALUES["RealTime"] is False and GL.VALUES["Scoot"] is True                    # Ben 2026-12-12: real speed Off
    import lookat_sim as S
    assert {k: float(S.DEFAULTS[k]) for k in S.DEFAULTS if k in LM.DEFAULTS} == {k: float(LM.DEFAULTS[k]) for k in S.DEFAULTS if k in LM.DEFAULTS}




# ================================================================ AltUI's own (the port's changes)
def test_no_manager_lets_go_and_sleeps():
    """The manager gone while she looks: Release (zeros, the Face tab gaze back), the model idle, no tick until Wake."""
    r, w = new3(); w.mgr.FaceValues = {"Face_Eye2Up": 0.2}; w.cam_at(-20.0, 0.0, 150.0); advance(r, w, 3.0)
    m = w.player.Mesh; assert m.pp.AHead == 1.0 and m.morphs["Face_Eye2Left"] > 0.0
    r.v["Manager"] = None; advance(r, w, 0.5)
    assert m.pp.AHead == 0.0 and m.pp.ALid == 0.0 and m.pp.HeadRot == (0.0, 0.0, 0.0)
    assert m.morphs["Face_Eye2Left"] == 0.0 and m.morphs["Face_Eye2Up"] == 0.0     # no manager: nothing to give back
    assert r.v["S_mode"] == 0.0 and r.v["Written"] is False and r.v["Reason"] == "no manager" and not r.me.tick_enabled


def test_no_manager_from_the_start():
    """Nothing set Manager (nothing spawns the driver yet): no tick work, nothing written, not even the mesh read."""
    w = fakes.World(mgr=False); r = fakes.start(BP, w, CALM); w.cam_at(10.0, 0.0, 150.0)
    advance(r, w, 1.0)
    assert not r.me.tick_enabled and w.player.Mesh.morph_log == [] and w.player.Mesh.pp.AHead == 0.0
    assert not [c for c in r.calls if c[0] in ("GetPostProcessInstance", "GetPlayerCharacter")]
    r.function("Wake"); assert r.me.tick_enabled
    advance(r, w, 0.5); assert not r.me.tick_enabled                               # still none: back to sleep


@parametrize("held", [True, False])
def test_custom_pose_counts_as_a_pose(held):
    """AltUI's custom pose (CPoseHeld) is a pose like the idle pose: the Poses switch blocks it, the pose's head is the reference."""
    r, w = new3(); w.mgr.CPoseHeld = held; w.cam_at(20.0, 5.0, 150.0); advance(r, w, 3.0)
    assert r.v["In_pose"] is held and r.v["S_o_on"] == 1.0 and w.miss_deg() < 1.0
    r2, w2 = new3(Poses=False); w2.mgr.CPoseHeld = held; w2.cam_at(20.0, 5.0, 150.0); advance(r2, w2, 3.0)
    assert r2.v["S_o_on"] == (0.0 if held else 1.0)


def test_wake_turns_the_tick_on():
    r, w = new3(On=False); advance(r, w, 1.0); assert not r.me.tick_enabled
    r.function("Wake"); assert r.me.tick_enabled
    wake = next(f for f in BP["functions"] if f["name"] == "Wake")
    assert "inputs" not in wake and "outputs" not in wake
    assert [n["in"]["bEnabled"] for n in wake["graph"]["nodes"] if n.get("function") == "SetActorTickEnabled"] == ["true"]


def test_the_asset():
    assert GL.LOOKAT == "/Game/Mod/AltUI/BP_AltUILookAt" and GL.build() == [BP] and BP["path"] == GL.LOOKAT
    assert BP["parent"] == "/Script/Engine.Actor" and BP.get("interfaces") == ["/Game/Mod/AltUI/BPI_AltUIMod"]   # AltUI's page (Task 6)
    vs = {v["name"]: v for v in BP["variables"]}
    assert vs["Manager"]["type"] == "object:" + GL.MGR and GL.MGR == "/Game/Mod/AltUI/BP_AltUIManager"
    assert vs["GazeOn"]["type"] == "bool" and vs["GazeOn"]["default"] == "false"
    for k, v in LM.DEFAULTS.items():
        if k in GL.BODY_GAZE: assert k not in vs, k; continue      # the body's angles: the manager's BodyGaze*Deg (plan Task 9)
        assert vs[k]["type"] == ("bool" if isinstance(v, bool) else "float"), k
        v = False if k == "On" else lookat.DEFAULTS.get(k, v)      # AltUI's defaults (lookat.DEFAULTS); off until Load Values
        assert vs[k]["default"] == (("true" if v else "false") if isinstance(v, bool) else repr(float(v))), k
    assert sorted(GL.BODY_GAZE) == sorted(("GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg"))
    assert sorted(GL.BODY_GAZE.values()) == sorted("Body" + k for k in GL.BODY_GAZE)
    for gone in ("Mgr", "MgrWait", "LidFlip", "DbgX", "DbgW"): assert gone not in vs, gone
    fns = {f["name"]: f for f in BP["functions"]}
    assert [(p["name"], p["type"]) for p in fns["LookTick"]["inputs"]] == [("dt", "float")]
    assert {"LookTick", "Wake", "ReadSit", "Geometry", "Push", "Release", "RestoreMorphs", "ResetModel", "WriteMorph", "SeqPlaying"} <= set(fns)
    for gone in ("FindMgr", "Save", "ShortStatus", "DbgTick"): assert gone not in fns, gone   # Get AltUI Value: AltUI's own since Task 6 (test_lookat_settings)
    cab = next(n for n in fns["LookTick"]["graph"]["nodes"] if n["id"] == "cab")
    assert cab["class"] == GL.ABP == "/Game/Mod/AltUI/ABP_BodyScale"


def test_json_written_and_in_the_manifest():
    import json
    W = os.path.join(H, "..", "..")
    with open(os.path.join(W, "assets", "46_lookat.json")) as f: data = json.load(f)["assets"]
    assert data == json.loads(json.dumps(GL.build()))
    with open(os.path.join(W, "assets", "manifest.txt")) as f: m = [l.strip() for l in f if l.strip() and not l.startswith("#")]
    assert m.index("45_footik.json") + 1 == m.index("46_lookat.json") < m.index("50_manager_ui.json")


V03 = ("test_k18_no_twitch_in_a_lively_pose", "test_k18_the_mesh_waits_for_the_driver_once_per_body", "test_k18_safety_net_without_the_order",
       "test_k19_camera_behind_and_high_no_side_swap", "test_k19_clearly_on_the_other_side_she_changes_side",
       "test_k10_eyes_on_the_camera_with_bens_values", "test_k20_arms_stay_at_0_and_follow_at_100",
       "test_k20_the_animbp_turns_both_upper_arms_after_the_chest", "test_k21_aiming_ends_the_look_quickly_and_blocks_it",
       "test_k21_aiming_while_already_looking_away", "test_k22_looks_on_her_scoot", "test_k22_the_switch",
       "test_k22_a_cutscene_camera_still_ends_it", "test_the_scoots_camera_without_riding_is_not_a_look", "test_bens_values_are_the_defaults")
ALTUI = ("test_no_manager_lets_go_and_sleeps", "test_no_manager_from_the_start", "test_custom_pose_counts_as_a_pose",
         "test_wake_turns_the_tick_on", "test_the_asset", "test_json_written_and_in_the_manifest")

import lookat_funcs  # noqa: E402
load_tests = lookat_funcs.load_functions(sys.modules[__name__], dicts=lambda: (GL.VALUES, LM.DEFAULTS, lookat_sim.DEFAULTS),
                                         run_values=lookat_funcs.OLD, plain=V03 + ALTUI)
