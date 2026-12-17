"""Round 2 (plan 2026-12-11-jodis-flight-round2.md) - the model's new behaviour, one section per Task."""
import math
from flight_funcs import pytest
import flight_model as M
import flight_sim as SF
from flight_funcs import BEN
from test_flight_model import frames, hover, dash, ramp, run, P_, _random_path, _check_caps, LIMBS, ARMS, LEGS


def PN(**kw):
    """The real defaults (every round-2 move on)."""
    p = dict(M.DEFAULTS); p.update(kw); return p


def _diff(a, b, limbs, keys=("uf", "us", "lf")):
    return max(abs(x[k][i] - y[k][i]) for x, y in zip(a, b) for k in keys for i in limbs)


def test_ben_values_fit_the_sliders():
    for k, v in BEN.items():
        assert k in M.DEFAULTS, k
        if k in M.RANGES: assert M.RANGES[k][0] <= v <= M.RANGES[k][1], k


@pytest.mark.parametrize("fps", [30, 60, 144])
def test_ben_values_stay_within_the_caps(fps):
    import random
    for path in (dash(fps), _random_path(random.Random(21), fps)):
        for o in run(path, P_(**BEN)): _check_caps(o)


# ---------------------------------------------------------------- Task 3: open / height while trailing, hip fold both ways
def cruise_(v=1000.0, sec=4.0, fps=60):
    return frames(sec, fps, lambda t: {"vx": ramp(t, 0.5, 1.5, 0, v)})


def _kink(snaps, key, k):
    v = [o[key][k] for o in snaps]
    return max(abs(v[i + 1] - 2 * v[i] + v[i - 1]) for i in range(1, len(v) - 1))


def _no_new_pops(P, path=None, keys=("uf", "us", "lf"), base=None):
    """No-pop rule: the worst frame-to-frame kink at 30 fps <= 1.5 x the same limb pair's worst without the new setting + 1 deg, or 1.5 x
    the worst of the motions Ben approved with his own values (4.4 deg, build/kinks2.py), whichever is more (Ruling, ledger)."""
    p = path or dash(30)
    a, b = run(p, base or P_()), run(p, P)
    for grp in (ARMS, LEGS):
        old = max(_kink(a, key, k) for key in keys for k in grp); lim = max(1.5 * old + 1.0, 6.6)
        for key in keys:
            for k in grp: assert _kink(b, key, k) <= lim, (key, k, old, _kink(b, key, k))


def test_fold_hip_negative_bends_behind():
    def path(): return frames(4.0, 60, lambda t: {"floor_gap": ramp(t, 0.5, 2.5, 40.0, -15.0), "vz": 0.0})
    z, p, n = (run(path(), P_(FoldHip=v))[-1] for v in (0.0, 0.3, -0.3))
    for k in LEGS:
        dp, dn = p["uf"][k] - z["uf"][k], n["uf"][k] - z["uf"][k]
        assert dp > 5.0 and dn == pytest.approx(-dp, rel=0.05), (dp, dn)


@pytest.mark.parametrize("fold", [-0.6, -0.3, 0.6])
def test_fold_hip_keeps_toes_off_the_floor(fold):
    from test_flight_model import _sole_above_floor
    path = frames(4.0, 60, lambda t: {"floor_gap": ramp(t, 0.5, 2.5, 40.0, -25.0)})
    for inp, o in zip(path, run(path, P_(FoldHip=fold))):
        for k in LEGS: assert _sole_above_floor(o, k, inp["floor_gap"]) >= -0.5


# ---------------------------------------------------------------- Task 4: hit recovery
def _knock(P, sec=8.0, side=1.0):
    path = hover(sec); path[90]["knock"] = side
    return run(hover(sec), P), run(path, P)


@pytest.mark.parametrize("sec", [0.5, 1.5, 3.0])
@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_knock_recover_sets_whole_recovery(sec, who):
    """K16: the torso back within 1 deg AND her limbs' control back within 5 % of calm after `KnockRecover` seconds (+-20 %)."""
    base = dict(BEN) if who == "ben" else {}
    a, b = _knock(P_(**dict(base, KnockRecover=sec)))
    t_torso = max(i for i in range(90, len(b)) if abs(b[i]["sp_pitch"] - a[i]["sp_pitch"]) > 1.0)
    t_ctrl = max(i for i in range(90, len(b)) if b[i]["rec"] < 0.95 * a[i]["rec"])
    for t in (t_torso, t_ctrl): assert (t - 90) / 60.0 == pytest.approx(sec, rel=0.2), (t_torso, t_ctrl)


