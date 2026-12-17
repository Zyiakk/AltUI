"""Plan Task 2: the flight model (flight_model.py) - offline behaviour tests (spec 5.4 / 5.5 / 5.6, FLIGHT_RULES K1-K6).

Model angle convention (per limb, side-mirrored): *_f = forward plane, + = the limb END swings forward (her +X);
*_s = side plane, + = the limb END swings OUTWARD (away from her body). Lower segments (lowerarm / calf) are RELATIVE to the upper:
elbows bend forward only (>= 0), knees backward only (<= 0). Limb index: 0 arm_l, 1 arm_r, 2 leg_l, 3 leg_r.
"""
import math
import random
from flight_funcs import pytest
import flight_model as M

ARMS, LEGS, LIMBS = (0, 1), (2, 3), (0, 1, 2, 3)


# round 2's new moves switched off: what round 1's tests describe still holds (the moves have their own tests, test_round2_model.py)
MOVES_OFF = {"LiftTime": 0.0, "LandDepth": 0.0, "LandArms": 0.0, "TreadKick": 0.0, "TreadBob": 0.0, "Flutter": 0.0}


def P_(**kw):
    p = dict(M.DEFAULTS); p.update(MOVES_OFF); p.update(kw); return p


def frames(seconds, fps, f):
    """inp dicts: f(t) -> dict of overrides (vx, vy, vz, yaw, flying, posing, floor_gap, knock)."""
    out, n = [], int(round(seconds * fps))
    for i in range(n):
        t = (i + 1) / fps
        d = {"dt": 1.0 / fps, "vx": 0.0, "vy": 0.0, "vz": 0.0, "yaw": 0.0, "flying": 1.0, "posing": 0.0, "floor_gap": 1e9, "knock": 0.0}
        d.update(f(t)); out.append(d)
    return out


def run(path, P=None, s=None):
    """Runs the model; returns the per-frame snapshots (dicts of every output)."""
    P = P or P_(); s = s or M.new_state(); M.reset(s); snaps = []
    for inp in path:
        M.step(s, inp, P); snaps.append(M.outputs(s))
    return snaps


def ramp(t, t0, t1, a, b):
    if t <= t0: return a
    if t >= t1: return b
    return a + (b - a) * (t - t0) / (t1 - t0)


def hover(sec=2.0, fps=60):
    return frames(sec, fps, lambda t: {})


def dash(fps=60):
    """hover 1 s, 0 -> 1000 cm/s forward in 0.5 s, cruise 1 s, 1000 -> 0 in 0.3 s, hover 2 s."""
    def f(t):
        v = ramp(t, 1.0, 1.5, 0, 1000) if t < 2.5 else ramp(t, 2.5, 2.8, 1000, 0)
        return {"vx": v}
    return frames(5.0, fps, f)


def test_not_flying_writes_nothing():
    for o in run(frames(2.0, 60, lambda t: {"flying": 0.0, "vx": 500.0 * t})):
        assert o["alpha"] == 0 and o["hang"] == 0 and o["lift"] == 0
        assert all(v == 0 for v in _weighted(dict(o, alpha=1.0)))


def test_hover_settles_to_hang():
    o = run(hover(1.5))[-1]
    assert o["alpha"] == pytest.approx(1.0)
    for k in LIMBS:
        for pl in ("uf", "us", "lf", "ls"):
            assert abs(o[pl][k]) < 0.5, (pl, k, o[pl][k])


def test_dash_forward_limbs_trail():
    snaps = run(dash()); acc = snaps[60:90]               # t = 1.0 .. 1.5 s
    for k in LIMBS:
        assert min(o["uf"][k] for o in acc) < -2.0, k     # limb ends swing backward
    assert max(o["hip_pitch"] + o["sp_pitch"] for o in acc) > 15.0      # hips + torso pitch forward


def test_stop_limbs_swing_forward():
    snaps = run(dash()); stop = snaps[150:200]            # t = 2.5 .. 3.33 s
    cruise_end = snaps[149]
    for k in LIMBS:
        assert max(o["uf"][k] for o in stop) > cruise_end["uf"][k] + 2.0, k
        assert abs(snaps[-1]["uf"][k]) < 0.5, k            # settled after 2 s


def test_turn_leans_into_turn():
    def f(t):
        yaw = 90.0 * max(0.0, t - 0.5)                     # turning right at 90 deg/s from t = 0.5 s
        return {"yaw": yaw, "vx": 800 * math.cos(math.radians(yaw)), "vy": 800 * math.sin(math.radians(yaw))}
    o = run(frames(2.0, 60, f))[-1]
    assert o["sp_roll"] > 1.0                               # roll + = leaning right (into a right turn)


