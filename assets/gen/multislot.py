"""Several pieces in one slot (Options > Slot conflicts > "several pieces", MultiSlots). Shared by the manager and BP_AltUIFollower.

The game wears a piece in Character_Player_Base.Wear The Clothes: new Clothes_Comp, Wear(row, ...), then - unless the slot's Flag & 1
(only Acc) - Get Clothes Component(slot) and off with it. That lookup goes by Clothes_Comp.Type; the new comp is appended last, so it
finds the old one. Wear Kept hides the slot's worn comps under HELD_TYPE for that one call and gives them their slot back after:
everything else of the game's wearing (colour, damage, heels, body mask, Wear Clothes Last) stays. The game's own loads (Wear These
Clothes) keep only one piece per slot - the callers put the others on again (Restore Multi Worn, the follower's Check Appearence).
Notes: internal design notes"""
from bpdsl import *

HELD_TYPE = "AltUIHeld"   # no slot of the game's ClothesTypeTable


def f_hold_slot():
    """The comps worn in the slot of `name` (com_ClothesTable.TypeName) under HELD_TYPE, remembered in HeldComps (Release Held)."""
    g = G(); g.get("gh0", "HeldComps"); g.call("hc0", K_ARR, "Array_Clear", inp={"TargetArray": "@gh0.HeldComps"}); g.set("sht", "HeldType", inp={"HeldType": "None"})
    g.n("row", "get_row", table=P_CT, inp={"RowName": "@entry.name"}, miss="ignore"); g.brk("br", P_CS, "@row.OutRow"); g.set("sty", "HeldType", inp={"HeldType": "@br.TypeName"})
    g.get("gcl", "clothes component list", cls=P_CPB); g.link("entry.char", "gcl.self"); g.foreach("fc", "@gcl.clothes component list")
    g.get("gty", "Type", cls=P_CC); g.link("fc.Array Element", "gty.self"); g.get("ght", "HeldType")
    g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@gty.Type", "B": "@ght.HeldType"}); g.branch("beq", "@eq.ReturnValue")
    g.get("gh1", "HeldComps"); g.call("ha", K_ARR, "Array_Add", inp={"TargetArray": "@gh1.HeldComps", "NewItem": "@fc.Array Element"})
    g.n("sh", "set", var="Type", cls=P_CC, inp={"self": "@fc.Array Element", "Type": HELD_TYPE})
    g.chain("entry", "hc0", "sht", "row", "sty", "fc"); g.chain("fc", "beq", "ha", "sh")
    return fn("Hold Slot", [param("char", "object:" + P_CPB), param("name", "name")], graph=g)


def f_release_held():
    """The held comps get their slot back."""
    g = G(); g.get("gh", "HeldComps"); g.foreach("fb", "@gh.HeldComps"); g.get("ght", "HeldType")
    g.n("sb", "set", var="Type", cls=P_CC, inp={"self": "@fb.Array Element", "Type": "@ght.HeldType"})
    g.get("gh2", "HeldComps"); g.call("hc", K_ARR, "Array_Clear", inp={"TargetArray": "@gh2.HeldComps"})
    g.chain("entry", "fb"); g.chain("fb", "sb"); g.chain("fb:Completed", "hc")
    return fn("Release Held", graph=g)