@pytest.mark.parametrize("jolt", [0.5, 1.0, 1.6])
def test_knock_jolt_peak_independent_of_recover(jolt):
    peak = []
    for sec in (0.5, 3.0):
        a, b = _knock(P_(KnockJolt=jolt, KnockRecover=sec)); peak.append(max(abs(y["sp_pitch"] - x["sp_pitch"]) for x, y in zip(a, b)))
    assert peak[0] == pytest.approx(peak[1], rel=0.1), peak
    assert peak[1] == pytest.approx(19.0 * jolt, rel=0.15), peak                           # round 1's default peak (19 deg at 1.0)


def test_two_hits_do_not_add_up_without_end():
    path = hover(6.0)
    for i in range(60, 200, 20): path[i]["knock"] = 1.0
    for o in run(path, P_(**dict(BEN))): _check_caps(o)
    assert abs(run(path + hover(4.0), P_(**BEN))[-1]["sp_pitch"]) < 1.0


def test_knock_makes_no_one_frame_jump():
    """The torso is thrown within a few frames, never in one (30 fps: no step over 12 deg at jolt 1)."""
    path = hover(4.0, 30); path[45]["knock"] = 1.0; sn = run(path)
    assert max(abs(b["sp_pitch"] - a["sp_pitch"]) for a, b in zip(sn, sn[1:])) <= 12.0