def test_rise_and_sink():
    """Round 3 (spec 4.3): rising = arms closer, legs straight, toes pointed; sinking = arms further out, knees a little bent."""
    up = run(frames(2.0, 60, lambda t: {"vz": ramp(t, 0.5, 0.8, 0, 1200)}))[-1]
    down = run(frames(2.0, 60, lambda t: {"vz": ramp(t, 0.5, 0.8, 0, -1200)}))[-1]
    for k in LEGS: assert abs(up["lf"][k]) < 1.0 and down["lf"][k] < -8.0, k
    for k in ARMS: assert down["us"][k] > 18.0 and up["us"][k] < 1.0, k
    assert up["toe"][0] > 28.0


def _random_path(rng, fps=60):
    vx = vy = vz = 0.0; yaw = 0.0; out = []
    for i in range(int(4 * fps)):
        vx = max(-3000, min(3000, vx + rng.uniform(-400, 400))); vy = max(-3000, min(3000, vy + rng.uniform(-400, 400)))
        vz = max(-1500, min(1500, vz + rng.uniform(-300, 300))); yaw += rng.uniform(-6, 6)
        out.append({"dt": 1.0 / fps, "vx": vx, "vy": vy, "vz": vz, "yaw": yaw, "flying": 1.0, "posing": 0.0,
                    "floor_gap": rng.choice([1e9, rng.uniform(-40, 60)]), "knock": 1.0 if rng.random() < 0.01 else 0.0})
    return out


def _check_caps(o):
    for k in LIMBS:
        grp = "arm" if k in ARMS else "leg"
        for pl in ("uf", "us", "lf", "ls"):
            lo, hi = M.CAPS[grp + "_" + pl]
            assert lo - 1e-6 <= o[pl][k] <= hi + 1e-6, (grp, pl, o[pl][k])
        assert not any(math.isnan(o[pl][k]) for pl in ("uf", "us", "lf", "ls"))
    assert M.CAPS["arm_lf"][0] >= 0.0 and M.CAPS["leg_lf"][1] <= 0.0      # elbows forward only, knees backward only
    for key in ("sp_pitch", "sp_roll", "head_pitch", "head_roll", "hip_pitch", "hip_roll"):
        lo, hi = M.CAPS[key]; assert lo - 1e-6 <= o[key] <= hi + 1e-6, (key, o[key])


@pytest.mark.parametrize("loose", [0.0, 50.0, 100.0])
def test_caps_never_exceeded(loose):
    rng = random.Random(int(loose) + 7)
    extremes = [{}] + [{k: v} for key, (lo, hi) in M.RANGES.items() for k, v in ((key, lo), (key, hi))]
    for ex in extremes:
        P = P_(**dict({"Looseness": loose}, **ex))
        for _ in range(3):
            for o in run(_random_path(rng), P): _check_caps(o)


def _settle_time(snaps, k=0, fps=60, start=150):
    final = snaps[-1]["uf"][k]; last_out = start
    for i in range(start, len(snaps)):
        if abs(snaps[i]["uf"][k] - final) >= 0.5: last_out = i
    return (last_out - start) / fps


def test_looseness_orders_settle_time():
    path = dash() + hover(6.0)
    t = [_settle_time(run(path, P_(Looseness=L))) for L in (0.0, 50.0, 100.0)]
    assert t[2] > t[1] > t[0], t


def test_left_right_differ_only_with_LRDiff():
    same = run(dash(), P_(SideDiff=0.0))
    for o in same:
        for pl in ("uf", "us", "lf", "ls"):
            assert o[pl][0] == pytest.approx(o[pl][1], abs=1e-9) and o[pl][2] == pytest.approx(o[pl][3], abs=1e-9)
    diff = run(dash(), P_(SideDiff=0.15))
    assert max(abs(o["uf"][0] - o["uf"][1]) for o in diff) > 0.5


def _weighted(o):
    """What the Ext block shows: every angle x alpha."""
    vals = [o[pl][k] for pl in ("uf", "us", "lf", "ls") for k in LIMBS] + [o["toe"][0], o["toe"][1]]
    vals += [o[k] for k in ("sp_pitch", "sp_roll", "head_pitch", "head_roll")]
    return [v * o["alpha"] for v in vals]


def test_blend_in_out_no_snap():
    """The switches (fly start, posing on / off, Land mid-motion) at a realistic pace: 1000 cm/s reached in 1 s."""
    def f(t):
        d = {"flying": 1.0 if 0.2 < t < 6.0 else 0.0, "posing": 1.0 if 3.0 < t < 4.0 else 0.0}
        d["vx"] = ramp(t, 1.0, 2.0, 0, 1000) if t < 4.5 else ramp(t, 4.5, 6.5, 1000, 0)   # Land at t = 6 while slowing
        return d
    snaps = run(frames(8.0, 60, f)); prev = _weighted(snaps[0])
    for i, o in enumerate(snaps[1:], 1):
        cur = _weighted(o)
        assert max(abs(a - b) for a, b in zip(cur, prev)) <= 3.0, i
        prev = cur
    assert snaps[-1]["alpha"] == 0.0


