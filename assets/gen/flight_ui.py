"""Jodi's Flight in AltUI: the manager's side. The manager variables the driver reads in `Load Values` (defaults as the spec: FlyDoubleTap
off), the settings wiring (SETTINGS / SG_VARS in the save game) and Options > Fly: Rebuild Fly Options / Poll Fly Options (the widgets are
in gen_widgets.py, the texts in strings*.py). The ranges are Ben's (flight_model.RANGES)."""
from bpdsl import *
import flight_model as fmod

_PERSIST = [("FlyLook", "bool", "true"), ("FlyDoubleTap", "bool", None), ("FlyMouseSteer", "bool", "true"),
            ("FlyLooseness", "float", "75.0"), ("FlyLean", "float", "150.0"), ("FlyHairFloat", "bool", "true"), ("FlyClothFloat", "bool", "true")]
SETTINGS = [(k, k, "copy", None) for k, _, _ in _PERSIST]
SG_VARS = [var(k, t, **({"default": d} if d else {})) for k, t, d in _PERSIST]
MGR_VARS = list(SG_VARS)   # same defaults: an old AltUI_Settings.sav without these fields keeps the class default

FLY_CHECKS = ["FlyLook", "FlyDoubleTap", "FlyMouseSteer", "FlyHairFloat", "FlyClothFloat"]
# (variable, min, max, step): Ben's RANGES, step 1
FLY_SLIDERS = [("FlyLooseness", *fmod.RANGES["Looseness"], 1.0), ("FlyLean", *fmod.RANGES["LeanAll"], 1.0)]
FLY_UNITS = {"FlyLean": " %"}
OPT_VARS = [var("OptFlyLooseness", "float"), var("OptFlyLean", "float")]   # the slider positions as last set (Poll Fly Options sees a move)
W_PANEL = M + "/W_AltUI"


