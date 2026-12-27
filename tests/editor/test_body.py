import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import bodyscale_groups as bg
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"

def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Body Mods")   # stub DLC_MainTable: Body_TestBody + SomeMod
    expect("body mods filtered by prefix", [str(n) for n in mgr.get_editor_property("BodyMods")], ["Body_TestBody", "AltUISurvivor"])   # + the built-in Survivor chip (2026-12-18)
    mgr.call_method("Test Body Caption", args=("Body_TestBody",))
    expect("caption from mod table", str(mgr.get_editor_property("TmpText")), "Test Body")
    mgr.call_method("Test Body Mods")
    expect("rescan does not duplicate", len(mgr.get_editor_property("BodyMods")), 2)
    # bone-scale factors per body (Settings.BodyScales) and the generated post-process ABP
    N = list(bg.NEUTRAL)
    mgr.call_method("Test Body Scales", args=("Body_Nope",))
    expect("missing body -> neutral", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], N)
    full = [1.2, 1.0, 0.8, 1.0, 1.0, 1.5, 0.7, 1.1, 0.9, 1.1, 5.0, -5.0, 0.5, 2.0, 0.0, 3.0, -0.5, -2.0, 1.1, 0.9, 1.3]
    mgr.call_method("Test Set Body Scales", args=("Body_X", full))
    mgr.call_method("Test Body Scales", args=("Body_X",))
    expect("saved factors returned", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], full)
    mgr.call_method("Test Set Body Scales", args=("Body_18", full[:18]))   # saved before head / neck (2026-12-25)
    mgr.call_method("Test Body Scales", args=("Body_18",))
    expect("18 entries -> neutral head / neck", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], full[:18] + N[18:])
    mgr.call_method("Test Set Body Scales", args=("Body_17", full[:17]))   # saved before the leg spacing slider
    mgr.call_method("Test Body Scales", args=("Body_17",))
    expect("17 entries -> neutral leg spacing", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], full[:17] + N[17:])
    mgr.call_method("Test Set Body Scales", args=("Body_Nine", full[:9]))   # saved before 2026-10-09 -> new sliders neutral
    mgr.call_method("Test Body Scales", args=("Body_Nine",))
    expect("nine entries -> neutral tail", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], full[:9] + N[9:])
    mgr.call_method("Test Set Body Scales", args=("Body_Pre", full[:8]))   # saved before the waist slider
    mgr.call_method("Test Body Scales", args=("Body_Pre",))
    expect("eight entries -> neutral tail", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], full[:8] + N[8:])
    mgr.call_method("Test Set Body Scales", args=("Body_Old", full[:6]))   # another layout -> ignored
    mgr.call_method("Test Body Scales", args=("Body_Old",))
    expect("older layout -> neutral", [round(x, 3) for x in mgr.get_editor_property("TmpFloats")], N)
    mgr.call_method("Test Vector Or One", args=(unreal.Vector(0, 0, 0),)); expect("zero default -> one", mgr.get_editor_property("TmpVector"), unreal.Vector(1, 1, 1))
    mgr.call_method("Test Vector Or One", args=(unreal.Vector(1.3, 1.2, 1.15),)); expect("real default kept", mgr.get_editor_property("TmpVector"), unreal.Vector(1.3, 1.2, 1.15))
    # body presets: tiles of one body, a move stays among them, the quick menu item finds its preset
    mgr.call_method("Test Body Presets Reset")
    for body, name, i in (("Body_X", "A", 1), ("Body_Y", "B", 2), ("Body_X", "C", 3), ("Body_X", "D", 4)):
        mgr.call_method("Test Add Body Preset Raw", args=(body, name, i))
    mgr.call_method("Test Body Preset Tiles", args=("Body_X",))
    expect("tiles of Body_X", list(mgr.get_editor_property("BodyPresetTiles")), [0, 2, 3])
    mgr.call_method("Test Body Preset Move", args=(2, 0))   # D to the front of Body_X
    mgr.call_method("Test Body Preset Tiles", args=("Body_X",))
    mgr.call_method("Test Body Preset Names"); names = [str(x) for x in mgr.get_editor_property("TmpStrings")]   # S_BodyPreset members carry internal names
    expect("move keeps other bodies in place", names, ["D", "A", "B", "C"])
    mgr.call_method("Test Body Preset Move", args=(0, 2))   # D back to the end of Body_X
    mgr.call_method("Test Body Preset Names"); names = [str(x) for x in mgr.get_editor_property("TmpStrings")]   # S_BodyPreset members carry internal names
    expect("move right", names, ["A", "B", "C", "D"])
    mgr.call_method("Test Body Preset Item", args=("bodypreset:3",))
    expect("quick item index", mgr.get_editor_property("TmpI"), 2)
    expect("quick item caption ends with the name", str(mgr.get_editor_property("TmpStr3")).endswith(" › C"), True)
    abp = cdo(M + "/ABP_BodyScale.ABP_BodyScale_C")
    expect("ABP default Breasts", abp.get_editor_property("Breasts"), unreal.Vector(1, 1, 1))
    expect("ABP default Waist", abp.get_editor_property("Waist"), unreal.Vector(1, 1, 1))
    expect("ABP default BreastAngle", abp.get_editor_property("BreastAngle"), unreal.Rotator(0, 0, 0))
    expect("ABP default Pelvis", abp.get_editor_property("Pelvis"), unreal.Vector(1, 1, 1))
run(main)