def _hang_leg():
    """Hip / knee angles of the hang pose's own leg (soft knees: hip -> ankle = M.LEG)."""
    T, S, L = M.THIGH, M.SHIN, M.LEG
    h0 = math.acos((T * T + L * L - S * S) / (2 * T * L)); k0 = -h0 - math.acos((S * S + L * L - T * T) / (2 * S * L))
    return h0, k0


def _sole_above_floor(o, k, gap):
    """Her lowest TOE point above the floor (cm). The model's angles are ADDED to the hang leg; in the plain hang pose the toe tip hangs
    M.TOE_DOWN below the ankle (M.TOE_FWD in front) and `gap` above the floor. Her forward = +x, up = +z; a forward swing of a hanging
    segment = counter-clockwise."""
    h0, k0 = _hang_leg()
    a = h0 + math.radians(o["uf"][k]); th = a + k0 + math.radians(o["lf"][k])
    ax, az = M.THIGH * math.sin(a) + M.SHIN * math.sin(th), -(M.THIGH * math.cos(a) + M.SHIN * math.cos(th))
    d = (th - (h0 + k0)) - math.radians(o["toe"][k - 2])                  # the foot turns with the shin; toes down = clockwise
    tz = az + M.TOE_FWD * math.sin(d) - M.TOE_DOWN * math.cos(d)
    return (M.LEG + M.TOE_DOWN + gap) + tz



def test_floor_fold():
    def gap(t): return ramp(t, 0.5, 2.5, 40.0, -30.0) if t < 3.0 else ramp(t, 3.0, 5.0, -30.0, 40.0)
    path = frames(6.0, 60, lambda t: {"floor_gap": gap(t), "vz": -35.0 if 0.5 < t < 2.5 else (35.0 if 3.0 < t < 5.0 else 0.0)})
    snaps = run(path)
    for i, o in enumerate(snaps):
        for k in LEGS:
            assert _sole_above_floor(o, k, path[i]["floor_gap"]) >= -0.5, (i, k)
    assert min(o["lf"][2] for o in snaps) < -10.0          # it really folded: the knee bends BACK (Ben 2026-12-11: behind her, no crouch)
    assert max(abs(o["uf"][2]) for o in snaps) < 6.0       # the thigh stays as it hangs (FoldHip 0)
    assert abs(snaps[-1]["uf"][2]) < 1.0 and abs(snaps[-1]["lf"][2]) < 1.0      # and unfolded again


def test_frame_rate_independent():
    """What is SEEN must not depend on the frame rate: the peak swing of the dash and the angle at cruise (a mid-ramp sample is not
    comparable: at 30 fps the input itself is sampled up to half a frame later - Ruling in ledger.md)."""
    peak, cruise = {}, {}
    for fps in (30, 60, 144):
        snaps = run(dash(fps))
        peak[fps] = [min(o["uf"][k] for o in snaps[:int(2.5 * fps)]) for k in LIMBS]
        cruise[fps] = snaps[int(round(2.45 * fps)) - 1]["uf"]
    for k in LIMBS:
        for res in (peak, cruise):
            vals = [res[f][k] for f in (30, 60, 144)]
            assert max(vals) - min(vals) < 1.0, (k, vals)


def test_knock_jolt_and_recover():
    base = run(hover(3.0))
    path = hover(3.0); path[30]["knock"] = 1.0                 # t = 0.5 s
    hit = run(path); P = M.DEFAULTS
    d = lambda a, b: max(abs(a["sp_pitch"] - b["sp_pitch"]), *(abs(a["uf"][k] - b["uf"][k]) for k in LIMBS))
    assert max(abs(h["sp_pitch"] - b["sp_pitch"]) for h, b in zip(hit, base)) >= 15.0
    assert max(abs(h["uf"][0] - b["uf"][0]) for h, b in zip(hit, base)) >= 15.0
    j = 30 + int(round((P["KnockRecover"] + 0.5) * 60))
    assert all(d(h, b) < 1.0 for h, b in zip(hit[j:], base[j:]))


def test_hitch_and_top_speed_stay_capped():
    path = hover(0.5) + [{"dt": 0.25, "vx": 3000.0, "vy": 0.0, "vz": 0.0, "yaw": 0.0, "flying": 1.0, "posing": 0.0,
                          "floor_gap": 1e9, "knock": 0.0}] + frames(1.0, 60, lambda t: {"vx": 3000.0})
    for o in run(path): _check_caps(o)


