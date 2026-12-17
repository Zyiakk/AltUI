"""Jodi's Flight - BP_JF_Flight, the one actor (started by the Blueprint Loader). Plan Task 5 (core), Tasks 6-8 add to it.

Every tick (FlightTick):
  Jodi = the player as Jodi. Flying = her movement mode is Flying (AltUI's Fly), she is alive (Health > 0) and attached to nothing.
  Nothing at all runs while she is not flying and no flight is running (no Ext write ever - FLIGHT_RULES R8).
  A flight starts (FlightStart): her post-process instance cast (BodyWatch), her mesh ticks after us, AltUI's Foot IK paused.
  Inputs In_* (velocity, yaw, the soles' gap to the floor below minus the hang pose's sole drop) -> Fly_step (the compiled model) ->
  the lift on the first frame near the floor -> Fly_ext_vals (the compiled Ext conversion) -> ExtWrite (THE only writer of AExt /
  Ext_<bone>: AExt = the model's blend, the 19 rotators copied).
  Ends (FlightEnd(reason)): 0 = landed and blended out (or a body without AltUI's ABP), 1 = no Jodi / gone, 2 = another writer took the
  Ext block (AExt or spine_01 no longer what we wrote - Jodi's Scoot, Longer Grabs): we stop writing and leave their values until the
  next flight. Every end: zeros written once (not for 2), Foot IK pause released.
Behaviour lives in flight_model / flight_extbp (compiled by flight_core) - this file only reads the game and copies values (R1).
"""
import json, os
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, vec, cls, obj, BP_PATH, E_SKM, E_NAV, E_CAPS, E_ACOMP, ZR
from bpdsl import blueprint, fn, param, var, K_GS, K_SYS, K_MATH, P_JODI, P_CPB, P_CB, E_ACTOR
import flight_core
import flight_model as FM
import flight_ext as FE
from jf_common import E_CMC
from jf_common import BODYSCALE, BS_AS, FOOTIK, MGR, EXT_BONES

HERE = os.path.dirname(os.path.abspath(__file__)); E_PC = "/Script/Engine.PlayerController"
FLIGHT_MEDIA = os.path.join(HERE, "..", "flight")      # the hang pose's media (A_JF_Hang.fbx, curves, hang_pose.json): a collaborator's sources


def sole_drop():
    """The hang pose's sole drop (cm, plan Task 3 measured on her mesh): assets/flight/hang_pose.json."""
    with open(os.path.join(FLIGHT_MEDIA, "hang_pose.json"), encoding="utf-8") as f:
        return float(json.load(f)["sole_drop_cm"])


def values():
    """The page values (FM.DEFAULTS) as actor variables with their defaults."""
    out = []
    for k, v in FM.DEFAULTS.items():
        if k == "DebugOn": continue                       # AltUI port: the test mod's debug window switch (the model never reads it)
        if k == "DoubleTap": v = False                    # AltUI default (Load Values sets the real value); Ben's DEFAULTS stay untouched
        out.append(var(k, "bool", default="true" if v else "false") if k in FM.BOOLS else var(k, "float", default=repr(float(v))))
    return out


def work_vars():
    o = "object:"
    return [var("Active", "bool", default="false"), var("Yielded", "bool", default="false"), var("Written", "bool", default="false"),
            var("LastAExt", "float"), var("LastSpRoll", "float"), var("FlABP", o + BODYSCALE), var("LastPP", o + "/Script/Engine.AnimInstance"),
            var("FlJodi", o + P_JODI), var("FootDriver", o + FOOTIK), var("PauseOK", "bool", default="false"),
            var("SoleDrop", "float", default=repr(sole_drop()))]


def _jodi(g):
    return getv(g, "gjod", "FlJodi")


