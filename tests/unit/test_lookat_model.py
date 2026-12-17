"""lookat_model (the restricted-style source the game runs, compiled by py2bp) against lookat_sim (Task 1's reference).
Plan Task 3, ruling T3-5. Deterministic parts must match frame by frame; the random parts (saccades, glances) keep their
behaviour bounds."""
import itertools, math, random
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
sys.path.insert(0, H)

import lookat_sim as S  # noqa: E402
import lookat_model as M  # noqa: E402

DT = 1.0 / 60.0
TOG = [k for k, v in M.DEFAULTS.items() if isinstance(v, bool)]


def sim_p(**kw):
    p = dict(S.DEFAULTS)
    p.update({k: int(v) if isinstance(v, bool) else v for k, v in kw.items()})
    return p


def model_p(**kw):
    p = dict(M.DEFAULTS)
    p.update({k: bool(v) if k in TOG else float(v) for k, v in kw.items()})
    return p


def test_defaults_match_sim():
    for k, v in S.DEFAULTS.items():
        assert k in M.DEFAULTS, k
        assert float(M.DEFAULTS[k]) == float(v), k
    assert set(M.DEFAULTS) == set(S.DEFAULTS)


def run_both(frames, overrides=None, face=(0.0, 0.0)):
    """frames: list of (allowed, cam(yaw, pitch), pose_head(yaw, pitch), dist). The eye input = the ideal geometry (camera -
    pose head - the head turn applied so far), the same for both."""
    ov = overrides or {}
    ps, pm = sim_p(**ov), model_p(**ov)
    st = S.new_state(seed=0); sm = M.new_state()
    out = []
    for allowed, cam, ph, dist in frames:
        ec = (cam[0] - ph[0] - st["h"][0], cam[1] - ph[1] - st["h"][1])
        o = S.step(st, dict(allowed=allowed, cam=cam, pose_head=ph, dist=dist, face=face, eye_cam=ec), DT, ps)
        ecm = (cam[0] - ph[0] - sm.h_y, cam[1] - ph[1] - sm.h_p)
        M.step(sm, M.inputs(dt=DT, allowed=allowed, cam=cam, ph=ph, eye=ecm, face=tuple(S._rest(face, ps)), dist=dist,
                            rnd=(0.5,) * 9), pm)
        out.append((o, M.outputs(sm)))
    return out


def same(out):
    for i, (o, m) in enumerate(out):
        for a, b in (("head_yaw", "head_yaw"), ("head_pitch", "head_pitch"), ("eye_side", "eye_side"), ("eye_up", "eye_up"),
                     ("lid", "lid")):
            assert abs(m[b] - (o[a])) <= 1e-6, (i, a, o[a], m[b])
        assert m["active"] == (o["mode"] == "active"), i
        assert m["sleep"] == o["sleep"], i


QUIET = dict(Saccades=0, Glances=0)


def test_parity_settle_and_cut():
    fr = [(True, (160.0, 0.0), (0.0, 0.0), 150.0)] * 30 + [(True, (20.0, 5.0), (0.0, 0.0), 150.0)] * 120 \
        + [(True, (-30.0, 30.0), (0.0, 0.0), 150.0)] * 120
    same(run_both(fr, QUIET))


def test_parity_pose_head_and_off_fade():
    fr = [(True, (0.0, 0.0), (-15.0, 0.0), 150.0)] * 90 + [(False, (0.0, 0.0), (-15.0, 0.0), 150.0)] * 60 \
        + [(True, (10.0, -10.0), (5.0, 3.0), 150.0)] * 40 + [(True, (10.0, -10.0), (5.0, 3.0), 2000.0)] * 50
    same(run_both(fr, QUIET))


def test_parity_spin_and_edge():
    fr = []
    for i in range(240):
        yaw = ((180.0 - i * 1.5 + 180.0) % 360.0) - 180.0
        fr.append((True, (yaw, 0.0), (0.0, 0.0), 150.0))
    for i in range(200):      # wobble on the cone edge (hysteresis)
        fr.append((True, (60.0 + 6.0 * math.sin(i * 0.3), 0.0), (0.0, 0.0), 150.0))
    same(run_both(fr, QUIET))