def f_clear_slot_for():
    """Before `name` goes on without keep: every piece worn in its slot off (the game's slot rule takes off only the first - two pieces
    left from keep would stay two). Not in a slot the game lets hold several itself (ClothesTypeTable Flag & 1: Acc), not for a
    piece worn already (Wear The Clothes only redoes its mask), not for a piece outside com_ClothesTable."""
    g = G(); g.n("row", "get_row", table=P_CT, inp={"RowName": "@entry.name"}, miss="ignore"); g.brk("br", P_CS, "@row.OutRow")
    g.n("trow", "get_row", table=P_CTT, inp={"RowName": "@br.TypeName"}, miss="ignore"); g.brk("tbr", P_CTS, "@trow.OutRow")
    g.call("fa", K_MATH, "And_IntInt", inp={"A": "@tbr.Flag", "B": "1"}); g.call("f0", K_MATH, "EqualEqual_IntInt", inp={"A": "@fa.ReturnValue", "B": "0"})
    g.call("iw", P_CPB, "is clothes wearing", inp={"self": "@entry.char", "clothes name": "@entry.name"}); g.call("nw", K_MATH, "Not_PreBool", inp={"A": "@iw.yes"})
    g.call("one", K_MATH, "BooleanAND", inp={"A": "@f0.ReturnValue", "B": "@nw.ReturnValue"}); g.branch("bone", "@one.ReturnValue")
    g.n("tsa", "call_self", function="Take Off Slot All", inp={"char": "@entry.char", "slot": "@br.TypeName"})
    g.chain("entry", "row", "trow", "bone", "tsa")
    return fn("Clear Slot For", [param("char", "object:" + P_CPB), param("name", "name")], graph=g)


def f_wear_kept():
    """Wear The Clothes on `char`. keep = the pieces already worn in the piece's slot stay on; otherwise Clear Slot For first.
    slot (not None): the piece was moved to that slot and is worn there (slotmove.py; internal design notes) -
    the slot is cleared by its own rules (not with keep, not a slot of Flag & 1), the pieces of the table's slot are held so the game
    leaves them on, and after the game's wearing the piece's comp gets the slot as its Type (Retag Worn). Worn already: only that."""
    g = G(); g.branch("bk", "@entry.keep"); g.n("hs", "call_self", function="Hold Slot", inp={"char": "@entry.char", "name": "@entry.name"})
    g.n("csf", "call_self", function="Clear Slot For", inp={"char": "@entry.char", "name": "@entry.name"})
    g.call("w", P_CPB, "Wear The Clothes", inp={"self": "@entry.char", "name": "@entry.name", "check covering": "@entry.check covering", "update mask": "@entry.update mask",
                                                 "ignore compatible": "@entry.ignore compatible"})
    g.n("rh", "call_self", function="Release Held"); g.branch("bk2", "@entry.keep"); g.set("ok", "WkOk", inp={"WkOk": "@w.successed"})
    # worn in another slot
    g.call("sm_ne", K_MATH, "NotEqual_NameName", inp={"A": "@entry.slot", "B": "None"}); g.branch("sm_b", "@sm_ne.ReturnValue")
    g.call("sm_iw", P_CPB, "is clothes wearing", inp={"self": "@entry.char", "clothes name": "@entry.name"}); g.set("sm_sw", "WkWas", inp={"WkWas": "@sm_iw.yes"}); g.get("sm_gw", "WkWas"); g.branch("sm_biw", "@sm_gw.WkWas")
    g.branch("sm_bk", "@entry.keep")
    g.n("sm_trow", "get_row", table=P_CTT, inp={"RowName": "@entry.slot"}, miss="ignore"); g.brk("sm_tbr", P_CTS, "@sm_trow.OutRow")
    g.call("sm_fa", K_MATH, "And_IntInt", inp={"A": "@sm_tbr.Flag", "B": "1"}); g.call("sm_f0", K_MATH, "EqualEqual_IntInt", inp={"A": "@sm_fa.ReturnValue", "B": "0"}); g.branch("sm_bf", "@sm_f0.ReturnValue")
    g.n("sm_to", "call_self", function="Take Off Slot All", inp={"char": "@entry.char", "slot": "@entry.slot"})
    g.n("sm_hs", "call_self", function="Hold Slot", inp={"char": "@entry.char", "name": "@entry.name"})
    g.call("sm_w", P_CPB, "Wear The Clothes", inp={"self": "@entry.char", "name": "@entry.name", "check covering": "@entry.check covering", "update mask": "@entry.update mask",
                                                    "ignore compatible": "@entry.ignore compatible"})
    g.n("sm_rh", "call_self", function="Release Held"); g.set("sm_ok", "WkOk", inp={"WkOk": "@sm_w.successed"}); g.set("sm_ok1", "WkOk", inp={"WkOk": "true"})
    g.n("sm_rt", "call_self", function="Retag Worn", inp={"char": "@entry.char", "name": "@entry.name", "slot": "@entry.slot"})
    g.get("gok", "WkOk"); g.link("gok.WkOk", "return.successed")
    g.chain("entry", "sm_b", "sm_sw", "sm_biw", "sm_ok1", "sm_rt", "return"); g.chain("sm_biw:else", "sm_bk", "sm_hs"); g.chain("sm_bk:else", "sm_trow", "sm_bf", "sm_to", "sm_hs"); g.chain("sm_bf:else", "sm_hs")
    g.chain("sm_hs", "sm_w", "sm_rh", "sm_ok", "sm_rt")
    g.chain("sm_b:else", "bk", "hs", "w", "ok", "bk2", "rh", "return"); g.chain("bk2:else", "return"); g.chain("bk:else", "csf", "w")
    return fn("Wear Kept", [param("char", "object:" + P_CPB), param("name", "name"), param("check covering", "bool"), param("update mask", "bool"),
                            param("ignore compatible", "bool"), param("keep", "bool"), param("slot", "name")], [param("successed", "bool")], graph=g)


