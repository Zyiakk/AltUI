"""Own skins of body chips: bodypak writes /Game/Mod/<chip>/<chip>_Skins (rows Skin_0..Skin_4 of the game's SkinTable, SkinStruct) and
a Mod_SkinTable with one extra entry per own diffuse. While that chip is worn and its switch is on (not in ChipSkinsOff), AltUI puts
the row of the current Skin Name on Jodi (Character_Player_Base.Change Skin Textures). Saved stays the game's row name only."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from bpdsl import *
import bodyscale_groups as bg
import survivor as sv

SUFFIX = "_Skins"                       # bodyskins.TABLE_SUFFIX
TEX = "/Script/Engine.Texture"
MID = "/Script/Engine.MaterialInstanceDynamic"; RT = "/Script/Engine.TextureRenderTarget2D"
MENU_ACTION = "ChipSkinsToggle"
STR_ON, STR_OFF = "Menu_ChipSkinsOn", "Menu_ChipSkinsOff"   # menu text when the switch is off / on
SETTINGS = [("ChipSkinsOff", "ChipSkinsOff", "copy", None)]   # chips whose own skins are switched off (default on = no entry)
SG_VARS = [var("ChipSkinsOff", "name", "array")]
MGR_VARS = [var("ChipSkinsOff", "name", "array"), var("ChipSkinMods", "name", "array"), var("ChipSkinTable", "object:" + E_DATATABLE),
            var("ChipSkinTableOf", "name"), var("ChipSkinOk", "bool"), var("ChipSkinD", "object:" + TEX), var("ChipSkinN", "object:" + TEX),
            var("MutChipBody", "name")]
SIGNATURES = [fn("Chip Skin Row", [param("body", "name"), param("skin", "name")], [param("ok", "bool"), param("diffuse", "object:" + TEX), param("normal", "object:" + TEX)]),
              fn("Apply Chip Skin"), fn("Chip Skin Watch"), fn("Toggle Chip Skins", [param("name", "name")]),
              fn("Chip Skin Name", [param("row", "name")], [param("found", "bool"), param("s", "string")], pure=True),
              fn("Body Of Mesh Path", [param("path", "string")], [param("body", "name")], pure=True)]


def f_chip_skin_row():
    """The chip `body`'s own version of the game's skin row `skin`: ok = the chip has one and its switch is on. The table
    /Game/Mod/<body>/<body>_Skins is loaded once per body (ChipSkinTableOf; a chip without one keeps None)."""
    g = G(); g.set("s0", "ChipSkinOk", inp={"ChipSkinOk": "false"})
    g.call("nn", K_MATH, "NotEqual_NameName", inp={"A": "@entry.body", "B": "None"})
    g.get("goff", "ChipSkinsOff"); g.call("off", K_ARR, "Array_Contains", inp={"TargetArray": "@goff.ChipSkinsOff", "ItemToFind": "@entry.body"})
    g.call("on", K_MATH, "Not_PreBool", inp={"A": "@off.ReturnValue"}); g.call("go", K_MATH, "BooleanAND", inp={"A": "@nn.ReturnValue", "B": "@on.ReturnValue"}); g.branch("bgo", "@go.ReturnValue")
    g.get("gcsm", "ChipSkinMods"); g.call("hcs", K_ARR, "Array_Contains", inp={"TargetArray": "@gcsm.ChipSkinMods", "ItemToFind": "@entry.body"}); g.branch("bhcs", "@hcs.ReturnValue")
    g.get("gof", "ChipSkinTableOf"); g.call("same", K_MATH, "EqualEqual_NameName", inp={"A": "@gof.ChipSkinTableOf", "B": "@entry.body"}); g.branch("bsame", "@same.ReturnValue")
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@entry.body"})
    path = ["/Game/Mod/", "@n2s.ReturnValue", "/", "@n2s.ReturnValue", SUFFIX + ".", "@n2s.ReturnValue", SUFFIX]
    pin = path[0]
    for i, part in enumerate(path[1:]):
        g.call("p%d" % i, K_STR, "Concat_StrStr", inp={"A": pin, "B": part}); pin = "@p%d.ReturnValue" % i
    g.call("sp", K_SYS, "MakeSoftObjectPath", inp={"PathString": pin}); g.call("sr", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@sp.ReturnValue"})
    g.call("ld", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@sr.ReturnValue"}); g.cast("ct", E_DATATABLE, "@ld.ReturnValue")   # pure cast: None when missing
    g.set("stb", "ChipSkinTable", inp={"ChipSkinTable": "@ct.AsData Table"}); g.set("sof", "ChipSkinTableOf", inp={"ChipSkinTableOf": "@entry.body"})
    g.get("gtb", "ChipSkinTable"); g.call("vt", K_SYS, "IsValid", inp={"Object": "@gtb.ChipSkinTable"}); g.branch("bvt", "@vt.ReturnValue")
    g.n("row", "get_row", inp={"DataTable": "@gtb.ChipSkinTable", "RowName": "@entry.skin"}, miss="ignore"); g.brk("br", P_SKIN_S, "@row.OutRow")
    g.set("sd", "ChipSkinD", inp={"ChipSkinD": "@br.diffusetexture"}); g.set("sn", "ChipSkinN", inp={"ChipSkinN": "@br.normaltexture"})
    g.call("vd", K_SYS, "IsValid", inp={"Object": "@br.diffusetexture"}); g.set("sok", "ChipSkinOk", inp={"ChipSkinOk": "@vd.ReturnValue"})
    g.get("rok", "ChipSkinOk"); g.get("rd", "ChipSkinD"); g.get("rn", "ChipSkinN")
    g.link("rok.ChipSkinOk", "return.ok"); g.link("rd.ChipSkinD", "return.diffuse"); g.link("rn.ChipSkinN", "return.normal")
    g.chain("entry", "s0", "bgo", "bhcs", "bsame", "bvt", "row", "sd", "sn", "sok", "return")
    g.chain("bgo:else", "return"); g.chain("bhcs:else", "return"); g.chain("bsame:else", "ld", "stb", "sof", "bvt"); g.chain("bvt:else", "return"); g.chain("row:Row Not Found", "return")
    return fn("Chip Skin Row", [param("body", "name"), param("skin", "name")], [param("ok", "bool"), param("diffuse", "object:" + TEX), param("normal", "object:" + TEX)], graph=g)


def f_apply_chip_skin(makeup_data):
    """The worn chip's own version of the current skin onto Wearer (Jodi or the main menu's figure), if it has one and its switch
    is on; else nothing (the game's skin is already there). The caller runs Apply Jodi Mutation after it (directly or through Apply
    Eye Colors): Mutation Orig Of takes this MainTex as the original, so a mutation mixes on the chip's skin."""
    g = G(); g.get("gw", "Wearer"); g.call("vw", K_SYS, "IsValid", inp={"Object": "@gw.Wearer"}); g.branch("bvw", "@vw.ReturnValue")
    makeup_data(g, "md"); g.get("gsn", "Skin Name", cls=P_MAKEUP_SAVE); g.link("md.Makeup Data", "gsn.self")
    g.get("gcb", "CurrentBody"); g.n("row", "call_self", function="Chip Skin Row", inp={"body": "@gcb.CurrentBody", "skin": "@gsn.Skin Name"}); g.branch("bok", "@row.ok")
    g.call("cst", P_CPB, "Change Skin Textures", inp={"self": "@gw.Wearer", "diffuse": "@row.diffuse", "normal": "@row.normal"})
    g.chain("entry", "bvw", "md", "row", "bok", "cst")
    return fn("Apply Chip Skin", graph=g)