def test_parity_face_tab_and_blink():
    fr = [(True, (120.0, 0.0), (0.0, 0.0), 150.0)] * 20 + [(True, (8.0, 0.0), (0.0, 0.0), 150.0)] * 60 \
        + [(True, (-40.0, 10.0), (0.0, 0.0), 150.0)] * 60 + [(False, (-40.0, 10.0), (0.0, 0.0), 150.0)] * 60
    same(run_both(fr, dict(QUIET, BlinkOnJump=1), face=(0.4, -0.2)))


def test_parity_master_off():
    fr = [(True, (10.0, 0.0), (0.0, 0.0), 150.0)] * 60
    out = run_both(fr, dict(QUIET, On=0))
    same(out)
    assert out[-1][1]["sleep"]


def test_parity_slider_extremes():
    fr = [(True, (35.0, -20.0), (0.0, 0.0), 150.0)] * 120 + [(False, (35.0, -20.0), (0.0, 0.0), 150.0)] * 60
    for ov in (dict(HeadShare=0, EyeSpeed=60, HeadSpeed=1), dict(HeadShare=100, HeadYawMax=10, HeadDownMax=5),
               dict(NoticeDelay=0, FadeTime=0.05, LidDown=1, LidUp=0.5), dict(FollowStrength=40),
               dict(FollowStrength=150, HeadShare=85, HeadYawMax=75), dict(FollowStrength=0), dict(NoticeBlink=0)):
        same(run_both(fr, dict(QUIET, **ov)))


def _alive(seed, **ov):
    rng = random.Random(seed); pm = model_p(**ov); sm = M.new_state(); outs = []
    for _ in range(int(120 / DT)):
        M.step(sm, M.inputs(dt=DT, allowed=True, cam=(0.0, 0.0), ph=(0.0, 0.0), eye=(-sm.h_y, -sm.h_p), face=(0.0, 0.0), dist=150.0,
                            rnd=tuple(rng.random() for _ in range(9))), pm)
        outs.append((M.outputs(sm), sm.glance_t >= 0.0, (sm.sacc_y, sm.sacc_p)))
    return outs


def test_saccades_bounded_and_spaced():
    outs = _alive(1, Glances=0)
    sacc = [s for _, _, s in outs]
    assert max(math.hypot(*s) for s in sacc) <= M.DEFAULTS["SaccadeSize"] + 1e-9
    changes = [i for i in range(1, len(sacc)) if sacc[i] != sacc[i - 1]]
    gaps = [(b - a) * DT for a, b in zip(changes, changes[1:])]
    assert len(changes) > 30 and min(gaps) >= M.DEFAULTS["SaccadeMin"] - 0.02 and max(gaps) <= M.DEFAULTS["SaccadeMax"] + 0.02


def test_glances_return():
    outs = _alive(2, Saccades=0, BlinkOnJump=0)
    on = [g for _, g, _ in outs]
    starts = [i for i in range(1, len(on)) if on[i] and not on[i - 1]]
    ends = [i for i in range(1, len(on)) if not on[i] and on[i - 1]]
    assert len(starts) >= 4
    for s, e in zip(starts, ends):
        assert abs((e - s) * DT - (M.DEFAULTS["GlanceFor"])) <= 0.05
        peak = max(abs(outs[i][0]["head_yaw"] + outs[i][0]["eye_side"]) for i in range(s, e))
        assert peak <= M.DEFAULTS["GlanceSize"] + 1e-6
    assert abs(outs[-1][0]["eye_side"]) < 1.0 or on[-1]


