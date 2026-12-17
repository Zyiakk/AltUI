"""Jodi's Flight round 4 - the model (plan 2026-12-12-jodis-flight-round4.md). B = Ben's values = the defaults (conftest keeps them as M.V04)."""
import json, os
from flight_funcs import pytest
import flight_model as M
import flight_play as PF

HERE = os.path.dirname(os.path.abspath(__file__)); B = dict(M.V04)
def ben(**kw): return dict(B, **kw)


def test_defaults_are_bens_values():
    want = json.load(open(os.path.join(HERE, "data", "flight_ben_r3.json")))
    for k, v in want.items():
        if k not in B or k == "CamFollow": continue                # (the debug window's place is status_window's)
        assert float(B[k]) == pytest.approx(float(v), abs=0.01), k
    assert B["CamFollow"] == 45.0


# ---------------------------------------------------------------- Task 3: landing on the real floor (P42 / P43)
def drop_in(P, h, fps=90, hover=3.0, sec=2.5, again=None, vx=0.0):
    """Hover at h cm (her standing soles above the floor), Fly off, fall, touch down. again = seconds after Fly off: Fly on again. Frames carry "sole" = the lowest
    skin point of her feet above the floor (her real mesh, flight_body_np), "td" = time since touchdown (negative before)."""
    import flight_body_np
    P = dict(P, LiftOnStart=0.0)                                   # (h = where she really hovers)
    s = M.new_state(); M.reset(s); dt = 1.0 / fps; z, vz, out, td = h, 0.0, [], None
    for i in range(int((hover + sec) * fps)):
        t = i * dt; fl = t < hover or (again is not None and t >= hover + again); falling = not fl and td is None
        vz = vz - 980.0 * dt if falling else 0.0; z += vz * dt
        if z <= 0.0 and falling: z = 0.0; vz = 0.0; td = t; falling = False
        M.step(s, dict(dt=dt, vx=vx, vy=0.0, vz=vz, yaw=0.0, flying=1.0 if fl else 0.0, posing=0.0, floor_gap=z - 3.56 * s.hang, knock=0.0, falling=1.0 if falling else 0.0), P)
        o = M.outputs(s)
        if fl: z = max(0.0, z + o["lift"])
        o.update(t=t, z=z, td=None if td is None else t - td, off=t - hover); out.append(o)
        if t > hover - 0.2: o["low"] = flight_body_np.low(o); o["sole"] = min(o["low"]["foot_l"], o["low"]["foot_r"]) + z
    return out


SETS = {"ben": {}, "r3": None, "fold hi": {"FoldDist": 60.0}, "margin 0": {"FloorMargin": 0.0}, "depth 45": {"LandDepth": 45.0}, "depth 0": {"LandDepth": 0.0}, "time lo": {"LandTime": 0.15}, "time hi": {"LandTime": 1.5}}
def pset(n): return ben(**SETS[n]) if SETS[n] is not None else dict(B, **M.R3)


@pytest.mark.parametrize("n", list(SETS))
@pytest.mark.parametrize("h", [5.0, 20.0, 40.0, 80.0, 150.0])
def test_soles_meet_the_real_floor(n, h):
    """F2: no invisible floor. The formula in the model is within ~1 cm of her mesh (solefit.py) -> 1.5 cm here, from 0.08 s after touchdown
    (one frame of 33 ms at 5 m/s may go 2.5 cm in)."""
    for fps in (30, 90):
        o = [f for f in drop_in(pset(n), h, fps) if f["td"] is not None]
        hi = max(f["sole"] for f in o if f["td"] > 0.08); lo = min(f["sole"] + (1.0 if f["td"] < 0.04 else 0.0) for f in o); assert hi < 1.5 and lo > -1.5, (fps, round(hi, 2), round(lo, 2))


@pytest.mark.parametrize("h", [20.0, 80.0, 150.0])
def test_the_body_gives_not_the_feet(h):
    o = [f for f in drop_in(ben(), h) if f["td"] is not None]; assert max(f["drop"] for f in o) > 2.0 and o[-1]["drop"] < 0.3


@pytest.mark.parametrize("n", ["ben", "r3", "depth 45"])
@pytest.mark.parametrize("h", [5.0, 40.0, 150.0])
def test_no_kick_at_touchdown(n, h):
    o = drop_in(pset(n), h); o = [f for f in o if f["off"] > -0.1]
    for a, b, c in zip(o, o[1:], o[2:]):
        for k in (2, 3):
            for q in ("uf", "lf"): assert abs((c[q][k] * c["alpha"] - 2 * b[q][k] * b["alpha"] + a[q][k] * a["alpha"]) * 90.0) < 120.0, (round(c["off"], 3), q)
        v = [(y["z"] - y["drop"] - x["z"] + x["drop"]) * 90.0 for x, y in ((a, b), (b, c))]; assert v[0] > -900.0 and v[1] < 260.0, (round(c["off"], 3), v)


