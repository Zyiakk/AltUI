"""Night 2026-12-11 extra check (after the final review): random sequences of everything that can happen during flights; after
the last landing every part must be back at rest, and nothing may ever read a None object."""
# Slow (random flights through the Blueprint driver, minutes): runs only with ALTUI_SLOW=1. Uses the driver's fakes (flight_fakes) and the
# helpers of test_flight_gen (new, tick, item).
import os, random
from flight_funcs import pytest
SLOW = os.environ.get("ALTUI_SLOW") == "1"
if SLOW:
    import flight_fakes as fakes
    from test_flight_gen import new, tick, item

HANG = "dyn:A_JF_Hang"


def rests_straight(r, w):
    """Any moment: nothing of ours running, her body her own -> upright and in the middle of her capsule (her height: the game may be easing it)."""
    j = w.player; m = j.Mesh
    if r.v["Active"] or r.v["HipPend"] or r.v["HipWatch"] > 0 or j.parent or getattr(j, "Zombie Biting") or not m.attached or m.simulating or w.altui.PanelOpen: return True
    return all(abs(a - b) < 0.02 for a, b in zip(m.RelativeLocation[:2] + m.RelativeRotation[:2], (0.0, 0.0, 0.0, 0.0)))


def on_base(j):
    """Round 3: her body exactly where the game (heels) and AltUI (her turn) want it."""
    m = j.Mesh; z = getattr(j, "mesh position z"); return all(abs(a - b) < 0.02 for a, b in zip(m.RelativeLocation + m.RelativeRotation, (0.0, 0.0, z, 0.0, 0.0, -90.0)))


def at_rest(r, w, hair, top):
    ai = w.player.Mesh.anim; pp = w.player.Mesh.pp
    out = []
    if r.v["Active"]: out.append("still Active")
    if any(m.name == HANG for m in ai.active): out.append("hang montage still playing")
    if w.driver.owner is not None: out.append("Foot IK still paused")
    if hair.inter.enabled is not None: out.append("hair gravity not given back")
    if isinstance(pp, fakes.FakeABP) and pp.AExt not in (0.0, 0.37): out.append("AExt left at %r" % pp.AExt)
    return out