def f_chip_skin_watch(makeup_data):
    """Rides on Mutation Watch (every second in a level, before its mutation part): the game put a skin on by itself (the mirror,
    a cutscene, Load Player Makeup) - Body Material's MainTex is neither the chip's version of the current row nor a render target
    (a mutation's colour, kept by Mutation Watch) -> Apply Chip Skin. Cheap: a cached row and one parameter read."""
    g = G(); g.get("gw", "Wearer"); g.call("vw", K_SYS, "IsValid", inp={"Object": "@gw.Wearer"}); g.branch("bvw", "@vw.ReturnValue")
    makeup_data(g, "md"); g.get("gsn", "Skin Name", cls=P_MAKEUP_SAVE); g.link("md.Makeup Data", "gsn.self")
    g.get("gcb", "CurrentBody"); g.n("row", "call_self", function="Chip Skin Row", inp={"body": "@gcb.CurrentBody", "skin": "@gsn.Skin Name"}); g.branch("bok", "@row.ok")
    g.get("gbm", "Body Material", cls=P_CPB); g.link("gw.Wearer", "gbm.self"); g.call("vbm", K_SYS, "IsValid", inp={"Object": "@gbm.Body Material"}); g.branch("bvbm", "@vbm.ReturnValue")
    g.call("mt", MID, "K2_GetTextureParameterValue", inp={"self": "@gbm.Body Material", "ParameterName": "MainTex"})   # impure: in the chain
    g.cast("crt", RT, "@mt.ReturnValue"); g.call("isrt", K_SYS, "IsValid", inp={"Object": "@crt.AsTexture Render Target 2D"})
    g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@mt.ReturnValue", "B": "@row.diffuse"})
    g.call("keep", K_MATH, "BooleanOR", inp={"A": "@isrt.ReturnValue", "B": "@same.ReturnValue"}); g.branch("bkeep", "@keep.ReturnValue")
    g.n("acs", "call_self", function="Apply Chip Skin")
    g.chain("entry", "bvw", "md", "row", "bok", "bvbm", "mt", "bkeep"); g.chain("bkeep:else", "acs")
    return fn("Chip Skin Watch", graph=g)


