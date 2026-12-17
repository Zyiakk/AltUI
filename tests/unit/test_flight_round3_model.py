"""Round 3 (plan 2026-12-12-jodis-flight-round3.md): her hips lean, the limbs follow. Everything flies as Ben does (R26): 25 m/s, uneven
mouse steps, tapped keys. P34-P40 = what each test guards."""
import math
from flight_funcs import pytest
import flight_model as M
import flight_play as F

D = dict(M.DEFAULTS)
BEN3 = F.ben3()
SETS = {"defaults": D, "ben": BEN3, "loose100": dict(D, Looseness=100.0)}


def test_hips_lean_50_at_full_speed():
    for v in (1000.0, 2500.0, 4000.0, 7500.0):
        o = F.at(F.play(D, "FWD", vmax=v), 5.0)
        assert 48.0 <= o.get("hip_pitch", 0.0) <= 52.0, (v, o.get("hip_pitch"))
    assert abs(F.at(F.play(D, "HOVER", sec=3.0), 2.9).get("hip_pitch", 99.0)) < 0.5


def test_hips_by_direction():
    g = lambda p, t, k: F.at(F.play(D, p), t).get(k, 0.0)
    assert g("BACK", 4.5, "hip_pitch") == pytest.approx(-20.0, abs=2.0)
    assert g("STRAFE", 3.0, "hip_roll") == pytest.approx(20.0, abs=2.0) and g("STRAFE", 6.0, "hip_roll") == pytest.approx(-20.0, abs=2.0)
    assert 20.0 <= g("TURN", 5.5, "hip_roll") <= 32.0 and -32.0 <= g("TURNL", 5.5, "hip_roll") <= -20.0
    assert abs(g("RISE", 4.5, "hip_pitch")) < 2.0 and g("SINK", 4.5, "hip_pitch") == pytest.approx(10.0, abs=2.0)
    a, b = g("CLIMB", 4.5, "hip_pitch"), g("FWD", 4.5, "hip_pitch"); assert 10.0 < a < 0.6 * b, (a, b)


# slider -> (path, from, to (s), top speed, which angles may show it); changed = the biggest difference between its two ends
HIP, TOR, HEAD = ("hip_pitch", "hip_roll"), ("sp_pitch", "sp_roll"), ("head_pitch", "head_roll")
SHOWS = {
    "LeanAll": ("FWD", 4, 5, 2500, HIP), "HipFwd": ("FWD", 4, 5, 2500, HIP), "HipBack": ("BACK", 4, 5, 2500, HIP), "HipStrafe": ("STRAFE", 3, 3.4, 2500, HIP),
    "HipBank": ("TURN", 5, 6, 2500, HIP), "HipRise": ("CLIMB", 4, 5, 2500, HIP), "HipSink": ("SINK", 4, 5, 2500, HIP), "HipPush": ("FWD", 1, 2, 2500, HIP),
    "HipFull": ("FWD", 4, 5, 800, HIP), "HipBankFull": ("TURN", 5, 6, 2500, HIP), "HipTime": ("FWD", 1, 2, 2500, HIP),
    "TorsoFwd": ("FWD", 4, 5, 2500, TOR), "TorsoTurn": ("TURN", 5, 6, 2500, TOR), "HeadAhead": ("FWD", 4, 5, 2500, HEAD),
    "HipBrake": ("FWD", 6, 7.5, 2500, HIP), "HeadPath": ("CLIMB", 4, 5, 2500, HEAD),      # round 4
    "ArmBack": ("FWD", 4, 5, 2500, ("uf0", "uf1")), "ArmOut": ("FWD", 4, 5, 2500, ("us0", "us1")), "ArmBend": ("FWD", 4, 5, 2500, ("lf0", "lf1")),
    "ArmSuper": ("FWD", 4, 5, 2500, ("uf0", "uf1")), "LegBack": ("FWD", 4, 5, 2500, ("uf2", "uf3")), "LegApart": ("FWD", 4, 5, 2500, ("us2", "us3")),
    "LegBend": ("FWD", 4, 5, 2500, ("lf2", "lf3")), "LegToes": ("FWD", 4, 5, 2500, ("toe0",)), "Drift": ("BACK", 4, 5, 2500, ("uf0", "uf2")),
    "ArmSwing": ("FWD", 1, 2, 2500, ("uf0", "uf1")), "ArmDamp": ("FWD", 6.4, 7.5, 2500, ("uf0", "uf1")), "LegSwing": ("FWD", 1, 2, 2500, ("uf2", "uf3")),
    "LegDamp": ("FWD", 6.4, 7.5, 2500, ("uf2", "uf3")), "SideDiff": ("FWD", 6, 7, 2500, ("uf0", "uf1")), "Regain": ("FWD", 6.8, 8, 2500, ("uf0", "uf1", "uf2")),
    "Looseness": ("FWD", 6, 8, 2500, ("uf0", "uf1")), "ArmDrop": ("HOVER", 2, 3, 2500, ("us0", "us1")), "LegSpread": ("HOVER", 2, 3, 2500, ("us2", "us3")), "ToePoint": ("HOVER", 2, 3, 2500, ("toe0",)),
}