# ---------------------------------------------------------------- Task 6: eased transitions
def _sstep(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def test_float_weight_eases_in_over_ClothIn():
    sn = run(frames(2.0, 60, lambda t: {}), PN(ClothIn=0.6)); w = [o["cloth_w"] for o in sn]
    assert w[0] <= 0.05 and w[18] == pytest.approx(0.5, abs=0.08)
    full = next(i for i, x in enumerate(w) if x >= 0.999) / 60.0
    assert full == pytest.approx(0.6, rel=0.1)


def test_float_out_eases():
    sn = run(frames(3.0, 60, lambda t: {"flying": 1.0 if t < 1.5 else 0.0}), PN(ClothOut=0.4)); w = [o["cloth_w"] for o in sn]
    assert w[88] > 0.999 and w[91] > 0.95
    gone = next(i for i in range(91, len(w)) if w[i] <= 0.001) / 60.0 - 1.5
    assert gone == pytest.approx(0.4, rel=0.12)


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_lift_is_spread_over_LiftTime(who):
    """P23: not 30 cm in one frame. The whole lift arrives, eased, and the legs never fold under her on the way."""
    P = PN(**(BEN if who == "ben" else {})); s = M.new_state(); M.reset(s); z = 0.0; lifts = []; knee = 0.0
    for i in range(150):
        M.step(s, {"dt": 1 / 60.0, "flying": 1.0, "floor_gap": z - SF.SOLE_DROP * s.hang}, P); o = M.outputs(s)
        z += o["lift"]; lifts.append(o["lift"]); knee = max(knee, abs(o["lf"][2]), abs(o["uf"][2]))
    assert z == pytest.approx(P["LiftOnStart"], abs=0.01)
    assert max(lifts) <= 0.1 * P["LiftOnStart"] and lifts[0] < 0.02 * P["LiftOnStart"]
    # never more knee than where she ends up hovering (Ben's FoldDist 30 keeps them bent ~6 deg at that height, as in v0.01)
    assert knee <= max(abs(o["lf"][2]), abs(o["uf"][2])) + 1.0, knee


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_start_from_standing_no_pop(who):
    """The whole take-off at 30 fps: no Ext rotator kinks more than round 1's approved worst (4.4) x 1.5, the float gravity moves <= 15 % a frame."""
    P = PN(**(BEN if who == "ben" else {})); SF_SET = dict(P)
    old = dict(SF.SET); SF.SET.clear(); SF.SET.update({k: v for k, v in SF_SET.items() if k != "Looseness"})
    try: fr = SF.run("start", P["Looseness"])["frames"]
    finally: SF.SET.clear(); SF.SET.update(old)
    for b in fr[0]["ext"]:
        for j in range(3):
            v = [f["ext"][b][j] * f["out"]["alpha"] for f in fr]
            assert max(abs(v[i + 1] - 2 * v[i] + v[i - 1]) for i in range(1, len(v) - 1)) <= 6.6, b
    w = [f["out"]["cloth_w"] for f in fr]; assert P["ClothIn"] < 0.3 or max(abs(b - a) for a, b in zip(w, w[1:])) <= 0.15      # (K19: 0 s = at once is what Ben asked for)
    z = [f["z"] for f in fr]; assert max(abs(b - a) for a, b in zip(z, z[1:])) <= 0.2 * P["LiftOnStart"]


# ---------------------------------------------------------------- Task 7: landing
def _land(P, kind, fps=60):
    """kind "off": Fly off at 120 cm, she falls and lands. "sink": sinks onto the floor with Fly on (the game stops her there)."""
    s = M.new_state(); M.reset(s); z = 120.0 if kind == "off" else 150.0; vz = 0.0; out = []; dt = 1.0 / fps
    for i in range(int(6 * fps)):
        t = i * dt; fly = 1.0; air = 0.0
        if kind == "off":
            if t >= 1.5: fly = 0.0
            if not fly and z > 0.0: vz -= 980.0 * dt; air = 1.0
        else: vz = ramp(t, 1.0, 1.2, 0.0, -300.0)
        z2 = z + vz * dt
        if z2 <= 0.0: z2 = 0.0; vz = 0.0; air = 0.0
        z = z2
        M.step(s, {"dt": dt, "vz": vz, "flying": fly, "falling": air, "floor_gap": z - SF.SOLE_DROP * s.hang if fly else 1e9}, P)
        o = M.outputs(s); o["z"] = z; o["t"] = t; out.append(o)
    return out


def _knee(o, k=2): return -o["lf"][k] * o["alpha"]


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("kind", ["off", "sink"])
def test_landing_absorbs(kind, who):
    base = dict(BEN) if who == "ben" else {}; P, P0 = PN(**base), PN(**dict(base, LandDepth=0.0, LandArms=0.0))
    a, b = _land(P0, kind), _land(P, kind); d = [_knee(y) - _knee(x) for x, y in zip(a, b)]
    arm = [y["us"][0] * y["alpha"] - x["us"][0] * x["alpha"] for x, y in zip(a, b)]
    i0 = next(i for i, o in enumerate(b) if o["z"] <= 0.0)
    assert max(abs(x) for x in d[:i0 - 1]) < 1e-6                                     # nothing before the floor
    if P["LandDepth"] > 0.0 and not (kind == "sink" and who == "ben"):                                         # Ben's FoldDist 30 already holds her knees far bent there
        assert max(d) == pytest.approx(P["LandDepth"], rel=0.15), max(d)
        back = max(i for i, x in enumerate(d) if x > 0.5); assert (back - i0) / 60.0 == pytest.approx(P["LandTime"], rel=0.2)
    assert 0.75 * P["LandArms"] <= max(arm) <= 1.4 * P["LandArms"], max(arm)          # (her hips may hold them further out meanwhile)
    assert b[-1]["alpha"] == (0.0 if kind == "off" else 1.0)


def test_land_is_gentle_when_she_settles_slowly():
    """Scaled by the touchdown speed: switched off a hand above the floor = a small dip, not a full squat."""
    s = M.new_state(); M.reset(s); P = PN(); z = 10.0; vz = 0.0; best = 0.0
    for i in range(240):
        fly = 1.0 if i < 60 else 0.0; air = 0.0
        if not fly and z > 0: vz -= 980 / 60.0; air = 1.0
        z += vz / 60.0
        if z <= 0: z = 0.0; vz = 0.0; air = 0.0
        M.step(s, {"dt": 1 / 60.0, "vz": vz, "flying": fly, "falling": air, "floor_gap": z if fly else 1e9}, P)
        o = M.outputs(s); best = max(best, _knee(o) if not fly else 0.0)
    assert 5.0 < best < 0.8 * P["LandDepth"], best


def test_land_zero_is_off():
    for kind in ("off", "sink"):
        a = _land(PN(LandDepth=0.0, LandArms=0.0), kind); assert all(o["land"] == 0.0 for o in a)
    assert all(o["alpha"] == 0.0 for o in _land(PN(LandDepth=0.0, LandArms=0.0), "off") if o["t"] > 2.1)


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("kind", ["off", "sink"])
def test_landing_no_pop(kind, who):
    b = _land(PN(**(BEN if who == "ben" else {})), kind, 30)
    a = _land(PN(**dict(BEN if who == "ben" else {}, LandDepth=0.0, LandArms=0.0)), kind, 30)
    for key in ("uf", "us", "lf"):
        for k in LIMBS:
            v, w = ([o[key][k] * o["alpha"] for o in x] for x in (b, a))
            kb, ka = (max(abs(x[i + 1] - 2 * x[i] + x[i - 1]) for i in range(1, len(x) - 1)) for x in (v, w))
            assert kb <= max(1.5 * ka + 1.0, 10.0), (key, k, ka, kb)                     # 25 deg of knee in 0.14 s = up to ~9 at 30 fps


def test_landing_keeps_the_toes_at_the_floor():
    """She lands on the balls of her feet: standing leg + the absorb angles -> lowest foot point within 1 cm of the floor."""
    for o in _land(PN(), "off"):
        if o["land"] <= 0.02 or o["t"] < 2.3: continue
        th = math.radians(o["uf"][2] * o["alpha"]); sh = th + math.radians(o["lf"][2] * o["alpha"]); ft = sh - math.radians(o["toe"][0] * o["alpha"])
        ankle = M.LEG - 40.0 * math.cos(th) - (M.LEG - 40.0) * math.cos(sh)                     # how far the ankle is lifted
        toe = ankle + 15.0 * math.sin(ft)                                                      # 15 cm in front; ft < 0 = toes down
        assert -1.0 <= min(toe, ankle) <= 1.0, (o["t"], ankle, toe)


def test_awake_until_the_landing_is_over():
    b = _land(PN(), "off"); td = next(o["t"] for o in b if o["z"] <= 0.0)
    for o in b:
        if o["t"] < td + 0.40: assert o["awake"] == 1.0, o["t"]
        if o["t"] > td + 1.0: assert o["awake"] == 0.0, o["t"]


# ---------------------------------------------------------------- Task 8: streamline, treading air
def _line(**v): return frames(6.0, 60, lambda t: {k: ramp(t, 0.5, 1.5, 0.0, x) for k, x in v.items()})


def hover_long(sec=12.0, fps=60, push=None): return frames(sec, fps, lambda t: {"vx": 300.0 if push and t > push else 0.0})


def test_tread_starts_after_delay():
    P = PN(); sn = run(hover_long(), P); d = P["TreadDelay"]
    assert all(abs(o["uf"][k]) < 0.01 for o in sn[:int(d * 60) - 2] for k in LEGS)
    late = sn[int((d + 3) * 60):]; z = 0.0; zs = []
    for o in sn: z += o["lift"]; zs.append(z)
    for k in LEGS:
        v = [o["uf"][k] for o in late]; assert (max(v) - min(v)) / 2.0 == pytest.approx(P["TreadKick"], rel=0.15)
    assert min(o["uf"][2] - o["uf"][3] for o in late) < -P["TreadKick"]                         # the legs kick in turn
    zl = zs[int((d + 3) * 60):]; assert max(zl) - min(zl) == pytest.approx(P["TreadBob"], rel=0.2)
    v = [o["uf"][2] for o in late]; n = sum(1 for a, b in zip(v, v[1:]) if a < 0 <= b)
    assert n / (len(late) / 60.0) == pytest.approx(P["TreadRate"], rel=0.25)


def test_tread_stops_on_push():
    sn = run(hover_long(push=8.0), PN()); calm = run(hover_long(push=8.0), PN(TreadKick=0.0, TreadBob=0.0))
    assert max(abs(a["uf"][k] - b["uf"][k]) for a, b in zip(sn[int(9.5 * 60):], calm[int(9.5 * 60):]) for k in LEGS) < 1.0      # (round 3: fades over half a second)
    z = sum(o["lift"] for o in sn); assert abs(z) < 0.05                                        # the bob gives back what it took


def test_no_tread_near_the_floor_or_in_a_pose():
    for kw in ({"floor_gap": 12.0}, {"posing": 1.0}):
        sn = run(frames(8.0, 60, lambda t: dict(kw)), PN(LiftOnStart=0.0)); ref = run(frames(8.0, 60, lambda t: dict(kw)), PN(LiftOnStart=0.0, TreadKick=0.0, TreadBob=0.0))
        assert _diff(sn, ref, LIMBS) < 1e-9 and all(o["lift"] == 0.0 for o in sn)


# ---------------------------------------------------------------- Task 9: flutter
def _fl(o): return (o["flut_x"], o["flut_y"], o["flut_z"])


def test_flutter_zero_is_off():
    for o in run(_line(vx=900.0), PN(Flutter=0.0)): assert _fl(o) == (0.0, 0.0, 0.0)


def test_flutter_tilts_against_velocity():
    def mean(v, **kw):
        sn = run(_line(**v), PN(**kw))[180:]; return [sum(_fl(o)[j] for o in sn) / len(sn) for j in range(3)], sn
    m4, _ = mean(dict(vx=400.0)); m8, sn = mean(dict(vx=800.0)); m20, _ = mean(dict(vx=2000.0)); side, _ = mean(dict(vy=-800.0))
    assert m8[0] < -0.2 and abs(m8[1]) < 0.05 and m8[0] < 1.6 * m4[0]                      # against +X, stronger with speed
    assert m20[0] == pytest.approx(m8[0], rel=0.1)                                        # full at 800 cm/s
    assert side[1] > 0.2                                                                  # flying to -Y: pulled to +Y
    y = [o["flut_y"] for o in sn]; n = sum(1 for a, b in zip(y, y[1:]) if a < 0 <= b) / (len(y) / 60.0)
    assert n == pytest.approx(3.0, rel=0.2) and max(y) > 0.05


def test_flutter_hover_calm():
    for o in run(_line(vx=40.0), PN()): assert max(abs(x) for x in _fl(o)) < 1e-9


def test_new_moves_keep_the_caps():
    import random
    rng = random.Random(99)
    for i in range(24):
        ex = {k: rng.choice([lo, hi, rng.uniform(lo, hi)]) for k, (lo, hi) in M.RANGES.items()}
        path = _random_path(rng)
        for j, inp in enumerate(path): inp["falling"] = 1.0 if 150 < j < 180 else 0.0; inp["flying"] = 0.0 if 150 < j < 200 else 1.0
        for o in run(path, PN(**ex)): _check_caps(o); assert 0.0 <= o["alpha"] <= 1.0 and 0.0 <= o["cloth_w"] <= 1.0


# ---------------------------------------------------------------- Task 5 mesh check (night 2026-12-12): the forearm's own inward swing
@pytest.mark.parametrize("who", ["defaults", "ben", "A"])
def test_forearm_swing_counts_against_the_body_limit(who):
    """The lower arm may swing 10 deg inward on its own: at the limit that put her thumb 0.7 - 4.5 cm in the hip. Upper arm + 0.55 x the
    forearm's inward swing (the hand's share of the arm) never goes past the limit."""
    from test_flight_model import EXTREME_A, _random_path
    import random
    P = PN(Looseness=100.0, **{"defaults": {}, "ben": {k: v for k, v in BEN.items() if k != "Looseness"}, "A": EXTREME_A}[who])
    s = M.new_state(); M.reset(s); seen = 0
    for inp in dash() + _random_path(random.Random(5)):
        M.step(s, inp, P); o = M.outputs(s)
        for k in ARMS:
            rs = o["sp_roll"] if k == 0 else -o["sp_roll"]
            lim = max(M.k3_arm(s, o["uf"][k], o["sp_pitch"], rs)[0], M.k3_leg(s, o["uf"][k], o["sp_pitch"], rs, o["uf"][k + 2], o["us"][k + 2]))
            assert o["us"][k] + 0.55 * min(o["ls"][k], 0.0) >= lim - 1.5, (k, o["us"][k], o["ls"][k], lim); seen += o["ls"][k] < -1.0
    assert seen > 10


@pytest.mark.parametrize("kind", ["lookoff", "grab", "lowoff"])
def test_landing_only_where_there_is_a_floor(kind):
    """Review 2: "Flying look" switched off, or a grab / a bed, while she sinks high up: no knees, no arms. Fly off just above the floor (the game
    never passes through Falling): the landing still shows."""
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS); best = 0.0
    for i in range(240):
        t = i / 60.0; gap = 500.0 if kind != "lowoff" else max(0.0, 400.0 - max(0.0, t - 1.0) * 300.0)
        inp = dict(dt=1 / 60, vx=0.0, vy=0.0, vz=-300.0 if t > 1.0 and gap > 0.0 else 0.0, yaw=0.0, flying=1.0, posing=0.0, floor_gap=gap, knock=0.0, falling=0.0)
        if kind == "lookoff" and t > 2.0: inp["flying"] = 0.0
        if kind == "grab" and t > 2.0: inp["flying"] = 0.0; inp["vz"] = 0.0
        if kind == "lowoff" and gap < 10.0: inp["flying"] = 0.0
        M.step(s, inp, P); best = max(best, s.land)
    assert (best > 0.5) if kind == "lowoff" else best == 0.0, best


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
