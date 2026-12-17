"""Jodi's Flight: the driver BP_AltUIFlight (gen_flight.driver()) in flight_bp_eval against the fake game (flight_fakes), plus the checks on
its generated assets. BenenG47's tests (his tests/ of v0.08) of the parts jf_flight / jf_hips / jf_hold / jf_control / jf_tap / jf_float /
jf_sleep, merged into one module in this order: test_flight_bp, test_hips_bp, test_hold, test_controls, test_camera, test_camera_bp,
test_float, test_sleep, test_tap, test_round2_bp, test_review_fixes, test_compile, test_pose (then the AltUI checks at the end). Their
assertions are his; changed are only the imports (his modules -> ours), flight_all.actor() -> gen_flight.driver(), the fixture J of
test_pose (a function: the adapter has no fixtures) and his build\\pose folder -> assets/flight.

Left out (test mod only), with the reason:
- all of his test_page.py: the AltUI page of the test mod (rows, fields, Get / On AltUI Changed, Defaults, SyncVals); AltUI's own
  Reactions-style page and manager bindings come in the next task.
- all of his test_build_tools.py: his build / pack / cook scripts (build.py, check_refs.py, cooked_check.py, tools/).
- his test_lint.py / test_engine_names.py: not left out, see test_flight_lint.py.
- test_assets.py: its loader row, Mod table, AltUI_Entries / AltUI_Fields tables, SG_JodisFlight and the debug window widget are
  gone with the test mod; the hang animation's and the order's checks are kept (test_hang_animation_carries_the_movement_curves,
  test_order_references_first) and the rest is in test_no_test_mod_parts / test_names_and_paths below.
- his tests of the panel path (the driver looked after AltUI's panel from outside: HipGuard's PanelSeen / PanelYaw, reading the manager's
  PanelOpen), gone with that path (the manager now saves `Upright Rot` when the panel opens, Task 3 step 5; their checks live in
  test_upright_rot_*): test_panel_opened_tilted_closed_after_landing, test_mouse_turn_in_the_panel_is_kept,
  test_turned_before_flying_closed_while_tilted, test_panel_closed_after_landing_with_a_turn, test_panel_opened_while_banking_closed_after_landing.
- debug / status window: test_dragged_debug_window_place_is_saved (and its fake window and world), DebugInit / DebugTick / DebugOn.
- save game: LoadSaved / SaveNow / MigrateSaved are not in the driver (no test of his called them besides the debug one above).
- FreeTop (FloatFT, FTFloated, FreeTopBack: the special case is gone from jf_float): test_freetop_floats_and_gets_its_own_gravity_back,
  test_notify_freetop_on_float_change, test_no_freetop_no_error, test_freetop_actor_missing, test_freetop_top_taken_off_midflight
  (and the helpers told / FT_ACTOR). Kept, with a plain garment (GARMENT_PATH = his FT_PATH under another name and path) because
  they also pin what any garment does: test_flutter_reaches_hair_clothes_and_freetop, test_hair_and_cloth_have_their_own_times,
  test_clothes_float_off_midflight_lets_freetop_fall, test_flying_look_off_or_yield_midflight_lets_freetop_fall (their names are his;
  the lines that set up FreeTop's actor class and FloatFT are gone).
His test_torture.py / test_torture2.py are test_flight_torture.py (ALTUI_SLOW=1)."""
import json, math, os, random, re, sys
import flight_funcs  # noqa: F401  (first: switches his model defaults to v0.03's, his conftest.py; before any model import)
from flight_funcs import pytest
import py2bp
import flight_model as M
import flight_ext as FE
import flight_bp_eval as bp_eval
import flight_fakes as fakes
import jf_common as stubs
import gen_flight

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


# ==============================================================================
# from his test_flight_bp.py: Plan Task 5 - BP_JF_Flight's core in bp_eval against the fake game: detection, the compiled model, the Ext writer, the Foot IK pause,
# ==============================================================================

import math

BP = gen_flight.driver()


def new(world=None, **vals):
    w = world or fakes.World(); vals = dict(vals); vals.setdefault("Manager", w.altui); vals.setdefault("FootDriver", w.driver)       # the manager sets both at spawn
    r = bp_eval.Run(BP, w, vals); w.altui.flight = r
    r.event("bp")                                  # BeginPlay
    return r, w


def frame(r, w):
    """One frame as Unreal runs it (round 2, the actor sleeps): her movement mode's signal, the half-second timer, the tick if it is on."""
    j = w.player if hasattr(w.player, "CharacterMovement") else None; now = (id(j), j.CharacterMovement.mode) if j is not None else None
    ai = j.Mesh.anim if j is not None else None; top = ai.active[-1] if ai is not None and ai.active else None
    if top is not None and top is not getattr(r, "seen_montage", None):
        for d, who, ev in list(r.binds):
            if w.signals and d == "OnMontageStarted" and who is ai: r.event(ev)
    r.seen_montage = top
    if now != getattr(r, "seen_mode", None):
        r.seen_mode = now
        for d, who, ev in list(r.binds):
            if w.signals and d == "MovementModeChangedDelegate" and who is j: r.event(ev)
    if j is not None and hasattr(j, "game_tick"): j.game_tick(w.dt)          # the game's own tick comes before ours (round 3)
    r.beat = getattr(r, "beat", 0.0) + w.dt
    if r.beat >= 0.5:
        r.beat -= 0.5
        if ("Beat", 0.5, True) in w.timers: r.event("evb")            # only if BeginPlay really started the timer (review 5)
    if r.me.tick_on: r.event("tk", DeltaSeconds=w.dt)


def tick(r, w, n=1, vel=None, yaw=None):
    for _ in range(n):
        if vel is not None: w.move(vel, yaw)
        w.t += w.dt; frame(r, w)


def ext_writes(r, abp):
    return [c for c in r.calls if c[0].startswith("set ") and c[1] is abp]


IN_KEYS = ("dt", "vx", "vy", "vz", "yaw", "flying", "posing", "floor_gap", "knock")


def test_parity_with_model():
    """The Blueprint runs the compiled model on the inputs it read from Jodi; the model fed the same inputs gives the same outputs,
    the inputs are hers (velocity, yaw, the sole's gap to the floor minus the hang pose's drop), and the 19 Ext rotators written are
    flight_ext's for those outputs, with AExt = the blend."""
    r, w = new(); w.player.loc = (0.0, 0.0, 150.0 + fakes.HALF_HEIGHT)
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS); hang_prev = 0.0
    for i in range(240):
        t = i / 60.0
        if i == 10: w.fly(True)
        vx = 0.0 if t < 1.0 else min(1000.0, (t - 1.0) * 2000.0) if t < 2.5 else max(0.0, 1000.0 - (t - 2.5) * 3000.0)
        yaw = 20.0 * t
        tick(r, w, vel=(vx * math.cos(math.radians(yaw)), vx * math.sin(math.radians(yaw)), 0.0), yaw=yaw)
        inp = {k: r.v["In_" + k] for k in IN_KEYS}
        assert inp["flying"] == (1.0 if i >= 10 else 0.0)
        if i < 10: continue                                               # before Fly: nothing is read or stepped (design)
        assert abs(inp["vx"] - w.player.vel[0]) < 1e-6 and abs(inp["yaw"] - yaw) < 1e-6
        exp_gap = (w.player.loc[2] - fakes.HALF_HEIGHT) - fakes.FLOOR_Z - 3.56 * hang_prev
        assert abs(inp["floor_gap"] - exp_gap) < 1e-6, (i, inp["floor_gap"], exp_gap)
        M.step(s, inp, P); o = M.outputs(s); hang_prev = o["hang"]
        for a in ("uf", "us", "lf", "ls"):
            for k in range(4): assert abs(r.v["S_o_" + a][k] - o[a][k]) < 1e-3, (i, a, k)
        abp = w.player.Mesh.pp
        if i >= 10:
            assert abs(abp.AExt - o["alpha"]) < 1e-6
            ref = FE.ext_rotators(o)
            for b in stubs.EXT_BONES:
                roll, pitch, yw = abp.ext(b)
                for got, want in ((pitch, ref[b][0]), (yw, ref[b][1]), (roll, ref[b][2])):
                    d = abs(got - want) % 360.0
                    assert min(d, 360.0 - d) < 1e-3, (i, b, got, want)


def test_ext_written_only_while_flying():
    r, w = new(); abp = w.player.Mesh.pp
    tick(r, w, 60, vel=(300.0, 0.0, 0.0))                                 # walking
    assert ext_writes(r, abp) == []
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0)
    tick(r, w, 12)                                                        # 0.2 s of a 0.4 s BlendIn
    assert 0.2 < abp.AExt < 0.8, abp.AExt
    tick(r, w, 30); assert abp.AExt > 0.99
    w.fly(False)
    tick(r, w, int((M.DEFAULTS["BlendOut"] + 0.2) * 60))
    assert abp.AExt == 0.0 and all(abp.ext(b) == (0.0, 0.0, 0.0) for b in stubs.EXT_BONES)
    n = len(ext_writes(r, abp)); tick(r, w, 30)
    assert len(ext_writes(r, abp)) == n                                   # nothing after the end


def test_death_midflight_cleans_up():
    r, w = new(); abp = w.player.Mesh.pp
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60)
    assert w.driver.owner is r.me
    w.player.Health = 0.0
    tick(r, w, int((M.DEFAULTS["BlendOut"] + 0.1) * 60))
    assert abp.AExt == 0.0 and w.driver.owner is None and ("clear",) in w.driver.log


def test_death_with_the_instance_gone_ends_at_once():
    r, w = new()
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60)
    w.player.Health = 0.0; w.player.Mesh.pp = None
    tick(r, w, 1)
    assert r.v["Active"] is False and w.driver.owner is None


def test_body_swap_midflight_recasts():
    r, w = new(); old = w.player.Mesh.pp
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60)
    new_abp = fakes.FakeABP(); w.player.Mesh.pp = new_abp
    n_old = len(ext_writes(r, old)); tick(r, w, 3)
    assert len(ext_writes(r, old)) == n_old and new_abp.AExt > 0.0
    w.player.Mesh.pp = fakes.OtherABP(); n = len(r.calls)
    tick(r, w, 3)                                                         # a non-converted body: no writes, no error
    assert r.v["FlABP"] is None
    assert not [c for c in r.calls[n:] if c[0] == "set AExt" or c[0].startswith("set Ext_") or c[0] == "accessed None"]


def test_another_writer_wins():
    r, w = new(); abp = w.player.Mesh.pp
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60)
    abp.AExt = 0.37; abp.Ext_head = (1.0, 2.0, 3.0)                        # Jodi's Scoot / Longer Grabs took the block
    tick(r, w, 30)
    assert abp.AExt == 0.37 and abp.Ext_head == (1.0, 2.0, 3.0)
    w.fly(False); tick(r, w, 60); w.fly(True); tick(r, w, 30)             # the next flight is ours again
    assert abp.AExt > 0.5 and abp.AExt != 0.37


def test_lift_on_start():
    r, w = new()                                                          # standing on the floor
    w.fly(True); tick(r, w, 60)                                           # round 2: spread over LiftTime, the whole lift arrives
    assert all(o[1] is True and o[0][2] >= 0.0 for o in w.player.offsets)
    assert sum(o[0][2] for o in w.player.offsets) == pytest.approx(M.DEFAULTS["LiftOnStart"], abs=0.01)
    n = len(w.player.offsets); tick(r, w, 60); assert len(w.player.offsets) == n
    r1, w1 = new(LiftTime=0.0); w1.fly(True); tick(r1, w1, 1)             # 0 = at once, as v0.01
    assert w1.player.offsets == [((0.0, 0.0, M.DEFAULTS["LiftOnStart"]), True)]
    r2, w2 = new(); w2.player.loc = (0.0, 0.0, 500.0)                     # high in the air: no lift
    w2.fly(True); tick(r2, w2, 30)
    assert w2.player.offsets == []


def test_footik_paused_while_flying():
    r, w = new()
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 2)
    assert ("set", True, True) in w.driver.log and w.driver.owner is r.me
    assert r.me in w.player.Mesh.prereq                                    # her mesh evaluates after our writes
    w.fly(False); tick(r, w, 60)
    assert w.driver.owner is None and w.driver.log[-1] == ("clear",)


@pytest.mark.parametrize("fps", [30, 240])
def test_parity_with_model_at_other_frame_rates(fps):
    """Night 2026-12-11 extra check: the parity above runs at 60 fps; Ben plays uncapped (t.MaxFPS 0) - the Blueprint must match the
    model at 30 and 240 fps too (the compiled sub-steps / dt cap are where a Blueprint copy could drift)."""
    r, w = new(); w.dt = 1.0 / fps; w.player.loc = (0.0, 0.0, 150.0 + fakes.HALF_HEIGHT)
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS)
    w.fly(True)
    for i in range(int(4.0 * fps)):
        t = i / float(fps)
        vx = 0.0 if t < 1.0 else min(1000.0, (t - 1.0) * 2000.0) if t < 2.5 else max(0.0, 1000.0 - (t - 2.5) * 3000.0)
        yaw = 20.0 * t
        tick(r, w, vel=(vx * math.cos(math.radians(yaw)), vx * math.sin(math.radians(yaw)), 0.0), yaw=yaw)
        inp = {k: r.v["In_" + k] for k in IN_KEYS}
        assert abs(inp["dt"] - 1.0 / fps) < 1e-9
        M.step(s, inp, P); o = M.outputs(s)
        for a in ("uf", "us", "lf", "ls"):
            for k in range(4): assert abs(r.v["S_o_" + a][k] - o[a][k]) < 1e-3, (fps, i, a, k)
        assert abs(w.player.Mesh.pp.AExt - o["alpha"]) < 1e-6


# ==============================================================================
# from his test_hips_bp.py: Round 3, plan Task 7 - hips_bp.py: her whole body leans about her pelvis (her Mesh on her capsule), and every way it must come back:
# ==============================================================================

import math

BASE = ((0.0, 0.0, fakes.MESH_Z), (0.0, 0.0, -90.0))
HEAD = (0.0, 0.0, 160.0)


def air(speed=0.0, n=90, vel=None, yaw=0.0, **vals):
    """Flying high up at `speed` cm/s (forward) for n frames."""
    r, w = new(**vals); w.player.loc = (0.0, 0.0, 1.0e6); tick(r, w, 2); w.fly(True)
    tick(r, w, n, vel=vel or (speed, 0.0, 0.0), yaw=yaw); return r, w


def close(a, b, tol=1e-3): return all(abs(x - y) <= tol for x, y in zip(a, b))
def at_base(m, base=BASE): return close(m.RelativeLocation, base[0]) and close(m.RelativeRotation, base[1])
def tilt(m):
    u = [a - b for a, b in zip(m.at(HEAD), m.at((0.0, 0.0, 0.0)))]; n = math.sqrt(sum(x * x for x in u))
    return math.degrees(math.acos(max(-1.0, min(1.0, u[2] / n))))


def set_tilt(r, pitch, roll):
    """Pin the model's lean (the springs too, so a step keeps it)."""
    r.v["S_hip_pitch"], r.v["S_hip_roll"] = pitch, roll


def hip_tick(r, w, pitch, roll, n=1):
    for _ in range(n): set_tilt(r, pitch, roll); r.function("HipTick")


# ---------------------------------------------------------------- the lean itself
def test_pelvis_stays_in_place():
    r, w = air(0.0, 30); m = w.player.Mesh; before = m.at(m.pelvis)
    for k in range(31):
        hip_tick(r, w, 50.0 * k / 30.0, 30.0 * k / 30.0)
        assert close(m.at(m.pelvis), before, 0.1), (k, m.at(m.pelvis), before)
    assert tilt(m) > 50.0


@pytest.mark.parametrize("scale", [1.0, 1.15])
def test_forward_is_forward(scale):
    r, w = new(); w.player.Mesh.RelativeScale3D = (scale,) * 3                                       # AltUI's height slider
    before = w.player.Mesh.at(w.player.Mesh.pelvis)
    w.player.loc = (0.0, 0.0, 1.0e6); tick(r, w, 2); w.fly(True); tick(r, w, 120, vel=(2500.0, 0.0, 0.0), yaw=0.0)
    m = w.player.Mesh; h, p = m.at(HEAD), m.at(m.pelvis)
    assert h[0] - p[0] > 40.0 and abs(h[1] - p[1]) < 1.0, (h, p)                                      # capsule +X = where she faces
    assert close(p, before, 0.1) and abs(tilt(m) - r.v["S_hip_pitch"]) < 0.1 and tilt(m) > 40.0


def test_turn_right_banks_right():
    r, w = air(0.0, 30); hip_tick(r, w, 0.0, 30.0); m = w.player.Mesh; h, p = m.at(HEAD), m.at(m.pelvis)
    assert h[1] - p[1] > 25.0 and abs(h[0] - p[0]) < 2.5                                              # capsule +Y = her right


def test_lean_is_movement_not_a_teleport():
    r, w = air(2500.0, 60); ws = w.player.Mesh.writes
    assert ws and not any(t for _, _, _, t in ws)


def test_no_write_while_walking_or_hovering_upright():
    r, w = new(); tick(r, w, 60, vel=(300.0, 0.0, 0.0)); w.fly(True); w.player.loc = (0.0, 0.0, 1.0e6)
    tick(r, w, 120, vel=(0.0, 0.0, 0.0))
    assert w.player.Mesh.writes == [] and at_base(w.player.Mesh)


