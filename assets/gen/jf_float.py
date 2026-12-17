"""Jodi's Flight - plan Task 7 on BP_AltUIFlight: hair (and optionally clothes) float while she flies. From Jodi's Scoot's wind_bp scan
(build\\v0.74\\backup\\wind_bp.py), the wind parts dropped.

Only ClothingSimulationInteractor.EnableGravityOverride / DisableGravityOverride (FLIGHT_RULES R6, R7: never MaxDistanceScale, wind or
blend weight - Jodi's Sky / AltUI own them; Jodi's Sky does not use the gravity override, checked 2026-12-11).
FloatScan()   her skeletal mesh components except her body that have cloth, in FloatItems with a hair flag (class or mesh path contains "Hair", Jodi's Sky's / the scooter's rule). An item
              that left her (outfit / hairstyle changed) gets its own gravity back once and is never touched again.
FloatApply()  every flying tick: each item wanted (hair: HairFloat, clothes: ClothFloat) gets gravity (0, 0, -980 x HairGravity % /
              ClothGravity %); re-asserted every tick so the sliders work live; an item no longer wanted gets its own gravity back.
FloatOff()    landing / any end: every item we changed gets its own gravity back (DisableGravityOverride).
FloatTick()   FlightTick, after HangHold: flying -> the list again once a second, then FloatApply; not flying -> FloatApply until the float
              weight has faded (round 2 T1), then FloatOff.
AltUI port: the FreeTop special case of the test mod (FloatFT, FTFloated, FreeTopBack) is gone - every garment with cloth goes through FloatItems.
"""
from jf_common import *  # noqa: F401,F403
from jf_common import G, M, getv, comp, E_SKM, E_NAV
from bpdsl import fn, var, K_SYS, K_MATH, K_STR, K_GS, K_ARR, E_ACTOR

E_INTER = "/Script/ClothingSystemRuntimeInterface.ClothingSimulationInteractor"
START = ["FloatStart"]
END = ["FloatOff"]


def work_vars():
    a = "object:" + E_SKM
    return [var("FloatItems", a, container="array"), var("FloatIsHair", "bool", container="array"),
            var("FloatTouched", a, container="array"), var("FloatTmp", a, container="array"), var("FloatScanT", "float")]


def _grav(g, m, p, pct, hair=None):
    """Gravity while floating (cm/s2): from 100 % to `pct` with the model's float weight (round 2 T1: never in one frame), plus the flutter's
    pull against her velocity (N3, S_flut_* in g) - same weight."""
    fw = getv(g, p + "fw", "S_cloth_w")                    # round 3: hair and clothes have their own times 
    if hair is not None: fw = m(p + "fs", "SelectFloat", A=getv(g, p + "fh", "S_hair_w"), B=fw, bPickA=hair)
    pw = m(p + "pw", "Lerp", A="100.0", B=pct, Alpha=fw)
    k = m(p + "fk", "Multiply_FloatFloat", A=fw, B="980.0")
    ax = {a: m(p + "f" + a, "Multiply_FloatFloat", A=getv(g, p + "gf" + a, "S_flut_" + a), B=k) for a in "xyz"}
    return m(p + "gv", "MakeVector", X=ax["x"], Y=ax["y"], Z=m(p + "gz1", "Add_FloatFloat", A=m(p + "gz", "Multiply_FloatFloat", A=pw, B="-9.8"), B=ax["z"]))


def f_float_start():
    g = G(); g.set("s", "FloatScanT", inp={"FloatScanT": "0.0"}); g.chain("entry", "s")
    return fn("FloatStart", graph=g)


def f_float_tick():
    g = G(); m = M(g)
    g.branch("bfl", m("fl", "Greater_FloatFloat", A=getv(g, "gfl", "In_flying"), B="0.5"))
    g.set("sst", "FloatScanT", inp={"FloatScanT": m("st", "Subtract_FloatFloat", A=getv(g, "gst", "FloatScanT"), B=getv(g, "gdt", "In_dt"))})
    g.branch("bsc", m("sc", "LessEqual_FloatFloat", A=getv(g, "gst2", "FloatScanT"), B="0.0"))
    g.n("scan", "call_self", function="FloatScan"); g.set("sst1", "FloatScanT", inp={"FloatScanT": "1.0"})
    g.n("app", "call_self", function="FloatApply")
    g.n("off", "call_self", function="FloatOff")
    g.branch("bout", m("out", "Greater_FloatFloat", A=m("fwm", "FMax", A=getv(g, "gfw", "S_hair_w"), B=getv(g, "gfc", "S_cloth_w")), B="0.001"))       # round 2: flying over, hair still settling
    g.chain("entry", "bfl", "sst", "bsc", "scan", "sst1", "app"); g.chain("bsc:else", "app"); g.chain("bfl:else", "bout", "app"); g.chain("bout:else", "off")
    return fn("FloatTick", graph=g)


