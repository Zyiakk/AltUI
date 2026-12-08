"""See-through clothes (spec internal design notes).

SlotSheer: <piece>#<slot> or <piece>#* (the whole piece) -> a colour that carries the setting: R = on (the opt-in tick), G = keep the
pattern opaque (trial), A = amount (0 = opaque .. AMOUNT_MAX). A slot entry wins over the piece entry; no entry or R 0 = the game's
material. A see-through slot wears a NEW dynamic instance of M_Sheer (scripts/quickmenu/material.py) with the textures and colours
of the material it wore (copied by parameter name - only materials whose base is the game's ShaderClothes take part). The game's
own instance is never changed; the new one is added to Clothes_Comp.Materials for Color when the old one was there, so the mirror
colours it too. No damage on see-through slots. Put on by Apply Item Colors right after the material swaps (Apply Item Mats On),
before the colours. Saved in the player's Clothes Colors as AltUISheer#<key> with the colour as value (like AltUIMat#)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *

M_SHEER = "/Game/Mod/AltUI/Mat/M_Sheer"
SHADER_CLOTHES = "/Game/Project/Material/ShaderClothes"
ORM_DEFAULT = "/Game/Project/Material/Textures/MetallicDefaultTex"   # ShaderClothes' MetallicTex without an ORM texture of its own
E_PRIM = "/Script/Engine.PrimitiveComponent"; E_MID = "/Script/Engine.MaterialInstanceDynamic"; K_MATLIB = "/Script/Engine.KismetMaterialLibrary"
MAT_IFACE = "/Script/Engine.MaterialInterface"; E_MESHC = "/Script/Engine.MeshComponent"
E_PPV = "/Script/Engine.PostProcessVolume"
M_SHEER_OUTLINE = "/Game/Mod/AltUI/Mat/M_SheerOutline"
GAME_OUTLINE = "/Game/Project/Material/ShaderOutline_Inst"   # the focus outline in every level's post-process volume (Custom Depth only)
BODY_FROM = 0.01  # from this amount a see-through piece hides no part of the body (its Body Mask neutral, see Apply Item Sheer On)
SHEER_STENCIL = 160   # Custom Stencils SHEER_STENCIL .. +SHEER_STENCIL_N-1: one per see-through piece (M_Sheer keeps only the front-most
SHEER_STENCIL_N = 32
# Draw order of see-through pieces, inner to outer by the piece's Type: translucency is sorted per object by distance, so with a
# see-through top under the see-through Harly jacket the two swapped places by view angle and the top covered the jacket's logo
# (play test 2026-12-07). TranslucentSortPriority = layer + SORT_BASE while see-through (negative: hair and effects stay on top of the
# clothes, as when they were opaque), 0 again when not. Unknown types: LAYER_DEFAULT.
SHEER_LAYERS = {"Bra": 0, "Briefs": 0, "Panties": 0, "Swim": 1, "Leotard": 1, "Leggings": 1, "Socks": 1, "Garter": 1, "Shoes": 1,
                "Shirt": 2, "Top": 2, "Pants": 2, "Arms": 2, "Gloves": 2, "Neck": 2, "Boots": 2,
                "Sweater": 3, "Dress": 3, "Suit": 3, "Skirt": 3, "Necklace": 3, "Headwear": 3, "Mask": 3, "Glasses": 3, "Ears": 3, "Acc": 3,
                "Loose": 4, "Corset": 4, "Belt": 5, "Tail": 5, "Coat": 6, "Holster": 7, "Backpack": 7}
LAYER_DEFAULT = 3; SORT_BASE = -10  # layer of its own piece; M_SheerOutline skips the whole range - scripts/quickmenu/material.py)
S_COLSLOTS = M + "/S_ColorSlots"; S_SNAP = M + "/S_Snapshot"; MGR = M + "/BP_AltUIManager"; W_SHEERROW = M + "/W_SheerRow"
SAVE_PREFIX = "AltUISheer#"
AMOUNT_MAX = 0.95; AMOUNT_DEFAULT = 0.5
TEXTURES = ("MainTex", "NormalTex", "MetallicTex"); VECTORS = ("MainColor", "Metallic")
MAP = S_LINCOLOR

VARS = [var("SlotSheer", "name", "map", value_type=MAP), var("SlotSheerLoaded", "bool"), var("SheerFound", "bool"), var("SheerOrm", "bool"),
        var("SheerAnyOk", "bool"), var("SheerAnyOrm", "bool"), var("SheerAnyOn", "bool"), var("SheerHigh", "bool"), var("SheerBodyMask", "name", "map", value_type=MAP), var("SheerStencilIds", "name", "map", value_type="int"), var("SheerStencilCur", "int"), var("SheerMID", "object:" + E_MID), var("SheerOutlineVol", "object:" + E_PPV), var("SheerGameOutline", "object:" + MAT_IFACE), var("SheerCur", "object:" + MAT_IFACE), var("SheerSrc", "object:" + E_MID), var("SheerInfoSrc", "object:" + E_MID), var("SheerStale", "object:" + E_MID, "array"),
        var("SheerKeys", "name", "array"), var("FolSlotSheer", "name", "map", value_type=MAP), var("SheerTmp", "name", "map", value_type=MAP),
        var("LcSheer", "name", "map", value_type=MAP), var("KeepSheer", "name", "map", value_type=MAP), var("OutfitSH", "name", "map", value_type=MAP),
        var("OidSheer", "string", "map", value_type=MAP), var("ShImpSH", "name", "map", value_type=MAP),
        var("ShLkSheer", "name", "map", value_type=MAP), var("CsSheer", "name", "map", value_type=MAP), var("SheerEmpty", "name", "map", value_type=MAP), var("SheerNoNames", "name", "array")]

# called by W_SheerRow (compiled before the manager's UI functions): signatures in gen_manager's UI_SIGNATURES
SIGNATURES = [fn("Sheer Row Changed", [param("key", "name"), param("on", "bool"), param("amount", "float"), param("keep", "bool"), param("push", "bool")])]


def sheer_map(name="map"):
    return param(name, "name", "map", value_type=MAP)


def key_of(g, p, name_pin, slot_pin=None, to_name=True):
    """<name>#<slot> (slot_pin None: <name>#*) as a name pin (to_name False: only the string node <p>c)."""
    g.call(p + "ns", K_STR, "Conv_NameToString", inp={"InName": name_pin}); g.call(p + "h", K_STR, "Concat_StrStr", inp={"A": "@%sns.ReturnValue" % p, "B": "#"})
    if slot_pin is None:
        g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": "@%sh.ReturnValue" % p, "B": "*"})
    else:
        g.call(p + "is", K_STR, "Conv_IntToString", inp={"InInt": slot_pin}); g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": "@%sh.ReturnValue" % p, "B": "@%sis.ReturnValue" % p})
    if not to_name:
        return "@%sc.ReturnValue" % p
    g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p}); return "@%s.ReturnValue" % p


def piece_of(g, p, key_pin):
    """The piece of a key <piece>#<slot|*> (split from the end: piece names may hold a '#') as a name pin."""
    g.call(p + "ks", K_STR, "Conv_NameToString", inp={"InName": key_pin})
    g.call(p + "sp", K_STR, "Split", inp={"SourceString": "@%sks.ReturnValue" % p, "InStr": "#", "SearchCase": "CaseSensitive", "SearchDir": "FromEnd"})
    g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%ssp.LeftS" % p}); return "@%s.ReturnValue" % p