def test_stop_comes_back_exactly_and_stops_writing():
    r, w = air(2500.0, 90); tick(r, w, 400, vel=(0.0, 0.0, 0.0)); m = w.player.Mesh
    assert at_base(m) and m.RelativeLocation == BASE[0]; n = len(m.writes); tick(r, w, 30, vel=(0.0, 0.0, 0.0)); assert len(m.writes) == n


def test_fly_off_eases_back_then_sleeps_on_the_base():
    r, w = air(2500.0, 90); m = w.player.Mesh; w.fly(False); t0 = tilt(m); tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(tilt(m) - t0) < 8.0
    tick(r, w, 300, vel=(0.0, 0.0, 0.0)); assert at_base(m) and not r.v["Active"] and not r.me.tick_on


def test_look_off_in_the_air_eases_back():
    r, w = air(2500.0, 90); m = w.player.Mesh; last = tilt(m); r.v["On"] = False
    for _ in range(200):
        tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(tilt(m) - last) < 8.0; last = tilt(m)
    assert at_base(m)


def test_unconverted_body_tilts_too():
    r, w = new(); w.player.Mesh.pp = fakes.OtherABP(); w.player.loc = (0.0, 0.0, 1.0e6); tick(r, w, 2); w.fly(True)
    tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); m = w.player.Mesh; assert tilt(m) > 40.0
    w.fly(False); last = tilt(m)
    for _ in range(300):
        tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(tilt(m) - last) < 8.0; last = tilt(m)
    assert at_base(m) and not r.v["Active"]


# ---------------------------------------------------------------- the game's height
def test_base_is_the_games_height():
    """Other shoes mid-flight: her pelvis rises / sinks by the heels' difference, smoothly, and the base afterwards is the game's."""
    r, w = air(2500.0, 120); m = w.player.Mesh; z0 = m.at(m.pelvis)[2]; w.player.game_heels(11.0); last = z0
    for _ in range(240):
        tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); z = m.at(m.pelvis)[2]; assert abs(z - last) < 1.2, (z, last); last = z
    assert abs(last - (z0 + 8.0)) < 0.2
    tick(r, w, 400, vel=(0.0, 0.0, 0.0)); assert close(m.RelativeLocation, (0.0, 0.0, 11.0 - 90.0), 0.02) and close(m.RelativeRotation, BASE[1])


def test_lean_starts_while_the_game_still_eases_her_height():
    """Other shoes while hovering, off she goes in the same moment: the lean's base is where the game is going, not where her mesh happens to be."""
    r, w = air(0.0, 120); m = w.player.Mesh; z0 = m.at(m.pelvis)[2]; w.player.game_heels(11.0); tick(r, w, 2, vel=(0.0, 0.0, 0.0))
    tick(r, w, 200, vel=(2500.0, 0.0, 0.0)); assert tilt(m) > 30.0 and abs(m.at(m.pelvis)[2] - (z0 + 8.0)) < 0.3, (m.at(m.pelvis)[2], z0)
    tick(r, w, 400, vel=(0.0, 0.0, 0.0)); assert close(m.RelativeLocation, (0.0, 0.0, 11.0 - 90.0), 0.02)


def test_height_changed_at_once():
    r, w = air(2500.0, 120); m = w.player.Mesh; z0 = m.at(m.pelvis)[2]; w.player.game_heels(0.0, animation=False)
    tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(m.at(m.pelvis)[2] - (z0 - 3.0)) < 0.3


def test_landing_while_still_tilted():
    """A fast dive into the ground: the game re-eases her height while the lean still runs out."""
    r, w = air(2500.0, 90); m = w.player.Mesh; w.player.loc = (0.0, 0.0, fakes.HALF_HEIGHT + 5.0); w.fly(False); w.player.game_heels(3.0)
    assert tilt(m) > 40.0; tick(r, w, 300, vel=(0.0, 0.0, 0.0)); assert at_base(m, (BASE[0], BASE[1])), (m.RelativeLocation, m.RelativeRotation)


def test_without_altui_it_still_leans():
    r, w = new(); r.v["Manager"] = None; w.player.loc = (0.0, 0.0, 1.0e6); tick(r, w, 2); w.fly(True); tick(r, w, 90, vel=(2500.0, 0.0, 0.0))
    assert tilt(w.player.Mesh) > 40.0 and not [c for c in r.calls if c[0] == "accessed None"]


# ---------------------------------------------------------------- first person, take-overs, ragdolls
def test_first_person_has_no_tilt():
    r, w = air(2500.0, 90); m = w.player.Mesh; setattr(w.player, "is First Person View", True); tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert at_base(m)
    tick(r, w, 60, vel=(2500.0, 0.0, 0.0)); assert at_base(m); setattr(w.player, "is First Person View", False); last = 0.0
    for _ in range(120):
        tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(tilt(m) - last) < 8.0; last = tilt(m)
    assert last > 40.0


@pytest.mark.parametrize("how", ["scoot", "grab", "vent"])
def test_takeover_is_upright_before_they_read(how):
    """Her movement mode's signal comes while they take her: she is upright when they read her body right afterwards - and stays so."""
    r, w = air(2500.0, 90); m = w.player.Mesh; assert tilt(m) > 40.0
    if how == "scoot": w.player.parent = object()
    w.player.CharacterMovement.mode = "MOVE_None"
    ev = [e for d, who, e in r.binds if d == "MovementModeChangedDelegate" and who is w.player]; assert ev
    for e in ev: r.event(e)
    assert at_base(m), "still tilted when they read her"; r.seen_mode = (id(w.player), "MOVE_None")
    n = len(m.writes); tick(r, w, 120, vel=(1500.0, 0.0, 0.0)); assert at_base(m) and len(m.writes) == n
    w.player.parent = None; w.player.CharacterMovement.mode = "MOVE_Walking"; tick(r, w, 60, vel=(300.0, 0.0, 0.0)); assert at_base(m)


def test_scoot_saved_her_leaning_body():
    """Jodi's Scoot (scooter_bp Board) saves her mesh's place BEFORE it changes her movement mode, writes it back at the get-off and for 0.5 s more. Review 2026-12-12."""
    r, w = air(2500.0, 90); j = w.player; m = j.Mesh; saved = (m.RelativeLocation, m.RelativeRotation); assert tilt(m) > 40.0
    j.parent = object(); j.CharacterMovement.mode = "MOVE_None"
    for d, who, e in list(r.binds):
        if d == "MovementModeChangedDelegate" and who is j: r.event(e)
    r.seen_mode = (id(j), "MOVE_None"); tick(r, w, 300, vel=(800.0, 0.0, 0.0)); assert at_base(m)
    j.parent = None; j.CharacterMovement.mode = "MOVE_Walking"
    for _ in range(30): m.RelativeLocation, m.RelativeRotation = saved; tick(r, w, 1, vel=(0.0, 0.0, 0.0))
    tick(r, w, 2, vel=(0.0, 0.0, 0.0)); assert at_base(m), (m.RelativeLocation, m.RelativeRotation)
    tick(r, w, 400, vel=(0.0, 0.0, 0.0)); assert at_base(m) and not r.me.tick_on


def test_a_bite_is_a_takeover():
    """A bite she survives does not change her movement mode (cpb.txt Align to Zombie): upright all the same. Longer Grabs may have saved her leaning place in the frame it
    began and writes it back at the end: put right again, and she leans again afterwards."""
    r, w = air(2500.0, 90); j = w.player; m = j.Mesh; loc = m.RelativeLocation; setattr(j, "Zombie Biting", object())
    tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert at_base(m); tick(r, w, 300, vel=(2500.0, 0.0, 0.0)); assert at_base(m)
    setattr(j, "Zombie Biting", None); m.RelativeLocation = loc; tick(r, w, 1, vel=(0.0, 0.0, 0.0)); assert close(m.at(m.pelvis), (2.0, 0.0, BASE[0][2] + 95.0), 0.1)
    tick(r, w, 120, vel=(2500.0, 0.0, 0.0)); assert tilt(m) > 40.0; w.fly(False); tick(r, w, 400, vel=(0.0, 0.0, 0.0)); assert at_base(m) and not r.me.tick_on


def test_longer_grabs_offsets_are_left_alone():
    """While she is bitten her mesh belongs to the grab."""
    r, w = air(2500.0, 90); j = w.player; m = j.Mesh; setattr(j, "Zombie Biting", object()); tick(r, w, 2, vel=(0.0, 0.0, 0.0)); m.RelativeLocation = (5.0, 6.0, -80.0)
    tick(r, w, 300, vel=(0.0, 0.0, 0.0)); assert m.RelativeLocation == (5.0, 6.0, -80.0)


def test_flight_from_a_jump_landing_while_tilted():
    """She flies with the standing capsule (round 4) and lands while she still leans. Review 2026-12-12: she floated 23 cm."""
    r, w = new(); j = w.player; m = j.Mesh; tick(r, w, 5); j.loc = (0.0, 0.0, 300.0); j.CharacterMovement.mode = "MOVE_Falling"; j.game_jump_start(); tick(r, w, 2); w.fly(True)
    tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); assert tilt(m) > 40.0 and abs(m.at(m.pelvis)[2] - (BASE[0][2] + 95.0)) < 0.3
    j.loc = j.loc[:2] + (0.0 + fakes.HALF_HEIGHT,); w.fly(False); j.CharacterMovement.mode = "MOVE_Walking"; j.game_landed(); tick(r, w, 1, vel=(0.0, 0.0, 0.0)); assert tilt(m) > 20.0
    for _ in range(200):
        tick(r, w, 1, vel=(0.0, 0.0, 0.0)); assert abs(m.at(m.pelvis)[2] + r.v["S_drop"] - (BASE[0][2] + 95.0)) < 2.5, m.at(m.pelvis)      # (round 4: S_drop = her landing)
    assert at_base(m)


def test_straightened_at_once_with_a_jumps_capsule():
    """A teleport right at the landing: the height of the write is the landing's, not the jump's."""
    r, w = new(); j = w.player; m = j.Mesh; tick(r, w, 5); j.loc = (0.0, 0.0, 300.0); j.CharacterMovement.mode = "MOVE_Falling"; j.game_jump_start(); tick(r, w, 2); w.fly(True)
    tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); j.loc = (1.0e5, 0.0, fakes.HALF_HEIGHT); w.fly(False); j.CharacterMovement.mode = "MOVE_Walking"; j.game_landed()
    tick(r, w, 1, vel=(0.0, 0.0, 0.0)); assert close(m.RelativeLocation, BASE[0], 0.05) and close(m.RelativeRotation, BASE[1]), m.RelativeLocation      # (the game still eases the last 0.01 cm)


def test_standing_up_while_she_leans():
    r, w = new(); j = w.player; m = j.Mesh; tick(r, w, 5); j.game_crouch(True); j.loc = (0.0, 0.0, 1.0e5); w.fly(True); tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); assert tilt(m) > 40.0
    j.game_crouch(False)
    for _ in range(60): tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(m.at(m.pelvis)[2] - 5.0) < 0.5, m.at(m.pelvis)


def test_teleport_is_upright():
    r, w = air(2500.0, 90); m = w.player.Mesh; x, y, z = w.player.loc; w.player.loc = (x + 50000.0, y, z); w.player.vel = (0.0, 0.0, 0.0)
    tick(r, w, 1, vel=(0.0, 0.0, 0.0)); assert at_base(m); tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); assert tilt(m) > 40.0


def test_ragdoll_is_never_written_then_put_straight():
    """Death / AltUI ragdoll: she keeps the tilt and falls from it (the fake fails on any write to a ragdoll)."""
    r, w = air(2500.0, 90); m = w.player.Mesh; rot = m.RelativeRotation
    m.simulating, m.attached = True, False; w.player.Health = 0.0; w.player.CharacterMovement.mode = "MOVE_None"
    tick(r, w, 120, vel=(0.0, 0.0, 0.0)); assert m.RelativeRotation == rot
    w.player.Health = 100.0; m.simulating = False; tick(r, w, 30); assert m.RelativeRotation == rot      # not on her capsule yet
    m.attached = True; w.player.CharacterMovement.mode = "MOVE_Walking"; tick(r, w, 1); assert at_base(m)
    tick(r, w, 200); assert at_base(m) and not r.me.tick_on


def test_death_without_a_ragdoll_is_put_straight():
    r, w = air(2500.0, 90); m = w.player.Mesh; w.player.Health = 0.0; tick(r, w, 5, vel=(0.0, 0.0, 0.0)); assert tilt(m) > 40.0   # falls from the tilt
    tick(r, w, 30, vel=(0.0, 0.0, 0.0)); assert at_base(m)


def test_yield_gives_the_body_back():
    r, w = air(2500.0, 90); m = w.player.Mesh; w.player.Mesh.pp.AExt = 0.37; tick(r, w, 1, vel=(2500.0, 0.0, 0.0))
    assert r.v["Yielded"] and at_base(m); n = len(m.writes); tick(r, w, 30, vel=(2500.0, 0.0, 0.0)); assert len(m.writes) == n


def test_chip_swap_and_new_jodi_at_full_tilt():
    r, w = air(2500.0, 90); m = w.player.Mesh; last = tilt(m); w.player.Mesh.pp = fakes.FakeABP()
    for _ in range(30): tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert abs(tilt(m) - last) < 8.0; last = tilt(m)
    old = w.player; nj = fakes.Jodi(w); nj.loc = old.loc; nj.CharacterMovement.mode = "MOVE_Flying"; w.player = nj
    tick(r, w, 1, vel=(2500.0, 0.0, 0.0)); assert at_base(old.Mesh); tick(r, w, 90, vel=(2500.0, 0.0, 0.0)); assert tilt(nj.Mesh) > 40.0
    w.fly(False); tick(r, w, 300, vel=(0.0, 0.0, 0.0)); assert at_base(nj.Mesh)


def test_new_jodi_while_the_old_one_is_a_ragdoll():
    r, w = air(2500.0, 90); old = w.player; old.Mesh.simulating, old.Mesh.attached = True, False; tick(r, w, 3, vel=(0.0, 0.0, 0.0))
    nj = fakes.Jodi(w); w.player = nj; tick(r, w, 60); assert at_base(nj.Mesh) and nj.Mesh.writes == [] and not r.me.tick_on


def test_our_tick_comes_after_hers():
    r, w = air(0.0, 5); assert [c for c in r.calls if c[0] == "AddTickPrerequisiteActor" and c[2].get("PrerequisiteActor") is w.player]


# ---------------------------------------------------------------- round 4 (plan Task 8): past 90 deg, her body down at the landing, flying out of a jump
def body(m): return [m.at(p) for p in (m.pelvis, HEAD, (0.0, 20.0, 140.0))]


def test_lean_past_90_and_back():
    r, w = air(0.0, 30); m = w.player.Mesh; before = m.at(m.pelvis); last = None
    for a in list(range(0, 136, 3)) + list(range(135, -1, -3)):
        hip_tick(r, w, float(a), 20.0 if a else 0.0); now = body(m); assert close(now[0], before, 0.1), a
        if last is not None: assert max(math.dist(x, y) for x, y in zip(now, last)) < 45.0, a          # no flip (3 deg + the bank's first 20)
        if a: assert abs(tilt(m) - math.degrees(math.acos(math.cos(math.radians(a)) * math.cos(math.radians(20.0))))) < 0.2, (a, tilt(m))
        last = now
    assert at_base(m)


def test_exactly_90():
    r, w = air(0.0, 30); m = w.player.Mesh; before = m.at(m.pelvis)
    for a in (89.9, 90.0, 90.0, 90.1): hip_tick(r, w, a, 0.0); assert close(m.at(m.pelvis), before, 0.1) and abs(tilt(m) - a) < 0.2
    hip_tick(r, w, 0.0, 0.0, 2); assert at_base(m)


def test_altui_turns_her_at_100_deg():
    """AltUI's mouse turning while she dives: she turns about her own long axis (the lean keeps pointing where she flies), as at 50 deg; kept when she is upright again."""
    for deg in (50.0, 100.0, 130.0):
        r, w = air(0.0, 30); m = w.player.Mesh; hip_tick(r, w, deg, 0.0, 3); a = m.at(HEAD)
        for k in range(10): w.altui.drag(4.0); hip_tick(r, w, deg, 0.0); assert r.v["HipYaw"] == pytest.approx(-90.0 + 4.0 * (k + 1), abs=0.01)
        assert abs(tilt(m) - deg) < 0.2 and close(m.at(HEAD), a, 3.0)
        hip_tick(r, w, 0.0, 0.0, 2); assert close(m.RelativeRotation, (0.0, 0.0, -50.0), 0.05)


def test_body_drop():
    """S_drop: her whole body lower, also without any lean; given back exactly."""
    r, w = air(0.0, 30); m = w.player.Mesh; z = m.RelativeLocation[2]
    for d in (1.0, 5.0, 14.0, -2.0): r.v["S_drop"] = d; hip_tick(r, w, 0.0, 0.0); assert m.RelativeLocation[2] == pytest.approx(z - d, abs=1e-3)
    r.v["S_drop"] = 10.0; hip_tick(r, w, 30.0, 0.0); assert m.at(m.pelvis)[2] == pytest.approx(z + 95.0 - 10.0, abs=0.1)
    r.v["S_drop"] = 0.0; hip_tick(r, w, 0.0, 0.0); assert at_base(m)


