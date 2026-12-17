"""Jodi's Flight round 3 - her hips lean (plan Task 7, spec 4.1 / 4.6 / 6): her whole body turns about her pelvis = her Mesh component on her
capsule. The angles come from the model (S_hip_pitch + = forward, S_hip_roll + = to her right); this file only carries them to the game and back.

HipTick()     FlightTick, after Fly_step. Leaning: rotation = her own turn (yaw only) composed with the lean in the CAPSULE's frame (GRABS_RULES R28,
              the signs of Longer Grabs' ApplyOffsets: forward = -Pitch, right = +Roll); place = base + (base turn x pelvis) - (new turn x pelvis),
              so her pelvis stays where it is. Not leaning = no write at all.
              The base is never a value we wrote: her turn (HipYaw) follows AltUI's mouse turning, her height (HipBaseZ) follows the game's
              `mesh position z` (heels; `update mesh height` reads our value back while it eases, so we ease ourselves at its speed, 5) and the
              capsule growing back at a landing. Our actor ticks after hers, her mesh after ours.
              Round 4: S_drop (cm) lowers her whole body at the landing (her soles on the real floor), with or without a lean. Past 90 deg Unreal turns yaw / roll
              by 180 when it stores the turn: we only ever compare what we read back with what we read back after our own write.
HipStraight()   upright on the base, in this frame (a lean that has run out, every flight end). A ragdoll / a dead her is not touched: HipPend.
HipTakeOver() somebody else gets her (mode None, attached, first person, a teleport): HipStraight + the lean starts from 0 again when she flies.
              Who saved her leaning place just before (Jodi's Scoot, Longer Grabs) writes it back later: HipWatch looks after her until WATCH s after they let go.
HipGuard()    every tick while something is open (flying, HipPend, HipWatch): puts her straight once a ragdoll is back on its capsule.
AltUI port (one change to his part): HipGuard's panel half is gone (PanelSeen / PanelYaw, the reading of the manager's `PanelOpen`). In the
original the driver had to look after AltUI's panel from outside; now the manager asks the driver when the panel opens: Open Panel saves
`Upright Rot` (jf: HipOn / HipPend -> (0, 0, HipYaw), else the mesh's own rotation) as JodiMeshRot, so Close Panel writes the upright
turn back, also a LEANING one, also long after the landing. The manager is the actor's `Manager` variable (set at spawn), no longer searched
for with GetActorOfClass (HipStart / TapFire / FootPause).
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, E_SKM, E_CAPS, ROT, VEC
from bpdsl import fn, var, K_SYS, K_MATH, K_GS, P_JODI, P_CPB, P_CB, E_ACTOR
from jf_common import MGR

E_SC = "/Script/Engine.SceneComponent"; E_PRIM = "/Script/Engine.PrimitiveComponent"
START = ["HipStart"]; END = ["HipStraight"]
MIN = "0.01"                 # deg: below this she is upright
UP = "0.5"                   # deg: a turn read back with less tilt than this is an upright one
GAME_SPEED = "5.0"           # the game's FInterpTo speed for her height
WATCH = "3.0"                # s: Jodi's Scoot writes her saved place for 0.5 s after the get-off
DEAD_WAIT = "0.3"            # s: dead but no ragdoll after this -> straight again


def work_vars():
    return [var("HipOn", "bool", default="false"), var("HipStop", "bool", default="false"), var("HipPend", "bool", default="false"), var("HipPendT", "float"), var("HipWatch", "float"),
            var("HipOwner", "object:" + P_JODI), var("HipYaw", "float"), var("HipX", "float"), var("HipY", "float"), var("HipBaseZ", "float"),
            var("HipGoalZ", "float"), var("HipGameZ", "float"), var("HipCap", "float"), var("HipPel", VEC), var("HipLastRot", ROT), var("HipLoc", VEC), var("HipLocOK", "bool"),
            ]


def _mesh(g, id="me"): return comp(g, id, getv(g, id + "j", "FlJodi"), "Mesh")
def _prop(g, id, who, name, cls): g.get(id, name, cls=cls); g.link(who[1:], id + ".self"); return "@%s.%s" % (id, name)


def _free(g, m, mesh, p="ok"):
    """Pure: her mesh hangs on its capsule and does not simulate (GRABS_RULES R27)."""
    g.call(p + "s", E_PRIM, "IsSimulatingPhysics", inp={"self": mesh, "BoneName": "None"}); g.call(p + "a", E_SC, "GetAttachParent", inp={"self": mesh})
    g.call(p + "v", K_SYS, "IsValid", inp={"Object": "@%sa.ReturnValue" % p})
    return m(p, "BooleanAND", A=m(p + "n", "Not_PreBool", A="@%ss.ReturnValue" % p), B="@%sv.ReturnValue" % p)


def _rot(g, mesh, p):
    """Pure: (Yaw pin, "is upright" pin, the rotator) of her mesh's turn on her capsule."""
    m = M(g); r = _prop(g, p + "r", mesh, "RelativeRotation", E_SC); g.call(p + "b", K_MATH, "BreakRotator", inp={"InRot": r})
    up = m(p + "u", "Less_FloatFloat", A=m(p + "u0", "Add_FloatFloat", A=m(p + "u1", "Abs", A="@%sb.Pitch" % p), B=m(p + "u2", "Abs", A="@%sb.Roll" % p)), B=UP)
    return "@%sb.Yaw" % p, up, r


