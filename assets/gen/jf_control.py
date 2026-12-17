"""Jodi's Flight round 2 - controls and camera on BP_JF_Flight (plan Tasks 10 and 11; game facts: investigation R2-2 .. R2-5).

ControlTick()  (FlightTick, after FloatTick) flying -> SteerTick, MoveTick, CamTick; the first tick she is not flying -> ControlEnd.
SteerTick()    "Mouse steers her": the game's own alignment mode ("Align Rotating Mode" = Focus, looking at `moving focus`) held on a point
               ahead of the camera's yaw, so the game itself turns her (180 deg/s, eased). Taken only while the mode is None, given back only
               while it is still our Focus (an item, a climb, a grab of the game always wins). Rests while she poses: the camera can look around
               her. Near 180 deg the side she turns to is held (K24, no dithering).
MoveTick()     (a) a pose plays -> the game drops the held keys (Will Move false, P21): we add their direction; (b) steering: the game bends the path
               toward her own forward (Apply Move Input: Lerp(keys, forward, min(curve Forward Moving Alpha, 0.75))) -> the difference is added,
               so A / D strafe exactly sideways; (c) ClimbFollow > 0 and forward held: up / down with the camera's pitch
               (v0.10: up to CamLevel deg below level counts as level, then from 0 on to all of it straight down).
CamTick()      third person only. Round 4 (P41): Unreal's own camera lag depends on the frame time (2-4 cm jumps a frame at Shift speed) -> it is off
               while she flies and the trail is ours: Fly_cam_step (flight_model) -> the arm's TargetOffset, shortened by one trace where a wall is
               between her and the trail (the arm's own sweep starts at the trail's end). Plus the arm's length x CamDist. The game eases TargetArmLength to its own
               target every frame (FInterpTo, 4): what it would be without us (ArmA) is worked out from that, never saved.
CamBack()      TargetOffset as found, the lag switch back ON if we turned it off (the game itself pauses it for 2 s after a teleport): its own lag goes
               on from where our trail is, no step.
ControlEnd()   facing and camera given back (landing, Fly off, another writer, death, no Jodi).
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, E_SKM, E_ANIMI, E_NAV
from bpdsl import fn, var, K_GS, K_SYS, K_MATH, K_ARR, P_JODI, P_CPB, E_ACTOR, E_PAWN

E_ARM = "/Script/Engine.SpringArmComponent"; E_CTRL = "/Script/Engine.Controller"; E_SCENE = "/Script/Engine.SceneComponent"
MODE, FOCUS = "Align Rotating Mode", "moving focus"
END = ["ControlEnd"]


def work_vars():
    return [var("CtrlOn", "bool", default="false"), var("SteerOn", "bool", default="false"), var("SteerSide", "float"), var("FocusW", "struct:/Script/CoreUObject.Vector"),
            var("CamYaw", "float"), var("CamPitch", "float"), var("CamSaved", "bool", default="false"), var("SavedTO", "struct:/Script/CoreUObject.Vector"), var("CamWall", "float", default="1.0"),
            var("LagOff", "bool", default="false"), var("LenOK", "bool", default="false"), var("ArmA", "float"), var("ArmW", "float"),
            var("CamK", "float", default="1.0"), var("CamArm", "object:" + E_ARM)]


def _jv(g, id, name, cls_path):
    """Pure: one of her own variables."""
    j = getv(g, id + "j", "FlJodi"); g.get(id, name, cls=cls_path); g.link(j[1:], id + ".self"); return "@%s.%s" % (id, name)


def _arm(g, id): return getv(g, id, "CamArm")


def _our_focus(g, m, p, mode):
    """Pure: the mode is Focus AND still looks at the point we wrote last (the game uses Focus itself: critical hit, climb - review 3)."""
    return m(p + "b", "BooleanAND", A=m(p + "isf", "EqualEqual_NameName", A=mode, B="Focus"),
             B=m(p + "pt", "EqualEqual_VectorVector", A=_jv(g, p + "gf", FOCUS, P_CPB), B=getv(g, p + "gw", "FocusW"), ErrorTolerance="0.01"))


def _av(g, id, arm, name): g.get(id, name, cls=E_ARM); g.link(arm[1:], id + ".self"); return "@%s.%s" % (id, name)


def f_control_tick():
    g = G(); m = M(g)
    g.branch("bfl", m("fl", "Greater_FloatFloat", A=getv(g, "gfl", "In_flying"), B="0.5"))
    g.branch("bon", getv(g, "gon", "CtrlOn"))
    g.set("s0", "CtrlOn", inp={"CtrlOn": "true"}); g.set("s1", "SteerOn", inp={"SteerOn": "false"}); g.set("s2", "SteerSide", inp={"SteerSide": "0.0"})
    g.set("s3", "CamSaved", inp={"CamSaved": "false"}); g.set("s4", "LagOff", inp={"LagOff": "false"}); g.set("s5", "LenOK", inp={"LenOK": "false"})
    g.set("s6", "CamK", inp={"CamK": "1.0"})
    # her own camera's arm: the first one on her, by class (as Jodi's Scoot, tested in game: her class does not expose it to other mods)
    g.call("cs", E_ACTOR, "K2_GetComponentsByClass", inp={"self": getv(g, "gcj", "FlJodi"), "ComponentClass": E_ARM})
    g.call("cl", K_ARR, "Array_Length", inp={"TargetArray": "@cs.ReturnValue"}); g.branch("bcl", m("cl0", "Greater_IntInt", A="@cl.ReturnValue", B="0"))
    g.call("cgt", K_ARR, "Array_Get", inp={"TargetArray": "@cs.ReturnValue", "Index": "0"}); g.cast("cca", E_ARM, "@cgt.Item")
    g.set("s7", "CamArm", inp={"CamArm": "@cca.AsSpring Arm Component"}); g.set("s8", "CamArm", inp={"CamArm": "None"})
    g.call("pc", K_GS, "GetPlayerController", inp={"PlayerIndex": "0"}); g.call("vpc", K_SYS, "IsValid", inp={"Object": "@pc.ReturnValue"}); g.branch("bpc", "@vpc.ReturnValue")
    g.call("cr", E_CTRL, "GetControlRotation", inp={"self": "@pc.ReturnValue"}); g.call("cb", K_MATH, "BreakRotator", inp={"InRot": "@cr.ReturnValue"})
    g.set("scy", "CamYaw", inp={"CamYaw": "@cb.Yaw"}); g.set("scp", "CamPitch", inp={"CamPitch": "@cb.Pitch"})
    g.n("st", "call_self", function="SteerTick"); g.n("mv", "call_self", function="MoveTick"); g.n("ct", "call_self", function="CamTick")
    g.n("en", "call_self", function="ControlEnd")
    g.chain("entry", "bfl", "bon", "bpc", "scy", "scp", "st", "mv", "ct"); g.chain("bon:else", "s0", "s1", "s2", "s3", "s4", "s5", "s6", "bcl", "s7", "bpc"); g.chain("bcl:else", "s8", "bpc")
    g.chain("bfl:else", "en")
    return fn("ControlTick", graph=g)


def f_steer_tick():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    mode = _jv(g, "gmo", MODE, P_CPB)
    ours = m("ours", "BooleanAND", A=getv(g, "gso", "SteerOn"), B=_our_focus(g, m, "o", mode))
    g.set("sso", "SteerOn", inp={"SteerOn": ours})                                        # the game took the mode over -> no longer ours
    free = m("free", "BooleanOR", A=getv(g, "gso2", "SteerOn"), B=m("isn", "EqualEqual_NameName", A=mode, B="None"))
    want = m("want", "BooleanAND", A=m("w0", "BooleanAND", A=getv(g, "gms", "MouseSteer"), B=m("w1", "Less_FloatFloat", A=getv(g, "gpo", "In_posing"), B="0.5")), B=free)
    g.branch("bw", want)
    yaw = getv(g, "gyw", "In_yaw")
    d = m("dl", "NormalizeAxis", Angle=m("dl0", "Subtract_FloatFloat", A=getv(g, "gcy", "CamYaw"), B=yaw))
    big = m("big", "Greater_FloatFloat", A=m("bg0", "Abs", A=d), B="160.0")
    keep = m("kp", "BooleanAND", A=big, B=m("kp0", "NotEqual_FloatFloat", A=getv(g, "gsd", "SteerSide"), B="0.0"))
    g.branch("bkp", keep)
    g.set("ssd", "SteerSide", inp={"SteerSide": m("sg", "SelectFloat", A="1.0", B="-1.0", bPickA=m("sg0", "GreaterEqual_FloatFloat", A=d, B="0.0"))})
    aim = m("aim", "Add_FloatFloat", A=yaw, B=m("am1", "SelectFloat", A=m("am0", "Multiply_FloatFloat", A="150.0", B=getv(g, "gsd2", "SteerSide")), B=d, bPickA=big))
    g.call("loc", E_ACTOR, "K2_GetActorLocation", inp={"self": jodi})
    off = m("ofv", "MakeVector", X=m("ox", "Multiply_FloatFloat", A=m("ox0", "DegCos", A=aim), B="1000.0"),
            Y=m("oy", "Multiply_FloatFloat", A=m("oy0", "DegSin", A=aim), B="1000.0"), Z="0.0")
    m("fp", "Add_VectorVector", A="@loc.ReturnValue", B=off)
    g.n("sfo", "set", var=FOCUS, cls=P_CPB, inp={"self": jodi, FOCUS: getv(g, "gfw", "FocusW")})
    g.set("sfw", "FocusW", inp={"FocusW": "@fp.ReturnValue"}); g.branch("bth", getv(g, "gso3", "SteerOn"))                                           # already ours: the mode needs no write
    g.n("smo", "set", var=MODE, cls=P_CPB, inp={"self": jodi, MODE: "Focus"}); g.set("so1", "SteerOn", inp={"SteerOn": "true"})
    g.branch("bgv", getv(g, "gso4", "SteerOn"))
    g.n("smn", "set", var=MODE, cls=P_CPB, inp={"self": jodi, MODE: "None"}); g.set("so0", "SteerOn", inp={"SteerOn": "false"})
    g.chain("entry", "sso", "bw", "bkp", "sfw", "sfo", "bth"); g.chain("bkp:else", "ssd", "sfw"); g.chain("bth:else", "smo", "so1")
    g.chain("bw:else", "bgv", "smn", "so0")
    return fn("SteerTick", graph=g)


def f_move_tick():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    iv = _jv(g, "giv", "Input Vector Worldspace", P_JODI); wanna = _jv(g, "gwm", "Wanna Move", P_JODI); will = _jv(g, "gwl", "Will Move", P_CPB)
    g.branch("bwm", wanna)
    # (a) an AltUI pose plays: the game adds nothing (a montage of the game itself - drink, vent, ladder - keeps its lock on her: review 4)
    posing = getv(g, "gpo", "AltPose")
    g.branch("ba", m("a0", "BooleanAND", A=posing, B=m("a1", "Not_PreBool", A=will)))
    g.call("ma", E_PAWN, "AddMovementInput", inp={"self": jodi, "WorldDirection": iv, "ScaleValue": "1.0", "bForce": "false"})
    # (b) steering: undo the game's bend toward her own forward
    g.branch("bb", m("b0", "BooleanAND", A=getv(g, "gso", "SteerOn"), B=will))
    g.call("fwd", E_ACTOR, "GetActorForwardVector", inp={"self": jodi})
    mesh = comp(g, "me", jodi, "Mesh"); g.call("ai", E_SKM, "GetAnimInstance", inp={"self": mesh}); g.call("vai", K_SYS, "IsValid", inp={"Object": "@ai.ReturnValue"})
    g.branch("bai", "@vai.ReturnValue")
    g.call("fma", E_ANIMI, "GetCurveValue", inp={"self": "@ai.ReturnValue", "CurveName": "Forward Moving Alpha"})
    g.call("mb", E_PAWN, "AddMovementInput", inp={"self": jodi, "WorldDirection": m("bd", "Subtract_VectorVector", A=iv, B="@fwd.ReturnValue"),
                                                  "ScaleValue": m("bs", "FMin", A="@fma.ReturnValue", B="0.75"), "bForce": "false"})
    # (c) climb with the camera
    g.branch("bc", m("c0", "Greater_FloatFloat", A=getv(g, "gcf", "ClimbFollow"), B="0.0"))
    g.call("bi", K_MATH, "BreakVector", inp={"InVec": iv}); cy = getv(g, "gcy", "CamYaw")
    fk = m("fk", "FClamp", Value=m("fk0", "Add_FloatFloat", A=m("fk1", "Multiply_FloatFloat", A="@bi.X", B=m("fk2", "DegCos", A=cy)),
                                   B=m("fk3", "Multiply_FloatFloat", A="@bi.Y", B=m("fk4", "DegSin", A=cy))), Min="0.0", Max="1.0")
    cp = m("cpn", "NormalizeAxis", Angle=getv(g, "gcp", "CamPitch")); lv = getv(g, "gcl", "CamLevel")
    dn = m("dn", "FMax", A=m("dn0", "Subtract_FloatFloat", A=m("dn1", "Multiply_FloatFloat", A=cp, B="-1.0"), B=lv), B="0.0")                    # how far beyond the level zone she looks down
    eff = m("ef", "Subtract_FloatFloat", A=m("ef0", "FMax", A=cp, B="0.0"),
            B=m("ef1", "Multiply_FloatFloat", A=dn, B=m("ef2", "Divide_FloatFloat", A="90.0", B=m("ef3", "Subtract_FloatFloat", A="90.0", B=lv))))
    cz = m("cz", "Multiply_FloatFloat", A=m("cz0", "Multiply_FloatFloat", A=getv(g, "gcf2", "ClimbFollow"), B=m("cz1", "DegSin", A=eff)), B=fk)
    g.call("mc", E_PAWN, "AddMovementInput", inp={"self": jodi, "WorldDirection": "(X=0.0,Y=0.0,Z=1.0)", "ScaleValue": cz, "bForce": "false"})
    g.chain("entry", "bwm", "ba", "ma", "bc", "mc"); g.chain("ba:else", "bb", "bai", "mb", "bc"); g.chain("bb:else", "bc"); g.chain("bai:else", "bc")
    return fn("MoveTick", graph=g)


def f_cam_tick():
    g = G(); m = M(g); arm = _arm(g, "gar")
    g.call("va", K_SYS, "IsValid", inp={"Object": arm}); g.branch("bva", "@va.ReturnValue")
    cur = _av(g, "gtl", arm, "TargetArmLength")
    g.branch("bfp", m("fp", "BooleanOR", A=_jv(g, "gfp", "is First Person View", P_JODI), B=m("fp0", "Less_FloatFloat", A=cur, B="10.0")))
    g.set("sl0", "LenOK", inp={"LenOK": "false"})
    g.n("cbk", "call_self", function="CamBack")                                                       # first person: the game's own camera
    g.branch("bsv", getv(g, "gsv", "CamSaved"))
    lag = _av(g, "glg", arm, "bEnableCameraLag")
    g.set("scl", "S_cgl", inp={"S_cgl": m("cgl", "SelectFloat", A=_av(g, "gls", arm, "CameraLagSpeed"), B="60.0", bPickA=lag)})
    g.set("scm", "S_cgm", inp={"S_cgm": _av(g, "glm", arm, "CameraLagMaxDistance")}); g.n("crs", "call_self", function="Fly_cam_reset")
    g.set("sto", "SavedTO", inp={"SavedTO": _av(g, "gto", arm, "TargetOffset")}); g.set("ssv", "CamSaved", inp={"CamSaved": "true"})
    g.branch("bof", _av(g, "glg2", arm, "bEnableCameraLag"))                                           # (also when the game ends its own pause mid-flight)
    g.n("wl0", "set", var="bEnableCameraLag", cls=E_ARM, inp={"self": arm, "bEnableCameraLag": "false"}); g.set("so1", "LagOff", inp={"LagOff": "true"})
    g.n("cst", "call_self", function="Fly_cam_step")
    trail = m("tr", "MakeVector", X=getv(g, "gcx", "S_cmx"), Y=getv(g, "gcyy", "S_cmy"), Z=getv(g, "gcz", "S_cmz"))
    n = m("trn", "VSize", A=trail); g.set("sw1", "CamWall", inp={"CamWall": "1.0"})
    g.branch("btr", m("trl", "Greater_FloatFloat", A=n, B="8.0"))                                      # nothing to look for within her own capsule
    g.call("alo", E_SCENE, "K2_GetComponentLocation", inp={"self": arm})
    # (a ball a little bigger than the arm's own 10 cm one, not a line: a wall at a shallow angle or a door's edge left the arm's ball inside it = arm length 0, the camera on her for a moment)
    far = m("far", "Add_VectorVector", A="@alo.ReturnValue", B=trail)
    g.n("ign", "make_array", count=1, type="object:" + E_ACTOR, inp={"[0]": getv(g, "gjw", "FlJodi")})
    g.call("lt", K_SYS, "SphereTraceSingle", inp={"Start": "@alo.ReturnValue", "End": far, "Radius": "13.0", "TraceChannel": "TraceTypeQuery2", "bTraceComplex": "false",
                                                  "ActorsToIgnore": "@ign.Array", "DrawDebugType": "None", "bIgnoreSelf": "true",
                                                  "TraceColor": "(R=1,G=0,B=0,A=1)", "TraceHitColor": "(R=0,G=1,B=0,A=1)", "DrawTime": "0.0"})
    g.branch("bht", "@lt.ReturnValue"); g.call("bh", K_GS, "BreakHitResult", inp={"Hit": "@lt.OutHit"})
    dist = m("hd", "VSize", A=m("hd0", "Subtract_VectorVector", A="@bh.Location", B="@alo.ReturnValue"))
    g.set("sw2", "CamWall", inp={"CamWall": m("hw", "FClamp", Value=m("hw0", "Divide_FloatFloat", A=dist, B=n), Min="0.0", Max="1.0")})
    g.n("wto", "set", var="TargetOffset", cls=E_ARM, inp={"self": arm, "TargetOffset": m("tof", "Add_VectorVector", A=getv(g, "gst", "SavedTO"),
                                                          B=m("tof0", "Multiply_VectorFloat", A=trail, B=getv(g, "gcw", "CamWall")))})
    # distance
    cd = getv(g, "gcd", "CamDist"); ck = getv(g, "gck", "CamK"); dt = getv(g, "gdt", "In_dt")
    g.branch("bds", m("ds", "BooleanOR", A=m("ds0", "Greater_FloatFloat", A=m("ds1", "Abs", A=m("ds2", "Subtract_FloatFloat", A=cd, B="1.0")), B="0.002"),
                      B=m("ds3", "Greater_FloatFloat", A=m("ds4", "Abs", A=m("ds5", "Subtract_FloatFloat", A=ck, B="1.0")), B="0.002")))
    g.set("sl1", "LenOK", inp={"LenOK": "false"}); g.set("sk1", "CamK", inp={"CamK": "1.0"})
    k = m("k4", "FMin", A=m("k40", "Multiply_FloatFloat", A=dt, B="4.0"), B="1.0")
    g.set("sck", "CamK", inp={"CamK": m("ckn", "Lerp", A=ck, B=cd, Alpha=k)})
    g.branch("blo", getv(g, "glo", "LenOK")); g.set("sa0", "ArmA", inp={"ArmA": cur})
    # the game moved the length since our write -> its own undisturbed length moved the same step; untouched = no easing now: keep ours
    g.branch("bmv", m("mv", "Greater_FloatFloat", A=m("mv0", "Abs", A=m("mv1", "Subtract_FloatFloat", A=cur, B=getv(g, "gaw", "ArmW"))), B="0.0001"))
    a1 = m("a1", "Add_FloatFloat", A=cur, B=m("a2", "Multiply_FloatFloat", A=m("a3", "Subtract_FloatFloat", A=getv(g, "gaa", "ArmA"), B=getv(g, "gaw2", "ArmW")),
                                              B=m("a4", "Subtract_FloatFloat", A="1.0", B=k)))
    g.set("sa1", "ArmA", inp={"ArmA": m("a5", "FClamp", Value=a1, Min="20.0", Max="800.0")})
    g.set("saw", "ArmW", inp={"ArmW": m("w", "Multiply_FloatFloat", A=getv(g, "gaa2", "ArmA"), B=getv(g, "gck2", "CamK"))})
    g.n("wtl", "set", var="TargetArmLength", cls=E_ARM, inp={"self": arm, "TargetArmLength": getv(g, "gaw3", "ArmW")}); g.set("sl2", "LenOK", inp={"LenOK": "true"})
    g.chain("entry", "bva", "bfp", "sl0", "cbk"); g.chain("bfp:else", "bsv", "bof"); g.chain("bsv:else", "scl", "scm", "crs", "sto", "ssv", "bof")
    g.chain("bof", "wl0", "so1", "cst"); g.chain("bof:else", "cst", "sw1", "btr", "lt", "bht", "sw2", "wto", "bds"); g.chain("btr:else", "wto"); g.chain("bht:else", "wto")
    g.chain("bds:else", "sl1", "sk1"); g.chain("bds", "sck", "blo", "bmv", "sa1", "saw"); g.chain("blo:else", "sa0", "saw"); g.chain("bmv:else", "saw")
    g.chain("saw", "wtl", "sl2")
    return fn("CamTick", graph=g)


def f_control_end():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    g.branch("bon", getv(g, "gon", "CtrlOn")); g.set("s0", "CtrlOn", inp={"CtrlOn": "false"})
    g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bvj", "@vj.ReturnValue")
    g.branch("bst", m("st", "BooleanAND", A=getv(g, "gso", "SteerOn"), B=_our_focus(g, m, "o", _jv(g, "gmo", MODE, P_CPB))))
    g.n("smn", "set", var=MODE, cls=P_CPB, inp={"self": jodi, MODE: "None"}); g.set("so0", "SteerOn", inp={"SteerOn": "false"})
    g.n("cbk", "call_self", function="CamBack")
    g.chain("entry", "bon", "s0", "bvj", "bst", "smn", "so0", "cbk"); g.chain("bst:else", "so0")
    return fn("ControlEnd", graph=g)


def f_cam_back():
    g = G(); m = M(g); arm = _arm(g, "gar"); g.call("va", K_SYS, "IsValid", inp={"Object": arm})
    g.branch("bva", m("vs", "BooleanAND", A="@va.ReturnValue", B=getv(g, "gsv", "CamSaved")))
    g.n("wto", "set", var="TargetOffset", cls=E_ARM, inp={"self": arm, "TargetOffset": getv(g, "gst", "SavedTO")}); g.set("scs", "CamSaved", inp={"CamSaved": "false"})
    g.branch("bof", getv(g, "gof", "LagOff")); g.n("wl1", "set", var="bEnableCameraLag", cls=E_ARM, inp={"self": arm, "bEnableCameraLag": "true"})
    g.set("slo", "LagOff", inp={"LagOff": "false"})
    g.chain("entry", "bva", "wto", "scs", "bof", "wl1", "slo")
    return fn("CamBack", graph=g)


def f_mode_changed():
    """Her movement mode's own signal: not flying any more -> facing and camera are hers again BEFORE anyone else reads them (review 1:
    Jodi's Scoot attaches her, sets the mode to None and then saves her camera as "her own")."""
    from jf_flight import _flying
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi"); g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bvj", "@vj.ReturnValue")
    g.branch("bon", getv(g, "gon", "CtrlOn")); g.branch("bfl", _flying(g, m, "f", jodi))
    g.n("ce", "call_self", function="ControlEnd"); g.n("wk", "call_self", function="Wake")
    # round 3: attached or movement switched off = somebody takes her: her body upright in this same frame (Fly off = Falling / Walking: it eases back)
    # (read as "not flying, falling, walking or swimming": the mode itself is an enum pin)
    cm = comp(g, "cmm", jodi, "CharacterMovement"); on = None
    for i, f in enumerate(("IsFlying", "IsFalling", "IsMovingOnGround", "IsSwimming")):
        g.call("md%d" % i, E_NAV, f, inp={"self": cm}); x = "@md%d.ReturnValue" % i; on = x if on is None else m("mo%d" % i, "BooleanOR", A=on, B=x)
    g.call("pa", E_ACTOR, "GetAttachParentActor", inp={"self": jodi}); g.call("vpa", K_SYS, "IsValid", inp={"Object": "@pa.ReturnValue"})
    g.branch("bto", m("tko", "BooleanOR", A="@vpa.ReturnValue", B=m("tk0", "Not_PreBool", A=on)))
    g.n("hto", "call_self", function="HipTakeOver")
    g.chain("entry", "bvj", "bto", "hto", "bon", "bfl", "wk"); g.chain("bto:else", "bon"); g.chain("bfl:else", "ce", "wk"); g.chain("bon:else", "wk")
    return fn("ModeChanged", graph=g)


def functions():
    return [f_mode_changed(), f_control_tick(), f_steer_tick(), f_move_tick(), f_cam_tick(), f_cam_back(), f_control_end()]