def _pick(o, k): return o[k[:-1]][int(k[-1])] if k[-1].isdigit() else o.get(k, 0.0)


@pytest.mark.parametrize("key", sorted(SHOWS))
@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_every_slider_moves_the_pose(key, who):
    """R27 / P34: from one end to the other in the situation its label names, the pose changes by at least 2 deg."""
    path, t0, t1, v, see = SHOWS[key]; base = dict(SETS[who])
    if key == "HipSink": base["SeatDrop"] = 0.0                                  # (round 4: the seat-first drop replaces it, its label says so)
    if key == "Regain": base["Looseness"] = max(base["Looseness"], 75.0)
    a, b = (F.play(dict(base, **{key: x}), path, 60, t1 + 0.1, v) for x in M.RANGES[key])
    d = max(abs(_pick(p, k) - _pick(q, k)) for p, q in zip(a, b) if t0 <= p["t"] <= t1 for k in see)
    assert d >= 2.0, (key, d)


def test_lean_and_limb_sliders_all_listed():
    """Every slider of the hips / torso / limbs groups has its row above."""
    try:
        import page
    except ImportError: pytest.skip("page.py (the settings page generator) comes with the Blueprint driver tasks")
    for k, *_ in page.value_rows():
        if k.startswith(("Hip", "Torso", "Head", "Arm", "Leg", "Lean")): assert k in SHOWS, k


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_arms_point_out_not_back(who):
    """P35: at full speed "out" is out to her side as seen from her torso; more out = more sideways in the world too."""
    P = dict(SETS[who], SideDiff=0.0); o = F.at(F.play(P, "FWD"), 5.0)
    for k in (0, 1): assert F.limb_dir(o, k, "torso")[1] >= 0.35, (k, F.limb_dir(o, k, "torso"))
    w = F.at(F.play(dict(P, ArmOut=70.0), "FWD"), 5.0)
    for k in (0, 1): assert F.limb_dir(w, k)[1] >= 0.85, (k, F.limb_dir(w, k))


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("path", ["TURN", "TURNL", "STRAFE", "HANDS"])
def test_no_arm_above_the_shoulder(who, path):
    """P36: the upper arm never points higher than her shoulder (0.035 = 2 deg)."""
    for o in F.play(SETS[who], path, 60, 12.0 if path == "HANDS" else 8.0):
        for k in (0, 1): assert F.limb_dir(o, k)[2] <= 0.035, (round(o["t"], 2), k, F.limb_dir(o, k))


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("v", [1000.0, 2500.0, 7500.0])
def test_upright_after_a_stop(who, v):
    """P37: 0.8 s after her speed reached 0 the hips are within 5 deg of upright, at most one swing the other way, at most 12 deg."""
    o = F.play(SETS[who], "FWD", 90, 11.0, v); stop = next(f["t"] for f in o if f["t"] > 6 and f["speed"] < 1.0)
    lean = lambda f: f.get("hip_pitch", 0.0) + f["sp_pitch"]
    assert max(abs(lean(f)) for f in o if f["t"] >= stop + 0.8) <= 5.0
    assert min(lean(f) for f in o if f["t"] > 6) >= -12.0
    sign = [1 if lean(f) > 0 else -1 for f in o if f["t"] > 6 and abs(lean(f)) > 1.0]
    assert sum(a != b for a, b in zip(sign, sign[1:])) <= 2