def f_body_of_mesh_path():
    """Pure: the chip of a body mesh path ("/Game/Mod/<chip>/Female.Female" -> <chip>; the game's NPC_Fe -> survivor.CHIP), None for any other path (the standard body)."""
    g = G(); g.call("isg", K_STR, "StartsWith", inp={"SourceString": "@entry.path", "InPrefix": "/Game/Mod/", "SearchCase": "IgnoreCase"})
    g.call("rc", K_STR, "RightChop", inp={"SourceString": "@entry.path", "Count": "10"})
    g.call("sp", K_STR, "Split", inp={"SourceString": "@rc.ReturnValue", "InStr": "/", "SearchCase": "CaseSensitive", "SearchDir": "FromStart"})
    g.call("ok", K_MATH, "BooleanAND", inp={"A": "@isg.ReturnValue", "B": "@sp.ReturnValue"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@sp.LeftS", "B": "None", "bPickA": "@ok.ReturnValue"})
    g.call("isv", K_STR, "StartsWith", inp={"SourceString": "@entry.path", "InPrefix": sv.MESH.split(".")[0] + ".", "SearchCase": "IgnoreCase"})
    g.call("sel2", K_MATH, "SelectString", inp={"A": sv.CHIP, "B": "@sel.ReturnValue", "bPickA": "@isv.ReturnValue"})
    g.call("nm", K_STR, "Conv_StringToName", inp={"InString": "@sel2.ReturnValue"}); g.link("nm.ReturnValue", "return.body")
    return fn("Body Of Mesh Path", [param("path", "string")], [param("body", "name")], graph=g, pure=True)


def f_toggle_chip_skins(makeup_data):
    """Menu of a body chip with own skins: its switch (ChipSkinsOff, saved). On the worn chip it takes effect at once: the game's
    row again (Change Skin), then the chip's version if on, then the mutation on top."""
    g = G(); g.get("go", "ChipSkinsOff"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@go.ChipSkinsOff", "ItemToFind": "@entry.name"}); g.branch("bh", "@has.ReturnValue")
    g.get("go2", "ChipSkinsOff"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@go2.ChipSkinsOff", "Item": "@entry.name"})
    g.get("go3", "ChipSkinsOff"); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": "@go3.ChipSkinsOff", "NewItem": "@entry.name"})
    g.n("sv", "call_self", function="Save Settings")
    g.get("gcb", "CurrentBody"); g.call("cur", K_MATH, "EqualEqual_NameName", inp={"A": "@gcb.CurrentBody", "B": "@entry.name"}); g.branch("bcur", "@cur.ReturnValue")
    makeup_data(g, "md"); g.get("gsn", "Skin Name", cls=P_MAKEUP_SAVE); g.link("md.Makeup Data", "gsn.self")
    # Wearer may be the main menu's figure (a Jodi Base, no Change Skin): the game's row of the SkinTable onto it, as Change Skin does
    g.get("gpl", "Wearer"); g.n("srow", "get_row", table=P_SKIN_T, inp={"RowName": "@gsn.Skin Name"}, miss="ignore"); g.brk("sbr", P_SKIN_S, "@srow.OutRow")
    g.call("cs", P_CPB, "Change Skin Textures", inp={"self": "@gpl.Wearer", "diffuse": "@sbr.diffusetexture", "normal": "@sbr.normaltexture"})
    g.n("acs", "call_self", function="Apply Chip Skin"); g.n("ajm", "call_self", function="Apply Jodi Mutation")
    g.chain("entry", "bh", "rm", "sv"); g.chain("bh:else", "ad", "sv"); g.chain("sv", "bcur", "md", "srow", "cs", "acs", "ajm")
    return fn("Toggle Chip Skins", [param("name", "name")], graph=g)


def f_chip_skin_name():
    """Pure: an extra entry of a body chip ("<chip>_<file>" in Mod_SkinTable, from a mod named BodyAltUI_* or Body_*) as "<File> (<chip
    caption>)": "BodyAltUI_MYBody_skin_adeline" -> "Adeline (MY Body)". found = false for every other row."""
    g = G(); g.n("rm", "call_self", function="Row Mod", inp={"kind": "skin", "row": "@entry.row"})
    g.call("ms", K_STR, "Conv_NameToString", inp={"InName": "@rm.mod"}); g.call("rs", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"})
    g.call("isb1", K_STR, "StartsWith", inp={"SourceString": "@ms.ReturnValue", "InPrefix": bg.MOD_PREFIXES[0], "SearchCase": "CaseSensitive"})
    g.call("isb2", K_STR, "StartsWith", inp={"SourceString": "@ms.ReturnValue", "InPrefix": bg.MOD_PREFIXES[1], "SearchCase": "CaseSensitive"})   # Body_: what releases up to 1.4.0 wrote
    g.call("isb", K_MATH, "BooleanOR", inp={"A": "@isb1.ReturnValue", "B": "@isb2.ReturnValue"})
    g.call("mp", K_STR, "Concat_StrStr", inp={"A": "@ms.ReturnValue", "B": "_"})
    g.call("own", K_STR, "StartsWith", inp={"SourceString": "@rs.ReturnValue", "InPrefix": "@mp.ReturnValue", "SearchCase": "IgnoreCase"})
    g.call("f1", K_MATH, "BooleanAND", inp={"A": "@rm.found", "B": "@isb.ReturnValue"}); g.call("f2", K_MATH, "BooleanAND", inp={"A": "@f1.ReturnValue", "B": "@own.ReturnValue"})
    g.call("ml", K_STR, "Len", inp={"S": "@mp.ReturnValue"}); g.call("rest", K_STR, "RightChop", inp={"SourceString": "@rs.ReturnValue", "Count": "@ml.ReturnValue"})
    g.call("hs", K_STR, "StartsWith", inp={"SourceString": "@rest.ReturnValue", "InPrefix": "skin_", "SearchCase": "IgnoreCase"})
    g.call("cut", K_STR, "RightChop", inp={"SourceString": "@rest.ReturnValue", "Count": "5"})
    g.call("base", K_MATH, "SelectString", inp={"A": "@cut.ReturnValue", "B": "@rest.ReturnValue", "bPickA": "@hs.ReturnValue"})
    g.call("l1", K_STR, "Left", inp={"SourceString": "@base.ReturnValue", "Count": "1"}); g.call("up", K_STR, "ToUpper", inp={"SourceString": "@l1.ReturnValue"})
    g.call("tl", K_STR, "RightChop", inp={"SourceString": "@base.ReturnValue", "Count": "1"}); g.call("nice", K_STR, "Concat_StrStr", inp={"A": "@up.ReturnValue", "B": "@tl.ReturnValue"})
    g.n("mc", "call_self", function="Mod Caption", inp={"mod": "@rm.mod"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@nice.ReturnValue", "B": " ("}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@mc.s"})
    g.call("c3", K_STR, "Concat_StrStr", inp={"A": "@c2.ReturnValue", "B": ")"})
    # the Survivor skins (survivor.py) live in AltUI's own Mod_SkinTable: "AltUISurvivor_Erika" -> "Erika (Survivor)", the bracket the chip's caption
    g.call("svp", K_STR, "StartsWith", inp={"SourceString": "@rs.ReturnValue", "InPrefix": sv.CHIP + "_", "SearchCase": "CaseSensitive"})
    g.call("svn", K_STR, "RightChop", inp={"SourceString": "@rs.ReturnValue", "Count": str(len(sv.CHIP) + 1)})
    g.n("svc", "call_self", function="T", inp={"key": "Body_Survivor"}); g.call("svcs", K_TXT, "Conv_TextToString", inp={"InText": "@svc.text"})
    g.call("sv1", K_STR, "Concat_StrStr", inp={"A": "@svn.ReturnValue", "B": " ("}); g.call("sv2", K_STR, "Concat_StrStr", inp={"A": "@sv1.ReturnValue", "B": "@svcs.ReturnValue"})
    g.call("sv3", K_STR, "Concat_StrStr", inp={"A": "@sv2.ReturnValue", "B": ")"})
    g.call("fo", K_MATH, "BooleanOR", inp={"A": "@f2.ReturnValue", "B": "@svp.ReturnValue"}); g.call("so", K_MATH, "SelectString", inp={"A": "@sv3.ReturnValue", "B": "@c3.ReturnValue", "bPickA": "@svp.ReturnValue"})
    g.link("fo.ReturnValue", "return.found"); g.link("so.ReturnValue", "return.s")
    return fn("Chip Skin Name", [param("row", "name")], [param("found", "bool"), param("s", "string")], graph=g, pure=True)


def functions(makeup_data, ts):
    """Bodies of SIGNATURES for 50_manager_ui."""
    return [f_chip_skin_row(), f_apply_chip_skin(makeup_data), f_chip_skin_watch(makeup_data), f_body_of_mesh_path(),
            f_toggle_chip_skins(makeup_data), f_chip_skin_name()]