def land(h, fps=60, after=2.0, take=None):
    """A real flight's end in the fake game: hovering h cm up, AltUI's Fly off, the fall, the game's own landing."""
    r, w = new(); w.dt = 1.0 / fps; j = w.player; j.loc = (0.0, 0.0, 400.0); tick(r, w, 2); w.fly(True); tick(r, w, int(1.5 * fps), vel=(0.0, 0.0, 0.0)); j.loc = (0.0, 0.0, h + fakes.HALF_HEIGHT); tick(r, w, int(1.5 * fps), vel=(0.0, 0.0, 0.0))
    w.altui.fly_toggle(); vz = 0.0; out = []; down = None
    for i in range(int(after * fps)):
        if j.CharacterMovement.mode == "MOVE_Falling":
            vz -= 980.0 * w.dt; prev = j.loc[2]
            if prev + vz * w.dt <= fakes.HALF_HEIGHT:
                w.kick = abs(getattr(j, "Start Jump Location")[2] - prev) > 10.0                # the game's test: `Actor Location Last` = the frame before
                w.move((0.0, 0.0, vz)); j.CharacterMovement.mode = "MOVE_Walking"; j.game_landed(); vz = 0.0; down = i; j.vel = (0.0, 0.0, 0.0); w.t += w.dt; frame_(r, w); out.append(j.Mesh.RelativeLocation[2]); continue
        if take is not None and down is not None and i == down + take: j.parent = object()
        tick(r, w, 1, vel=(0.0, 0.0, vz)); out.append(j.Mesh.RelativeLocation[2])
    return r, w, out


def frame_(r, w):
    frame(r, w)


@pytest.mark.parametrize("h", [5.0, 80.0])
def test_landing_gives_her_place_back(h):
    r, w, out = land(h, after=5.0); assert (h < 20.0 or min(out) < fakes.MESH_Z - 3.0) and at_base(w.player.Mesh) and not r.v["Active"], (min(out), w.player.Mesh.RelativeLocation)


def test_takeover_during_the_landing():
    r, w, out = land(80.0, take=6); m = w.player.Mesh; assert at_base(m), m.RelativeLocation


def test_flight_out_of_a_jump():
    """The game made her capsule 60 for the jump: she flies with the standing one, her feet where her capsule ends, and lands right."""
    r, w = new(); j = w.player; m = j.Mesh; tick(r, w, 5); j.loc = (0.0, 0.0, 300.0); j.CharacterMovement.mode = "MOVE_Falling"; setattr(j, "Player Action State", "Jump"); j.game_jump_start(); tick(r, w, 2)
    w.fly(True); tick(r, w, 90, vel=(0.0, 0.0, 0.0)); assert j.CapsuleComponent.half == fakes.HALF_HEIGHT and at_base(m, (BASE[0], BASE[1])) or abs(m.RelativeLocation[2] - fakes.MESH_Z) < 0.2, m.RelativeLocation
    tick(r, w, 60, vel=(2500.0, 0.0, 0.0)); j.loc = (0.0, 0.0, fakes.HALF_HEIGHT); w.fly(False); j.CharacterMovement.mode = "MOVE_Walking"; j.game_landed(); tick(r, w, 300, vel=(0.0, 0.0, 0.0)); assert at_base(m)


def test_crouching_take_off_keeps_the_crouch_capsule():
    r, w = new(); j = w.player; j.game_crouch(True); setattr(j, "Player Action State", "Crouch"); tick(r, w, 3); w.fly(True); tick(r, w, 30, vel=(0.0, 0.0, 0.0)); assert j.CapsuleComponent.half == 60.0


@pytest.mark.parametrize("wait", [0.2, 0.5, 1.5, 4.0])
def test_second_flight_out_of_a_jump(wait):
    """Review 2026-12-13: Fly off, down, jump, Fly again while her hair still settles (Active stays on 3 s at Ben's values): the second flight gets the standing capsule too."""
    r, w = new(HairOut=3.0, ClothOut=3.0); j = w.player; m = j.Mesh; tick(r, w, 5); w.fly(True); tick(r, w, 60, vel=(0.0, 0.0, 0.0)); w.fly(False); j.game_landed(); tick(r, w, int(wait * 60), vel=(0.0, 0.0, 0.0))
    j.CharacterMovement.mode = "MOVE_Falling"; setattr(j, "Player Action State", "Jump"); j.game_jump_start(); tick(r, w, 2); assert j.CapsuleComponent.half == 60.0
    w.fly(True); j.loc = (0.0, 0.0, 400.0); tick(r, w, 150, vel=(0.0, 0.0, 0.0)); assert j.CapsuleComponent.half == fakes.HALF_HEIGHT and abs(m.RelativeLocation[2] - fakes.MESH_Z) < 0.3, m.RelativeLocation


# ==============================================================================
# from his test_hold.py: Plan Task 6 - the hang montage held while flying, AltUI poses win, the mid-air knockdown caught (bp_eval + fakes).
# ==============================================================================

HANG = "dyn:A_JF_Hang"


def hang_active(w): return any(m.name == HANG for m in w.player.Mesh.anim.active)
def plays(w): return [e for e in w.player.Mesh.anim.log if e[0] == "play" and e[1] == HANG]
def stops(w): return [e for e in w.player.Mesh.anim.log if e[0] == "stop" and e[1] == HANG]


def fly_high(r, w, n=60):
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, n)


def test_hang_montage_held_while_flying():
    r, w = new(); fly_high(r, w)
    assert hang_active(w) and len(plays(w)) == 1
    assert plays(w)[0][2] == pytest.approx(M.DEFAULTS["BlendIn"])        # the first one blends in
    tick(r, w, 120); assert hang_active(w) and len(plays(w)) == 1          # held, not replayed every tick