def _lean(g, m):
    return m("ln", "Add_FloatFloat", A=m("ln0", "Abs", A=getv(g, "glp", "S_hip_pitch")), B=m("ln2", "Add_FloatFloat", A=m("ln1", "Abs", A=getv(g, "glr", "S_hip_roll")), B=m("ln3", "Abs", A=getv(g, "gld", "S_drop"))))


def f_start():
    """FlightStart: AltUI's manager looked up once per flight."""
    g = G(); g.set("s0", "HipStop", inp={"HipStop": "false"}); g.set("s1", "HipLocOK", inp={"HipLocOK": "false"})
    g.self_("me"); g.call("pre", E_ACTOR, "AddTickPrerequisiteActor", inp={"self": "@me.self", "PrerequisiteActor": getv(g, "gj", "FlJodi")})
    g.chain("entry", "s0", "s1", "pre"); return fn("HipStart", graph=g)


def f_guard():
    g = G(); m = M(g)
    mesh = _mesh(g)
    # a ragdoll / a dead her we could not put straight
    g.branch("bpe", getv(g, "gpe", "HipPend"))
    g.branch("bow", m("ow", "NotEqual_ObjectObject", A=getv(g, "gjo", "FlJodi"), B=getv(g, "gow", "HipOwner")))
    g.set("sp0", "HipPend", inp={"HipPend": "false"})                                       # another Jodi: nothing left to put straight
    g.branch("bok", _free(g, m, mesh))
    g.set("spt", "HipPendT", inp={"HipPendT": m("pt", "Add_FloatFloat", A=getv(g, "gpt", "HipPendT"), B=getv(g, "gdt", "In_dt"))})
    g.branch("bal", m("al", "BooleanOR", A=m("al0", "Greater_FloatFloat", A=_prop(g, "ghp", getv(g, "gjh", "FlJodi"), "Health", P_CB), B="0.0"),
                      B=m("al1", "Greater_FloatFloat", A=getv(g, "gpt2", "HipPendT"), B=DEAD_WAIT)))
    g.n("wr", "call_self", function="HipWriteBase"); g.set("sp1", "HipPend", inp={"HipPend": "false"})
    # taken over while she leaned: they may write her leaning place back when they let her go
    jodi = getv(g, "gjw", "FlJodi"); g.branch("bwa", m("wa", "Greater_FloatFloat", A=getv(g, "ghw", "HipWatch"), B="0.0"))
    g.call("par", E_ACTOR, "GetAttachParentActor", inp={"self": jodi}); g.call("vpar", K_SYS, "IsValid", inp={"Object": "@par.ReturnValue"})
    g.call("vzb", K_SYS, "IsValid", inp={"Object": _prop(g, "gzb", jodi, "Zombie Biting", P_CPB)})
    g.branch("bbu", m("bu", "BooleanOR", A=getv(g, "ghow", "HipOn"), B=m("bu0", "BooleanOR", A="@vpar.ReturnValue", B="@vzb.ReturnValue")))          # still theirs / leaning: HipTick
    g.set("swa", "HipWatch", inp={"HipWatch": m("wa1", "Subtract_FloatFloat", A=getv(g, "ghw2", "HipWatch"), B=getv(g, "gdw", "In_dt"))})
    g.call("blw", K_MATH, "BreakVector", inp={"InVec": _prop(g, "grlw", mesh, "RelativeLocation", E_SC)}); _, upw, _ = _rot(g, mesh, "cw")
    off = m("of", "Greater_FloatFloat", A=m("of0", "Add_FloatFloat", A=m("of1", "Abs", A=m("of2", "Subtract_FloatFloat", A="@blw.X", B=getv(g, "ghx", "HipX"))),
                                           B=m("of3", "Abs", A=m("of4", "Subtract_FloatFloat", A="@blw.Y", B=getv(g, "ghyy", "HipY")))), B="0.1")
    g.branch("bof", m("of5", "BooleanAND", A=_free(g, m, mesh, "ow1"), B=m("of6", "BooleanOR", A=off, B=m("of7", "Not_PreBool", A=upw))))
    gzw = _prop(g, "gzw", jodi, "mesh position z", P_CPB)
    g.set("wz0", "HipBaseZ", inp={"HipBaseZ": gzw}); g.set("wz1", "HipGoalZ", inp={"HipGoalZ": gzw}); g.set("wz2", "HipGameZ", inp={"HipGameZ": gzw}); g.n("wrw", "call_self", function="HipWriteBase")
    g.call("hhw", E_CAPS, "GetScaledCapsuleHalfHeight", inp={"self": comp(g, "capw", jodi, "CapsuleComponent")}); g.set("wz3", "HipCap", inp={"HipCap": "@hhw.ReturnValue"})
    g.call("vj", K_SYS, "IsValid", inp={"Object": getv(g, "gj", "FlJodi")}); g.branch("bvj", "@vj.ReturnValue")
    g.chain("entry", "bvj", "bwa", "bbu"); g.chain("bwa:else", "bpe"); g.chain("bbu:else", "swa", "bof", "wz0", "wz1", "wz2", "wz3", "wrw", "bpe"); g.chain("bbu", "bpe"); g.chain("bof:else", "bpe")
    g.chain("bpe", "bow", "sp0"); g.chain("bow:else", "bok", "spt", "bal", "wr", "sp1")
    return fn("HipGuard", graph=g)


