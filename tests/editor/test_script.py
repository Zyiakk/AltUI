"""AltUI scripts on the real Blueprints (spec 2026-11-24-skriptsprache-design): a text is told from JSON, cut into the same words
and rated the same way as script_format.py does it in Python; "without missing pieces" and "everything" change the slot
overrides and their file; the export reads back to the same state, the reverse script empties it."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import unreal
from edtest_lib import *
import script_format as sf, slots
M = "/Game/Mod/AltUI"
PIECES = {"Zeta_Neck": "Neck", "Alpha_Neck": "Neck", "Casual_Mina_Neck": "Neck"}   # of the test catalog (test_slot_move.py)

SCRIPT = """altui script 1
# a script with every kind of line
mod No_Such_Pak "A pack that is not here"
clothSlotMove Ghost_A Skirt worn
clothSlotMove Ghost_B Top
mod -
clothSlotMove Zeta_Neck Top
clothSlotMove zeta_neck DRESS WORN\t# the last line of a piece wins
clothSlotMove Alpha_Neck Dress
clothSlotMove Casual_Mina_Neck Neck
clothSlotMove Typo_Piece Skirt
clothSlotReset Alpha_Neck extra
bogus Zeta_Neck
clothSlotMove Zeta_Neck Nowhere
clothSlotMove Alpha_Neck Dress there
mod
"""
LINES = ["a  b\t c", "a b # c d", 'mod P "x # y"  # z', 'mod P "a \\"b\\" \\\\ c"', 'mod P ""', '#x', 'a "b c" d', "a\\\\b", "  lead and trail  "]


def parse(mgr, text):
    mgr.call_method("Test Sc Parse", args=(text,)); return mgr.get_editor_property("ScKind")


def check(mgr):
    mgr.call_method("Test Sc Check")
    return {v: mgr.get_editor_property(v) for v in ("ScMoveN", "ScResetN", "ScSameN", "ScMissN", "ScUnkN", "ScErrN")}, str(mgr.get_editor_property("TmpStr"))


def dump(mgr):
    mgr.call_method("Test Sm Dump")
    return sorted(str(n) for n in mgr.get_editor_property("TmpNames")), sorted(str(n) for n in mgr.get_editor_property("SmNames"))


def slots_of(mgr, name):
    out = []
    for f in ("Item Slot", "Wear Slot", "Ov Wear Slot"):
        mgr.call_method("Test Sm " + f, args=(name,)); out.append(str(mgr.get_editor_property("TmpName")))
    return tuple(out)


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Build"); mgr.call_method("Test Strings", args=(1,)); mgr.set_editor_property("PanelOpen", False)
    mgr.set_editor_property("Favorites", []); mgr.set_editor_property("Worn", [])
    mgr.call_method("Test Drawers Reset"); mgr.call_method("Test Sm Reset All"); mgr.set_editor_property("ScSel", [])
    mods = [str(m) for m in mgr.get_editor_property("ModList")]

    # what a text is
    for text, kind in (('{"altui":"share","version":1,"entries":[]}', sf.KIND_NONE), ("", sf.KIND_NONE), ("clothSlotReset X\naltui script 1", sf.KIND_NONE),
                       ("altui script 2\nclothSlotReset X", sf.KIND_NEWER), ("altui script", sf.KIND_BAD_HEADER), ("\n# hi\n\tALTUI  Script 1 # v\r\nclothSlotReset X\r\n", sf.KIND_OK)):
        expect("kind of %r" % text[:24], parse(mgr, text), kind)
    expect("a newer script gives no rows", (parse(mgr, "altui script 2\nclothSlotReset X"), len(mgr.get_editor_property("ScLn"))), (sf.KIND_NEWER, 0))

    # the words of a line, as Python cuts them
    for line in LINES:
        mgr.call_method("Test Sc Split", args=(line.strip(),)); expect("words of %r" % line, [str(w) for w in mgr.get_editor_property("ScW")], sf.split_line(line.strip()))

    # the rows and their rating, as Python rates them
    model = sf.Model(pieces=PIECES, slots=slots.SLOTS, mods=mods); sc = sf.parse(SCRIPT); rep = sf.check(sc, model)
    expect("kind", parse(mgr, SCRIPT), sf.KIND_OK)
    expect("rows: line numbers", list(mgr.get_editor_property("ScLn")), [r.ln for r in sc.rows])
    expect("rows: commands", list(mgr.get_editor_property("ScCmd")), [r.cmd for r in sc.rows])
    expect("rows: arguments", list(mgr.get_editor_property("ScN")), [len(r.args) for r in sc.rows])
    expect("rows: mods", [str(m) for m in mgr.get_editor_property("ScModOf")], [r.mod or "None" for r in sc.rows])
    counts, summary = check(mgr)
    expect("states", list(mgr.get_editor_property("ScState")), [r.state for r in sc.rows])
    expect("effects", [e for e, s in zip(mgr.get_editor_property("ScEff"), mgr.get_editor_property("ScState")) if s in (sf.ST_APPLY, sf.ST_MISSING)],
           [r.eff for r in sc.rows if r.state in (sf.ST_APPLY, sf.ST_MISSING)])
    expect("counts", counts, {"ScMoveN": rep.move_n, "ScResetN": rep.reset_n, "ScSameN": rep.same_n, "ScMissN": rep.miss_n, "ScUnkN": rep.unk_n, "ScErrN": len(rep.errors)})
    expect("counts as expected", (rep.move_n, rep.same_n, rep.miss_n, rep.unk_n, len(rep.errors)), (2, 1, 3, 1, 5))
    expect("summary", summary.split("\n"), ["Pieces moved to another slot: 2", "Lines that change nothing (already so): 1", "Not installed: A pack that is not here (2 lines)",
                                            "Unknown pieces: 1 (lines 11)", "Line 12: wrong number or kind of arguments", "Line 13: unknown command", "Line 14: unknown slot",
                                            "Line 15: wrong number or kind of arguments", "Line 16: wrong number or kind of arguments"])
    expect("the check changed nothing", dump(mgr), ([], []))

    # without missing pieces
    mgr.call_method("Test Sc Run", args=(True,))
    expect("clean: done", (mgr.get_editor_property("ScMoveN"), mgr.get_editor_property("ScResetN")), (2, 0))
    expect("clean: file", dump(mgr), (["Alpha_Neck", "Zeta_Neck"], ["Zeta_Neck"]))
    expect("clean: worn in the new slot", slots_of(mgr, "Zeta_Neck"), ("Dress", "Dress", "Dress"))
    expect("clean: listed only", slots_of(mgr, "Alpha_Neck"), ("Dress", "Neck", "None"))
    parse(mgr, SCRIPT); counts, summary = check(mgr)
    expect("again: nothing left but the missing ones", (counts["ScMoveN"], counts["ScSameN"], counts["ScMissN"]), (0, 3, 3))

    # everything: the entries of pieces that are not here wait in the file
    mgr.call_method("Test Sc Run", args=(False,))
    expect("all: done", (mgr.get_editor_property("ScMoveN"), mgr.get_editor_property("ScResetN")), (3, 0))
    expect("all: file", dump(mgr), (["Alpha_Neck", "Ghost_A", "Ghost_B", "Typo_Piece", "Zeta_Neck"], ["Ghost_A", "Zeta_Neck"]))
    parse(mgr, SCRIPT); counts, summary = check(mgr)
    expect("again: all is so already", (counts["ScMoveN"], counts["ScMissN"], counts["ScSameN"], summary.split("\n")[0]), (0, 0, 6, "This script changes nothing here."))

    # a move to the table's own slot takes the entry away; a reset
    parse(mgr, "altui script 1\nclothSlotMove Alpha_Neck Neck worn\nclothSlotReset Typo_Piece"); counts, summary = check(mgr)
    expect("own slot and reset: counts", (counts["ScResetN"], counts["ScMissN"]), (1, 1)); mgr.call_method("Test Sc Run", args=(False,))
    expect("own slot and reset: file", dump(mgr), (["Ghost_A", "Ghost_B", "Zeta_Neck"], ["Ghost_A", "Zeta_Neck"]))
    expect("own slot and reset: back", slots_of(mgr, "Alpha_Neck"), ("Neck", "Neck", "None"))

    # export: reads back to the same state
    parse(mgr, "altui script 1\nclothSlotMove Casual_Mina_Neck Top"); check(mgr); mgr.call_method("Test Sc Run", args=(True,))
    want = ({"zeta_neck": "Dress", "ghost_a": "Skirt", "ghost_b": "Top", "casual_mina_neck": "Top"}, {"zeta_neck", "ghost_a"})
    origin = mgr.get_editor_property("ItemOriginMod"); caption = mgr.get_editor_property("ModCaption")   # the test catalog has no mod pieces: one for this part
    mgr.set_editor_property("ItemOriginMod", {"item:Casual_Mina_Neck": "Test_Pak"}); mgr.set_editor_property("ModCaption", {"Test_Pak": 'The "test" pack'})
    mgr.call_method("Test Sc Export", args=(False,)); text = str(mgr.get_editor_property("TmpStr")); unreal.log_warning("EDTEST info export: " + text.replace("\n", " | "))
    groups = [str(k) for k in mgr.get_editor_property("ScGrpKeys")]; expect("export: group of pieces that are not installed", "?" in groups, True)
    expect("export: groups", (groups, [str(n) for n in mgr.get_editor_property("ScGrpNames")], list(mgr.get_editor_property("ScGrpN"))),
           (["Test_Pak", "-", "?"], ['The "test" pack', "Base game", "Not installed"], [1, 1, 2]))
    expect("export: header", text.split("\n")[0], "altui script 1")
    expect("export: mod line", text.split("\n")[2:4], ['mod Test_Pak "The \\"test\\" pack"', "clothSlotMove Casual_Mina_Neck Top   # Casual_Mina_Neck"])
    expect("export: the mod's name reads back", sf.parse(text).mod_names, {"test_pak": 'The "test" pack'})
    back = sf.parse(text); m2 = sf.Model(pieces=PIECES, slots=slots.SLOTS, mods=mods); r2 = sf.check(back, m2); sf.run(back, m2)
    expect("export: no faulty line", r2.errors, []); expect("export: same state", m2.state(), want)
    # only the ticked group
    mgr.call_method("Test Sc Tick", args=("?",)); expect("tick", [str(s) for s in mgr.get_editor_property("ScSel")], ["?"])
    mgr.call_method("Test Sc Export", args=(False,)); part = sf.parse(str(mgr.get_editor_property("TmpStr")))
    expect("export: ticked group only", sorted(r.arg(0) for r in part.rows if r.cmd == sf.CMD_MOVE), ["Ghost_A", "Ghost_B"])
    mgr.call_method("Test Sc Tick", args=("?",)); expect("untick", list(mgr.get_editor_property("ScSel")), [])

    # the reverse script empties the state
    mgr.call_method("Test Sc Export", args=(True,)); undo = str(mgr.get_editor_property("TmpStr"))
    expect("reverse: kind", parse(mgr, undo), sf.KIND_OK); counts, summary = check(mgr)
    expect("reverse: counts", (counts["ScResetN"], counts["ScMissN"], counts["ScErrN"]), (2, 2, 0)); mgr.call_method("Test Sc Run", args=(False,))
    expect("reverse: file", dump(mgr), ([], [])); expect("reverse: back", slots_of(mgr, "Zeta_Neck"), ("Neck", "Neck", "None"))

    mgr.set_editor_property("ItemOriginMod", origin); mgr.set_editor_property("ModCaption", caption)

    # a long script
    big = "altui script 1\n" + "".join("clothSlotMove Ghost_%d Skirt worn   # piece %d\n" % (i, i) for i in range(1500))
    t0 = time.time(); kind = parse(mgr, big); counts, summary = check(mgr); t = time.time() - t0
    unreal.log_warning("EDTEST info 1500 lines parsed and checked: %.3f s" % t)
    expect("long script", (kind, counts["ScMissN"], counts["ScErrN"]), (sf.KIND_OK, 1500, 0)); expect("long script under 2 s", t < 2.0, True)

    mgr.call_method("Test Sm Reset All"); unreal.GameplayStatics.delete_game_in_slot("AltUI_SlotOverrides", 0)


run(main)
