"""Jodi's Flight - plan Task 6 on BP_JF_Flight: the hang montage, AltUI poses, the mid-air knockdown.

ReadPose()  (FlightTick, before Fly_step)
  In_posing = an AltUI pose / animation wanted or playing (Jodi's "Action Animation Name Next" / "Current" != None - the test AltUI
  uses, investigation Q3) or a custom pose (AltUI's ABP_BodyScale.APose > 0).
  In_knock = +1 / -1 for ONE frame when the game's knockdown (Female_KnockDown, found by name; section Front = hit from the front,
  Back = from behind) plays while she flies: it is stopped (0.1 s) and she stays flying; 0.5 s before the next catch (the stop's blend).
HangHold()  (FlightTick, after Fly_step)
  Flying and not posing: A_JF_Hang plays as a dynamic montage in DefaultSlot (investigation Q4; it carries the movement curves).
  First time in a flight, or after a pose / our own stop: blended in over BlendIn. After the GAME stopped it (damage, jump, the
  knockdown's Stop All): played again at once, blend 0 (no standing flash - Jodi's Scoot damage lesson).
  Posing: stopped (0.2 s) so the game can start the pose (our montage would block it - Q3), not replayed while posing.
  Landing: stopped with BlendOut; after Fly off close above the floor only once she touches it (S_hold, round 3).
HangStop()  (FlightEnd): stopped if still active; the flight's flags reset.
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, obj, ANIM, E_SKM, E_ANIMI
from bpdsl import fn, param, var, K_SYS, K_MATH, K_STR, P_JODI
from jf_common import BODYSCALE, KNOCKDOWN, MGR

LOOPS = "10000"          # the hang (2 s) loops 10000 times = 5.5 h of flight


# the game's Jodi montages outside DefaultGroup (tools/montage_slots.py by class, game pak 2026-12-11) - FLIGHT_RULES R20
OTHER_GROUP = ("Female_GetHit_S_Montage", "Female_Idle_Disgust", "Female_Flashlight_Equip_Montage", "Female_Flashlight_UnEquip_Montage")


def work_vars():
    return [var("HangM", "object:/Script/Engine.AnimMontage"), var("HangPlayed", "bool", default="false"),
            var("WeStopped", "bool", default="false"), var("KnockT", "float"), var("PoseNow", "bool", default="false"), var("AltPose", "bool", default="false"),
            var("OtherM", "object:/Script/Engine.AnimMontage"), var("MWLast", "object:/Script/Engine.AnimMontage")]


def _anim(g, p):
    mesh = comp(g, p + "me", getv(g, p + "gj", "FlJodi"), "Mesh")
    g.call(p + "ai", E_SKM, "GetAnimInstance", inp={"self": mesh}); return "@%sai.ReturnValue" % p


def _ours_active(g, m, ai):
    """Our hang montage is active. HangM must be valid FIRST: in UE 4.27 Montage_IsActive(None) = ANY montage active and
    Montage_Stop(t, None) = stop ALL montages (AnimInstance.cpp) - before our first play HangM is None (FLIGHT_RULES P9)."""
    g.call("hmv", K_SYS, "IsValid", inp={"Object": getv(g, "ghmv", "HangM")})
    g.call("act", E_ANIMI, "Montage_IsActive", inp={"self": ai, "Montage": getv(g, "ghm", "HangM")})
    return m("ours", "BooleanAND", A="@hmv.ReturnValue", B="@act.ReturnValue")


def f_read_pose():
    g = G(); m = M(g)
    jodi = getv(g, "gj", "FlJodi")
    g.get("gnx", "Action Animation Name Next", cls=P_JODI); g.link(jodi[1:], "gnx.self")
    g.get("gcu", "Action Animation Name Current", cls=P_JODI); g.link(jodi[1:], "gcu.self")
    pose = m("pz", "BooleanOR", A=m("pz0", "NotEqual_NameName", A="@gnx.Action Animation Name Next", B="None"),
             B=m("pz1", "NotEqual_NameName", A="@gcu.Action Animation Name Current", B="None"))
    g.set("spn", "PoseNow", inp={"PoseNow": pose})
    abp = getv(g, "gab", "FlABP"); g.call("vab", K_SYS, "IsValid", inp={"Object": abp}); g.branch("bab", "@vab.ReturnValue")
    g.get("gap", "APose", cls=BODYSCALE); g.link(abp[1:], "gap.self")
    g.set("spn2", "PoseNow", inp={"PoseNow": m("pz2", "BooleanOR", A=getv(g, "gpn", "PoseNow"),
                                                B=m("pz3", "Greater_FloatFloat", A="@gap.APose", B="0.001"))})
    # another game montage (eating, drinking, a weapon swing) took the slot: it plays to its end, then the hang blends in (review 6b).
    # Only DefaultGroup montages stop / compete with our DefaultSlot hang (second review 1, P15): the hit flinch (AdditiveAnim, it
    # survives a knockdown while a knife is held), Jodi's Sky's sneezes and the flashlight equip (LeftArm) must not hold it back.
    # A Blueprint cannot read a montage's group in UE 4.27 (GetGroupName / slot weights are not UFUNCTIONs, R17), so by NAME: the
    # newest active montage while ours is not playing, unless dynamic ("AnimMontage_N" = PlaySlotAnimationAsDynamicMontage: ours,
    # Jodi's Sky's) or one of the game's other-group assets - EXACT names (third review: Female_GetHit is DefaultGroup; scan by
    # class, tools/montage_slots.py, 347 montages: OTHER_GROUP below).
    # Remembered in OtherM, so a newer sneeze does not hide the drink. Read AFTER the knockdown is stopped (it is no longer active).
    ai = _anim(g, "a")
    noo = m("noo", "Not_PreBool", A=_ours_active(g, m, ai))
    g.call("omv", K_SYS, "IsValid", inp={"Object": getv(g, "gom", "OtherM")})
    g.call("oma", E_ANIMI, "Montage_IsActive", inp={"self": ai, "Montage": getv(g, "gom2", "OtherM")})   # None never reaches a stop
    oth = m("oth", "BooleanAND", A=m("oth0", "BooleanAND", A="@omv.ReturnValue", B="@oma.ReturnValue"), B=noo)
    g.set("spn3", "PoseNow", inp={"PoseNow": m("pz4", "BooleanOR", A=getv(g, "gpn3", "PoseNow"), B=oth)})
    g.branch("both", oth); g.set("sws", "WeStopped", inp={"WeStopped": "true"})          # = blend in afterwards, not a same-tick replay
    g.set("spo", "In_posing", inp={"In_posing": m("pso", "SelectFloat", A="1.0", B="0.0", bPickA=getv(g, "gpn2", "PoseNow"))})
    # the knockdown (first: once it is stopped it no longer counts as another montage)
    g.set("sk0", "In_knock", inp={"In_knock": "0.0"})
    g.set("skt", "KnockT", inp={"KnockT": m("kt", "FMax", A=m("kt0", "Subtract_FloatFloat", A=getv(g, "gkt", "KnockT"), B=getv(g, "gdt", "In_dt")), B="0.0")})
    g.branch("bkf", m("kf", "BooleanAND", A=m("kf0", "Greater_FloatFloat", A=getv(g, "gfl", "In_flying"), B="0.5"),
                      B=m("kf1", "LessEqual_FloatFloat", A=getv(g, "gkt2", "KnockT"), B="0.0")))
    g.call("cur", E_ANIMI, "GetCurrentActiveMontage", inp={"self": ai})
    g.call("nm", K_SYS, "GetObjectName", inp={"Object": "@cur.ReturnValue"})
    g.call("iskd", K_STR, "EqualEqual_StrStr", inp={"A": "@nm.ReturnValue", "B": KNOCKDOWN})   # KismetStringLibrary (R17, BPGen dry run 1)
    g.branch("bkd", "@iskd.ReturnValue")
    g.call("sec", E_ANIMI, "Montage_GetCurrentSection", inp={"self": ai, "Montage": "@cur.ReturnValue"})
    g.set("sk1", "In_knock", inp={"In_knock": m("kd", "SelectFloat", A="-1.0", B="1.0",
                                                   bPickA=m("kb", "EqualEqual_NameName", A="@sec.ReturnValue", B="Back"))})
    g.call("kst", E_ANIMI, "Montage_Stop", inp={"self": ai, "InBlendOutTime": "0.1", "Montage": "@cur.ReturnValue"})
    g.set("skt2", "KnockT", inp={"KnockT": "0.5"})
    g.chain("entry", "sk0", "skt", "bkf", "bkd", "sk1", "kst", "skt2", "spn"); g.chain("bkf:else", "spn"); g.chain("bkd:else", "spn")
    g.set("sap", "AltPose", inp={"AltPose": getv(g, "gpn5", "PoseNow")})      # an AltUI pose (not a montage of the game)
    g.chain("spn", "bab", "spn2", "sap", "spn3"); g.chain("bab:else", "sap")
    # AltUI port: a pose AltUI itself holds (a held custom pose, an animated one) is a pose too, with or without a montage of the game's
    mgr = getv(g, "gmgp", "Manager"); g.call("vmgp", K_SYS, "IsValid", inp={"Object": mgr}); g.branch("bmp", "@vmgp.ReturnValue")
    g.get("gph", "CPoseHeld", cls=MGR); g.link(mgr[1:], "gph.self"); g.get("gpf", "CPoseFrames", cls=MGR); g.link(mgr[1:], "gpf.self")
    g.set("spn4", "PoseNow", inp={"PoseNow": m("pz5", "BooleanOR", A=getv(g, "gpn4", "PoseNow"), B=m("pz6", "BooleanOR", A="@gph.CPoseHeld", B=m("pz7", "Greater_IntInt", A="@gpf.CPoseFrames", B="1")))})
    g.chain("spn3", "bmp", "spn4", "both", "sws", "spo"); g.chain("bmp:else", "both"); g.chain("both:else", "spo")
    return fn("ReadPose", graph=g)


def f_montage_watch():
    """Every tick while FlJodi is valid - flying or not, yielded or not (night 2026-12-11: a drink started on the ground with a sneeze
    on top was missed at Fly start): remember the newest DefaultGroup game montage in OtherM (R20). ReadPose waits while it is active."""
    g = G(); m = M(g)
    ai = _anim(g, "a")
    ours = _ours_active(g, m, ai)
    g.call("cu2", E_ANIMI, "GetCurrentActiveMontage", inp={"self": ai})
    g.call("cv2", K_SYS, "IsValid", inp={"Object": "@cu2.ReturnValue"})
    g.call("nm2", K_SYS, "GetObjectName", inp={"Object": "@cu2.ReturnValue"})
    g.call("xd", K_STR, "Contains", inp={"SearchIn": "@nm2.ReturnValue", "Substring": "AnimMontage_", "bUseCase": "true", "bSearchFromEnd": "false"})
    skip = "@xd.ReturnValue"
    for i, nm in enumerate(OTHER_GROUP):
        g.call("xe%d" % i, K_STR, "EqualEqual_StrStr", inp={"A": "@nm2.ReturnValue", "B": nm})
        skip = m("xo%d" % i, "BooleanOR", A=skip, B="@xe%d.ReturnValue" % i)
    noo = m("noo", "Not_PreBool", A=ours)
    g.branch("bq", m("q", "BooleanAND", A=m("q0", "BooleanAND", A="@cv2.ReturnValue", B=m("q1", "Not_PreBool", A=skip)), B=noo))
    g.set("som", "OtherM", inp={"OtherM": "@cu2.ReturnValue"})
    # cheap gate first: the name work only when the newest active montage is another object than the remembered one (no string per frame)
    # fourth review 1: compared with the LAST montage looked at (our hang is newest on every flying tick and never becomes OtherM)
    g.branch("bnw", m("nw", "BooleanAND", A="@cv2.ReturnValue", B=m("nw0", "NotEqual_ObjectObject", A="@cu2.ReturnValue", B=getv(g, "gomw", "MWLast"))))
    g.set("sml", "MWLast", inp={"MWLast": "@cu2.ReturnValue"})
    g.chain("entry", "bnw", "sml", "bq", "som")
    return fn("MontageWatch", graph=g)


def f_hang_hold():
    g = G(); m = M(g)
    ai = _anim(g, "a")
    act = _ours_active(g, m, ai)
    fly = m("fl", "Greater_FloatFloat", A=getv(g, "gfl", "In_flying"), B="0.5")
    # round 3 (spec 4.4): after Fly off near the floor the hang stays on until she touches it (S_hold) - kept, never started again: what the
    # game plays meanwhile (its landing, a hit) wins (R19)
    keep = m("kp", "BooleanOR", A=fly, B=m("kp0", "Greater_FloatFloat", A=getv(g, "gho", "S_hold"), B="0.5"))
    g.branch("bw", m("wn", "BooleanAND", A=keep, B=m("np", "Less_FloatFloat", A=getv(g, "gpo", "In_posing"), B="0.5"))); g.branch("bfy", fly)
    g.branch("bna", m("na", "Not_PreBool", A=act))
    blend = m("bl", "SelectFloat", A=getv(g, "gbi", "BlendIn"), B="0.0",
              bPickA=m("bl0", "BooleanOR", A=getv(g, "gws", "WeStopped"), B=m("bl1", "Not_PreBool", A=getv(g, "ghp", "HangPlayed"))))
    g.call("pm", E_ANIMI, "PlaySlotAnimationAsDynamicMontage", inp={"self": ai, "Asset": obj(ANIM), "SlotNodeName": "DefaultSlot",
                                                                    "BlendInTime": blend, "BlendOutTime": getv(g, "gbo", "BlendOut"),
                                                                    "InPlayRate": "1.0", "LoopCount": LOOPS, "BlendOutTriggerTime": "-1.0",
                                                                    "InTimeToStartMontageAt": "0.0"})
    g.set("shm", "HangM", inp={"HangM": "@pm.ReturnValue"})
    g.set("shp", "HangPlayed", inp={"HangPlayed": "true"}); g.set("sws0", "WeStopped", inp={"WeStopped": "false"})
    g.branch("bac", act)
    out = m("bo", "SelectFloat", A="0.2", B=getv(g, "gbo2", "BlendOut"), bPickA=fly)     # posing: quick, landing: BlendOut
    g.call("ms", E_ANIMI, "Montage_Stop", inp={"self": ai, "InBlendOutTime": out, "Montage": getv(g, "ghm2", "HangM")})
    g.set("sws1", "WeStopped", inp={"WeStopped": "true"})
    g.chain("entry", "bw", "bna", "bfy", "pm", "shm", "shp", "sws0")
    g.chain("bw:else", "bac", "ms", "sws1")
    return fn("HangHold", graph=g)


def f_hang_stop():
    g = G(); m = M(g)
    ai = _anim(g, "a")
    g.branch("bac", _ours_active(g, m, ai))
    g.call("ms", E_ANIMI, "Montage_Stop", inp={"self": ai, "InBlendOutTime": getv(g, "gbo", "BlendOut"), "Montage": getv(g, "ghm2", "HangM")})
    g.set("shp", "HangPlayed", inp={"HangPlayed": "false"}); g.set("sws", "WeStopped", inp={"WeStopped": "false"})
    g.set("spo", "In_posing", inp={"In_posing": "0.0"}); g.set("skn", "In_knock", inp={"In_knock": "0.0"})
    g.call("vj", K_SYS, "IsValid", inp={"Object": getv(g, "gj0", "FlJodi")}); g.branch("bvj", "@vj.ReturnValue")   # reason 1: she is gone
    g.chain("entry", "bvj", "bac", "ms", "shp"); g.chain("bvj:else", "shp"); g.chain("bac:else", "shp"); g.chain("shp", "sws", "spo", "skn")
    return fn("HangStop", graph=g)


def functions():
    return [f_read_pose(), f_montage_watch(), f_hang_hold(), f_hang_stop()]
