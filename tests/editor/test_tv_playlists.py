"""Video playlists (spec 2026-11-22-playlists-tv-controls-design): the TV gets a playlist's files as its Videos, the places the videos
were left at move along by file name; back to all videos; a playlist with a missing file; changes to the active playlist reach
the TV at once. TvActor is the stub TV's class default object (its functions are empty: what the TV itself does is the play test)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"


def secs(n):
    for make in (lambda: unreal.MathLibrary.from_seconds(float(n)), lambda: unreal.Timespan(0, 0, 0, n, 0), lambda: unreal.MathLibrary.make_timespan(0, 0, 0, n, 0)):
        try: return make()
        except Exception: pass
    raise RuntimeError("no way to make a Timespan: %s" % [x for x in dir(unreal.MathLibrary) if "span" in x.lower() or "second" in x.lower()])
def total(t):
    for get in (lambda: unreal.MathLibrary.get_total_seconds(t), lambda: t.get_total_seconds(), lambda: unreal.MathLibrary.break_timespan(t)[3]):
        try: return int(round(get()))
        except Exception: pass
    raise RuntimeError("no way to read a Timespan: %s" % [x for x in dir(t) if not x.startswith("_")])
def state(tv):
    return ([str(v) for v in tv.get_editor_property("Videos")], [total(t) for t in tv.get_editor_property("Video Start Time")],
            tv.get_editor_property("current video index"))


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C"); tv = cdo("/Game/Project/Maps/JodisOffice/TV/TV_Actor.TV_Actor_C")
    mgr.call_method("Test Build"); mgr.call_method("Test Strings", args=(1,)); mgr.set_editor_property("PanelOpen", False)
    unreal.GameplayStatics.delete_game_in_slot("AltUI_Playlists", 0); mgr.call_method("Test Playlists Reset"); mgr.call_method("Test Tv Reset")
    mgr.call_method("Test Tv Actor", args=(tv,))
    tv.set_editor_property("Videos", []); tv.set_editor_property("Video Start Time", []); tv.set_editor_property("current video index", -1); tv.set_editor_property("is working", False)
    mgr.call_method("Test Vl New", args=("c.mp4",)); a = mgr.get_editor_property("TmpDrawerId")
    for f in ("x.mp4", "a.mp4"): mgr.call_method("Test Vl Toggle", args=(a, f))
    mgr.call_method("Test Tv Set List", args=(a,))
    expect("a TV that never read its list is left alone", (state(tv), mgr.get_editor_property("TvActiveList")), (([], [], -1), 0))
    tv.set_editor_property("Videos", ["a.mp4", "b.mp4", "c.mp4", "d.mp4"]); tv.set_editor_property("Video Start Time", [secs(10), secs(20), secs(30), secs(40)])
    tv.set_editor_property("current video index", 2)
    mgr.call_method("Test Tv Rows", args=(0,)); expect("all videos shown", [str(v) for v in mgr.get_editor_property("TmpDrawerNames")], ["a.mp4", "b.mp4", "c.mp4", "d.mp4"])
    mgr.call_method("Test Tv Rows", args=(a,)); expect("a playlist shown: its files that exist, in its order", [str(v) for v in mgr.get_editor_property("TmpDrawerNames")], ["c.mp4", "a.mp4"])
    mgr.call_method("Test Tv Set List", args=(a,))
    expect("playlist active: its files and their places, the current video stays", (state(tv), mgr.get_editor_property("TvActiveList")), ((["c.mp4", "a.mp4"], [30, 10], 0), a))
    mgr.call_method("Test Tv Rows", args=(0,)); expect("all videos still known", [str(v) for v in mgr.get_editor_property("TmpDrawerNames")], ["a.mp4", "b.mp4", "c.mp4", "d.mp4"])
    tv.set_editor_property("Video Start Time", [secs(33), secs(11)]); tv.set_editor_property("current video index", 1)   # the TV played on
    mgr.call_method("Test Vl Toggle", args=(a, "d.mp4")); expect("a video put into the active playlist reaches the TV at once", state(tv), (["c.mp4", "a.mp4", "d.mp4"], [33, 11, 40], 1))
    mgr.call_method("Test Tv Menu File", args=("a.mp4",)); mgr.set_editor_property("TvShownList", a)
    mgr.call_method("Test Vl Action", args=("Vl:Earlier",)); mgr.call_method("Test Vl Action", args=("Vl:Earlier",))   # twice: the entry of the missing file x.mp4 lies between
    expect("moved earlier in the menu: the TV follows, the current video with it", state(tv), (["a.mp4", "c.mp4", "d.mp4"], [11, 33, 40], 0))
    mgr.call_method("Test Vl Action", args=("Vl:RemoveHere",))
    expect("the current video taken out: the first one is current", state(tv), (["c.mp4", "d.mp4"], [33, 40], 0))
    mgr.call_method("Test Tv Set List", args=(0,))
    expect("back to all videos, every place kept", (state(tv), mgr.get_editor_property("TvActiveList")), ((["a.mp4", "b.mp4", "c.mp4", "d.mp4"], [11, 20, 33, 40], 2), 0))
    mgr.call_method("Test Tv Set List", args=(a,)); mgr.call_method("Test Vl Delete", args=(a,))
    expect("the active playlist deleted: all videos", (state(tv)[0], mgr.get_editor_property("TvActiveList")), (["a.mp4", "b.mp4", "c.mp4", "d.mp4"], 0))
    mgr.call_method("Test Vl New", args=("gone.mp4",)); b = mgr.get_editor_property("TmpDrawerId"); mgr.call_method("Test Tv Set List", args=(b,))
    expect("a playlist without a file that exists: all videos", (state(tv)[0], mgr.get_editor_property("TvActiveList")), (["a.mp4", "b.mp4", "c.mp4", "d.mp4"], 0))
    mgr.call_method("Test Tv Rows", args=(999,)); expect("a list that is gone: all videos shown", mgr.get_editor_property("TvShownList"), 0)
    # volume: the slider's percent is kept as TvQuiet (0 = never set = full volume)
    mgr.call_method("Test Link Slider", args=("TvVolume", 40.0)); expect("volume 40 % -> quiet 0.6", round(mgr.get_editor_property("TvQuiet"), 3), 0.6)
    mgr.call_method("Test Link Slider", args=("TvVolume", 100.0)); expect("full volume -> quiet 0", round(mgr.get_editor_property("TvQuiet"), 3), 0.0)
    mgr.call_method("Test Link Slider", args=("TvVolume", 200.0)); expect("200 % -> quiet -1", round(mgr.get_editor_property("TvQuiet"), 3), -1.0)
    mgr.call_method("Test Link Slider", args=("TvVolume", 100.0))
    tv.set_editor_property("Videos", []); tv.set_editor_property("Video Start Time", []); tv.set_editor_property("current video index", -1)
    mgr.call_method("Test Tv Actor", args=(None,)); mgr.call_method("Test Tv Reset"); mgr.call_method("Test Playlists Reset"); unreal.GameplayStatics.delete_game_in_slot("AltUI_Playlists", 0)


run(main)