def test_situation_parity_all_combos():
    flags = ["photo", "panel", "pose", "closeup", "moving", "first_person", "hidden", "cutscene", "dead"]
    rng = random.Random(5)
    for cam_mode in (0, 1, 2, 3):
        for bits in itertools.product((False, True), repeat=len(flags)):
            st = dict(zip(flags, bits)); st["cam_mode"] = cam_mode
            offs = rng.sample(TOG[:9], rng.randint(0, 3))
            hf = {k: rng.randint(0, 1) for k in M.DEFAULTS if k.startswith("HeadFrom")}
            ov = dict({k: 0 for k in offs}, **hf)
            a, ref = S.situation(st, sim_p(**ov))
            sm = M.new_state(); M.situation(sm, M.sit_inputs(**st), model_p(**ov))
            assert (sm.allowed > 0.5) == a, (st, ov)
            if a: assert (sm.ref_pose > 0.5) == (ref == "pose"), (st, ov)


def test_compiles_with_py2bp():
    fns, decl = M.compile_model()
    names = {f["name"] for f in fns}
    assert {"Look_split_axis", "Look_cone_in", "Look_master_on", "Look_step", "Look_situation"} <= names
    dn = {d["name"] for d in decl}
    for k in ("S_mode", "S_h_y", "S_o_lid", "In_allowed", "In_eye_y", "In_r7", "S_allowed", "S_ref_pose"):
        assert k in dn, k


# ============================================================
# from test_v02_model.py
# ============================================================
# v0.2 behaviour (spec 2026-12-11-jodi-looks-at-camera-v0.2-design.md section 1): Follow strength, Boldness, notice reaction (blink +
# smile), head tilt, instant release in a cutscene, measured gaze gains (K17). Checked on lookat_model (what the game runs); the
# deterministic parts are also checked against lookat_sim in test_model.py's parity tests.



def P(**kw):
    p = dict(M.DEFAULTS)
    p.update({k: bool(v) if k in TOG else float(v) for k, v in kw.items()})
    return p


V02_QUIET = dict(Saccades=0, Glances=0, NoticeBlink=0, NoticeSmile=0, Tilt=0)


class Run:
    """Drives the model with the ideal eye input (camera - pose head - head turn so far)."""
    def __init__(self, p, rnd=(0.5,) * 9):
        self.p, self.s, self.rnd, self.outs = p, M.new_state(), rnd, []

    def go(self, seconds, cam=(0.0, 0.0), allowed=True, dist=150.0, snap=False, rnd=None):
        for _ in range(int(round(seconds / DT))):
            self.s.snap = 1.0 if snap else 0.0
            M.step(self.s, M.inputs(dt=DT, allowed=allowed, cam=cam, ph=(0.0, 0.0), eye=(cam[0] - self.s.h_y, cam[1] - self.s.h_p),
                                    face=(0.0, 0.0), dist=dist, rnd=rnd or self.rnd), self.p)
            self.outs.append(M.outputs(self.s))
        return self.outs[-1]


# ---------------------------------------------------------------- Follow strength
def test_follow_strength_100_is_unchanged():
    a = Run(P(**V02_QUIET)).go(5, cam=(40.0, -10.0))
    b = Run(P(FollowStrength=100, **V02_QUIET)).go(5, cam=(40.0, -10.0))
    for k in ("head_yaw", "head_pitch", "eye_side", "eye_up"):
        assert abs(a[k] - (b[k])) <= 1e-9


def test_follow_strength_lower_turns_less_and_eyes_make_up():
    full = Run(P(FollowStrength=100, **V02_QUIET)).go(6, cam=(20.0, 0.0))     # head 55 % = 11, eyes 9
    half = Run(P(FollowStrength=50, **V02_QUIET)).go(6, cam=(20.0, 0.0))      # head 27.5 % = 5.5, eyes 14.5 (within 15)
    assert abs(half["head_yaw"] - 5.5) <= 0.2 and abs(full["head_yaw"] - 11.0) <= 0.2
    assert abs(half["head_yaw"] + half["eye_side"] - 20.0) <= 0.3      # still AT the camera


def test_follow_strength_zero_moves_only_the_eyes():
    o = Run(P(FollowStrength=0, **V02_QUIET)).go(6, cam=(40.0, 20.0))
    assert abs(o["head_yaw"]) < 1e-6 and abs(o["head_pitch"]) < 1e-6
    assert abs(o["eye_side"] - (M.DEFAULTS["EyeSideMax"])) <= 1e-6
    assert abs(o["eye_up"] - (M.DEFAULTS["EyeUpMax"])) <= 1e-6