def test_first_frame_lift():
    P = M.DEFAULTS
    near = run(frames(0.5, 60, lambda t: {"floor_gap": -3.0}))
    assert near[0]["lift"] == pytest.approx(P["LiftOnStart"]) and all(o["lift"] == 0 for o in near[1:])
    high = run(frames(0.5, 60, lambda t: {"floor_gap": P["LiftOnStart"] + 10.0}))
    assert all(o["lift"] == 0 for o in high)


def test_posing_keeps_swing_but_drops_hang():
    def f(t): return {"posing": 1.0 if t > 1.0 else 0.0, "vx": ramp(t, 2.0, 2.5, 0, 1000)}
    snaps = run(frames(3.0, 60, f))
    assert snaps[59]["hang"] == pytest.approx(1.0) and snaps[-1]["hang"] == 0.0
    assert snaps[-1]["alpha"] == pytest.approx(1.0)
    assert min(o["uf"][0] for o in snaps[120:]) < -2.0       # still swinging on top of the pose


def test_constants_match_reset():
    s = M.new_state(); M.reset(s)
    assert s.thigh == M.THIGH and s.shin == M.SHIN and s.leg == M.LEG


def test_noodles_never_sit_flat_on_a_limit():
    """Looseness 100 dash: no limb stays pressed against a hard limit (within 0.5 deg) for more than 2 frames - the soft cushion
    slows it before (2026-12-11: arms sat flat at -75 for 0.2 s)."""
    snaps = run(dash(60), P_(Looseness=100.0))
    for k, nm in enumerate(LIMBS):
        kind = "arm_" if k < 2 else "leg_"
        for key in ("uf", "us"):
            lo, hi = M.CAPS[kind + key]
            run_len = best = 0
            for o in snaps:
                # the legs' inward cap (0) is her other leg (P19 round 4): legs at rest touch it - contact, not a hard stop to slam into
                at = (abs(o[key][k] - lo) < 0.5 and not (kind == "leg_" and key == "us")) or abs(o[key][k] - hi) < 0.5
                run_len = run_len + 1 if at else 0; best = max(best, run_len)
            assert best <= 2, (nm, key, best)


def test_start_on_the_floor_keeps_legs_straight():
    """Ben (spec 1): switching Fly on while standing shows only the arms dropping a little - no crouch. With the start lift the hang
    soles hover above the floor, so the legs must stay within 3 deg of their hang (2026-12-11: knees bent ~35 deg with FoldDist 15)."""
    s = M.new_state(); M.reset(s); P = P_(); z = 0.0; worst = 0.0
    for i in range(120):
        t = i / 60.0; fly = 1.0 if t >= 0.2 else 0.0
        M.step(s, {"dt": 1 / 60.0, "flying": fly, "floor_gap": z - 3.56 * s.hang if fly else 1e9}, P)
        o = M.outputs(s); z += o["lift"]
        if t > 0.3: worst = max(worst, abs(o["uf"][2]), abs(o["lf"][2]))
    assert worst <= 3.0, worst



@pytest.mark.parametrize("side", [1.0, -1.0])
def test_knock_folds_her_around_the_hit(side):
    """Preview 2026-12-11: torso AND limbs thrown back looked like a dive. A hit from the front (knock +1) pushes the torso back and the
    limbs lag = swing FORWARD (she folds around the blow); from behind (-1) the reverse."""
    base = run(hover(2.0))
    path = hover(2.0); path[30]["knock"] = side
    hit = run(path)
    win = range(31, 31 + 24)                                        # the first 0.4 s
    sp = min(side * (hit[i]["sp_pitch"] - base[i]["sp_pitch"]) for i in win)
    arm = max(side * (hit[i]["uf"][0] - base[i]["uf"][0]) for i in win)
    leg = max(side * (hit[i]["uf"][2] - base[i]["uf"][2]) for i in win)
    assert sp <= -10.0 and arm >= 15.0 and leg >= 10.0, (sp, arm, leg)


def test_floor_fold_keeps_acceleration():
    """2026-12-11 (read in the code): the floor fold reused `af` (her forward acceleration) for a knee angle, so on the floor the right
    leg's force and the torso lean read a knee angle. Accelerating just above the floor: the lean is the same as high up, and both legs
    (LRDiff 0) swing the same."""
    def acc(t): return {"vx": max(0.0, (t - 1.0) * 600.0)}
    low = run(frames(2.0, 60, lambda t: dict(acc(t), floor_gap=-2.0)), P_(SideDiff=0.0))
    high = run(frames(2.0, 60, lambda t: acc(t)), P_(SideDiff=0.0))
    for a, b in zip(low[70:], high[70:]):
        assert abs(a["sp_pitch"] - b["sp_pitch"]) < 1e-6, (a["sp_pitch"], b["sp_pitch"])
        assert abs(a["uf"][2] - a["uf"][3]) < 1e-6, (a["uf"][2], a["uf"][3])