def test_hang_montage_stopped_on_land():
    r, w = new(); fly_high(r, w)
    w.fly(False); tick(r, w, 1)
    assert not hang_active(w) and stops(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendOut"])   # a blend-out, not a cut
    tick(r, w, 60); assert len(plays(w)) == 1


def test_game_stops_montage_replayed_without_flash():
    r, w = new(); fly_high(r, w)
    w.player.Mesh.anim.game_stop_all()                                      # damage / jump: the game's Stop All
    tick(r, w, 1)
    assert hang_active(w) and len(plays(w)) == 2 and plays(w)[-1][2] == 0.0  # same tick, no blend (no standing flash)


def test_altui_pose_wins():
    r, w = new(); fly_high(r, w)
    setattr(w.player, "Action Animation Name Next", "Pose_Sit")              # a pose clicked in AltUI
    tick(r, w, 1)
    assert not hang_active(w) and r.v["In_posing"] == 1.0
    setattr(w.player, "Action Animation Name Next", "None"); setattr(w.player, "Action Animation Name Current", "Pose_Sit")
    tick(r, w, 30); assert not hang_active(w) and r.v["In_posing"] == 1.0  # while it plays: not replayed
    setattr(w.player, "Action Animation Name Current", "None")
    tick(r, w, 1)
    assert hang_active(w) and r.v["In_posing"] == 0.0
    assert plays(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendIn"])        # after a pose: blended in


def test_custom_pose_counts_as_posing():
    r, w = new(); fly_high(r, w)
    w.player.Mesh.pp.APose = 1.0; tick(r, w, 1)
    assert r.v["In_posing"] == 1.0 and not hang_active(w)


def test_fly_start_during_pose_keeps_pose():
    r, w = new()
    setattr(w.player, "Action Animation Name Current", "Pose_Stand")
    fly_high(r, w, 30)
    assert plays(w) == [] and r.v["In_posing"] == 1.0
    assert w.player.Mesh.pp.AExt > 0.5                                     # swing + lean on top of the pose
    setattr(w.player, "Action Animation Name Current", "None"); tick(r, w, 1)
    assert hang_active(w) and plays(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendIn"])


@pytest.mark.parametrize("section,want", [("Front", 1.0), ("Back", -1.0)])
def test_knock_caught_midair(section, want):
    r, w = new(); fly_high(r, w)
    w.player.Mesh.anim.game_knockdown(section)
    knocks = []
    for _ in range(30):
        tick(r, w, 1); knocks.append(r.v["In_knock"])
    assert knocks[0] == want and all(k == 0.0 for k in knocks[1:])          # exactly one frame, with the hit's side
    assert not any(m.name == stubs.KNOCKDOWN for m in w.player.Mesh.anim.active)
    assert w.player.CharacterMovement.mode == "MOVE_Flying" and hang_active(w)


def test_knock_on_foot_untouched():
    r, w = new(); tick(r, w, 30)
    w.player.Mesh.anim.game_knockdown("Front"); tick(r, w, 10)
    assert any(m.name == stubs.KNOCKDOWN for m in w.player.Mesh.anim.active)


def test_pose_montage_never_stopped_by_us():
    """UE: Montage_IsActive / Montage_Stop with a None montage mean ANY / ALL - before our hang ever played (HangM None) a flight that
    starts during a pose must not stop the pose's montage, nor stop it on landing."""
    r, w = new(); ai = w.player.Mesh.anim
    setattr(w.player, "Action Animation Name Current", "Pose_Stand"); pose = ai.game_pose("Pose_Stand")
    fly_high(r, w, 30)
    assert pose in ai.active and not [e for e in ai.log if e[0] == "stop_all" or e[1] == "Pose_Stand"]
    w.fly(False); tick(r, w, 60)
    assert pose in ai.active and not [e for e in ai.log if e[0] == "stop_all" or e[1] == "Pose_Stand"]


def test_game_montage_at_fly_start_waits_then_hangs():
    """a game montage still playing when Fly starts (not a pose, e.g. drinking): it plays to its end (review: our replay used to cut
    it), then the hang blends in - it is never blocked for good (P9)."""
    r, w = new(); ai = w.player.Mesh.anim; drink = ai.game_pose("Female_Drink")        # an item animation, no pose name set
    fly_high(r, w, 30)
    assert drink in ai.active and not hang_active(w) and not [e for e in ai.log if e[1] == "Female_Drink"]
    ai.game_stop_all(); tick(r, w, 1)                                                  # the drink ends
    assert hang_active(w) and plays(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendIn"])


def test_item_or_attack_midflight_is_not_cut():
    """review: eating, drinking, a weapon swing while flying take the slot (the game stops our hang) - we wait for them, then blend in."""
    r, w = new(); ai = w.player.Mesh.anim; fly_high(r, w)
    swing = ai.game_pose("Female_Knife_Attack"); tick(r, w, 30)
    assert swing in ai.active and not hang_active(w) and len(plays(w)) == 1
    assert w.player.Mesh.pp.AExt > 0.5                                              # swing + lean stay on top
    ai.game_stop_all(); tick(r, w, 1)
    assert hang_active(w) and len(plays(w)) == 2 and plays(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendIn"])


def test_knock_replay_is_same_tick_without_blend():
    r, w = new(); fly_high(r, w)
    w.player.Mesh.anim.game_knockdown("Front"); tick(r, w, 1)
    assert hang_active(w) and plays(w)[-1][2] == 0.0


# second review (night 2026-12-11), finding 1: montages of the OTHER slot groups (AdditiveAnim: the game's hit flinch, Jodi's Sky
# sneezes / coughs; LeftArm: flashlight equip) never stop our DefaultSlot hang, so they must not hold it back either.
FLINCH = "Female_GetHit_S_Montage"


def sneeze(ai):
    return ai.PlaySlotAnimationAsDynamicMontage({"Asset": "/Game/Mod/JodisSky/A_Sneeze.A_Sneeze", "SlotNodeName": "AdditiveAnim",
                                                 "BlendInTime": 0.1})


def test_knock_with_a_knife_keeps_the_flinch_and_replays_same_tick():
    r, w = new(); ai = w.player.Mesh.anim; fly_high(r, w)
    fl = ai.game_pose(FLINCH, slot="AdditiveAnim"); ai.game_knockdown("Front", stop_all=False); tick(r, w, 1)
    assert fl in ai.active and hang_active(w) and plays(w)[-1][2] == 0.0          # no walk cycle in the air during the flinch (R5)


def test_sneeze_or_flashlight_at_fly_start_does_not_hold_the_hang():
    for start in (sneeze, lambda ai: ai.game_pose("Female_Flashlight_Equip_Montage", slot="LeftArm"),
                  lambda ai: ai.game_pose(FLINCH, slot="AdditiveAnim")):
        r, w = new(); ai = w.player.Mesh.anim; m = start(ai)
        fly_high(r, w, 30)
        assert hang_active(w) and m in ai.active


def test_drink_then_a_sneeze_still_waits_for_the_drink():
    r, w = new(); ai = w.player.Mesh.anim; fly_high(r, w)
    drink = ai.game_pose("Female_Drink"); tick(r, w, 5)
    sn = sneeze(ai); tick(r, w, 30)                                               # the sneeze is the newest montage now
    assert drink in ai.active and sn in ai.active and not hang_active(w)
    ai.active.remove(drink); tick(r, w, 1)                                        # the drink ends, the sneeze still plays
    assert hang_active(w) and plays(w)[-1][2] == pytest.approx(M.DEFAULTS["BlendIn"])


def test_other_group_list_is_exact_names():
    """Third review 1: substrings were wrong - Female_GetHit (no _S_Montage) is a DefaultGroup montage (walking hit, sections Front /
    Back / Left / Right) and must be WAITED for; Female_Idle_Disgust (AdditiveAnim, Jodi_StoryMode) must not hold the hang."""
    r, w = new(); ai = w.player.Mesh.anim; hit = ai.game_pose("Female_GetHit")
    fly_high(r, w, 20)
    assert hit in ai.active and not hang_active(w)                               # not cut (R19)
    ai.active.remove(hit); tick(r, w, 1); assert hang_active(w)
    r, w = new(); ai = w.player.Mesh.anim; dis = ai.game_pose("Female_Idle_Disgust", slot="AdditiveAnim")
    fly_high(r, w, 20)
    assert hang_active(w) and dis in ai.active


def test_drink_then_sneeze_before_fly_still_waits():
    """Night 2026-12-11 (closes the second review's ruled hole): a drink started on the ground, a sneeze on top, THEN Fly - the drink
    was not seen (newest = the sneeze) and the hang cut it. The montage watch now runs every tick, flying or not."""
    r, w = new(); ai = w.player.Mesh.anim
    tick(r, w, 5); drink = ai.game_pose("Female_Drink"); tick(r, w, 5)
    sn = sneeze(ai); tick(r, w, 5)
    fly_high(r, w, 20)
    assert drink in ai.active and not hang_active(w) and not [e for e in ai.log if e[0] == "cut" and e[1] == "Female_Drink"]
    ai.active.remove(drink); tick(r, w, 1)
    assert hang_active(w)


def test_drink_during_a_yield_still_waits_after_release():
    """Same hole while yielded (ReadPose does not run then): drink + sneeze during another mod's turn, it lets go -> wait for the drink."""
    r, w = new(); ai = w.player.Mesh.anim; abp = w.player.Mesh.pp
    fly_high(r, w); abp.AExt = 0.37; tick(r, w, 5)
    drink = ai.game_pose("Female_Drink"); tick(r, w, 5); sneeze(ai); tick(r, w, 5)
    abp.AExt = 0.0; tick(r, w, 20)
    assert drink in ai.active and not [e for e in ai.log if e[0] == "cut" and e[1] == "Female_Drink"]


def test_montage_watch_does_no_name_work_while_nothing_changes():
    """Fourth review 1: our hang is the newest montage on every flying tick and never becomes OtherM - the gate must also skip a
    montage it has already looked at (no GetObjectName / string compares per frame). A new game montage is still seen at once."""
    r, w = new(); ai = w.player.Mesh.anim
    fly_high(r, w, 60); n0 = len(r.calls)
    tick(r, w, 60)
    names = [c for c in r.calls[n0:] if c[0] == "GetObjectName"]
    assert len(names) == 60, len(names)          # only ReadPose's knockdown check (one per tick, in the cost line); MontageWatch: none
    drink = ai.game_pose("Female_Drink"); tick(r, w, 3)
    assert drink in ai.active and not hang_active(w)


# ==============================================================================
# from his test_controls.py: Round 2 Tasks 10 and 11: movement during poses, mouse steering, strafing, the camera arm - BP_JF_Flight in bp_eval against a fake that
# ==============================================================================

import math
import re

HIGH = (0.0, 0.0, 400.0)


def up(**vals):
    r, w = new(**vals); w.fly(True); w.player.loc = HIGH; tick(r, w, 2); return r, w


def keys(w, x, y=0.0, will=True):
    """The game: the held keys as a world direction relative to the camera's yaw (x forward, y right)."""
    a = math.radians(w.cam_yaw); c, s = math.cos(a), math.sin(a); j = w.player
    setattr(j, "Input Vector Worldspace", (x * c - y * s, x * s + y * c, 0.0)); setattr(j, "Wanna Move", bool(x or y)); setattr(j, "Will Move", bool(x or y) and will)


def pushed(w):
    """What reaches her movement component this frame: the game's Apply Move Input + everything our mod added."""
    j = w.player; iv = getattr(j, "Input Vector Worldspace"); tot = [0.0, 0.0, 0.0]
    if getattr(j, "Will Move"):
        a = min(j.Mesh.anim.fma, 0.75); f = math.radians(j.rot[2]); fwd = (math.cos(f), math.sin(f), 0.0)
        tot = [(1 - a) * i + a * q for i, q in zip(iv, fwd)]
    for d, k in j.inputs: tot = [t + k * q for t, q in zip(tot, d)]
    j.inputs.clear(); return tuple(tot)


def turn(w):
    """The game: her yaw eases to the alignment rotation at 180 deg/s (mode Focus = toward `moving focus`, level)."""
    j = w.player
    if getattr(j, "Align Rotating Mode") != "Focus": return 0.0
    q = getattr(j, "moving focus"); want = math.degrees(math.atan2(q[1] - j.loc[1], q[0] - j.loc[0]))
    d = (want - j.rot[2] + 180) % 360 - 180; st = max(-3.0, min(3.0, d)); j.rot = (0.0, 0.0, j.rot[2] + st); return st


def mode(w): return str(getattr(w.player, "Align Rotating Mode"))


# ---------------------------------------------------------------- Task 10 (P21)
def test_keys_move_her_while_she_poses():
    """The game adds no movement while a pose plays (Will Move false): our mod adds the held direction itself, once."""
    r, w = up(); setattr(w.player, "Action Animation Name Current", "Pose_A"); tick(r, w, 5); w.player.inputs.clear()
    keys(w, 1.0, will=False); tick(r, w, 1); assert pushed(w) == pytest.approx((1.0, 0.0, 0.0), abs=1e-6)
    keys(w, 0.0); tick(r, w, 1); assert pushed(w) == (0.0, 0.0, 0.0)


def test_pose_keeps_the_swing():
    r, w = up(); setattr(w.player, "Action Animation Name Current", "Pose_A"); tick(r, w, 40); best = 0.0
    for i in range(60):
        tick(r, w, 1, vel=(min(1000.0, i * 50.0), 0.0, 0.0), yaw=0.0); best = max(best, abs(r.v["S_o_uf"][0]))
    assert best > 5.0 and w.player.Mesh.pp.AExt > 0.9


def test_no_movement_added_when_nothing_is_held_or_not_flying():
    r, w = new(); keys(w, 1.0, will=False); tick(r, w, 30); assert w.player.inputs == []
    w.fly(True); w.player.loc = HIGH; keys(w, 0.0); tick(r, w, 60); assert w.player.inputs == []


# ---------------------------------------------------------------- Task 11: facing
def test_mouse_steer_faces_the_camera_even_hovering():
    r, w = up(); w.cam_yaw = 90.0
    for _ in range(45): tick(r, w, 1); turn(w)
    assert mode(w) == "Focus" and w.player.rot[2] == pytest.approx(90.0, abs=0.5)


def test_wasd_strafe_with_mouse_steer():
    r, w = up(); tick(r, w, 30); w.player.inputs.clear()
    for fma in (0.0, 0.4, 1.0):
        w.player.Mesh.anim.fma = fma
        for x, y in ((0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)):
            keys(w, x, y); tick(r, w, 1); turn(w); assert pushed(w) == pytest.approx((x, y, 0.0), abs=1e-5), (fma, x, y)
            assert w.player.rot[2] == pytest.approx(0.0, abs=1e-3)


def test_mouse_off_walks_like_game():
    r, w = up(MouseSteer=False); w.cam_yaw = 70.0; keys(w, 0.0, 1.0); tick(r, w, 30)
    assert mode(w) == "None" and w.player.inputs == [] and not [c for c in r.calls if c[0] == "set Align Rotating Mode"]


def test_facing_given_back_and_never_taken_from_the_game():
    r, w = up(); assert mode(w) == "Focus"
    w.fly(False); tick(r, w, 2); assert mode(w) == "None"                                # landing / Fly off: at once
    w.fly(True); tick(r, w, 2); setattr(w.player, "Align Rotating Mode", "Rotation")      # the game aligns her (an item, a grab)
    tick(r, w, 10); assert mode(w) == "Rotation"
    w.fly(False); tick(r, w, 5); assert mode(w) == "Rotation"                             # not ours any more
    w.fly(True); tick(r, w, 5); setattr(w.player, "Align Rotating Mode", "None"); tick(r, w, 2); assert mode(w) == "Focus"


def test_a_pose_lets_the_camera_look_around_her():
    r, w = up(); setattr(w.player, "Action Animation Name Current", "Pose_A"); tick(r, w, 3); assert mode(w) == "None"
    setattr(w.player, "Action Animation Name Current", "None"); tick(r, w, 3); assert mode(w) == "Focus"


@pytest.mark.parametrize("start", [178.0, -178.0])
def test_camera_behind_her_back_does_not_dither(start):
    """K24: the camera right in front of her face, trembling over the 180 deg line: she turns one way and arrives."""
    r, w = up(); tick(r, w, 2); st = []
    for i in range(90):
        w.cam_yaw = start + 5.0 * (1 if i % 2 else -1); tick(r, w, 1); st.append(turn(w))
    big = [x for x in st[:50]]; assert min(big) >= 0.0 or max(big) <= 0.0, big
    assert abs((w.player.rot[2] - start + 180) % 360 - 180) < 8.0


def test_mouse_switch_mid_flight_eases():
    r, w = up(MouseSteer=False); w.cam_yaw = 120.0; tick(r, w, 30); r.v["MouseSteer"] = True; y = [w.player.rot[2]]
    for _ in range(80): tick(r, w, 1); turn(w); y.append(w.player.rot[2])
    assert max(abs(b - a) for a, b in zip(y, y[1:])) <= 3.01 and y[-1] == pytest.approx(120.0, abs=0.5)
    r.v["MouseSteer"] = False; tick(r, w, 1); assert mode(w) == "None"


# ---------------------------------------------------------------- Task 11: climb with the camera
def test_climb_follow_off_by_default():
    r, w = up(); w.cam_pitch = 40.0; keys(w, 1.0); tick(r, w, 10); assert all(d[2] * k == 0.0 for d, k in w.player.inputs)


@pytest.mark.parametrize("pitch", [30.0, -30.0, 330.0])
def test_climb_follows_camera_pitch(pitch):
    r, w = up(ClimbFollow=1.0); w.cam_pitch = pitch; want = math.sin(math.radians(pitch)); w.player.inputs.clear()
    for x, y, k in ((1.0, 0.0, 1.0), (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)):
        keys(w, x, y); tick(r, w, 1); assert pushed(w)[2] == pytest.approx(want * k, abs=1e-5), (x, y)


@pytest.mark.parametrize("pitch,eff", [(-10.0, 0.0), (350.0, 0.0), (-15.0, 0.0), (-30.0, -18.0), (330.0, -18.0), (-90.0, -90.0), (0.0, 0.0), (20.0, 20.0)])
def test_looking_a_little_down_keeps_her_level(pitch, eff):
    """Ben 2026-12-13: we look a little down while flying forward; she dives only beyond CamLevel, gently from 0, and all of it straight down."""
    r, w = up(ClimbFollow=2.0, CamLevel=15.0); w.cam_pitch = pitch; w.player.inputs.clear(); keys(w, 1.0); tick(r, w, 1)
    assert pushed(w)[2] == pytest.approx(2.0 * math.sin(math.radians(eff)), abs=1e-4)


# ---------------------------------------------------------------- Task 11: the camera arm
def arm(w): a = w.player.SpringArm; return (a.bEnableCameraLag, a.CameraLagSpeed, a.CameraLagMaxDistance)


def cam(r, w, n=1, target=None):
    """n frames with the game's own Update Camera Transform (arm length eased to the game's target, speed 4)."""
    for _ in range(n):
        a = w.player.SpringArm; a.TargetArmLength += (a.target - a.TargetArmLength) * min(4.0 * w.dt, 1.0); tick(r, w, 1)


@pytest.mark.parametrize("how", ["land", "gone", "other writer", "died"])
def test_camera_saved_and_restored_exactly(how):
    r, w = new(); j = w.player; j.SpringArm.CameraLagSpeed = 13.5; j.SpringArm.CameraLagMaxDistance = 7.0; was = arm(w)
    w.fly(True); j.loc = HIGH; tick(r, w, 30)
    assert arm(w) == (False, 13.5, 7.0)                                                 # round 4: her lag off, the trail is ours (test_camera_bp)
    if how == "land": w.fly(False)
    if how == "gone": w.player = None
    if how == "other writer": j.Mesh.pp.AExt = 0.37
    if how == "died": j.Health = 0.0
    tick(r, w, 2); a = j.SpringArm; assert (a.bEnableCameraLag, a.CameraLagSpeed, a.CameraLagMaxDistance) == was
    assert str(getattr(j, "Align Rotating Mode")) == "None"


def test_camera_glued_at_the_sliders_end_and_back():
    top = M.RANGES["CamFollow"][1]; r, w = up(CamFollow=top); w.player.vel = (900.0, 0.0, 0.0); tick(r, w, 120); assert w.player.SpringArm.TargetOffset == (0.0, 0.0, 0.0)
    r.v["CamFollow"] = 20.0; tick(r, w, 60); assert w.player.SpringArm.TargetOffset[0] < -20.0
    r.v["CamFollow"] = top; tick(r, w, 120); assert w.player.SpringArm.TargetOffset == (0.0, 0.0, 0.0); w.fly(False); tick(r, w, 2); assert arm(w) == (True, 15.0, 0.0)


def test_camera_leaves_the_games_teleport_pause_alone():
    """The game switches the lag off for 2 s after a teleport and on again itself: we only ever undo our own switch."""
    r, w = new(); w.player.SpringArm.bEnableCameraLag = False; w.fly(True); w.player.loc = HIGH; tick(r, w, 5)
    assert arm(w)[0] is False; w.player.SpringArm.bEnableCameraLag = True; tick(r, w, 5); w.fly(False); tick(r, w, 2); assert arm(w)[0] is True


def test_camera_distance():
    r, w = up(CamDist=1.5); cam(r, w, 120); a = w.player.SpringArm; assert a.TargetArmLength == pytest.approx(1.5 * a.target, rel=0.01)
    a.target = 100.0; seen = []                                                          # the game zooms in (aiming): ours follows, no jump
    for _ in range(120): cam(r, w, 1); seen.append(a.TargetArmLength)
    assert seen[-1] == pytest.approx(150.0, rel=0.01) and max(abs(y - x) for x, y in zip(seen, seen[1:])) < 20.0
    w.fly(False); cam(r, w, 120); assert a.TargetArmLength == pytest.approx(100.0, rel=0.01)


def test_camera_distance_one_writes_nothing():
    r, w = up(); cam(r, w, 60); assert not [c for c in r.calls if c[0] == "set TargetArmLength"]


def test_camera_distance_never_runs_away():
    """If the game stops easing the length (a menu, a cutscene) our factor must not multiply itself."""
    r, w = up(CamDist=2.0); cam(r, w, 60); x = w.player.SpringArm.TargetArmLength; tick(r, w, 300)
    assert w.player.SpringArm.TargetArmLength == pytest.approx(x, rel=0.35) and w.player.SpringArm.TargetArmLength <= 2.0 * w.player.SpringArm.target * 1.02


@pytest.mark.parametrize("how", ["TrueFPS", "game"])
def test_camera_only_third_person(how):
    r, w = new(CamDist=1.5)
    if how == "TrueFPS": w.player.SpringArm.TargetArmLength = 0.0; w.player.SpringArm.bEnableCameraLag = False
    else: setattr(w.player, "is First Person View", True)
    was = arm(w); n = w.player.SpringArm.TargetArmLength; w.fly(True); w.player.loc = HIGH; tick(r, w, 60)
    assert arm(w) == was and w.player.SpringArm.TargetArmLength == n


def test_no_camera_arm_no_error():
    r, w = new(); w.player.SpringArm = None; w.fly(True); w.player.loc = HIGH; tick(r, w, 30); w.fly(False); tick(r, w, 60)
    assert not [c for c in r.calls if c[0] == "accessed None"]


# ---------------------------------------------------------------- the independent review (2026-12-12 06:20)
def test_camera_not_captured_from_scooter():
    """Review 1: Jodi's Scoot attaches her, then sets movement mode None, then reads her camera as "her own": in that very signal our values
    must already be gone."""
    r, w = up(); tick(r, w, 30); assert arm(w) != (True, 15.0, 0.0)
    w.player.parent = object(); w.player.CharacterMovement.mode = "MOVE_None"
    for d, who, ev in list(r.binds):
        if d == "MovementModeChangedDelegate": r.event(ev)
    assert arm(w) == (True, 15.0, 0.0) and mode(w) == "None"
    tick(r, w, 60); assert arm(w) == (True, 15.0, 0.0)


def test_mode_signal_while_still_flying_changes_nothing():
    r, w = up(); tick(r, w, 30); a = arm(w)
    for d, who, ev in list(r.binds):
        if d == "MovementModeChangedDelegate": r.event(ev)
    assert arm(w) == a and mode(w) == "Focus" and r.v["CtrlOn"]


def test_the_games_own_focus_is_left_alone():
    """Review 3: a critical hit / climb uses the same mode with its own point - ours stops at once and gives nothing back."""
    r, w = up(); tick(r, w, 5); setattr(w.player, "moving focus", (5000.0, 7000.0, 0.0)); tick(r, w, 3)
    assert getattr(w.player, "moving focus") == (5000.0, 7000.0, 0.0) and mode(w) == "Focus"
    w.fly(False); tick(r, w, 5); assert mode(w) == "Focus"
    w.fly(True); w.player.loc = HIGH; tick(r, w, 5)                                            # the game finished: ours again
    setattr(w.player, "Align Rotating Mode", "None"); tick(r, w, 3); assert mode(w) == "Focus" and getattr(w.player, "moving focus") != (5000.0, 7000.0, 0.0)


def test_the_games_focus_taken_in_the_last_frame_is_not_cleared():
    r, w = up(); tick(r, w, 5); setattr(w.player, "moving focus", (5000.0, 7000.0, 0.0)); w.fly(False); tick(r, w, 3); assert mode(w) == "Focus"


def test_keys_do_not_fight_the_games_own_animations():
    """Review 4: only AltUI poses get the key direction; a drink / vent / ladder montage of the game keeps its lock on her movement."""
    r, w = up(); w.player.Mesh.anim.game_pose("Female_Drink_Can"); tick(r, w, 5); assert r.v["In_posing"] == 1.0; w.player.inputs.clear()
    keys(w, 1.0, will=False); tick(r, w, 5); assert w.player.inputs == []


def test_only_the_game_turns_her():
    """Review 5 / Focus 1: our graphs never write a rotation - not hers, not the camera's; the focus point stays on a 10 m circle."""
    bad = re.compile("SetActorRotation|SetControlRotation|SetWorldRotation|SetActorTransform|TeleportTo|AddController|SetActorLocationAndRotation")
    bp = gen_flight.driver()
    for f in bp["functions"] + [{"name": "EventGraph", "graph": bp["event_graph"]}]:
        g = f["graph"]
        for n in (g["nodes"] if isinstance(g, dict) else g.nodes): assert not bad.search(str(n.get("function"))), (f["name"], n.get("function"))
    r, w = up(MouseSteer=False); w.cam_yaw = 120.0; tick(r, w, 5); r.v["MouseSteer"] = True
    for _ in range(50):
        tick(r, w, 1); turn(w); q = getattr(w.player, "moving focus"); assert math.hypot(q[0] - w.player.loc[0], q[1] - w.player.loc[1]) == pytest.approx(1000.0, abs=0.01)


# ==============================================================================
# from his test_camera.py: Round 4, Task 2 (P41): the camera's trail is ours, exact for any frame time. Unreal's own lag (unreal_lag, from SpringArmComponent.cpp) jumps with une
# ==============================================================================

import math, random


def unreal_lag(prev, org, dt, sp, mx=0.0):
    step = 1.0 / 60.0
    if dt > step:
        st = (org - prev) / dt; L = prev; rem = dt
        while rem > 1e-4:
            a = min(step, rem); L += st * a; rem -= a; prev = prev + (L - prev) * min(1.0, a * sp)
        des = prev
    else: des = prev + (org - prev) * min(1.0, dt * sp)
    if mx > 0 and abs(des - org) > mx: des = org + (-mx if des < org else mx)
    return des


def frames(fps, jit, n, seed=3):
    r = random.Random(seed); return [1.0 / fps * (1.0 + r.uniform(-jit, jit)) for _ in range(n)]


def trail(v, follow, fps=60, jit=0.25, n=900, mx=150.0, vy=0.0):
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS, CamFollow=float(follow), CamMaxBehind=float(mx)); out = []
    for dt in frames(fps, jit, n):
        M.cam_step(s, dict(dt=dt, vx=v, vy=vy, vz=0.0), P); out.append((s.cmx, s.cmy, s.cmz))
    return out


@pytest.mark.parametrize("fps", [30, 60, 90, 144])
@pytest.mark.parametrize("follow", [1, 5, 15, 25, 30, 45, 59])
@pytest.mark.parametrize("v", [200.0, 2500.0, 7500.0])
def test_no_jump_against_the_camera(v, follow, fps):
    o = trail(v, follow, fps, n=fps * 12)[fps * 8:]
    assert max(abs(b[0] - a[0]) for a, b in zip(o, o[1:])) < 0.1


def test_unreals_own_lag_does_jump():
    """The same question to Unreal's lag: 30 at Shift speed fails, 25 does not (what Ben saw)."""
    def worst(sp):
        x = c = 0.0; g = []
        for dt in frames(60, 0.15, 900): x += 7500.0 * dt; c = unreal_lag(c, x, dt, sp, 150.0); g.append(x - c)
        return max(abs(b - a) for a, b in zip(g[300:], g[301:]))
    assert worst(30.0) > 2.0 and worst(25.0) < 0.1


@pytest.mark.parametrize("follow", [5, 15, 25, 30, 45, 55])
def test_distance_as_today(follow):
    """At an even 60 fps the trail is as long as Unreal's at the same slider."""
    x = c = 0.0
    for _ in range(1200): x += 2500.0 / 60.0; c = unreal_lag(c, x, 1.0 / 60.0, follow)
    o = trail(2500.0, follow, 60, 0.0, 1200, mx=0.0)
    assert abs(-o[-1][0] - (x - c)) < 1.0


def test_glued_is_zero():
    assert trail(7500.0, 60)[-1] == (0.0, 0.0, 0.0)


def test_max_distance():
    o = trail(7500.0, 5, vy=7500.0)[-1]; assert abs(math.hypot(*o) - 150.0) < 0.01
    assert math.hypot(*trail(7500.0, 5, mx=0.0)[-1]) > 1000.0          # 0 = no limit


def test_starts_where_the_games_own_lag_is():
    """Running at 3.8 m/s with the game's lag 15: ours starts on the same trail (no step at take-off); lag switched off by the game = 60 = none."""
    x = c = 0.0
    for _ in range(600): x += 380.0 / 60.0; c = unreal_lag(c, x, 1 / 60, 15.0)
    s = M.new_state(); M.reset(s); s.cgl = 15.0; s.cgm = 0.0; M.cam_reset(s, dict(vx=380.0, vy=0.0, vz=0.0)); assert abs(-s.cmx - (x - c)) < 0.2
    s.cgm = 7.0; M.cam_reset(s, dict(vx=380.0, vy=0.0, vz=0.0)); assert abs(s.cmx + 7.0) < 1e-6
    s.cgl = 60.0; M.cam_reset(s, dict(vx=380.0, vy=0.0, vz=0.0)); assert abs(s.cmx) < 0.01


def test_the_bob_is_followed_softly():
    """Treading air moves her without a velocity (lift): the camera does not bob 1:1 at a low follow."""
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS, CamFollow=2.0); z = 0.0; cam = []
    for i in range(600):
        s.lift = 10.0 * (math.sin((i + 1) / 60 * 1.6) - math.sin(i / 60 * 1.6)); z += s.lift; M.cam_step(s, dict(dt=1 / 60, vx=0.0, vy=0.0, vz=0.0), P); cam.append(z + s.cmz)
    assert 5.0 < max(cam[200:]) - min(cam[200:]) < 18.0


def test_turning_stays_smooth():
    """A 90 deg/s turn at 25 m/s, uneven frames: the trail turns with it, no jump (second difference small)."""
    s = M.new_state(); M.reset(s); P = dict(M.DEFAULTS, CamFollow=30.0); t = 0.0; o = []
    for dt in frames(60, 0.25, 600):
        t += dt; a = math.radians(90.0 * t); 
        M.cam_step(s, dict(dt=dt, vx=2500.0 * math.cos(a), vy=2500.0 * math.sin(a), vz=0.0), P); o.append((s.cmx, s.cmy, dt))
    sp = [math.hypot(b[0] - a[0], b[1] - a[1]) / b[2] for a, b in zip(o[200:], o[201:])]
    assert max(sp) / min(sp) < 1.6                                        # the same turning speed on every frame


# ==============================================================================
# from his test_camera_bp.py: Round 4 Task 2 (P41), the Blueprint side: her camera arm really driven as SpringArmComponent.cpp does it (fakes.SpringArm.engine_tick).
# ==============================================================================

import math

HIGH = (0.0, 0.0, 400.0)


def run(r, w, n, vel, dts=None, speed=1.0):
    """n frames at this velocity: -> the camera anchor relative to her, and its world steps per second."""
    out = []
    for i in range(n):
        w.dt = dts[i % len(dts)] if dts else 1.0 / 60.0; w.move(vel); tick(r, w, 1); j = w.player
        out.append(tuple(a - b for a, b in zip(j.SpringArm.engine_tick(w.dt), j.SpringArm.K2_GetComponentLocation({}))))
    return out


def tick0(r, w, n, vel): return run(r, w, n, vel)
def steps(o): return [math.dist(a, b) for a, b in zip(o, o[1:])]


def test_no_stutter_while_flying():
    """The whole chain at Shift speed with uneven frames: her distance to the camera does not move (v0.03: 2-4 cm a frame)."""
    r, w = new(CamFollow=45.0); w.fly(True); w.player.loc = HIGH
    o = run(r, w, 400, (7500.0, 0.0, 0.0), dts=[1 / 60, 1 / 52, 1 / 71, 1 / 60, 1 / 45, 1 / 75]); assert max(steps(o[200:])) < 0.1 and o[-1][0] < -30.0


def test_start_without_a_jump():
    r, w = new(CamFollow=45.0); w.player.loc = HIGH; a = run(r, w, 120, (300.0, 0.0, 0.0)); w.fly(True); b = run(r, w, 60, (300.0, 0.0, 0.0))
    assert a[-1][0] < -5.0 and max(steps(a[-1:] + b)) < 4.0                                  # the same trail in the first frame, then to ours at its own speed
    r, w = new(CamFollow=15.0); w.player.loc = HIGH; a = run(r, w, 120, (300.0, 0.0, 0.0)); w.fly(True); b = run(r, w, 60, (300.0, 0.0, 0.0)); assert max(steps(a[-1:] + b)) < 0.1


def test_end_without_a_jump():
    r, w = new(CamFollow=15.0); w.fly(True); w.player.loc = HIGH; a = run(r, w, 120, (900.0, 0.0, 0.0)); w.fly(False); b = run(r, w, 60, (900.0, 0.0, 0.0))
    assert a[-1][0] < -30.0 and max(steps(a[-1:] + b)) < 0.5


@pytest.mark.parametrize("lag", [True, False])
def test_everything_is_given_back(lag):
    r, w = new(); s = w.player.SpringArm; s.bEnableCameraLag = lag; s.CameraLagSpeed = 13.5; s.CameraLagMaxDistance = 7.0; s.TargetOffset = (1.0, 2.0, 3.0)
    w.fly(True); w.player.loc = HIGH; run(r, w, 60, (900.0, 0.0, 0.0)); assert s.bEnableCameraLag is False and s.TargetOffset[0] < 0.0
    w.fly(False); tick(r, w, 2); assert (s.bEnableCameraLag, s.CameraLagSpeed, s.CameraLagMaxDistance, s.TargetOffset) == (lag, 13.5, 7.0, (1.0, 2.0, 3.0))


def test_the_games_pause_ends_mid_flight():
    """A teleport: the game switches its lag off, 2 s later on again - we switch it off again, and give it back ON at the end."""
    r, w = new(); s = w.player.SpringArm; w.fly(True); w.player.loc = HIGH; s.bEnableCameraLag = False; run(r, w, 30, (900.0, 0.0, 0.0)); s.bEnableCameraLag = True
    run(r, w, 2, (900.0, 0.0, 0.0)); assert s.bEnableCameraLag is False; w.fly(False); tick(r, w, 2); assert s.bEnableCameraLag is True


def test_first_person_gives_it_back():
    r, w = new(); s = w.player.SpringArm; w.fly(True); w.player.loc = HIGH; run(r, w, 60, (900.0, 0.0, 0.0)); setattr(w.player, "is First Person View", True)
    tick(r, w, 2); assert s.bEnableCameraLag is True and s.TargetOffset == (0.0, 0.0, 0.0)
    setattr(w.player, "is First Person View", False); run(r, w, 2, (900.0, 0.0, 0.0)); assert s.bEnableCameraLag is False


def test_wall_between_her_and_the_trail():
    """She flies away from a wall 40 cm behind her: the anchor stays 13 cm in front of it, never in or behind it."""
    r, w = new(CamFollow=10.0); w.fly(True); w.player.loc = HIGH; run(r, w, 120, (1500.0, 0.0, 0.0)); x = w.player.loc[0]; w.wall_x = x - 40.0
    w.player.vel = (1500.0, 0.0, 0.0); tick(r, w, 1); o = w.player.SpringArm.TargetOffset; assert o[0] == pytest.approx(-27.0, abs=0.5)
    w.wall_x = x - 5.0; tick(r, w, 1); assert abs(w.player.SpringArm.TargetOffset[0]) < 0.01                        # a wall at her back: no trail
    w.wall_x = None; tick(r, w, 1); assert w.player.SpringArm.TargetOffset[0] < -80.0


def test_no_trace_while_she_hovers():
    r, w = new(); w.fly(True); w.player.loc = HIGH; tick(r, w, 120); r.calls.clear(); tick(r, w, 60)
    assert len([c for c in r.calls if c[0] == "LineTraceSingle"]) == 60                      # the floor's only


def test_trail_keeps_the_arms_ball_out_of_a_wall_at_a_shallow_angle():
    """Review 2026-12-13: she flies along a wall 35 cm beside her, a little away from it: the trail's end stays 12 cm clear of it (the arm's own ball is 10), else the arm's length is 0."""
    r, w = new(CamFollow=10.0); w.fly(True); w.player.loc = HIGH; v = (400.0, 1450.0, 0.0); run(r, w, 120, v)
    w.wall_x = w.player.loc[0] - 35.0
    for _ in range(20):
        w.wall_x = w.player.loc[0] + v[0] * w.dt - 35.0; run(r, w, 1, v); x = w.player.SpringArm.TargetOffset[0]; assert x <= 0.0 and 35.0 + x >= 12.0, x


# ==============================================================================
# from his test_float.py: Plan Task 7 - hair and clothes float while flying (cloth gravity override), FreeTop's garments their own way, everything given back
# ==============================================================================

import re

GARMENT_PATH = "/Game/Mod/CA/SK_Top"            # his FT_PATH (FreeTop's top): a plain garment here, FreeTop has no special case in AltUI


def item(w, name, cls_name, path, cloth=True):
    c = fakes.SkmComp(name, cls_name, path, cloth); w.player.extra.append(c); return c


def fly_high(r, w, n=60):
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, n)


def test_hair_floats_only_while_flying():
    r, w = new(); hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun")
    tick(r, w, 60); assert hair.inter.log == []
    fly_high(r, w, 45)
    assert hair.inter.enabled == (0.0, 0.0, -980.0 * M.DEFAULTS["HairGravity"] / 100.0)
    w.fly(False); tick(r, w, 60)
    assert hair.inter.enabled is None and hair.inter.log[-1] == ("disable",)
    assert [e for e in hair.inter.log if e == ("disable",)] == [("disable",)]


@pytest.mark.parametrize("on", [False, True])
def test_clothes_only_when_ticked(on):
    r, w = new(ClothFloat=on); skirt = item(w, "Skirt", "SkeletalMeshComponent", "/Game/Mod/CA/SK_Skirt")
    fly_high(r, w, 45)                                                    # round 2: eased in over FloatIn (0.6 s)
    if on: assert skirt.inter.enabled == (0.0, 0.0, -980.0 * M.DEFAULTS["ClothGravity"] / 100.0)
    else: assert skirt.inter.log == []


def test_hair_float_off_leaves_hair_alone():
    r, w = new(HairFloat=False); hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_Long")
    fly_high(r, w, 30); assert hair.inter.log == []





def test_landing_restores_every_mesh():
    r, w = new(ClothFloat=True)
    a = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A"); b = item(w, "Skirt", "SkeletalMeshComponent", "/Game/Mod/CA/SK_Skirt")
    c = item(w, "Shoes", "SkeletalMeshComponent", "/Game/Mod/CA/SK_Shoes", cloth=False)
    fly_high(r, w, 30); w.fly(False); tick(r, w, 60)
    for x in (a, b): assert x.inter.log.count(("disable",)) == 1 and x.inter.enabled is None
    assert c.inter is None


def test_outfit_change_midflight_rescans():
    r, w = new(); old = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A")
    fly_high(r, w, 30)
    w.player.extra.remove(old); old.destroyed = True                          # the game destroys a removed hairstyle's component
    new_hair = item(w, "Hair2", "SKM_Hair_C", "/Game/Mod/Hairs/SK_B")
    n_old = len([e for e in old.inter.log if e[0] == "enable"])
    tick(r, w, 90)                                                           # the list is read again once a second
    assert new_hair.inter.enabled is not None
    assert len([e for e in old.inter.log if e[0] == "enable"]) == n_old    # never floated again
    assert old.inter.log.count(("disable",)) == 0                             # destroyed: nothing called on it
    w.fly(False); tick(r, w, 60)
    assert new_hair.inter.enabled is None


def test_no_other_cloth_calls():
    """FLIGHT_RULES R7: never MaxDistanceScale, wind or ClothBlendWeight (Jodi's Sky / AltUI own them)."""
    bad = {"SetClothMaxDistanceScale", "SetWindDirection", "SetStrength", "SetSpeed", "SetClothBlendWeight", "SetClothingSimulationFactory"}
    bp = gen_flight.driver(); found = []
    for f in bp["functions"] + [{"name": "EventGraph", "graph": bp["event_graph"]}]:
        g = f["graph"]; nodes = g["nodes"] if isinstance(g, dict) else g.nodes
        for n in nodes:
            if n.get("function") in bad: found.append((f["name"], n.get("function")))
    assert found == []
    used = {n.get("function") for f in bp["functions"] for n in (f["graph"]["nodes"] if isinstance(f["graph"], dict) else f["graph"].nodes) if "loth" in str(n.get("cls", "")) + str(n.get("function"))}
    assert all(("GravityOverride" in str(u)) or str(u) in ("None", "GetClothingSimulationInteractor") or not re.search("Cloth|Wind|Damping|MaxDistance", str(u)) for u in used), used      # (review 5: a whitelist)
















# ==============================================================================
# from his test_sleep.py: Round 2 Task 12 (P1): the actor's tick is off while she does not fly; it wakes on her movement mode, with a check twice a second behind it.
# ==============================================================================

def walk(r, w, sec, count=False):
    """`sec` seconds on her feet: frames only tick the actor if its tick is on (as Unreal). -> Blueprint frames executed by ticks"""
    n = 0
    for _ in range(int(sec * 60)): n += r.me.tick_on; tick(r, w, 1, vel=(300.0, 0.0, 0.0), yaw=0.0)
    return n


def test_no_tick_while_not_flying():
    r, w = new(); assert r.me.tick_on is False
    assert walk(r, w, 60.0) == 0
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60); assert r.me.tick_on is True
    w.fly(False); tick(r, w, 240); assert r.me.tick_on is False and walk(r, w, 10.0) == 0


def test_wakes_on_movement_mode_flying():
    r, w = new(); walk(r, w, 1.0); w.fly(True); tick(r, w, 1); assert r.me.tick_on and r.v["Active"] is True


def test_wakes_by_the_check_when_the_signal_was_missed():
    r, w = new(); w.signals = False; w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 31); assert r.v["Active"] is True