def test_follow_strength_above_100_turns_more_within_caps():
    o = Run(P(FollowStrength=150, HeadShare=85, HeadYawMax=75, Cone=120, **V02_QUIET)).go(8, cam=(110.0, 0.0))
    assert abs(o["head_yaw"] - 90.0) <= 0.2           # 75 x 1.5 = 112.5, capped at 90
    o = Run(P(FollowStrength=150, HeadShare=50, **V02_QUIET)).go(8, cam=(20.0, 0.0))
    assert abs(o["head_yaw"] - 15.0) <= 0.2           # share 50 % x 1.5 = 75 % of 20


def test_follow_strength_never_below_bens_own_limit():
    o = Run(P(FollowStrength=100, HeadYawMax=95, HeadShare=100, Cone=120, **V02_QUIET)).go(8, cam=(100.0, 0.0))
    assert abs(o["head_yaw"] - 95.0) <= 0.2           # the cap only limits the scaling up


# ---------------------------------------------------------------- Boldness (reshapes the glances)
def _glance_spans(r):
    flags = r.glance_flags
    starts = [i for i in range(1, len(flags)) if flags[i] and not flags[i - 1]]
    ends = [i for i in range(1, len(flags)) if not flags[i] and flags[i - 1]]
    return starts, ends


class GRun(Run):
    def go(self, seconds, **kw):
        self.glance_flags = getattr(self, "glance_flags", [])
        self.pitch = getattr(self, "pitch", [])
        for _ in range(int(round(seconds / DT))):
            super().go(DT, **kw)
            self.glance_flags.append(self.s.glance_t >= 0.0)
            self.pitch.append(self.outs[-1]["head_pitch"] + self.outs[-1]["eye_up"])
        return self.outs[-1]


def glance_run(**ov):
    r = GRun(P(Saccades=0, NoticeBlink=0, NoticeSmile=0, Tilt=0, BlinkOnJump=0, **ov))
    r.go(120)
    return r


def test_boldness_50_keeps_bens_glances():
    r = glance_run(Boldness=50)
    s, e = _glance_spans(r)
    gaps = [(b - a) * DT for a, b in zip(s, s[1:])]
    assert len(s) >= 4
    lo, hi = M.DEFAULTS["GlanceMin"], M.DEFAULTS["GlanceMax"]
    assert all(lo + M.DEFAULTS["GlanceFor"] - 0.05 <= g <= hi + M.DEFAULTS["GlanceFor"] + 0.05 for g in gaps)
    assert all(abs((b - a) * DT - M.DEFAULTS["GlanceFor"]) < 0.05 for a, b in zip(s, e))
    assert max(abs(x) for x in r.pitch) < 1e-6                       # sideways only


def test_boldness_100_never_looks_away():
    r = glance_run(Boldness=100)
    assert not any(r.glance_flags)


def test_boldness_0_looks_away_more_often_longer_and_down():
    shy = glance_run(Boldness=0)
    ss, se = _glance_spans(shy)
    mid_gap = M.DEFAULTS["GlanceMin"] + 0.5 * (M.DEFAULTS["GlanceMax"] - M.DEFAULTS["GlanceMin"])   # random 0.5
    offs = [(b - a) * DT for a, b in zip(se, ss[1:])]                                               # looking at the camera between
    assert len(offs) >= 10 and all(abs(g - 0.25 * mid_gap) < 0.05 for g in offs)                     # interval x0.25
    assert all(abs((b - a) * DT - 2.0 * M.DEFAULTS["GlanceFor"]) < 0.05 for a, b in zip(ss, se))
    assert abs(min(shy.pitch) - (-M.DEFAULTS["ShyDown"])) <= 1.5     # looks down while away (eyes + head)


