"""Round 5 (Ben 2026-12-13): the high speed pose lasts as long as Shift is held, also in a fast dive."""
import json, os
import flight_funcs  # sets up sys.path (assets/gen) before the model imports
import flight_model as M, flight_play as PF

HOLD = lambda t: (1.0, 0, 0, 0.0, 1 if t > 1.0 else 0)
FASTDIVE = lambda t: (1.0, 0, -1.0 if t > 2.0 else 0, 0.0, 1 if t > 1.0 else 0)
NORMAL = lambda t: (1.0 if t < 4 else 0.0, 0, -1.0 if 2.0 < t < 3.5 else 0, 0.0, 0)


def play(keys, sec=6.0, **kw): return PF.play(dict(M.BEN4, **kw), keys, 90, sec, 2500.0)
def late(r, a=3.5): return [o for o in r if o["t"] >= a]


def test_she_stays_flat_while_shift_is_held():
    """Ben 2026-12-13: not a "boost" - the pose of speeding up (2.0 s here: still accelerating) IS the high speed pose, for as long as Shift is held."""
    r = play(HOLD, 12.0); a = min(r, key=lambda o: abs(o["t"] - 2.1))
    for o in late(r, 2.6):
        assert abs(o["hip_pitch"] - a["hip_pitch"]) < 3.0 and abs(o["sp_pitch"] - a["sp_pitch"]) < 3.0, (o["t"], o["hip_pitch"], a["hip_pitch"])
        for k in range(4): assert abs(o["uf"][k] - a["uf"][k]) < 12.0 and abs(o["lf"][k] - a["lf"][k]) < 12.0, (o["t"], k, o["uf"][k], a["uf"][k], o["lf"][k], a["lf"][k])
    assert max(o["hip_pitch"] for o in late(play(HOLD, FastHold=0.0))) < 60.0                  # 0 = v0.04: she comes up again


def test_normal_speed_is_untouched():
    a, b = play(NORMAL, FastHold=0.0), play(NORMAL, FastHold=1.0)
    for x, y in zip(a, b): assert x["hip_pitch"] == y["hip_pitch"] and x["uf"] == y["uf"] and x["us"] == y["us"] and x["lf"] == y["lf"]


def test_arms_closed_in_a_fast_dive():
    r = late(play(FASTDIVE, 7.0), 4.5); assert min(o["dive"] for o in r) > 0.95 and min(o["fast"] for o in r) > 0.95
    for o in r: assert max(o["us"][0], o["us"][1]) < M.BEN4["FastArmOut"] + 8.0 and max(o["uf"][0], o["uf"][1]) < -20.0


def test_shift_let_go_no_jump():
    r = play(lambda t: (1.0, 0, 0, 0.0, 1 if 1.0 < t < 4.0 else 0), 7.0)
    d = max(abs(b["hip_pitch"] - a["hip_pitch"]) for a, b in zip(r, r[1:]) if a["t"] > 3.5); assert d < 3.0, d
    assert abs(r[-1]["hip_pitch"] - play(lambda t: (1.0, 0, 0, 0.0, 0), 7.0)[-1]["hip_pitch"]) < 1.0


def test_defaults_are_bens_values():
    s = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flight_ben_v004.json")))
    diff = {k: (v, s[k]) for k, v in M.BEN4.items() if k in s and abs(float(v) - s[k]) > 1e-3}
    assert diff == {"FastArmBack": (15.0, 0.0), "BrakeSwing": (0.5, 0.4)} and M.BEN4["FastHold"] == 1.0


