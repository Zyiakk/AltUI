"""Jodi's Flight round 4 - double-tap Space starts and stops AltUI's Fly (P44), and no landing kick from low down (P42).

TapListen()   Heartbeat, only when the player controller is another one: EnableInput, so the Space event below reaches this actor. It does NOT consume the key: the
              first tap still jumps.
TapGround()   the Space event while she is not flying (in the air AltUI's fly helper keeps Space for itself).
TapAir()      FlightTick, in the air (her movement mode, Flying look on or off): was Space pressed this frame (the controller still knows).
TapPress()    two presses within TapTime (real time) -> TapFire; then nothing for TapTime (a third quick tap does nothing).
TapFire()     AltUI's own "Fly Toggle" - only if she could really start now: alive, attached to nothing, not bitten, no ragdoll, the game takes her keys, standing /
              crouching / jumping (stopping: in any state), no AltUI panel, quick menu, menu scene or free camera.
Flying look off + double tap on (ui-test-236 2.5): the tap is AltUI's Fly only, so it works on its own: `listening` keeps the tick on in the air, and that tick does
              nothing but TapAir (no flight, lean, pose, hair, steering).
QuietLanding()  FlightTick. The game plays Female_Land_Montage (and tells the zombies) when she lands more than 10 cm below `Start Jump Location` (Character_Player_Base.On
              Movement Landed, against `Actor Location Last` = the frame before). Fly off at QuietLand cm or lower: that place follows her down, the fall is none.
              Fallen further than that after all (off a roof's edge): where Fly went off counts again, a real fall.
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, E_CAPS
from bpdsl import fn, var, K_GS, K_SYS, K_MATH, P_JODI, P_CPB, P_CB, E_ACTOR
from jf_common import MGR

E_PC = "/Script/Engine.PlayerController"; E_PRIM = "/Script/Engine.PrimitiveComponent"; E_NAVM = "/Script/Engine.NavMovementComponent"
SPACE = "SpaceBar"


def work_vars():
    return [var("TapPC", "object:" + E_PC), var("TapLast", "float", default="-10.0"), var("TapHold", "float", default="-10.0"), var("TapNow", "float"),
            var("QuietOn", "bool", default="false"), var("QuietArm", "bool", default="false"), var("QuietRun", "bool", default="false"), var("QuietGap", "float"), var("QuietZ", "float")]


def _prop(g, id, who, name, cls): g.get(id, name, cls=cls); g.link(who[1:], id + ".self"); return "@%s.%s" % (id, name)
def _fly(g, id, jodi): g.call(id, E_NAVM, "IsFlying", inp={"self": comp(g, id + "c", jodi, "CharacterMovement")}); return "@%s.ReturnValue" % id


def listening(g, m, p, jodi):
    """Pure: she flies with AltUI's Fly, Flying look off, double tap on: the driver only listens for Space."""
    return m(p + "li", "BooleanAND", A=_fly(g, p + "lf", jodi), B=m(p + "li2", "BooleanAND", A=getv(g, p + "ld", "DoubleTap"), B=m(p + "ln", "Not_PreBool", A=getv(g, p + "lo", "On"))))


def wire(g):
    g.key("spc", SPACE, consume=False); g.n("spt", "call_self", function="TapGround"); g.chain("spc", "spt")


def f_listen():
    g = G(); m = M(g); g.call("pc", K_GS, "GetPlayerController", inp={"PlayerIndex": "0"}); g.call("vpc", K_SYS, "IsValid", inp={"Object": "@pc.ReturnValue"})
    g.branch("b", m("a", "BooleanAND", A="@vpc.ReturnValue", B=m("n", "NotEqual_ObjectObject", A="@pc.ReturnValue", B=getv(g, "gp", "TapPC"))))
    g.self_("me"); g.call("en", E_ACTOR, "EnableInput", inp={"self": "@me.self", "PlayerController": "@pc.ReturnValue"}); g.set("s", "TapPC", inp={"TapPC": "@pc.ReturnValue"})
    g.chain("entry", "b", "en", "s"); return fn("TapListen", graph=g)


