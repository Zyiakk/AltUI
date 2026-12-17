"""Animated custom poses (playback without a Jodi): where a moment lies in the recording, the shortest-path blend of the head's yaw,
looping and stopping on the last frame, the column found whatever the case, the tick moving the time in test mode and the end letting
the recording go. Expected values come from assets/gen/animpose.py with the same inputs. Uses the slot AltUI_Poses_EdTest."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import unreal
from edtest_lib import *
import animpose
import pose_bones as pb

EPS = 0.01


def main():
    mgr = cdo("/Game/Mod/AltUI/BP_AltUIManager.BP_AltUIManager_C")
    def g(p): return mgr.get_editor_property(p)
    def store(name, frames, rate, loop): mgr.call_method("Test Store Anim CPose", args=(name, frames, rate, loop))
    def frame(t):
        mgr.call_method("Test CPose Frame", args=(t,)); return g("TmpI"), g("TmpIdx"), g("TmpFloat")
    def head(t):
        mgr.call_method("Test CPose Sample Head", args=(t,)); return g("TmpFloat")
    def now():
        mgr.call_method("Test CPose Anim Now"); return g("TmpI"), g("TmpIdx"), g("TmpFloat"), str(g("TmpStr"))
    def rots(frames): return [r for f in range(frames) for r in ((0.0, 0.0, 0.0), (0.0, 10.0 * f, 0.0))]
    def same_frame(name, got, want):
        ok = got[0] == want[0] and got[1] == want[1] and abs(got[2] - want[2]) < EPS
        return report(name, ok, "" if ok else "got %r expected %r" % (got, want))
    def same_yaw(name, got, frames, rate, loop, t):
        i, j, a = animpose.frame_pos(t, frames, rate, loop); want = animpose.sample(rots(frames), 2, 1, i, j, a)[1]
        ok = abs(got - want) < EPS
        return report(name, ok, "" if ok else "got %r expected %r" % (got, want))

    F, R = 4, 30.0
    mgr.call_method("Test CPose Reset")
    store("Anim", F, R, True)
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("stored animated pose passes the check", (g("TmpI"), g("TmpStr")), (0, str(F)))
    expect("loaded: frames, a column per pose bone, time 0", now(), (0, 0, 0.0, "%d|%d|0" % (F, len(pb.BONE_NAMES) - 1)))
    for label, t in (("t=0", 0.0), ("t=1.5/rate", 1.5 / R), ("loop t=(F-0.5)/rate", (F - 0.5) / R), ("loop t past the end", (F + 1.25) / R)):
        same_frame("loop %s: frame position" % label, frame(t), animpose.frame_pos(t, F, R, True))
        same_yaw("loop %s: head yaw" % label, head(t), F, R, True, t)
    expect("t=0: frame 0, yaw 0", (frame(0.0)[0], round(head(0.0), 2)), (0, 0.0))
    expect("t=1.5/rate: between 1 and 2, yaw 15", (frame(1.5 / R)[:2], round(head(1.5 / R), 2)), ((1, 2), 15.0))
    expect("loop: between the last and the first frame, the short way (yaw 15)", (frame((F - 0.5) / R)[:2], round(head((F - 0.5) / R), 2)), ((F - 1, 0), 15.0))
    expect("the bone HEAD (capitals) found for the head", head(1.0 / R) != -999.0, True)
    def col(bone):
        mgr.call_method("Test CPose Col", args=(pb.BONE_NAMES.index(bone) - 1,)); return g("TmpI")
    expect("columns as animpose.columns: HEAD -> 1, spine_01 (not recorded) -> -1",
           (col("head"), col("spine_01")), tuple(animpose.columns(["head", "spine_01"], ["pelvis", "HEAD"])))

    # the tick in test mode: the time moves in game time, the frame position follows, nothing is written (no Jodi); the end lets go
    mgr.call_method("Test CPose Begin", args=("Anim",)); mgr.call_method("Test CPose Tick", args=(1.5 / R,))
    n = now(); same_frame("tick: frame position of the time played", n[:3], animpose.frame_pos(1.5 / R, F, R, True))
    expect("tick: time moved by dt", n[3], "%d|%d|%d" % (F, len(pb.BONE_NAMES) - 1, round(1.5 / R * 1000)))
    mgr.call_method("Test CPose Tick", args=(1.0 / R,)); same_frame("second tick adds up", now()[:3], animpose.frame_pos(2.5 / R, F, R, True))
    mgr.call_method("Test Abort CPose"); expect("ended: the recording let go", now()[3].split("|")[:2], ["0", "0"])

    # without a loop it stays on the last frame
    mgr.call_method("Test CPose Reset")
    store("Once", F, R, False)
    for label, t in (("t=1.5/rate", 1.5 / R), ("t=(F-0.5)/rate", (F - 0.5) / R), ("t large", 100.0)):
        same_frame("no loop %s: frame position" % label, frame(t), animpose.frame_pos(t, F, R, False))
        same_yaw("no loop %s: head yaw" % label, head(t), F, R, False, t)
    expect("no loop, t large: the last frame, yaw 30", (frame(100.0), round(head(100.0), 2)), ((F - 1, F - 1, 0.0), 30.0))
    mgr.call_method("Test CPose Reset")

    # props on a body: a cube at a bone (relative place as asked), a path that is not there is skipped; removed again.
    # The body is a SkeletalMeshActor made inside the editor world's level (AddComponentByClass needs a world; spawning crashes the commandlet).
    world = unreal.EditorLevelLibrary.get_editor_world()
    level = unreal.load_object(None, world.get_path_name() + ":PersistentLevel")
    body = unreal.new_object(unreal.SkeletalMeshActor, outer=level); skm = body.skeletal_mesh_component
    skm.set_editor_property("skeletal_mesh", unreal.load_asset("/Game/Project/Character/Jodi/Body/Female"))
    mgr.call_method("Test Attach Props", args=(skm, "/Engine/BasicShapes/Cube", "/Game/Mod/AltUI/NoSuchMesh", "head"))
    comps = list(mgr.get_editor_property("CPosePropComps"))
    expect("props: the missing mesh is skipped, one component made", (g("TmpI"), len(comps)), (1, 1))
    if comps:
        c = comps[0]
        expect("props: a static mesh component attached to the body's mesh at the bone", (isinstance(c, unreal.StaticMeshComponent), str(c.get_attach_socket_name()), c.get_attach_parent() == skm), (True, "head", True))
        loc = c.get_editor_property("relative_location")
        expect("props: relative place as asked", (round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)), (10.0, 20.0, 30.0))
        expect("props: the mesh and no collision", (c.get_editor_property("static_mesh").get_name(), c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION), ("Cube", True))
    mgr.call_method("Test Remove Props")
    mgr.call_method("Test Attach Props", args=(skm, "/Engine/BasicShapes/Cube.Cube", "/Engine/BasicShapes/Sphere.Sphere", "head"))   # full object paths too
    expect("props: full object paths work as well", (g("TmpI"), sorted(c.get_editor_property("static_mesh").get_name() for c in mgr.get_editor_property("CPosePropComps"))), (2, ["Cube", "Sphere"]))
    expect("props: made Movable", [c.get_editor_property("mobility") == unreal.ComponentMobility.MOVABLE for c in mgr.get_editor_property("CPosePropComps")], [True, True])
    mgr.call_method("Test Remove Props")
    expect("props: removed, none left in the manager's list", len(list(mgr.get_editor_property("CPosePropComps"))), 0)
    expect("props: no static mesh component left on the body", len(body.get_components_by_class(unreal.StaticMeshComponent)), 0)
    mgr.call_method("Test CPose Reset")

    # BPI_AltUIPoses (Save Pose / Play Pose / Pose Version through the interface functions)
    def save(name, frames, rate, nbones, nrot, replace):
        mgr.call_method("Test Iface Save Pose", args=(name, frames, rate, nbones, nrot, replace)); return str(g("TmpStr")), g("TmpI")
    def count():
        mgr.call_method("Test CPose Dump", args=(0,)); return g("TmpI")
    mgr.call_method("Test CPose Reset")
    expect("iface: a new pose -> Result 0", save("Grab", 1, 30.0, 2, 2, False), ("Grab", 0))
    expect("iface: the same name without Replace -> Name 2, Result 0", save("Grab", 1, 30.0, 2, 2, False), ("Grab 2", 0))
    expect("iface: two poses in the list", count(), 2)
    expect("iface: the same name with Replace -> Result 1, same name", save("grab", 1, 30.0, 2, 2, True), ("grab", 1))
    expect("iface: Replace took the place of the first one", count(), 2)
    expect("iface: Replace on a free name -> a new pose, Result 0", save("Other", 3, 30.0, 2, 6, True), ("Other", 0))
    expect("iface: three poses now", count(), 3)
    expect("iface: lengths that do not fit -> Result 2, list unchanged", (save("Bad", 3, 30.0, 2, 5, False), count()), (("", 2), 3))
    expect("iface: Frames > 1 with Rate 0 -> Result 2, list unchanged", (save("Bad", 3, 0.0, 2, 6, False), count()), (("", 2), 3))
    expect("iface: too long (61 s) -> Result 2, list unchanged", (save("Bad", 1831, 30.0, 1, 1831, False), count()), (("", 2), 3))
    expect("iface: empty name -> Result 2, list unchanged", (save("  ", 1, 30.0, 2, 2, False), count()), (("", 2), 3))
    mgr.call_method("Test Iface Play Pose", args=("NoSuchPose",)); expect("iface: Play Pose of an unknown name -> Ok false", g("TmpI"), 0)
    mgr.call_method("Test Iface Version"); expect("iface: Pose Version is 1", g("TmpI"), 1)
    mgr.call_method("Test CPose Reset")

    # sharing (kind "pose" with the animated fields): a text with an animated pose (2 bones, 30 frames, props, tracks, a partner) comes in,
    # goes out with the same values (0.01), comes in again into an empty list the same; the same text again is dropped; a pose CPose Check
    # rejects is left out and counted; a text from AltUI 3.2 (no new fields) is a still pose
    import json, time
    import share_format as sf
    def doc(*entries): return sf.encode({"altui": sf.FORMAT, "version": sf.VERSION, "mods": {}, "entries": [{"kind": "pose", "name": n, "data": d, "refs": []} for n, d in entries]})
    def imp(text):
        mgr.call_method("Test CPose Share Import", args=(text,)); return g("TmpI"), g("TmpIdx")
    def export(i):
        mgr.call_method("Test CPose Share Export", args=(i,)); return json.loads(str(g("TmpStr")))["entries"][0]["data"]
    def close(a, b):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):   # 360 apart is the same angle: a transform keeps
            return min(abs(a - b), abs(abs(a - b) - 360.0)) <= 0.01 + 1e-6                          # its rotation as a quaternion (yaw 180 comes back as -180)
        if isinstance(a, dict): return isinstance(b, dict) and sorted(a) == sorted(b) and all(close(a[k], b[k]) for k in a)
        if isinstance(a, (list, tuple)): return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
        return a == b
    def same(label, got, want):
        ok = close(got, want); bad = [k for k in want if not close(got.get(k), want[k])] if isinstance(want, dict) else []
        sub = {k: [(j, got[k].get(j), want[k][j]) for j in want[k] if not close(got[k].get(j), want[k][j])] for k in bad if isinstance(want[k], dict) and isinstance(got.get(k), dict)}
        return report(label, ok, "" if ok else ("fields differ: %s %s" % (bad, sub))[:600])
    F = 30
    anim = {"Bones": ["pelvis", "head"], "Rot": [[1.25 * f, -2.5, 33.33] if b == 0 else [0.0, 0.5 * f, -12.75] for f in range(F) for b in range(2)],
            "RootRot": [0.0, 0.0, 0.0], "RootHeight": 90.0, "GazeSide": 0.25, "GazeUp": -0.5, "HasGaze": True, "Frames": F, "Rate": 30.0, "Loop": True,
            "RootRots": [[0.5 * f, 0.0, 1.0] for f in range(F)], "RootHeights": [90.0 + 0.1 * f for f in range(F)], "RootShift": [[0.0, 2.5 * f, 0.01] for f in range(F)],
            "Props": [("/Engine/BasicShapes/Cube.Cube", "hand_r", [1.5, -2.0, 3.25, 0.0, 90.0, 12.5, 0.5, 0.5, 0.25])],
            "Partner": {"Kind": "Zombie_01", "Meshes": ["/Game/Z/SK_Zombie.SK_Zombie"], "Props": [("/Engine/BasicShapes/Sphere.Sphere", "head", [0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0])],
                        "Bones": ["pelvis", "spine_01"], "Rot": [[float(f), 0.0, 0.0] for f in range(F) for _ in range(2)], "RootRots": [[0.0, 180.0, 0.0]] * F,
                        "RootHeights": [80.0] * F, "Offset": [[100.0, 0.0, 0.0, 0.0, 180.0, 0.0, 1.0, 1.0, 1.0]] * F}}
    want = sf.read_schema(sf.JPOSE_SCHEMA, json.loads(sf.encode(sf.write_schema(sf.JPOSE_SCHEMA, anim))))
    text = doc(("Tanz", sf.write_schema(sf.JPOSE_SCHEMA, anim)))
    expect("share: the pose's rotation list is long enough to come as one bulk token", len(text.split('"Rot"')[1].split('"')[0]) > sf.BULK_MIN, True)
    mgr.call_method("Test CPose Reset")
    expect("share: an animated pose comes in (none left out)", imp(text), (1, 0))
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("share: stored, passes the check, 30 frames", (g("TmpI"), str(g("TmpStr"))), (0, str(F)))
    out = export(0); same("share: exported with the same values (0.01)", sf.read_schema(sf.JPOSE_SCHEMA, out), want)
    expect("share: Frames written as a whole number", out["Frames"], F)
    mgr.call_method("Test Delete CPose", args=(0,)); expect("share: the list is empty", count(), 0)
    text2 = doc(("Tanz", out)); expect("share: its export comes into the empty list", imp(text2), (1, 0))
    same("share: and goes out the same again", sf.read_schema(sf.JPOSE_SCHEMA, export(0)), want)
    expect("share: the same text again is dropped (nothing left to import)", (imp(text2)[0], count()), (0, 1))
    for label, change in (("one rotation", lambda d: d["Rot"].__setitem__(37, [9.0, 9.0, 9.0])), ("one pelvis height", lambda d: d["RootHeights"].__setitem__(29, 1.0)),
                          ("one partner offset", lambda d: d["Partner"]["Offset"].__setitem__(3, [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0])), ("a prop's bone", lambda d: d["Props"][0].__setitem__(1, "head"))):
        d = json.loads(json.dumps(out)); change(d)
        mgr.call_method("Test CPose Reset"); imp(text2); expect("share: same name, %s different: not dropped" % label, imp(doc(("Tanz", d)))[0], 1)
    mgr.call_method("Test CPose Reset"); imp(text2)
    short = dict(anim, Rot=anim["Rot"][:-1]); expect("share: a pose CPose Check rejects is left out and counted", (imp(doc(("Kurz", sf.write_schema(sf.JPOSE_SCHEMA, short)))), count()), ((1, 1), 1))
    nopart = dict(anim, Partner={}); imp(doc(("Allein", sf.write_schema(sf.JPOSE_SCHEMA, nopart))))
    expect("share: without a partner it writes {}", (count(), export(1)["Partner"]), (2, {}))
    old = {"Bones": ["pelvis", "head"], "Rot": [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]], "RootRot": [0.0, 0.0, 0.0], "RootHeight": 90.0, "GazeSide": 0.0, "GazeUp": 0.0, "HasGaze": False}
    mgr.call_method("Test CPose Reset"); expect("share: a text from AltUI 3.2 comes in", imp(doc(("Alt", old))), (1, 0))
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("share: it is a still pose (Frames 0) and passes the check", (g("TmpI"), str(g("TmpStr"))), (0, "0"))
    o = export(0); expect("share: its new fields are empty", (o["Frames"], o["RootRots"], o["RootHeights"], o["RootShift"], o["Props"], o["Partner"]), (0, [], [], [], [], {}))
    old_bad = dict(old, Rot=old["Rot"][:1]); expect("share: an old text whose bones and rotations do not match is still left out", (imp(doc(("Alt2", old_bad)))[1], count()), (1, 1))

    # measurement: a minute (62 bones x 1800 frames = 111 600 rotators) imported in one call (parse, drop-existing check, import); target < 1 s
    N, FR = len(pb.BONE_NAMES), 1800
    big = dict(anim, Bones=list(pb.BONE_NAMES), Rot=[[round(0.37 * f % 90, 2), round(-0.11 * b * f % 45, 2), 12.34] for f in range(FR) for b in range(N)], Frames=FR,
               RootRots=[[0.5, 0.0, 1.0]] * FR, RootHeights=[90.0] * FR, RootShift=[[0.0, 1.5, 0.0]] * FR, Partner={})
    btext = doc(("Minute", sf.write_schema(sf.JPOSE_SCHEMA, big)))
    mgr.call_method("Test CPose Reset"); t0 = time.perf_counter(); r = imp(btext); dt = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE import of a 60 s pose (%d bones x %d frames, %d chars): %.3f s" % (N, FR, len(btext), dt))
    expect("measure: the minute came in", r, (1, 0))
    mgr.call_method("Test CPose Check Stored", args=(0,)); expect("measure: stored whole, passes the check", (g("TmpI"), str(g("TmpStr"))), (0, str(FR)))
    t0 = time.perf_counter(); bout = export(0); dte = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE export of the 60 s pose: %.3f s" % dte)
    expect("measure: exported whole", (len(bout["Rot"]), close(bout["Rot"][-1], big["Rot"][-1])), (N * FR, True))
    t0 = time.perf_counter(); r = imp(btext); dtd = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE the same 60 s pose again (written on both sides to compare): %.3f s" % dtd)
    expect("measure: the same minute again is dropped (compared element by element, not written)", (r[0], count()), (0, 1))

    # a minute with a full partner (60 bones, 1800 offsets): export and import measured, the same again dropped
    PN = 60
    part = {"Kind": "Zombie_01", "Meshes": ["/Game/Z/SK_Zombie.SK_Zombie"], "Props": [], "Bones": ["p%d" % i for i in range(PN)],
            "Rot": [[round(0.21 * f % 60, 2), round(0.05 * b, 2), -3.5] for f in range(FR) for b in range(PN)], "RootRots": [[0.0, 90.0, 0.0]] * FR,
            "RootHeights": [80.0 + 0.01 * f for f in range(FR)], "Offset": [[100.0 + 0.1 * f, 0.0, 0.0, 0.0, 90.0, 0.0, 1.0, 1.0, 1.0] for f in range(FR)]}
    ptext = doc(("Paar", sf.write_schema(sf.JPOSE_SCHEMA, dict(big, Partner=part))))
    mgr.call_method("Test CPose Reset"); t0 = time.perf_counter(); r = imp(ptext); dtp = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE import of a 60 s pose with a partner (%d + %d bones x %d frames, %d chars): %.3f s" % (N, PN, FR, len(ptext), dtp))
    expect("measure: the minute with a partner came in", r, (1, 0))
    t0 = time.perf_counter(); pout = export(0); dtpe = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE export of the 60 s pose with a partner: %.3f s" % dtpe)
    expect("measure: partner exported whole", (len(pout["Partner"]["Rot"]), len(pout["Partner"]["Offset"]), close(pout["Partner"]["Offset"][-1], part["Offset"][-1])), (PN * FR, FR, True))
    t0 = time.perf_counter(); r = imp(ptext); dtpd = time.perf_counter() - t0
    unreal.log_warning("EDTEST MEASURE the same 60 s pose with a partner again: %.3f s" % dtpd)
    expect("measure: the same minute with a partner again is dropped", (r[0], count()), (0, 1))
    mgr.call_method("Test CPose Reset")


run(main)