def _flying(g, m, p, jodi):
    """Pure: Flying (AltUI's Fly), the page's "Flying look" on, alive, attached to nothing."""
    cmc = comp(g, p + "cm", jodi, "CharacterMovement")
    g.call(p + "isf", E_NAV, "IsFlying", inp={"self": cmc})
    g.get(p + "ghp", "Health", cls=P_CB); g.link(jodi[1:], p + "ghp.self")
    g.call(p + "par", E_ACTOR, "GetAttachParentActor", inp={"self": jodi})
    g.call(p + "vpar", K_SYS, "IsValid", inp={"Object": "@%spar.ReturnValue" % p})
    isf = m(p + "on", "BooleanAND", A="@%sisf.ReturnValue" % p, B=getv(g, p + "gon", "On"))   # "Flying look" off = all off (review 2)
    return m(p + "fly", "BooleanAND", A=isf,
             B=m(p + "fa", "BooleanAND", A=m(p + "alv", "Greater_FloatFloat", A="@%sghp.Health" % p, B="0.0"),
                 B=m(p + "nat", "Not_PreBool", A="@%svpar.ReturnValue" % p)))


def f_flight_tick():
    g = G(); m = M(g); dt = "@entry.dt"
    g.call("pc", K_GS, "GetPlayerCharacter", inp={"PlayerIndex": "0"})
    g.cast("cj", P_JODI, "@pc.ReturnValue", pure=False, miss="ignore")
    # second review 4: ANOTHER Jodi actor mid-flight (respawn / replacement): end the old flight on the old one first
    # (third review 4: on Active, not on the old one's validity - it may already be pending kill; FlightEnd guards every use of it)
    oj = getv(g, "goj", "FlJodi")
    g.branch("bsw", m("sw", "BooleanAND", A=getv(g, "gasw", "Active"), B=m("sw0", "NotEqual_ObjectObject", A="@cj.AsJodi", B=oj)))
    g.n("end2", "call_self", function="FlightEnd", inp={"reason": "1"})
    g.set("sj", "FlJodi", inp={"FlJodi": "@cj.AsJodi"})
    jodi = _jodi(g)
    g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bvj", "@vj.ReturnValue")
    g.n("mw", "call_self", function="MontageWatch")                  # every tick, flying or not (R20)
    g.branch("bgone", getv(g, "ga0", "Active")); g.n("end1", "call_self", function="FlightEnd", inp={"reason": "1"})
    g.set("sjn", "FlJodi", inp={"FlJodi": "None"})                    # after FlightEnd: it stops our hang on her (review 3)
    fly = _flying(g, m, "f", jodi)
    g.set("sfl", "In_flying", inp={"In_flying": m("ffl", "SelectFloat", A="1.0", B="0.0", bPickA=fly)})
    # yielded to another writer: nothing until she stops flying - or until they let go (second review 3): Longer Grabs / Jodi's
    # Scoot write AExt 1 while they run and leave it 0 when they end, so AExt ~0 while yielded = released -> a fresh FlightStart
    g.branch("byl", getv(g, "gyl", "Yielded")); g.branch("byf", fly); g.set("syl0", "Yielded", inp={"Yielded": "false"})
    yab = getv(g, "gyab", "FlABP"); g.call("vyab", K_SYS, "IsValid", inp={"Object": yab}); g.branch("byab", "@vyab.ReturnValue")
    g.get("gyax", "AExt", cls=BODYSCALE); g.link(yab[1:], "gyax.self")
    g.branch("brel", m("rel", "Less_FloatFloat", A="@gyax.AExt", B="0.001"))
    g.set("syl1", "Yielded", inp={"Yielded": "false"})
    # round 3: her body (a ragdoll still to put straight, a leaning place somebody may write back) is looked after whatever else goes on
    open_ = m("hgo", "BooleanOR", A=getv(g, "ghpe", "HipPend"), B=m("hgo2", "Greater_FloatFloat", A=getv(g, "ghwt", "HipWatch"), B="0.0"))
    g.branch("bhg", m("hg0", "BooleanOR", A=getv(g, "gahg", "Active"), B=open_)); g.n("hgd", "call_self", function="HipGuard")
    g.branch("bkeep", open_)                                           # still open on the ground: stay awake
    g.branch("bany", m("any", "BooleanOR", A=getv(g, "ga1", "Active"), B=fly))
    g.n("slp", "call_self", function="Sleep")                         # round 2 (P1): no flight -> the tick goes off
    import jf_tap                                                     # Flying look off, double tap on: awake in the air, only for Space
    g.branch("bli", jf_tap.listening(g, m, "l", jodi)); g.n("tpl", "call_self", function="TapAir")
    g.branch("bst", m("st", "BooleanAND", A=fly, B=m("nac", "Not_PreBool", A=getv(g, "ga2", "Active"))))
    g.n("fst", "call_self", function="FlightStart")
    # inputs
    g.set("sdt", "In_dt", inp={"In_dt": dt})
    g.call("vel", E_ACTOR, "GetVelocity", inp={"self": jodi}); g.call("bv", K_MATH, "BreakVector", inp={"InVec": "@vel.ReturnValue"})
    g.set("svx", "In_vx", inp={"In_vx": "@bv.X"}); g.set("svy", "In_vy", inp={"In_vy": "@bv.Y"}); g.set("svz", "In_vz", inp={"In_vz": "@bv.Z"})
    g.call("rot", E_ACTOR, "K2_GetActorRotation", inp={"self": jodi}); g.call("brt", K_MATH, "BreakRotator", inp={"InRot": "@rot.ReturnValue"})
    g.set("syw", "In_yaw", inp={"In_yaw": "@brt.Yaw"})
    # round 4 (P44): her top speed as AltUI has set it, and its Shift (x 3)
    g.get("gmf", "MaxFlySpeed", cls=E_CMC); g.link(comp(g, "cmx", jodi, "CharacterMovement")[1:], "gmf.self"); g.set("svm", "In_vmax", inp={"In_vmax": "@gmf.MaxFlySpeed"})
    g.call("pcn", K_GS, "GetPlayerController", inp={"PlayerIndex": "0"})
    g.call("kl", E_PC, "IsInputKeyDown", inp={"self": "@pcn.ReturnValue", "Key": "LeftShift"}); g.call("kr", E_PC, "IsInputKeyDown", inp={"self": "@pcn.ReturnValue", "Key": "RightShift"})
    g.set("ssh", "In_shift", inp={"In_shift": m("shf", "SelectFloat", A="1.0", B="0.0", bPickA=m("sho", "BooleanOR", A="@kl.ReturnValue", B="@kr.ReturnValue"))})
    g.call("isfal", E_NAV, "IsFalling", inp={"self": comp(g, "cmf", jodi, "CharacterMovement")})      # round 2: the landing (model: air)
    g.set("sfa", "In_falling", inp={"In_falling": m("fsfa", "SelectFloat", A="1.0", B="0.0", bPickA="@isfal.ReturnValue")})
    # round 3: first person (the game's view, or a camera pulled into her: TrueFPS) -> upright
    arm = getv(g, "garm", "CamArm"); g.call("varm", K_SYS, "IsValid", inp={"Object": arm})
    g.get("gtla", "TargetArmLength", cls="/Script/Engine.SpringArmComponent"); g.link(arm[1:], "gtla.self")
    g.get("gfpv", "is First Person View", cls=P_JODI); g.link(jodi[1:], "gfpv.self")
    g.branch("barm", "@varm.ReturnValue")
    g.set("sup", "In_upright", inp={"In_upright": m("upf", "SelectFloat", A="1.0", B="0.0", bPickA="@gfpv.is First Person View")})
    g.set("sup1", "In_upright", inp={"In_upright": m("upg", "SelectFloat", A="1.0", B=getv(g, "giu", "In_upright"), bPickA=m("upa", "Less_FloatFloat", A="@gtla.TargetArmLength", B="10.0"))})
    # a bite (she survives): her movement mode stays Flying (cpb.txt Align to Zombie), but her body is the grab's
    g.get("gzb", "Zombie Biting", cls=P_CPB); g.link(jodi[1:], "gzb.self"); g.call("vzb", K_SYS, "IsValid", inp={"Object": "@gzb.Zombie Biting"})
    g.set("sup2", "In_upright", inp={"In_upright": m("uph", "SelectFloat", A="1.0", B=getv(g, "giu2", "In_upright"), bPickA="@vzb.ReturnValue")})
    # the floor below her soles
    g.call("loc", E_ACTOR, "K2_GetActorLocation", inp={"self": jodi}); g.call("bl", K_MATH, "BreakVector", inp={"InVec": "@loc.ReturnValue"})
    cap = comp(g, "cap", jodi, "CapsuleComponent")
    g.call("hh", E_CAPS, "GetScaledCapsuleHalfHeight", inp={"self": cap})
    sole = m("sole", "Subtract_FloatFloat", A="@bl.Z", B="@hh.ReturnValue")
    start = m("tst", "MakeVector", X="@bl.X", Y="@bl.Y", Z=m("tsz", "Add_FloatFloat", A=sole, B="20.0"))
    end = m("ten", "MakeVector", X="@bl.X", Y="@bl.Y", Z=m("tez", "Subtract_FloatFloat", A=sole,      # round 4: sinking, the dive / drop must end in time (75 m/s = 100 m in 1.3 s)
                                                                B=m("tel", "SelectFloat", A="10000.0", B="300.0", bPickA=m("tes", "Less_FloatFloat", A=getv(g, "gvz", "In_vz"), B="-50.0"))))
    g.n("ign", "make_array", count=1, type="object:" + E_ACTOR, inp={"[0]": jodi})
    g.call("lt", K_SYS, "LineTraceSingle", inp={"Start": start, "End": end, "TraceChannel": "TraceTypeQuery1", "bTraceComplex": "false",
                                                "ActorsToIgnore": "@ign.Array", "DrawDebugType": "None", "bIgnoreSelf": "true",
                                                "TraceColor": "(R=1,G=0,B=0,A=1)", "TraceHitColor": "(R=0,G=1,B=0,A=1)", "DrawTime": "0.0"})
    g.call("bh", K_GS, "BreakHitResult", inp={"Hit": "@lt.OutHit"}); g.call("bhp", K_MATH, "BreakVector", inp={"InVec": "@bh.ImpactPoint"})
    gap = m("gap", "Subtract_FloatFloat", A=m("gap0", "Subtract_FloatFloat", A=sole, B="@bhp.Z"),
            B=m("gap1", "Multiply_FloatFloat", A=getv(g, "gsd", "SoleDrop"), B=getv(g, "ghg", "S_hang")))
    g.set("sgp", "In_floor_gap", inp={"In_floor_gap": m("gsel", "SelectFloat", A=gap, B="1000000000.0", bPickA="@lt.ReturnValue")})
    g.n("pin", "call_self", function="ReadPose")                     # In_posing / In_knock (Task 6)
    g.n("stp", "call_self", function="Fly_step")
    g.branch("blf", m("lf0", "Greater_FloatFloat", A=m("lfa", "Abs", A=getv(g, "glf", "S_lift")), B="0.00001"))      # + = lift, +- = the bob
    g.call("lft", E_ACTOR, "K2_AddActorWorldOffset", inp={"self": jodi, "DeltaLocation": m("lfv", "MakeVector", X="0.0", Y="0.0", Z=getv(g, "glf2", "S_lift")),
                                                         "bSweep": "true", "bTeleport": "false"})
    g.n("ql", "call_self", function="QuietLanding"); g.n("tpa", "call_self", function="TapAir")      # round 4 (tap_bp)
    g.n("xv", "call_self", function="Fly_ext_vals")
    g.n("bw", "call_self", function="BodyWatch")
    g.n("hip", "call_self", function="HipTick")                       # round 3: her whole body leans
    g.n("hh2", "call_self", function="HangHold")                     # Task 6
    g.n("flt", "call_self", function="FloatTick")                    # Task 7
    g.n("ctl", "call_self", function="ControlTick")                  # round 2: steering, movement in poses, camera
    g.n("xw", "call_self", function="ExtWrite")
    # over = not flying and (the model is done: blended out, upright, hair settled, landed - or attached to something / dead: at once)
    gonew = m("dn5", "BooleanOR", A="@fvpar.ReturnValue", B=m("dn6", "LessEqual_FloatFloat", A="@fghp.Health", B="0.0"))
    done = m("dn", "BooleanAND", A=m("nfl", "Not_PreBool", A=fly), B=m("dn0", "BooleanOR", A=m("dn1", "Less_FloatFloat", A=getv(g, "gal", "S_awake"), B="0.5"), B=gonew))
    g.branch("bdn", done); g.n("end0", "call_self", function="FlightEnd", inp={"reason": "0"})
    g.chain("entry", "cj", "bsw", "end2", "sj", "bvj", "mw", "sfl", "bhg", "hgd", "byl"); g.chain("bsw:else", "sj"); g.chain("cj:CastFailed", "bgone"); g.chain("bhg:else", "byl"); g.chain("byl:else", "bany", "bst", "fst", "jcp", "sdt"); g.chain("bany:else", "bli", "tpl"); g.chain("bli:else", "bkeep"); g.chain("bkeep:else", "slp"); g.chain("sjn", "slp")
    g.chain("bvj:else", "bgone", "end1", "sjn"); g.chain("bgone:else", "sjn")
    g.n("tpy", "call_self", function="TapAir"); g.chain("byl", "byf"); g.chain("byf:else", "syl0"); g.chain("byf", "tpy", "byab", "brel", "syl1"); g.chain("byab:else", "syl1")
    g.n("jcp", "call_self", function="JumpCapsule"); g.chain("bst:else", "jcp")
    g.chain("sdt", "svx", "svy", "svz", "syw", "svm", "ssh", "sfa", "sup", "barm", "sup1", "sup2", "lt", "sgp", "bw", "pin", "stp", "blf", "lft", "ql")   # BodyWatch before ReadPose (2nd review 5)
    g.chain("barm:else", "sup2"); g.chain("blf:else", "ql")
    g.chain("ql", "xv", "hip", "hh2", "flt", "ctl", "xw", "bdn", "end0", "tpa"); g.chain("bdn:else", "tpa")      # the last tick listens too (Flying look switched off in the air)
    return fn("FlightTick", [param("dt", "float")], graph=g)