def f_ground():
    g = G(); jodi = getv(g, "gj", "FlJodi"); g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bv", "@vj.ReturnValue")
    g.branch("bf", _fly(g, "isf", jodi)); g.n("tp", "call_self", function="TapPress"); g.chain("entry", "bv", "bf"); g.chain("bf:else", "tp"); return fn("TapGround", graph=g)


def f_air():
    g = G(); g.branch("bf", _fly(g, "isf", getv(g, "gj", "FlJodi")))
    g.call("pc", K_GS, "GetPlayerController", inp={"PlayerIndex": "0"}); g.call("wp", E_PC, "WasInputKeyJustPressed", inp={"self": "@pc.ReturnValue", "Key": SPACE}); g.branch("bp", "@wp.ReturnValue")
    g.n("tp", "call_self", function="TapPress"); g.chain("entry", "bf", "bp", "tp"); return fn("TapAir", graph=g)


def f_press():
    g = G(); m = M(g)
    g.branch("bon", getv(g, "gd", "DoubleTap"))
    g.call("rt", K_GS, "GetRealTimeSeconds"); g.set("sn", "TapNow", inp={"TapNow": "@rt.ReturnValue"})
    g.branch("bh", m("h", "Less_FloatFloat", A=getv(g, "gn", "TapNow"), B=getv(g, "gh", "TapHold")))
    g.branch("b2", m("t", "LessEqual_FloatFloat", A=m("t0", "Subtract_FloatFloat", A=getv(g, "gn2", "TapNow"), B=getv(g, "gl", "TapLast")), B=getv(g, "gt", "TapTime")))
    g.set("s1", "TapLast", inp={"TapLast": getv(g, "gn3", "TapNow")})
    g.set("s2", "TapLast", inp={"TapLast": "-10.0"}); g.set("s3", "TapHold", inp={"TapHold": m("ho", "Add_FloatFloat", A=getv(g, "gn4", "TapNow"), B=getv(g, "gt2", "TapTime"))})
    g.n("fi", "call_self", function="TapFire")
    g.chain("entry", "bon", "sn", "bh"); g.chain("bh:else", "b2", "s2", "s3", "fi"); g.chain("b2:else", "s1"); return fn("TapPress", graph=g)


def f_fire():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi"); g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bv", "@vj.ReturnValue")
    AND = lambda i, a, b: m(i, "BooleanAND", A=a, B=b); OR = lambda i, a, b: m(i, "BooleanOR", A=a, B=b); NOT = lambda i, a: m(i, "Not_PreBool", A=a)
    g.call("par", E_ACTOR, "GetAttachParentActor", inp={"self": jodi}); g.call("vp", K_SYS, "IsValid", inp={"Object": "@par.ReturnValue"})
    g.call("vz", K_SYS, "IsValid", inp={"Object": _prop(g, "gz", jodi, "Zombie Biting", P_CPB)})
    g.call("sim", E_PRIM, "IsSimulatingPhysics", inp={"self": comp(g, "me", jodi, "Mesh"), "BoneName": "None"})
    g.branch("bfree", AND("a1", AND("a2", m("al", "Greater_FloatFloat", A=_prop(g, "gh", jodi, "Health", P_CB), B="0.0"), _prop(g, "gi", jodi, "Input Enabled", P_JODI)),
                          NOT("a3", OR("a4", "@vp.ReturnValue", OR("a5", "@vz.ReturnValue", "@sim.ReturnValue")))))
    st = _prop(g, "gs", jodi, "Player Action State", P_CPB); is_ = lambda i, n: m(i, "EqualEqual_NameName", A=st, B=n)
    g.branch("bst", OR("s1", _fly(g, "isf", jodi), OR("s2", is_("s3", "Stand"), OR("s4", is_("s5", "Crouch"), is_("s6", "Jump")))))
    mg = getv(g, "gm", "Manager"); g.call("vm", K_SYS, "IsValid", inp={"Object": mg}); g.branch("bm", "@vm.ReturnValue")
    g.branch("bu", NOT("u0", OR("u1", OR("u2", _prop(g, "g1", mg, "PanelOpen", MGR), _prop(g, "g2", mg, "QuickOpen", MGR)),
                                OR("u3", _prop(g, "g3", mg, "SceneOn", MGR), m("u4", "NotEqual_IntInt", A=_prop(g, "g4", mg, "CamMode", MGR), B="0")))))
    g.call("ft", MGR, "Fly Toggle", inp={"self": mg})
    g.chain("entry", "bv", "bfree", "bst", "bm", "bu", "ft"); return fn("TapFire", graph=g)


