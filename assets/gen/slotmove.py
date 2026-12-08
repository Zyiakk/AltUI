"""A piece of clothing moved to another slot, per piece also worn there (internal design notes; the
game's side: internal design notes).

Kept in Saved/SaveGames/AltUI_SlotOverrides.sav (SG_SlotOverrides): Slots (piece -> list slot) and Worn (pieces worn in that slot).
The manager holds the valid ones in SmSlot (the slot is a row of the game's ClothesTypeTable) and SmWorn (a set). The catalog lists
a moved piece under its new slot (Catalog Begin: ItemSlot = list slot, SmOrig = the table's slot); what a piece is worn as says
Wear Slot. Worn in the new slot = multislot.Wear Kept with that slot: the game wears the piece as ever, then its Clothes_Comp.Type
is set to the slot - the one field the game reads for "what is worn in slot X"."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *

SG_SLOTMOVE = M + "/SG_SlotOverrides"; SLOTMOVE_SLOT = "AltUI_SlotOverrides"   # Saved/SaveGames/AltUI_SlotOverrides.sav

VARS = [var("SmSave", "object:" + SG_SLOTMOVE), var("SmSlot", "name", "map", value_type="name"), var("SmWorn", "name", "map", value_type="bool"),
        var("SmOrig", "name", "map", value_type="name"), var("SmTmpMap", "name", "map", value_type="name"), var("SmKeys", "name", "array"), var("SmNames", "name", "array"), var("SmAny", "bool")]


def sg(g, p, member):
    """Pin of SmSave.<member>."""
    g.get(p + "s", "SmSave"); g.get(p, member, cls=SG_SLOTMOVE); g.link(p + "s.SmSave", p + ".self"); return "@%s.%s" % (p, member)


def f_load():
    """SmSave from AltUI_SlotOverrides.sav once (a new one when there is none); SmSlot = its entries whose slot the game knows
    (a row of ClothesTypeTable - an entry on an unknown slot stays in the file and is passed over), SmWorn = its Worn as a set."""
    g = G(); g.get("gs", "SmSave"); g.call("v", K_SYS, "IsValid", inp={"Object": "@gs.SmSave"}); g.branch("bv", "@v.ReturnValue")
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": SLOTMOVE_SLOT, "UserIndex": "0"}); g.branch("be", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": SLOTMOVE_SLOT, "UserIndex": "0"}); g.cast("cl", SG_SLOTMOVE, "@ld.ReturnValue"); g.set("s1", "SmSave", inp={"SmSave": "@cl.AsSG_SlotOverrides"})
    g.get("gs2", "SmSave"); g.call("v2", K_SYS, "IsValid", inp={"Object": "@gs2.SmSave"}); g.branch("bv2", "@v2.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_SLOTMOVE}); g.cast("cc", SG_SLOTMOVE, "@cr.ReturnValue"); g.set("s2", "SmSave", inp={"SmSave": "@cc.AsSG_SlotOverrides"})
    g.n("j", "sequence", count=1)
    g.get("g1", "SmSlot"); g.call("c1", K_MAP, "Map_Clear", inp={"TargetMap": "@g1.SmSlot"}); g.get("g2", "SmWorn"); g.call("c2", K_MAP, "Map_Clear", inp={"TargetMap": "@g2.SmWorn"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT}); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": sg(g, "sl", "Slots")}); g.set("sk", "SmKeys", inp={"SmKeys": "@ks.Keys"})
    g.get("gk", "SmKeys"); g.foreach("fe", "@gk.SmKeys"); g.call("fd", K_MAP, "Map_Find", inp={"TargetMap": sg(g, "sl2", "Slots"), "Key": "@fe.Array Element"})
    g.call("ok", K_ARR, "Array_Contains", inp={"TargetArray": "@rn.OutRowNames", "ItemToFind": "@fd.Value"}); g.branch("bok", "@ok.ReturnValue")
    g.get("g3", "SmSlot"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@g3.SmSlot", "Key": "@fe.Array Element", "Value": "@fd.Value"})
    g.foreach("fw", sg(g, "wn", "Worn")); g.get("g4", "SmWorn"); g.call("aw", K_MAP, "Map_Add", inp={"TargetMap": "@g4.SmWorn", "Key": "@fw.Array Element", "Value": g.lit_bool("lt", "true")})
    g.chain("entry", "bv"); g.chain("bv:else", "ex", "be", "ld", "s1", "bv2", "j"); g.chain("be:else", "cr", "s2", "j"); g.chain("bv2:else", "cr")
    g.chain("j", "c1", "c2", "rn", "ks", "sk", "fe"); g.chain("fe", "bok", "add"); g.chain("fe:Completed", "fw"); g.chain("fw", "aw")
    return fn("Sm Load", graph=g)


def f_save():
    """SmSlot / SmWorn into the file's Slots / Worn (entries the file holds on unknown slots stay), saved."""
    g = G(); g.get("gk", "SmSlot"); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@gk.SmSlot"}); g.set("sk", "SmKeys", inp={"SmKeys": "@ks.Keys"}); g.get("gk2", "SmKeys"); g.foreach("fe", "@gk2.SmKeys")
    g.get("g1", "SmSlot"); g.call("fd", K_MAP, "Map_Find", inp={"TargetMap": "@g1.SmSlot", "Key": "@fe.Array Element"})
    g.call("add", K_MAP, "Map_Add", inp={"TargetMap": sg(g, "sl", "Slots"), "Key": "@fe.Array Element", "Value": "@fd.Value"})
    g.get("gw", "SmWorn"); g.call("wk", K_MAP, "Map_Keys", inp={"TargetMap": "@gw.SmWorn"}); g.get("gss", "SmSave"); g.n("sw", "set", var="Worn", cls=SG_SLOTMOVE, inp={"self": "@gss.SmSave", "Worn": "@wk.Keys"})
    g.get("gs", "SmSave"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gs.SmSave", "SlotName": SLOTMOVE_SLOT, "UserIndex": "0"})
    g.chain("entry", "ks", "sk", "fe"); g.chain("fe", "add"); g.chain("fe:Completed", "wk", "sw", "sv")
    return fn("Sm Save", graph=g)


def name_select(g, p, a_pin, b_pin, pick_a):
    """Name pin: a if pick_a else b (there is no SelectName: over strings)."""
    g.call(p + "a", K_STR, "Conv_NameToString", inp={"InName": a_pin}); g.call(p + "b", K_STR, "Conv_NameToString", inp={"InName": b_pin})
    g.call(p, K_MATH, "SelectString", inp={"A": "@%sa.ReturnValue" % p, "B": "@%sb.ReturnValue" % p, "bPickA": pick_a})
    g.call(p + "n", K_STR, "Conv_StringToName", inp={"InString": "@%s.ReturnValue" % p}); return "@%sn.ReturnValue" % p


def f_ov_wear_slot():
    """The slot `name` is worn in when it was moved there AND is to be worn there, else None. Needs no catalog."""
    g = G(); g.get("g1", "SmSlot"); g.call("fs", K_MAP, "Map_Find", inp={"TargetMap": "@g1.SmSlot", "Key": "@entry.name"})
    g.get("g2", "SmWorn"); g.call("fw", K_MAP, "Map_Contains", inp={"TargetMap": "@g2.SmWorn", "Key": "@entry.name"})
    g.call("both", K_MATH, "BooleanAND", inp={"A": "@fs.ReturnValue", "B": "@fw.ReturnValue"})
    g.link(name_select(g, "sel", "@fs.Value", "None", "@both.ReturnValue")[1:], "return.slot")
    return fn("Ov Wear Slot", [param("name", "name")], [param("slot", "name")], graph=g, pure=True)


def f_wear_slot():
    """The slot `name` is worn as: a piece only listed elsewhere keeps the table's slot (SmOrig), every other one its list slot."""
    g = G(); g.get("g1", "SmOrig"); g.call("fo", K_MAP, "Map_Find", inp={"TargetMap": "@g1.SmOrig", "Key": "@entry.name"})
    g.get("g2", "SmWorn"); g.call("fw", K_MAP, "Map_Contains", inp={"TargetMap": "@g2.SmWorn", "Key": "@entry.name"}); g.call("nw", K_MATH, "Not_PreBool", inp={"A": "@fw.ReturnValue"})
    g.call("only", K_MATH, "BooleanAND", inp={"A": "@fo.ReturnValue", "B": "@nw.ReturnValue"})
    g.get("g3", "ItemSlot"); g.call("fi", K_MAP, "Map_Find", inp={"TargetMap": "@g3.ItemSlot", "Key": "@entry.name"})
    g.link(name_select(g, "sel", "@fo.Value", "@fi.Value", "@only.ReturnValue")[1:], "return.slot")
    return fn("Wear Slot", [param("name", "name")], [param("slot", "name")], graph=g, pure=True)


def f_reset():
    """Back to the table's slot: out of SmSlot, SmWorn and the file's Slots; then Sm Changed."""
    g = G(); g.get("g1", "SmSlot"); g.call("r1", K_MAP, "Map_Remove", inp={"TargetMap": "@g1.SmSlot", "Key": "@entry.name"})
    g.get("g2", "SmWorn"); g.call("r2", K_MAP, "Map_Remove", inp={"TargetMap": "@g2.SmWorn", "Key": "@entry.name"})
    g.call("r3", K_MAP, "Map_Remove", inp={"TargetMap": sg(g, "sl", "Slots"), "Key": "@entry.name"})
    g.n("ch", "call_self", function="Sm Changed", inp={"name": "@entry.name"}); g.chain("entry", "r1", "r2", "r3", "ch")
    return fn("Sm Reset", [param("name", "name")], graph=g)


def f_move():
    """`name` to the list slot `slot`. The table's own slot = no entry (Sm Reset)."""
    g = G(); g.n("row", "get_row", table=P_CT, inp={"RowName": "@entry.name"}, miss="ignore"); g.brk("br", P_CS, "@row.OutRow")
    g.call("same", K_MATH, "EqualEqual_NameName", inp={"A": "@br.TypeName", "B": "@entry.slot"}); g.branch("bsame", "@same.ReturnValue")
    g.n("rm", "call_self", function="Sm Reset", inp={"name": "@entry.name"})
    g.get("g1", "SmSlot"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@g1.SmSlot", "Key": "@entry.name", "Value": "@entry.slot"})
    g.n("ch", "call_self", function="Sm Changed", inp={"name": "@entry.name"})
    g.chain("entry", "row", "bsame", "rm"); g.chain("bsame:else", "add", "ch")
    return fn("Sm Move", [param("name", "name"), param("slot", "name")], graph=g)


def f_set_worn():
    """"Also wear it in this slot" on / off for `name`."""
    g = G(); g.branch("b", "@entry.on"); g.get("g1", "SmWorn"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@g1.SmWorn", "Key": "@entry.name", "Value": g.lit_bool("lt", "true")})
    g.get("g2", "SmWorn"); g.call("rm", K_MAP, "Map_Remove", inp={"TargetMap": "@g2.SmWorn", "Key": "@entry.name"})
    g.n("ch", "call_self", function="Sm Changed", inp={"name": "@entry.name"}); g.chain("entry", "b", "add", "ch"); g.chain("b:else", "rm", "ch")
    return fn("Sm Set Worn", [param("name", "name"), param("on", "bool")], graph=g)


def f_rewear():
    """A worn piece follows a change at once: off and on again, so the rules of its (new) wear slot apply as when it is put on."""
    g = G(); g.get("gp", "Player"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gp.Player"}); g.branch("bv", "@iv.ReturnValue")
    g.get("gp1", "Player"); g.call("iw", P_CPB, "is clothes wearing", inp={"self": "@gp1.Player", "clothes name": "@entry.name"}); g.branch("bw", "@iw.yes")
    g.get("gp2", "Player"); g.call("to", P_CPB, "Take off this clothes", inp={"self": "@gp2.Player", "clothes name": "@entry.name"})
    g.n("w", "call_self", function="Wear", inp={"name": "@entry.name"}); g.chain("entry", "bv", "bw", "to", "w")
    return fn("Sm Rewear", [param("name", "name")], graph=g)


def f_changed():
    """After any change to `name`: saved, the catalog built anew (the list slot lives in it), the worn piece re-worn, the drawer
    counts and the Clothes page follow."""
    g = G(); g.n("sv", "call_self", function="Sm Save"); g.n("bc", "call_self", function="Build Catalog"); g.n("rw", "call_self", function="Sm Rewear", inp={"name": "@entry.name"})
    g.n("rs", "call_self", function="Refresh State"); g.n("df", "call_self", function="Drawer Refresh"); g.n("rc", "call_self", function="Drawer Rebuild Clothes")
    g.chain("entry", "sv", "bc", "rw", "rs", "df", "rc")
    return fn("Sm Changed", [param("name", "name")], graph=g)


def f_submenu(ui):
    """"Slot ›" in a piece's menu: a second menu right of the first (which stays), like the drawers' - a row per slot of the slot bar
    that the game knows ("Slm:S:<slot>", a tick at the piece's list slot); for a moved piece also "Also wear it in this slot"
    ("Slm:Worn", ticked when on) and "Original slot" ("Slm:Reset")."""
    g = G(); cw, sm_, tt, ts = ui.create_widget, ui.set_manager, ui.tt, ui.ts
    g.get("go", "SubMenu"); g.call("vo", K_SYS, "IsValid", inp={"Object": "@go.SubMenu"}); g.branch("bvo", "@vo.ReturnValue")
    g.call("ro", ui.E_WIDGET, "RemoveFromParent", inp={"self": "@go.SubMenu"})
    sw = cw(g, "sm", ui.W_MENU); g.set("ssm", "SubMenu", inp={"SubMenu": sw}); sm_(g, "smm", ui.W_MENU, sw); g.get("gs0", "SubMenu"); g.call("clr", ui.W_MENU, "Clear Rows", inp={"self": "@gs0.SubMenu"})
    def row(p, action_pin, caption_pin):
        rw = cw(g, p, ui.W_ROW); sm_(g, p + "m", ui.W_ROW, rw); g.call(p + "i", ui.W_ROW, "Init", inp={"self": rw, "action": action_pin, "caption": caption_pin})
        g.get(p + "g", "SubMenu"); g.call(p + "a", ui.W_MENU, "Add Row", inp={"self": "@%sg.SubMenu" % p, "widget": rw}); return [p + "_cr", p + "m", p + "i", p + "a"]
    def ticked(p, on_pin, text_pin):
        g.call(p + "pre", K_MATH, "SelectString", inp={"A": "✓  ", "B": "     ", "bPickA": on_pin}); g.call(p + "cap", K_STR, "Concat_StrStr", inp={"A": "@%spre.ReturnValue" % p, "B": text_pin})
        g.call(p + "capt", K_TXT, "Conv_StringToText", inp={"InString": "@%scap.ReturnValue" % p}); return "@%scapt.ReturnValue" % p
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT}); g.get("gci", "ContextItem"); g.n("isl", "call_self", function="Item Slot", inp={"name": "@gci.ContextItem"})
    g.get("gsl", "Slots"); g.foreach("fe", "@gsl.Slots"); g.call("ok", K_ARR, "Array_Contains", inp={"TargetArray": "@rn.OutRowNames", "ItemToFind": "@fe.Array Element"}); g.branch("bok", "@ok.ReturnValue")
    g.call("sn", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"}); g.call("sk", K_STR, "Concat_StrStr", inp={"A": "Slot_", "B": "@sn.ReturnValue"}); g.call("skn", K_STR, "Conv_StringToName", inp={"InString": "@sk.ReturnValue"})
    g.n("st", "call_self", function="T", inp={"key": "@skn.ReturnValue"}); g.call("sts", K_TXT, "Conv_TextToString", inp={"InText": "@st.text"})
    g.call("cur", K_MATH, "EqualEqual_NameName", inp={"A": "@isl.slot", "B": "@fe.Array Element"})
    g.call("an", K_STR, "Concat_StrStr", inp={"A": "Slm:S:", "B": "@sn.ReturnValue"}); g.call("ann", K_STR, "Conv_StringToName", inp={"InString": "@an.ReturnValue"})
    r1 = row("r_s_", "@ann.ReturnValue", ticked("ts", "@cur.ReturnValue", "@sts.ReturnValue"))
    # a moved piece: also wear there / back
    g.get("gms", "SmSlot"); g.get("gci2", "ContextItem"); g.call("mv", K_MAP, "Map_Contains", inp={"TargetMap": "@gms.SmSlot", "Key": "@gci2.ContextItem"}); g.branch("bmv", "@mv.ReturnValue")
    g.get("gmw", "SmWorn"); g.get("gci3", "ContextItem"); g.call("wn", K_MAP, "Map_Contains", inp={"TargetMap": "@gmw.SmWorn", "Key": "@gci3.ContextItem"})
    r2 = row("r_w_", "Slm:Worn", ticked("tw", "@wn.ReturnValue", ts(g, "twt", "Menu_SlotWorn")))
    r3 = row("r_r_", "Slm:Reset", ticked("tr", "false", ts(g, "trt", "Menu_SlotReset")))
    # right of the first menu, at the height of the click (as Drawer Submenu)
    g.get("gs1", "SubMenu"); g.call("atv", ui.E_USERWIDGET, "AddToViewport", inp={"self": "@gs1.SubMenu", "ZOrder": "111"})
    g.get("gm", "Menu"); g.call("geo", ui.E_WIDGET, "GetCachedGeometry", inp={"self": "@gm.Menu"}); g.call("lsz", "/Script/UMG.SlateBlueprintLibrary", "GetLocalSize", inp={"Geometry": "@geo.ReturnValue"})
    g.call("bls", K_MATH, "BreakVector2D", inp={"InVec": "@lsz.ReturnValue"}); g.call("tr2", K_MATH, "MakeVector2D", inp={"X": "@bls.X", "Y": "0.0"}); g.self_("me")
    g.call("l2v", "/Script/UMG.SlateBlueprintLibrary", "LocalToViewport", inp={"WorldContextObject": "@me.self", "Geometry": "@geo.ReturnValue", "LocalCoordinate": "@tr2.ReturnValue"})
    g.call("bvp", K_MATH, "BreakVector2D", inp={"InVec": "@l2v.ViewportPosition"}); g.call("mp", "/Script/UMG.WidgetLayoutLibrary", "GetMousePositionOnViewport"); g.call("bmp", K_MATH, "BreakVector2D", inp={"InVec": "@mp.ReturnValue"})
    g.call("y", K_MATH, "Subtract_FloatFloat", inp={"A": "@bmp.Y", "B": str(float(ui.sz(14)))}); g.call("pos", K_MATH, "MakeVector2D", inp={"X": "@bvp.X", "Y": "@y.ReturnValue"})
    g.get("gs2", "SubMenu"); g.call("pa", ui.W_MENU, "Place At", inp={"self": "@gs2.SubMenu", "pos": "@pos.ReturnValue"})
    g.chain("entry", "bvo", "ro", "sm_cr"); g.chain("bvo:else", "sm_cr"); g.chain("sm_cr", "ssm", "smm", "clr", "rn", "fe"); g.chain("fe", "bok", *r1)
    g.chain("fe:Completed", "bmv", *r2, *r3, "atv", "mp", "pa"); g.chain("bmv:else", "atv")
    return fn("Sm Submenu", graph=g)


def f_menu_action():
    """Rows "Slm:<action>": Sub opens the slot submenu (the piece's menu stays); after closing the menus: S:<slot> moves ContextItem
    there, Worn switches "also wear it in this slot", Reset brings the table's slot back."""
    g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.call("a", K_STR, "RightChop", inp={"SourceString": "@s.ReturnValue", "Count": "4"})
    g.call("isSub", K_STR, "EqualEqual_StrStr", inp={"A": "@a.ReturnValue", "B": "Sub"}); g.branch("bSub", "@isSub.ReturnValue"); g.n("sub", "call_self", function="Sm Submenu")
    g.n("cm", "call_self", function="Close Menu"); g.get("gci", "ContextItem")
    g.call("isW", K_STR, "EqualEqual_StrStr", inp={"A": "@a.ReturnValue", "B": "Worn"}); g.branch("bW", "@isW.ReturnValue")
    g.get("gmw", "SmWorn"); g.call("wn", K_MAP, "Map_Contains", inp={"TargetMap": "@gmw.SmWorn", "Key": "@gci.ContextItem"}); g.call("nwn", K_MATH, "Not_PreBool", inp={"A": "@wn.ReturnValue"})
    g.n("sw", "call_self", function="Sm Set Worn", inp={"name": "@gci.ContextItem", "on": "@nwn.ReturnValue"})
    g.call("isR", K_STR, "EqualEqual_StrStr", inp={"A": "@a.ReturnValue", "B": "Reset"}); g.branch("bR", "@isR.ReturnValue"); g.n("rs", "call_self", function="Sm Reset", inp={"name": "@gci.ContextItem"})
    g.call("isS", K_STR, "StartsWith", inp={"SourceString": "@a.ReturnValue", "InPrefix": "S:", "SearchCase": "CaseSensitive"}); g.branch("bS", "@isS.ReturnValue")
    g.call("sl", K_STR, "RightChop", inp={"SourceString": "@a.ReturnValue", "Count": "2"}); g.call("sln", K_STR, "Conv_StringToName", inp={"InString": "@sl.ReturnValue"})
    g.n("mv", "call_self", function="Sm Move", inp={"name": "@gci.ContextItem", "slot": "@sln.ReturnValue"})
    g.chain("entry", "bSub", "sub"); g.chain("bSub:else", "cm", "bW", "sw"); g.chain("bW:else", "bR", "rs"); g.chain("bR:else", "bS", "mv")
    return fn("Sm Menu Action", [param("name", "name")], graph=g)


def f_look_slots():
    """SmTmpMap = piece -> wear slot for those of `names` worn in another slot: handed to a follower as its LookSlots (it has no
    manager when it dresses itself)."""
    g = G(); g.n("ld", "call_self", function="Sm Load"); g.get("gt", "SmTmpMap"); g.call("clr", K_MAP, "Map_Clear", inp={"TargetMap": "@gt.SmTmpMap"}); g.foreach("fe", "@entry.names")
    g.n("ov", "call_self", function="Ov Wear Slot", inp={"name": "@fe.Array Element"}); g.call("ne", K_MATH, "NotEqual_NameName", inp={"A": "@ov.slot", "B": "None"}); g.branch("b", "@ne.ReturnValue")
    g.get("gt2", "SmTmpMap"); g.call("add", K_MAP, "Map_Add", inp={"TargetMap": "@gt2.SmTmpMap", "Key": "@fe.Array Element", "Value": "@ov.slot"})
    g.chain("entry", "ld", "clr", "fe"); g.chain("fe", "b", "add")
    return fn("Sm Look Slots", [param("names", "name", "array")], graph=g)


def f_restore():
    """After the game's load, behind Restore Multi Worn (main menu / loading scene: in Find Menu Wearer): the game dressed Wearer by
    the table's slots, so a piece worn in another slot took its old place again and pushed out what sat there. Only when the list
    the level dressed her from (storysave.Loaded Worn) holds such a piece: every worn one of them gets its slot back (Retag Worn),
    then every piece of the list that is missing goes on again next to the others (Wear Kept, keep) - they were all worn together
    when the list was saved. Needs no catalog (Ov Wear Slot)."""
    g = G(); g.n("ld", "call_self", function="Sm Load"); g.get("gpl", "Wearer"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gpl.Wearer"}); g.branch("bv", "@iv.ReturnValue")
    g.get("gpl0", "Wearer"); g.n("lw", "call_self", function="Loaded Worn", inp={"char": "@gpl0.Wearer"}); g.branch("bcs", "@lw.ok")
    g.get("gn", "TmpNames3"); g.set("sn", "SmNames", inp={"SmNames": "@gn.TmpNames3"}); g.set("a0", "SmAny", inp={"SmAny": "false"})
    g.get("g0", "SmNames"); g.foreach("fa", "@g0.SmNames"); g.n("ova", "call_self", function="Ov Wear Slot", inp={"name": "@fa.Array Element"})
    g.call("nea", K_MATH, "NotEqual_NameName", inp={"A": "@ova.slot", "B": "None"}); g.branch("ba", "@nea.ReturnValue"); g.set("a1", "SmAny", inp={"SmAny": "true"})
    g.get("gany", "SmAny"); g.branch("bany", "@gany.SmAny")
    # pass 1: the worn ones back into their slot
    g.get("g1", "SmNames"); g.foreach("f1", "@g1.SmNames"); g.n("ov1", "call_self", function="Ov Wear Slot", inp={"name": "@f1.Array Element"})
    g.call("ne1", K_MATH, "NotEqual_NameName", inp={"A": "@ov1.slot", "B": "None"}); g.get("gp1", "Wearer"); g.call("iw1", P_CPB, "is clothes wearing", inp={"self": "@gp1.Wearer", "clothes name": "@f1.Array Element"})
    g.call("go1", K_MATH, "BooleanAND", inp={"A": "@ne1.ReturnValue", "B": "@iw1.yes"}); g.branch("b1", "@go1.ReturnValue")
    g.get("gp1b", "Wearer"); g.n("rt", "call_self", function="Retag Worn", inp={"char": "@gp1b.Wearer", "name": "@f1.Array Element", "slot": "@ov1.slot"})
    # pass 2: what is missing goes on again
    g.get("g2", "SmNames"); g.foreach("f2", "@g2.SmNames"); g.get("gp2", "Wearer"); g.call("iw2", P_CPB, "is clothes wearing", inp={"self": "@gp2.Wearer", "clothes name": "@f2.Array Element"})
    g.call("nw2", K_MATH, "Not_PreBool", inp={"A": "@iw2.yes"}); g.call("ex", K_DT, "DoesDataTableRowExist", inp={"Table": P_CT, "RowName": "@f2.Array Element"})
    g.call("go2", K_MATH, "BooleanAND", inp={"A": "@nw2.ReturnValue", "B": "@ex.ReturnValue"}); g.branch("b2", "@go2.ReturnValue")
    g.n("ov2", "call_self", function="Ov Wear Slot", inp={"name": "@f2.Array Element"})
    g.get("gp2b", "Wearer"); g.n("wk", "call_self", function="Wear Kept", inp={"char": "@gp2b.Wearer", "name": "@f2.Array Element", "check covering": "false", "update mask": "false", "ignore compatible": "true", "keep": "true", "slot": "@ov2.slot"})
    g.get("gp3", "Wearer"); g.call("cc", P_CPB, "check clothes covering", inp={"self": "@gp3.Wearer"}); g.get("gp4", "Wearer"); g.call("bm", P_CPB, "update body mask", inp={"self": "@gp4.Wearer"})
    g.get("gpp", "Player"); g.call("ivp", K_SYS, "IsValid", inp={"Object": "@gpp.Player"}); g.branch("bpp", "@ivp.ReturnValue"); g.n("rs", "call_self", function="Refresh State")   # the menu has no player
    g.chain("entry", "ld", "bv", "lw", "bcs", "sn", "a0", "fa"); g.chain("fa", "ba", "a1"); g.chain("fa:Completed", "bany", "f1"); g.chain("f1", "b1", "rt")
    g.chain("f1:Completed", "f2"); g.chain("f2", "ex", "b2", "wk"); g.chain("f2:Completed", "cc", "bm", "bpp", "rs")   # DoesDataTableRowExist is an exec node
    return fn("Restore Slot Moves", graph=g)


def blueprints():
    """The save game class (gen_manager's asset list)."""
    return [blueprint(SG_SLOTMOVE, "/Script/Engine.SaveGame", variables=[var("Slots", "name", "map", value_type="name"), var("Worn", "name", "array")])]


def core_functions():
    """For gen_manager (30_manager.json): what its own graphs call - Catalog Begin, Wear, Conflicting Slots, Keep In Slot."""
    return [f_load(), f_save(), f_ov_wear_slot(), f_wear_slot()]


def functions(ui):
    """For gen_manager_ui (50_manager_ui.json). ui = that module (its helpers: ts, tt, create_widget, set_manager, widget classes) -
    passed in, this module is imported by it."""
    return [f_reset(), f_move(), f_set_worn(), f_rewear(), f_changed(), f_submenu(ui), f_menu_action(), f_look_slots(), f_restore()]


def test_hooks(g):
    """Custom events for tests/editor/test_slot_move.py (in the manager's event graph, next to the drawer hooks)."""
    g.custom("tsm0", "Test Sm Reset All"); g.call("tsm0_c", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_SLOTMOVE}); g.cast("tsm0_k", SG_SLOTMOVE, "@tsm0_c.ReturnValue")
    g.set("tsm0_s", "SmSave", inp={"SmSave": "@tsm0_k.AsSG_SlotOverrides"}); g.get("tsm0_g1", "SmSlot"); g.call("tsm0_c1", K_MAP, "Map_Clear", inp={"TargetMap": "@tsm0_g1.SmSlot"})
    g.get("tsm0_g2", "SmWorn"); g.call("tsm0_c2", K_MAP, "Map_Clear", inp={"TargetMap": "@tsm0_g2.SmWorn"}); g.n("tsm0_b", "call_self", function="Build Catalog")
    g.chain("tsm0", "tsm0_c", "tsm0_s", "tsm0_c1", "tsm0_c2", "tsm0_b")
    g.custom("tsm1", "Test Sm Reload"); g.set("tsm1_s", "SmSave", inp={"SmSave": "None"}); g.n("tsm1_b", "call_self", function="Build Catalog"); g.chain("tsm1", "tsm1_s", "tsm1_b")   # Catalog Begin loads the file
    g.custom("tsm2", "Test Sm Move", [param("name", "name"), param("slot", "name")]); g.n("tsm2_c", "call_self", function="Sm Move", inp={"name": "@tsm2.name", "slot": "@tsm2.slot"}); g.chain("tsm2", "tsm2_c")
    g.custom("tsm3", "Test Sm Worn", [param("name", "name"), param("on", "bool")]); g.n("tsm3_c", "call_self", function="Sm Set Worn", inp={"name": "@tsm3.name", "on": "@tsm3.on"}); g.chain("tsm3", "tsm3_c")
    g.custom("tsm4", "Test Sm Reset", [param("name", "name")]); g.n("tsm4_c", "call_self", function="Sm Reset", inp={"name": "@tsm4.name"}); g.chain("tsm4", "tsm4_c")
    for i, f in enumerate(("Item Slot", "Wear Slot", "Ov Wear Slot")):   # TmpName = the slot the piece is listed in / worn as / worn in when moved and worn there
        q = "tsm5%d" % i; g.custom(q, "Test Sm " + f, [param("name", "name")]); g.n(q + "_c", "call_self", function=f, inp={"name": "@%s.name" % q})
        g.set(q + "_s", "TmpName", inp={"TmpName": "@%s_c.slot" % q}); g.chain(q, q + "_s")
    # the file: TmpNames = the pieces of Slots, SmNames = Worn
    g.custom("tsm6", "Test Sm Dump"); g.call("tsm6_k", K_MAP, "Map_Keys", inp={"TargetMap": sg(g, "tsm6_sl", "Slots")}); g.set("tsm6_s", "TmpNames", inp={"TmpNames": "@tsm6_k.Keys"})
    g.set("tsm6_w", "SmNames", inp={"SmNames": sg(g, "tsm6_wn", "Worn")}); g.chain("tsm6", "tsm6_k", "tsm6_s", "tsm6_w")