def f_flight_start():
    g = G()
    jodi = _jodi(g); mesh = comp(g, "me", jodi, "Mesh")
    g.set("sa", "Active", inp={"Active": "true"}); g.set("sw", "Written", inp={"Written": "false"})
    g.set("slp", "LastPP", inp={"LastPP": "None"})                    # BodyWatch casts her instance this tick
    g.set("sab", "FlABP", inp={"FlABP": "None"})                      # review 4: never the last body's ABP
    g.n("rs", "call_self", function="Fly_reset")                       # review 1: from rest (after a yield the model kept alpha 1)
    g.call("vel", E_ACTOR, "GetVelocity", inp={"self": jodi}); g.call("bv", K_MATH, "BreakVector", inp={"InVec": "@vel.ReturnValue"})
    g.set("svx", "S_svx", inp={"S_svx": "@bv.X"}); g.set("svy", "S_svy", inp={"S_svy": "@bv.Y"}); g.set("svz", "S_svz", inp={"S_svz": "@bv.Z"})
    g.self_("me1"); g.call("pre", E_ACOMP, "AddTickPrerequisiteActor", inp={"self": mesh, "PrerequisiteActor": "@me1.self"})
    g.n("fp", "call_self", function="FootPause", inp={"on": "true"})
    g.n("fo", "call_self", function="FlightStartMore")               # Tasks 6-7 (hang, float)
    g.chain("entry", "sa", "sw", "slp", "sab", "rs", "svx", "svy", "svz", "pre", "fp", "fo")
    return fn("FlightStart", graph=g)


