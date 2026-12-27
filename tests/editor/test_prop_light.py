"""Light on objects: S_PropObj.Light (S_PropLight) survives SaveGameToSlot / LoadGameFromSlot (own slot, deleted again); an object
made without the field reads Light empty (On false, Range 0 - Take Light gives it the defaults). Structs are not reachable from Python
in 4.27: the manager's event builds, saves, loads and writes what came back into its Tmp variables."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *


def main():
    mgr = cdo("/Game/Mod/AltUI/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Prop Light Round Trip")
    expect("range + cone + offset z (1234 + 33 + 3)", round(mgr.get_editor_property("TmpFloat"), 3), 1270.0)
    expect("on, spot, has offset, shadows", mgr.get_editor_property("TmpBool"), True)
    expect("object without light: off, range 0", mgr.get_editor_property("TmpStr"), "false0.0")


run(main)