@pytest.mark.parametrize("who", ["defaults", "ben", "loose100"])
@pytest.mark.parametrize("v", [1000.0, 2500.0, 7500.0])
def test_no_twitch(who, v):
    """P38: W held, uneven mouse steps for 40 s - fewer than 5 fast reversals a minute on ANY joint."""
    r = F.reversals(F.play(SETS[who], "MOUSE", 90, 40.0, v), 90, 2.0)
    if who == "loose100": r = {k: x for k, x in r.items() if not k.endswith("out")}                # Looseness 100 = limbs meant to flop
    top = 10.0 if who == "loose100" else 5.0
    assert max(r.values()) < top, {k: round(x) for k, x in r.items() if x >= 5.0}


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("v", [1000.0, 2500.0])
def test_taps_move_her_once_each(who, v):
    """A tapped W really starts and stops her, so she moves - but once there and back per press (13 presses in 12 s), nothing on top."""
    o = F.play(SETS[who], "TAPS", 90, 12.0, v); press = sum(1 for a, b in zip(range(1079), range(1, 1080)) if not F.PATHS["TAPS"](a / 90)[0] and F.PATHS["TAPS"](b / 90)[0])
    r = F.reversals(o, 90)
    for j in ("hips fwd", "torso fwd", "head", "leg L fwd", "arm L fwd"): assert r[j] * 0.2 <= 2 * press + 1, (j, r[j] * 0.2, press)


def test_same_turn_same_bank():
    a, b = (F.at(F.play(D, lambda t: (1.0 if t > 0.3 else 0.0, 0, 0, 0.0 if t < 3 else (t - 3) * 60.0, 0), 90, 6.0, v), 5.9).get("hip_roll", 0.0) for v in (1000.0, 2500.0))
    assert abs(a - b) <= 3.0 and a > 8.0, (a, b)


@pytest.mark.parametrize("v", [200.0, 2500.0])
def test_boost_and_crawl_no_kick(v):
    o = F.play(D, "BOOST", 90, 9.0, v); s = [(b.get("hip_pitch", 0.0) - a.get("hip_pitch", 0.0)) * 90 for a, b in zip(o, o[1:])]
    assert max(abs(y - x) for x, y in zip(s, s[1:])) <= 30.0
    if v == 2500.0: assert all(38.0 <= f.get("hip_pitch", 0.0) <= 60.0 for f in o if 2.4 < f["t"] < 7.0)      # Shift at speed: no nod


# ---------------------------------------------------------------- Task 5: take-off, landing, short drops, floor, treading, hair
def hop(P, on, lift=None, fps=90, after=2.0, floor=True, z0=0.0, vx=0.0):
    """Fly on for `on` s from the floor, then Fly off and the game drops her (one frame later, as it does). The gap is read all the time."""
    P = dict(P) if lift is None else dict(P, LiftOnStart=lift)
    s = M.new_state(); M.reset(s); dt = 1.0 / fps; z = z0; v = 0.0; out = []
    for i in range(int((0.3 + on + after) * fps)):
        t = i * dt; fly = 0.3 <= t < 0.3 + on; air = 0.0
        if not fly and t >= 0.3 + on + dt and z > 0.0: v -= 980.0 * dt; z = max(0.0, z + v * dt); air = 1.0 if z > 0.0 else 0.0
        if fly or z <= 0.0: v = 0.0
        M.step(s, dict(dt=dt, vx=vx if fly else 0.0, vy=0.0, vz=v, yaw=0.0, flying=1.0 if fly else 0.0, posing=0.0, floor_gap=(z - 3.56 * s.hang) if floor else 1e9, knock=0.0, falling=air), P)
        o = M.outputs(s)
        if fly: z = max(0.0, z + o["lift"])
        o.update(t=t, z=z, fly=fly); out.append(o)
    return out