def f_jump_capsule():
    """Every flying tick (review 2026-12-13: not only at a flight's start - Fly again while her hair still settles is no new start for the tick)."""
    g = G(); jodi = _jodi(g)
    # round 4: flying out of a jump. The game made her capsule 60 for the jump (On Movement Falling Started) and gives the standing one back at the landing only: her
    # soles hung 30 cm below her capsule. The standing capsule now, her body eased to its height by the game's own `update mesh height`. Not while crouching.
    cap = comp(g, "cap", jodi, "CapsuleComponent"); g.call("chh", E_CAPS, "GetScaledCapsuleHalfHeight", inp={"self": cap}); m = M(g)
    g.get("gst", "Capsule Half Height Stand", cls=P_CPB); g.link(jodi[1:], "gst.self"); g.get("gas", "Player Action State", cls=P_CPB); g.link(jodi[1:], "gas.self")
    g.branch("bjc", m("jc", "BooleanAND", A=m("jc0", "Less_FloatFloat", A="@chh.ReturnValue", B=m("jc1", "Subtract_FloatFloat", A="@gst.Capsule Half Height Stand", B="0.5")),
                      B=m("jc2", "EqualEqual_NameName", A="@gas.Player Action State", B="Jump")))
    g.call("sch", E_CAPS, "SetCapsuleHalfHeight", inp={"self": cap, "HalfHeight": "@gst.Capsule Half Height Stand", "bUpdateOverlaps": "true"})
    g.n("smh", "set", var="Mesh height changing", cls=P_CPB, inp={"self": jodi, "Mesh height changing": "true"})
    g.branch("bfl", m("fl", "Greater_FloatFloat", A=getv(g, "gf", "In_flying"), B="0.5")); g.chain("entry", "bfl", "bjc", "sch", "smh")
    return fn("JumpCapsule", graph=g)