def functions():
    """Rebuild Fly Options / Poll Fly Options (patterned on navmap.py's Map options)."""

    def value_text(g, p, pin, unit=""):
        """Whole numbers (step-1 sliders): Round -> Conv_IntToString, plus the unit (Lean: " %")."""
        g.call(p + "r", K_MATH, "Round", inp={"A": pin}); g.call(p + "s", K_STR, "Conv_IntToString", inp={"InInt": "@%sr.ReturnValue" % p}); src = "@%ss.ReturnValue" % p
        if unit: g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": src, "B": unit}); src = "@%sc.ReturnValue" % p
        g.call(p + "t", K_TXT, "Conv_StringToText", inp={"InString": src})
        return "@%st.ReturnValue" % p

    def f_rebuild():
        """The checks and the slider positions / texts from the settings (Range Slider)."""
        g = G(); tail = ["entry"]; inp = {}
        for k in FLY_CHECKS: g.get("g" + k, k); inp[k.lower()] = "@g%s.%s" % (k, k)
        for k, lo, hi, _ in FLY_SLIDERS:
            g.get("g" + k, k); g.n("r" + k, "call_self", function="Range Slider", inp={"value": "@g%s.%s" % (k, k), "lo": str(lo), "hi": str(hi)})
            g.set("o" + k, "Opt" + k, inp={"Opt" + k: "@r%s.v" % k}); tail.append("o" + k)
            inp[k.lower()] = "@r%s.v" % k; inp[k.lower() + " text"] = value_text(g, "vt" + k, "@g%s.%s" % (k, k), FLY_UNITS.get(k, ""))
        g.get("gp", "Panel"); g.call("sfo", W_PANEL, "Set Fly Options", inp=dict(self="@gp.Panel", **inp)); tail.append("sfo")
        g.chain(*tail)
        return fn("Rebuild Fly Options", graph=g)

    def f_poll():
        """Every frame on Options > Fly: a check that changed -> its setting, Apply Flight, saved; a slider that moved -> its value (Range Value,
        stepped), the value texts, Apply Flight, saved soon (the drag goes on)."""
        g = G(); g.get("gc", "OptionsCat"); g.call("isc", K_MATH, "EqualEqual_NameName", inp={"A": "@gc.OptionsCat", "B": "Fly"}); g.branch("bc", "@isc.ReturnValue")
        g.get("gp", "Panel"); g.call("gv", W_PANEL, "Get Fly Options", inp={"self": "@gp.Panel"})
        g.chain("entry", "bc"); prev = ["bc"]; ends = []
        for k in FLY_CHECKS:
            g.get("g" + k, k); g.call("d" + k, K_MATH, "NotEqual_BoolBool", inp={"A": "@gv.%s" % k.lower(), "B": "@g%s.%s" % (k, k)}); g.branch("b" + k, "@d%s.ReturnValue" % k)
            g.set("s" + k, k, inp={k: "@gv.%s" % k.lower()}); g.n("a" + k, "call_self", function="Apply Flight"); g.n("v" + k, "call_self", function="Save Settings")
            for e in prev: g.chain(e, "b" + k)
            g.chain("b" + k, "s" + k, "a" + k, "v" + k); prev = ["v" + k, "b%s:else" % k]
        same = "true"
        for k, _, _, _ in FLY_SLIDERS:
            g.get("go" + k, "Opt" + k); g.call("ne" + k, K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@gv.%s" % k.lower(), "B": "@go%s.Opt%s" % (k, k), "ErrorTolerance": "0.001"})
            g.call("an" + k, K_MATH, "BooleanAND", inp={"A": same, "B": "@ne%s.ReturnValue" % k}); same = "@an%s.ReturnValue" % k
        g.branch("bs", same); tl = []; inp = {}
        for k, lo, hi, step in FLY_SLIDERS:
            g.n("rv" + k, "call_self", function="Range Value", inp={"v": "@gv.%s" % k.lower(), "lo": str(lo), "hi": str(hi), "step": str(step)})
            g.set("sv" + k, k, inp={k: "@rv%s.value" % k}); g.set("so" + k, "Opt" + k, inp={"Opt" + k: "@gv.%s" % k.lower()}); tl += ["sv" + k, "so" + k]
            g.get("gk" + k, k); inp[k.lower()] = "@gv.%s" % k.lower(); inp[k.lower() + " text"] = value_text(g, "vt" + k, "@gk%s.%s" % (k, k), FLY_UNITS.get(k, ""))
        for k in FLY_CHECKS: inp[k.lower()] = "@gv.%s" % k.lower()
        g.get("gp2", "Panel"); g.call("smv", W_PANEL, "Set Fly Options", inp=dict(self="@gp2.Panel", **inp))
        g.n("afs", "call_self", function="Apply Flight"); g.n("svs", "call_self", function="Save Settings Soon")
        for e in prev: g.chain(e, "bs")
        g.chain("bs:else", *tl, "smv", "afs", "svs")
        return fn("Poll Fly Options", graph=g)

    def toggle(name, var_):
        g = G(); g.get("go", var_); g.call("n", K_MATH, "Not_PreBool", inp={"A": "@go.%s" % var_}); g.set("so", var_, inp={var_: "@n.ReturnValue"})
        g.n("af", "call_self", function="Apply Flight"); g.n("sv", "call_self", function="Save Settings"); g.chain("entry", "so", "af", "sv")
        return fn(name, graph=g)

    def f_toggle_float():
        """Hair and clothes float together: both on unless both already are (then both off; different -> both on)."""
        g = G(); g.get("gh", "FlyHairFloat"); g.get("gc", "FlyClothFloat"); g.call("both", K_MATH, "BooleanAND", inp={"A": "@gh.FlyHairFloat", "B": "@gc.FlyClothFloat"})
        g.call("n", K_MATH, "Not_PreBool", inp={"A": "@both.ReturnValue"}); g.set("sh", "FlyHairFloat", inp={"FlyHairFloat": "@n.ReturnValue"}); g.set("sc", "FlyClothFloat", inp={"FlyClothFloat": "@n.ReturnValue"})
        g.n("af", "call_self", function="Apply Flight"); g.n("sv", "call_self", function="Save Settings"); g.chain("entry", "sh", "sc", "af", "sv")
        return fn("Toggle Fly Float", graph=g)

    def f_open_options():
        """"More options...": the Options page on its Fly category (pattern of Select Page / Select Option Cat)."""
        g = G(); g.set("sc", "OptionsCat", inp={"OptionsCat": "Fly"}); g.n("sp", "call_self", function="Select Page", inp={"name": "Options"})   # Select Page marks the category (Set Option Cat) and rebuilds the options
        g.chain("entry", "sc", "sp")
        return fn("Open Fly Options", graph=g)

    return [f_rebuild(), f_poll(), toggle("Toggle Fly Look", "FlyLook"), toggle("Toggle Fly Steer", "FlyMouseSteer"), toggle("Toggle Fly Tap", "FlyDoubleTap"),
            f_toggle_float(), f_open_options()]


MENU_ACTIONS = [("FlyCtxLook", "Toggle Fly Look", None), ("FlyCtxSteer", "Toggle Fly Steer", None), ("FlyCtxTap", "Toggle Fly Tap", None),
                ("FlyCtxFloat", "Toggle Fly Float", None), ("FlyCtxMore", "Open Fly Options", None)]
STRING_KEYS = ["Menu_Fly%s%s" % (n, s) for n in ("Look", "Steer", "Tap", "Float") for s in ("On", "Off")] + ["Menu_FlyMore", "Quick_FlySteer"]