@pytest.mark.parametrize("on", [0.1, 0.2, 0.3, 0.5, 0.8])
@pytest.mark.parametrize("lift", [7.0, 30.0])
def test_short_hop_has_no_kick(on, lift):
    """P39 / G6: Fly off right after take-off. The hang stays until her feet touch, then everything eases out; no joint starts or stops with
    more than 170 deg/s in one frame (v0.02-like floor fold: 580), and what she wears at the end is nothing."""
    o = hop(D, on, lift); off = 0.3 + on; down = next((f["t"] for f in o if f["t"] > off + 0.02 and f["z"] <= 0.0), off)
    top = max(f["z"] for f in o)                                # (lower than 5 cm she is on the floor again within 0.1 s: nothing to hold)
    for f in o:
        if off + 0.02 < f["t"] < down - 0.02 and top > 5.0: assert f["hold"] == 1.0, f["t"]
        if f["t"] > max(down, off) + 0.15: assert f["hold"] == 0.0, f["t"]
    shown = lambda f: [f[p][k] * f["alpha"] for p in ("uf", "us", "lf") for k in range(4)] + [f["toe"][0] * f["alpha"], f["sp_pitch"] * f["alpha"]]
    v = [[(b - a) * 90 for a, b in zip(shown(p), shown(q))] for p, q in zip(o, o[1:])]
    assert max(abs(b - a) for p, q in zip(v, v[1:]) for a, b in zip(p, q)) <= 170.0
    h = [f["hang"] for f in o]; assert max(abs(b - a) for a, b in zip(h, h[1:])) <= 0.08 and h[-1] == 0.0 and o[-1]["alpha"] == 0.0


def test_long_fall_lets_go():
    s = hop(D, 0.5, z0=300.0); assert all(f["hold"] == 0.0 for f in s)


def test_hold_ends_without_a_floor():
    """Fly off 60 cm up, then she is taken somewhere without a floor: the hang lets go after half a second at the latest."""
    o = hop(D, 0.5, 30.0, after=3.0); s = M.new_state(); M.reset(s)
    for i in range(270):
        t = i / 90; M.step(s, dict(dt=1 / 90, flying=1.0 if t < 1 else 0.0, floor_gap=60.0 if t < 1.2 else 1e9, falling=1.0 if t >= 1.02 else 0.0, vz=0.0), D)
        if t > 1.6: assert s.hold == 0.0
    assert o[-1]["hold"] == 0.0


def test_landing_strength_grows_from_zero():
    def top(v):
        s = M.new_state(); M.reset(s); z = 120.0; best = 0.0
        for i in range(700):
            t = i / 90; vz = -v if t > 1.0 and z > 0 else 0.0; z = max(0.0, z + vz / 90)
            if z <= 0: vz = 0.0
            M.step(s, dict(dt=1 / 90, vz=vz, flying=1.0, floor_gap=z - 3.56 * s.hang), D); best = max(best, s.land)
        return best
    assert top(45.0) == 0.0 and top(60.0) < 0.1 and 0.2 < top(150.0) < 0.6 and top(320.0) > 0.95


def test_tilt_is_eased_on_fly_off():
    o = hop(D, 1.5, z0=500.0, vx=2500.0); tilt = [f["hip_pitch"] for f in o]; i = next(k for k, f in enumerate(o) if k and o[k - 1]["fly"] and not f["fly"])
    assert tilt[i - 1] > 45.0 and max(a - b for a, b in zip(tilt, tilt[1:])) <= 3.5 and abs(o[min(len(o) - 1, i + 40)]["hip_pitch"]) < 1.0


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_treading_bob_ends_softly(who):
    """(v0.02: up to 7.5 cm down in 0.15 s) - her height never moves faster than the bob itself + 0.15 cm a frame."""
    P = SETS[who]; t0 = P["TreadDelay"] + 6.0; top = P["TreadBob"] * 0.5 * 2 * math.pi * P["TreadRate"] / 90.0
    for push in [t0 + 0.2 * k for k in range(9)]:
        o = F.play(P, lambda t: (1.0 if t > push else 0.0, 0, 0, 0.0, 0), 90, push + 2.0); assert max(abs(f["lift"]) for f in o) <= top + 0.15
        assert abs(sum(f["lift"] for f in o)) < 0.3