def f_body_watch():
    """Her post-process instance changed (flight start, an AltUI chip swap mid-flight): cast it again ONCE. A body without AltUI's
    ABP_BodyScale -> FlABP None: no writes, no error (the hang pose and hair still work)."""
    g = G(); m = M(g)
    mesh = comp(g, "me", _jodi(g), "Mesh")
    g.call("pp", E_SKM, "GetPostProcessInstance", inp={"self": mesh})
    g.branch("bch", m("ne", "NotEqual_ObjectObject", A="@pp.ReturnValue", B=getv(g, "glp", "LastPP")))
    g.set("slp", "LastPP", inp={"LastPP": "@pp.ReturnValue"})
    g.set("sw", "Written", inp={"Written": "false"})
    g.cast("cab", BODYSCALE, "@pp.ReturnValue", pure=False, miss="ignore")
    g.set("sab", "FlABP", inp={"FlABP": "@cab." + BS_AS}); g.set("snab", "FlABP", inp={"FlABP": "None"})
    g.chain("entry", "bch", "slp", "sw", "cab", "sab"); g.chain("cab:CastFailed", "snab")
    return fn("BodyWatch", graph=g)


def _ext_index():
    return {b: i for i, b in enumerate(FE.BONES)}


def f_ext_write():
    g = G(); m = M(g)
    g.branch("byl", getv(g, "gyl", "Yielded"))
    abp = getv(g, "gab", "FlABP")
    g.call("vab", K_SYS, "IsValid", inp={"Object": abp}); g.branch("bva", "@vab.ReturnValue")
    # another writer: AExt or spine_01 not what we wrote last
    g.get("gae", "AExt", cls=BODYSCALE); g.link(abp[1:], "gae.self")
    g.get("gs1", "Ext_spine_01", cls=BODYSCALE); g.link(abp[1:], "gs1.self")
    g.call("bs1", K_MATH, "BreakRotator", inp={"InRot": "@gs1.Ext_spine_01"})
    d1 = m("d1", "Greater_FloatFloat", A=m("d1a", "Abs", A=m("d1b", "Subtract_FloatFloat", A="@gae.AExt", B=getv(g, "gla", "LastAExt"))), B="0.001")
    d2 = m("d2", "Greater_FloatFloat", A=m("d2a", "Abs", A=m("d2b", "Subtract_FloatFloat", A="@bs1.Roll", B=getv(g, "gls", "LastSpRoll"))), B="0.01")
    g.branch("bot", m("ot", "BooleanAND", A=getv(g, "gwr", "Written"), B=m("ot0", "BooleanOR", A=d1, B=d2)))
    g.n("yld", "call_self", function="FlightEnd", inp={"reason": "2"})
    ids = []
    g.n("wa", "set", var="AExt", cls=BODYSCALE, inp={"self": abp, "AExt": getv(g, "gal", "S_alpha")}); ids.append("wa")
    ix = _ext_index()
    for b in EXT_BONES:
        i = ix[b]; comp_ = {}
        for pin, j in (("Pitch", 0), ("Yaw", 1), ("Roll", 2)):
            g.get("ge%s%d" % (pin, i), "S_ext")
            g.call("ag%s%d" % (pin, i), "/Script/Engine.KismetArrayLibrary", "Array_Get",
                   inp={"TargetArray": "@ge%s%d.S_ext" % (pin, i), "Index": str(3 * i + j)})
            comp_[pin] = "@ag%s%d.Item" % (pin, i)
        val = m("mr%d" % i, "MakeRotator", **comp_)
        g.n("w%d" % i, "set", var="Ext_" + b, cls=BODYSCALE, inp={"self": abp, "Ext_" + b: val}); ids.append("w%d" % i)
    g.set("sla", "LastAExt", inp={"LastAExt": getv(g, "gal2", "S_alpha")})
    g.get("gx2", "S_ext")
    g.call("ag2", "/Script/Engine.KismetArrayLibrary", "Array_Get", inp={"TargetArray": "@gx2.S_ext", "Index": str(3 * ix["spine_01"] + 2)})
    g.set("sls", "LastSpRoll", inp={"LastSpRoll": "@ag2.Item"})
    g.set("swr", "Written", inp={"Written": "true"})
    g.chain("byl:else", "bva", "bot", "yld"); g.chain("bot:else", *ids, "sla", "sls", "swr")
    g.chain("entry", "byl")
    return fn("ExtWrite", graph=g)