def f_retag_worn():
    """The worn comp of `name` gets Type = slot: the game then counts the piece as one of that slot (Get Clothes Component, the only
    reader of Type)."""
    g = G(); g.get("gcl", "clothes component list", cls=P_CPB); g.link("entry.char", "gcl.self"); g.foreach("fc", "@gcl.clothes component list")
    g.get("gcn", "Clothes Name", cls=P_CC); g.link("fc.Array Element", "gcn.self"); g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@gcn.Clothes Name", "B": "@entry.name"}); g.branch("beq", "@eq.ReturnValue")
    g.n("st", "set", var="Type", cls=P_CC, inp={"self": "@fc.Array Element", "Type": "@entry.slot"})
    g.chain("entry", "fc"); g.chain("fc", "beq", "st")
    return fn("Retag Worn", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "name")], graph=g)


def f_take_off_slot_all():
    """Every worn piece of `slot` off `char` (the game's take off clothes finds only the first), no covering check / body mask."""
    g = G(); g.get("gcl", "clothes component list", cls=P_CPB); g.link("entry.char", "gcl.self")
    g.set("cp", "HeldComps", inp={"HeldComps": "@gcl.clothes component list"}); g.get("gh", "HeldComps"); g.foreach("fc", "@gh.HeldComps")   # a copy: the list shrinks
    g.get("gty", "Type", cls=P_CC); g.link("fc.Array Element", "gty.self"); g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@gty.Type", "B": "@entry.slot"}); g.branch("beq", "@eq.ReturnValue")
    g.call("to", P_CPB, "Take Off Clothes And Remove Component", inp={"self": "@entry.char", "comp": "@fc.Array Element"})
    g.get("gh2", "HeldComps"); g.call("hc", K_ARR, "Array_Clear", inp={"TargetArray": "@gh2.HeldComps"})
    g.chain("entry", "cp", "fc"); g.chain("fc", "beq", "to"); g.chain("fc:Completed", "hc")
    return fn("Take Off Slot All", [param("char", "object:" + P_CPB), param("slot", "name")], graph=g)


def held_vars():
    return [var("HeldComps", "object:" + P_CC, "array"), var("HeldType", "name"), var("WkOk", "bool"), var("WkWas", "bool")]


def functions():
    return [f_hold_slot(), f_release_held(), f_clear_slot_for(), f_wear_kept(), f_retag_worn(), f_take_off_slot_all()]
