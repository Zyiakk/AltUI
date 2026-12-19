import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import survivor as sv
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"

def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Body Mods")
    bodies = [str(n) for n in mgr.get_editor_property("BodyMods")]
    expect("survivor chip is the last body", bodies[-1] if bodies else None, sv.CHIP)
    for path, want in ((sv.MESH, sv.CHIP), ("/Game/Mod/BodyAltUI_X/Female.Female", "BodyAltUI_X"), ("/Game/Project/Character/Player/Jodi/Body.Body", "None")):
        mgr.call_method("Test Body Of Mesh Path", args=(path,))
        expect("body of " + path, str(mgr.get_editor_property("TmpName")), want)


run(main)
