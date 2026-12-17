"""Tests of lookat_sim - the driver's maths (plan Task 1). Angles in degrees; yaw + = her right, pitch + = up.
All frames at 60 fps unless a test says otherwise."""
import math
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
sys.path.insert(0, H)

import numpy as np

import lookat_sim as S  # noqa: E402
import lookat_model  # noqa: E402

DT = 1.0 / 60.0
P = dict(S.DEFAULTS)


def frames(state, n, **inp):
    """n frames with the same inputs; returns the list of outputs."""
    base = dict(allowed=True, cam=(0.0, 0.0), pose_head=(0.0, 0.0), dist=150.0, face=(0.0, 0.0))
    base.update(inp)
    return [S.step(state, base, DT, P) for _ in range(n)]


def settle(cam, pose_head=(0.0, 0.0), face=(0.0, 0.0), p=None, seconds=4.0):
    pp = dict(P, Saccades=0, Glances=0, BlinkOnJump=0); pp.update(p or {})
    st = S.new_state(seed=1)
    base = dict(allowed=True, cam=cam, pose_head=pose_head, dist=150.0, face=face)
    out = None
    for _ in range(int(seconds / DT)):
        out = S.step(st, base, DT, pp)
    return out


# ---- geometry ----
HEAD_FWD_X = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])  # columns: local X(up)->Z, Y(fwd)->X, Z(right)->Y


def test_gaze_signs():
    eyes = np.zeros(3)
    side, up = S.gaze_angles(HEAD_FWD_X, eyes, np.array([0.0, 100.0, 0.0]))   # world +Y = her right
    assert side > 80 and abs(up) < 1e-6
    side, up = S.gaze_angles(HEAD_FWD_X, eyes, np.array([100.0, 0.0, 100.0]))  # ahead and up
    assert abs(side) < 1e-6 and abs(up - (45.0)) <= 1e-6 * abs((45.0)) + 1e-12


# ---- split between head and eyes ----
def test_head_share_inside_eye_range():
    sp = S.split(10.0, 0.0, P)
    h = P["HeadShare"] / 100.0
    assert abs(sp["head_yaw"] - (10.0 * h)) <= 1e-6 * abs((10.0 * h)) + 1e-12 and abs(sp["eye_side"] - (10.0 * (1 - h))) <= 1e-6 * abs((10.0 * (1 - h))) + 1e-12


def test_eyes_reach_camera():
    sp = S.split(40.0, 0.0, P)
    assert abs(sp["head_yaw"] + sp["eye_side"] - 40.0) <= 0.1
    assert sp["eye_side"] <= P["EyeSideMax"] + 1e-9


def test_head_limits():
    sp = S.split(85.0, 0.0, P)
    assert abs(sp["head_yaw"] - (P["HeadYawMax"])) <= 1e-6 * abs((P["HeadYawMax"])) + 1e-12 and abs(sp["eye_side"] - (P["EyeSideMax"])) <= 1e-6 * abs((P["EyeSideMax"])) + 1e-12


def test_head_rotations_shares():
    r = S.head_rotations(20.0, -10.0, dict(P, SpineShare=10, NeckShare=40))
    total = [sum(r[b][i] for b in ("spine_03", "neck_01", "head")) for i in (0, 1)]
    assert abs(total[0] - 20.0) <= 1e-6 and abs(total[1] - (-10.0)) <= 1e-6
    assert abs(r["spine_03"][0] - (2.0)) <= 1e-6 * abs((2.0)) + 1e-12 and abs(r["neck_01"][0] - (7.2)) <= 1e-6 * abs((7.2)) + 1e-12


# ---- cone ----
def vec(yaw, pitch, d=150.0):
    y, p = math.radians(yaw), math.radians(pitch)
    return np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)]) * d


def test_edge_no_flicker():
    f = vec(0, 0, 1.0)
    assert S.in_cone(f, vec(P["Cone"] + 4, 0), True, P) is True
    assert S.in_cone(f, vec(P["Cone"] + 4, 0), False, P) is False
    assert S.in_cone(f, vec(P["Cone"] + 9, 0), True, P) is False
    rng = np.random.default_rng(3); was = True; changes = 0
    for _ in range(100):
        now = S.in_cone(f, vec(P["Cone"] + rng.uniform(-3, 3), 0), was, P)
        changes += now != was; was = now
    assert changes <= 1


