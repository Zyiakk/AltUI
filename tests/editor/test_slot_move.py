"""A piece of clothing moved to another slot (spec 2026-11-22-slot-umhaengen-design): the list follows the new slot, the wear slot
only with "also wear it there", an entry on a slot the game does not know is passed over, the table's own slot = no entry, kept in
AltUI_SlotOverrides.sav. (Wearing itself needs a figure: unit tests on the graphs and the play test.)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"


def filtered(mgr, slot):
    mgr.call_method("Test Filter", args=(slot, "None", "", False, False, False, False))
    return [str(n) for n in mgr.get_editor_property("TmpNames")]


def slots(mgr, name):
    """(list slot, wear slot, slot worn in when moved and worn there)."""
    out = []
    for f in ("Item Slot", "Wear Slot", "Ov Wear Slot"):
        mgr.call_method("Test Sm " + f, args=(name,)); out.append(str(mgr.get_editor_property("TmpName")))
    return tuple(out)


def dump(mgr):
    mgr.call_method("Test Sm Dump")
    return sorted(str(n) for n in mgr.get_editor_property("TmpNames")), sorted(str(n) for n in mgr.get_editor_property("SmNames"))


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Build"); mgr.call_method("Test Strings", args=(1,)); mgr.set_editor_property("PanelOpen", False)
    mgr.set_editor_property("Favorites", []); mgr.set_editor_property("Worn", [])
    mgr.call_method("Test Drawers Reset"); mgr.call_method("Test Sm Reset All")
    expect("before", (filtered(mgr, "Neck"), slots(mgr, "Zeta_Neck")), (["Alpha_Neck", "Casual_Mina_Neck", "Zeta_Neck"], ("Neck", "Neck", "None")))
    # moved: listed under the new slot, still worn as a Neck piece
    mgr.call_method("Test Sm Move", args=("Zeta_Neck", "Dress"))
    expect("list follows", (filtered(mgr, "Neck"), "Zeta_Neck" in filtered(mgr, "Dress")), (["Alpha_Neck", "Casual_Mina_Neck"], True))
    expect("listed only: worn as before", slots(mgr, "Zeta_Neck"), ("Dress", "Neck", "None"))
    expect("the others untouched", slots(mgr, "Alpha_Neck"), ("Neck", "Neck", "None"))
    # also worn there
    mgr.call_method("Test Sm Worn", args=("Zeta_Neck", True))
    expect("worn there", slots(mgr, "Zeta_Neck"), ("Dress", "Dress", "Dress"))
    expect("file", dump(mgr), (["Zeta_Neck"], ["Zeta_Neck"]))
    mgr.call_method("Test Sm Reload")
    expect("after reading the file again", slots(mgr, "Zeta_Neck"), ("Dress", "Dress", "Dress"))
    mgr.call_method("Test Sm Worn", args=("Zeta_Neck", False))
    expect("worn there off", (slots(mgr, "Zeta_Neck"), dump(mgr)), (("Dress", "Neck", "None"), (["Zeta_Neck"], [])))
    # a slot the game does not know: the entry stays in the file and is passed over
    mgr.call_method("Test Sm Move", args=("Alpha_Neck", "NoSuchSlot")); mgr.call_method("Test Sm Reload")
    expect("unknown slot passed over", (slots(mgr, "Alpha_Neck"), dump(mgr)[0]), (("Neck", "Neck", "None"), ["Alpha_Neck", "Zeta_Neck"]))
    # the table's own slot = no entry; reset
    mgr.call_method("Test Sm Move", args=("Zeta_Neck", "Neck"))
    expect("own slot = no entry", (slots(mgr, "Zeta_Neck"), dump(mgr)[0], filtered(mgr, "Neck")), (("Neck", "Neck", "None"), ["Alpha_Neck"], ["Alpha_Neck", "Casual_Mina_Neck", "Zeta_Neck"]))
    mgr.call_method("Test Sm Reset", args=("Alpha_Neck",))
    expect("reset", dump(mgr), ([], []))
    mgr.call_method("Test Sm Reset All"); unreal.GameplayStatics.delete_game_in_slot("AltUI_SlotOverrides", 0)


run(main)