def test_landing_out_of_a_shift_flight_stays_on_the_floor():
    """v0.05 in game (Ben 2026-12-13: "she sometimes clips into the ground on landing"): Fly off low at Shift speed, her feet went 12 cm into the floor: her body came up slower than her legs swung down."""
    import flight_body_np
    for v0, shift, h, coast in ((7500.0, 1.0, 20.0, 0.0), (7500.0, 1.0, 35.0, 0.0), (7500.0, 1.0, 20.0, 0.5), (2500.0, 0.0, 20.0, 0.0)):
        for fps in (30, 90):
            s = M.new_state(); M.reset(s); dt = 1.0 / fps; z, v, vz, td, worst = h, 0.0, 0.0, None, 0.0
            for i in range(int(4.3 * fps)):
                t = i * dt; fl = t < 3.0; fall = not fl and td is None; tgt = v0 if t < 3.0 - coast else 0.0
                if fl: v += max(-4096.0 * dt, min(4096.0 * dt, tgt - v))
                if fall: vz -= 980.0 * dt; z += vz * dt
                if fall and z <= 0.0: z = vz = 0.0; td = t; fall = False
                if td is not None: v = max(0.0, v - 2000.0 * dt)
                sh = shift if fl else 0.0
                M.step(s, dict(dt=dt, vx=v, vy=0.0, vz=vz, yaw=0.0, flying=1.0 if fl else 0.0, posing=0.0, floor_gap=z - 3.56 * s.hang, knock=0.0, falling=1.0 if fall else 0.0, shift=sh, vmax=2500.0 * (1.0 + 2.0 * sh), upright=0.0), M.BEN4)
                if td is not None: worst = min(worst, flight_body_np.low(M.outputs(s))["all"])
            assert worst > -3.0, (v0, h, coast, fps, round(worst, 1))


def dive_land(vh, vd, h, fps=90):
    """Fly forward at vh and down at vd (cm/s), Fly off h cm above the floor, fall, land: the lowest and, 0.2 s after touchdown on, the highest of her lowest skin point."""
    import flight_body_np
    s = M.new_state(); M.reset(s); dt = 1.0 / fps; z, v, vz, t, off, td, lo, hi = 20000.0, 0.0, 0.0, 0.0, None, None, 0.0, 0.0
    while td is None or t - td < 1.2:
        if off is None:
            v += max(-4096.0 * dt, min(4096.0 * dt, vh - v)); vz += max(-4096.0 * dt, min(4096.0 * dt, -vd - vz))
            z = 20000.0 if t < 3.0 else (h + vd if t - dt < 3.0 else z + vz * dt)
            if t > 3.0 and z <= h: off = t
        elif td is None:
            vz -= 980.0 * dt; z += vz * dt
            if z <= 0.0: z = vz = 0.0; td = t
        else: v = max(0.0, v - 2000.0 * dt)
        fly = off is None; sh = 1.0 if fly and vh > 2500.0 else 0.0
        M.step(s, dict(dt=dt, vx=v, vy=0.0, vz=vz, yaw=0.0, flying=1.0 if fly else 0.0, posing=0.0, floor_gap=z - 3.56 * s.hang, knock=0.0, falling=0.0 if fly or td is not None else 1.0, shift=sh,
                       vmax=2500.0 * (1.0 + 2.0 * sh), upright=0.0), M.BEN4)
        if td is not None:
            y = flight_body_np.low(M.outputs(s))["all"]; lo = min(lo, y)
            if t - td > 0.2: hi = max(hi, y)
        t += dt
    return lo, hi


def test_landing_out_of_a_dive_keeps_her_knees_out_of_the_floor():
    """v0.06 in game (Ben 2026-12-13: "occasional clipping if I come down FAST and land ... our knees"): her body came down until her FEET met the floor, her shins went 13 cm through it."""
    for vh, vd, h in ((2300.0, 900.0, 20.0), (1770.0, 1770.0, 20.0), (7200.0, 2000.0, 50.0)):
        lo, hi = dive_land(vh, vd, h); assert lo > -3.0 and hi < 12.0, (vh, vd, h, round(lo, 1), round(hi, 1))


def test_legs_stay_down_flying_backwards_with_shift():
    """v0.07 in game (Ben 2026-12-13: "her legs go WAY up" backwards at high speed): the tamed swing of round 4 was for speeding up forward only. Normal speed stays as it was."""
    up = lambda r: max(PF.limb_dir(o, k)[2] for o in r for k in (2, 3))
    assert up(play(lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if t > 0.5 else 0), 6.0)) < 0.35                                          # Shift from the start
    assert up([o for o in play(lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if t > 3.0 else 0), 8.0) if o["t"] > 3.0]) < 0.35            # Shift added while flying