def test_hover_keeps_the_margin():
    """Flying: exactly as v0.03 (Ben: fine there) - no drop, the fold and the margin whole."""
    P = ben(); o = drop_in(P, 10.0); assert max(f["drop"] for f in o if f["off"] < 0.0) == 0.0
    s = [f for f in o if -0.15 < f["off"] < 0.0][0]; assert s["sole"] > 4.0


def test_fly_on_again_before_touchdown():
    o = drop_in(ben(), 60.0, again=0.25); assert max(f["drop"] for f in o if f["off"] > 0.25 + B["BlendIn"]) < 0.5


def test_walking_away_and_jumping_after_the_landing():
    """She jumps again while the last of the landing still blends out: no lowered body in the air."""
    P = ben(); s = M.new_state(); M.reset(s); z = 0.0
    for i in range(400):
        t = i / 90.0; fl = t < 1.5; air = 1.5 <= t < 1.8 or t > 2.0
        M.step(s, dict(dt=1 / 90, vx=0.0, vy=0.0, vz=-200.0 if air else 0.0, yaw=0.0, flying=float(fl), posing=0.0, floor_gap=30.0 - 3.56 * s.hang if air or fl else -3.56 * s.hang, knock=0.0, falling=float(air)), P)
        if t > 2.2: assert s.drop < 0.3, t