def test_cone_distance_limits():
    f = vec(0, 0, 1.0)
    assert S.in_cone(f, vec(0, 0, P["MinDist"] - 1), False, P) is False
    assert S.in_cone(f, vec(0, 0, P["MaxDist"] + 1), False, P) is False


# ---- situations ----
def sit(**kw):
    s = dict(cam_mode=0, photo=False, panel=False, pose=False, closeup=False, moving=False,
             first_person=False, hidden=False, cutscene=False, dead=False)
    s.update(kw); return s


def test_situation_precedence():
    assert S.situation(sit(photo=True, pose=True), dict(P, Photo=0))[0] is False
    assert S.situation(sit(panel=True, pose=True), P) == (True, "pose")
    assert S.situation(sit(first_person=True), P)[0] is False
    assert S.situation(sit(), P) == (True, "body")          # play: head from the body (pelvis)
    assert S.situation(sit(cam_mode=1), P) == (True, "pose")  # free camera default: the pose's head
    assert S.situation(sit(moving=True), dict(P, Moving=0))[0] is False
    for k in ("hidden", "cutscene", "dead"):
        assert S.situation(sit(**{k: True}), P)[0] is False


# ---- step: behaviour over time ----
def test_chest_reference_replaces_aim():
    # the game turned her head 15 deg to her left; camera straight ahead of the body
    out = settle((0.0, 0.0), pose_head=(-15.0, 0.0))
    assert abs(out["head_yaw"] - 15.0) <= 0.05          # back to the camera ("body" reference)
    assert abs(out["head_yaw"] + (-15.0) + out["eye_side"] - 0.0) <= 0.05   # gaze on the camera
    # "pose" reference: the camera is measured from the pose's head -> only the share is added (ruling T1-1)
    out = settle((15.0, 0.0))
    assert abs(out["head_yaw"] - (P["HeadShare"] / 100.0 * 15.0)) <= 0.05