def test_float_zero_is_at_once():
    o = hop(dict(D, HairIn=0.0, HairOut=0.0, ClothIn=0.6, ClothOut=0.4), 1.0)
    for f in o: assert f["hair_w"] == (1.0 if f["fly"] else 0.0), f["t"]
    on = [f for f in o if f["fly"]]; assert on[0]["cloth_w"] < 0.05 and on[-1]["cloth_w"] == 1.0


def _foot_clear(o, gap):
    """Lowest sole point of both feet above the floor (cm): her legs turned around the pelvis with the hips (2-D leg of test_flight_model,
    hip joints 7 cm to each side, 0.8 cm below the pelvis)."""
    import numpy as np
    from test_flight_model import _hang_leg
    h0, k0 = _hang_leg(); H = F.hips_m(o); low = 1e9
    for k in (2, 3):
        e = F.E.ext_rotators(o); s = "lr"[k - 2]; sx = 7.0 if k == 2 else -7.0
        T = F.E.ue_matrix(*e["thigh_" + s]); C = F.E.ue_matrix(*e["calf_" + s]) @ T; B = F.E.ue_matrix(*e["foot_" + s]) @ C
        th = np.array([0.0, math.sin(h0), -math.cos(h0)]) * M.THIGH; sh = np.array([0.0, math.sin(h0 + k0), -math.cos(h0 + k0)]) * M.SHIN
        ank = np.array([sx, 0.0, -0.8]) + T @ th + C @ sh; toe = ank + B @ np.array([0.0, M.TOE_FWD, -M.TOE_DOWN]); low = min(low, (H @ toe)[2], (H @ ank)[2] - 5.0)
    return low + M.HIP_Z + gap


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("path", ["FWD", "BACK", "STRAFE", "TURN", "HANDS"])
@pytest.mark.parametrize("v", [400.0, 2500.0])
def test_feet_stay_out_of_the_floor_while_tilted(who, path, v):
    """Skimming: flying with her standing soles on the floor (the game holds her there). And she stays tilted."""
    P = dict(SETS[who], LiftOnStart=0.0, TreadBob=0.0); s_hang = [0.0]
    for f in F.play(P, path, 60, 7.0, v, z0=0.0):
        low = -1.5 if path == "BACK" else -0.6                    # (BACK: a hard stop from 25 m/s backward while scraping the floor)
        if f["t"] > 1.0: assert _foot_clear(f, f["z"] - 3.56 * f["hang"]) >= low, (round(f["t"], 2), _foot_clear(f, f["z"] - 3.56 * f["hang"]), f["hip_pitch"], f["hip_roll"], f["lf"][2:], f["uf"][2:])
        if path == "FWD" and v > 1000 and 3.0 < f["t"] < 5.9: assert f["hip_pitch"] > 45.0


@pytest.mark.parametrize("who", ["defaults", "ben"])
@pytest.mark.parametrize("fps", [30, 90, 200])
def test_same_flight_at_any_frame_rate(who, fps):
    ref, o = F.play(SETS[who], "TURN", 60, 7.0), F.play(SETS[who], "TURN", fps, 7.0)
    for t in [0.2 * k for k in range(5, 34)]:
        a, b = F.joints(F.at(ref, t)), F.joints(F.at(o, t))
        for j in a: assert abs(a[j] - b[j]) <= 8.0, (t, j, a[j], b[j])


def test_limb_drift_by_direction():
    g = lambda p, t=4.5: F.at(F.play(D, p), t)
    b = g("BACK"); assert all(b["uf"][k] > 8.0 for k in range(4))
    r = g("STRAFE", 3.4); assert r["us"][0] > 8.0 and r["us"][2] > 8.0                 # flying right: the left arm and leg drift out to the left
    u, d = g("RISE"), g("SINK"); assert u["toe"][0] > 28.0 and d["us"][0] > 15.0 and d["lf"][2] < -8.0