# ---------------------------------------------------------------- Task 4: high speed, speeding up, braking (P44 / P45)
def H(t, a, b): return 1.0 if a < t < b else 0.0
def mean(o, k, i): return (o[k][i] + o[k][i + 1]) / 2.0
SHIFT = lambda t: (H(t, 0.5, 99), 0, 0, 0.0, int(3.0 < t < 8.0))
STOP = lambda t: (H(t, 0.5, 3.0), 0, 0, 0.0, 0)
def old_model():
    import importlib.util
    sp = importlib.util.spec_from_file_location("flight_model_v003", os.path.join(HERE, "data", "flight_model_v003.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


@pytest.mark.parametrize("v", [500.0, 1000.0, 2500.0])
def test_three_limb_poses(v):
    """Spec 4.3: hover closed and straight down, normal speed open, high speed closed - at any AltUI speed, for as long as she is that fast."""
    P = ben(ArmSwing=0.0, LegSwing=0.0, HipFull=min(15.0, v / 100.0)); o = PF.play(P, SHIFT, 60, 12.0, v)
    a = PF.at(o, 0.4); assert abs(mean(a, "us", 2)) < 0.5 and abs(mean(a, "uf", 2)) < 2.0
    for t, legs, out, back in ((2.8, 10.0, 25.0, 25.0), (5.8, -2.0, 4.0, 38.0), (7.9, -2.0, 4.0, 38.0), (11.8, 10.0, 25.0, 25.0)):
        a = PF.at(o, t); got = (mean(a, "us", 2), mean(a, "us", 0), -mean(a, "uf", 0)); assert got == pytest.approx((legs, out, back), abs=2.0), (t, got)


def test_closed_at_bens_own_swing():
    o = PF.play(ben(), SHIFT, 60, 12.0); a = PF.at(o, 7.8); assert mean(a, "us", 2) < 1.0 and mean(a, "us", 0) < 7.0
    a = PF.at(o, 11.8); assert mean(a, "us", 2) > 8.0 and mean(a, "us", 0) > 20.0                          # open again


def test_legs_never_below_minus_4():
    for v in (-4.0, -2.0):
        for f in PF.play(ben(FastLegApart=v), "BOOST", 60, 8.0) + PF.play(ben(FastLegApart=v, Looseness=100.0), SHIFT, 60, 10.0): assert min(f["us"][2:]) >= v - 1e-6


def test_shift_at_the_start_is_not_her_normal_speed():
    o = PF.play(ben(), lambda t: (1.0, 0, 0, 0.0, 1), 60, 4.0); assert PF.at(o, 3.8)["fast"] > 0.99


def test_fast_does_not_flicker_when_shift_goes():
    """AltUI writes the speed a frame before or after the key is seen: her normal speed must not be taken from a x3 frame."""
    s = M.new_state(); M.reset(s); P = ben(); v = 0.0; seen = []
    for i in range(600):
        shift = 200 <= i < 400; mx = 7500.0 if 201 <= i < 403 else 2500.0; v = min(v + 60.0, 2500.0 if not shift else 7500.0)
        M.step(s, dict(dt=1 / 60, vx=v, vy=0.0, vz=0.0, yaw=0.0, flying=1.0, posing=0.0, floor_gap=1e6, knock=0.0, falling=0.0, vmax=mx, shift=float(shift)), P); seen.append(s.vn)
    assert set(seen) == {2500.0}


def test_brake_lean_and_push_lean_are_separate():
    n = dict(HipFwd=0.0, TorsoFwd=0.0)
    def peak(path, **k): o = PF.play(ben(**n, **k), path, 60, 5.0); return max(f["hip_pitch"] for f in o), min(f["hip_pitch"] for f in o)
    up, dn = peak(STOP, HipPush=40.0, HipBrake=0.0); assert up > 25.0 and dn > -5.0
    up, dn = peak(STOP, HipPush=0.0, HipBrake=40.0); assert up < 3.0 and dn < -20.0


def test_brake_limbs():
    """F5: a full stop from 25 m/s at Ben's values (v0.03: thighs 90, arms 67 forward)."""
    o = [f for f in PF.play(ben(), STOP, 90, 6.0) if f["t"] > 3.0]; assert max(max(f["uf"][2:]) for f in o) <= 45.0 and max(max(f["uf"][:2]) for f in o) <= 40.0


def test_speeding_up_as_v003():
    P = ben(); a = PF.play(P, STOP, 60, 2.9); b = PF.play(P, STOP, 60, 2.9, model=old_model())
    for x, y in zip(a, b):
        for k, v in PF.joints(y).items(): assert PF.joints(x)[k] == pytest.approx(v, abs=12.0 if k.startswith("arm") else 1.0), (x["t"], k)      # (arms: their shoulder limit comes down in 0.1 s now, not in one frame)


def jerk(o, t0=0.3, keys=None):
    """The biggest change of a joint's speed from one frame to the next (deg/s)."""
    S = [(f["t"], PF.joints(f)) for f in o]; fps = 1.0 / (S[1][0] - S[0][0]); w = (0.0,)
    for (ta, a), (tb, b), (tc, c) in zip(S, S[1:], S[2:]):
        if tb < t0: continue
        for k in c:
            if keys and not k.startswith(keys): continue
            w = max(w, (abs(c[k] - 2 * b[k] + a[k]) * fps, k, round(tb, 3)))
    return w


def test_reversing_w_to_s_no_kick():
    f = lambda t: (H(t, 0.5, 2.5) - H(t, 2.5, 5.0), 0, 0, 0.0, 0)
    assert jerk(PF.play(ben(), f, 90, 5.0))[0] < max(60.0, 1.1 * jerk(PF.play(ben(), f, 90, 5.0, model=old_model()))[0])


# ---------------------------------------------------------------- Task 5: dive, drop, climb
DIVE = lambda t: (H(t, 0.5, 99), 0, -H(t, 2.0, 99), 0.0, 0)


@pytest.mark.parametrize("aim,want,tol", [(0.6, 95.0, 4.0), (1.0, 135.0, 3.0), (0.3, 65.0, 6.0)])
def test_dive_aims_along_the_path(aim, want, tol):
    o = PF.play(ben(DiveAim=aim), DIVE, 60, 6.0); assert PF.at(o, 5.0)["hip_pitch"] == pytest.approx(want, abs=tol) and max(f["hip_pitch"] for f in o) <= 135.0


def test_no_dive_at_zero_is_v003():
    """DiveAim 0: hips and legs as before (her head looks down all the same)."""
    P = ben(DiveAim=0.0, HeadPath=0.0, BrakeSwing=1.0, HipBrake=40.0); a = PF.at(PF.play(P, DIVE, 60, 6.0), 5.5); b = PF.at(PF.play(P, DIVE, 60, 6.0, model=old_model()), 5.5)
    assert a["hip_pitch"] == pytest.approx(b["hip_pitch"], abs=0.5) and a["uf"][2] == pytest.approx(b["uf"][2], abs=1.0)


def test_dive_does_not_dip_first():
    o = PF.play(ben(), DIVE, 60, 6.0); assert min(f["hip_pitch"] for f in o if f["t"] > 2.0) > PF.at(o, 1.95)["hip_pitch"] - 12.0


DROPS = {"hover": lambda t: (0, 0, -H(t, 2.0, 99), 0.0, 0), "after W": lambda t: (H(t, 0.5, 2.0), 0, -H(t, 2.0, 99), 0.0, 0), "with S": lambda t: (-H(t, 2.0, 99), 0, -H(t, 2.0, 99), 0.0, 0)}


@pytest.mark.parametrize("n", list(DROPS))
def test_drop_is_pose_b(n):
    """Spec 4.4: seat first, legs up and open, looking down between them."""
    o = PF.play(ben(), DROPS[n], 60, 8.0)
    for t in (4.0, 7.9):
        a = PF.at(o, t); got = dict(hips=a["hip_pitch"], chest=a["sp_pitch"], head=a["head_pitch"], thighs=mean(a, "uf", 2), legs=mean(a, "us", 2), knees=-mean(a, "lf", 2), arms=mean(a, "uf", 0), out=mean(a, "us", 0))
        assert got == pytest.approx(dict(hips=-25.0, chest=38.0, head=30.0, thighs=78.0, legs=26.0, knees=22.0, arms=30.0, out=68.0), abs=5.0), (t, got)


def test_seat_drop_zero_and_first_person():
    P = ben(SeatDrop=0.0); a = PF.at(PF.play(P, DROPS["hover"], 60, 5.0), 4.5); assert abs(a["hip_pitch"]) < 1.0 and mean(a, "uf", 2) < 3.0
    for path in (DROPS["hover"], DIVE, lambda t: (0, 0, H(t, 1, 99), 0.0, 0)):
        a = PF.at(PF.play(ben(), path, 60, 5.0, upright=1.0), 4.5); assert (a["dive"], a["seat"], a["rise"]) == (0.0, 0.0, 0.0) and abs(a["hip_pitch"]) < 1.0 and abs(a["sp_pitch"]) < 1.0


def test_poses_keep_their_limbs():
    a = PF.at(PF.play(ben(), DROPS["hover"], 60, 5.0, posing=1.0), 4.5); assert abs(mean(a, "uf", 2)) < 2.0 and abs(mean(a, "us", 0)) < 2.0


def test_tap_only_hints():
    o = PF.play(ben(), lambda t: (0, 0, -H(t, 1.0, 1.15), 0.0, 0), 60, 3.0); assert 1.0 < max(mean(f, "uf", 2) for f in o if f["t"] > 1.0) < 25.0


def test_dive_to_drop_is_smooth():
    """Her path turns from 45 deg to straight down over 1 s."""
    def f(t):
        x = min(max(t - 3.0, 0.0), 1.0); return (H(t, 0.5, 99) * (1.0 - x), 0, -H(t, 1.5, 99), 0.0, 0)
    o = PF.play(ben(), f, 90, 7.0); assert jerk(o, 2.8)[0] < 150.0, jerk(o, 2.8)                # (a knee coming to straight; v0.03's own worst is 1400)
    a = PF.at(o, 6.9); assert a["seat"] > 0.95 and a["dive"] < 0.05


@pytest.mark.parametrize("path", ["hover", "dive"])
@pytest.mark.parametrize("v,boost", [(1000.0, 0), (2500.0, 0), (2500.0, 1)])
def test_out_before_the_floor(path, v, boost):
    """F4: her feet are the first thing at the floor, nothing else of her gets near it (her real mesh)."""
    import flight_body_np
    f = (lambda t: (0, 0, -H(t, 1.0, 99), 0.0, boost)) if path == "hover" else (lambda t: (H(t, 1.0, 99), 0, -H(t, 1.0, 99), 0.0, boost))
    o = PF.play(ben(), f, 60, 9.0, v, z0=9000.0 if boost else v * 2.4); td = next(x["t"] for x in o if x["z"] < 1.0); assert max(x["seat"] + x["dive"] for x in o) > 0.6
    for x in o:
        if not td - 0.6 < x["t"] < td + 0.5: continue
        L = {k: w + x["z"] for k, w in flight_body_np.low(x).items()}; feet = min(L["foot_l"], L["foot_r"]); rest = min(w for k, w in L.items() if k != "all" and not k.startswith(("foot", "calf")))
        assert rest > 8.0, (round(x["t"] - td, 3), {k: round(w) for k, w in L.items()})
        if td - 0.1 < x["t"] <= td: assert feet < rest, (round(x["t"] - td, 3), feet, rest)               # (W held: she flies on over the floor, leaning as always)


def test_below_one_metre_neither():
    for p in DROPS.values(): assert max(f["seat"] + f["dive"] for f in PF.play(ben(), p, 60, 6.0, 300.0, z0=95.0)) == 0.0


def test_climb():
    """Space alone and W + Space: her chest 20 back on top of the rest, her head up."""
    for keys in (lambda t: (0, 0, H(t, 1, 99), 0.0, 0), lambda t: (H(t, 1, 99), 0, H(t, 1, 99), 0.0, 0)):
        a, b, c = (PF.at(PF.play(ben(**k), keys, 60, 5.0), 4.8) for k in ({}, {"RiseChest": 0.0}, {"HeadPath": 0.0}))
        assert a["sp_pitch"] - b["sp_pitch"] == pytest.approx(-20.0, abs=1.5) and a["head_pitch"] - c["head_pitch"] == pytest.approx(-30.0, abs=1.5)


def test_superman_dive():
    o = PF.play(ben(ArmSuper=1.0), DIVE, 60, 6.0); a = PF.at(o, 5.5); assert mean(a, "uf", 0) > 100.0 and a["hip_pitch"] == pytest.approx(95.0, abs=5.0)


@pytest.mark.parametrize("path", ["HANDS", "MOUSE", "TAPS"])
def test_shift_everywhere_no_pop(path):
    """Shift held while turning, tapping, diving: every joint stays smooth (v0.03's own worst + 10 %)."""
    q = PF.PATHS[path]; f = lambda t: q(t)[:2] + (-H(t % 6, 3, 5), q(t)[3], int(t % 4 > 2)); g = lambda t: q(t)[:2] + (0, q(t)[3], int(t % 4 > 2))
    new = jerk(PF.play(ben(), f, 90, 14.0)); old = jerk(PF.play(ben(), g, 90, 14.0, model=old_model())); assert new[0] < max(90.0, 1.1 * old[0]), (new, old)


def test_fast_turn_leans_as_v003():
    """Banking stays as it is (spec): W held through a 270 deg turn, with and without Shift - her hips and back exactly as in v0.03."""
    for b in (0, 1):
        f = lambda t: (H(t, 0.5, 99), 0, 0, min(270.0, max(0.0, t - 2.0) * 90.0), b)
        for x, y in zip(PF.play(ben(), f, 60, 8.0), PF.play(ben(), f, 60, 8.0, model=old_model())):
            for k in ("hip_pitch", "hip_roll", "sp_pitch", "sp_roll"): assert x[k] == pytest.approx(y[k], abs=1.5), (b, round(x["t"], 2), k, x["brake"])


def test_w_let_go_in_a_climb_is_a_calm_stop():
    """Clip 08: W let go, Space still held: her forward flight stops, her limbs stay as calm as at any other stop (v0.03 threw them level in front of her)."""
    P = ben(); f = lambda t: (1.0 if 0.5 <= t < 3.0 else 0.0, 0, 1.0 if 1.0 <= t < 5.0 else 0.0, 0.0, 0)
    stop = lambda t: (1.0 if 0.5 <= t < 3.0 else 0.0, 0, 0, 0.0, 0)
    top = lambda g, k: max(o["uf"][k] for o in PF.play(P, g, 90, 4.6, 2500.0) if o["t"] > 3.0)
    for k in range(4): assert top(f, k) < top(stop, k) + 15.0, (k, top(f, k), top(stop, k))


def test_legs_lower_at_high_speed():
    """Ben 2026-12-13: normal speed right as it is; with Shift her legs are far too high behind her, while she speeds up AND for as long as she stays fast."""
    f = lambda t: (1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if 2.5 < t < 5.5 else 0)
    a, b = (PF.play(ben(FastLegUp=x), f, 90, 7.5, 2500.0) for x in (1.0, 0.3)); foot = lambda q: max(q["hip_pitch"] - q["uf"][k] - q["lf"][k] for k in (2, 3))     # lower leg from straight down, deg
    top = lambda o, t0, t1: max(foot(q) for q in o if t0 < q["t"] < t1)
    assert top(b, 2.8, 4.0) < top(a, 2.8, 4.0) - 30.0 and top(b, 4.9, 5.5) < top(a, 4.9, 5.5) - 20.0, [(round(top(o, 2.8, 4.0)), round(top(o, 4.9, 5.5))) for o in (a, b)]
    for x, y in zip(a, b):
        if x["t"] < 2.5: assert x["uf"] == y["uf"] and x["lf"] == y["lf"]                                # normal speed: not touched at all
    g = lambda t: (1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1); c, d = (PF.play(ben(FastLegUp=x), g, 90, 4.0, 2500.0) for x in (1.0, 0.3))
    assert top(d, 0.5, 2.5) < top(c, 0.5, 2.5) - 30.0, (top(c, 0.5, 2.5), top(d, 0.5, 2.5))                   # from a hover with Shift already held (review)
    assert abs(foot(a[-1]) - foot(b[-1])) < 3.0                                                       # and back to it after Shift


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
