"""Looks keep the damage of their pieces (spec 2026-11-23-look-schaden-design): Take Snapshot on the real blueprint takes the damage
of exactly the pieces asked for (SnapDamageKeys), uses the request up, and takes none when nothing was asked."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.set_editor_property("SnapDamageWorn", False); mgr.set_editor_property("SnapDamageKeys", [unreal.Name("PieceA"), unreal.Name("PieceB")])
    mgr.call_method("Test Snapshot Colors")
    expect("damage taken for the pieces asked for", sorted(str(k) for k in mgr.get_editor_property("TmpDamage").keys()), ["PieceA", "PieceB"])
    expect("the request is used up", len(mgr.get_editor_property("SnapDamageKeys")), 0)
    mgr.call_method("Test Snapshot Colors")
    expect("nothing asked: no damage in the snapshot", len(mgr.get_editor_property("TmpDamage")), 0)
    expect("the worn request is off", mgr.get_editor_property("SnapDamageWorn"), False)


run(main)