def f_float_scan():
    g = G(); m = M(g)
    ids = []
    for k in ("FloatItems", "FloatIsHair", "FloatTmp"):
        g.get("g" + k, k); g.call("c" + k, K_ARR, "Array_Clear", inp={"TargetArray": "@g%s.%s" % (k, k)}); ids.append("c" + k)
    jodi = getv(g, "gj", "FlJodi"); body = comp(g, "me", jodi, "Mesh")
    g.call("cs", E_ACTOR, "K2_GetComponentsByClass", inp={"self": jodi, "ComponentClass": E_SKM})
    g.foreach("fe", "@cs.ReturnValue")
    g.cast("ck", E_SKM, "@fe.Array Element"); el = "@ck.AsSkeletal Mesh Component"
    g.call("ia", E_SKM, "GetClothingSimulationInteractor", inp={"self": el})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@ia.ReturnValue"})
    g.get("gsm", "SkeletalMesh", cls=E_SKM); g.link(el[1:], "gsm.self")
    g.call("smp", K_SYS, "GetPathName", inp={"Object": "@gsm.SkeletalMesh"})
    g.branch("bok", m("ok", "BooleanAND", A=m("ok0", "NotEqual_ObjectObject", A="@fe.Array Element", B=body), B="@iv.ReturnValue"))
    g.get("git", "FloatItems"); g.call("ait", K_ARR, "Array_Add", inp={"TargetArray": "@git.FloatItems", "NewItem": el})
    g.call("oc", K_GS, "GetObjectClass", inp={"Object": "@fe.Array Element"})
    g.call("cn", K_SYS, "GetClassDisplayName", inp={"Class": "@oc.ReturnValue"})
    g.call("h1", K_STR, "Contains", inp={"SearchIn": "@cn.ReturnValue", "Substring": "Hair", "bUseCase": "false", "bSearchFromEnd": "false"})
    g.call("h2", K_STR, "Contains", inp={"SearchIn": "@smp.ReturnValue", "Substring": "Hair", "bUseCase": "false", "bSearchFromEnd": "false"})
    g.get("gih", "FloatIsHair")
    g.call("aih", K_ARR, "Array_Add", inp={"TargetArray": "@gih.FloatIsHair", "NewItem": m("hr", "BooleanOR", A="@h1.ReturnValue", B="@h2.ReturnValue")})
    g.chain("entry", *ids, "fe"); g.chain("fe:LoopBody", "bok", "ait", "aih")
    # items we changed that left her: their own gravity back once, then forgotten
    g.get("gt", "FloatTouched"); g.foreach("ft", "@gt.FloatTouched")
    g.get("git2", "FloatItems"); g.call("fd", K_ARR, "Array_Find", inp={"TargetArray": "@git2.FloatItems", "ItemToFind": "@ft.Array Element"})
    g.branch("bkeep", m("kp", "NotEqual_IntInt", A="@fd.ReturnValue", B="-1"))
    g.get("gtm", "FloatTmp"); g.call("atm", K_ARR, "Array_Add", inp={"TargetArray": "@gtm.FloatTmp", "NewItem": "@ft.Array Element"})
    g.call("ev", K_SYS, "IsValid", inp={"Object": "@ft.Array Element"})
    g.call("ia2", E_SKM, "GetClothingSimulationInteractor", inp={"self": "@ft.Array Element"})
    g.call("iv2", K_SYS, "IsValid", inp={"Object": "@ia2.ReturnValue"})
    g.branch("bev", "@ev.ReturnValue"); g.branch("bgone", "@iv2.ReturnValue")     # review 7c: item first (an AND reads both)
    g.call("dg", E_INTER, "DisableGravityOverride", inp={"self": "@ia2.ReturnValue"})
    g.get("gt2", "FloatTouched"); g.call("ct", K_ARR, "Array_Clear", inp={"TargetArray": "@gt2.FloatTouched"})
    g.get("gt3", "FloatTouched"); g.get("gtm2", "FloatTmp")
    g.call("apt", K_ARR, "Array_Append", inp={"TargetArray": "@gt3.FloatTouched", "SourceArray": "@gtm2.FloatTmp"})
    g.chain("fe:Completed", "ft"); g.chain("ft:LoopBody", "bkeep", "atm"); g.chain("bkeep:else", "bev", "bgone", "dg")
    g.chain("ft:Completed", "ct", "apt")
    return fn("FloatScan", graph=g)