@pytest.mark.parametrize("seed", range(int(os.environ.get("TORTURE_FROM", "0")), int(os.environ.get("TORTURE_FROM", "0")) + int(os.environ.get("TORTURE_SEEDS", "12"))))
def test_random_flights_end_at_rest(seed):
    rng = random.Random(seed)
    r, w = new(ClothFloat=rng.random() < 0.5)
    hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun")
    top = item(w, "Skirt", "SkeletalMeshComponent", "/Game/Mod/CA/SK_Skirt")
    item(w, "FreeTop", "SkeletalMeshComponent", "/Game/Mod/FreeTop/Mesh/SK_FreeTop_A")
    ai = w.player.Mesh.anim; flying = False; log = []; jodis = [w.player]; started_in_flight = set()
    w.player.loc = (0.0, 0.0, 300.0)
    for step in range(60):
        ev = rng.choice(["fly", "fly", "land", "pose", "unpose", "knock", "drink", "enddrink", "swap", "other", "lookoff", "lookon",
                         "rise", "sink", "dash", "dash", "race", "race", "heels", "jump", "touch", "bite", "unbite", "open", "close", "drag", "sneeze", "flash", "knifehit", "release", "newjodi"])
        log.append(ev)
        if ev == "fly": w.fly(True); flying = True
        elif ev == "land": w.fly(False); flying = False
        elif ev == "pose": setattr(w.player, "Action Animation Name Current", "Pose_Sit"); ai.game_pose("Pose_Sit")
        elif ev == "unpose": setattr(w.player, "Action Animation Name Current", "None"); ai.game_stop_all()
        elif ev == "knock": ai.game_knockdown(rng.choice(["Front", "Back"]))
        elif ev == "drink":
            ai.game_pose("Female_Drink_%d" % step)
            if flying and r.v["On"] and not r.v["Yielded"]: started_in_flight.add("Female_Drink_%d" % step)
        elif ev == "enddrink": ai.game_stop_all()
        elif ev == "swap": w.player.Mesh.pp = rng.choice([fakes.FakeABP(), fakes.OtherABP()])
        elif ev == "other" and isinstance(w.player.Mesh.pp, fakes.FakeABP): w.player.Mesh.pp.AExt = 0.37
        elif ev == "lookoff": r.v["On"] = False
        elif ev == "lookon": r.v["On"] = True
        elif ev == "sneeze": ai.PlaySlotAnimationAsDynamicMontage({"Asset": "/Game/Mod/JodisSky/A_Sneeze.A_Sneeze",
                                                                   "SlotNodeName": "AdditiveAnim", "BlendInTime": 0.1})
        elif ev == "flash": ai.game_pose("Female_Flashlight_Equip_Montage", slot="LeftArm")
        elif ev == "knifehit": ai.game_pose("Female_GetHit_S_Montage", slot="AdditiveAnim"); ai.game_knockdown("Front", stop_all=False)
        elif ev == "release" and isinstance(w.player.Mesh.pp, fakes.FakeABP) and w.player.Mesh.pp.AExt == 0.37: w.player.Mesh.pp.AExt = 0.0
        elif ev == "heels": w.player.game_heels(rng.uniform(0.0, 12.0), rng.random() < 0.7)
        elif ev == "jump" and w.player.CapsuleComponent.half > 60.0: w.player.game_jump_start()
        elif ev == "touch": w.player.game_landed()
        elif ev == "bite": setattr(w.player, "Zombie Biting", object())
        elif ev == "unbite": setattr(w.player, "Zombie Biting", None)
        elif ev == "open" and not w.altui.PanelOpen: w.altui.open()
        elif ev == "close" and w.altui.PanelOpen: w.altui.close()
        elif ev == "drag" and w.altui.PanelOpen: w.altui.drag(rng.uniform(-60, 60))
        elif ev == "newjodi":
            nj = fakes.Jodi(w); nj.loc = w.player.loc; nj.CharacterMovement.mode = w.player.CharacterMovement.mode
            if rng.random() < 0.5: w.player.destroyed = True
            w.player = nj; jodis.append(nj); ai = nj.Mesh.anim
        vel = {"rise": (0.0, 0.0, 400.0), "sink": (0.0, 0.0, -600.0), "dash": (900.0, 0.0, 0.0), "race": (rng.uniform(-2500, 2500), rng.uniform(-2500, 2500), 0.0)}.get(ev, (rng.uniform(-300, 300), 0.0, 0.0))
        tick(r, w, rng.randint(1, 40), vel=vel, yaw=rng.uniform(-180, 180))
        bad = [c for c in r.calls if c[0] == "accessed None"]
        assert not bad, (seed, log, bad[:2])
        assert rests_straight(r, w), (seed, log, w.player.Mesh.RelativeLocation, w.player.Mesh.RelativeRotation)
    # the end: she stops posing, lands, a second passes
    setattr(w.player, "Action Animation Name Current", "None"); ai.game_stop_all(); r.v["On"] = True
    setattr(w.player, "Zombie Biting", None); w.fly(False); w.player.game_landed(); tick(r, w, 400)
    if w.altui.PanelOpen: w.altui.close()                                # AltUI writes back what it saved, perhaps a leaning turn
    tick(r, w, 90); assert on_base(w.player), (seed, log, w.player.Mesh.RelativeLocation, w.player.Mesh.RelativeRotation); assert not r.me.tick_on
    assert at_rest(r, w, hair, top) == [], (seed, log, at_rest(r, w, hair, top))
    for j in jodis:                                                       # no living Jodi keeps our hang (a swapped-out one included;
        if not getattr(j, "destroyed", False):                            # a destroyed one takes its mesh / montages with it)
            assert not any(m.name == HANG for m in j.Mesh.anim.active), (seed, log, "hang left on an old Jodi")
        cuts = [e[1] for e in j.Mesh.anim.log if e[0] == "cut" and e[1] in started_in_flight]
        assert not cuts, (seed, log, "R19: game montage cut by the hang", cuts)
    assert not [c for c in r.calls if c[0] == "accessed None"]