# ---------------------------------------------------------------- v0.09: backwards at high speed (Ben 2026-12-13)
BACK = lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if t > 1.5 else 0)
BACK0 = lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1)                       # Shift from the hover on


def arm_off(o):
    """Degrees between her upper arms and her torso (worst arm)."""
    import math
    return max(math.degrees(math.acos(max(-1.0, min(1.0, math.cos(math.radians(o["uf"][k])) * math.cos(math.radians(o["us"][k])))))) for k in (0, 1))


def test_arms_stay_at_her_body_backwards_with_shift():
    for f, t0 in ((BACK, 1.8), (BACK0, 0.8)):
        new, old = play(f, 8.0), play(f, 8.0, FastArmFwd=1.0)
        assert max(arm_off(o) for o in late(new, t0)) < 25.0, max((arm_off(o), o["t"]) for o in late(new, t0))
        assert max(arm_off(o) for o in late(old, t0)) > 55.0                                            # 1 = v0.08
        assert max(arm_off(o) for o in late(new, 5.0)) < 15.0


def test_backwards_pose_is_held_while_shift_is_held():
    r = play(BACK, 12.0); a = min(r, key=lambda o: abs(o["t"] - 2.6)); assert a["hip_pitch"] < -70.0
    for o in late(r, 3.0):
        assert abs(o["hip_pitch"] - a["hip_pitch"]) < 4.0 and abs(o["sp_pitch"] - a["sp_pitch"]) < 3.0, (o["t"], o["hip_pitch"], a["hip_pitch"])
        for k in range(4): assert abs(o["uf"][k] - a["uf"][k]) < 12.0 and abs(o["lf"][k] - a["lf"][k]) < 12.0, (o["t"], k, o["uf"][k], a["uf"][k])
    assert min(o["hip_pitch"] for o in late(play(BACK, FastHold=0.0))) > -40.0                           # 0 = v0.08: she comes up again
    e = play(lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if 1.0 < t < 4.0 else 0), 7.0)            # Shift let go: no jump, the normal pose again
    assert max(abs(y["hip_pitch"] - x["hip_pitch"]) for x, y in zip(e, e[1:]) if x["t"] > 3.5) < 3.0
    assert abs(e[-1]["hip_pitch"] - play(lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 0), 7.0)[-1]["hip_pitch"]) < 1.0


def test_forward_to_backward_with_shift_no_snap():
    r = play(lambda t: (1.0 if t < 3.5 else -1.0, 0, 0, 0.0, 1), 9.0)
    for x, y in zip(r, r[1:]):
        assert abs(y["hip_pitch"] - x["hip_pitch"]) < 5.0, x["t"]
        for k in (0, 1): assert abs(y["uf"][k] - x["uf"][k]) < 12.0, (x["t"], k)


def test_v009_leaves_everything_else_alone():
    """Normal speed (both ways) and forward with Shift, dives, strafes, the seat-first drop: the same to the digit as with the two new things off."""
    import importlib.util
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flight_model_v008.py")
    sp = importlib.util.spec_from_file_location("fm008", p); old = importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
    for n, f in (("back normal", lambda t: (-1.0 if 0.5 < t < 4 else 0.0, 0, 0, 0.0, 0)), ("fwd Shift", HOLD), ("fast dive", FASTDIVE), ("strafe Shift", lambda t: (0, 1.0 if 0.5 < t < 4 else 0.0, 0, 0.0, 1)),
                 ("drop Shift", lambda t: (0, 0, -1.0 if 0.5 < t < 4 else 0.0, 0.0, 1))):
        for x, y in zip(play(f, SideSwing=1.0, FwdLegUp=1.0, BackSwing=1.0 if n == "back normal" else 0.2), PF.play(dict(M.BEN4), f, 90, 6.0, 2500.0, model=old)):
            for k in ("hip_pitch", "sp_pitch", "uf", "us", "lf", "ls"): assert x[k] == y[k], (n, x["t"], k)