def test_superman_arms():
    o = F.at(F.play(dict(D, ArmSuper=1.0), "FWD"), 5.0); d = [F.limb_dir(o, k) for k in (0, 1)]
    assert all(x[0] > 0.9 for x in d), d                                               # both arms point where she flies
    assert all(o["lf"][k] < 8.0 for k in (0, 1))
    h = F.at(F.play(dict(D, ArmSuper=1.0), "HOVER", sec=3.0), 2.9); assert max(abs(h["uf"][k]) for k in (0, 1)) < 0.5


def test_posing_keeps_hips_and_swing_no_flight_pose():
    o = F.play(D, "FWD", posing=1.0); f = F.at(o, 5.0)
    assert f["hip_pitch"] > 47.0 and max(abs(f["uf"][k]) + abs(f["us"][k] - max(0.0, f["us"][k])) for k in range(4)) < 3.0
    assert min(x["uf"][0] for x in o) < -5.0


def test_first_person_has_no_lean():
    P = D; s = M.new_state(); M.reset(s)
    for i in range(300): M.step(s, dict(dt=1 / 60, vx=2500.0, flying=1.0, upright=1.0, floor_gap=1e9), P)
    assert abs(s.hip_pitch) < 0.01 and abs(s.sp_pitch) < 0.01


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_superman_arms_never_cross_her_face(who):
    """Mesh check 2026-12-12: strafe -> backward at Looseness 100 with the Superman arms: 138 deg up and 34 deg "out" = over her head, 3 cm into her face."""
    P = dict(SETS[who], ArmSuper=1.0, Looseness=100.0)
    path = lambda t: (1.0 if t < 3.2 else -1.0 if 5.2 < t < 6.2 else 0, 1.0 if 3.2 < t < 4.2 else -1.0 if 4.2 < t < 5.2 else 0, 0, 0.0 if t < 1.5 else min(270.0, (t - 1.5) * 180.0), 0)
    o = F.play(P, path, 90, 7.5, 2500.0); high = [(f["t"], f["uf"][k], f["us"][k]) for f in o for k in (0, 1) if f["uf"][k] > 125.0]
    assert high and max(h[2] for h in high) < 25.0, max(high, key=lambda h: h[2])


@pytest.mark.parametrize("who", ["defaults", "ben"])
def test_dive_to_the_floor_no_leg_flick(who):
    """Clip 10, 2026-12-12: diving 1.5 m to the floor at 25 m/s her shins flipped straight up for 0.2 s: the look-ahead let her fall on THROUGH the floor.
    Leaned 50 deg her feet are far above it - her knees do the same as in the same flight without a floor."""
    import math
    def fly(floor):
        s = M.new_state(); M.reset(s); dt = 1 / 90.0; z = 150.0; vx = vz = 0.0; out = []
        for i in range(180):
            n = math.hypot(2500.0 - vx, -600.0 - vz); g = min(1.0, F.ACC * dt / n) if n else 0.0
            vx += (2500.0 - vx) * g; vz += (-600.0 - vz) * g
            if z <= 0.0: vz = 0.0
            z = max(0.0, z + vz * dt)
            M.step(s, dict(dt=dt, vx=vx, vy=0.0, vz=vz, yaw=0.0, flying=1.0, posing=0.0, floor_gap=z - F.SOLE_DROP * s.hang if floor else 1e9, knock=0.0, falling=0.0), SETS[who])
            o = M.outputs(s); out.append((i * dt, o["hip_pitch"], o["lf"][2], o["lf"][3]))
        return out
    worst = max((max(abs(a[k] - b[k]) for k in (2, 3)), a[0]) for a, b in zip(fly(True), fly(False)) if a[1] > 45.0)
    assert worst[0] < 4.0, worst


def test_standing_gap_is_the_measured_sole_drop():
    import json, os, re
    used = float(re.search(r"rest_gap = max\(rgap \+ ([\d.]+)", open(M.__file__, encoding="utf-8").read()).group(1))
    assert abs(used - json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flight_hang_pose.json")))["sole_drop_cm"]) < 0.05


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
