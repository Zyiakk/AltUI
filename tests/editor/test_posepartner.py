"""Pose partner (BP_AltUIPosePartner): the class of a kind with its fallback (the regular zombie, then none), the recording's meshes
on a body (body mesh, clothes following it), the partner AnimBP, the props at their bone through the manager's Attach Pose Props,
and harmless (no damage, no collision). Setup itself spawns the lending zombie and waits on a timer - spawning crashes the
commandlet, so that path is for the game; here the steps after it run on a body made in the editor world's level.

Task 12 (play): a pose with a partner track of 2 frames loaded as Start Custom Pose loads it; after a tick of t the partner's values are
the blended ones (bone from its column, place behind Jodi's start frame, pelvis); the menu switch off -> no partner wanted; the
placement convention both ways; a partner (an actor made here) is neither counted nor touched by the Enemies tab, and the end of
the pose destroys it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *

PARTNER = "/Game/Mod/AltUI/BP_AltUIPosePartner.BP_AltUIPosePartner_C"
ABP = "ABP_AltUIPosePartner_Zombie_C"
CUBE = "/Engine/EngineMeshes/SkeletalCube.SkeletalCube"
FEMALE = "/Game/Project/Character/Jodi/Body/Female.Female"
NOMESH = "/Game/Mod/AltUI/NoSuchMesh"   # a prop mesh that does not load (an empty string would trip Attach Pose Props' path check: "." is no valid path)


def main():
    pt = cdo(PARTNER); mgr = cdo("/Game/Mod/AltUI/BP_AltUIManager.BP_AltUIManager_C")
    expect("a child of BP_AltUIRagdoll (Copy From inherited)", pt.get_editor_property("LockedJoints") is not None, True)   # a ragdoll variable

    def cls(kind):
        pt.call_method("Test Partner Class", args=(kind,)); return str(pt.get_editor_property("TmpStr"))
    fb = str(pt.get_editor_property("FallbackKind"))
    expect("fallback: the regular zombie", fb, "/Game/Project/Zombie/Zombie_01.Zombie_01_C")
    expect("class of a kind that loads", cls("/Game/Project/Zombie/Maniac.Maniac_C"), "Maniac_C")
    expect("a variant class too", cls("/Game/Project/Zombie/Zombie_01_Red.Zombie_01_Red_C"), "Zombie_01_Red_C")
    expect("a missing kind -> the regular zombie", cls("/Game/Project/Zombie/NoSuchKind.NoSuchKind_C"), "Zombie_01_C")
    expect("no kind -> the regular zombie", cls(""), "Zombie_01_C")
    expect("not a character -> the regular zombie", cls("/Game/Mod/AltUI/BP_AltUIRagdoll.BP_AltUIRagdoll_C"), "Zombie_01_C")
    pt.set_editor_property("FallbackKind", "/Game/Project/Zombie/NoSuchFallback.NoSuchFallback_C")
    expect("the regular zombie missing too -> no class", cls("/Game/Project/Zombie/NoSuchKind.NoSuchKind_C"), "")   # GetClassDisplayName(None) is empty
    pt.set_editor_property("FallbackKind", fb)

    # harmless: no damage, the actor without collision
    pt.set_editor_property("can_be_damaged", True); pt.call_method("Test Partner Harmless")
    expect("no damage", pt.get_editor_property("can_be_damaged"), False)
    expect("no collision", pt.get_actor_enable_collision(), False)

    # the steps after the copy on a body made in the level (AddComponentByClass needs a world; spawning crashes the commandlet)
    world = unreal.EditorLevelLibrary.get_editor_world()
    level = unreal.load_object(None, world.get_path_name() + ":PersistentLevel")
    actor = unreal.new_object(unreal.SkeletalMeshActor, outer=level); body = actor.skeletal_mesh_component
    body.set_editor_property("skeletal_mesh", unreal.load_asset(FEMALE))
    body.set_material(0, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    pt.call_method("Test Partner Set Manager", args=(mgr,))
    skms = lambda: list(actor.get_components_by_class(unreal.SkeletalMeshComponent))

    pt.call_method("Test Partner Dress", args=(body, [CUBE, "/Game/Mod/AltUI/NoSuchCloth.NoSuchCloth"], "/Engine/BasicShapes/Cube", "/Game/Mod/AltUI/NoSuchMesh", "head"))
    expect("body mesh: meshes[0] when it loads", body.get_editor_property("skeletal_mesh").get_name(), "SkeletalCube")
    expect("body: the copied material overrides cleared", [m for m in body.get_editor_property("override_materials") if m], [])
    expect("no clothes loads: nothing added or removed", len(skms()), 1)
    ac = body.get_editor_property("anim_class")
    expect("the partner AnimBP of the skeleton list", ac.get_name() if ac else None, ABP)
    comps = list(pt.get_editor_property("PropComps"))
    expect("props: through Attach Pose Props, the missing mesh skipped", (pt.get_editor_property("TmpI"), len(comps)), (1, 1))
    if comps:
        c = comps[0]
        expect("props: at the bone of the body", (str(c.get_attach_socket_name()), c.get_attach_parent() == body, c.get_editor_property("static_mesh").get_name()), ("head", True, "Cube"))
        loc = c.get_editor_property("relative_location")
        expect("props: relative place as recorded", (round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)), (10.0, 20.0, 30.0))
        expect("props: no collision", c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION, True)

    pt.call_method("Test Partner Dress", args=(body, ["/Game/Mod/AltUI/NoSuchBody.NoSuchBody", FEMALE], "/Engine/BasicShapes/Sphere.Sphere", NOMESH, "head"))
    expect("body mesh missing: the copied one stays", body.get_editor_property("skeletal_mesh").get_name(), "SkeletalCube")
    cl = [k for k in skms() if k != body]
    expect("a clothes mesh that loads: a component of its own", [k.get_editor_property("skeletal_mesh").get_name() for k in cl], ["Female"])
    if cl:
        expect("clothes follow the body (master pose, attached, no collision)", (cl[0].get_editor_property("master_pose_component") == body, cl[0].get_attach_parent() == body,
                                                                                 cl[0].get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION), (True, True, True))
    expect("props: the earlier ones removed, the new one on", ([c.get_editor_property("static_mesh").get_name() for c in pt.get_editor_property("PropComps")],
                                                               len(actor.get_components_by_class(unreal.StaticMeshComponent))), (["Sphere"], 1))

    # two more earlier clothes components: one Dress call removes all of them (the loop must not skip every second one)
    for i in range(2):
        extra = unreal.new_object(unreal.SkeletalMeshComponent, outer=actor); extra.set_editor_property("skeletal_mesh", unreal.load_asset(CUBE))
        extra.attach_to_component(body, "None", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, False)
    expect("three earlier clothes components before", len([k for k in skms() if k != body]), 3)
    pt.call_method("Test Partner Dress", args=(body, ["", CUBE], NOMESH, NOMESH, "head"))
    expect("new clothes replace all the earlier ones (3 -> 1)", [k.get_editor_property("skeletal_mesh").get_name() for k in skms() if k != body], ["SkeletalCube"])
    pt.call_method("Test Partner Remove Props")
    expect("props removed", (len(list(pt.get_editor_property("PropComps"))), len(actor.get_components_by_class(unreal.StaticMeshComponent))), (0, 0))
    pt.call_method("Test Partner Set Manager", args=(None,))

def play():
    mgr = cdo("/Game/Mod/AltUI/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test CPose Reset")   # a test slot of its own, an empty list
    mgr.call_method("Test Store Partner CPose", args=("Duo", "/Game/Project/Zombie/Maniac.Maniac_C"))
    mgr.call_method("Test CPose Partner Load", args=("Duo",))
    expect("a pose with a partner wants it (on by default)", mgr.get_editor_property("TmpI"), 1)
    names = [str(n) for n in mgr.get_editor_property("CPosePNames")]
    expect("the columns follow the partner bones of the skeleton (pelvis first)", (len(names) > 50, names[:1]), (True, ["pelvis"]))
    mgr.call_method("Test CPose Partner Start T", args=(1000.0, 90.0))   # Jodi's start frame: (1000, 0, 0), yaw 90
    mgr.call_method("Test CPose Begin", args=("Duo",)); mgr.call_method("Test CPose Tick", args=(0.5,))   # 1 frame/s: half way from frame 0 to 1
    mgr.call_method("Test CPose Partner Now", args=("spine_01",))
    expect("bone from its column (recorded as SPINE_01), blended", round(mgr.get_editor_property("TmpFloat"), 2), 10.0)
    expect("place behind Jodi's start frame, Offset blended; pelvis yaw and height blended", str(mgr.get_editor_property("TmpStr")), "1000|50|135|20|60")
    mgr.call_method("Test CPose Partner Now", args=("neck_01",))
    expect("a partner bone the recording lacks has no column", round(mgr.get_editor_property("TmpFloat")), -999)
    mgr.call_method("Test CPose Partner Now", args=("ik_hand_l",))
    expect("a bone outside the partner list neither", round(mgr.get_editor_property("TmpFloat")), -999)

    # the menu switch (has + 2 x on, after the toggle), and the start's check
    mgr.call_method("Test CPose Partner Toggle", args=("Duo",))
    expect("menu: the pose has a partner, now off", mgr.get_editor_property("TmpI"), 1)
    mgr.call_method("Test CPose Partner Wanted", args=("Duo",))
    expect("partner off -> no spawn", mgr.get_editor_property("TmpI"), 0)
    mgr.call_method("Test CPose Partner Toggle", args=("Duo",))
    expect("menu: on again", mgr.get_editor_property("TmpI"), 3)
    mgr.call_method("Test CPose Partner Wanted", args=("Duo",))
    expect("partner on -> wanted", mgr.get_editor_property("TmpI"), 1)

    # the placement convention: recorder (MakeRelativeTransform against Jodi's start frame) and playback (ComposeTransforms) undo each other
    mgr.call_method("Test CPose Partner Round Trip", args=(30.0, -20.0, 70.0, 1000.0, 90.0))
    expect("Offset composed back gives the recorded frame", str(mgr.get_editor_property("TmpStr")), "30|-20|70")
    # Jodi's anchor is her pelvis, not her mesh: recorded with the pelvis at (505, 203), played with it at (996, 7) (another pelvis-to-mesh
    # offset); a zombie frame at (560, 230) yaw 30 (Jodi yaw 90) -> the partner again 55 | 27 from her pelvis, on her floor, yaw 30
    mgr.call_method("Test CPose Partner Anchor Trip", args=(505.0, 203.0, 996.0, 7.0, 12.0, 90.0, 560.0, 230.0, 30.0))
    expect("partner relative to Jodi's pelvis as recorded, whatever the pelvis-to-mesh offset", str(mgr.get_editor_property("TmpStr")), "55|27|0|30")

    # a partner (made here: spawning crashes the commandlet) is no enemy and no ragdoll; the end of the pose destroys it
    world = unreal.EditorLevelLibrary.get_editor_world()
    level = unreal.load_object(None, world.get_path_name() + ":PersistentLevel")
    actor = unreal.new_object(unreal.load_class(None, PARTNER), outer=level)
    mgr.call_method("Test CPose Partner Set", args=(actor,))
    mgr.call_method("Test CPose Partner Not Enemy")
    expect("not counted in the Enemies tab", mgr.get_editor_property("TmpI"), 0)
    expect("Kill all / Remove all leave it", (mgr.get_editor_property("CPosePartner") == actor, unreal.SystemLibrary.is_valid(actor)), (True, True))
    expect("in no list of the Enemies / Ragdolls tabs", [actor in list(mgr.get_editor_property(v)) for v in ("EnemyActors", "EnemyBodies", "Ragdolls")], [False, False, False])
    mgr.call_method("Test Abort CPose")
    expect("the end of the pose: no partner", (mgr.get_editor_property("CPosePartner"), mgr.get_editor_property("CPosePReady")), (None, False))
    expect("the end of the pose: the actor destroyed", unreal.SystemLibrary.is_valid(actor), False)
    mgr.call_method("Test CPose Reset")


run(main)
run(play)