def f_quiet():
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    g.call("loc", E_ACTOR, "K2_GetActorLocation", inp={"self": jodi}); g.call("bl", K_MATH, "BreakVector", inp={"InVec": "@loc.ReturnValue"})
    g.branch("bf", m("f", "Greater_FloatFloat", A=getv(g, "gf", "In_flying"), B="0.5"))
    # flying: how high she is (her soles above the floor), where
    g.set("f1", "QuietGap", inp={"QuietGap": m("q", "Add_FloatFloat", A=getv(g, "gg", "In_floor_gap"), B=m("q0", "Multiply_FloatFloat", A=getv(g, "gsd", "SoleDrop"), B=getv(g, "ghg", "S_hang")))})
    g.set("f2", "QuietZ", inp={"QuietZ": "@bl.Z"}); g.set("f3", "QuietArm", inp={"QuietArm": "true"}); g.set("f4", "QuietOn", inp={"QuietOn": "false"}); g.set("f5", "QuietRun", inp={"QuietRun": "false"})
    # the first frame without Fly: low enough?
    g.branch("ba", getv(g, "ga", "QuietArm")); g.set("a0", "QuietArm", inp={"QuietArm": "false"})
    low = m("lo", "BooleanAND", A=m("lo0", "LessEqual_FloatFloat", A=getv(g, "gg2", "QuietGap"), B=getv(g, "gql", "QuietLand")), B=m("lo1", "Greater_FloatFloat", A=getv(g, "gql2", "QuietLand"), B="0.5"))
    g.set("a1", "QuietOn", inp={"QuietOn": low}); g.set("a2", "QuietRun", inp={"QuietRun": getv(g, "gqo", "QuietOn")})
    g.call("par", E_ACTOR, "GetAttachParentActor", inp={"self": jodi}); g.call("vpa", K_SYS, "IsValid", inp={"Object": "@par.ReturnValue"})       # taken by somebody: theirs
    g.branch("br", m("rr", "BooleanAND", A=getv(g, "gr", "QuietRun"), B=m("rp", "Not_PreBool", A="@vpa.ReturnValue"))); g.branch("bfa", m("fa", "Greater_FloatFloat", A=getv(g, "gfa", "In_falling"), B="0.5")); g.set("r0", "QuietRun", inp={"QuietRun": "false"})
    g.branch("bd", m("d", "Greater_FloatFloat", A=m("d0", "Subtract_FloatFloat", A=getv(g, "gqz", "QuietZ"), B="@bl.Z"), B=m("d1", "Add_FloatFloat", A=getv(g, "gql3", "QuietLand"), B="30.0")))
    g.set("e0", "QuietRun", inp={"QuietRun": "false"}); g.set("e1", "QuietOn", inp={"QuietOn": "false"})
    def w(id, z): g.n(id, "set", var="Start Jump Location", cls=P_CPB, inp={"self": jodi, "Start Jump Location": m(id + "v", "MakeVector", X="@bl.X", Y="@bl.Y", Z=z)})
    w("w1", getv(g, "gqz2", "QuietZ")); w("w0", "@bl.Z")
    g.chain("entry", "bf", "f1", "f2", "f3", "f4", "f5"); g.chain("bf:else", "ba", "a0", "a1", "a2", "br"); g.chain("ba:else", "br")
    g.chain("br", "bfa", "bd", "e0", "e1", "w1"); g.chain("bd:else", "w0"); g.chain("bfa:else", "r0"); return fn("QuietLanding", graph=g)


def functions():
    return [f_listen(), f_ground(), f_air(), f_press(), f_fire(), f_quiet()]
