"""Jodi's Flight round 2 - nothing runs while she does not fly (plan Task 12, P1).

Sleep()      FlightTick, when no flight runs and she does not fly (or there is no Jodi): the actor's tick off.
Wake()       her movement mode changed (Character.MovementModeChangedDelegate, bound once per Jodi) or the check below: she flies -> tick on
             (the flight starts in the next tick, every blend is eased from 0).
             Flying look off + double tap on: too, but that tick only listens for Space (jf_tap.listening).
Heartbeat()  twice a second, only while asleep: the Jodi of this moment (respawn, level start) -> bind her; the newest montage remembered
             (MontageWatch: a drink under a sneeze, K15); Wake (a missed signal, the page's "Flying look" switched on in the air).
MontageSeen() her AnimInstance.OnMontageStarted, while asleep: MontageWatch at once (bound once per anim instance).
Event graph (page_bp.event_graph -> wire()): BeginPlay: Sleep, the timer "Beat", the first Heartbeat; Beat -> Heartbeat -> bind if needed.
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, E_SKM, E_ANIMI
from bpdsl import fn, var, K_GS, K_SYS, P_JODI, E_ACTOR, E_CHARACTER

BEAT = 0.5


def work_vars():
    return [var("Awake", "bool", default="true"), var("NeedBind", "bool", default="false"), var("BoundJodi", "object:" + P_JODI),
            var("NeedBindA", "bool", default="false"), var("HerAnim", "object:" + E_ANIMI), var("BoundAnim", "object:" + E_ANIMI)]


def _tick(name, on):
    g = G(); g.self_("me"); g.call("te", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": on}); g.set("sa", "Awake", inp={"Awake": on})
    g.chain("entry", "te", "sa"); return fn(name, graph=g)


def f_wake():
    from jf_flight import _flying
    from jf_tap import listening
    g = G(); m = M(g); jodi = getv(g, "gj", "FlJodi")
    g.branch("baw", getv(g, "gaw", "Awake")); g.call("vj", K_SYS, "IsValid", inp={"Object": jodi}); g.branch("bvj", "@vj.ReturnValue")
    g.branch("bfl", m("fl", "BooleanOR", A=_flying(g, m, "f", jodi), B=listening(g, m, "l", jodi))); g.n("on", "call_self", function="TickOn")
    g.chain("entry", "baw"); g.chain("baw:else", "bvj", "bfl", "on")
    return fn("Wake", graph=g)


def f_heartbeat():
    g = G(); m = M(g)
    g.branch("baw", getv(g, "gaw", "Awake"))
    g.call("pc", K_GS, "GetPlayerCharacter", inp={"PlayerIndex": "0"}); g.cast("cj", P_JODI, "@pc.ReturnValue", pure=False, miss="ignore")
    g.set("sj", "FlJodi", inp={"FlJodi": "@cj.AsJodi"}); g.set("sj0", "FlJodi", inp={"FlJodi": "None"})
    g.set("sn", "NeedBind", inp={"NeedBind": m("nb", "NotEqual_ObjectObject", A=getv(g, "gj", "FlJodi"), B=getv(g, "gb", "BoundJodi"))})
    mesh = comp(g, "me", getv(g, "gjm", "FlJodi"), "Mesh"); g.call("ai", E_SKM, "GetAnimInstance", inp={"self": mesh}); g.set("sha", "HerAnim", inp={"HerAnim": "@ai.ReturnValue"})
    g.call("vai", K_SYS, "IsValid", inp={"Object": getv(g, "gha", "HerAnim")})
    g.set("sna", "NeedBindA", inp={"NeedBindA": m("nba", "BooleanAND", A="@vai.ReturnValue", B=m("nba0", "NotEqual_ObjectObject", A=getv(g, "gha2", "HerAnim"), B=getv(g, "gba", "BoundAnim")))})
    g.n("mw", "call_self", function="MontageWatch"); g.n("wk", "call_self", function="Wake"); g.n("tpe", "call_self", function="TapListen")
    g.chain("entry", "baw"); g.chain("baw:else", "cj", "sj", "sn", "sha", "sna", "mw", "tpe", "wk"); g.chain("cj:CastFailed", "sj0")
    return fn("Heartbeat", graph=g)


def wire(g, after):
    """The event graph's part; `after` = BeginPlay's last node."""
    g.n("slp", "call_self", function="Sleep"); g.self_("tme")
    g.call("tmb", K_SYS, "K2_SetTimer", inp={"Object": "@tme.self", "FunctionName": "Beat", "Time": repr(BEAT), "bLooping": "true"})
    g.custom("evb", "Beat"); g.n("hb", "call_self", function="Heartbeat"); g.branch("bnb", getv(g, "gnb", "NeedBind"))
    g.bind("bm", E_CHARACTER, "MovementModeChangedDelegate", "OnMode", getv(g, "gbj", "FlJodi"))
    g.set("sbj", "BoundJodi", inp={"BoundJodi": getv(g, "gbj2", "FlJodi")}); g.set("snb", "NeedBind", inp={"NeedBind": "false"})
    g.n("wkm", "call_self", function="ModeChanged")
    # her montages (a new anim instance - AltUI's walk styles swap it - is bound again by the next beat)
    g.branch("bna", getv(g, "gna", "NeedBindA")); g.bind("ba", E_ANIMI, "OnMontageStarted", "OnMontage", getv(g, "gan", "HerAnim"))
    g.set("sba", "BoundAnim", inp={"BoundAnim": getv(g, "gan2", "HerAnim")}); g.set("sna", "NeedBindA", inp={"NeedBindA": "false"})
    g.n("mws", "call_self", function="MontageSeen")
    import jf_tap as tap_bp
    tap_bp.wire(g)
    g.chain(after, "slp", "tmb", "hb", "bnb", "bm", "sbj", "snb", "bna", "ba", "sba", "sna"); g.chain("bnb:else", "bna"); g.chain("evb", "hb")
    g.chain("bm_ev", "wkm"); g.chain("ba_ev", "mws")


def f_montage_seen():
    g = G(); g.branch("baw", getv(g, "gaw", "Awake")); g.call("vj", K_SYS, "IsValid", inp={"Object": getv(g, "gj", "FlJodi")}); g.branch("bvj", "@vj.ReturnValue")
    g.n("mw", "call_self", function="MontageWatch"); g.chain("entry", "baw"); g.chain("baw:else", "bvj", "mw")
    return fn("MontageSeen", graph=g)


def functions():
    return [f_montage_seen(), _tick("Sleep", "false"), _tick("TickOn", "true"), f_wake(), f_heartbeat()]