def test_rebinds_after_respawn():
    r, w = new(); old = w.player; w.player = fakes.Jodi(w); tick(r, w, 31); assert [b[1] for b in r.binds if b[0] == "MovementModeChangedDelegate"] == [old, w.player]
    walk(r, w, 2.0); assert len(r.binds) == 4                                                # once per Jodi
    w.fly(True); tick(r, w, 1); assert r.v["Active"] is True and r.v["FlJodi"] is w.player


def test_respawn_in_flight_then_next_flight_wakes():
    r, w = new(); w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60); w.player = fakes.Jodi(w)
    tick(r, w, 90); assert r.me.tick_on is False and w.player.Mesh.pp.AExt == 0.0
    w.fly(True); tick(r, w, 1); assert r.v["Active"] is True


def test_no_jodi_sleeps_and_finds_her_later():
    r, w = new(); j = w.player; w.player = None; tick(r, w, 60); assert r.me.tick_on is False
    w.player = j; tick(r, w, 31); w.fly(True); tick(r, w, 1); assert r.v["Active"] is True


def test_montage_watch_while_asleep():
    """K15: a drink started on the ground, a sneeze on top, then Fly: the hang waits for the drink although the tick was off."""
    r, w = new(); ai = w.player.Mesh.anim; d = ai.game_pose("Female_Drink"); tick(r, w, 40); ai.game_pose("Female_Idle_Disgust", slot="LeftArm"); tick(r, w, 40)
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 10); assert d in ai.active and r.v["In_posing"] == 1.0


def test_new_anim_instance_is_watched_too():
    """AltUI's walk styles give her a new anim instance."""
    r, w = new(); w.player.Mesh.anim = fakes.AnimInst(); tick(r, w, 31); ai = w.player.Mesh.anim; d = ai.game_pose("Female_Drink"); tick(r, w, 2)
    ai.game_pose("Female_Idle_Disgust", slot="LeftArm"); tick(r, w, 2); assert r.v["OtherM"] is d


def test_look_switched_on_mid_flight_wakes():
    r, w = new(On=False); w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 40); assert r.me.tick_on is False
    r.v["On"] = True; tick(r, w, 31); assert r.v["Active"] is True


# ==============================================================================
# from his test_tap.py: Round 4, plan Task 9 - tap_bp.py: double-tap Space starts and stops flying (P44), and the quiet landing (P42).
# ==============================================================================

def start(**vals):
    """Double tap switched on (AltUI's default is off, see test_double_tap_off_by_default)."""
    vals.setdefault("DoubleTap", True); r, w = new(**vals); tick(r, w, 40); return r, w


def test_double_tap_off_by_default():
    r, w = new(); tick(r, w, 40); taps(r, w, 0.2); assert not flying(w) and w.altui.toggles == 0


def press(r, w, n=1):
    """Space goes down: the key event (AltUI's helper swallows it while she flies), `just pressed` for this one frame."""
    fl = w.player.CharacterMovement.mode == "MOVE_Flying"; w.pressed = {"SpaceBar"}; w.keys.add("SpaceBar")
    if not fl: r.event("spc")
    tick(r, w, 1, vel=w.player.vel); w.pressed = set(); w.keys.discard("SpaceBar")


def taps(r, w, *gaps):
    press(r, w)
    for g in gaps: tick(r, w, max(0, int(round(g * 60)) - 1)); press(r, w)


def flying(w): return w.player.CharacterMovement.mode == "MOVE_Flying"


def test_double_tap_starts():
    r, w = start(); taps(r, w, 0.2); assert flying(w) and w.altui.toggles == 1


def test_double_tap_stops():
    r, w = start(); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60); taps(r, w, 0.2); assert not flying(w) and w.altui.toggles == 1