# ---------------------------------------------------------------- notice reaction
def test_notice_blinks_and_smiles_once_per_contact():
    r = Run(P(Saccades=0, Glances=0, Tilt=0, BlinkOnJump=0))
    r.go(M.DEFAULTS["NoticeDelay"] + DT)                                    # the frame eye contact starts
    assert abs(r.outs[-1]["lid"] - (40.0)) <= 1e-6 * abs((40.0)) + 1e-12
    r.go(M.DEFAULTS["SmileIn"] + 0.5)
    amt = M.DEFAULTS["SmileAmount"] / 100.0
    assert abs(r.outs[-1]["smile"] - amt) <= 1e-6
    peak = max(o["smile"] for o in r.outs)
    assert abs(peak - amt) <= 1e-6
    r.go(M.DEFAULTS["SmileHold"] + M.DEFAULTS["SmileOut"])
    assert abs(r.outs[-1]["smile"] - 0.0) <= 1e-6
    # leaves and comes back within the cooldown: nothing
    r.go(1.5, cam=(170.0, 0.0)); n = len(r.outs)
    r.go(2.0)
    assert max(o["smile"] for o in r.outs[n:]) == 0.0 and max(o["lid"] for o in r.outs[n:]) < 40.0
    # after the cooldown: again
    r.go(1.5, cam=(170.0, 0.0)); r.go(M.DEFAULTS["NoticeCooldown"], cam=(170.0, 0.0)); n = len(r.outs)
    r.go(2.0)
    assert abs(max(o["smile"] for o in r.outs[n:]) - amt) <= 1e-6


def test_smile_amount_slider_and_chance():
    r = Run(P(Saccades=0, Glances=0, Tilt=0, SmileAmount=60)); r.go(3)
    assert abs(max(o["smile"] for o in r.outs) - 0.6) <= 1e-6
    r = Run(P(Saccades=0, Glances=0, Tilt=0, SmileChance=40)); r.go(3)           # random 0.5 >= 40 % -> no smile, still a blink
    assert max(o["smile"] for o in r.outs) == 0.0 and abs(max(o["lid"] for o in r.outs) - (40.0)) <= 1e-6 * abs((40.0)) + 1e-12


def test_notice_switches_off():
    r = Run(P(Saccades=0, Glances=0, Tilt=0, BlinkOnJump=0, NoticeBlink=0, NoticeSmile=0)); r.go(3)
    assert max(o["smile"] for o in r.outs) == 0.0 and max(o["lid"] for o in r.outs) < 40.0


def test_smile_fades_with_the_look():
    r = Run(P(Saccades=0, Glances=0, Tilt=0, SmileHold=10)); r.go(2)
    r.go(M.DEFAULTS["FadeTime"] / 2, cam=(170.0, 0.0))
    assert 0.0 < r.outs[-1]["smile"] < M.DEFAULTS["SmileAmount"] / 100.0
    r.go(M.DEFAULTS["FadeTime"], cam=(170.0, 0.0))
    assert r.outs[-1]["smile"] == 0.0


# ---------------------------------------------------------------- head tilt
def test_tilt_after_steady_contact_and_back():
    r = Run(P(Saccades=0, Glances=0, NoticeBlink=0, NoticeSmile=0))
    r.go(M.DEFAULTS["NoticeDelay"] + M.DEFAULTS["TiltAfter"] - 0.2)
    assert r.outs[-1]["tilt"] == 0.0
    r.go(0.2 + M.DEFAULTS["TiltIn"] + 0.1)
    assert abs(abs(r.outs[-1]["tilt"]) - (M.DEFAULTS["TiltDeg"])) <= 1e-6
    r.go(M.DEFAULTS["FadeTime"] + 0.1, cam=(170.0, 0.0))
    assert r.outs[-1]["tilt"] == 0.0