def f_height():
    """HipBaseZ / HipGoalZ follow what the game did to her height since last time (every write of ours comes after this)."""
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    gz = _prop(g, "gmz", jodi, "mesh position z", P_CPB); chg = _prop(g, "gch", jodi, "Mesh height changing", P_CPB)
    g.call("hh", E_CAPS, "GetScaledCapsuleHalfHeight", inp={"self": comp(g, "cap", jodi, "CapsuleComponent")})
    # her height = the game's `mesh position z`; eased like the game, at once when the game does it at once. Her capsule: the jump makes it smaller and lifts her mesh, the
    # landing gives both back (On Movement Landed: shift + Set Mesh Height eased); standing up sets both at once (Change Crouch State) - the new height wins there
    g.branch("bgz", m("gz1", "NotEqual_FloatFloat", A=gz, B=getv(g, "ggz", "HipGameZ"))); g.set("f2", "HipGameZ", inp={"HipGameZ": gz}); g.set("f3", "HipGoalZ", inp={"HipGoalZ": gz})
    g.set("f3c", "HipGoalZ", inp={"HipGoalZ": m("gz2", "SelectFloat", A=gz, B=getv(g, "gg4", "HipGoalZ"), bPickA=chg)})
    g.branch("bch", chg); g.set("f4", "HipBaseZ", inp={"HipBaseZ": getv(g, "gg2", "HipGoalZ")})
    grow = m("ca2", "Subtract_FloatFloat", A=getv(g, "ghc2", "HipCap"), B="@hh.ReturnValue"); g.branch("bca", m("ca", "Greater_FloatFloat", A=m("ca0", "Abs", A=grow), B="0.1"))
    g.set("f5", "HipBaseZ", inp={"HipBaseZ": m("ca1", "Add_FloatFloat", A=getv(g, "gbz", "HipBaseZ"), B=grow)})
    g.set("f5g", "HipGoalZ", inp={"HipGoalZ": m("ca3", "Add_FloatFloat", A=getv(g, "gg5", "HipGoalZ"), B=grow)})
    g.set("f6", "HipCap", inp={"HipCap": "@hh.ReturnValue"})
    g.chain("entry", "bca", "f5", "f5g", "f6", "bgz"); g.chain("bca:else", "bgz")
    g.chain("bgz", "f2", "f3", "bch", "f3c"); g.chain("bch:else", "f4", "f3c"); g.chain("bgz:else", "f3c"); return fn("HipHeight", graph=g)