def test_start_then_stop_then_start():
    r, w = start(); w.player.loc = (0.0, 0.0, 500.0)
    for k in range(4): taps(r, w, 0.2); assert w.altui.toggles == k + 1; tick(r, w, 40)


@pytest.mark.parametrize("gap", [0.4, 0.6, 1.5])
def test_slow_taps_do_nothing(gap):
    r, w = start(); taps(r, w, gap, gap, gap); assert w.altui.toggles == 0


def test_third_tap_does_nothing():
    for n in (2, 3):
        r, w = start(); taps(r, w, *([0.15] * n)); assert w.altui.toggles == 1 and flying(w), n


def test_holding_space_is_one_tap():
    r, w = start(); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 30); press(r, w); w.keys.add("SpaceBar"); tick(r, w, 60); assert w.altui.toggles == 0


def test_tap_time_slider():
    r, w = start(TapTime=0.6); taps(r, w, 0.5); assert w.altui.toggles == 1


def test_first_tap_still_jumps():
    """Our key event never takes Space away from the game."""
    n = [x for x in gen_flight.driver()["event_graph"]["nodes"] if x.get("id") == "spc"]; assert len(n) == 1 and n[0]["key"] == "SpaceBar" and n[0]["consume"] is False


def test_works_with_w_and_shift_held():
    r, w = start(); w.keys |= {"W", "LeftShift"}; taps(r, w, 0.2); assert flying(w)


def test_second_tap_in_the_jump():
    r, w = start(); press(r, w); w.player.CharacterMovement.mode = "MOVE_Falling"; setattr(w.player, "Player Action State", "Jump"); tick(r, w, 8); press(r, w); assert flying(w)


NOT = {"panel": lambda w: setattr(w.altui, "PanelOpen", True), "quick menu": lambda w: setattr(w.altui, "QuickOpen", True), "scene": lambda w: setattr(w.altui, "SceneOn", True), "freecam": lambda w: setattr(w.altui, "CamMode", 1),
       "scoot": lambda w: setattr(w.player, "parent", object()), "no input": lambda w: setattr(w.player, "Input Enabled", False), "climbing": lambda w: setattr(w.player, "Player Action State", "Climb"),
       "vent": lambda w: setattr(w.player, "Player Action State", "Creep"), "computer": lambda w: setattr(w.player, "Player Action State", "OperatingComputer"), "dead": lambda w: setattr(w.player, "Health", 0.0),
       "ragdoll": lambda w: setattr(w.player.Mesh, "simulating", True), "bitten": lambda w: setattr(w.player, "Zombie Biting", object())}


@pytest.mark.parametrize("n", list(NOT))
def test_not_while(n):
    r, w = start(); NOT[n](w); taps(r, w, 0.2); assert w.altui.toggles == 0


def test_not_when_off():
    r, w = start(DoubleTap=False); taps(r, w, 0.2); assert w.altui.toggles == 0


# ---- Flying look off + Double-tap on (Zyiakk's play test, ui-test-236 2.5): the tap works on its own, the driver only listens
def look_off(r, w):
    """Nothing of the flying look: no flight, no lean, no pose, no hair / limbs, no steering."""
    m = w.player.Mesh
    return not r.v["Active"] and at_base(m) and m.writes == [] and m.pp.AExt == 0.0 and not r.v["CtrlOn"]


def test_look_off_two_taps_start_and_stop():
    r, w = start(On=False); w.player.loc = (0.0, 0.0, 500.0)
    for k in range(4):
        taps(r, w, 0.15); assert w.altui.toggles == k + 1 and flying(w) is (k % 2 == 0)
        tick(r, w, 60, vel=(1500.0, 0.0, 0.0) if flying(w) else (0.0, 0.0, 0.0)); assert look_off(r, w), k
        assert r.me.tick_on is flying(w), k                   # awake only in the air


def test_look_off_started_by_the_menu_stops_by_tap():
    r, w = start(On=False); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60, vel=(1500.0, 0.0, 0.0)); taps(r, w, 0.15)
    assert not flying(w) and w.altui.toggles == 1 and look_off(r, w)


def test_look_off_slow_and_third_taps_do_nothing_in_the_air():
    r, w = start(On=False); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60); taps(r, w, 0.5, 0.5); assert w.altui.toggles == 0 and flying(w)
    tick(r, w, 60); taps(r, w, 0.1, 0.1); assert w.altui.toggles == 1 and not flying(w)


@pytest.mark.parametrize("n", list(NOT))
def test_look_off_not_while(n):
    for up_ in (False, True):
        r, w = start(On=False); w.fly(up_); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 40); NOT[n](w); taps(r, w, 0.15)
        if up_ and n in ("climbing", "vent", "computer"): continue        # stopping: in any state (as with the flying look)
        assert w.altui.toggles == 0, up_


def test_look_switched_off_in_the_air_still_listens():
    """Also while the flying look still eases out, and in the very tick that ends it: every frame around that one."""
    def off():
        r, w = start(); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60, vel=(1500.0, 0.0, 0.0)); assert r.v["Active"]
        r.v["On"] = False; return r, w
    r, w = off(); end = 0
    while r.v["Active"]: tick(r, w, 1, vel=(1500.0, 0.0, 0.0)); end += 1; assert end < 300
    for wait in [0, *range(end - 11, end - 8), *range(end - 2, end + 1)]:
        r, w = off(); tick(r, w, wait, vel=(1500.0, 0.0, 0.0)); taps(r, w, 0.15); assert w.altui.toggles == 1 and not flying(w), (wait, end)


def test_look_switched_on_while_listening_flies():
    r, w = start(On=False); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60); assert r.me.tick_on and not r.v["Active"]
    r.v["On"] = True; tick(r, w, 2); assert r.v["Active"] is True


def test_tap_switched_off_while_listening_sleeps():
    r, w = start(On=False); w.fly(True); w.player.loc = (0.0, 0.0, 500.0); tick(r, w, 60); assert r.me.tick_on
    r.v["DoubleTap"] = False; tick(r, w, 2); assert r.me.tick_on is False


def test_no_altui_no_error():
    r, w = start(); r.v["Manager"] = None; taps(r, w, 0.2); assert not flying(w)


def test_still_asleep_on_the_ground():
    r, w = start(); assert not r.me.tick_on; press(r, w); assert not r.me.tick_on
    tick(r, w, 60); assert not r.me.tick_on and ("EnableInput" in [c[0] for c in r.calls] or r.me.input_on)


# ---------------------------------------------------------------- the quiet landing
@pytest.mark.parametrize("fps", [30, 60, 90])
@pytest.mark.parametrize("h", [5.0, 40.0, 80.0, 145.0])
def test_quiet_landing_fall_height(h, fps):
    r, w, _ = land(h, fps); assert w.kick is False and r.v["QuietOn"], h


@pytest.mark.parametrize("h", [160.0, 200.0, 500.0])
def test_high_fall_is_the_games(h):
    r, w, _ = land(h); assert w.kick is True and not r.v["QuietOn"]


def test_quiet_landing_off():
    r, w, _ = land(80.0); assert not w.kick
    H = sys.modules[__name__]
    old = H.new; H.new = lambda *a, **k: old(QuietLand=0.0)
    try: r, w, _ = land(80.0); assert w.kick
    finally: H.new = old


def test_off_the_edge_is_a_real_fall():
    """Fly off 1 m above a roof, then over its edge: the fall counts from where Fly went off."""
    r, w = start(); j = w.player; w.fly(True); j.loc = (0.0, 0.0, fakes.HALF_HEIGHT + 100.0); tick(r, w, 60, vel=(0.0, 0.0, 0.0)); j.loc = (0.0, 0.0, fakes.HALF_HEIGHT + 100.0); z0 = j.loc[2]; tick(r, w, 1, vel=(0.0, 0.0, 0.0)); w.altui.fly_toggle(); vz = 0.0
    for _ in range(90): vz -= 980.0 / 60.0; w.t += w.dt; j.vel = (0.0, 0.0, vz); j.loc = (0.0, 0.0, j.loc[2] + vz / 60.0); frame(r, w)
    assert getattr(j, "Start Jump Location")[2] == pytest.approx(z0, abs=3.0) and not r.v["QuietOn"]


def test_quiet_landing_stops_when_taken_over():
    r, w = start(); j = w.player; w.fly(True); j.loc = (0.0, 0.0, fakes.HALF_HEIGHT + 80.0); tick(r, w, 60, vel=(0.0, 0.0, 0.0)); w.altui.fly_toggle(); tick(r, w, 3, vel=(0.0, 0.0, -50.0)); j.parent = object()
    setattr(j, "Start Jump Location", (1.0, 2.0, 3.0)); tick(r, w, 30, vel=(0.0, 0.0, -50.0)); assert getattr(j, "Start Jump Location") == (1.0, 2.0, 3.0)


def test_shift_and_speed_reach_the_model():
    r, w = start(); w.fly(True); w.player.loc = (0.0, 0.0, 1.0e5); tick(r, w, 30); assert r.v["In_vmax"] == 2500.0 and r.v["In_shift"] == 0.0
    w.keys = {"RightShift"}; w.player.CharacterMovement.MaxFlySpeed = 7500.0; tick(r, w, 5); assert r.v["In_vmax"] == 7500.0 and r.v["In_shift"] == 1.0 and r.v["S_vn"] == pytest.approx(2500.0)


def test_floor_seen_from_far_only_while_sinking():
    r, w = start(); w.fly(True); w.player.loc = (0.0, 0.0, 5000.0); tick(r, w, 10, vel=(0.0, 0.0, 0.0)); assert r.v["In_floor_gap"] > 1.0e8
    tick(r, w, 2, vel=(0.0, 0.0, -2000.0)); assert 4000.0 < r.v["In_floor_gap"] < 5000.0


# ==============================================================================
# from his test_round2_bp.py: Round 2 on BP_JF_Flight itself (bp_eval against the fake game).
# ==============================================================================

# ---------------------------------------------------------------- Tasks 6, 7, 9 in game
def test_float_tick_uses_float_w():
    r, w = new(Flutter=0.0, HairIn=0.6); hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A")
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); seen = []
    for _ in range(45):
        tick(r, w, 1); fw = r.v["S_hair_w"]
        assert hair.inter.enabled == pytest.approx((0.0, 0.0, -9.8 * (100.0 + (M.DEFAULTS["HairGravity"] - 100.0) * fw)), abs=0.01); seen.append(hair.inter.enabled[2])
    assert seen[0] < -940.0 and seen[-1] > -5.0 and max(b - a for a, b in zip(seen, seen[1:])) < 980 * 0.06      # P23: never in one frame


def test_float_fades_out_then_gives_back():
    r, w = new(Flutter=0.0); hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A")
    fly_high(r, w, 60); w.fly(False); z = []
    for _ in range(60):
        tick(r, w, 1); z.append(hair.inter.enabled)
    k = z.index(None); assert 15 <= k <= 30 and z[k - 1][2] < -900.0 and all(x is None for x in z[k:])
    assert hair.inter.log.count(("disable",)) == 1


def test_flutter_reaches_hair_clothes_and_freetop():
    r, w = new(ClothFloat=True); hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A"); ft = item(w, "FreeTop", "SkeletalMeshComponent", GARMENT_PATH)
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 120, vel=(800.0, 0.0, 0.0), yaw=0.0)
    for c in (hair, ft):
        assert c.inter.enabled[0] == pytest.approx(980.0 * r.v["S_flut_x"], abs=0.5) and c.inter.enabled[0] < -300.0


def test_falling_reaches_the_model_and_she_lands():
    """Fly off in the air: awake through the fall, the absorb shows with AExt 1, then everything zero and asleep."""
    r, w = new(); w.fly(True); w.player.loc = (0.0, 0.0, 300.0 + fakes.HALF_HEIGHT); tick(r, w, 60); abp = w.player.Mesh.pp
    w.player.CharacterMovement.mode = "MOVE_Falling"; vz = 0.0; bent = 0.0
    while w.player.loc[2] > fakes.HALF_HEIGHT + 0.01:
        vz -= 980.0 * w.dt; tick(r, w, 1, vel=(0.0, 0.0, vz)); assert r.v["Active"] is True
    assert r.v["In_falling"] == 1.0 and abp.AExt < 0.2
    w.player.CharacterMovement.mode = "MOVE_Walking"
    for _ in range(60):
        tick(r, w, 1, vel=(0.0, 0.0, 0.0))
        if r.v["Active"]: bent = max(bent, abs(r.v["S_o_lf"][2]) * abp.AExt)
    assert bent > 20.0 and r.v["Active"] is False and abp.AExt == 0.0 and w.driver.owner is None


def test_getting_on_something_ends_the_flight_at_once():
    """Attached (Jodi's Scoot) right after Fly: no landing absorb, our block is zeroed and left alone."""
    r, w = new(); w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 60)
    w.fly(False); w.player.parent = object(); tick(r, w, 2)
    assert r.v["Active"] is False and w.player.Mesh.pp.AExt == 0.0


def test_bob_moves_her_up_and_down():
    r, w = new(TreadDelay=0.2, LiftOnStart=0.0); w.fly(True); w.player.loc = (0.0, 0.0, 300.0); zs = []
    for _ in range(400): tick(r, w, 1); zs.append(w.player.loc[2])
    assert max(zs[200:]) - min(zs[200:]) == pytest.approx(M.DEFAULTS["TreadBob"], rel=0.2) and min(zs) < 300.0 - 0.5


# ---------------------------------------------------------------- round 3, Task 8: the hang held through a short drop, hair / clothes apart
def drop(r, w, cm, each=None):
    """Fly off `cm` above the floor, the game's fall, then 40 frames standing. -> per frame (soles' height, hang montage active, AExt)."""
    w.fly(True); w.player.loc = (0.0, 0.0, cm + fakes.HALF_HEIGHT); tick(r, w, 60); out = []
    w.player.CharacterMovement.mode = "MOVE_Falling"; vz = 0.0
    for _ in range(200):
        if w.player.loc[2] > fakes.HALF_HEIGHT + 0.01: vz -= 980.0 * w.dt
        else: vz = 0.0; w.player.CharacterMovement.mode = "MOVE_Walking"
        tick(r, w, 1, vel=(0.0, 0.0, vz)); out.append((w.player.loc[2] - fakes.HALF_HEIGHT, hang(w), w.player.Mesh.pp.AExt))
        if each: each(len(out), out[-1])
    return out


def hang(w): return any(m.name == "dyn:A_JF_Hang" for m in w.player.Mesh.anim.active)


@pytest.mark.parametrize("cm", [5.0, 20.0, 60.0, 100.0])
def test_hang_stays_until_touchdown_on_a_short_drop(cm):
    r, w = new(); o = drop(r, w, cm); air = [x for x in o if x[0] > 0.01]
    assert air and all(h for _, h, _ in air), "the hang let go in the air"
    assert not o[-1][1] and not r.v["Active"] and w.player.Mesh.pp.AExt == 0.0                        # gone once she stands
    assert not o[len(air) + 12][1]                                                                       # and soon after touching down


def test_long_fall_lets_go_at_once():
    r, w = new(); o = drop(r, w, 400.0); assert not o[2][1]


def test_game_montage_still_wins_during_hold():
    """R19: the game's own montage (its landing, a hit) during the hold is never stopped, cut or covered again."""
    r, w = new(); ai = w.player.Mesh.anim; mine = {}

    def each(n, x):
        if n == 8: mine["m"] = ai.game_pose("Female_Land_Montage")
        if n > 8: assert mine["m"] in ai.active and not hang(w), n
    drop(r, w, 60.0, each); assert not [e for e in ai.log if e[1] == "Female_Land_Montage"]


def test_fly_off_on_off_quickly_leaves_nothing_stuck():
    r, w = new(); hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A"); w.player.loc = (0.0, 0.0, 60.0 + fakes.HALF_HEIGHT); last = 0.0
    for k in range(12):
        w.player.CharacterMovement.mode = "MOVE_Flying" if k % 2 == 0 else "MOVE_Falling"
        for _ in range(3 + k):
            tick(r, w, 1, vel=(400.0, 0.0, 0.0 if k % 2 == 0 else -60.0)); a = w.player.Mesh.pp.AExt; assert abs(a - last) < 0.12, (k, last, a); last = a
    w.player.CharacterMovement.mode = "MOVE_Walking"; tick(r, w, 200, vel=(0.0, 0.0, 0.0)); m = w.player.Mesh
    assert not hang(w) and not r.v["Active"] and m.pp.AExt == 0.0 and hair.inter.enabled is None and w.driver.owner is None
    assert m.RelativeRotation == (0.0, 0.0, -90.0) and m.RelativeLocation == (0.0, 0.0, fakes.MESH_Z)


def test_hair_and_cloth_have_their_own_times():
    r, w = new(ClothFloat=True, Flutter=0.0, HairIn=0.2, HairOut=0.3, ClothIn=1.0, ClothOut=1.5)
    hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A"); skirt = item(w, "Skirt", "SkeletalMeshComponent", "/Game/Mod/CA/SK_Skirt"); ft = item(w, "FreeTop", "SkeletalMeshComponent", GARMENT_PATH)
    z = lambda c: c.inter.enabled[2] if c.inter.enabled else -980.0
    fly_high(r, w, 30); assert z(hair) > -5.0 and -700.0 < z(skirt) < -300.0 and z(ft) == pytest.approx(z(skirt))          # 0.5 s: hair done, clothes half way
    tick(r, w, 60); assert z(skirt) > -5.0; w.fly(False); tick(r, w, 30)
    assert z(hair) == pytest.approx(-980.0) and z(skirt) > -500.0 and z(ft) == pytest.approx(z(skirt)); tick(r, w, 90)
    assert hair.inter.enabled is None and skirt.inter.enabled is None and ft.inter.enabled is None and not r.v["Active"]