def test_camera_cut_eases():
    pp = dict(P, Saccades=0, Glances=0, BlinkOnJump=0)
    st = S.new_state(seed=1)
    out = [S.step(st, dict(allowed=True, cam=(160.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp) for _ in range(30)]
    assert all(o["head_yaw"] == 0 and o["eye_side"] == 0 for o in out)
    seq = [S.step(st, dict(allowed=True, cam=(10.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp) for _ in range(120)]
    n_delay = int(round(pp["NoticeDelay"] / DT))
    assert all(o["eye_side"] == 0 and o["head_yaw"] == 0 for o in seq[:n_delay - 1])
    after = seq[n_delay - 1:]
    head_t = P["HeadShare"] / 100.0 * 10.0; eye_t = 10.0 - head_t
    k = int(0.4 / DT)
    assert after[k]["eye_side"] >= 0.9 * eye_t
    for o in after:
        assert o["head_yaw"] / head_t <= o["eye_side"] / eye_t + 1e-6 or o["eye_side"] >= eye_t * 0.999


def test_spin_through_cone():
    pp = dict(P, Saccades=0, Glances=0, BlinkOnJump=0)
    st = S.new_state(seed=1); prev = None; signs = []; active = 0
    for i in range(240):                      # her yaw turns 360 deg in 4 s (ruling T1-3), the camera starts behind her
        yaw = ((180.0 - i * 1.5 + 180.0) % 360.0) - 180.0
        o = S.step(st, dict(allowed=True, cam=(yaw, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp)
        if prev:
            assert abs(o["head_yaw"] - prev["head_yaw"]) <= pp["HeadSpeed"] * DT * 2 * pp["HeadYawMax"] + 1e-6
            assert abs(o["eye_side"] - prev["eye_side"]) <= pp["EyeSpeed"] * DT * 2 * pp["EyeSideMax"] + 1e-6
        if abs(o["head_yaw"]) > 0.5: signs.append(o["head_yaw"] > 0)
        active += abs(o["head_yaw"]) > 5.0
        prev = o
    assert active > 30                        # she really followed the camera on its way through the cone
    assert sum(a != b for a, b in zip(signs, signs[1:])) <= 1


def test_behind_no_flip():
    pp = dict(P, Saccades=0, Glances=0, BlinkOnJump=0)
    st = S.new_state(seed=1)
    for _ in range(180):
        S.step(st, dict(allowed=True, cam=(50.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp)
    outs = []
    for i in range(60):
        yaw = 170.0 + i * (20.0 / 59.0)
        yaw = ((yaw + 180.0) % 360.0) - 180.0
        outs.append(S.step(st, dict(allowed=True, cam=(yaw, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp))
    assert all(o["head_yaw"] >= 0 and o["eye_side"] >= 0 for o in outs)
    assert abs(outs[-1]["head_yaw"] - 0.0) <= 1e-6 and abs(outs[-1]["eye_side"] - 0.0) <= 1e-6


def test_off_fades_then_sleeps():
    pp = dict(P, Saccades=0, Glances=0, BlinkOnJump=0)
    st = S.new_state(seed=1)
    for _ in range(180):
        S.step(st, dict(allowed=True, cam=(20.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp)
    off = dict(pp, On=0); n = int(round(pp["FadeTime"] / DT)); outs = []
    for _ in range(n + 3):
        outs.append(S.step(st, dict(allowed=True, cam=(20.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, off))
    assert all(not o["sleep"] for o in outs[:n - 1])
    assert abs(outs[n]["head_yaw"] - 0.0) <= 1e-6 and outs[n]["sleep"]
    assert outs[n]["mode"] == "off"
    # not allowed (situation off) but the mod on: idle, low-rate check, never asleep
    st2 = S.new_state(seed=1)
    o = [S.step(st2, dict(allowed=False, cam=(0.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0)), DT, pp) for _ in range(5)][-1]
    assert o["mode"] == "idle" and not o["sleep"]


def test_lids():
    assert abs(S.lids(-P["EyeDownMax"], P) - (0.35 * 40.0)) <= 1e-6 * abs((0.35 * 40.0)) + 1e-12
    assert abs(S.lids(P["EyeUpMax"], P) - (-0.10 * 40.0)) <= 1e-6 * abs((-0.10 * 40.0)) + 1e-12
    assert abs(S.lids(0.0, P, blink=True) - (40.0)) <= 1e-6 * abs((40.0)) + 1e-12


def test_face_tab_blend():
    out = settle((150.0, 0.0), face=(0.5, 0.0))      # outside the cone: Ben's Face tab gaze
    assert abs(out["morphs"]["Face_Eye2Right"] - 0.5) <= 1e-3
    out = settle((0.0, 0.0), face=(0.5, 0.0))        # inside, camera straight ahead: looks AT it, no offset
    assert abs(out["morphs"]["Face_Eye2Right"] - 0.0) <= 1e-3
    assert abs(out["morphs"]["Face_Eye2Left"] - 0.0) <= 1e-3


def test_eye_morphs_scale():
    m = S.eye_morphs(-12.5, 10.0, P)          # v0.2: full morph = the measured angle of that direction (A7)
    want = {"Face_Eye2Right": 0.0, "Face_Eye2Left": 12.5 / P["GazeLeftDeg"], "Face_Eye2Up": 10.0 / P["GazeUpDeg"], "Face_Eye2Down": 0.0}
    assert set(m) == set(want) and all(abs(m[k] - v) <= 1e-6 * abs(v) + 1e-12 for k, v in want.items()), (m, want)


def test_saccades_bounded():
    pp = dict(P, Glances=0, BlinkOnJump=0)
    st = S.new_state(seed=5)
    outs = frames(st, int(60 / DT), cam=(0.0, 0.0))
    offs = [o["saccade"] for o in outs[60:]]
    assert max(math.hypot(*s) for s in offs) <= P["SaccadeSize"] + 1e-9
    changes = [i for i in range(61, len(outs)) if outs[i]["saccade"] != outs[i - 1]["saccade"]]
    gaps = [(b - a) * DT for a, b in zip(changes, changes[1:])]
    assert gaps and min(gaps) >= P["SaccadeMin"] - DT and max(gaps) <= P["SaccadeMax"] + DT


def test_glance_returns():
    pp = dict(P, Saccades=0, BlinkOnJump=0)
    st = S.new_state(seed=7)
    base = dict(allowed=True, cam=(0.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0))
    outs = [S.step(st, base, DT, pp) for _ in range(int(120 / DT))]
    on = [o["glance"] for o in outs]
    starts = [i for i in range(1, len(on)) if on[i] and not on[i - 1]]
    ends = [i for i in range(1, len(on)) if not on[i] and on[i - 1]]
    assert len(starts) >= 4
    for s, e in zip(starts, ends):
        assert abs((e - s) * DT - (P["GlanceFor"])) <= 0.1
        peak = max(abs(outs[i]["head_yaw"] + outs[i]["eye_side"]) for i in range(s, e))
        assert 0.8 * P["GlanceSize"] <= peak <= P["GlanceSize"] + 1e-6
        assert max(abs(outs[i]["head_yaw"]) for i in range(s, e)) <= P["HeadShare"] / 100.0 * P["GlanceSize"] + 1e-6
    for e, s in zip(ends, starts[1:]):
        assert P["GlanceMin"] - DT <= (s - e) * DT <= P["GlanceMax"] + DT
    last_end = ends[0] + int(0.6 / DT)
    assert abs(outs[last_end]["eye_side"]) < 1.0      # eyes back on the camera


def test_blink_on_jump():
    pp = dict(P, Saccades=0, Glances=0)
    st = S.new_state(seed=1)
    base = dict(allowed=True, cam=(0.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0))
    for _ in range(120): S.step(st, base, DT, pp)
    outs = [S.step(st, dict(base, cam=(30.0, 0.0)), DT, pp) for _ in range(30)]   # eye target jumps 19.5 deg
    closed = [o["lid"] >= 40.0 - 1e-6 for o in outs]
    assert closed[0] and abs(sum(closed) - (int(round(0.15 / DT)))) <= 1
    st = S.new_state(seed=1)
    for _ in range(120): S.step(st, base, DT, pp)
    outs = [S.step(st, dict(base, cam=(12.0, 0.0)), DT, pp) for _ in range(30)]    # 7.8 deg: no blink
    assert not any(o["lid"] >= 40.0 - 1e-6 for o in outs)
    st = S.new_state(seed=1)
    for _ in range(120): S.step(st, base, DT, dict(pp, BlinkOnJump=0))
    outs = [S.step(st, dict(base, cam=(30.0, 0.0)), DT, dict(pp, BlinkOnJump=0)) for _ in range(30)]
    assert not any(o["lid"] >= 40.0 - 1e-6 for o in outs)


def test_eyes_aim_from_real_head():
    """T2-5: the driver measures the camera from the head as it really is (after our turn moved the eyes) and gives it as
    eye_cam; the eyes aim at that, not at cam - head, so they do not overshoot (preview: 30 left 30 up missed by 6-7 deg)."""
    pp = dict(P, Saccades=0, Glances=0)
    st = S.new_state(seed=3)
    inp = dict(allowed=True, cam=(40.0, 0.0), pose_head=(0, 0), dist=150.0, face=(0, 0), eye_cam=(5.0, -3.0))
    for _ in range(int(3 / DT)): o = S.step(st, inp, DT, pp)
    assert abs(o["eye_side"] - 5.0) <= 0.05 and abs(o["eye_up"] - -3.0) <= 0.05
    assert abs(o["head_yaw"] - (S.split(40.0, 0.0, pp)["head_yaw"])) <= 0.1   # head still from the split
    inp["eye_cam"] = (40.0, 30.0)
    for _ in range(int(1 / DT)): o = S.step(st, inp, DT, pp)
    assert abs(o["eye_side"] - (pp["EyeSideMax"])) <= 1e-6 * abs((pp["EyeSideMax"])) + 1e-12 and abs(o["eye_up"] - (pp["EyeUpMax"])) <= 1e-6 * abs((pp["EyeUpMax"])) + 1e-12


import lookat_funcs  # noqa: E402
load_tests = lookat_funcs.load_functions(sys.modules[__name__], dicts=lambda: (lookat_model.DEFAULTS, S.DEFAULTS, P))
