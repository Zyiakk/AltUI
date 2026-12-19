"""Voice Record Set (the record part of Voice Set Choice) writes the record's voice (internal design notes)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    for v in ("Female_3", "Female_4"):
        mgr.call_method("Test Voice Set Choice", (v,))
        expect("voice " + v, str(mgr.get_editor_property("TmpName")), v)


run(main)