def test_hair_floats_in_the_first_frame_at_zero():
    r, w = new(Flutter=0.0); assert r.v["HairIn"] == 0.0; hair = item(w, "Hair", "SKM_Hair_C", "/Game/Mod/Hairs/SK_A")
    w.player.loc = (0.0, 0.0, 300.0); w.fly(True); tick(r, w, 1); assert hair.inter.enabled == pytest.approx((0.0, 0.0, -9.8 * M.DEFAULTS["HairGravity"]), abs=0.01)


# ==============================================================================
# from his test_review_fixes.py: Final review of Tasks 5-8 (night 2026-12-11): each finding reproduced here first (RED), then fixed.
# ==============================================================================

class Pawn:                                     # a pawn that is not Jodi (possession change, a cutscene pawn)
    classes = (fakes.E_ACTOR,) if hasattr(fakes, "E_ACTOR") else ("/Script/Engine.Actor",)


def test_refly_after_yield_blends_in_and_lifts():
    """Review 1a: after another writer won, the next flight starts from rest (no AExt snap to 1, lift from the floor again)."""
    r, w = new(); abp = w.player.Mesh.pp
    w.fly(True); tick(r, w, 60)                                           # from the floor
    abp.AExt = 0.37; tick(r, w, 5)                                        # another mod took the block
    w.fly(False); tick(r, w, 30); w.player.offsets.clear()
    w.fly(True); tick(r, w, 1)
    assert abp.AExt <= w.dt / M.DEFAULTS["BlendIn"] + 1e-6, abp.AExt
    assert w.player.offsets and w.player.offsets[0][0][2] > 0.0


def test_fly_on_while_running_is_no_dash():
    """Review 1b: the smoothed velocity starts at her real velocity (switching Fly on at a run is not a fake dash) ..."""
    r, w = new()
    tick(r, w, 60, vel=(380.0, 0.0, 0.0), yaw=0.0)
    w.fly(True); tick(r, w, 1, vel=(380.0, 0.0, 0.0), yaw=0.0)
    assert abs(r.v["S_svx"] - 380.0) < 1.0, r.v["S_svx"]


def test_next_flight_forgets_the_last_speed():
    """... and a flight started from rest does not see the speed the last one ended with."""
    r, w = new(); w.player.loc = (0.0, 0.0, 300.0)
    w.fly(True); tick(r, w, 60, vel=(1000.0, 0.0, 0.0), yaw=0.0)
    w.fly(False); tick(r, w, 60, vel=(0.0, 0.0, 0.0), yaw=0.0)
    w.fly(True); tick(r, w, 1, vel=(0.0, 0.0, 0.0), yaw=0.0)
    assert abs(r.v["S_svx"]) < 1.0, r.v["S_svx"]


def test_flying_look_off_turns_everything_off():
    """Review 2: "Flying look" off = the whole feature off: no hang montage, no floating hair, Foot IK not paused, no Ext writes."""
    r, w = new(On=False); hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun"); abp = w.player.Mesh.pp
    fly_high(r, w, 60)
    assert not w.player.Mesh.anim.active
    assert hair.inter.log == []
    assert w.driver.owner is None
    assert not [c for c in r.calls if c[0].startswith("set ") and c[1] is abp]


def test_flying_look_switched_off_midflight_lands_cleanly():
    r, w = new(); hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun"); abp = w.player.Mesh.pp
    fly_high(r, w, 60); assert w.player.Mesh.anim.active and hair.inter.enabled is not None
    r.v["On"] = False; tick(r, w, 60)                                     # still flying
    assert not w.player.Mesh.anim.active and hair.inter.enabled is None and w.driver.owner is None and abp.AExt == 0.0


def test_pawn_not_jodi_stops_the_hang_on_her():
    """Review 3: the player's pawn stops being Jodi mid-flight (she still exists): our hang montage is stopped on her."""
    r, w = new(); jodi = w.player
    fly_high(r, w, 30); assert jodi.Mesh.anim.active
    w.player = Pawn(); tick(r, w, 2)
    assert not jodi.Mesh.anim.active, jodi.Mesh.anim.active
    assert r.v["FlJodi"] is None


def test_body_without_postprocess_after_a_converted_body():
    """Review 4: a flight on a body with no post-process instance must not keep the last body's ABP."""
    r, w = new(); old = w.player.Mesh.pp
    fly_high(r, w, 30); w.fly(False); tick(r, w, 60)
    w.player.Mesh.pp = None; n0 = len([c for c in r.calls if c[1] is old])
    fly_high(r, w, 30)
    assert r.v["FlABP"] is None
    assert len([c for c in r.calls if c[1] is old]) == n0


def test_yield_on_the_last_blendout_tick_keeps_their_values():
    """Review 5: another writer detected on the very tick our blend-out ends: their values stay (FlightEnd runs once)."""
    r, w = new(); abp = w.player.Mesh.pp
    fly_high(r, w, 60); w.fly(False)
    step = w.dt / M.DEFAULTS["BlendOut"]
    for _ in range(200):
        if r.v["S_alpha"] - step <= 1e-9: break
        tick(r, w, 1)
    abp.AExt = 0.37; abp.Ext_head = (1.0, 2.0, 3.0); tick(r, w, 1)
    assert abp.AExt == 0.37 and abp.Ext_head == (1.0, 2.0, 3.0)


def test_deleted_items_cause_no_accessed_none():
    """Review 7c: a hairstyle / garment the game deleted becomes None in our lists; Blueprint evaluates both sides of an AND, so the
    interactor call must sit behind its own IsValid branch (else "Accessed None" in the log every tick for up to 1 s)."""
    r, w = new(ClothFloat=True); hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun")
    fly_high(r, w, 30)
    r.v["FloatItems"].append(None); r.v["FloatIsHair"].append(True); r.v["FloatTouched"].append(None)
    for f in ("FloatApply", "FloatScan", "FloatOff"):
        r.calls.clear(); r.function(f)
        assert not [c for c in r.calls if c[0] == "accessed None"], (f, [c for c in r.calls if c[0] == "accessed None"])


def test_clothes_float_off_midflight_lets_freetop_fall():
    """Review 7b: "Clothes float" unticked mid-flight: the FreeTop top gets normal gravity back at once (one call), not at landing."""
    r, w = new(ClothFloat=True); top = item(w, "Top", "SkeletalMeshComponent", GARMENT_PATH)
    fly_high(r, w, 30); assert top.inter.enabled is not None
    r.v["ClothFloat"] = False; tick(r, w, 30)
    assert top.inter.enabled is None and [e for e in top.inter.log if e == ("disable",)] == [("disable",)]
    r.v["ClothFloat"] = True; tick(r, w, 2); assert top.inter.enabled is not None            # ticked again: floats again


def test_flying_look_returns_when_the_other_mod_lets_go():
    """Second review 3: after a yield mid-flight (a Longer Grabs grab in the air) the flying look came back only after landing.
    Longer Grabs / Jodi's Scoot write AExt 1 while they run and leave AExt 0 when they end -> AExt 0 while yielded = released."""
    r, w = new(); abp = w.player.Mesh.pp; ai = w.player.Mesh.anim
    fly_high(r, w)
    abp.AExt = 0.37; tick(r, w, 30)                                       # they hold the block: we stay out
    assert abp.AExt == 0.37
    abp.AExt = 0.0; tick(r, w, 60)                                        # they ended (AExt 0): ours blends back in
    assert abp.AExt > 0.5 and any(m.name == "dyn:A_JF_Hang" for m in ai.active)
    assert not [c for c in r.calls if c[0] == "accessed None"]


def test_flying_look_off_or_yield_midflight_lets_freetop_fall():
    """Second review 2: "Flying look" unticked (or another mod taking the Ext block) while she still flies left a FreeTop top
    weightless until landing (FreeTop re-applies only when her flying state changes). One DisableGravityOverride then;
    (round 2: FreeTop is told, test_notify_freetop_on_float_change)."""
    for how in ("look_off", "yield"):
        r, w = new(ClothFloat=True); top = item(w, "Top", "SkeletalMeshComponent", GARMENT_PATH)
        fly_high(r, w, 30); assert top.inter.enabled is not None
        if how == "look_off": r.v["On"] = False
        else: w.player.Mesh.pp.AExt = 0.37
        tick(r, w, 60)
        assert top.inter.enabled is None and [e for e in top.inter.log if e == ("disable",)] == [("disable",)], (how, top.inter.log[-3:])
        w.fly(False); tick(r, w, 60)
        assert [e for e in top.inter.log if e == ("disable",)] == [("disable",)], how     # nothing more at landing


def test_a_new_jodi_midflight_ends_the_old_flight_and_starts_hers():
    """Second review 4: the player pawn became ANOTHER Jodi actor mid-flight (respawn / replacement): the old one's flight was
    never ended (hang left on her) and the new one never started (no FlightStart: no Foot IK pause, a blend-out alpha popped)."""
    r, w = new(); old = w.player
    fly_high(r, w, 30); assert old.Mesh.anim.active
    new_j = fakes.Jodi(w); w.player = new_j; w.fly(True); new_j.loc = (0.0, 0.0, 300.0)
    tick(r, w, 1)
    assert not old.Mesh.anim.active                                       # the old Jodi's hang stopped
    assert r.v["FlJodi"] is new_j and new_j.Mesh.pp.AExt <= w.dt / M.DEFAULTS["BlendIn"] + 1e-6   # hers starts from rest
    tick(r, w, 60)
    assert new_j.Mesh.anim.active and new_j.Mesh.pp.AExt > 0.5
    assert not [c for c in r.calls if c[0] == "accessed None"]


def test_custom_pose_at_fly_start_never_starts_the_hang():
    """Second review 5: on a flight's first tick ReadPose ran before BodyWatch found her ABP (FlABP None) -> an AltUI custom pose
    (APose) was missed once and the hang started under it, stopped again 0.2 s later."""
    r, w = new(); w.player.Mesh.pp.APose = 1.0
    fly_high(r, w, 30)
    assert not [e for e in w.player.Mesh.anim.log if e[0] == "play"], w.player.Mesh.anim.log


def test_unyield_during_the_grabs_last_montage_does_not_lift_her():
    """Third review 2: Longer Grabs lets go (AExt 0) while the game's bite / release montage still plays - our restart waits for it
    (OtherM) and must not lift her off the zombie."""
    r, w = new(); abp = w.player.Mesh.pp; ai = w.player.Mesh.anim
    w.fly(True); tick(r, w, 30)                                           # near the floor
    abp.AExt = 0.37; ai.game_pose("Zombie_Release_Jodi"); tick(r, w, 5)  # a grab: another writer + the game's montage
    w.player.offsets.clear(); abp.AExt = 0.0; tick(r, w, 10)            # Longer Grabs ends first, the montage still plays
    assert w.player.offsets == [] and not any(m.name == "dyn:A_JF_Hang" for m in ai.active)


def test_new_jodi_while_the_old_one_is_already_destroyed():
    """Third review 4: the old Jodi already pending kill on the swap tick -> FlightEnd was skipped, Active stayed true and her flight
    never started (no FlightStart: HangM pointing at the old instance, Yielded carried over)."""
    r, w = new(); old = w.player
    fly_high(r, w, 30)
    old.destroyed = True
    new_j = fakes.Jodi(w); w.player = new_j; w.fly(True); new_j.loc = (0.0, 0.0, 300.0)
    tick(r, w, 1)
    assert new_j.Mesh.pp.AExt <= w.dt / M.DEFAULTS["BlendIn"] + 1e-6                 # a fresh start: blends in from 0
    tick(r, w, 60)
    assert new_j.Mesh.anim.active and new_j.Mesh.pp.AExt > 0.5
    assert not [c for c in r.calls if c[0] == "accessed None"]


# ==============================================================================
# from his test_compile.py: Plan Task 2 Step 5: flight_model compiles with py2bp (restricted style kept), and the compiled Blueprint gives the same numbers
# ==============================================================================

import math
import py2bp


def compile_all():
    import flight_core                                    # with the contact tables as the variable's default (round 2)
    n = {"Fly_" + f.__name__ for f in M.COMPILED}; fns, vs = flight_core.compile_model()
    return [f for f in fns if f["name"] in n], vs


class NoWorld:
    def lib(self, fn, a, run):
        return bp_eval.NOT_HANDLED


def test_compiled_step_matches_model():
    """The compiled Fly_reset / Fly_step in bp_eval = flight_model frame by frame (dash + knock + floor + posing)."""
    from test_flight_model import frames, ramp
    fns, vs = compile_all()
    bp = {"variables": vs, "functions": fns, "event_graph": {"nodes": [], "links": [], "exec": []}}
    P = dict(M.DEFAULTS)
    r = bp_eval.Run(bp, NoWorld(), values=dict(P)); r.function("Fly_reset")
    s = M.new_state(); M.reset(s)

    def f(t):
        return {"vx": ramp(t, 0.3, 0.8, 0, 1000), "vy": ramp(t, 0.8, 1.2, 0, 400), "vz": ramp(t, 1.0, 1.3, 0, -300),
                "yaw": 30.0 * t, "floor_gap": ramp(t, 1.0, 1.8, 40, -10), "posing": 1.0 if 1.2 < t < 1.5 else 0.0,
                "knock": 1.0 if abs(t - 0.6) < 0.008 else 0.0, "flying": 1.0 if t < 1.9 else 0.0}
    for i, inp in enumerate(frames(2.2, 60, f)):
        M.step(s, inp, P)
        for k, v in inp.items(): r.v["In_" + k] = float(v)
        r.function("Fly_step")
        o = M.outputs(s)
        for a in ("uf", "us", "lf", "ls"):
            for k in range(4):
                assert abs(r.v["S_o_" + a][k] - o[a][k]) < 1e-3, (i, a, k)
        for key in ("hip_pitch", "hip_roll", "sp_pitch", "sp_roll", "head_pitch", "head_roll", "alpha", "hang", "lift", "hold", "hair_w", "cloth_w"):
            assert abs(r.v["S_" + key] - o[key]) < 1e-3, (i, key)


def test_model_compiles():
    fns, vs = compile_all()
    names = [f["name"] for f in fns]
    assert names == ["Fly_spring", "Fly_softcap", "Fly_ease2", "Fly_rest", "Fly_k3_arm", "Fly_k3_leg", "Fly_reset", "Fly_step", "Fly_cam_reset", "Fly_cam_step"]   # k3_*: P19 contact limits
    vnames = {v["name"] for v in vs}
    for a in M.ARRAYS4 + M.ARRAYS2:
        assert "S_" + a in vnames, a
    for k in ("In_dt", "In_vx", "In_flying", "In_posing", "In_floor_gap", "In_knock", "Looseness", "On"):
        assert k in vnames, k


def test_compiled_contact_limits_match_model():
    """P19: Fly_k3_arm in bp_eval = the Python table lookup at 400 random (swing, pitch, roll) points, edges and
    beyond included (the table lookup with computed array indices is where a compile slip would hide)."""
    import random
    fns, vs = compile_all()
    bp = {"variables": vs, "functions": fns, "event_graph": {"nodes": [], "links": [], "exec": []}}
    r = bp_eval.Run(bp, NoWorld(), values=dict(M.DEFAULTS)); r.function("Fly_reset")
    s = M.new_state(); M.reset(s)
    rnd = random.Random(3)
    pts = [(rnd.uniform(-90, 90), rnd.uniform(-70, 70), rnd.uniform(-70, 70)) for _ in range(400)]
    pts += [(-75, -15, -24), (35, 26, 24), (-75, 26, 24), (35, -15, -24), (0, 0, 0), (-80, 40, 30)]
    bound = 0
    for uf, p, rr in pts:
        want, wlf = M.k3_arm(s, uf, p, rr)
        got = r.function("Fly_k3_arm", uf=uf, p=p, r=rr)
        assert abs(got["R0"] - want) < 1e-3 and abs(got["R1"] - wlf) < 1e-3, (uf, p, rr, got, want, wlf)
        bound += want > -20.0
        got = r.function("Fly_k3_leg", auf=uf, p=p, r=rr, luf=rr * 2.0, lus=abs(rr))["ReturnValue"]
        assert abs(got - M.k3_leg(s, uf, p, rr, rr * 2.0, abs(rr))) < 1e-3
    assert bound > 100


def test_compiled_camera_matches_model():
    """Round 4: Fly_cam_reset / Fly_cam_step in bp_eval = flight_model (uneven frames, the limit, glued)."""
    import random
    fns, vs = compile_all(); rnd = random.Random(5)
    bp = {"variables": vs, "functions": fns, "event_graph": {"nodes": [], "links": [], "exec": []}}
    for follow, mx in ((45.0, 150.0), (3.0, 150.0), (60.0, 0.0)):
        P = dict(M.DEFAULTS, CamFollow=follow, CamMaxBehind=mx); r = bp_eval.Run(bp, NoWorld(), values=dict(P)); r.function("Fly_reset"); s = M.new_state(); M.reset(s)
        s.cgl, s.cgm = 15.0, 40.0; r.v["S_cgl"], r.v["S_cgm"] = 15.0, 40.0
        for i in range(60):
            inp = {"dt": rnd.uniform(0.01, 0.03), "vx": 3000.0 * math.sin(i * 0.1), "vy": 700.0, "vz": -i * 10.0}; s.lift = r.v["S_lift"] = 0.3
            for k, v in inp.items(): r.v["In_" + k] = float(v)
            if i == 0: M.cam_reset(s, inp); r.function("Fly_cam_reset")
            M.cam_step(s, inp, P); r.function("Fly_cam_step")
            for a in ("cmx", "cmy", "cmz", "ctc"): assert abs(r.v["S_" + a] - getattr(s, a)) < 1e-3, (i, a)


