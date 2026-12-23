"""Picture fields and the figure row of mod pages (internal design notes), on the manager's class
default object (no world, no panel):
- the scan reads the new columns of the stub mod (PerFigure on its entry, PicFolder / PicPrefix / PicCount / PicDefault on its field);
- Mod Pic Files against real files in Saved/SaveGames/<TEST_PIC_DIR> (made here, removed afterwards);
- On AltUI Figure reaches an actor with BPI_AltUIModFigure (BP_ModFigure), and the value read afterwards is that figure's; an object
  without the interface stays silent;
- Mod Figure List without followers offers nobody (the row stays hidden)."""
import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import modui as mu
M = "/Game/Mod/AltUI"


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.set_editor_property("ModScanned", False)
    mgr.call_method("Test Mod Scan")
    key = "%s/Figures" % mu.TEST_MOD
    mgr.call_method("Test Mod Fields", args=(key,))
    expect("Figures: the Picture field is read (not left out) with its colour and the WeaponSkin field", [str(n) for n in mgr.get_editor_property("TmpNames")], ["Deck", "Grip", "UMP45"])
    mgr.call_method("Test Mod Pic Entry", args=(key,))
    expect("entry column PerFigure read", mgr.get_editor_property("TmpBool"), True)
    q = mu.TEST_FIELDS["Q_Pic"]
    expect("Picture columns read", str(mgr.get_editor_property("TmpStr")), "|".join([q["PicFolder"], q["PicPrefix"], str(q["PicCount"]), q["PicDefault"]]))
    mgr.call_method("Test Mod Pic Entry", args=("%s/First" % mu.TEST_MOD,))
    expect("an entry without the column: PerFigure false", mgr.get_editor_property("TmpBool"), False)

    # WeaponSkin field (Q_WSkin): kept as a field without a mod actor, drawn as the picture row (PicVB); the "Original" chip follows the Picture convention
    w = mu.TEST_FIELDS["Q_WSkin"]
    expect("WeaponSkin is an actorless type", w["Type"] in mu.ACTORLESS, True)
    wcdo = cdo(M + "/W_ModField.W_ModField_C")
    try: wcdo.get_editor_property("PicVB"); has_pic = True
    except Exception: has_pic = False
    expect("W_ModField has the picture row PicVB", has_pic, True)
    expect("Original chip of the WeaponSkin field", mu.PIC_CHIP + w["Key"] + "|", "MPic:UMP45|")

    # the files: exactly the names that exist, by number, then .png / .jpg / .jpeg
    d = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "SaveGames", *mu.TEST_PIC_DIR.split("/"))
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f in mu.TEST_PIC_FILES: open(os.path.join(d, f), "wb").write(b"x")
    try:
        mgr.call_method("Test Mod Pic Files", args=(mu.TEST_PIC_DIR, "Pic_", 3))
        expect("files that exist, in order", [str(x) for x in mgr.get_editor_property("ModPicFiles")], mu.TEST_PIC_CHIPS)
        mgr.call_method("Test Mod Pic Files", args=(mu.TEST_PIC_DIR, "Pic_", 0))
        expect("count 0: none", list(mgr.get_editor_property("ModPicFiles")), [])
        mgr.call_method("Test Mod Pic Files", args=(mu.TEST_PIC_DIR, "Pic_", 1000))
        expect("count clamped, Pic_10 found", [str(x) for x in mgr.get_editor_property("ModPicFiles")], mu.pic_files(set(mu.TEST_PIC_FILES), "Pic_", 1000))
        mgr.call_method("Test Mod Pic Files", args=("AltUITest/NoSuchFolder", "Pic_", 3))
        expect("a missing folder: none", list(mgr.get_editor_property("ModPicFiles")), [])
    finally:
        shutil.rmtree(os.path.dirname(d), ignore_errors=True)

    # the figure reaches the actor before its values are read
    fig = cdo(mu.TEST_FIGURE + "." + mu.TEST_FIGURE.rsplit("/", 1)[1] + "_C")
    mgr.call_method("Test Mod Figure", args=(fig, "Fol_7", "Deck"))
    expect("On AltUI Figure arrives, the value read is that figure's", str(mgr.get_editor_property("TmpStr")), "Fol_7|Deck")
    mgr.call_method("Test Mod Figure", args=(fig, "", "Grip"))
    expect("Jodi is the empty figure", str(mgr.get_editor_property("TmpStr")), "|Grip")
    pl = cdo("/Script/Engine.PointLight")
    mgr.call_method("Test Mod Figure", args=(pl, "Fol_7", "Deck"))
    expect("an object without the interfaces: nothing, no error", str(mgr.get_editor_property("TmpStr")), "")

    mgr.call_method("Test Mod Figure List")
    ids = [str(x) for x in mgr.get_editor_property("ModFigIds")]; names = [str(x) for x in mgr.get_editor_property("ModFigNames")]
    expect("figure list: one name per id", len(ids), len(names))
    expect("figure list: no empty id (Jodi is not in the list)", "" in ids, False)


run(main)