def _dash(seconds=4.0):
    """0 -> 1000 cm/s over 0.5 s from t 0.5, cruise, stop over 0.3 s at t 2.0."""
    def v(t):
        if t < 0.5: return 0.0
        if t < 1.0: return (t - 0.5) * 2000.0
        if t < 2.0: return 1000.0
        if t < 2.3: return 1000.0 - (t - 2.0) * 3333.3
        return 0.0
    return frames(seconds, 60, lambda t: {"vx": v(t)})


def test_dash_lean_is_strong():
    """Ben 2026-12-11: too little lean on all 3 variants -> doubled (13 -> ~26 deg at a 1000 cm/s dash)."""
    assert max(abs(o["hip_pitch"] + o["sp_pitch"]) for o in run(_dash())) >= 50.0


def test_turn_lean_is_strong():
    def f(t):
        yaw = 90.0 * max(0.0, t - 0.5)
        return {"vx": 800.0 * math.cos(math.radians(yaw)), "vy": 800.0 * math.sin(math.radians(yaw)), "yaw": yaw}
    assert max(abs(o["hip_roll"] + o["sp_roll"]) for o in run(frames(3.0, 60, f))) >= 24.0


def _swing(o): return sum(abs(o["uf"][k]) + abs(o["us"][k]) for k in LIMBS)


def test_recovery_settles_noodles_after_a_stop():
    """Ben 2026-12-11: comic limbs while she moves, but she regains control once the motion stops. Looseness 100, 1.0-2.0 s after the
    stop: the limbs move less than half as much (around their rest) with Recovery 60 as with Recovery 0."""
    rest = run(hover(4.0), P_(Looseness=100.0))
    def energy(P):
        sn = run(_dash(), P)
        return sum(abs(_swing(a) - _swing(b)) for a, b in zip(sn[198:258], rest[198:258]))
    assert energy(P_(Looseness=100.0, Regain=60.0)) < 0.5 * energy(P_(Looseness=100.0, Regain=0.0))


def test_recovery_keeps_the_flop_while_moving():
    """...but the first flop after the stop still shows (peak within 10 %)."""
    a = run(_dash(), P_(Looseness=100.0, Regain=60.0)); b = run(_dash(), P_(Looseness=100.0, Regain=0.0))
    pa = max(_swing(o) for o in a[120:156]); pb = max(_swing(o) for o in b[120:156])
    assert pa >= 0.9 * pb, (pa, pb)


def test_recovery_blends():
    P = P_(Looseness=100.0, Regain=60.0); sn = run(_dash(), P)
    step = 1.0 / 60.0 / 0.08 * 1.05
    assert all(abs(b["rec"] - a["rec"]) <= step for a, b in zip(sn, sn[1:]))
    assert max(o["rec"] for o in sn) > 0.5


def test_steady_cruise_is_calm():
    """Ben 2026-12-11 (yes to the proposal): steady cruising counts as calm."""
    sn = run(frames(3.0, 60, lambda t: {"vx": 800.0}), P_(Regain=60.0))
    assert sn[-1]["rec"] > 0.9


@pytest.mark.parametrize("what", ["knock", "dash_start"])
def test_recovery_keeps_approved_motions(what):
    """FLIGHT_RULES R3 (2026-12-11): hovering is calm, so she was already firm when a hit landed - the approved knock shrank. A hit
    knocks her control out at once; the first reaction (hit, dash start) stays within 10 % of Recovery 0 at every looseness."""
    for loose in (50.0, 100.0):
        if what == "knock":
            path = hover(3.0); path[90]["knock"] = 1.0; win = slice(90, 130)
        else:
            path = _dash(); win = slice(30, 75)
        a = run(path, P_(Looseness=loose, Regain=60.0)); b = run(path, P_(Looseness=loose, Regain=0.0))
        fore = lambda o: sum(abs(x) for x in o["uf"])        # the swing itself; the sideways push comes from the body limits (round 2 ledger)
        pa = max(fore(o) for o in a[win]); pb = max(fore(o) for o in b[win])
        assert pa >= 0.9 * pb, (loose, pa, pb)


def test_caps_hold_with_every_slider_moved_at_once():
    """K3 (night 2026-12-11): Ben tunes many sliders together - random mixes of every slider at its ends / in between, every path."""
    rng = random.Random(4711)
    for _ in range(40):
        ex = {}
        for key, (lo, hi) in M.RANGES.items():
            ex[key] = rng.choice([lo, hi, rng.uniform(lo, hi)])
        P = P_(**dict({"Looseness": rng.choice([0.0, 50.0, 100.0])}, **ex))
        for o in run(_random_path(rng), P): _check_caps(o)