# ---- test_torture2.py ----
"""Round 2's torture (from the independent review, 2026-12-12): random sequences incl. steering, camera, first person, attach, death, a new Jodi,
the Defaults button, falling; after the last landing every round-2 part is at rest too (camera arm, facing, tick, FreeTop)."""
# (his test_torture2.py started here; its imports are at the top, on_base / rests_straight are defined above)

HANG = "dyn:A_JF_Hang"

@pytest.mark.parametrize("seed", range(1000, 1024))
def test_rev(seed):
    rng = random.Random(seed)
    r, w = new(ClothFloat=rng.random() < 0.7, CamDist=rng.choice([1.0, 1.5]))
    hair = item(w, "Hair", "SKM_Hair_Bun_C", "/Game/Mod/Hairs/SK_Bun")
    ft = item(w, "FreeTop", "SkeletalMeshComponent", "/Game/Mod/FreeTop/Mesh/SK_FreeTop_A")
    w.by_class = dict(w.by_class); w.by_class["/Game/Mod/FreeTop/BP_FreeTop.BP_FreeTop_C"] = "FT"
    ai = w.player.Mesh.anim; log = []; jodis = [w.player]
    w.player.loc = (0.0, 0.0, 300.0)
    for step in range(50):
        ev = rng.choice(["fly", "fly", "fly", "land", "pose", "unpose", "knock", "other", "release", "lookoff", "lookon", "steer", "glued", "unglued",
                         "fp", "tp", "attach", "detach", "die", "revive", "newjodi", "cam", "keys", "fall", "defaults", "ragdoll", "unrag", "heels", "jump", "touch", "bite", "unbite", "open", "close", "teleport"])
        log.append(ev); j = w.player
        if ev == "fly": w.fly(True)
        elif ev == "land": w.fly(False)
        elif ev == "fall": j.CharacterMovement.mode = "MOVE_Falling"
        elif ev == "pose": setattr(j, "Action Animation Name Current", "Pose_Sit"); ai.game_pose("Pose_Sit")
        elif ev == "unpose": setattr(j, "Action Animation Name Current", "None"); ai.game_stop_all()
        elif ev == "knock": ai.game_knockdown(rng.choice(["Front", "Back"]))
        elif ev == "other" and isinstance(j.Mesh.pp, fakes.FakeABP): j.Mesh.pp.AExt = 0.37
        elif ev == "release" and isinstance(j.Mesh.pp, fakes.FakeABP) and j.Mesh.pp.AExt == 0.37: j.Mesh.pp.AExt = 0.0
        elif ev == "lookoff": r.v["On"] = False
        elif ev == "lookon": r.v["On"] = True
        elif ev == "steer": r.v["MouseSteer"] = not r.v["MouseSteer"]
        elif ev == "glued": r.v["CamFollow"] = 60.0
        elif ev == "unglued": r.v["CamFollow"] = 30.0
        elif ev == "fp": setattr(j, "is First Person View", True)
        elif ev == "tp": setattr(j, "is First Person View", False)
        elif ev == "attach": j.parent = object()
        elif ev == "detach": j.parent = None
        elif ev == "die": j.Health = 0.0
        elif ev == "revive": j.Health = 100.0
        elif ev == "ragdoll": j.Mesh.simulating, j.Mesh.attached = True, False; j.CharacterMovement.mode = "MOVE_None"
        elif ev == "unrag": j.Mesh.simulating, j.Mesh.attached = False, True
        elif ev == "heels": j.game_heels(rng.uniform(0.0, 12.0))
        elif ev == "jump" and j.CapsuleComponent.half > 60.0 and j.Mesh.attached: j.game_jump_start()
        elif ev == "touch": j.game_landed()
        elif ev == "bite": kept = (j, j.Mesh.RelativeLocation); setattr(j, "Zombie Biting", object())
        elif ev == "unbite" and getattr(j, "Zombie Biting") and j.Mesh.attached:            # Longer Grabs gives back the place it saved
            setattr(j, "Zombie Biting", None)
            if kept[0] is j: j.Mesh.RelativeLocation = kept[1]
        elif ev == "open" and not w.altui.PanelOpen: w.altui.open()
        elif ev == "close" and w.altui.PanelOpen and j.Mesh.attached: w.altui.close()
        elif ev == "teleport": j.loc = (j.loc[0] + 1.0e5, 0.0, 300.0)
        elif ev == "cam": w.cam_yaw = rng.uniform(-180, 180); w.cam_pitch = rng.uniform(-60, 60)
        elif ev == "keys": setattr(j, "Wanna Move", True); setattr(j, "Will Move", rng.random() < 0.5); setattr(j, "Input Vector Worldspace", (1.0, 0.0, 0.0))
        elif ev == "defaults": pass            # his page's Defaults button: not in the driver (the event stays so the random sequences are his)
        elif ev == "newjodi":
            nj = fakes.Jodi(w); nj.loc = j.loc; nj.CharacterMovement.mode = j.CharacterMovement.mode
            w.player = nj; jodis.append(nj); ai = nj.Mesh.anim
        tick(r, w, rng.randint(1, 40), vel=(rng.uniform(-300, 300) * rng.choice([1.0, 8.0]), 0.0, rng.choice([0.0, -300.0, 200.0])), yaw=rng.uniform(-180, 180))
        bad = [c for c in r.calls if c[0] == "accessed None"]
        assert not bad, (seed, log, bad[:2])
        assert rests_straight(r, w), (seed, log, w.player.Mesh.RelativeLocation, w.player.Mesh.RelativeRotation)
    j = w.player
    setattr(j, "Action Animation Name Current", "None"); ai.game_stop_all(); r.v["On"] = True; j.parent = None; j.Health = 100.0
    if isinstance(j.Mesh.pp, fakes.FakeABP) and j.Mesh.pp.AExt == 0.37: j.Mesh.pp.AExt = 0.0
    j.Mesh.simulating, j.Mesh.attached = False, True
    for x in jodis: setattr(x, "Zombie Biting", None)
    w.fly(False); j.game_landed(); tick(r, w, 60)
    if w.altui.PanelOpen: w.altui.close()
    tick(r, w, 60 * 11); assert on_base(j), (seed, log, j.Mesh.RelativeLocation, j.Mesh.RelativeRotation)
    out = []
    if r.v["Active"]: out.append("Active")
    if r.me.tick_on: out.append("tick still on")
    if r.v["CtrlOn"] or r.v["SteerOn"]: out.append("CtrlOn/SteerOn")
    if hair.inter.enabled is not None: out.append("hair override left")
    for k, x in enumerate(jodis):
        a = x.SpringArm
        if (a.bEnableCameraLag, a.CameraLagSpeed, a.CameraLagMaxDistance) != (True, 15.0, 0.0): out.append("jodi %d arm %r" % (k, (a.bEnableCameraLag, a.CameraLagSpeed, a.CameraLagMaxDistance)))
        if str(getattr(x, "Align Rotating Mode")) != "None": out.append("jodi %d mode %s" % (k, getattr(x, "Align Rotating Mode")))
        if any(m.name == HANG for m in x.Mesh.anim.active): out.append("jodi %d hang" % k)
        if isinstance(x.Mesh.pp, fakes.FakeABP) and x.Mesh.pp.AExt not in (0.0, 0.37): out.append("jodi %d AExt %r" % (k, x.Mesh.pp.AExt))
    if w.driver.owner is not None: out.append("footik paused")
    if ft in jodis[0].extra and ft.inter.enabled is not None: out.append("freetop override left")
    assert out == [], (seed, log[-12:], out)


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__], enabled=SLOW)