def test_tilt_side_is_random_and_returns_on_a_glance():
    a = Run(P(Saccades=0, Glances=0, NoticeBlink=0, NoticeSmile=0), rnd=(0.2,) * 9); a.go(6)
    b = Run(P(Saccades=0, Glances=0, NoticeBlink=0, NoticeSmile=0), rnd=(0.8,) * 9); b.go(6)
    assert a.outs[-1]["tilt"] * b.outs[-1]["tilt"] < 0
    g = GRun(P(Saccades=0, NoticeBlink=0, NoticeSmile=0, BlinkOnJump=0, GlanceMin=6, GlanceMax=6, GlanceFor=2.0, TiltIn=0.5))
    g.go(6.3)                                                 # tilted (notice 0.4 + 3 + 0.5), glance starts at ~6.4 s
    assert abs(abs(g.outs[-1]["tilt"]) - (M.DEFAULTS["TiltDeg"])) <= 1e-6
    g.go(0.8)
    assert g.glance_flags[-1] and g.outs[-1]["tilt"] == 0.0


def test_tilt_off():
    r = Run(P(Saccades=0, Glances=0, Tilt=0)); r.go(8)
    assert max(abs(o["tilt"]) for o in r.outs) == 0.0


# ---------------------------------------------------------------- cutscene: instant release
def test_snap_releases_everything_in_one_frame():
    r = Run(P(Saccades=0, Glances=0, SmileHold=10)); r.go(6, cam=(30.0, 10.0))
    o = r.outs[-1]
    assert o["active"] and abs(o["head_yaw"]) > 5 and o["smile"] > 0 and abs(o["tilt"]) > 0
    o = r.go(DT, cam=(30.0, 10.0), allowed=False, snap=True)
    assert not o["active"]
    assert o["head_yaw"] == 0.0 and o["head_pitch"] == 0.0 and o["eye_side"] == 0.0 and o["eye_up"] == 0.0
    assert o["smile"] == 0.0 and o["tilt"] == 0.0 and o["lid"] == 0.0


def test_situation_sets_snap_for_cutscene_dead_hidden_only():
    for flag, want in (("cutscene", True), ("dead", True), ("hidden", True), ("first_person", False), ("photo", False)):
        s = M.new_state(); M.situation(s, M.sit_inputs(0, **{flag: True}), P())
        assert (s.snap > 0.5) == want, flag


# ---------------------------------------------------------------- K17: measured gaze gains
MEASURED = {"Face_Eye2Left": (36.5, 33.8), "Face_Eye2Right": (35.0, 37.9), "Face_Eye2Up": (25.0, 25.0), "Face_Eye2Down": (24.8, 24.8)}


def test_k17_gains_are_the_measured_ones():
    for k, n in (("GazeLeftDeg", "Face_Eye2Left"), ("GazeRightDeg", "Face_Eye2Right"), ("GazeUpDeg", "Face_Eye2Up"),
                 ("GazeDownDeg", "Face_Eye2Down")):
        assert abs(M.DEFAULTS[k] - (sum(MEASURED[n]) / 2)) <= 0.05, k


def test_k17_commanded_angle_reproduced_through_the_real_morphs():
    for side, up in [(15, 0), (-15, 0), (0, 10), (0, -14), (9, -6), (-12, 8)]:
        _k17_one(side, up)


def _k17_one(side, up):
    p = S.DEFAULTS
    w = S.eye_morphs(side, up, p)
    got_side = sum(w["Face_Eye2Right"] * a for a in MEASURED["Face_Eye2Right"]) / 2 - sum(w["Face_Eye2Left"] * a for a in MEASURED["Face_Eye2Left"]) / 2
    got_up = sum(w["Face_Eye2Up"] * a for a in MEASURED["Face_Eye2Up"]) / 2 - sum(w["Face_Eye2Down"] * a for a in MEASURED["Face_Eye2Down"]) / 2
    assert abs(got_side - side) <= 0.5 and abs(got_up - up) <= 0.5, (side, up)
    # and back: the Face tab reading (morph values -> degrees) gives the same angles
    face = (w["Face_Eye2Right"] - w["Face_Eye2Left"], w["Face_Eye2Up"] - w["Face_Eye2Down"])
    rs = S._rest(face, p)
    assert abs(rs[0] - side) <= 1e-6 and abs(rs[1] - up) <= 1e-6, (side, up)


import lookat_funcs  # noqa: E402
load_tests = lookat_funcs.load_functions(sys.modules[__name__], dicts=lambda: (M.DEFAULTS, S.DEFAULTS))