@pytest.mark.parametrize("fps", [10, 4, 1])
def test_hitches_settle_without_jitter(fps):
    """Night 2026-12-11: a loading hitch (dt 0.1 ... 1 s, capped at 0.1) at the stiffest / softest settings must still calm down -
    no limb buzzing frame to frame against a limit (semi-implicit Euler, 8 substeps)."""
    for P in (P_(Looseness=0.0, ArmDamp=0.3, LegDamp=0.3, ArmSwing=2.0, LegSwing=2.0),
              P_(Looseness=100.0, ArmDamp=0.3, LegDamp=0.3, ArmSwing=2.0, LegSwing=2.0)):
        path = frames(2.0, fps, lambda t: {"vx": 1500.0 if t < 1.0 else 0.0}) + hover(20.0, fps)
        snaps = run(path, P)
        tail = snaps[-max(3, fps):]
        for k in range(4):
            for pl in ("uf", "us", "lf", "ls"):
                vals = [o[pl][k] for o in tail]
                assert max(vals) - min(vals) < 0.5, (fps, pl, k, vals[:6])
        for o in snaps: _check_caps(o)


def test_no_lift_while_posing_at_start():
    """Third review 2: the lift makes room for the hang's sole drop; while a pose / game montage plays the hang is not applied, so a
    flight starting then (Fly on in a pose, an un-yield during the grab's last montage) must not move her up 7 cm off the zombie."""
    snaps = run(frames(0.5, 60, lambda t: {"posing": 1.0, "floor_gap": 0.0}))
    assert all(o["lift"] == 0.0 for o in snaps)
    snaps = run(frames(0.5, 60, lambda t: {"posing": 0.0, "floor_gap": 0.0}))
    assert snaps[0]["lift"] == M.DEFAULTS["LiftOnStart"]                         # not posing: unchanged


def test_lift_when_a_pose_ends_at_floor_height():
    """Fourth review 3: Fly on during a pose / drink at the floor, the pose ends while she still hovers there -> the usual take-off lift
    (room for the hang's sole drop), not the floor fold; once only. High in the air no lift (gap too big)."""
    snaps = run(frames(1.0, 60, lambda t: {"posing": 1.0 if t < 0.5 else 0.0, "floor_gap": 0.0}))
    lifts = [i for i, o in enumerate(snaps) if o["lift"] > 0.0]
    assert lifts == [29], lifts                                                   # frame 29 = t 0.5 s, the first without the pose
    snaps = run(frames(1.0, 60, lambda t: {"posing": 1.0 if t < 0.5 else 0.0, "floor_gap": 200.0}))
    assert all(o["lift"] == 0.0 for o in snaps)


@pytest.mark.parametrize("loose", [0.0, 50.0, 100.0])
def test_same_motion_at_any_frame_rate(loose):
    """Night 2026-12-11 extra check: Ben plays with t.MaxFPS 0 (uncapped, 150-250 fps) - the dash must look the same at 30 / 144 /
    240 fps as at 60: every limb / lean angle within 5 deg at every 0.1 s (measured worst 3.9 deg, Looseness 100, the stop's whip)."""
    ref = run(dash(60), P=P_(Looseness=loose))
    for fps in (30, 144, 240):
        sn = run(dash(fps), P=P_(Looseness=loose))
        for k in range(1, 50):
            a, b = ref[int(round(k * 0.1 * 60)) - 1], sn[int(round(k * 0.1 * fps)) - 1]
            for key in ("uf", "us", "lf", "ls"):
                assert max(abs(x - y) for x, y in zip(a[key], b[key])) < 5.0, (fps, loose, k, key)
            for key in ("sp_pitch", "sp_roll", "head_pitch", "head_roll"):
                assert abs(a[key] - b[key]) < 5.0, (fps, loose, k, key)


# ---------------------------------------------------------------- K3 on her mesh (night 2026-12-11, FLIGHT_RULES P19)
def _maps():
    import sys, os
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(here, "tools"))
    try:
        import k3_limits_r3 as K
    except ImportError: pytest.skip("k3_limits_r3 / contact maps (build\\k3r3) are not part of AltUI")
    if not os.path.exists(os.path.join(K.R3, "lean_0_0.json")): pytest.skip("contact maps not in build\\k3r3 (run build\\k3_sweeps_r3.sh)")
    return K