def f_ext_zero():
    g = G()
    abp = getv(g, "gab", "FlABP")
    g.call("vab", K_SYS, "IsValid", inp={"Object": abp}); g.branch("bva", "@vab.ReturnValue")
    ids = []
    g.n("za", "set", var="AExt", cls=BODYSCALE, inp={"self": abp, "AExt": "0.0"}); ids.append("za")
    for k, b in enumerate(EXT_BONES):
        v = "Ext_" + b; g.n("z%d" % k, "set", var=v, cls=BODYSCALE, inp={"self": abp, v: ZR}); ids.append("z%d" % k)
    g.set("sw", "Written", inp={"Written": "false"})
    g.chain("entry", "bva", *ids, "sw")
    return fn("ExtZero", graph=g)


def f_flight_end():
    """reason: 0 landed / blended out, 1 no Jodi, 2 another writer took the Ext block (their values stay)."""
    g = G(); m = M(g)
    g.branch("bac", getv(g, "gac", "Active"))                         # review 5: once per flight (a yield + the blend-out end in one tick)
    g.branch("b2", m("is2", "EqualEqual_IntInt", A="@entry.reason", B="2"))
    g.set("syl", "Yielded", inp={"Yielded": "true"})
    g.n("ez", "call_self", function="ExtZero")
    g.n("fp", "call_self", function="FootPause", inp={"on": "false"})
    g.n("fm", "call_self", function="FlightEndMore")                 # Tasks 6-7 (hang, float)
    g.set("sa", "Active", inp={"Active": "false"})
    g.chain("entry", "bac", "b2", "syl", "fp"); g.chain("b2:else", "ez", "fp"); g.chain("fp", "fm", "sa")
    return fn("FlightEnd", [param("reason", "int")], graph=g)


