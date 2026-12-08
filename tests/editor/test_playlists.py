"""Playlists of poses and TV videos (spec 2026-11-22-playlists-tv-controls-design): new ones are numbered, entries go in at the
end / out, move earlier / later, rename / move / delete, one id counter for both kinds, kept in AltUI_Playlists.sav."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"


def lists(mgr, p):
    """(Id, Name, Items in order) per playlist of kind p ("Pl" / "Vl"); Python cannot read a user struct's fields."""
    mgr.call_method("Test %s Dump" % p)
    ids, names, items = (list(mgr.get_editor_property(k)) for k in ("TmpDrawerIds", "TmpDrawerNames", "TmpDrawerItems"))
    return [(i, str(n), [x for x in str(t).split("|") if x]) for i, n, t in zip(ids, names, items)]


def new(mgr, p, item): mgr.call_method("Test %s New" % p, args=(item,)); return mgr.get_editor_property("TmpDrawerId")


def shown(mgr):
    mgr.call_method("Test Pl Shown"); return [str(n) for n in mgr.get_editor_property("TmpNames")], mgr.get_editor_property("TmpBool")


def poses(mgr):
    """Poses page: the sidebar entry "PlNew" makes a playlist, a chosen playlist shows its rows in its order (the stub table has the
    poses SitFloor and ModPose), the menu rows put a pose in / out and move it, rename and delete."""
    cat = lambda: str(mgr.get_editor_property("PoseCat"))
    mgr.set_editor_property("PoseCat", "None"); mgr.set_editor_property("PoseSearchText", ""); mgr.set_editor_property("PoseGroup", "None")
    expect("no playlist chosen: every row", shown(mgr), (["SitFloor", "ModPose"], False))
    mgr.call_method("Test Pl Pick Cat", args=("PlNew",)); a = mgr.get_editor_property("PoseList")
    expect("PlNew makes one and selects it", (cat(), a > 0, lists(mgr, "Pl")), ("Pl:%d" % a, True, [(a, "Playlist 1", [])]))
    expect("empty playlist: no rows", shown(mgr), ([], True))
    for row in ("ModPose", "Gone_Pose", "SitFloor"):
        mgr.set_editor_property("ContextItem", row); mgr.call_method("Test Pl Action", args=("Pl:T:%d" % a,))
    expect("in through the submenu row", lists(mgr, "Pl")[0][2], ["ModPose", "Gone_Pose", "SitFloor"])
    expect("the playlist's order, a row of a missing mod left out", shown(mgr), (["ModPose", "SitFloor"], True))
    mgr.call_method("Test Pl Count", args=(a,)); expect("count = rows that exist", mgr.get_editor_property("TmpI"), 2)
    mgr.set_editor_property("ContextItem", "SitFloor"); mgr.call_method("Test Pl Action", args=("Pl:Earlier",)); mgr.call_method("Test Pl Action", args=("Pl:Earlier",))
    expect("earlier, twice", shown(mgr)[0], ["SitFloor", "ModPose"])
    mgr.call_method("Test Pl Action", args=("Pl:Later",)); expect("later", lists(mgr, "Pl")[0][2], ["ModPose", "SitFloor", "Gone_Pose"])
    mgr.call_method("Test Pl Action", args=("Pl:RemoveHere",)); expect("remove from this playlist", shown(mgr)[0], ["ModPose"])
    mgr.call_method("Test Pl Action", args=("Pl:NewWith",)); b = lists(mgr, "Pl")[1][0]
    expect("new playlist with the pose", lists(mgr, "Pl")[1][1:], ("Playlist 2", ["SitFloor"]))
    mgr.call_method("Test Pl Action", args=("Pl:T:%d" % b,)); expect("out through the submenu row", lists(mgr, "Pl")[1][2], [])
    mgr.call_method("Test Playlist Finish Rename", args=("Pl:%d" % b, "Photos")); expect("rename from the sidebar field", lists(mgr, "Pl")[1][1], "Photos")
    mgr.set_editor_property("PlMenuId", b); mgr.call_method("Test Pl Action", args=("Pl:Up",)); expect("menu: up", [i for i, _, _ in lists(mgr, "Pl")], [b, a])
    mgr.call_method("Test Pl Action", args=("Pl:Down",)); expect("menu: down", [i for i, _, _ in lists(mgr, "Pl")], [a, b])
    mgr.call_method("Test Pl Pick Cat", args=("Stand",)); expect("another entry: no playlist saved", (cat(), mgr.get_editor_property("PoseList")), ("Stand", 0))
    mgr.call_method("Test Pl Pick Cat", args=("Pl:%d" % a,)); mgr.set_editor_property("PoseCat", "None"); mgr.call_method("Test Pl Restore")
    expect("the playlist chosen last comes back", cat(), "Pl:%d" % a)
    mgr.set_editor_property("PlMenuId", a); mgr.call_method("Test Pl Action", args=("Pl:DelYes",))
    expect("deleting the chosen playlist goes back to All", (cat(), mgr.get_editor_property("PoseList"), [i for i, _, _ in lists(mgr, "Pl")]), ("None", 0, [b]))
    mgr.set_editor_property("PoseList", 999); mgr.call_method("Test Pl Restore"); expect("a playlist that is gone is not restored", cat(), "None")
    # playing: which entry comes next (the start of a pose needs Jodi - play test)
    def nxt(idx): mgr.call_method("Test Pl Pick Next", args=(b, idx)); return str(mgr.get_editor_property("TmpName")), mgr.get_editor_property("TmpI")
    expect("an empty playlist has no next", nxt(-1)[0], "None")
    for row in ("SitFloor", "Gone_Pose", "ModPose"): mgr.call_method("Test Pl Toggle", args=(b, row))
    expect("first entry", nxt(-1), ("SitFloor", 0)); expect("a missing row is skipped", nxt(0), ("ModPose", 2)); expect("round the end", nxt(2), ("SitFloor", 0))
    mgr.call_method("Test Pl Toggle", args=(b, "ModPose")); expect("one entry left: the same again", nxt(0), ("SitFloor", 0))
    mgr.call_method("Test Link Slider", args=("PlaylistSecs", 45.0)); expect("change after, from the slider", mgr.get_editor_property("PlaylistSecs"), 45.0)
    mgr.set_editor_property("PlaylistSecs", 0.0)
    # sound muted per pose (the tick that stops the sound needs the game state - play test)
    mgr.set_editor_property("PoseMuted", []); mgr.call_method("Test Pose Mute", args=("ModPose",))
    expect("muted", (mgr.get_editor_property("TmpBool"), [str(n) for n in mgr.get_editor_property("PoseMuted")]), (True, ["ModPose"]))
    mgr.call_method("Test Pose Mute", args=("ModPose",)); expect("sound on again", (mgr.get_editor_property("TmpBool"), list(mgr.get_editor_property("PoseMuted"))), (False, []))


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Build"); mgr.call_method("Test Strings", args=(1,)); mgr.set_editor_property("PanelOpen", False)   # 1 = English
    unreal.GameplayStatics.delete_game_in_slot("AltUI_Playlists", 0); mgr.call_method("Test Playlists Reset")
    a = new(mgr, "Pl", "None"); b = new(mgr, "Pl", "PoseX"); v = new(mgr, "Vl", "")
    expect("numbered names", [(i, n) for i, n, _ in lists(mgr, "Pl")], [(a, "Playlist 1"), (b, "Playlist 2")])
    expect("new with an entry", lists(mgr, "Pl")[1][2], ["PoseX"])
    expect("videos number on their own, ids are shared", (lists(mgr, "Vl"), v > b > a > 0), ([(v, "Playlist 1", [])], True))
    for it in ("A", "B", "C"): mgr.call_method("Test Pl Toggle", args=(a, it))
    expect("entries in the order they went in", lists(mgr, "Pl")[0][2], ["A", "B", "C"])
    mgr.call_method("Test Pl Move Item", args=(a, "B", -1)); expect("earlier", lists(mgr, "Pl")[0][2], ["B", "A", "C"])
    mgr.call_method("Test Pl Move Item", args=(a, "B", -1)); expect("first stays first", lists(mgr, "Pl")[0][2], ["B", "A", "C"])
    mgr.call_method("Test Pl Move Item", args=(a, "C", 1)); expect("last stays last", lists(mgr, "Pl")[0][2], ["B", "A", "C"])
    mgr.call_method("Test Pl Move Item", args=(a, "Nope", 1)); expect("unknown entry: nothing", lists(mgr, "Pl")[0][2], ["B", "A", "C"])
    mgr.call_method("Test Pl Move Item", args=(a, "B", 1)); expect("later", lists(mgr, "Pl")[0][2], ["A", "B", "C"])
    mgr.call_method("Test Pl Toggle", args=(a, "A")); expect("out", lists(mgr, "Pl")[0][2], ["B", "C"])
    mgr.call_method("Test Pl Toggle", args=(b, "B")); expect("an entry in two playlists", lists(mgr, "Pl")[1][2], ["PoseX", "B"])
    for f in ("a.mp4", "b.mp4", "c d.mp4"): mgr.call_method("Test Vl Toggle", args=(v, f))
    mgr.call_method("Test Vl Move Item", args=(v, "c d.mp4", -1)); expect("video entries are file names", lists(mgr, "Vl")[0][2], ["a.mp4", "c d.mp4", "b.mp4"])
    mgr.call_method("Test Pl Rename", args=(a, "  Dance night  ")); expect("rename trims", lists(mgr, "Pl")[0][1], "Dance night")
    mgr.call_method("Test Pl Rename", args=(a, "   ")); expect("empty name: nothing", lists(mgr, "Pl")[0][1], "Dance night")
    mgr.call_method("Test Pl Move", args=(a, 1)); expect("playlist down", [i for i, _, _ in lists(mgr, "Pl")], [b, a])
    mgr.call_method("Test Pl Move", args=(a, 1)); expect("at the end: nothing", [i for i, _, _ in lists(mgr, "Pl")], [b, a])
    mgr.call_method("Test Pl Move", args=(a, -1)); expect("playlist up", [i for i, _, _ in lists(mgr, "Pl")], [a, b])
    before = (lists(mgr, "Pl"), lists(mgr, "Vl"))
    mgr.call_method("Test Playlists Reload"); expect("the file has the same", (lists(mgr, "Pl"), lists(mgr, "Vl")), before)
    mgr.call_method("Test Pl Delete", args=(a,)); expect("deleted", [i for i, _, _ in lists(mgr, "Pl")], [b])
    mgr.call_method("Test Pl Delete", args=(999,)); expect("unknown playlist: nothing", [i for i, _, _ in lists(mgr, "Pl")], [b])
    c = new(mgr, "Pl", "None"); expect("ids not reused, the free number is taken", (c > v, lists(mgr, "Pl")[1][1]), (True, "Playlist 1"))
    mgr.call_method("Test Playlists Reset"); mgr.call_method("Test Strings", args=(0,)); new(mgr, "Vl", "")   # 0 = German
    expect("name in the panel language", lists(mgr, "Vl")[0][1], "Playlist 1")
    mgr.call_method("Test Playlists Reset"); mgr.call_method("Test Strings", args=(1,))
    poses(mgr)
    mgr.call_method("Test Playlists Reset"); mgr.set_editor_property("PoseCat", "None"); mgr.set_editor_property("PoseList", 0)
    unreal.GameplayStatics.delete_game_in_slot("AltUI_Playlists", 0)


run(main)