def test_k3_table_covers_pitch_and_roll():
    """Round 2 (P24), round 3 (arm angles from her torso): at every measured point (lean -60..60 both ways, swing -75..120) the arm is never let further in, nor its elbow further
    bent, than measured clear on her mesh; flight_k3.py is the generator's current output; the rest pose is untouched."""
    K = _maps(); D = K.maps(); s = M.new_state(); M.reset(s)
    assert len(s.k3) == 11980 and max(abs(a - b) for a, b in zip(s.k3, K.values())) < 0.051
    for p in K.P:
        for r in K.R:
            u, e = K.raw_us(D, p, r), K.raw_lf(D, p, r)
            for i, uf in enumerate(K.UF):
                us, lf = M.k3_arm(s, uf, p, r)
                assert us >= (K.BLOCKED if u[i] > 40 else u[i]) - 0.06 and lf <= e[i] + 0.06, (p, r, uf)
    assert M.k3_arm(s, 0.0, 0.0, 0.0)[0] <= 0.0 and M.k3_arm(s, 0.0, 0.0, 0.0)[1] >= 60.0
    assert M.k3_arm(s, 150.0, 70.0, -70.0) == M.k3_arm(s, 120.0, 60.0, -60.0)


def _elbow_ok(s, o, k, rs, lim, seen=0.0):
    """The elbow may be past its contact angle only as far as the upper arm makes room for it: 10 deg (the soft cushion) + 2 deg per degree the
    arm is further out than its own limit (round 2; the table is measured AT that limit), or `seen` deg (the hard cap of the angle shown, for the sliders' ends). The proof stays the mesh check."""
    top = M.k3_arm(s, o["uf"][k], o["sp_pitch"], rs)[1]
    assert o["lf"][k] <= top + max(10.0 + 2.0 * max(o["us"][k] - lim, 0.0), seen), (k, o["uf"][k], o["us"][k], lim, o["lf"][k], top)


def test_straight_legs_raised_high_do_not_cross():
    """Round 2 (leg map 2026-12-12): both thighs 100 deg forward with straight knees cross from 10 deg of spread on; 90 deg is free."""
    P = P_(Looseness=50.0, **EXTREME_A); fr = frames(2.0, 60, lambda t: {"knock": 1.0 if abs(t - 1.0) < 0.01 else 0.0, "vx": 0.0}); seen = 0
    for o in run(fr, P):
        for k in (2, 3):
            if o["uf"][k] > 99.0 and o["lf"][k] > -5.0: seen += 1; assert o["us"][k] <= 12.0, (o["uf"][k], o["us"][k], o["lf"][k])
    assert seen


@pytest.mark.parametrize("path", ["dash", "turn", "rise", "knock", "random"])
@pytest.mark.parametrize("loose", [0.0, 100.0])
def test_arms_stop_at_her_body(path, loose):
    """K3: the arms never go further inward than the contact table allows, and the elbow never bends past the contact formula, for the
    lean of that frame (tolerances = the design: inward 3 deg = the hard stop uses last frame's look-ahead limit; elbow 9 deg = a stiff cushion, not a hard stop, so it cannot pop - fifth review 1; the PROOF is the mesh check preview/k3_check.py)."""
    import random
    if path == "dash": fr = dash()
    elif path == "turn": fr = frames(5.0, 60, lambda t: {"vx": 800.0 * dcos_(90.0 * t), "vy": 800.0 * dsin_(90.0 * t), "yaw": 90.0 * t})
    elif path == "rise": fr = frames(5.0, 60, lambda t: {"vz": 600.0 if t < 1.5 else (-600.0 if t < 3.0 else 0.0)})
    elif path == "knock": fr = frames(3.0, 60, lambda t: {"knock": 1.0 if abs(t - 1.0) < 0.01 else 0.0, "vx": 300.0})
    else: fr = _random_path(random.Random(7))
    s = M.new_state(); M.reset(s); P = P_(Looseness=loose)
    for inp in fr:
        M.step(s, inp, P); o = M.outputs(s)
        for k in (0, 1):
            rs = o["sp_roll"] if k == 0 else -o["sp_roll"]
            lim = max(M.k3_arm(s, o["uf"][k], o["sp_pitch"], rs)[0], M.k3_leg(s, o["uf"][k], o["sp_pitch"], rs, o["uf"][k + 2], o["us"][k + 2]))
            assert o["us"][k] >= lim - 3.0, (path, k, o["uf"][k], o["us"][k], lim)
            _elbow_ok(s, o, k, rs, lim)


def test_rest_pose_is_unchanged_by_the_contact_limits():
    o = run(hover(3.0))[-1]
    assert o["uf"][:2] == [0.0, 0.0] and o["us"][:2] == [0.0, 0.0] and o["lf"][:2] == [0.0, 0.0]


def dcos_(a): return M.dcos(a)
def dsin_(a): return M.dsin(a)


EXTREME_A = {"ArmBack": 60.0, "LegBack": 40.0, "ArmOut": 80.0, "ArmBend": 90.0, "LegBend": 0.0, "Drift": 3.0, "ArmSwing": 2.0, "LegSwing": 2.0, "ArmDrop": 30.0, "LegSpread": 30.0, "LegApart": 30.0,
             "TorsoFwd": 40.0, "TorsoTurn": 40.0, "KnockJolt": 3.0, "SideDiff": 0.5, "ArmDamp": 0.3, "LegDamp": 0.3}