def f_write_base():
    """Her mesh exactly on its base (as the game and AltUI left it, plus what they changed since)."""
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    chg = _prop(g, "gch", jodi, "Mesh height changing", P_CPB)                              # the game is still easing: it goes on from here
    z = m("z", "SelectFloat", A=getv(g, "gbz", "HipBaseZ"), B=getv(g, "ggz", "HipGoalZ"), bPickA=chg)
    g.call("w", E_SC, "K2_SetRelativeLocationAndRotation", inp={"self": _mesh(g), "NewLocation": m("l", "MakeVector", X=getv(g, "gx", "HipX"), Y=getv(g, "gy", "HipY"), Z=z),
                                                                "NewRotation": m("r", "MakeRotator", Roll="0.0", Pitch="0.0", Yaw=getv(g, "ghy", "HipYaw")),
                                                                "bSweep": "false", "bTeleport": "true"})
    g.n("hgt", "call_self", function="HipHeight"); g.chain("entry", "hgt", "w"); return fn("HipWriteBase", graph=g)


def f_back():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    g.branch("bon", getv(g, "gon", "HipOn")); g.set("so", "HipOn", inp={"HipOn": "false"})
    g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bvj", "@vj.ReturnValue")
    g.branch("bok", m("wok", "BooleanAND", A=_free(g, m, _mesh(g)), B=m("al", "Greater_FloatFloat", A=_prop(g, "ghp", jodi, "Health", P_CB), B="0.0")))
    g.n("w", "call_self", function="HipWriteBase")
    g.set("sp", "HipPend", inp={"HipPend": "true"}); g.set("spt", "HipPendT", inp={"HipPendT": "0.0"}); g.set("sow", "HipOwner", inp={"HipOwner": jodi})
    g.chain("entry", "bon", "so", "bvj", "bok", "w"); g.chain("bok:else", "sp", "spt", "sow")
    return fn("HipStraight", graph=g)


STATES = ("S_hpx", "S_hpv", "S_hrx", "S_hrv", "S_hip_pitch", "S_hip_roll", "S_drop")


def f_take_over():
    g = G(); g.set("st", "HipStop", inp={"HipStop": "true"}); ids = []
    g.branch("bon", getv(g, "gon", "HipOn")); g.set("swt", "HipWatch", inp={"HipWatch": WATCH})
    for i, s in enumerate(STATES): g.set("z%d" % i, s, inp={s: "0.0"}); ids.append("z%d" % i)
    g.n("bk", "call_self", function="HipStraight"); g.chain("entry", "bon", "swt", "st", *ids, "bk"); g.chain("bon:else", "st"); return fn("HipTakeOver", graph=g)


