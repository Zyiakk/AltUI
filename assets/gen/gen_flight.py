#!/usr/bin/env python3
"""Generates assets/47_flight.json: BP_AltUIFlight, the flight driver ("Jodi's body while she flies with AltUI's Fly": arms, legs, hips,
hair and clothes), and A_JF_Hang, the hang pose it plays as a montage. Origin: BenenG47's flight mod "Jodi's Flight" v0.12 (v0.08's sources in
internal design notes/); the graphs are his (jf_flight / jf_hips / jf_hold / jf_control / jf_tap / jf_float / jf_sleep
are his flight_bp ... sleep_bp, the model in flight_model / flight_core), unchanged except the names (jf_common) and what only the test mod
needed: the page, the SaveGame, the debug window, the Blueprint Loader row, the Mod table, the BPI_AltUIMod interface, the FreeTop special
case. Behaviour model: Task 1 (flight_model, compiled by flight_core.compile_model).
The pose media (assets/flight/: A_JF_Hang.fbx, A_JF_Hang_curves.json, hang_pose.json) are his, made by his Blender script: sources of a
collaborator, not reproducible from our scripts.
Bound to AltUI's manager (Task 3): the Manager variable (set at spawn), Load Values (the manager's Fly options -> the variables), Upright Rot (what the panel saves)."""
import hashlib, json, os
import jf_common as C
from jf_common import G, fn, cls, getv
from bpdsl import animimport, var, blueprint, E_ACTOR, param
import flight_model as FM
import jf_flight as flight_bp
import jf_hips as hips
import jf_hold as hold
import jf_float as float_
import jf_control as control
import jf_sleep as sleep
import jf_tap as tap

FLIGHT = C.BP_PATH; FLIGHT_CLASS = cls(FLIGHT)
HANG = C.ANIM
HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(HERE, "..", "flight")
ANIM_FBX = os.path.join(MEDIA, "A_JF_Hang.fbx")
FBX_REL = "flight/A_JF_Hang.fbx"                    # as bpgen resolves it: relative to the manifest's JSON (assets/)
CURVES = os.path.join(MEDIA, "A_JF_Hang_curves.json")

PARTS = [hips, hold, float_, control, sleep, tap]   # each: functions(), work_vars(), START / END hook names (optional)


def _calls(name, hooks):
    g = G(); ids = []
    for i, h in enumerate(hooks):
        g.n("c%d" % i, "call_self", function=h); ids.append("c%d" % i)
    if ids: g.chain("entry", *ids)
    return fn(name, graph=g)


def event_graph():
    """BeginPlay: Fly_reset, then the sleep part's wiring (asleep until she flies); Tick: FlightTick(min(dt, 0.1))."""
    g = G(); m = C.M(g)
    g.event("bp", E_ACTOR, "ReceiveBeginPlay"); g.n("rs", "call_self", function="Fly_reset"); g.chain("bp", "rs"); sleep.wire(g, "rs")
    g.event("tk", E_ACTOR, "ReceiveTick")
    g.n("ft", "call_self", function="FlightTick", inp={"dt": m("dtc", "FMin", A="@tk.DeltaSeconds", B="0.1")})
    g.chain("tk", "ft")
    return g


def manager_vars():
    return [var("Manager", "object:" + C.MGR)]      # BP_AltUIManager (set by the manager before its first Wake: next task)


# manager variable -> the driver's variable (AltUI's Options > Fly: flight_ui.py)
LOAD = [("FlyLook", "On"), ("FlyDoubleTap", "DoubleTap"), ("FlyMouseSteer", "MouseSteer"), ("FlyLooseness", "Looseness"),
        ("FlyLean", "LeanAll"), ("FlyHairFloat", "HairFloat"), ("FlyClothFloat", "ClothFloat")]


def f_load_values():
    """The manager's Fly... options -> the driver's variables (Apply Flight calls this, then Wake). Without a manager nothing changes."""
    g = G(); mg = getv(g, "gmg", "Manager")
    g.call("iv", C.K_SYS, "IsValid", inp={"Object": mg}); g.branch("bv", "@iv.ReturnValue"); seq = []
    for i, (src, dst) in enumerate(LOAD):
        g.get("r%d" % i, src, cls=C.MGR); g.link(mg[1:], "r%d.self" % i)
        g.set("w%d" % i, dst, inp={dst: "@r%d.%s" % (i, src)}); seq.append("w%d" % i)
    g.chain("entry", "bv", *seq)
    return fn("Load Values", graph=g)


def f_upright_rot():
    """Pure: the turn AltUI's panel saves when it opens (Open Panel -> JodiMeshRot) and writes back when it closes. Leaning or put
    straight by us (HipOn / HipPend): her upright turn (0, 0, HipYaw); otherwise `cur`, the mesh's own rotation."""
    g = G(); m = C.M(g)
    lean = m("ln", "BooleanOR", A=getv(g, "gon", "HipOn"), B=getv(g, "gpe", "HipPend"))
    up = m("up", "MakeRotator", Roll="0.0", Pitch="0.0", Yaw=getv(g, "gyw", "HipYaw"))
    g.call("sel", C.K_MATH, "SelectRotator", inp={"A": up, "B": "@entry.cur", "bPickA": lean}); g.link("sel.ReturnValue", "return.rot")
    return fn("Upright Rot", [param("cur", "struct:/Script/CoreUObject.Rotator")], [param("rot", "struct:/Script/CoreUObject.Rotator")], graph=g, pure=True)


def driver():
    fns, vs, starts, ends = [], [], [], ["HangStop"]
    for p in PARTS:
        fns += p.functions(); vs += p.work_vars()
        starts += getattr(p, "START", []); ends += getattr(p, "END", [])
    fns += [_calls("FlightStartMore", starts), _calls("FlightEndMore", ends), f_load_values(), f_upright_rot()]
    return flight_bp.actor(extra_functions=fns, extra_vars=vs + manager_vars(), graph=event_graph())


def build():
    return [animimport(HANG, C.FEMALE_SKEL, FBX_REL, fbx_sha1=hashlib.sha1(open(ANIM_FBX, "rb").read()).hexdigest(),
                       curves=json.load(open(CURVES, encoding="utf-8"))),
            driver()]


if __name__ == "__main__":
    from bpdsl import write
    write(os.path.join(HERE, "..", "47_flight.json"), build())