def sel_bool(g, p, pick_a, a, b):
    """(pick_a and a) or (not pick_a and b) as a pin (the math library has no SelectBool)."""
    g.call(p + "a", K_MATH, "BooleanAND", inp={"A": pick_a, "B": a}); g.call(p + "n", K_MATH, "Not_PreBool", inp={"A": pick_a})
    g.call(p + "b", K_MATH, "BooleanAND", inp={"A": "@%sn.ReturnValue" % p, "B": b}); g.call(p, K_MATH, "BooleanOR", inp={"A": "@%sa.ReturnValue" % p, "B": "@%sb.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def f_sheer_in():
    """The setting of one slot in a sheer map: its own entry, else the piece's (<name>#*). on = there is one, its R is set and its
    amount (A) is above 0: at 0 % the slot keeps the game's material (the translucent one lit the piece a little brighter, play
    test 2026-12-07)."""
    g = G()
    ks = key_of(g, "ks", "@entry.name", "@entry.slot"); ka = key_of(g, "ka", "@entry.name")
    g.call("f1", K_MAP, "Map_Find", inp={"TargetMap": "@entry.map", "Key": ks}); g.call("f2", K_MAP, "Map_Find", inp={"TargetMap": "@entry.map", "Key": ka})
    g.call("sel", K_MATH, "SelectColor", inp={"A": "@f1.Value", "B": "@f2.Value", "bPickA": "@f1.ReturnValue"})
    g.call("fd", K_MATH, "BooleanOR", inp={"A": "@f1.ReturnValue", "B": "@f2.ReturnValue"})
    g.call("bc", K_MATH, "BreakColor", inp={"InColor": "@sel.ReturnValue"}); g.call("gt", K_MATH, "Greater_FloatFloat", inp={"A": "@bc.R", "B": "0.5"})
    g.call("ga", K_MATH, "Greater_FloatFloat", inp={"A": "@bc.A", "B": "0.001"}); g.call("gta", K_MATH, "BooleanAND", inp={"A": "@gt.ReturnValue", "B": "@ga.ReturnValue"})
    g.call("on", K_MATH, "BooleanAND", inp={"A": "@fd.ReturnValue", "B": "@gta.ReturnValue"})
    g.link("sel.ReturnValue", "return.v"); g.link("on.ReturnValue", "return.on"); g.link("fd.ReturnValue", "return.found")
    return fn("Sheer In", [sheer_map(), param("name", "name"), param("slot", "int")], [param("v", MAP), param("on", "bool"), param("found", "bool")], graph=g, pure=True)


def f_is_sheer_mat():
    """yes = the material is one of AltUI's see-through instances (base material M_Sheer)."""
    g = G(); g.set("s0", "SheerFound", inp={"SheerFound": "false"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.mat"}); g.branch("bv", "@iv.ReturnValue")
    g.call("bm", MAT_IFACE, "GetBaseMaterial", inp={"self": "@entry.mat"})
    g.call("eq", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@bm.ReturnValue", "B": M_SHEER}); g.set("s1", "SheerFound", inp={"SheerFound": "@eq.ReturnValue"})
    g.get("gf", "SheerFound"); g.link("gf.SheerFound", "return.yes")
    g.chain("entry", "s0", "bv", "bm", "s1", "return"); g.chain("bv:else", "return")
    return fn("Is Sheer Mat", [param("mat", "object:" + MAT_IFACE)], [param("yes", "bool")], graph=g)


def comp(g, char_pin, name_pin):
    """Find the worn piece's component: exec ids [fc, bv, cp]; pins (clothes comp, primitive)."""
    g.call("fc", P_CPB, "Find Clothes Component With Name", inp={"self": char_pin, "name": name_pin})
    g.call("cv", K_SYS, "IsValid", inp={"Object": "@fc.clothes comp"}); g.branch("bv", "@cv.ReturnValue")
    g.cast("cp", E_PRIM, "@fc.clothes comp", pure=False, miss="ignore")
    return ["fc", "bv", "cp"], "@fc.clothes comp", "@cp.AsPrimitive Component"


def f_sheer_slot_info(ui=None):
    """Can the slot of the worn piece be see-through (ok: it shows one of AltUI's see-through instances, or a material whose base is
    the game's ShaderClothes) and does it have a tint mask (orm: an ORM texture of its own - "Keep pattern opaque" needs it)?"""
    g = G(); g.set("s0", "SheerFound", inp={"SheerFound": "false"}); g.set("s1", "SheerOrm", inp={"SheerOrm": "false"})
    ex, cc, cp = comp(g, "@entry.char", "@entry.name")
    g.call("cur", E_PRIM, "GetMaterial", inp={"self": cp, "ElementIndex": "@entry.slot"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@cur.ReturnValue"}); g.branch("biv", "@iv.ReturnValue")
    g.call("bm", MAT_IFACE, "GetBaseMaterial", inp={"self": "@cur.ReturnValue"})
    g.call("iss", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@bm.ReturnValue", "B": M_SHEER}); g.branch("bss", "@iss.ReturnValue")
    g.cast("cm", E_MID, "@cur.ReturnValue", pure=False, miss="ignore")
    g.call("uo", E_MID, "K2_GetScalarParameterValue", inp={"self": "@cm.AsMaterial Instance Dynamic", "ParameterName": "UseOrm"})
    g.call("uog", K_MATH, "Greater_FloatFloat", inp={"A": "@uo.ReturnValue", "B": "0.5"}); g.set("so1", "SheerOrm", inp={"SheerOrm": "@uog.ReturnValue"}); g.set("sf1", "SheerFound", inp={"SheerFound": "true"})
    g.call("isc", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@bm.ReturnValue", "B": SHADER_CLOTHES}); g.branch("bsc", "@isc.ReturnValue")
    # read where Set Slot Sheer On reads: the slot's own dynamic instance as it is; only a plain instance through a child instance.
    # A child of the game's dynamic instance answered MetallicTex None in the game ("Keep pattern opaque" stayed grey on a piece
    # never see-through, Biker jacket, play test 2026-12-08: log "base ShaderClothes MetallicTex None orm false")
    g.cast("scm", E_MID, "@cur.ReturnValue", pure=False); g.set("ssd", "SheerInfoSrc", inp={"SheerInfoSrc": "@scm.AsMaterial Instance Dynamic"})
    g.call("tmp", K_MATLIB, "CreateDynamicMaterialInstance", inp={"Parent": "@cur.ReturnValue", "OptionalName": "None"}); g.set("ssc", "SheerInfoSrc", inp={"SheerInfoSrc": "@tmp.ReturnValue"})
    g.get("gis", "SheerInfoSrc")
    g.call("gt", E_MID, "K2_GetTextureParameterValue", inp={"self": "@gis.SheerInfoSrc", "ParameterName": "MetallicTex"})
    g.call("tv", K_SYS, "IsValid", inp={"Object": "@gt.ReturnValue"}); g.call("nd", K_MATH, "NotEqual_ObjectObject", inp={"A": "@gt.ReturnValue", "B": ORM_DEFAULT})
    g.call("orm", K_MATH, "BooleanAND", inp={"A": "@tv.ReturnValue", "B": "@nd.ReturnValue"}); g.set("so2", "SheerOrm", inp={"SheerOrm": "@orm.ReturnValue"}); g.set("sf2", "SheerFound", inp={"SheerFound": "true"})
    g.get("gf", "SheerFound"); g.get("go", "SheerOrm"); g.link("gf.SheerFound", "return.ok"); g.link("go.SheerOrm", "return.orm")
    lg = []
    if ui is not None and ui.MATLOG:   # MATLOG: why "Keep pattern opaque" stays grey (Biker jacket, play test 2026-12-08)
        lg = ui.mlog(g, "msi", lambda g: ["sheer info ", ui.nstr(g, "msi", "@entry.name"), "#", ui.num(g, "msi", "@entry.slot"), " base ", ui.pathname(g, "msib", "@bm.ReturnValue"),
                                          " UseOrm ", "@" + g.call("msiu", K_STR, "Conv_FloatToString", inp={"InFloat": "@uo.ReturnValue"}) + ".ReturnValue",
                                          " MetallicTex ", ui.pathname(g, "msit", "@gt.ReturnValue"), " valid ", ui.boolstr(g, "msiv", "@tv.ReturnValue"),
                                          " notdefault ", ui.boolstr(g, "msin", "@nd.ReturnValue"), " ok ", ui.boolstr(g, "msio", "@gf.SheerFound"), " orm ", ui.boolstr(g, "msir", "@go.SheerOrm")])
    g.chain("entry", "s0", "s1", *ex, "biv", "bm", "bss", "cm", "uo", "so1", "sf1", *lg, "return"); g.chain("bss:else", "bsc", "scm", "ssd", "gt", "so2", "sf2", *(lg[:1] or ["return"])); g.chain("scm:CastFailed", "tmp", "ssc", "gt")
    for b in ("bv:else", "biv:else", "bsc:else"): g.chain(b, "return")
    return fn("Sheer Slot Info", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int")], [param("ok", "bool"), param("orm", "bool")], graph=g)


def f_sheer_item_info():
    """Sheer Slot Info over every material slot of the Wearer's worn piece: ok = one slot can, orm = one slot that can has a mask."""
    g = G(); g.set("s0", "SheerAnyOk", inp={"SheerAnyOk": "false"}); g.set("s1", "SheerAnyOrm", inp={"SheerAnyOrm": "false"})
    g.n("ms", "call_self", function="Item Mat Slots", inp={"name": "@entry.name"}); g.brk("bms", S_COLSLOTS, "@ms.slots"); g.foreach("fe", "@bms.Idx")
    g.get("gw", "Wearer"); g.n("si", "call_self", function="Sheer Slot Info", inp={"char": "@gw.Wearer", "name": "@entry.name", "slot": "@fe.Array Element"})
    g.get("ga", "SheerAnyOk"); g.call("oa", K_MATH, "BooleanOR", inp={"A": "@ga.SheerAnyOk", "B": "@si.ok"}); g.set("sa", "SheerAnyOk", inp={"SheerAnyOk": "@oa.ReturnValue"})
    g.call("om", K_MATH, "BooleanAND", inp={"A": "@si.ok", "B": "@si.orm"}); g.get("gm", "SheerAnyOrm"); g.call("oo", K_MATH, "BooleanOR", inp={"A": "@gm.SheerAnyOrm", "B": "@om.ReturnValue"})
    g.set("so", "SheerAnyOrm", inp={"SheerAnyOrm": "@oo.ReturnValue"})
    g.get("rk", "SheerAnyOk"); g.get("rm", "SheerAnyOrm"); g.link("rk.SheerAnyOk", "return.ok"); g.link("rm.SheerAnyOrm", "return.orm")
    g.chain("entry", "s0", "s1", "ms", "fe"); g.chain("fe", "si", "sa", "so"); g.chain("fe:Completed", "return")
    return fn("Sheer Item Info", [param("name", "name")], [param("ok", "bool"), param("orm", "bool")], graph=g)


def params(g, p, mid_pin, v_pin):
    """Opacity = 1 - amount (clamped to 0..AMOUNT_MAX), KeepPattern = G of the setting. Returns exec ids."""
    g.call(p + "bc", K_MATH, "BreakColor", inp={"InColor": v_pin}); g.call(p + "cl", K_MATH, "FClamp", inp={"Value": "@%sbc.A" % p, "Min": "0", "Max": str(AMOUNT_MAX)})
    g.call(p + "op", K_MATH, "Subtract_FloatFloat", inp={"A": "1.0", "B": "@%scl.ReturnValue" % p})
    g.call(p + "so", E_MID, "SetScalarParameterValue", inp={"self": mid_pin, "ParameterName": "Opacity", "Value": "@%sop.ReturnValue" % p})
    g.call(p + "kg", K_MATH, "Greater_FloatFloat", inp={"A": "@%sbc.G" % p, "B": "0.5"}); g.call(p + "kf", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@%skg.ReturnValue" % p})
    g.call(p + "sk", E_MID, "SetScalarParameterValue", inp={"self": mid_pin, "ParameterName": "KeepPattern", "Value": "@%skf.ReturnValue" % p})
    # the piece's own Custom Stencil (Apply Item Sheer On sets SheerStencilCur before its slots): M_Sheer drops a layer only behind its own piece
    g.get(p + "gsc", "SheerStencilCur"); g.call(p + "scf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@%sgsc.SheerStencilCur" % p})
    g.call(p + "ss", E_MID, "SetScalarParameterValue", inp={"self": mid_pin, "ParameterName": "StencilId", "Value": "@%sscf.ReturnValue" % p})
    return [p + "so", p + "sk", p + "ss"]


def f_set_slot_sheer_on(log=None):
    """One slot of `char`'s worn piece see-through with setting v. A slot that shows one of AltUI's see-through instances already only
    gets the new amount / keep; any other slot whose material has ShaderClothes as base gets a new instance of M_Sheer with that
    material's textures and colours (read through a child instance: a plain material instance has no getters) - the game's instance
    stays as it is. The new instance joins Materials for Color when the old one was there (the mirror colours it as well)."""
    g = G()
    ex, cc, cp = comp(g, "@entry.char", "@entry.name")
    g.call("cur0", E_PRIM, "GetMaterial", inp={"self": cp, "ElementIndex": "@entry.slot"}); g.set("scur", "SheerCur", inp={"SheerCur": "@cur0.ReturnValue"})
    g.get("cur", "SheerCur"); cur = "@cur.SheerCur"   # kept: GetMaterial is pure and would be read again after SetMaterial
    g.n("ism", "call_self", function="Is Sheer Mat", inp={"mat": cur}); g.branch("bis", "@ism.yes")
    g.cast("cm", E_MID, cur, pure=False, miss="ignore"); upd = params(g, "u", "@cm.AsMaterial Instance Dynamic", "@entry.v")
    g.call("iv", K_SYS, "IsValid", inp={"Object": cur}); g.branch("biv", "@iv.ReturnValue")
    g.call("bm", MAT_IFACE, "GetBaseMaterial", inp={"self": cur})
    g.call("isc", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@bm.ReturnValue", "B": SHADER_CLOTHES}); g.branch("bsc", "@isc.ReturnValue")
    # the source to read from: the slot's own dynamic instance (the game's, or one of AltUI's colours) as it is - the probe read it so;
    # a plain material instance (a swap source) through a child instance, it has no getters
    g.cast("scm", E_MID, cur, pure=False); g.set("ssd", "SheerSrc", inp={"SheerSrc": "@scm.AsMaterial Instance Dynamic"})
    g.call("src0", K_MATLIB, "CreateDynamicMaterialInstance", inp={"Parent": cur, "OptionalName": "None"}); g.set("ssc", "SheerSrc", inp={"SheerSrc": "@src0.ReturnValue"})
    g.get("src", "SheerSrc"); g.n("sj", "sequence", count=1)
    g.call("new", K_MATLIB, "CreateDynamicMaterialInstance", inp={"Parent": M_SHEER, "OptionalName": "None"}); g.set("sn", "SheerMID", inp={"SheerMID": "@new.ReturnValue"})
    mid = "@gmid.SheerMID"; g.get("gmid", "SheerMID"); cp_ex = []
    for i, pn in enumerate(TEXTURES):
        g.call("gt%d" % i, E_MID, "K2_GetTextureParameterValue", inp={"self": "@src.SheerSrc", "ParameterName": pn})
        g.call("st%d" % i, E_MID, "SetTextureParameterValue", inp={"self": mid, "ParameterName": pn, "Value": "@gt%d.ReturnValue" % i}); cp_ex += ["gt%d" % i, "st%d" % i]
    for i, pn in enumerate(VECTORS):
        g.call("gv%d" % i, E_MID, "K2_GetVectorParameterValue", inp={"self": "@src.SheerSrc", "ParameterName": pn})
        g.call("sv%d" % i, E_MID, "SetVectorParameterValue", inp={"self": mid, "ParameterName": pn, "Value": "@gv%d.ReturnValue" % i}); cp_ex += ["gv%d" % i, "sv%d" % i]
    orm = "@gt%d.ReturnValue" % TEXTURES.index("MetallicTex")   # an ORM texture of its own: the game's static switch UseMetallicTex is not readable
    g.call("otv", K_SYS, "IsValid", inp={"Object": orm}); g.call("ond", K_MATH, "NotEqual_ObjectObject", inp={"A": orm, "B": ORM_DEFAULT})
    g.call("oan", K_MATH, "BooleanAND", inp={"A": "@otv.ReturnValue", "B": "@ond.ReturnValue"}); g.call("ouf", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@oan.ReturnValue"})
    g.call("suo", E_MID, "SetScalarParameterValue", inp={"self": mid, "ParameterName": "UseOrm", "Value": "@ouf.ReturnValue"})
    new = params(g, "n", mid, "@entry.v")
    g.call("put", E_PRIM, "SetMaterial", inp={"self": cp, "ElementIndex": "@entry.slot", "Material": mid})
    g.get("gmc", "Materials for Color", cls=P_CC); g.link("fc.clothes comp", "gmc.self")
    g.cast("curm", E_MID, cur, pure=True)   # the list holds dynamic instances
    g.call("inc", K_ARR, "Array_Contains", inp={"TargetArray": "@gmc.Materials for Color", "ItemToFind": "@curm.AsMaterial Instance Dynamic"}); g.branch("binc", "@inc.ReturnValue")
    g.get("gmc2", "Materials for Color", cls=P_CC); g.link("fc.clothes comp", "gmc2.self")
    g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gmc2.Materials for Color", "NewItem": mid})
    g.chain("entry", *ex, "scur", "ism", "bis", "cm", *upd); g.chain("bis:else", "biv", "bm", "bsc", "scm", "ssd", "sj"); g.chain("scm:CastFailed", "src0", "ssc", "sj")
    g.chain("sj", "new", "sn", *cp_ex, "suo", *new, "put", *(log(g) if log else []), "binc", "add")
    return fn("Set Slot Sheer On", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int"), param("v", MAP)], graph=g)


def f_unsheer_slot_on():
    """A slot that shows one of AltUI's see-through instances gets its material back: the swap source when `mats` has one for it
    (Set Slot Mat On), else the game's own instance (Restore Slot Mat On). Other slots are left alone."""
    g = G()
    ex, cc, cp = comp(g, "@entry.char", "@entry.name")
    g.call("cur", E_PRIM, "GetMaterial", inp={"self": cp, "ElementIndex": "@entry.slot"})
    g.n("ism", "call_self", function="Is Sheer Mat", inp={"mat": "@cur.ReturnValue"}); g.branch("bis", "@ism.yes")
    k = key_of(g, "k", "@entry.name", "@entry.slot")
    g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@entry.mats", "Key": k}); g.branch("bsw", "@mf.ReturnValue")
    g.n("ssm", "call_self", function="Set Slot Mat On", inp={"char": "@entry.char", "name": "@entry.name", "slot": "@entry.slot", "source": "@mf.Value"})
    g.n("rsm", "call_self", function="Restore Slot Mat On", inp={"char": "@entry.char", "name": "@entry.name", "slot": "@entry.slot"})
    g.chain("entry", *ex, "ism", "bis", "bsw", "ssm"); g.chain("bsw:else", "rsm")
    return fn("Unsheer Slot On", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int"), param("mats", "name", "map", value_type="string")], graph=g)


def f_drop_stale_sheer():
    """See-through instances in the piece's Materials for Color that no slot shows any more (replaced or put back) leave the list."""
    g = G()
    ex, cc, cp = comp(g, "@entry.char", "@entry.name")
    g.get("gs0", "SheerStale"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gs0.SheerStale"})
    g.get("gmc", "Materials for Color", cls=P_CC); g.link("fc.clothes comp", "gmc.self"); g.foreach("fe", "@gmc.Materials for Color")
    g.call("bm", MAT_IFACE, "GetBaseMaterial", inp={"self": "@fe.Array Element"})
    g.call("iss", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@bm.ReturnValue", "B": M_SHEER})
    g.call("us", E_MESHC, "GetMaterials", inp={"self": "@fc.clothes comp"})
    g.call("ct", K_ARR, "Array_Contains", inp={"TargetArray": "@us.ReturnValue", "ItemToFind": "@fe.Array Element"}); g.call("nct", K_MATH, "Not_PreBool", inp={"A": "@ct.ReturnValue"})
    g.call("st", K_MATH, "BooleanAND", inp={"A": "@iss.ReturnValue", "B": "@nct.ReturnValue"}); g.branch("bst", "@st.ReturnValue")
    g.get("gs1", "SheerStale"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gs1.SheerStale", "NewItem": "@fe.Array Element"})
    g.get("gs2", "SheerStale"); g.foreach("fr", "@gs2.SheerStale")
    g.get("gmc2", "Materials for Color", cls=P_CC); g.link("fc.clothes comp", "gmc2.self")
    g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gmc2.Materials for Color", "Item": "@fr.Array Element"})
    g.chain("entry", *ex, "clr", "fe"); g.chain("fe", "bm", "bst", "add"); g.chain("fe:Completed", "fr"); g.chain("fr", "rm")
    return fn("Drop Stale Sheer", [param("char", "object:" + P_CPB), param("name", "name")], graph=g)


def f_apply_item_sheer_on(ui=None):
    """Every material slot of `char`'s worn piece `name`: see-through by `sheer` (Sheer In: own entry, else the piece's) or, when it
    shows a see-through instance without such a setting, its material back (Unsheer Slot On with the swaps in `mats`)."""
    g = G()
    g.n("ms", "call_self", function="Item Mat Slots", inp={"name": "@entry.name"}); g.brk("bms", S_COLSLOTS, "@ms.slots"); g.foreach("fe", "@bms.Idx")
    g.n("si", "call_self", function="Sheer In", inp={"map": "@entry.sheer", "name": "@entry.name", "slot": "@fe.Array Element"}); g.branch("bon", "@si.on")
    g.n("set", "call_self", function="Set Slot Sheer On", inp={"char": "@entry.char", "name": "@entry.name", "slot": "@fe.Array Element", "v": "@si.v"})
    g.n("off", "call_self", function="Unsheer Slot On", inp={"char": "@entry.char", "name": "@entry.name", "slot": "@fe.Array Element", "mats": "@entry.mats"})
    g.n("dss", "call_self", function="Drop Stale Sheer", inp={"char": "@entry.char", "name": "@entry.name"})
    rb = []
    if ui is not None and ui.MATLOG:   # MATLOG: what each slot shows after all of it (material, colour, opacity, ORM switch, textures read back)
        g.call("rbf", P_CPB, "Find Clothes Component With Name", inp={"self": "@entry.char", "name": "@entry.name"})
        g.cast("rbc", E_PRIM, "@rbf.clothes comp", pure=True); g.call("rbm", E_PRIM, "GetMaterial", inp={"self": "@rbc.AsPrimitive Component", "ElementIndex": "@fe.Array Element"})
        g.cast("rbd", E_MID, "@rbm.ReturnValue", pure=True); mid = "@rbd.AsMaterial Instance Dynamic"
        def sc(p, n): return "@" + g.call(p, K_STR, "Conv_FloatToString", inp={"InFloat": "@" + g.call(p + "v", E_MID, "K2_GetScalarParameterValue", inp={"self": mid, "ParameterName": n}) + ".ReturnValue"}) + ".ReturnValue"
        rb = ui.mlog(g, "mlrb", lambda g: ["sheer shows ", ui.nstr(g, "mlrb", "@entry.name"), "#", ui.num(g, "mlrb", "@fe.Array Element"), " on=", ui.boolstr(g, "mlrb", "@si.on"),
                                           " mat ", ui.pathname(g, "mlrbm", "@rbm.ReturnValue"),
                                           " MainColor ", "@" + g.call("mlrbc", K_STR, "Conv_ColorToString", inp={"InColor": "@" + g.call("mlrbcv", E_MID, "K2_GetVectorParameterValue", inp={"self": mid, "ParameterName": "MainColor"}) + ".ReturnValue"}) + ".ReturnValue",
                                           " Opacity ", sc("mlrbo", "Opacity"), " UseOrm ", sc("mlrbu", "UseOrm"), " Keep ", sc("mlrbk", "KeepPattern"),
                                           " MainTex ", ui.pathname(g, "mlrbt", "@" + g.call("mlrbtv", E_MID, "K2_GetTextureParameterValue", inp={"self": mid, "ParameterName": "MainTex"}) + ".ReturnValue"),
                                           " MetallicTex ", ui.pathname(g, "mlrbx", "@" + g.call("mlrbxv", E_MID, "K2_GetTextureParameterValue", inp={"self": mid, "ParameterName": "MetallicTex"}) + ".ReturnValue")])
        rb = ["rbf", "mlrbcv", "mlrbov", "mlrbuv", "mlrbkv", "mlrbtv", "mlrbxv"] + rb   # the getters are callable nodes: in the chain, else pruned (read as default)
    # the piece draws into Custom Depth while a slot of it is see-through: M_Sheer keeps only the front-most layer of it (translucency
    # writes no depth - the inside of a collar or sleeve was drawn over the outside, play test 2026-12-04)
    g.set("an0", "SheerAnyOn", inp={"SheerAnyOn": "false"}); g.set("an1", "SheerAnyOn", inp={"SheerAnyOn": "true"})
    ex, cc, cp = comp(g, "@entry.char", "@entry.name"); g.get("gan", "SheerAnyOn")
    g.call("rcd", E_PRIM, "SetRenderCustomDepth", inp={"self": cp, "bValue": "@gan.SheerAnyOn"})
    # marked for M_SheerOutline, which takes the game's outline's place (the game outlines all of Custom Depth)
    g.get("gsc", "SheerStencilCur"); g.call("rcs", E_PRIM, "SetCustomDepthStencilValue", inp={"self": cp, "Value": "@gsc.SheerStencilCur"})
    # draw order by layer (SHEER_LAYERS), 0 when the piece is not see-through
    g.get("gty", "Type", cls=P_CC); g.link("fc.clothes comp", "gty.self"); prev = str(LAYER_DEFAULT + SORT_BASE)
    for i, (t, layer) in enumerate(SHEER_LAYERS.items()):
        g.call("ly%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@gty.Type", "B": t})
        g.call("lv%d" % i, K_MATH, "SelectInt", inp={"A": str(layer + SORT_BASE), "B": prev, "bPickA": "@ly%d.ReturnValue" % i}); prev = "@lv%d.ReturnValue" % i
    g.get("gan3", "SheerAnyOn"); g.call("lyo", K_MATH, "SelectInt", inp={"A": prev, "B": "0", "bPickA": "@gan3.SheerAnyOn"})
    g.call("tsp", E_PRIM, "SetTranslucentSortPriority", inp={"self": cp, "NewTranslucentSortPriority": "@lyo.ReturnValue"})
    # one stencil per piece, kept by name: with a see-through top under a see-through jacket the top dropped all of itself behind the
    # jacket's back (both in Custom Depth, the jacket in front; play test 2026-12-07)
    g.get("gsi", "SheerStencilIds"); g.call("sif", K_MAP, "Map_Find", inp={"TargetMap": "@gsi.SheerStencilIds", "Key": "@entry.name"}); g.branch("bsif", "@sif.ReturnValue")
    g.get("gsi2", "SheerStencilIds"); g.call("sil", K_MAP, "Map_Length", inp={"TargetMap": "@gsi2.SheerStencilIds"})
    g.call("sim", K_MATH, "Percent_IntInt", inp={"A": "@sil.ReturnValue", "B": str(SHEER_STENCIL_N)}); g.call("sia", K_MATH, "Add_IntInt", inp={"A": "@sim.ReturnValue", "B": str(SHEER_STENCIL)})
    g.get("gsi3", "SheerStencilIds"); g.call("sad", K_MAP, "Map_Add", inp={"TargetMap": "@gsi3.SheerStencilIds", "Key": "@entry.name", "Value": "@sia.ReturnValue"})
    g.get("gsi4", "SheerStencilIds"); g.call("sif2", K_MAP, "Map_Find", inp={"TargetMap": "@gsi4.SheerStencilIds", "Key": "@entry.name"})
    g.set("ssc", "SheerStencilCur", inp={"SheerStencilCur": "@sif2.Value"})
    g.get("gan2", "SheerAnyOn"); g.branch("bao", "@gan2.SheerAnyOn"); g.n("sol", "call_self", function="Sheer Outline On")
    # the game hides the body under a piece (Body Mask of each worn Clothes_Comp, the minimum of them goes to the body material by
    # update body mask): under a see-through piece the skin was missing - holes under the arms with the wall behind (play test
    # 2026-12-07). From BODY_FROM (any amount above 0; 50 % still left holes below it, play test 2026-12-07) the piece hides
    # nothing; at 0 % it keeps its mask (looks exactly like without the tick). Its own mask is kept in SheerBodyMask and put back when it is less see-through again.
    g.set("hi0", "SheerHigh", inp={"SheerHigh": "false"}); g.set("hi1", "SheerHigh", inp={"SheerHigh": "true"})
    g.call("bsv", K_MATH, "BreakColor", inp={"InColor": "@si.v"}); g.call("ge", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@bsv.A", "B": str(BODY_FROM)}); g.branch("bh", "@ge.ReturnValue")
    g.get("ghi", "SheerHigh"); g.branch("bhi", "@ghi.SheerHigh")
    g.get("gbk", "SheerBodyMask"); g.call("mfh", K_MAP, "Map_Find", inp={"TargetMap": "@gbk.SheerBodyMask", "Key": "@entry.name"}); g.branch("bfh", "@mfh.ReturnValue")
    g.get("gbm", "Body Mask", cls=P_CC); g.link("fc.clothes comp", "gbm.self")
    g.get("gbk2", "SheerBodyMask"); g.call("mah", K_MAP, "Map_Add", inp={"TargetMap": "@gbk2.SheerBodyMask", "Key": "@entry.name", "Value": "@gbm.Body Mask"})
    # R stays the piece's own: it hides only the nipple tips, and update body mask presses the nipples flat (morph "Nipple") only
    # while R < 1 - with R neutral they poked through a tight top from 1 % on (play test 2026-12-07). G (under the breasts, armpits),
    # B (crotch) and A (waist) neutral: those were the holes.
    g.get("gbk5", "SheerBodyMask"); g.call("mfr", K_MAP, "Map_Find", inp={"TargetMap": "@gbk5.SheerBodyMask", "Key": "@entry.name"})
    g.call("bor", K_MATH, "BreakColor", inp={"InColor": "@mfr.Value"})
    g.call("nbm", K_MATH, "MakeColor", inp={"R": "@bor.R", "G": "1.0", "B": "1.0", "A": "1.0"})
    g.set("sbw", "Body Mask", cls=P_CC, inp={"self": cc, "Body Mask": "@nbm.ReturnValue"})
    g.call("ubm1", P_CPB, "update body mask", inp={"self": "@entry.char"})
    g.get("gbk3", "SheerBodyMask"); g.call("mfl", K_MAP, "Map_Find", inp={"TargetMap": "@gbk3.SheerBodyMask", "Key": "@entry.name"}); g.branch("bfl", "@mfl.ReturnValue")
    g.set("sbo", "Body Mask", cls=P_CC, inp={"self": cc, "Body Mask": "@mfl.Value"})
    g.get("gbk4", "SheerBodyMask"); g.call("mrl", K_MAP, "Map_Remove", inp={"TargetMap": "@gbk4.SheerBodyMask", "Key": "@entry.name"})
    g.call("ubm2", P_CPB, "update body mask", inp={"self": "@entry.char"})
    g.chain("entry", "bsif"); g.chain("bsif:else", "sad", "ssc"); g.chain("bsif", "ssc"); g.chain("ssc", "an0", "hi0", "ms", "fe"); g.chain("fe", "bon", "set", "an1", "bh", "hi1", *rb); g.chain("bon:else", "off", *rb)
    if rb: g.chain("bh:else", rb[0])
    g.chain("fe:Completed", "dss", *ex, "rcd", "rcs", "tsp", "bao", "sol", "bhi"); g.chain("bao:else", "bhi")
    g.chain("bhi", "bfh"); g.chain("bfh:else", "mah", "sbw", "ubm1"); g.chain("bfh", "sbw")
    g.chain("bhi:else", "bfl"); g.chain("bfl", "sbo", "mrl", "ubm2")
    return fn("Apply Item Sheer On", [param("char", "object:" + P_CPB), param("name", "name"), sheer_map("sheer"), param("mats", "name", "map", value_type="string")], graph=g)


def f_sheer_outline_on():
    """While a piece is see-through it draws into Custom Depth (M_Sheer), and the game's focus outline outlines everything there - Jodi
    got the yellow item outline (play test 2026-12-07). So: Custom Stencil on (r.CustomDepth 3; the piece gets SHEER_STENCIL), the
    game's outline at weight 0 in every post-process volume of the level, and once per level an unbound volume of AltUI's own with
    M_SheerOutline (the same outline that skips the marked pieces; colour and thickness read from the game's
    instance). Stays until the level ends (it outlines exactly like the game's)."""
    g = G(); g.call("cc", K_SYS, "ExecuteConsoleCommand", inp={"Command": "r.CustomDepth 3"})
    g.set("sgo", "SheerGameOutline", inp={"SheerGameOutline": GAME_OUTLINE})
    g.call("all", K_GS, "GetAllActorsOfClass", inp={"ActorClass": E_PPV}); g.foreach("fv", "@all.OutActors")
    g.cast("cv", E_PPV, "@fv.Array Element", pure=True); g.get("ggo", "SheerGameOutline")
    g.call("w0", E_PPV, "AddOrUpdateBlendable", inp={"self": "@cv.AsPost Process Volume", "InBlendableObject": "@ggo.SheerGameOutline", "InWeight": "0.0"})
    g.get("gov", "SheerOutlineVol"); g.call("ov", K_SYS, "IsValid", inp={"Object": "@gov.SheerOutlineVol"}); g.branch("bov", "@ov.ReturnValue")
    g.call("tf", K_MATH, "MakeTransform", inp={"Scale": "1,1,1"})
    g.n("sp", "spawn", cls=E_PPV, inp={"SpawnTransform": "@tf.ReturnValue", "CollisionHandlingOverride": "AlwaysSpawn"})
    g.set("sv", "SheerOutlineVol", inp={"SheerOutlineVol": "@sp.ReturnValue"})
    g.set("su", "bUnbound", cls=E_PPV, inp={"self": "@sp.ReturnValue", "bUnbound": "true"})
    g.call("rd", K_MATLIB, "CreateDynamicMaterialInstance", inp={"Parent": GAME_OUTLINE, "OptionalName": "None"})
    g.call("md", K_MATLIB, "CreateDynamicMaterialInstance", inp={"Parent": M_SHEER_OUTLINE, "OptionalName": "None"})
    g.call("gth", E_MID, "K2_GetScalarParameterValue", inp={"self": "@rd.ReturnValue", "ParameterName": "OutlineThickness"})
    g.call("sth", E_MID, "SetScalarParameterValue", inp={"self": "@md.ReturnValue", "ParameterName": "OutlineThickness", "Value": "@gth.ReturnValue"})
    vx = []
    for i, pn in enumerate(("OutlineColor",)):   # not SelectionColor: unset in the game, a failed read gave (0,0,0,1) = black picture
        g.call("gc%d" % i, E_MID, "K2_GetVectorParameterValue", inp={"self": "@rd.ReturnValue", "ParameterName": pn})
        g.call("sc%d" % i, E_MID, "SetVectorParameterValue", inp={"self": "@md.ReturnValue", "ParameterName": pn, "Value": "@gc%d.ReturnValue" % i}); vx += ["gc%d" % i, "sc%d" % i]
    g.call("ad", E_PPV, "AddOrUpdateBlendable", inp={"self": "@sp.ReturnValue", "InBlendableObject": "@md.ReturnValue", "InWeight": "1.0"})
    g.chain("entry", "cc", "sgo", "all", "fv"); g.chain("fv", "w0"); g.chain("fv:Completed", "bov")
    g.call("rv", K_SYS, "IsValid", inp={"Object": "@rd.ReturnValue"}); g.branch("brv", "@rv.ReturnValue")   # the game's instance missing: defaults
    g.chain("bov:else", "sp", "sv", "su", "rd", "md", "brv", "gth", "sth", *vx, "ad"); g.chain("brv:else", "ad")
    return fn("Sheer Outline On", [], graph=g)


def f_fol_apply_slot_sheer():
    """A follower's see-through settings onto its worn pieces: Apply Item Sheer On once per piece named in `sheer`."""
    g = G(); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@entry.sheer"}); g.foreach("fk", "@ks.Keys")
    pn = piece_of(g, "pn", "@fk.Array Element")
    g.n("ap", "call_self", function="Apply Item Sheer On", inp={"char": "@entry.char", "name": pn, "sheer": "@entry.sheer", "mats": "@entry.mats"})
    g.chain("entry", "ks", "fk"); g.chain("fk", "ap")
    return fn("Fol Apply Slot Sheer", [param("char", "object:" + P_CPB), sheer_map("sheer"), param("mats", "name", "map", value_type="string")], graph=g)


def f_sheer_row_changed():
    """W_SheerRow: the player changed a see-through row (key <piece>#<slot> or <piece>#*). push: a tick flipped or the first slider move
    since the row was built - one undo step. The setting goes into SlotSheer (also when off: the amount is kept for the next time);
    a tick puts the piece's materials and colours on again (Apply Item Colors), a slider move only updates the see-through instances."""
    g = G(); g.branch("bp", "@entry.push"); g.n("ph", "call_self", function="Push History")
    g.call("r", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@entry.on"}); g.call("gk", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@entry.keep"})
    g.call("cl", K_MATH, "FClamp", inp={"Value": "@entry.amount", "Min": "0", "Max": str(AMOUNT_MAX)})
    g.call("mc", K_MATH, "MakeColor", inp={"R": "@r.ReturnValue", "G": "@gk.ReturnValue", "B": "0.0", "A": "@cl.ReturnValue"})
    g.get("gs", "SlotSheer"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@gs.SlotSheer", "Key": "@entry.key", "Value": "@mc.ReturnValue"})
    pn = piece_of(g, "pn", "@entry.key")
    g.n("aic", "call_self", function="Apply Item Colors", inp={"name": pn})
    g.get("gw", "Wearer"); g.get("gs2", "SlotSheer"); g.get("gm", "SlotMats")
    g.n("ais", "call_self", function="Apply Item Sheer On", inp={"char": "@gw.Wearer", "name": pn, "sheer": "@gs2.SlotSheer", "mats": "@gm.SlotMats"})
    g.n("ss", "call_self", function="Save Settings Soon"); g.branch("bp2", "@entry.push")
    g.chain("entry", "bp", "ph", "add", "bp2"); g.chain("bp:else", "add"); g.chain("bp2", "aic", "ss"); g.chain("bp2:else", "ais", "ss")
    return fn("Sheer Row Changed", [param("key", "name"), param("on", "bool"), param("amount", "float"), param("keep", "bool"), param("push", "bool")], graph=g)


def f_add_sheer_row():
    """A W_SheerRow for the key <name>#<slot> (all: <name>#*) into the open context menu (to_menu) or the material picker's bar.
    The row shows the setting that applies (a slot without its own entry shows the piece's); ok / orm grey it out."""
    g = G()
    g.branch("ball", "@entry.all")
    ka = key_of(g, "ka", "@entry.name"); key_of(g, "ks", "@entry.name", "@entry.slot", to_name=False)
    g.call("kss", K_MATH, "SelectString", inp={"A": "@kac.ReturnValue", "B": "@ksc.ReturnValue", "bPickA": "@entry.all"}); g.call("key", K_STR, "Conv_StringToName", inp={"InString": "@kss.ReturnValue"})
    g.get("gs", "SlotSheer"); g.call("fa", K_MAP, "Map_Find", inp={"TargetMap": "@gs.SlotSheer", "Key": ka})
    g.n("si", "call_self", function="Sheer In", inp={"map": "@gs.SlotSheer", "name": "@entry.name", "slot": "@entry.slot"})
    fd = sel_bool(g, "fd", "@entry.all", "@fa.ReturnValue", "@si.found")
    g.call("vv", K_MATH, "SelectColor", inp={"A": "@fa.Value", "B": "@si.v", "bPickA": "@entry.all"})
    g.call("dflt", K_MATH, "MakeColor", inp={"R": "0.0", "G": "0.0", "B": "0.0", "A": str(AMOUNT_DEFAULT)})
    g.call("v", K_MATH, "SelectColor", inp={"A": "@vv.ReturnValue", "B": "@dflt.ReturnValue", "bPickA": fd}); g.call("bc", K_MATH, "BreakColor", inp={"InColor": "@v.ReturnValue"})
    g.call("on", K_MATH, "Greater_FloatFloat", inp={"A": "@bc.R", "B": "0.5"}); g.call("kp", K_MATH, "Greater_FloatFloat", inp={"A": "@bc.G", "B": "0.5"})
    g.n("ii", "call_self", function="Sheer Item Info", inp={"name": "@entry.name"})
    g.get("gw", "Wearer"); g.n("sl", "call_self", function="Sheer Slot Info", inp={"char": "@gw.Wearer", "name": "@entry.name", "slot": "@entry.slot"})
    g.n("j", "sequence", count=1)
    ok = sel_bool(g, "ok", "@entry.all", "@ii.ok", "@sl.ok"); orm = sel_bool(g, "orm", "@entry.all", "@ii.orm", "@sl.orm")
    return g, "@key.ReturnValue", "@on.ReturnValue", "@bc.A", "@kp.ReturnValue", ok, orm


def functions(ui):
    """The manager's functions (gen_manager_ui: functions(sys.modules[__name__]))."""
    def add_row():
        g, key, on, amount, keep, ok, orm = f_add_sheer_row()
        rw = ui.create_widget(g, "rw", W_SHEERROW); ui.set_manager(g, "rsm", W_SHEERROW, rw)
        g.call("ini", W_SHEERROW, "Init", inp={"self": rw, "key": key, "on": on, "amount": amount, "keep": keep, "ok": ok, "orm": orm,
                                                "cap_on": ui.tt(g, "con", "Menu_Sheer"), "cap_keep": ui.tt(g, "ckp", "Menu_SheerKeep"),
                                                "tip_on": ui.tt(g, "ton", "Tip_Sheer"), "tip_keep": ui.tt(g, "tkp", "Tip_SheerKeep"), "tip_na": ui.tt(g, "tna", "Tip_SheerNa")})
        g.branch("bmn", "@entry.to_menu")
        g.get("gm", "Menu"); g.call("am", M + "/W_ContextMenu", "Add Row", inp={"self": "@gm.Menu", "widget": rw})
        g.get("gp", "Panel"); g.call("ap", M + "/W_AltUI", "Add Mat Pick Sheer", inp={"self": "@gp.Panel", "widget": rw})
        g.chain("entry", "ball", "ii", "j"); g.chain("ball:else", "sl", "j"); g.chain("j", "rw_cr", "rsm", "ini", "bmn", "am"); g.chain("bmn:else", "ap")
        return fn("Add Sheer Row", [param("name", "name"), param("slot", "int"), param("all", "bool"), param("to_menu", "bool")], graph=g)
    def set_log(g):   # MATLOG: what went into the new instance
        return ui.mlog(g, "mlsh", lambda g: ["sheer ", ui.nstr(g, "mlsh", "@entry.name"), "#", ui.num(g, "mlsh", "@entry.slot"), " from ", ui.pathname(g, "mlshc", "@cur.SheerCur"),
                                             " src ", ui.pathname(g, "mlshs", "@src.SheerSrc"), " MainTex ", ui.pathname(g, "mlsh0", "@gt0.ReturnValue"),
                                             " NormalTex ", ui.pathname(g, "mlsh1", "@gt1.ReturnValue"), " MetallicTex ", ui.pathname(g, "mlsh2", "@gt2.ReturnValue"),
                                             " MainColor ", "@" + g.call("mlshv", K_STR, "Conv_ColorToString", inp={"InColor": "@gv0.ReturnValue"}) + ".ReturnValue"])
    return [f_sheer_in(), f_is_sheer_mat(), f_sheer_slot_info(ui), f_sheer_item_info(), f_set_slot_sheer_on(set_log), f_unsheer_slot_on(), f_drop_stale_sheer(), f_sheer_outline_on(),
            f_apply_item_sheer_on(ui), f_fol_apply_slot_sheer(), f_sheer_row_changed(), add_row(), f_load_save_slot_sheer(), f_sync_save_slot_sheer(),
            f_drop_slot_sheer(), f_has_slot_sheer(), f_with_kept_sheer(), f_look_sheer(ui), f_fol_sheer_build()]


def f_drop_slot_sheer():
    """The slot's own see-through entry goes (Material reset: "nimmt den eigenen Eintrag des Slots mit weg"); slot -1 = every slot entry
    of the piece (the piece's own <name>#* stays). found = something went."""
    g = G(); g.set("s0", "SheerFound", inp={"SheerFound": "false"})
    g.get("gs", "SlotSheer"); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@gs.SlotSheer"}); g.set("sk", "SheerKeys", inp={"SheerKeys": "@ks.Keys"})
    g.get("gk", "SheerKeys"); g.foreach("fe", "@gk.SheerKeys")
    g.call("ks2", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    g.call("sp", K_STR, "Split", inp={"SourceString": "@ks2.ReturnValue", "InStr": "#", "SearchCase": "CaseSensitive", "SearchDir": "FromEnd"})
    g.call("ns", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.call("same", K_STR, "EqualEqual_StrStr", inp={"A": "@sp.LeftS", "B": "@ns.ReturnValue"})
    g.call("nall", K_STR, "NotEqual_StrStr", inp={"A": "@sp.RightS", "B": "*"})
    g.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@entry.slot"}); g.call("eqs", K_STR, "EqualEqual_StrStr", inp={"A": "@sp.RightS", "B": "@is.ReturnValue"})
    g.call("any", K_MATH, "Less_IntInt", inp={"A": "@entry.slot", "B": "0"}); g.call("sl", K_MATH, "BooleanOR", inp={"A": "@any.ReturnValue", "B": "@eqs.ReturnValue"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@nall.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@sl.ReturnValue"}); g.branch("b", "@a2.ReturnValue")
    g.get("gs2", "SlotSheer"); g.call("rm", K_MAP, "Map_Remove", inp={"TargetMap": "@gs2.SlotSheer", "Key": "@fe.Array Element"}); g.set("s1", "SheerFound", inp={"SheerFound": "true"})
    g.get("gf", "SheerFound"); g.link("gf.SheerFound", "return.found")
    g.chain("entry", "s0", "ks", "sk", "fe"); g.chain("fe", "b", "rm", "s1"); g.chain("fe:Completed", "return")   # Map_Keys is not pure
    return fn("Drop Slot Sheer", [param("name", "name"), param("slot", "int")], [param("found", "bool")], graph=g)


def f_has_slot_sheer():
    """yes = a slot of the piece has a see-through entry of its own (Material reset then has something to do)."""
    g = G(); g.set("s0", "SheerFound", inp={"SheerFound": "false"})
    g.get("gs", "SlotSheer"); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@gs.SlotSheer"}); g.foreach("fe", "@ks.Keys")
    g.call("ks2", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    g.call("sp", K_STR, "Split", inp={"SourceString": "@ks2.ReturnValue", "InStr": "#", "SearchCase": "CaseSensitive", "SearchDir": "FromEnd"})
    g.call("ns", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.call("same", K_STR, "EqualEqual_StrStr", inp={"A": "@sp.LeftS", "B": "@ns.ReturnValue"})
    g.call("nall", K_STR, "NotEqual_StrStr", inp={"A": "@sp.RightS", "B": "*"}); g.call("a", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@nall.ReturnValue"}); g.branch("b", "@a.ReturnValue")
    g.set("s1", "SheerFound", inp={"SheerFound": "true"})
    g.get("gf", "SheerFound"); g.link("gf.SheerFound", "return.yes")
    g.chain("entry", "s0", "ks", "fe"); g.chain("fe", "b", "s1"); g.chain("fe:Completed", "return")
    return fn("Has Slot Sheer", [param("name", "name")], [param("yes", "bool")], graph=g)


def f_load_save_slot_sheer():
    """Level load / menu figure (after Load Save Slot Mats): SlotSheer from the Wearer's Clothes Colors - AltUISheer#<key> entries with the
    setting as value. A save without them has none."""
    g = G()
    g.get("gs", "SlotSheer"); g.call("clr", K_MAP, "Map_Clear", inp={"TargetMap": "@gs.SlotSheer"})
    g.get("gw", "Wearer"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gw.Wearer"}); g.branch("bv", "@iv.ReturnValue")
    g.get("gw2", "Wearer"); g.get("gcc", "Clothes Colors", cls=P_CPB); g.link("gw2.Wearer", "gcc.self")
    g.call("keys", K_MAP, "Map_Keys", inp={"TargetMap": "@gcc.Clothes Colors"}); g.foreach("fk", "@keys.Keys")
    g.call("k2s", K_STR, "Conv_NameToString", inp={"InName": "@fk.Array Element"})
    g.call("sw", K_STR, "StartsWith", inp={"SourceString": "@k2s.ReturnValue", "InPrefix": SAVE_PREFIX, "SearchCase": "CaseSensitive"}); g.branch("bsw", "@sw.ReturnValue")
    g.call("rc", K_STR, "RightChop", inp={"SourceString": "@k2s.ReturnValue", "Count": str(len(SAVE_PREFIX))}); g.call("rn", K_STR, "Conv_StringToName", inp={"InString": "@rc.ReturnValue"})
    g.get("gw3", "Wearer"); g.get("gcc2", "Clothes Colors", cls=P_CPB); g.link("gw3.Wearer", "gcc2.self")
    g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gcc2.Clothes Colors", "Key": "@fk.Array Element"})
    g.get("gs2", "SlotSheer"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@gs2.SlotSheer", "Key": "@rn.ReturnValue", "Value": "@mf.Value"})
    g.n("wip", "call_self", function="Wearer Is Player"); g.set("sld", "SlotSheerLoaded", inp={"SlotSheerLoaded": "@wip.yes"})
    g.set("sld0", "SlotSheerLoaded", inp={"SlotSheerLoaded": "false"})
    g.chain("entry", "clr", "bv", "keys", "fk"); g.chain("fk", "bsw", "add"); g.chain("fk:Completed", "sld"); g.chain("bv:else", "sld0")
    return fn("Load Save Slot Sheer", graph=g)


def f_sync_save_slot_sheer():
    """SlotSheer -> the player's Clothes Colors as AltUISheer#<key> = setting (stale or changed ones out, new ones in). Sets SyncChanged
    for the caller (Sync Save Slot Colors writes TKAPlayer). Only on the player's own figure and after Load Save Slot Sheer."""
    g = G()
    g.n("wip", "call_self", function="Wearer Is Player"); g.get("gld", "SlotSheerLoaded")
    g.call("ok", K_MATH, "BooleanAND", inp={"A": "@wip.yes", "B": "@gld.SlotSheerLoaded"}); g.branch("bok", "@ok.ReturnValue")
    g.get("gpl", "Player"); g.get("gcc", "Clothes Colors", cls=P_CPB); g.link("gpl.Player", "gcc.self")
    g.call("keys", K_MAP, "Map_Keys", inp={"TargetMap": "@gcc.Clothes Colors"}); g.set("sk", "TmpNamesSync", inp={"TmpNamesSync": "@keys.Keys"})
    g.get("gk", "TmpNamesSync"); g.foreach("fk", "@gk.TmpNamesSync")
    g.call("k2s", K_STR, "Conv_NameToString", inp={"InName": "@fk.Array Element"})
    g.call("sw", K_STR, "StartsWith", inp={"SourceString": "@k2s.ReturnValue", "InPrefix": SAVE_PREFIX, "SearchCase": "CaseSensitive"}); g.branch("bsw", "@sw.ReturnValue")
    g.call("rc", K_STR, "RightChop", inp={"SourceString": "@k2s.ReturnValue", "Count": str(len(SAVE_PREFIX))}); g.call("ln", K_STR, "Conv_StringToName", inp={"InString": "@rc.ReturnValue"})
    g.get("gs", "SlotSheer"); g.call("own", K_MAP, "Map_Find", inp={"TargetMap": "@gs.SlotSheer", "Key": "@ln.ReturnValue"})
    g.get("gpl2", "Player"); g.get("gcc2", "Clothes Colors", cls=P_CPB); g.link("gpl2.Player", "gcc2.self")
    g.call("sv", K_MAP, "Map_Find", inp={"TargetMap": "@gcc2.Clothes Colors", "Key": "@fk.Array Element"})
    g.call("eq", K_MATH, "EqualEqual_LinearColorLinearColor", inp={"A": "@own.Value", "B": "@sv.Value"})
    g.call("keep", K_MATH, "BooleanAND", inp={"A": "@own.ReturnValue", "B": "@eq.ReturnValue"}); g.branch("bkeep", "@keep.ReturnValue")
    g.get("gpl3", "Player"); g.get("gcc3", "Clothes Colors", cls=P_CPB); g.link("gpl3.Player", "gcc3.self")
    g.call("rm", K_MAP, "Map_Remove", inp={"TargetMap": "@gcc3.Clothes Colors", "Key": "@fk.Array Element"}); g.set("sc1", "SyncChanged", inp={"SyncChanged": "true"})
    g.get("gs2", "SlotSheer"); g.call("okeys", K_MAP, "Map_Keys", inp={"TargetMap": "@gs2.SlotSheer"}); g.foreach("fo", "@okeys.Keys")
    g.call("o2s", K_STR, "Conv_NameToString", inp={"InName": "@fo.Array Element"})
    g.call("pk", K_STR, "Concat_StrStr", inp={"A": SAVE_PREFIX, "B": "@o2s.ReturnValue"}); g.call("pkn", K_STR, "Conv_StringToName", inp={"InString": "@pk.ReturnValue"})
    g.get("gs3", "SlotSheer"); g.call("ov", K_MAP, "Map_Find", inp={"TargetMap": "@gs3.SlotSheer", "Key": "@fo.Array Element"})
    g.get("gpl4", "Player"); g.get("gcc4", "Clothes Colors", cls=P_CPB); g.link("gpl4.Player", "gcc4.self")
    g.call("cur", K_MAP, "Map_Find", inp={"TargetMap": "@gcc4.Clothes Colors", "Key": "@pkn.ReturnValue"})
    g.call("same", K_MATH, "EqualEqual_LinearColorLinearColor", inp={"A": "@cur.Value", "B": "@ov.Value"})
    g.call("there", K_MATH, "BooleanAND", inp={"A": "@cur.ReturnValue", "B": "@same.ReturnValue"}); g.branch("bthere", "@there.ReturnValue")
    g.get("gpl5", "Player"); g.get("gcc5", "Clothes Colors", cls=P_CPB); g.link("gpl5.Player", "gcc5.self")
    g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@gcc5.Clothes Colors", "Key": "@pkn.ReturnValue", "Value": "@ov.Value"}); g.set("sc2", "SyncChanged", inp={"SyncChanged": "true"})
    g.chain("entry", "bok", "keys", "sk", "fk"); g.chain("fk", "bsw", "bkeep"); g.chain("bkeep:else", "rm", "sc1")
    g.chain("fk:Completed", "okeys", "fo"); g.chain("fo", "bthere"); g.chain("bthere:else", "add", "sc2")
    return fn("Sync Save Slot Sheer", graph=g)


def f_with_kept_sheer():
    """The look's see-through settings plus those of the kept pieces from SlotSheer now (keepitems.py, as With Kept Mats)."""
    g = G(); g.set("s0", "KeepSheer", inp={"KeepSheer": "@entry.next"})
    g.get("gs", "SlotSheer"); g.call("keys", K_MAP, "Map_Keys", inp={"TargetMap": "@gs.SlotSheer"}); g.foreach("fk", "@keys.Keys")
    g.call("k2s", K_STR, "Conv_NameToString", inp={"InName": "@fk.Array Element"})
    g.call("sp", K_STR, "Split", inp={"SourceString": "@k2s.ReturnValue", "InStr": "#", "SearchCase": "CaseSensitive", "SearchDir": "FromStart"})
    g.call("n2n", K_STR, "Conv_StringToName", inp={"InString": "@sp.LeftS"})
    g.get("gk", "KeptOn"); g.call("in", K_ARR, "Array_Contains", inp={"TargetArray": "@gk.KeptOn", "ItemToFind": "@n2n.ReturnValue"}); g.branch("bin", "@in.ReturnValue")
    g.get("gs2", "SlotSheer"); g.call("cf", K_MAP, "Map_Find", inp={"TargetMap": "@gs2.SlotSheer", "Key": "@fk.Array Element"})
    g.get("gkm", "KeepSheer"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@gkm.KeepSheer", "Key": "@fk.Array Element", "Value": "@cf.Value"})
    g.get("gkm2", "KeepSheer"); g.link("gkm2.KeepSheer", "return.sheer")
    g.chain("entry", "s0", "keys", "fk"); g.chain("fk", "bin", "add"); g.chain("fk:Completed", "return")
    return fn("With Kept Sheer", [sheer_map("next")], [sheer_map("sheer")], graph=g)


def f_look_sheer(ui):
    """The see-through settings after a snapshot, as Look Mats: merged (a look, an outfit) - the save's stay, only the snapshot's worn
    pieces take the snapshot's; replaced (undo / redo) - the snapshot's map as it is. Kept pieces keep theirs either way."""
    g = G(); g.brk("bs", S_SNAP, "@entry.snap"); g.get("gpm", "PendingMerge"); g.branch("bm", "@gpm.PendingMerge")
    g.n("wks", "call_self", function="With Kept Sheer", inp={"next": "@bs.SlotSheer"}); g.set("rs", "LcSheer", inp={"LcSheer": "@wks.sheer"})
    g.chain("entry", "bm"); g.chain("bm:else", "wks", "rs", "return")
    g.get("gs", "SlotSheer"); g.set("ms", "LcSheer", inp={"LcSheer": "@gs.SlotSheer"}); g.get("gs1", "SlotSheer"); g.call("ok", K_MAP, "Map_Keys", inp={"TargetMap": "@gs1.SlotSheer"}); g.foreach("fo", "@ok.Keys")
    g.branch("bo", ui.snap_piece_of(g, "po", "@fo.Array Element")); g.get("glm", "LcSheer"); g.call("ro", K_MAP, "Map_Remove", inp={"TargetMap": "@glm.LcSheer", "Key": "@fo.Array Element"})
    g.call("nk", K_MAP, "Map_Keys", inp={"TargetMap": "@bs.SlotSheer"}); g.foreach("fn", "@nk.Keys"); g.branch("bn", ui.snap_piece_of(g, "pn", "@fn.Array Element"))
    g.call("nf", K_MAP, "Map_Find", inp={"TargetMap": "@bs.SlotSheer", "Key": "@fn.Array Element"}); g.get("glm2", "LcSheer"); g.call("na", K_MAP, "Map_Add", inp={"TargetMap": "@glm2.LcSheer", "Key": "@fn.Array Element", "Value": "@nf.Value"})
    g.chain("bm", "ms", "ok", "fo"); g.chain("fo", "bo", "ro"); g.chain("fo:Completed", "nk", "fn"); g.chain("fn", "bn", "na"); g.chain("fn:Completed", "return")
    g.get("gom", "LcSheer"); g.link("gom.LcSheer", "return.sheer")
    return fn("Look Sheer", [param("snap", "struct:" + S_SNAP)], [sheer_map("sheer")], graph=g)



def f_fol_sheer_build():
    """FolSlotSheer for a follower: Jodi's see-through settings (SlotSheer) of the pieces in `pieces` (and `one`) that are not in `except`
    (keys starting with "<piece>#", like the slot colours, followers.slot_keys_of), then the record's own on top."""
    g = G(); g.get("g0", "FolSlotSheer"); g.call("clr", K_MAP, "Map_Clear", inp={"TargetMap": "@g0.FolSlotSheer"})
    g.get("gs", "SlotSheer"); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@gs.SlotSheer"}); g.set("sk", "SheerKeys", inp={"SheerKeys": "@ks.Keys"})
    g.get("gk", "SheerKeys"); g.foreach("fk", "@gk.SheerKeys"); g.call("kn", K_STR, "Conv_NameToString", inp={"InName": "@fk.Array Element"})
    g.get("gs2", "SlotSheer"); g.call("kv", K_MAP, "Map_Find", inp={"TargetMap": "@gs2.SlotSheer", "Key": "@fk.Array Element"})
    def take(p, piece_pin):
        g.call(p + "ex", K_ARR, "Array_Contains", inp={"TargetArray": "@entry.except", "ItemToFind": piece_pin}); g.call(p + "nx", K_MATH, "Not_PreBool", inp={"A": "@%sex.ReturnValue" % p})
        g.call(p + "nn", K_MATH, "NotEqual_NameName", inp={"A": piece_pin, "B": "None"})
        g.call(p + "ps", K_STR, "Conv_NameToString", inp={"InName": piece_pin}); g.call(p + "pp", K_STR, "Concat_StrStr", inp={"A": "@%sps.ReturnValue" % p, "B": "#"})
        g.call(p + "sw", K_STR, "StartsWith", inp={"SourceString": "@kn.ReturnValue", "InPrefix": "@%spp.ReturnValue" % p, "SearchCase": "CaseSensitive"})
        g.call(p + "a1", K_MATH, "BooleanAND", inp={"A": "@%snx.ReturnValue" % p, "B": "@%snn.ReturnValue" % p}); g.call(p + "a2", K_MATH, "BooleanAND", inp={"A": "@%sa1.ReturnValue" % p, "B": "@%ssw.ReturnValue" % p})
        g.branch(p + "b", "@%sa2.ReturnValue" % p)
        g.get(p + "g", "FolSlotSheer"); g.call(p + "add", K_MAP, "Map_Add", inp={"TargetMap": "@%sg.FolSlotSheer" % p, "Key": "@fk.Array Element", "Value": "@kv.Value"})
        g.chain(p + "b", p + "add"); return p + "b"
    g.foreach("fp", "@entry.pieces"); tp = take("tp", "@fp.Array Element"); to = take("to", "@entry.one")
    g.call("rk", K_MAP, "Map_Keys", inp={"TargetMap": "@entry.record"}); g.foreach("fr", "@rk.Keys")
    g.call("rv", K_MAP, "Map_Find", inp={"TargetMap": "@entry.record", "Key": "@fr.Array Element"})
    g.get("gr", "FolSlotSheer"); g.call("ra", K_MAP, "Map_Add", inp={"TargetMap": "@gr.FolSlotSheer", "Key": "@fr.Array Element", "Value": "@rv.Value"})
    g.chain("entry", "clr", "ks", "sk", "fk"); g.chain("fk", "fp"); g.chain("fp", tp); g.chain("fp:Completed", to); g.chain("fk:Completed", "rk", "fr"); g.chain("fr", "ra")
    return fn("Fol Sheer Build", [param("pieces", "name", "array"), param("one", "name"), param("except", "name", "array"), sheer_map("record")], graph=g)