def f_foot_pause():
    """AltUI 3.2.0's public Foot IK pause (SetExternalOwner(self, feet, contact) / ClearExternalOwner(self))."""
    g = G()
    g.branch("bon", "@entry.on")
    # AltUI port: no search; the manager sets FootDriver to its Foot IK actor when it spawns this driver (BP_AltUIManager is compiled
    # before its FootIK variable exists, so the driver cannot read Manager.FootIK)
    fd = getv(g, "gfd", "FootDriver"); g.call("vfd", K_SYS, "IsValid", inp={"Object": fd}); g.branch("bfd", "@vfd.ReturnValue")
    g.self_("me1")
    g.call("se", FOOTIK, "SetExternalOwner", inp={"self": fd, "Owner": "@me1.self", "Feet": "true", "Contact": "true"})
    g.set("spk", "PauseOK", inp={"PauseOK": "@se.ok"})
    g.branch("bpk", getv(g, "gpk", "PauseOK"))
    fd2 = getv(g, "gfd2", "FootDriver"); g.call("vfd2", K_SYS, "IsValid", inp={"Object": fd2}); g.branch("bfd2", "@vfd2.ReturnValue")
    g.self_("me2"); g.call("ce", FOOTIK, "ClearExternalOwner", inp={"self": fd2, "Owner": "@me2.self"})
    g.set("spk0", "PauseOK", inp={"PauseOK": "false"})
    g.chain("entry", "bon", "bfd", "se", "spk")
    g.chain("bon:else", "bpk", "bfd2", "ce", "spk0"); g.chain("bfd2:else", "spk0")
    return fn("FootPause", [param("on", "bool")], graph=g)