def test_landing_out_of_a_backward_shift_flight():
    """P54: a new held pose needs the landing replayed out of it."""
    import flight_body_np
    for v0, h in ((-7500.0, 20.0), (-7500.0, 35.0)):
        for fps in (30, 90):
            s = M.new_state(); M.reset(s); dt = 1.0 / fps; z, v, vz, td, worst = h, 0.0, 0.0, None, 0.0
            for i in range(int(4.3 * fps)):
                t = i * dt; fl = t < 3.0; fall = not fl and td is None
                if fl: v += max(-4096.0 * dt, min(4096.0 * dt, v0 - v))
                if fall: vz -= 980.0 * dt; z += vz * dt
                if fall and z <= 0.0: z = vz = 0.0; td = t; fall = False
                if td is not None: v = min(0.0, v + 2000.0 * dt)
                sh = 1.0 if fl else 0.0
                M.step(s, dict(dt=dt, vx=v, vy=0.0, vz=vz, yaw=0.0, flying=1.0 if fl else 0.0, posing=0.0, floor_gap=z - 3.56 * s.hang, knock=0.0, falling=1.0 if fall else 0.0, shift=sh, vmax=2500.0 * (1.0 + 2.0 * sh), upright=0.0), M.BEN4)
                if td is not None: worst = min(worst, flight_body_np.low(M.outputs(s))["all"])
            assert worst > -3.0, (v0, h, fps, round(worst, 1))


# ---------------------------------------------------------------- v0.10: the first press of S (Ben 2026-12-13: "legs and arms going so far up ... ragdoll")
def test_first_press_of_s_keeps_her_limbs_down():
    top = lambda r, ks: max(PF.limb_dir(o, k)[2] for o in r for k in ks)
    for n, f, t0 in (("S", lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 0), 0.0), ("W to S", lambda t: (1.0 if t < 2.5 else -1.0, 0, 0, 0.0, 0), 2.5), ("S taps", lambda t: (-1.0 if t > 0.5 and t % 0.8 < 0.4 else 0.0, 0, 0, 0.0, 0), 0.0),
                     ("S then Shift", lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 1 if t > 0.8 else 0), 0.0)):
        new = late(play(f), t0); assert top(new, (2, 3)) < 0.35 and top(new, (0, 1)) < 0.2, (n, top(new, (2, 3)), top(new, (0, 1)))
    s = lambda t: (-1.0 if t > 0.5 else 0.0, 0, 0, 0.0, 0); a, b = play(s), play(s, BackSwing=1.0)
    assert top(b, (2, 3)) > 0.9 and top(b, (0, 1)) > 0.5                                                  # 1 = v0.09
    for k in range(4): assert abs(a[-1]["uf"][k] - b[-1]["uf"][k]) < 1.0 and abs(a[-1]["lf"][k] - b[-1]["lf"][k]) < 1.0      # the steady pose: the same


# ---------------------------------------------------------------- v0.11: pushed back while flying sideways (Ben 2026-12-13)
def two(a, b): return lambda t: (*((0, 0, 0) if t < 0.4 else a if t < 2.2 else b)[:2], 0, 0.0, ((0, 0, 0) if t < 0.4 else a if t < 2.2 else b)[2])