# ==============================================================================
# from his test_pose.py: Plan Task 3: the hang pose made by pose\\make_hang_pose.py (Blender) - checked from its hang_pose.json + the exported files.
# ==============================================================================

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "flight")     # his build\\pose: his media, committed as they are
_J = []


def pose_json():
    """His module fixture J (the adapter has no fixtures): read once."""
    if not _J:
        p = os.path.join(OUT, "hang_pose.json")
        assert os.path.exists(p), p
        _J.append(json.load(open(p)))
    return _J[0]


def test_hang_pose_json():
    J = pose_json()
    assert J["worst_penetration_cm"] <= 0.5, (J["penetration_at"], J["penetration_per_frame_cm"])
    for s in "lr":
        drop = J["idle"]["arm_deg_" + s] - J["hang"]["arm_deg_" + s]
        assert 2.5 <= drop <= 20.0, (s, J["idle"]["arm_deg_" + s], J["hang"]["arm_deg_" + s])
        assert J["hang"]["leg_deg_" + s] <= 3.0
    assert J["worst_leg_deg_all_frames"] <= 3.0
    assert 0.0 <= J["sole_drop_cm"] <= 15.0


def test_files_and_curves():
    J = pose_json()
    assert os.path.getsize(os.path.join(OUT, "A_JF_Hang.fbx")) > 10000
    c = json.load(open(os.path.join(OUT, "A_JF_Hang_curves.json")))
    assert c["MoveData_Speed"][0][1] == pytest.approx(381.293) and c["Rotation Speed"][0][1] == 180.0
    assert c["Forward Moving Alpha"][0][1] == 1.0
    assert c["MoveData_Speed"][-1][0] == pytest.approx((J["frames"] - 1) / J["fps"])


def test_model_uses_measured_leg():
    J = pose_json()
    assert abs(M.THIGH - J["thigh_cm"]) < 0.5 and abs(M.SHIN - J["shin_cm"]) < 0.5 and abs(M.LEG - J["leg_len_cm"]) < 0.1
    assert M.DEFAULTS["LiftOnStart"] >= J["sole_drop_cm"]


# ==============================================================================
# AltUI: the generated assets (his test_assets.py cut to what is not the test mod's; the driver's own names)
# ==============================================================================

def _assets():
    if not _ASSETS: _ASSETS.extend(gen_flight.build())
    return _ASSETS


_ASSETS = []


def by_path(a): return {x["path"]: x for x in a}


def test_all_under_the_mod_folder():
    assert all(x["path"].startswith(stubs.MOD + "/") for x in _assets())


def test_hang_animation_carries_the_movement_curves():
    an = by_path(_assets())[stubs.ANIM]
    assert an["type"] == "animimport" and an["skeleton"].endswith("/Female_Skeleton") and an["fbx_sha1"]
    want = {"MoveData_Speed": 381.293, "Rotation Speed": 180.0, "Forward Moving Alpha": 1.0, "Face_Idle": 0.5}   # investigation Q4
    assert set(an["curves"]) == set(want)
    for k, v in want.items(): assert all(abs(p[1] - v) < 1e-6 for p in an["curves"][k])


def test_hang_fbx_is_found_by_bpgen():
    """bpgen resolves "fbx" against the manifest's JSON folder (assets/): the path must lead to the file whose SHA-1 the entry carries."""
    import hashlib
    an = by_path(_assets())[stubs.ANIM]
    f = os.path.normpath(os.path.join(ROOT, "assets", an["fbx"]))
    assert os.path.isfile(f) and an["fbx"] == "flight/A_JF_Hang.fbx"
    assert hashlib.sha1(open(f, "rb").read()).hexdigest() == an["fbx_sha1"]


def test_order_references_first():
    order = [x["path"] for x in _assets()]
    assert order.index(stubs.ANIM) < order.index(stubs.BP_PATH)


def test_names_and_paths():
    """Paths of the driver and of what it talks to: AltUI's real ones (the JSON of the generators that own them is the witness)."""
    assert stubs.BP_PATH == "/Game/Mod/AltUI/BP_AltUIFlight" == gen_flight.FLIGHT
    assert gen_flight.FLIGHT_CLASS == "/Game/Mod/AltUI/BP_AltUIFlight.BP_AltUIFlight_C"
    assert gen_flight.HANG == stubs.ANIM == "/Game/Mod/AltUI/A_JF_Hang"
    assert stubs.MOD == "/Game/Mod/AltUI" and isinstance(stubs.M, type)          # M: his math helper; bpdsl's M (the mod path) is MOD
    def paths(fn):
        with open(os.path.join(ROOT, "assets", fn), encoding="utf-8") as f: return {a["path"] for a in json.load(f)["assets"]}
    assert stubs.FOOTIK in paths("45_footik.json") and stubs.FOOTIK_CLASS == stubs.FOOTIK + ".BP_AltUIFootIK_C"
    assert stubs.MGR_CLASS == stubs.MGR + ".BP_AltUIManager_C"
    assert stubs.BODYSCALE == "/Game/Mod/AltUI/ABP_BodyScale" and stubs.BS_AS == "AsABP Body Scale"
    import ext_bones
    assert stubs.EXT_BONES == list(ext_bones.EXT_BONES) and len(stubs.EXT_BONES) == 19
    cast = [n for f in _assets()[1]["functions"] for n in f["graph"]["nodes"] if n.get("kind") == "cast" and n.get("class") == stubs.BODYSCALE]
    assert cast, "the driver casts her post-process instance to AltUI's ABP_BodyScale"


def test_no_test_mod_parts():
    bp = _assets()[1]
    assert bp["path"] == "/Game/Mod/AltUI/BP_AltUIFlight"
    fns = {f["name"] for f in bp["functions"]}; vs = {v["name"] for v in bp["variables"]}
    for gone in ("FreeTopBack", "LoadSaved", "SyncVals", "SaveNow", "SaveSoon", "MigrateSaved", "Defaults", "DebugInit", "DebugTick"):
        assert gone not in fns, gone
    for gone in ("DebugOn", "FloatFT", "FTFloated", "Saved", "Vals", "DebugW"):
        assert gone not in vs, gone
    assert not bp.get("interfaces")                                              # no BPI_AltUIMod: the page is AltUI's, next task
    assert {"Wake", "FlightTick", "Fly_reset", "FlightStartMore", "FlightEndMore"} <= fns
    assert {"Manager", "On", "DoubleTap", "MouseSteer", "Looseness", "LeanAll", "HairFloat", "ClothFloat", "Active", "HipYaw", "HipOn", "HipPend"} <= vs
    assert set(M.DEFAULTS) - {"DebugOn"} <= vs
    assert next(v for v in bp["variables"] if v["name"] == "Manager")["type"].endswith("/BP_AltUIManager")
    nodes = [n for f in bp["functions"] for n in f["graph"]["nodes"]] + bp["event_graph"]["nodes"]
    assert not [n for n in nodes if "FreeTop" in json.dumps(n)]


def test_event_graph_begin_play_and_tick():
    g = _assets()[1]["event_graph"]; ids = {n["id"]: n for n in g["nodes"]}
    assert ids["rs"]["function"] == "Fly_reset" and ids["ft"]["function"] == "FlightTick"
    assert not [n for n in g["nodes"] if n.get("function") in ("LoadSaved", "SyncVals", "DebugInit", "SaveNow")]
    assert not [n for n in g["nodes"] if n.get("kind") == "event" and n.get("event") in ("ReceiveEndPlay", "OnAltUIChanged")]


def test_json_written_and_in_the_manifest():
    """The written assets/47_flight.json = what gen_flight builds. A fresh interpreter: this module switched his model defaults to v0.03's
    (flight_funcs, as his conftest.py did), the file carries Ben's own."""
    import subprocess
    code = ("import sys, json; sys.path.insert(0, %r); import gen_flight; print(json.dumps(gen_flight.build()))" % os.path.join(ROOT, "assets", "gen"))
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    with open(os.path.join(ROOT, "assets", "47_flight.json"), encoding="utf-8") as f: data = json.load(f)["assets"]
    assert data == json.loads(out.stdout)
    with open(os.path.join(ROOT, "assets", "manifest.txt")) as f: m = [l.strip() for l in f if l.strip() and not l.startswith("#")]
    assert m.index("46_lookat.json") + 1 == m.index("47_flight.json") < m.index("50_manager_ui.json")


def test_importing_the_generator_writes_nothing():
    """gen_flight (and jf_common) may be imported by the next task's generators: no file is written on import."""
    import subprocess
    code = "import sys; sys.path.insert(0, %r); import os, gen_flight, jf_common; print('ok')" % os.path.join(ROOT, "assets", "gen")
    before = os.path.getmtime(os.path.join(ROOT, "assets", "47_flight.json"))
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert out.stdout.strip() == "ok", out.stderr
    assert os.path.getmtime(os.path.join(ROOT, "assets", "47_flight.json")) == before


def test_stub_variables_exist_in_the_stubs():
    """The Jodi / Character variables the driver reads are declared in AltUI's stubs (variables only: a function Jodi also declares breaks the cook)."""
    def blueprint(path):
        with open(os.path.join(ROOT, "assets", "10_stubs.json"), encoding="utf-8") as f: return [a for a in json.load(f)["assets"] if a["path"] == path and a["type"] == "blueprint"]
    names = {v["name"]: v["type"] for b in blueprint("/Game/Project/Character/Jodi/Jodi") + blueprint("/Game/Project/Classes/Character_Player_Base") + blueprint("/Game/Project/Classes/Character_Base") for v in b.get("variables", [])}
    for n, t in (("Action Animation Name Next", "name"), ("Action Animation Name Current", "name"), ("Wanna Move", "bool"), ("is First Person View", "bool"),
                 ("Input Enabled", "bool"), ("Will Move", "bool"), ("Align Rotating Mode", "name"), ("Player Action State", "name"),
                 ("Capsule Half Height Stand", "float"), ("mesh position z", "float"), ("Mesh height changing", "bool"), ("Health", "float")):
        assert names.get(n) == t, (n, names.get(n))
    for n in ("Input Vector Worldspace", "moving focus", "Start Jump Location", "Zombie Biting"): assert n in names, n


# ==============================================================================
# Task 3: the driver bound to AltUI's manager (Manager variable, Load Values, Upright Rot, pose flags, panel, double tap)
# ==============================================================================
def _node_funcs(bp_):
    return [n for f in bp_["functions"] for n in f["graph"]["nodes"]] + list(bp_["event_graph"]["nodes"])


def test_manager_is_a_variable_not_a_search():
    """Step 1: no GetActorOfClass left in the driver (the manager comes from the Manager variable, the Foot IK from FootDriver, both set
    by the manager at spawn)."""
    nodes = _node_funcs(BP)
    assert [n for n in nodes if n.get("function") == "GetActorOfClass"] == []
    assert "AltMgr" not in json.dumps(BP)
    r, w = new(); up_ = lambda: None
    w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 5)
    assert w.class_lookups == [] and w.driver.owner is r.me                    # paused through FootDriver


def test_foot_pause_without_foot_driver_does_nothing():
    r, w = new(); r.v["FootDriver"] = None; w.fly(True); w.player.loc = (0.0, 0.0, 300.0); tick(r, w, 5)
    assert w.driver.owner is None and not [c for c in r.calls if c[0] == "accessed None"]


def test_load_values_copies_the_managers_options():
    r, w = new(); w.altui.FlyDoubleTap = False; w.altui.FlyLean = 80.0; w.altui.FlyLook = False; w.altui.FlyMouseSteer = False
    w.altui.FlyLooseness = 30.0; w.altui.FlyHairFloat = False; w.altui.FlyClothFloat = False
    r.v["DoubleTap"] = True; r.v["LeanAll"] = 150.0; r.function("Load Values")
    assert r.v["DoubleTap"] is False and r.v["LeanAll"] == 80.0 and r.v["On"] is False and r.v["MouseSteer"] is False
    assert r.v["Looseness"] == 30.0 and r.v["HairFloat"] is False and r.v["ClothFloat"] is False
    w.altui.FlyDoubleTap = True; w.altui.FlyLook = True; r.function("Load Values"); assert r.v["DoubleTap"] is True and r.v["On"] is True


def test_load_values_without_manager_changes_nothing():
    r, w = new(); r.v["Manager"] = None; r.v["LeanAll"] = 123.0; r.function("Load Values")
    assert r.v["LeanAll"] == 123.0 and not [c for c in r.calls if c[0] == "accessed None"]


def test_flight_ui_defaults():
    """The manager variables and their defaults (Task 4 adds the save game and the Options widgets): double tap off."""
    import flight_ui
    d = {v["name"]: v for v in flight_ui.MGR_VARS}
    assert list(d) == ["FlyLook", "FlyDoubleTap", "FlyMouseSteer", "FlyLooseness", "FlyLean", "FlyHairFloat", "FlyClothFloat"]
    assert "default" not in d["FlyDoubleTap"] and d["FlyLook"]["default"] == "true" and d["FlyLean"]["default"] == "150.0"
    assert d["FlyLooseness"]["default"] == "75.0" and d["FlyHairFloat"]["default"] == "true" and d["FlyClothFloat"]["default"] == "true"
    assert d["FlyMouseSteer"]["default"] == "true"


def test_upright_rot():
    r, w = new()
    cur = (30.0, 40.0, -20.0)                                       # a tilted mesh, as (roll, pitch, yaw)
    assert r.function("Upright Rot", cur=cur)["rot"] == cur         # nothing leaning: the mesh's own turn
    r.v["HipOn"] = True; r.v["HipYaw"] = -90.0
    assert r.function("Upright Rot", cur=cur)["rot"] == (0.0, 0.0, -90.0)
    r.v["HipOn"] = False; r.v["HipPend"] = True; r.v["HipYaw"] = 25.0
    assert r.function("Upright Rot", cur=cur)["rot"] == (0.0, 0.0, 25.0)


def test_upright_rot_is_pure_and_saved_by_the_panel():
    f = next(f for f in BP["functions"] if f["name"] == "Upright Rot")
    assert f.get("pure") and [p["name"] for p in f["inputs"]] == ["cur"] and [p["name"] for p in f["outputs"]] == ["rot"]
    r, w = air(2500.0, 120); m = w.player.Mesh
    assert tilt(m) > 30.0 and r.v["HipOn"]
    w.altui.open(); assert w.altui.rot == (0.0, 0.0, r.v["HipYaw"])  # the upright turn, not the tilted one
    tick(r, w, 5, vel=(2500.0, 0.0, 0.0)); w.fly(False); tick(r, w, 400, vel=(0.0, 0.0, 0.0)); assert at_base(m)
    w.altui.close(); assert at_base(m, (BASE[0], w.altui.rot))      # AltUI writes the upright turn back: she is upright


def test_hip_guard_no_longer_reads_the_panel():
    gj = json.dumps(BP)
    assert "PanelOpen" not in json.dumps(next(f for f in BP["functions"] if f["name"] == "HipGuard"))
    assert "PanelSeen" not in gj and "PanelYaw" not in gj
    g = [n for f in BP["functions"] if f["name"] == "HipGuard" for n in f["graph"]["nodes"]]
    assert not [n for n in g if n.get("class") == stubs.MGR]      # no property of the manager at all
    assert "HipGuard" in [f["name"] for f in BP["functions"]] and "HipPend" in gj and "HipWatch" in gj    # ragdoll part kept


def test_a_held_custom_pose_counts_as_posing():
    for flag, val in (("CPoseHeld", True), ("CPoseFrames", 5)):
        r, w = up(); tick(r, w, 3); assert r.v["In_posing"] == 0.0 and hang_active(w)
        setattr(w.altui, flag, val); tick(r, w, 1)
        assert r.v["In_posing"] == 1.0 and not hang_active(w), flag         # no montage of the game's: AltUI holds the pose
        setattr(w.altui, flag, False if flag == "CPoseHeld" else 0); tick(r, w, 30)
        assert r.v["In_posing"] == 0.0 and hang_active(w), flag


def test_a_one_frame_pose_is_not_an_animated_one():
    r, w = up(); w.altui.CPoseFrames = 1; tick(r, w, 3); assert r.v["In_posing"] == 0.0 and hang_active(w)


def test_posing_flags_without_manager():
    r, w = up(); r.v["Manager"] = None; w.altui.CPoseHeld = True; tick(r, w, 3)
    assert r.v["In_posing"] == 0.0 and not [c for c in r.calls if c[0] == "accessed None"]


def test_double_tap_off_does_nothing_on_does_once():
    for dt_on, n in ((False, 0), (True, 1)):
        r, w = start(); w.altui.FlyDoubleTap = dt_on; r.function("Load Values"); assert r.v["DoubleTap"] is dt_on
        taps(r, w, 0.1); assert w.altui.toggles == n, (dt_on, w.altui.toggles)


def test_double_tap_default_is_off_in_the_manager():
    r, w = start(); assert w.altui.FlyDoubleTap is False
    r.function("Load Values"); taps(r, w, 0.1); assert w.altui.toggles == 0 and not flying(w)


import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])


def test_driver_doubletap_variable_default_is_off():
    """AltUI-side override: the driver variable DoubleTap defaults to false (Ben's DEFAULTS stay True)."""
    import jf_flight
    import flight_model
    d = {v["name"]: v for v in jf_flight.values()}
    assert d["DoubleTap"]["default"] == "false" and flight_model.DEFAULTS["DoubleTap"] is True