def _stub_fn(name, params=()):
    """An empty function (filled by a later task)."""
    g = G(); return fn(name, list(params), graph=g)


def core_functions():
    return [f_flight_tick(), f_flight_start(), f_jump_capsule(), f_body_watch(), f_ext_write(), f_ext_zero(), f_flight_end(), f_foot_pause()]


def later_functions():
    """Tasks 6-8 replace these (same names)."""
    return [_stub_fn("ReadPose"), _stub_fn("HangHold"), _stub_fn("FloatTick"), _stub_fn("Sleep"), _stub_fn("ControlTick"), _stub_fn("QuietLanding"), _stub_fn("TapAir"), _stub_fn("FlightStartMore"), _stub_fn("FlightEndMore")]


def event_graph():
    g = G(); m = M(g)
    g.event("bp", E_ACTOR, "ReceiveBeginPlay"); g.n("rs", "call_self", function="Fly_reset"); g.chain("bp", "rs")
    g.event("tk", E_ACTOR, "ReceiveTick")
    g.n("ft", "call_self", function="FlightTick", inp={"dt": m("dtc", "FMin", A="@tk.DeltaSeconds", B="0.1")})
    g.chain("tk", "ft")
    return g


def actor(extra_functions=(), extra_vars=(), graph=None, interfaces=()):
    fns, vs = flight_core.compile_model()
    vv = {v["name"]: v for v in vs}
    for v in values() + work_vars() + list(extra_vars): vv[v["name"]] = v        # page defaults win over bare declarations
    byname = {f["name"]: f for f in core_functions() + later_functions()}
    for f in extra_functions: byname[f["name"]] = f
    return blueprint(BP_PATH, E_ACTOR, interfaces=list(interfaces), variables=list(vv.values()), functions=fns + list(byname.values()),
                     event_graph=graph or event_graph())