def f_float_apply():
    g = G(); m = M(g)
    g.get("gi", "FloatItems"); g.foreach("fe", "@gi.FloatItems"); el = "@fe.Array Element"
    g.get("gh", "FloatIsHair")
    g.call("hg", K_ARR, "Array_Get", inp={"TargetArray": "@gh.FloatIsHair", "Index": "@fe.Array Index"}); hair = "@hg.Item"
    want = m("wn", "BooleanOR", A=m("wh", "BooleanAND", A=hair, B=getv(g, "ghf", "HairFloat")),
             B=m("wc", "BooleanAND", A=m("nh", "Not_PreBool", A=hair), B=getv(g, "gcf", "ClothFloat")))
    pct = m("pc", "SelectFloat", A=getv(g, "ghg", "HairGravity"), B=getv(g, "gcg", "ClothGravity"), bPickA=hair)
    g.call("ev", K_SYS, "IsValid", inp={"Object": el})
    g.call("ia", E_SKM, "GetClothingSimulationInteractor", inp={"self": el})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@ia.ReturnValue"})
    g.branch("bev", "@ev.ReturnValue"); g.branch("biv", "@iv.ReturnValue")          # review 7c: item first, then its interactor
    g.get("gt", "FloatTouched"); g.call("fd", K_ARR, "Array_Find", inp={"TargetArray": "@gt.FloatTouched", "ItemToFind": el})
    touched = m("tc", "NotEqual_IntInt", A="@fd.ReturnValue", B="-1")
    g.branch("bon", want)
    g.call("eg", E_INTER, "EnableGravityOverride", inp={"self": "@ia.ReturnValue", "InVector": _grav(g, m, "a", pct, hair)})
    g.branch("bnew", m("nw", "Not_PreBool", A=touched))
    g.get("gt2", "FloatTouched"); g.call("at", K_ARR, "Array_Add", inp={"TargetArray": "@gt2.FloatTouched", "NewItem": el})
    g.branch("boff", touched)
    g.call("dg", E_INTER, "DisableGravityOverride", inp={"self": "@ia.ReturnValue"})
    g.get("gt3", "FloatTouched"); g.call("rm", K_ARR, "Array_Remove", inp={"TargetArray": "@gt3.FloatTouched", "IndexToRemove": "@fd.ReturnValue"})
    g.chain("entry", "fe"); g.chain("fe:LoopBody", "bev", "biv", "bon", "eg", "bnew", "at"); g.chain("bon:else", "boff", "dg", "rm")
    return fn("FloatApply", graph=g)


def f_float_off():
    g = G(); m = M(g)
    g.get("gt", "FloatTouched"); g.foreach("fe", "@gt.FloatTouched")
    g.call("ev", K_SYS, "IsValid", inp={"Object": "@fe.Array Element"})
    g.call("ia", E_SKM, "GetClothingSimulationInteractor", inp={"self": "@fe.Array Element"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@ia.ReturnValue"})
    g.branch("bev", "@ev.ReturnValue"); g.branch("bv", "@iv.ReturnValue")
    g.call("dg", E_INTER, "DisableGravityOverride", inp={"self": "@ia.ReturnValue"})
    g.get("gt2", "FloatTouched"); g.call("ct", K_ARR, "Array_Clear", inp={"TargetArray": "@gt2.FloatTouched"})
    g.chain("entry", "fe")
    g.chain("fe:LoopBody", "bev", "bv", "dg"); g.chain("fe:Completed", "ct")
    return fn("FloatOff", graph=g)


def functions():
    return [f_float_start(), f_float_tick(), f_float_scan(), f_float_apply(), f_float_off()]