EXTREME_B = {"ArmBack": -30.0, "LegBack": -30.0, "ArmOut": 0.0, "ArmBend": 90.0, "LegBend": 90.0, "Drift": 3.0, "ArmSwing": 2.0, "LegSwing": 2.0, "ArmDrop": 30.0, "LegSpread": 0.0, "LegApart": 0.0,
             "TorsoFwd": -30.0, "TorsoTurn": 40.0, "KnockJolt": 3.0, "SideDiff": 0.5, "ArmDamp": 3.0, "LegDamp": 3.0}


@pytest.mark.parametrize("extreme", ["A", "B"])
@pytest.mark.parametrize("loose", [0.0, 100.0])
def test_limbs_stop_at_her_body_at_the_largest_slider_values(extreme, loose):
    """K3 at the sliders' ends (P19 rounds 3-4): arms within the contact tables incl. the same-side leg's part, legs never inward of
    0 deg (her calves / feet meet at -5..-7.5), on a random flight."""
    import random
    P = P_(Looseness=loose, **(EXTREME_A if extreme == "A" else EXTREME_B))
    s = M.new_state(); M.reset(s)
    for inp in _random_path(random.Random(11)):
        M.step(s, inp, P); o = M.outputs(s)
        for k in (0, 1):
            rs = o["sp_roll"] if k == 0 else -o["sp_roll"]
            lim = max(M.k3_arm(s, o["uf"][k], o["sp_pitch"], rs)[0], M.k3_leg(s, o["uf"][k], o["sp_pitch"], rs, o["uf"][k + 2], o["us"][k + 2]))
            assert o["us"][k] >= lim - 3.0, (k, o["uf"][k], o["us"][k], lim)
            _elbow_ok(s, o, k, rs, lim, 25.1)
        for k in (2, 3):
            assert o["us"][k] >= 0.0 - 1e-6, (k, o["us"][k])


def test_k3_leg_table_covers_swing_to_cap():
    """Round 2: every arm-against-leg point measured on her mesh (leg -45..105, spread 0..40, leaning up to 45 deg both ways) is respected:
    at most 1 % of them more than 1 deg too low, none more than 5."""
    K = _maps(); s = M.new_state(); M.reset(s); n = low = 0
    for sp, p, r, T in K.leg_maps():
        for k, luf in enumerate(K.LUF):
            for i, auf in enumerate(K.AUF):
                w = T[k][i]
                if w <= -10.0: continue
                e = w - max(M.k3_arm(s, auf, p, r)[0], M.k3_leg(s, auf, p, r, luf, sp)); n += 1; low += e > 1.0
                assert e < 5.0, (sp, p, r, luf, auf, w, e)
    assert n >= 2400 and low <= 0.01 * n, (low, n)
    assert M.k3_leg(s, 0.0, 0.0, 0.0, 0.0, 0.0) <= 0.0 and M.k3_leg(s, 0.0, 0.0, 0.0, 0.0, 3.0) <= 2.0        # the rest pose stays the rest pose


@pytest.mark.parametrize("path", ["dash", "turn"])
def test_contact_limits_make_no_pops(path, monkeypatch):
    """Fifth review 1: the arm must slide round her hip, not jump onto the limit. Worst frame-to-frame kink (2nd difference, 60 fps) of the
    arms' inward angle and elbow at Looseness 100 with the contact limits <= 1.5 x the same flight without them (+1 deg), 30 fps."""
    import flight_sim as SF      # the preview flights at 30 fps (the review measured there: turn elbow 11.3 -> 0 in one frame)
    def kinks():
        sn = SF.run(path, 100)["frames"]; w = 0.0
        for key in ("us", "lf"):
            for k in (0, 1):
                v = [f["out"][key][k] for f in sn]
                w = max([w] + [abs(v[i + 1] - 2 * v[i] + v[i - 1]) for i in range(1, len(v) - 1)])
        return w
    with_k3 = kinks()
    monkeypatch.setattr(M, "k3_arm", lambda s, uf, p, r: (-20.0, 110.0))
    monkeypatch.setattr(M, "k3_leg", lambda s, a, p, r, b, c: -20.0)
    without = kinks()
    assert with_k3 <= 1.5 * without + 1.0, (with_k3, without)

def test_compiles_with_altui_py2bp():
    """AltUI's py2bp (identical to his) compiles the model + extbp into Fly_* functions; S_k3 carries the 11980 contact numbers as its default."""
    import flight_core
    fns, vs = flight_core.compile_model()
    assert fns and all(f["name"].startswith("Fly_") for f in fns)
    k3 = [v for v in vs if v["name"] == "S_k3"]
    assert len(k3) == 1 and len(k3[0]["default"].strip("()").split(",")) == 11980



import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