def f_tick():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi"); mesh = _mesh(g); dt = getv(g, "gdt", "In_dt")
    # a jump far beyond her speed = a teleport; first person: the game hangs that camera on her shoulder
    g.call("loc", E_ACTOR, "K2_GetActorLocation", inp={"self": jodi}); g.call("vel", E_ACTOR, "GetVelocity", inp={"self": jodi})
    far = m("far", "Greater_FloatFloat", A=m("fa0", "VSize", A=m("fa1", "Subtract_VectorVector", A="@loc.ReturnValue", B=getv(g, "ghl", "HipLoc"))),
            B=m("fa2", "Add_FloatFloat", A=m("fa3", "VSize", A="@vel.ReturnValue"), B="2000.0"))
    g.branch("btp", m("tp", "BooleanOR", A=m("tp0", "BooleanAND", A=getv(g, "ghk", "HipLocOK"), B=far), B=m("tp1", "Greater_FloatFloat", A=getv(g, "gup", "In_upright"), B="0.5")))
    g.n("to", "call_self", function="HipTakeOver")
    g.set("shl", "HipLoc", inp={"HipLoc": "@loc.ReturnValue"}); g.set("shk", "HipLocOK", inp={"HipLocOK": "true"})
    g.set("shl2", "HipLoc", inp={"HipLoc": "@loc.ReturnValue"})
    # taken over: stays upright until she flies again
    g.branch("bst", getv(g, "gst", "HipStop")); g.branch("bfl", m("fl", "Greater_FloatFloat", A=getv(g, "gfl", "In_flying"), B="0.5"))
    g.set("sst", "HipStop", inp={"HipStop": "false"}); g.n("to2", "call_self", function="HipTakeOver")
    g.branch("bpe", getv(g, "gpe", "HipPend"))                                              # not put straight yet: no base to lean from
    g.branch("bok", _free(g, m, mesh)); g.n("bk0", "call_self", function="HipStraight")         # a ragdoll: HipStraight remembers it (no write)
    lean = m("le", "Greater_FloatFloat", A=_lean(g, m), B=MIN)
    g.branch("bon", getv(g, "gon", "HipOn")); g.branch("bl1", lean); g.branch("bl2", lean); g.n("bk", "call_self", function="HipStraight")
    # the lean starts: her base as it is now
    yaw, up, rot = _rot(g, mesh, "c")
    g.call("bl", K_MATH, "BreakVector", inp={"InVec": _prop(g, "grl", mesh, "RelativeLocation", E_SC)})
    gz = _prop(g, "gmz", jodi, "mesh position z", P_CPB)
    g.call("hh", E_CAPS, "GetScaledCapsuleHalfHeight", inp={"self": comp(g, "cap", jodi, "CapsuleComponent")})
    g.call("st", E_SC, "GetSocketTransform", inp={"self": mesh, "InSocketName": "pelvis", "TransformSpace": "RTS_Component"})
    g.call("bt", K_MATH, "BreakTransform", inp={"InTransform": "@st.ReturnValue"})                           # not the generic break (GRABS_RULES R24)
    pel = m("pel", "Multiply_VectorVector", A="@bt.Location", B=_prop(g, "grs", mesh, "RelativeScale3D", E_SC))   # AltUI's height slider scales her mesh
    g.set("i0", "HipYaw", inp={"HipYaw": yaw}); g.set("i1", "HipX", inp={"HipX": "@bl.X"}); g.set("i2", "HipY", inp={"HipY": "@bl.Y"}); g.set("i3", "HipBaseZ", inp={"HipBaseZ": "@bl.Z"})
    g.set("i4", "HipGoalZ", inp={"HipGoalZ": "@bl.Z"}); g.set("i5", "HipGameZ", inp={"HipGameZ": gz})
    g.set("i6", "HipCap", inp={"HipCap": "@hh.ReturnValue"}); g.set("i7", "HipPel", inp={"HipPel": pel}); g.set("i8", "HipLastRot", inp={"HipLastRot": rot})
    g.set("i9", "HipOn", inp={"HipOn": "true"})
    # leaning already: what others changed since our last write. AltUI's mouse turning (about the capsule's up): the same tilt, another yaw
    g.call("blr", K_MATH, "BreakRotator", inp={"InRot": getv(g, "glr2", "HipLastRot")})
    same = m("sa", "Less_FloatFloat", A=m("sa0", "Add_FloatFloat", A=m("sa1", "Abs", A=m("sa2", "Subtract_FloatFloat", A="@cb.Pitch", B="@blr.Pitch")),
                                          B=m("sa3", "Abs", A=m("sa4", "NormalizeAxis", Angle=m("sa5", "Subtract_FloatFloat", A="@cb.Roll", B="@blr.Roll")))), B="0.05")
    turned = m("tn", "NormalizeAxis", Angle=m("tn0", "Add_FloatFloat", A=getv(g, "ghy", "HipYaw"), B=m("tn1", "Subtract_FloatFloat", A=yaw, B="@blr.Yaw")))
    g.branch("bsa", same); g.set("f0", "HipYaw", inp={"HipYaw": turned}); g.branch("bup", up); g.set("f1", "HipYaw", inp={"HipYaw": yaw})
    g.n("hgt", "call_self", function="HipHeight")
    g.call("fi", K_MATH, "FInterpTo", inp={"Current": getv(g, "gbz2", "HipBaseZ"), "Target": getv(g, "gg3", "HipGoalZ"), "DeltaTime": dt, "InterpSpeed": GAME_SPEED})
    g.set("f7", "HipBaseZ", inp={"HipBaseZ": "@fi.ReturnValue"})
    g.set("f8", "HipPel", inp={"HipPel": m("vl", "VLerp", A=getv(g, "gpl", "HipPel"), B=pel, Alpha=m("vl0", "FMin", A=m("vl1", "Multiply_FloatFloat", A=dt, B="10.0"), B="1.0"))})
    # the write
    base = m("br", "MakeRotator", Roll="0.0", Pitch="0.0", Yaw=getv(g, "ghy3", "HipYaw"))
    tilt = m("dr", "MakeRotator", Roll=getv(g, "ghr", "S_hip_roll"), Pitch=m("np", "Multiply_FloatFloat", A=getv(g, "ghp", "S_hip_pitch"), B="-1.0"), Yaw="0.0")
    new = m("nr", "ComposeRotators", A=base, B=tilt); p = getv(g, "gpe2", "HipPel")
    place = m("pl", "MakeVector", X=getv(g, "gx", "HipX"), Y=getv(g, "gy", "HipY"), Z=m("pz", "Subtract_FloatFloat", A=getv(g, "gbz3", "HipBaseZ"), B=getv(g, "gdrp", "S_drop")))
    at = m("at", "Add_VectorVector", A=place, B=m("at0", "Subtract_VectorVector", A=m("at1", "GreaterGreater_VectorRotator", A=p, B=base),
                                                 B=m("at2", "GreaterGreater_VectorRotator", A=p, B=new)))
    g.call("w", E_SC, "K2_SetRelativeLocationAndRotation", inp={"self": mesh, "NewLocation": at, "NewRotation": new, "bSweep": "false", "bTeleport": "false"})
    g.set("slr", "HipLastRot", inp={"HipLastRot": _prop(g, "grr", mesh, "RelativeRotation", E_SC)})             # as the engine keeps it
    g.chain("entry", "btp", "to", "shl"); g.chain("btp:else", "shl2", "shk", "bst", "bfl", "sst", "bpe"); g.chain("bst:else", "bpe"); g.chain("bfl:else", "to2")
    g.chain("bpe:else", "bok", "bon", "bl1", "bsa", "f0", "hgt"); g.chain("bok:else", "bk0"); g.chain("bl1:else", "bk")
    g.chain("bon:else", "bl2", *["i%d" % i for i in range(10)], "w", "slr")
    g.chain("bsa:else", "bup", "f1", "hgt"); g.chain("bup:else", "hgt"); g.chain("hgt", "f7", "f8", "w")
    return fn("HipTick", graph=g)


def functions():
    return [f_start(), f_guard(), f_height(), f_write_base(), f_back(), f_take_over(), f_tick()]
