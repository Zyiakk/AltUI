"""Custom poses (data level): the list in a slot of its own - store keeps only the pose bones with their rotations, the same name
(case does not matter) replaces in place, an empty name stores nothing; rename refuses an empty or taken name and takes the
favourite / hidden mark along; delete drops the pose and its marks; a unique name gets a number. Uses the slot AltUI_Poses_EdTest
and removes its marks again."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import unreal
from edtest_lib import *
import share_format as sf


def main():
    mgr = cdo("/Game/Mod/AltUI/BP_AltUIManager.BP_AltUIManager_C")
    def tmp_i(): return mgr.get_editor_property("TmpI")
    def dump(i=0):
        mgr.call_method("Test CPose Dump", args=(i,)); return tmp_i(), mgr.get_editor_property("TmpStr"), mgr.get_editor_property("TmpStr2")
    def store(name, yaw=0.0):
        mgr.call_method("Test Store CPose", args=(name, yaw)); return tmp_i()
    def rename(i, name):
        mgr.call_method("Test Rename CPose", args=(i, name)); return tmp_i()
    def unique(name):
        mgr.call_method("Test Unique CPose", args=(name,)); return mgr.get_editor_property("TmpStr")
    def marks(name):
        mgr.call_method("Test CPose Marks", args=(name,)); return tmp_i()

    mgr.call_method("Test CPose Reset")
    expect("empty list", dump()[0], 0)
    expect("stored, not a replacement", store("  A "), 0)
    expect("trimmed, only pose bones, each with its rotation", dump(0), (1, "A", "pelvis:1|spine_01:2|head:4|"))
    expect("same name in another spelling replaces", store("a"), 1)
    expect("still one pose, new spelling", dump(0)[:2], (1, "a"))
    store("  "); expect("empty name stores nothing", dump()[0], 1)
    store("B"); expect("second pose behind the first", dump(1)[:2], (2, "B"))
    store("a"); expect("a replaced pose keeps its place", dump(0)[:2], (2, "a"))

    mgr.call_method("Test CPose Reload"); expect("read back from the slot", dump(1)[:2], (2, "B"))

    expect("rename to a taken name refused", rename(1, "A"), 0); expect("name unchanged", dump(1)[1], "B")
    expect("rename to an empty name refused", rename(1, "  "), 0)
    expect("rename outside the list refused", rename(7, "X"), 0)
    mgr.call_method("Test CPose Mark", args=("B", False)); mgr.call_method("Test CPose Mark", args=("B", True))
    expect("marked favourite and hidden", marks("B"), 3)
    expect("rename", rename(1, " C "), 1); expect("renamed, trimmed", dump(1)[:2], (2, "C"))
    expect("marks went along", (marks("C"), marks("B")), (3, 0))
    expect("its own name in another spelling is fine", rename(1, "c"), 1); expect("marks still there", marks("c"), 3)

    expect("free name stays", unique("Neu"), "Neu")
    expect("taken name gets a number", unique("A"), "A 2")
    store("A 2"); expect("the next free number", unique("a"), "a 3")

    mgr.call_method("Test Delete CPose", args=(1,)); expect("deleted", dump(1)[:2], (2, "A 2")); expect("its marks are gone", marks("c"), 0)
    mgr.call_method("Test Delete CPose", args=(9,)); expect("delete outside the list does nothing", dump()[0], 2)
    # playing, as far as it goes without a Jodi: the blend, stop, abort, what a pose writes
    mgr.call_method("Test CPose Reset")
    def state():
        mgr.call_method("Test CPose State"); return mgr.get_editor_property("TmpStr"), tmp_i(), mgr.get_editor_property("TmpStr2")
    def tick(dt): mgr.call_method("Test CPose Tick", args=(dt,))
    expect("nothing running", state(), ("", 0, "false|0"))
    tick(0.2); expect("a tick without a pose does nothing", state(), ("", 0, "false|0"))
    store("A"); mgr.call_method("Test Start CPose", args=("A",)); expect("no Jodi: start does nothing", state()[0], "")
    mgr.call_method("Test CPose Begin", args=("A",)); expect("begun", state(), ("A", 0, "true|1"))
    tick(0.2); expect("half way in after 0.2 s", state(), ("A", 50, "true|1"))
    tick(0.3); expect("fully in, clamped", state(), ("A", 100, "true|1"))
    expect("renaming the running pose takes it along", (rename(0, "A neu"), state()[0]), (1, "A neu"))
    mgr.call_method("Test Stop CPose"); expect("stop only turns the blend", state(), ("A neu", 100, "true|-1"))
    tick(0.2); expect("half way out", state(), ("A neu", 50, "true|-1"))
    tick(0.3); expect("out: ended, input given back", state(), ("", 0, "false|0"))
    mgr.call_method("Test Stop CPose"); expect("stop without a pose does nothing", state(), ("", 0, "false|0"))
    mgr.call_method("Test CPose Begin", args=("A neu",)); tick(0.4); mgr.call_method("Test Abort CPose"); expect("abort ends at once", state(), ("", 0, "false|0"))
    mgr.call_method("Test CPose Begin", args=("A neu",)); tick(0.4); mgr.call_method("Test Delete CPose", args=(0,)); expect("deleting the running pose ends it", state(), ("", 0, "false|0"))
    store("B", 30.0); mgr.call_method("Test CPose Fill", args=(0,)); expect("a pose brings its bones' rotations", (tmp_i(), mgr.get_editor_property("TmpStr2")), (3, "4"))
    mgr.call_method("Test CPose Reset")

    # the Poses tab: the sidebar entry "Custom" (its counts), no chip of their own, "Hidden" for a hidden one, a tile's name -> its pose
    mgr.call_method("Test CPose Reset")
    def groups():
        mgr.call_method("Test CPose Groups"); return mgr.get_editor_property("TmpStr2").split("|")[:-1]
    def counts():
        mgr.call_method("Test CPose Counts"); return tmp_i(), mgr.get_editor_property("TmpIdx")
    def tile(name):
        mgr.call_method("Test CPose Tile Index", args=(name,)); return tmp_i()
    g0 = groups(); expect("no custom pose: no chip, entry counts 0", ("AltUI_Custom" in g0, counts()), (False, (0, 0)))
    store("Tab A"); store("Tab B"); g1 = groups()
    expect("two poses: still no chip, the sidebar entry counts 2", (g1, counts()), (g0, (2, 2)))
    expect("a tile's name finds its pose", (tile("cpose:Tab B"), tile("CPOSE:tab a"), tile("cpose:Nope"), tile("Dance_1")), (1, 0, -1, -1))
    mgr.call_method("Test CPose Toggle", args=("cpose:Tab A", True)); g2 = groups()
    expect("one hidden: chip Hidden is there, the entry shows 1 of 2", ("AltUI_Custom" in g2, g2[-1], counts()), (False, "Hidden", (2, 1)))
    mgr.call_method("Test CPose Toggle", args=("cpose:Tab B", True)); g3 = groups()
    expect("all hidden", (g3[-1], counts()), ("Hidden", (2, 0)))
    mgr.call_method("Test CPose Toggle", args=("cpose:Tab A", True)); mgr.call_method("Test CPose Toggle", args=("cpose:Tab B", True))
    expect("shown again", (marks("Tab A"), marks("Tab B"), groups()), (0, 0, g1))
    mgr.call_method("Test CPose Toggle", args=("cpose:Tab A", False)); expect("favourite on", marks("Tab A"), 1)
    mgr.call_method("Test CPose Toggle", args=("cpose:Tab A", False)); expect("favourite off", marks("Tab A"), 0)
    mgr.call_method("Test CPose Reset")

    # sharing: a pose as JSON and back - rotators as [pitch, yaw, roll] at two decimals, the same pose is not doubled, another one
    # under a taken name gets a number, a pose whose bones and rotations do not match is left out
    mgr.call_method("Test CPose Reset")
    def export(i):
        mgr.call_method("Test CPose Share Export", args=(i,)); return str(mgr.get_editor_property("TmpStr"))
    def imp(text):
        mgr.call_method("Test CPose Share Import", args=(text,)); return tmp_i()
    store("Teil", 12.3456); text = export(0); doc = json.loads(text); e = doc["entries"][0]
    expect("document head", (doc["altui"], doc["version"], len(doc["entries"])), (sf.FORMAT, sf.VERSION, 1))
    expect("entry", (e["kind"], e["name"], e["refs"], sorted(e["data"])), ("pose", "Teil", [], sorted(f for f, _ in sf.JPOSE_SCHEMA)))
    expect("bones and rotations", (e["data"]["Bones"], e["data"]["Rot"]), (["pelvis", "spine_01", "head"], [[1.0, 12.35, 0.0], [2.0, 0.0, 0.0], [4.0, 0.0, 0.0]]))
    expect("pelvis and gaze", (e["data"]["RootRot"], e["data"]["RootHeight"], e["data"]["HasGaze"]), ([0.0, 0.0, 0.0], 90.0, False))
    expect("the same pose is here already: nothing left to import", (imp(text), dump()[0]), (0, 1))
    mgr.call_method("Test Delete CPose", args=(0,)); expect("imported into an empty list", (imp(text), dump(0)), (1, (1, "Teil", "pelvis:1|spine_01:2|head:4|")))
    expect("what came in exports the same text", export(0), text)
    expect("imported again: still one", (imp(text), dump()[0]), (0, 1))
    store("Teil", 50.0); expect("another pose under the name: the imported one gets a number", (imp(text), dump(1)[:2]), (1, (2, "Teil 2")))
    bad = json.loads(text); bad["entries"][0]["name"] = "Kaputt"; bad["entries"][0]["data"]["Rot"] = bad["entries"][0]["data"]["Rot"][:2]
    imp(json.dumps(bad, separators=(",", ":"))); expect("bones and rotations do not match: left out", dump()[0], 2)
    two = {"altui": sf.FORMAT, "version": sf.VERSION, "mods": {}, "entries": [dict(e, name="Neu"), dict(e, name="Neu")]}
    two["entries"][1] = json.loads(json.dumps(two["entries"][1])); two["entries"][1]["data"]["RootHeight"] = 50.0
    imp(json.dumps(two, separators=(",", ":"))); expect("two of one name in a text: both, the second numbered", (dump(2)[:2], dump(3)[:2]), ((4, "Neu"), (4, "Neu 2")))
    mgr.call_method("Test CPose Reset")

    # CPose Check: the same cases as tests/unit/test_animpose.py (animpose.validate): (frames, rate, bones, rotations, pelvis rotations) -> code
    def chk(frames, rate, nb, nrot, nroot=0, nht=0, nsh=0, kind="", nprot=0, name="x"):
        mgr.call_method("Test CPose Check", args=(frames, rate, nb, nrot, nroot, nht, nsh, kind, nprot, name)); return tmp_i()
    expect("check: 3 frames x 2 bones fits", chk(3, 30.0, 2, 6), 0)
    expect("check: one rotation short", chk(3, 30.0, 2, 5), 1)
    expect("check: a still pose needs no rate", chk(1, 0.0, 1, 1), 0)
    expect("check: Frames 0 is a still pose (old save)", chk(0, 0.0, 2, 2), 0)
    expect("check: animated without a rate", chk(2, 0.0, 1, 2), 2)
    n = int(30.0 * 60) + 1
    expect("check: exactly the longest", chk(n, 30.0, 1, n), 0); expect("check: one frame too long", chk(n + 1, 30.0, 1, n + 1), 3)
    expect("check: pelvis track of the wrong length", chk(3, 30.0, 1, 3, 2), 4); expect("check: pelvis track of the right length", chk(3, 30.0, 1, 3, 3), 0)
    expect("check: pelvis track left out", chk(3, 30.0, 1, 3, 0), 0)
    expect("check: heights track wrong", chk(3, 30.0, 1, 3, 0, 2), 4); expect("check: shift track wrong", chk(3, 30.0, 1, 3, 0, 0, 5), 4)
    expect("check: heights and shift right", chk(3, 30.0, 1, 3, 3, 3, 3), 0)
    expect("check: empty name", chk(1, 0.0, 1, 1, name="  "), 5)
    expect("check: partner rotations do not fit", chk(3, 30.0, 2, 6, 0, 0, 0, "Z", 5), 1); expect("check: partner rotations fit", chk(3, 30.0, 2, 6, 0, 0, 0, "Z", 6), 0)
    expect("check: no partner kind, no partner check", chk(3, 30.0, 2, 6, 0, 0, 0, "", 5), 0)
    # an animated pose is stored unfiltered: all frames and bones stay, and it passes the check
    mgr.call_method("Test CPose Reset"); mgr.call_method("Test Store Animated CPose", args=("Anim", 3, 2, 6)); mgr.call_method("Test CPose Reload")
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("animated pose kept whole: check 0, Frames 3", (tmp_i(), mgr.get_editor_property("TmpStr")), (0, "3"))
    mgr.call_method("Test CPose Reset")
    # an old pose (stored without the new fields, read back from the slot) has Frames 0 and passes
    mgr.call_method("Test CPose Reset"); store("Alt"); mgr.call_method("Test CPose Reload")
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("an old pose: still, valid", (tmp_i(), mgr.get_editor_property("TmpStr")), (0, "0"))
    mgr.call_method("Test CPose Reset")

    # taking a saved ragdoll pose over: only one of the Jodi type; afterwards the two lists are apart
    mgr.call_method("Test CPose Reset")
    def rag_poses(i=0):
        mgr.call_method("Test Rag Poses", args=(i,)); return tmp_i()
    n0 = rag_poses()
    mgr.call_method("Test Store Rag Pose", args=("EdTest Sitzen", "Jodi")); mgr.call_method("Test Store Rag Pose", args=("EdTest Brute", "Brute"))
    mgr.call_method("Test Take Rag Pose", args=(n0 + 1,)); expect("a zombie's pose is not taken", dump()[0], 0)
    mgr.call_method("Test Take Rag Pose", args=(n0 + 7,)); expect("no such pose: nothing", dump()[0], 0)
    mgr.call_method("Test Take Rag Pose", args=(n0,)); expect("a Jodi copy's pose is taken under its name", dump(0)[:2], (1, "EdTest Sitzen"))
    mgr.call_method("Test Take Rag Pose", args=(n0,)); expect("taken again: replaced, not doubled", dump(0)[:2], (1, "EdTest Sitzen"))
    mgr.call_method("Test Delete Rag Pose", args=(n0 + 1,)); mgr.call_method("Test Delete Rag Pose", args=(n0,))
    expect("ragdoll poses as before", rag_poses(), n0); expect("the custom pose stays without its source", dump(0)[:2], (1, "EdTest Sitzen"))
    mgr.call_method("Test CPose Reset")


run(main)