def test_pushed_back_while_flying_sideways():
    """Neither a straight stop (BrakeSwing) nor backwards yet (BackSwing): her legs went 90 deg forward of her body. Now about as far as at a straight stop from W."""
    far = lambda r, ks: max(o["uf"][k] for o in r for k in ks)
    for n, f in (("W+D > S+D", two((1, 1, 0), (-1, 1, 0))), ("W+D > S", two((1, 1, 0), (-1, 0, 0))), ("W+D > D", two((1, 1, 0), (0, 1, 0))), ("W > S+D", two((1, 0, 0), (-1, 1, 0))), ("W > S+A", two((1, 0, 0), (-1, -1, 0))),
                 ("D, camera turns", lambda t: (0, 1.0 if t > 0.4 else 0.0, 0, max(0.0, t - 1.5) * 90.0, 0))):
        new, old = late(play(f, 4.6), 1.6), late(play(f, 4.6, SideSwing=1.0), 1.6)
        assert far(new, (2, 3)) < 50.0 and far(new, (0, 1)) < 45.0, (n, far(new, (2, 3)), far(new, (0, 1)))
        assert far(old, (2, 3)) > 80.0 and far(old, (0, 1)) > 55.0, n                                   # 1 = v0.10


def test_side_swing_leaves_turns_and_stops_alone():
    for n, f in (("turn", lambda t: (1.0 if t > 0.4 else 0.0, 0, 0, max(0.0, t - 1.5) * 90.0, 0)), ("stop", two((1, 0, 0), (0, 0, 0))), ("climb", lambda t: (1.0 if t > 0.4 else 0.0, 0, 1.0 if 2 < t < 4 else 0.0, 0.0, 0)),
                 ("dive Shift", lambda t: (1.0 if t > 0.4 else 0.0, 0, -1.0 if 2 < t < 4 else 0.0, 0.0, 1)), ("W+D", lambda t: ((1.0, 1.0) if t > 0.4 else (0, 0)) + (0, 0.0, 0))):
        for x, y in zip(play(f), play(f, SideSwing=1.0)):
            for k in range(4): assert abs(x["uf"][k] - y["uf"][k]) < 4.0 and abs(x["lf"][k] - y["lf"][k]) < 4.0, (n, round(x["t"], 2), k)


# ---------------------------------------------------------------- v0.12: the start forward with W (Ben 2026-12-13: "last ragdoll feel")
W = lambda t: (1.0 if t > 0.4 else 0.0, 0, 0, 0.0, 0)
shin = lambda o: max(o["hip_pitch"] - o["uf"][k] - o["lf"][k] - 90.0 for k in (2, 3))                   # lower leg above level, deg


def test_legs_stay_down_at_a_start_forward():
    for n, f, t0, top in (("W", W, 0.4, 40.0), ("S > W", two((-1, 0, 0), (1, 0, 0)), 2.2, 52.0), ("W+D", lambda t: ((1.0, 1.0) if t > 0.4 else (0, 0)) + (0, 0.0, 0), 0.4, 25.0), ("S+D > W", two((-1, 1, 0), (1, 0, 0)), 2.2, 25.0)):
        new, old = late(play(f, 4.6), t0), late(play(f, 4.6, FwdLegUp=1.0), t0)
        assert max(map(shin, new)) < top and max(map(shin, old)) > max(map(shin, new)) + 20.0, (n, max(map(shin, new)), max(map(shin, old)))


def test_forward_start_leaves_the_rest_alone():
    """Cruising, a long sharp turn, a dive, W + Shift, a stop from backwards: as with the slider at 1."""
    for n, f, t0 in (("cruise", W, 2.4), ("turn", lambda t: (1.0 if t > 0.4 else 0.0, 0, 0, max(0.0, t - 1.5) * 90.0, 0), 3.0), ("dive", lambda t: (1.0 if t > 0.4 else 0.0, 0, -1.0 if t > 2 else 0.0, 0.0, 0), 2.4),
                     ("W Shift", lambda t: (1.0 if t > 0.4 else 0.0, 0, 0, 0.0, 1), 1.0), ("S > stop", two((-1, 0, 0), (0, 0, 0)), 0.0)):
        for x, y in zip(play(f), play(f, FwdLegUp=1.0)):
            if x["t"] >= t0:
                for k in range(4): assert abs(x["uf"][k] - y["uf"][k]) < 4.0 and abs(x["lf"][k] - y["lf"][k]) < 4.0, (n, round(x["t"], 2), k, x["uf"][k], y["uf"][k], x["lf"][k], y["lf"][k])


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
