"""Custom poses: a pose a Jodi ragdoll copy was put into by hand, taken over for Jodi herself
(internal design notes).

A list of its own in Saved/SaveGames/AltUI_Poses.sav (SG_Poses.Poses, S_JodiPose) - apart from the ragdoll poses (SG_Ragdolls):
a pose gets here only by "use for Jodi" and lives on its own from then on. Of the bones a ragdoll pose carries only the ones
of pose_bones.POSE_BONES are kept. Names are unique, case does not matter (they end up in FNames: tile "cpose:<name>", which is
also the key in Favorites / HiddenItems)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *
from gen_manager import S_JPOSE, S_POSEPARTNER, S_POSEPROP, SG_POSES, POSE_SLOT, BPI_POSES
import pose_bones as pb
import animpose

KEY_PREFIX = "cpose:"
GROUP = "AltUI_Custom"   # the Poses tab's sidebar entry of the custom poses, under "Posture" (no pose category or chapter row can be this)
S_ROT = "struct:/Script/CoreUObject.Rotator"
E_INSET = "/Script/Engine.InputSettings"; S_ACTMAP = "/Script/Engine.InputActionKeyMapping"; E_ANIMI = "/Script/Engine.AnimInstance"
E_CAPSULE = "/Script/Engine.CapsuleComponent"; S_POSESNAP = "/Script/Engine.PoseSnapshot"
CPOSE_FADE = 0.4   # seconds to blend the pose in and out, as the game's Stop Action Animation blends its montages out
END_ACTIONS = ["Use", "Gamepad_Use", "Jump", "Gamepad_Jump"]   # the game's input actions that end a pose of its own; AltUI has to watch them for a custom pose
# ui-test-232 3.2 (owner, 2026-12-16): drawing the weapon or switching the flashlight on ends a custom pose too. Watched only in the normal
# camera (CamMode 0): F is also the game's screenshot key in photo mode, and the free camera reads the keyboard itself
ARMED_ACTIONS = ["ToggleWeapon", "Flashlight"]
# as the ragdoll's Set Gaze. GazeSide / GazeUp are morph weights (-1..1 of a full morph), not degrees: the ragdoll copy's Gaze From
# Target made them with the angles of the body it carried (Jodi's, BodyGaze*Deg) - on that body the pose's eyes turn exactly as on the
# copy; on another body by the same share of that body's full turn (a pose keeps no degrees: S_JodiPose stays as it is)
GAZE_MORPHS = [("Face_Eye2Right", 1.0, "GazeSide"), ("Face_Eye2Left", -1.0, "GazeSide"), ("Face_Eye2Up", 1.0, "GazeUp"), ("Face_Eye2Down", -1.0, "GazeUp")]
SN = S_JPOSE.rsplit("/", 1)[-1]

# PoseSave: the save object (Load Pose Save); CPoseSlot: its slot (a test uses one of its own);
# CPose: the pose Jodi is in ("" = none), CPoseAlpha 0..1 = ABP_BodyScale.APose, CPoseFade +1 in / -1 out, CPoseHeld = the move input is ignored for it
VARS = [var("PoseSave", "object:" + SG_POSES), var("CPoseSlot", "string", default=POSE_SLOT),
        var("CPose", "string"), var("CPoseAlpha", "float"), var("CPoseFade", "int"),   # CPoseHeld: gen_manager.py (the Foot IK driver reads it)
        var("CPoseAbp", "object:/Script/Engine.AnimInstance"),   # the post-process instance the pose was written into: another one (body change, cutscene re-init) ends it
        var("CPoseTmp", "struct:" + S_JPOSE), var("CPoseImp", "struct:" + S_JPOSE), var("CPoseCmpA", "struct:" + S_JPOSE), var("CPoseCmpB", "struct:" + S_JPOSE), var("CPoseSame", "bool"), var("CPoseCanA", "string"),
        var("CPoseCmpRA", S_ROT, "array"), var("CPoseCmpRB", S_ROT, "array"), var("CPoseCmpFA", "float", "array"), var("CPoseCmpFB", "float", "array"),
        var("CPoseCmpVA", "struct:/Script/CoreUObject.Vector", "array"), var("CPoseCmpVB", "struct:/Script/CoreUObject.Vector", "array"),
        var("CPoseCmpTA", "struct:/Script/CoreUObject.Transform", "array"), var("CPoseCmpTB", "struct:/Script/CoreUObject.Transform", "array"), var("CPoseSnap", "struct:/Script/Engine.PoseSnapshot"), var("CPoseMap", "name", "map", value_type=S_ROT), var("CPoseStart", "int"), var("CPoseTest", "bool"),
        var("CPoseIdx", "int"), var("CPoseOk", "bool"), var("CPoseChk", "int"), var("CPoseHid", "bool"), var("CPoseStr", "string"), var("CPoseName", "string"), var("CPoseBonesTmp", "name", "array"), var("CPoseRotsTmp", S_ROT, "array"), var("CPoseRootTmp", S_ROT, "array"), var("CPoseHtTmp", "float", "array"), var("CPoseShTmp", "struct:/Script/CoreUObject.Vector", "array"), var("CPosePRotTmp", S_ROT, "array")]
# an animated pose (Frames > 1), filled once at its start (CPose Anim Load) so the tick reads single values only: CPoseTime = seconds of
# game time played, CPoseNb = bones of the recording, CPoseRots = its Rot, CPoseRecBones = its Bones, CPoseCols = per BONE_NAMES[1:] entry
# its column in the recording or -1; the pelvis tracks (an empty one as one entry: the still value, no shift); CPoseYawT / CPoseFloorZ /
# CPoseStartPelvis: where CPose Write Pose put the pelvis at the start; CPoseI / CPoseJ / CPoseA: the two frames and the blend of now
VARS += [var("CPoseTime", "float"), var("CPoseRate", "float"), var("CPoseLoop", "bool"), var("CPoseNb", "int"),
         var("CPoseRots", S_ROT, "array"), var("CPoseRecBones", "name", "array"), var("CPoseCols", "int", "array"), var("CPoseColTmp", "int"),
         var("CPoseRootRots", S_ROT, "array"), var("CPoseRootHeights", "float", "array"), var("CPoseRootShift", "struct:/Script/CoreUObject.Vector", "array"),
         var("CPoseYawT", "struct:/Script/CoreUObject.Transform"), var("CPoseFloorZ", "float"), var("CPoseStartPelvis", "struct:/Script/CoreUObject.Vector"),
         var("CPoseI", "int"), var("CPoseJ", "int"), var("CPoseA", "float")]
W_LSLIDER = M + "/W_LinkSlider"; E_MIDYN = "/Script/Engine.MaterialInstanceDynamic"; E_MATINST = "/Script/Engine.MaterialInstance"; E_PRIMC = "/Script/Engine.PrimitiveComponent"
E_STMC = "/Script/Engine.StaticMeshComponent"; E_STMESH = "/Script/Engine.StaticMesh"; E_ACTC = "/Script/Engine.ActorComponent"
# props (S_PoseProp) on a body: CPosePropComps = the ones on Jodi now (CPose Finish removes them), CPosePropTmp = what Attach Pose Props collects
VARS += [var("CPosePropComps", "object:" + E_STMC, "array"), var("CPosePropTmp", "object:" + E_STMC, "array")]
ANIM_ARRAYS = ["CPoseRots", "CPoseRecBones", "CPoseCols", "CPoseRootRots", "CPoseRootHeights", "CPoseRootShift"]   # emptied by CPose Finish


def cp_arr(g, p):
    """PoseSave.Poses as a pin (after Load Pose Save)."""
    g.get(p + "s", "PoseSave"); g.get(p, "Poses", cls=SG_POSES); g.link(p + "s.PoseSave", p + ".self"); return "@%s.Poses" % p


def key_of(g, p, name_pin):
    """The tile / favourites name of a pose: cpose:<name>."""
    g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": KEY_PREFIX, "B": name_pin}); g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def pkey_of(g, p, name_pin):
    """The key of a pose's partner switch: cposep:<name> (list CPosePartnerOff, posepartner.PKEY)."""
    g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": "cposep:", "B": name_pin}); g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def trimmed(g, p, str_pin):
    g.call(p + "a", K_STR, "Trim", inp={"SourceString": str_pin}); g.call(p, K_STR, "TrimTrailing", inp={"SourceString": "@%sa.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def f_load_pose_save():
    """PoseSave from its slot once (a new one when there is none)."""
    g = G(); g.get("gs", "PoseSave"); g.call("v", K_SYS, "IsValid", inp={"Object": "@gs.PoseSave"}); g.branch("bv", "@v.ReturnValue")
    g.get("sl", "CPoseSlot"); g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": "@sl.CPoseSlot", "UserIndex": "0"}); g.branch("be", "@ex.ReturnValue")
    g.get("sl2", "CPoseSlot"); g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": "@sl2.CPoseSlot", "UserIndex": "0"}); g.cast("cl", SG_POSES, "@ld.ReturnValue")
    g.set("s1", "PoseSave", inp={"PoseSave": "@cl.AsSG_Poses"})
    g.get("gs2", "PoseSave"); g.call("v2", K_SYS, "IsValid", inp={"Object": "@gs2.PoseSave"}); g.branch("bv2", "@v2.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_POSES}); g.cast("cc", SG_POSES, "@cr.ReturnValue"); g.set("s2", "PoseSave", inp={"PoseSave": "@cc.AsSG_Poses"})
    g.chain("entry", "bv"); g.chain("bv:else", "ex", "be", "ld", "s1", "bv2"); g.chain("be:else", "cr", "s2"); g.chain("bv2:else", "cr")
    return fn("Load Pose Save", graph=g)


def f_save_pose_save():
    g = G(); g.get("gs", "PoseSave"); g.get("sl", "CPoseSlot"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gs.PoseSave", "SlotName": "@sl.CPoseSlot", "UserIndex": "0"})
    g.chain("entry", "sv"); return fn("Save Pose Save", graph=g)


def f_cpose_index():
    """The place of the custom pose called `name` (case does not matter), -1 if there is none."""
    g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.set("s0", "CPoseIdx", inp={"CPoseIdx": "-1"})
    g.foreach("fe", cp_arr(g, "ga")); g.brk("b", S_JPOSE, "@fe.Array Element")
    g.call("eq", K_STR, "EqualEqual_StriStri", inp={"A": "@b.Name", "B": "@entry.name"}); g.branch("beq", "@eq.ReturnValue"); g.set("si", "CPoseIdx", inp={"CPoseIdx": "@fe.Array Index"})
    g.get("gi", "CPoseIdx"); g.link("gi.CPoseIdx", "return.index")
    g.chain("entry", "ld", "s0", "fe"); g.chain("fe", "beq", "si"); g.chain("fe:Completed", "return")
    return fn("CPose Index", [param("name", "string")], [param("index", "int")], graph=g)


def f_cpose_check():
    """0 = the pose can be played, else the first thing wrong, in the order of animpose.validate: 1 rotations != frames x bones (also the partner's),
    2 rate <= 0 (Frames > 1), 3 too long (Frames > Rate x 60 + 1), 4 a track of the wrong length, 5 empty name. n = max(Frames, 1): old saves have Frames 0 = a still pose."""
    g = G(); g.brk("b", S_JPOSE, "@entry.pose"); g.brk("pt", S_POSEPARTNER, "@b.Partner"); g.call("n", K_MATH, "Max", inp={"A": "@b.Frames", "B": "1"})
    def L(i, arr): g.call(i, K_ARR, "Array_Length", inp={"TargetArray": arr}); return "@%s.ReturnValue" % i
    def mul(i, a): g.call(i, K_MATH, "Multiply_IntInt", inp={"A": "@n.ReturnValue", "B": L(i + "l", a)}); return "@%s.ReturnValue" % i
    def land(i, a, b): g.call(i, K_MATH, "BooleanAND", inp={"A": a, "B": b}); return "@%s.ReturnValue" % i
    def lor(i, a, b): g.call(i, K_MATH, "BooleanOR", inp={"A": a, "B": b}); return "@%s.ReturnValue" % i
    g.set("s0", "CPoseChk", inp={"CPoseChk": "0"})
    g.call("c1", K_MATH, "NotEqual_IntInt", inp={"A": L("c1r", "@b.Rot"), "B": mul("c1m", "@b.Bones")}); g.branch("b1", "@c1.ReturnValue")
    g.call("ke", K_STR, "IsEmpty", inp={"InString": "@pt.Kind"}); g.call("kn", K_MATH, "Not_PreBool", inp={"A": "@ke.ReturnValue"})
    g.call("c1p", K_MATH, "NotEqual_IntInt", inp={"A": L("c1pr", "@pt.Rot"), "B": mul("c1pm", "@pt.Bones")}); g.branch("b1p", land("c1a", "@kn.ReturnValue", "@c1p.ReturnValue"))
    g.call("an", K_MATH, "Greater_IntInt", inp={"A": "@b.Frames", "B": "1"})
    g.call("c2", K_MATH, "LessEqual_FloatFloat", inp={"A": "@b.Rate", "B": "0.0"}); g.branch("b2", land("c2a", "@an.ReturnValue", "@c2.ReturnValue"))
    g.call("mx0", K_MATH, "Multiply_FloatFloat", inp={"A": "@b.Rate", "B": str(animpose.MAX_SECONDS)}); g.call("mx1", K_MATH, "FTrunc", inp={"A": "@mx0.ReturnValue"})
    g.call("mx", K_MATH, "Add_IntInt", inp={"A": "@mx1.ReturnValue", "B": "1"})   # animpose.MAX_FRAMES(rate)
    g.call("c3", K_MATH, "Greater_IntInt", inp={"A": "@b.Frames", "B": "@mx.ReturnValue"}); g.branch("b3", land("c3a", "@an.ReturnValue", "@c3.ReturnValue"))
    bad = []
    for i, tr in enumerate(("RootRots", "RootHeights", "RootShift")):
        g.call("t%dl" % i, K_ARR, "Array_Length", inp={"TargetArray": "@b." + tr}); l = "@t%dl.ReturnValue" % i
        g.call("t%dz" % i, K_MATH, "NotEqual_IntInt", inp={"A": l, "B": "0"}); g.call("t%dn" % i, K_MATH, "NotEqual_IntInt", inp={"A": l, "B": "@n.ReturnValue"})
        bad.append(land("t%d" % i, "@t%dz.ReturnValue" % i, "@t%dn.ReturnValue" % i))
    g.branch("b4", lor("t01", lor("t012", bad[0], bad[1]), bad[2]))
    nm = trimmed(g, "tr", "@b.Name"); g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("b5", "@emp.ReturnValue")
    g.get("gc", "CPoseChk"); g.link("gc.CPoseChk", "return.code")
    prev = "s0"; g.chain("entry", "s0")
    for k, b in enumerate(("b1", "b1p", "b2", "b3", "b4", "b5"), 1):
        code = {"b1p": 1}.get(b, k if b == "b1" else k - 1)
        sid = "set_" + b; g.set(sid, "CPoseChk", inp={"CPoseChk": str(code)})
        g.chain(prev, b); g.chain(b, sid, "return"); prev = b + ":else"
    g.chain(prev, "return")
    return fn("CPose Check", [param("pose", "struct:" + S_JPOSE)], [param("code", "int")], graph=g)


def f_store_custom_pose():
    """Into PoseSave.Poses and onto disk: the name trimmed (empty: nothing); of the bones only those of POSE_BONES (a still pose; an animated one, Frames > 1, keeps all), each with its
    rotation; the same name (case does not matter) is replaced in its place, otherwise added. replaced: it took a pose's place."""
    g = G(); g.brk("bi", S_JPOSE, "@entry.pose"); nm = trimmed(g, "tr", "@bi.Name")
    g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("bemp", "@emp.ReturnValue")
    g.get("cb0", "CPoseBonesTmp"); g.call("clb", K_ARR, "Array_Clear", inp={"TargetArray": "@cb0.CPoseBonesTmp"})
    g.get("cr0", "CPoseRotsTmp"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@cr0.CPoseRotsTmp"})
    g.n("ba", "make_array", count=len(pb.BONE_NAMES), type="name", inp={"[%d]" % i: g.lit_name("bn%d" % i, b) for i, b in enumerate(pb.BONE_NAMES)})
    g.foreach("fb", "@bi.Bones"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@ba.Array", "ItemToFind": "@fb.Array Element"})
    g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@bi.Rot", "IndexToTest": "@fb.Array Index"})   # a pose with fewer rotations than bones: the rest is left out
    g.call("keep", K_MATH, "BooleanAND", inp={"A": "@has.ReturnValue", "B": "@vi.ReturnValue"}); g.branch("bk", "@keep.ReturnValue")
    # an animated pose (Frames > 1) keeps every bone and the recording as it is (frame by frame, all bones per frame): no filter loop
    g.call("anim", K_MATH, "Greater_IntInt", inp={"A": "@bi.Frames", "B": "1"}); g.branch("banim", "@anim.ReturnValue")
    g.set("sab", "CPoseBonesTmp", inp={"CPoseBonesTmp": "@bi.Bones"}); g.set("sar", "CPoseRotsTmp", inp={"CPoseRotsTmp": "@bi.Rot"})
    g.get("cb1", "CPoseBonesTmp"); g.call("ab", K_ARR, "Array_Add", inp={"TargetArray": "@cb1.CPoseBonesTmp", "NewItem": "@fb.Array Element"})
    g.call("gr", K_ARR, "Array_Get", inp={"TargetArray": "@bi.Rot", "Index": "@fb.Array Index"})
    g.get("cr1", "CPoseRotsTmp"); g.call("ar", K_ARR, "Array_Add", inp={"TargetArray": "@cr1.CPoseRotsTmp", "NewItem": "@gr.Item"})
    g.get("cb2", "CPoseBonesTmp"); g.get("cr2", "CPoseRotsTmp")
    g.make("mp", S_JPOSE, Name=nm, Bones="@cb2.CPoseBonesTmp", Rot="@cr2.CPoseRotsTmp", RootRot="@bi.RootRot", RootHeight="@bi.RootHeight",
           GazeSide="@bi.GazeSide", GazeUp="@bi.GazeUp", HasGaze="@bi.HasGaze",
           Frames="@bi.Frames", Rate="@bi.Rate", Loop="@bi.Loop", RootRots="@bi.RootRots", RootHeights="@bi.RootHeights", RootShift="@bi.RootShift", Props="@bi.Props", Partner="@bi.Partner")
    g.n("ix", "call_self", function="CPose Index", inp={"name": nm}); g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
    g.call("set", K_ARR, "Array_Set", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@ix.index", "Item": "@mp." + SN, "bSizeToFit": "false"}); g.set("s1", "CPoseOk", inp={"CPoseOk": "true"})
    g.call("add", K_ARR, "Array_Add", inp={"TargetArray": cp_arr(g, "pb"), "NewItem": "@mp." + SN})
    g.n("sv", "call_self", function="Save Pose Save"); g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.replaced")
    g.chain("entry", "s0", "bemp", "return"); g.chain("bemp:else", "banim", "sab", "sar", "ix"); g.chain("banim:else", "clb", "clr", "fb"); g.chain("fb", "bk", "ab", "ar")
    g.chain("fb:Completed", "ix", "bf", "set", "s1", "sv"); g.chain("bf:else", "add", "sv"); g.chain("sv", "return")
    return fn("Store Custom Pose", [param("pose", "struct:" + S_JPOSE)], [param("replaced", "bool")], graph=g)


def move_key(g, p, list_var, old_key, new_key):
    """In Favorites / HiddenItems: the old key gone, the new one in its place if the old one was there. Returns the exec ids
    (a remove whose result branches into the add) and the id to go on from in both cases is the caller's next node."""
    g.get(p + "g", list_var); g.call(p + "rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@%sg.%s" % (p, list_var), "Item": old_key}); g.branch(p + "b", "@%srm.ReturnValue" % p)
    g.get(p + "g2", list_var); g.call(p + "ad", K_ARR, "Array_AddUnique", inp={"TargetArray": "@%sg2.%s" % (p, list_var), "NewItem": new_key})
    return p + "rm", p + "b", p + "ad"


def f_rename_custom_pose():
    """A custom pose's new name (trimmed): empty, or another pose has it (case does not matter) -> ok false, nothing changes.
    Its favourite / hidden mark goes along, and so does the running pose."""
    g = G(); nm = trimmed(g, "tr", "@entry.name"); g.set("s0", "CPoseOk", inp={"CPoseOk": "false"})
    g.n("ld", "call_self", function="Load Pose Save")
    g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": cp_arr(g, "pv"), "IndexToTest": "@entry.index"})
    g.call("nemp", K_MATH, "Not_PreBool", inp={"A": "@emp.ReturnValue"}); g.call("pre", K_MATH, "BooleanAND", inp={"A": "@nemp.ReturnValue", "B": "@vi.ReturnValue"}); g.branch("bpre", "@pre.ReturnValue")
    g.n("ix", "call_self", function="CPose Index", inp={"name": nm})
    g.call("free", K_MATH, "EqualEqual_IntInt", inp={"A": "@ix.index", "B": "-1"}); g.call("own", K_MATH, "EqualEqual_IntInt", inp={"A": "@ix.index", "B": "@entry.index"})   # its own name in another spelling is fine
    g.call("okn", K_MATH, "BooleanOR", inp={"A": "@free.ReturnValue", "B": "@own.ReturnValue"}); g.branch("bok", "@okn.ReturnValue")
    g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pg"), "Index": "@entry.index"}); g.brk("bo", S_JPOSE, "@ge.Item")
    g.set("sold", "CPoseStr", inp={"CPoseStr": "@bo.Name"})   # the old name, held: the array entry changes below
    g.get("gold", "CPoseStr"); ok_ = key_of(g, "ko", "@gold.CPoseStr"); nk_ = key_of(g, "kn", nm)
    fav = move_key(g, "mf", "Favorites", ok_, nk_); hid = move_key(g, "mh", "HiddenItems", ok_, nk_)
    g.get("gold3", "CPoseStr"); opk = pkey_of(g, "kpo", "@gold3.CPoseStr"); npk = pkey_of(g, "kpn", nm); par = move_key(g, "mp", "CPosePartnerOff", opk, npk)   # the partner switch goes along
    g.get("gcp", "CPose"); g.get("gold2", "CPoseStr"); g.call("run", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@gold2.CPoseStr"}); g.branch("brun", "@run.ReturnValue")
    g.set("scp", "CPose", inp={"CPose": nm})
    g.call("ge2", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pg2"), "Index": "@entry.index"}); g.brk("bo2", S_JPOSE, "@ge2.Item")
    g.make("mp", S_JPOSE, Name=nm, Bones="@bo2.Bones", Rot="@bo2.Rot", RootRot="@bo2.RootRot", RootHeight="@bo2.RootHeight", GazeSide="@bo2.GazeSide", GazeUp="@bo2.GazeUp", HasGaze="@bo2.HasGaze",
           Frames="@bo2.Frames", Rate="@bo2.Rate", Loop="@bo2.Loop", RootRots="@bo2.RootRots", RootHeights="@bo2.RootHeights", RootShift="@bo2.RootShift", Props="@bo2.Props", Partner="@bo2.Partner")
    g.call("set", K_ARR, "Array_Set", inp={"TargetArray": cp_arr(g, "ps"), "Index": "@entry.index", "Item": "@mp." + SN, "bSizeToFit": "false"})
    g.n("sv", "call_self", function="Save Pose Save"); g.n("ss", "call_self", function="Save Settings"); g.set("s1", "CPoseOk", inp={"CPoseOk": "true"})
    g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.ok")
    g.chain("entry", "s0", "ld", "bpre", "ix", "bok", "sold", fav[0], fav[1], fav[2], hid[0]); g.chain(fav[1] + ":else", hid[0])
    g.chain(hid[0], hid[1], hid[2], par[0]); g.chain(hid[1] + ":else", par[0]); g.chain(par[0], par[1], par[2], "brun"); g.chain(par[1] + ":else", "brun"); g.chain("brun", "scp", "set"); g.chain("brun:else", "set")
    g.chain("set", "sv", "ss", "s1", "return"); g.chain("bpre:else", "return"); g.chain("bok:else", "return")
    return fn("Rename Custom Pose", [param("index", "int"), param("name", "string")], [param("ok", "bool")], graph=g)


def f_delete_custom_pose():
    """The pose at `index` gone, with its favourite / hidden mark; a running one ends at once."""
    g = G(); g.n("ld", "call_self", function="Load Pose Save")
    g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": cp_arr(g, "pv"), "IndexToTest": "@entry.index"}); g.branch("bv", "@vi.ReturnValue")
    g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pg"), "Index": "@entry.index"}); g.brk("bo", S_JPOSE, "@ge.Item")
    g.set("sold", "CPoseStr", inp={"CPoseStr": "@bo.Name"}); g.get("gold", "CPoseStr"); k = key_of(g, "ko", "@gold.CPoseStr")
    g.get("gf", "Favorites"); g.call("rf", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gf.Favorites", "Item": k})
    g.get("gh", "HiddenItems"); g.call("rh", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gh.HiddenItems", "Item": k})
    g.get("gold3", "CPoseStr"); g.get("gpo", "CPosePartnerOff"); g.call("rpo", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gpo.CPosePartnerOff", "Item": pkey_of(g, "kp", "@gold3.CPoseStr")})   # its partner switch
    g.call("rm", K_ARR, "Array_Remove", inp={"TargetArray": cp_arr(g, "pr"), "IndexToRemove": "@entry.index"})
    g.n("sv", "call_self", function="Save Pose Save"); g.n("ss", "call_self", function="Save Settings")
    g.get("gcp", "CPose"); g.get("gold2", "CPoseStr"); g.call("run", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@gold2.CPoseStr"}); g.branch("brun", "@run.ReturnValue")
    g.n("ab", "call_self", function="Abort Custom Pose")
    g.chain("entry", "ld", "bv", "sold", "brun", "ab", "rf"); g.chain("brun:else", "rf"); g.chain("rf", "rh", "rpo", "rm", "sv", "ss")
    return fn("Delete Custom Pose", [param("index", "int")], graph=g)


def f_unique_cpose_name():
    """`name` if no custom pose has it, else "<name> 2", "<name> 3" ... - the first one free (an imported pose keeps names unique)."""
    g = G(); g.set("s0", "CPoseStr", inp={"CPoseStr": ""}); g.n("ix", "call_self", function="CPose Index", inp={"name": "@entry.name"})
    g.call("free", K_MATH, "EqualEqual_IntInt", inp={"A": "@ix.index", "B": "-1"}); g.branch("bf", "@free.ReturnValue"); g.set("sn", "CPoseStr", inp={"CPoseStr": "@entry.name"})
    g.n("fl", "macro", name="ForLoop", inp={"First Index": "2", "Last Index": "999"})
    g.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@fl.Index"}); g.call("sp", K_STR, "Concat_StrStr", inp={"A": "@entry.name", "B": " "}); g.call("cand", K_STR, "Concat_StrStr", inp={"A": "@sp.ReturnValue", "B": "@is.ReturnValue"})
    g.get("gc", "CPoseStr"); g.call("none", K_STR, "IsEmpty", inp={"InString": "@gc.CPoseStr"}); g.branch("bn", "@none.ReturnValue")   # the first free one wins
    g.n("ix2", "call_self", function="CPose Index", inp={"name": "@cand.ReturnValue"}); g.call("free2", K_MATH, "EqualEqual_IntInt", inp={"A": "@ix2.index", "B": "-1"}); g.branch("bf2", "@free2.ReturnValue")
    g.set("sc", "CPoseStr", inp={"CPoseStr": "@cand.ReturnValue"})
    g.get("gout", "CPoseStr"); g.link("gout.CPoseStr", "return.unique")
    g.chain("entry", "s0", "ix", "bf", "sn", "return"); g.chain("bf:else", "fl"); g.chain("fl", "bn", "ix2", "bf2", "sc"); g.chain("fl:Completed", "return")
    return fn("Unique CPose Name", [param("name", "string")], [param("unique", "string")], graph=g)


def take_fns(ts, ui):
    """Taking a pose over in the Ragdolls tab. ui: gen_manager_ui (its ragdoll helpers and classes)."""
    RAGDOLL, S_RAGPOSE = ui.RAGDOLL, ui.S_RAGPOSE

    def f_take_figure_pose():
        """The pose figure `figure` is in right now (an active one's physics result too) as a custom pose called `name` - a Jodi
        copy only; its gaze goes along. No name typed: "Pose", "Pose 2" ... (the first one free), so the link always does something."""
        g = G(); g.get("grs", "Ragdolls"); g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@grs.Ragdolls", "IndexToTest": "@entry.figure"}); g.branch("bvi", "@vi.ReturnValue")
        g.call("rg", K_ARR, "Array_Get", inp={"TargetArray": "@grs.Ragdolls", "Index": "@entry.figure"}); rd = "@rg.Item"
        g.get("gk", "Kind", cls=RAGDOLL); g.link("rg.Item", "gk.self"); g.n("pt", "call_self", function="Rag Pose Type", inp={"kind": "@gk.Kind"})
        g.call("isj", K_STR, "EqualEqual_StriStri", inp={"A": "@pt.type", "B": ui.RAG_POSE_JODI}); g.branch("bj", "@isj.ReturnValue")
        g.call("pd", RAGDOLL, "Pose Data", inp={"self": rd})
        nm = trimmed(g, "tn", "@entry.name"); g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("bemp", "@emp.ReturnValue")
        g.n("un", "call_self", function="Unique CPose Name", inp={"name": DEFAULT_NAME}); g.set("sn1", "CPoseName", inp={"CPoseName": "@un.unique"})
        g.set("sn2", "CPoseName", inp={"CPoseName": nm}); g.get("gnm", "CPoseName"); g.get("gnm2", "CPoseName")
        g.get("ggs", "GazeSide", cls=RAGDOLL); g.link("rg.Item", "ggs.self"); g.get("ggu", "GazeUp", cls=RAGDOLL); g.link("rg.Item", "ggu.self"); g.get("ggt", "GazeSet", cls=RAGDOLL); g.link("rg.Item", "ggt.self")
        g.make("mp", S_JPOSE, Name="@gnm.CPoseName", Bones="@pd.bones", Rot="@pd.rots", RootRot="@pd.rootRot", RootHeight="@pd.rootHeight",
               GazeSide="@ggs.GazeSide", GazeUp="@ggu.GazeUp", HasGaze="@ggt.GazeSet")
        g.n("st", "call_self", function="Store Custom Pose", inp={"pose": "@mp." + SN}); g.n("nt", "call_self", function="CPose Taken Notice", inp={"name": "@gnm2.CPoseName", "replaced": "@st.replaced"})
        g.chain("entry", "bvi", "bj", "bemp", "un", "sn1", "pd", "st", "nt"); g.chain("bemp:else", "sn2", "pd")
        return fn("Take Figure Pose", [param("figure", "int"), param("name", "string")], graph=g)

    def f_jodi_rag_pose_chip():
        """Is `row` the chip of a saved ragdoll pose of the Jodi type ("RagPose:<figure>_<pose>")? index: its place in RagSave.Poses."""
        g = G(); g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); g.set("si0", "CPoseIdx", inp={"CPoseIdx": "-1"})
        g.call("ns", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"})
        g.call("isc", K_STR, "StartsWith", inp={"SourceString": "@ns.ReturnValue", "InPrefix": "RagPose:", "SearchCase": "IgnoreCase"}); g.branch("bc", "@isc.ReturnValue")
        _, q = ui.rag_pose_chip(g, "pc", "@ns.ReturnValue", figure=False); g.n("ld", "call_self", function="Load Rag Save")
        g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": ui.rag_poses(g, "pv"), "IndexToTest": q}); g.branch("bvi", "@vi.ReturnValue")
        g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": ui.rag_poses(g, "pg"), "Index": q}); g.brk("bp", S_RAGPOSE, "@ge.Item")
        g.call("isj", K_STR, "EqualEqual_StriStri", inp={"A": "@bp.Type", "B": ui.RAG_POSE_JODI}); g.branch("bj", "@isj.ReturnValue")
        g.set("s1", "CPoseOk", inp={"CPoseOk": "true"}); g.set("si1", "CPoseIdx", inp={"CPoseIdx": q})
        g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.found"); g.get("gix", "CPoseIdx"); g.link("gix.CPoseIdx", "return.index")
        g.chain("entry", "s0", "si0", "bc", "ld", "bvi", "bj", "s1", "si1", "return"); g.chain("bc:else", "return"); g.chain("bvi:else", "return"); g.chain("bj:else", "return")
        return fn("Jodi Rag Pose Chip", [param("row", "name")], [param("found", "bool"), param("index", "int")], graph=g)

    def f_take_rag_pose():
        """A saved ragdoll pose of the Jodi type (its chip's name) copied into the custom poses, under its own name."""
        g = G(); g.n("jc", "call_self", function="Jodi Rag Pose Chip", inp={"row": "@entry.name"}); g.branch("bj", "@jc.found")
        g.set("sq", "TmpI", inp={"TmpI": "@jc.index"})   # held: Store Custom Pose uses CPoseIdx itself
        g.get("gq", "TmpI"); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": ui.rag_poses(g, "pg"), "Index": "@gq.TmpI"}); g.brk("bp", S_RAGPOSE, "@ge.Item")
        g.make("mp", S_JPOSE, Name="@bp.Name", Bones="@bp.Bones", Rot="@bp.Rot", RootRot="@bp.RootRot", RootHeight="@bp.RootHeight", GazeSide="@bp.GazeSide", GazeUp="@bp.GazeUp", HasGaze="@bp.HasGaze")
        g.n("st", "call_self", function="Store Custom Pose", inp={"pose": "@mp." + SN}); g.n("nt", "call_self", function="CPose Taken Notice", inp={"name": "@bp.Name", "replaced": "@st.replaced"})
        g.chain("entry", "jc", "bj", "sq", "st", "nt")
        return fn("Take Rag Pose", [param("name", "name")], graph=g)

    def f_cpose_taken_notice():
        """Says where the pose went (an empty name took nothing: no notice); the Poses page, if open, shows it at once."""
        g = G(); nm = trimmed(g, "tr", "@entry.name"); g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("bemp", "@emp.ReturnValue")
        g.call("sel", K_MATH, "SelectString", inp={"A": ts(g, "tre", "Msg_PoseTakenReplaced"), "B": ts(g, "tnw", "Msg_PoseTaken"), "bPickA": "@entry.replaced"})
        g.call("rp", K_STR, "Replace", inp={"SourceString": "@sel.ReturnValue", "From": "%s", "To": nm, "SearchCase": "CaseSensitive"}); g.call("tx", K_TXT, "Conv_StringToText", inp={"InString": "@rp.ReturnValue"})
        g.n("pn", "call_self", function="Pop Notice", inp={"content": "@tx.ReturnValue"})
        g.n("rt", "call_self", function="CPose Refresh Tab")
        g.chain("entry", "bemp"); g.chain("bemp:else", "pn", "rt")
        return fn("CPose Taken Notice", [param("name", "string"), param("replaced", "bool")], graph=g)

    return [f_take_figure_pose(), f_jodi_rag_pose_chip(), f_take_rag_pose(), f_cpose_taken_notice()]


def jodi_mesh(g, p):
    """Jodi's body mesh component as a pin."""
    g.get(p + "p", "Player"); g.get(p, "Mesh", cls=E_CHARACTER); g.link(p + "p.Player", p + ".self"); return "@%s.Mesh" % p


def f_cpose_write_pose():
    """The custom pose at `index` into ABP_BodyScale's pose variables (pose_bones.py) - nothing shows before APose rises.
    Every pose bone gets a rotation: the pose's, or the one Jodi's mesh has right now for a bone the pose lacks (it stays as it is).
    Pelvis: tilted as saved behind the way the mesh faces, at its place now, RootHeight above the floor Jodi stands on (the lower
    end of her capsule). The gaze morphs as on the ragdoll (its weights, made with her body's angles: GAZE_MORPHS). A body without ABP_BodyScale: ok = false, nothing written."""
    g = G(); g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); mesh = jodi_mesh(g, "gm")
    g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": mesh}); g.cast("ck", P_ABP, "@ppi.ReturnValue", pure=False, miss="ignore"); abp = "@ck.AsABP Body Scale"
    g.get("gtp", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gtp.CPoseTmp")   # the pose as CPose Fill Map copied it (every reader runs after "fill")
    g.set("sabp", "CPoseAbp", inp={"CPoseAbp": "@ppi.ReturnValue"})
    # 1. the mesh's own local rotations, 2. the pose's on top
    g.get("gsn", "CPoseSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": mesh, "Snapshot": "@gsn.CPoseSnap"}); g.get("gsn2", "CPoseSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPoseSnap")
    g.get("gm0", "CPoseMap"); g.call("clm", K_MAP, "Map_Clear", inp={"TargetMap": "@gm0.CPoseMap"})
    g.foreach("fs", "@bs.BoneNames"); g.call("gst", K_ARR, "Array_Get", inp={"TargetArray": "@bs.LocalTransforms", "Index": "@fs.Array Index"}); g.call("bst", K_MATH, "BreakTransform", inp={"InTransform": "@gst.Item"})
    g.get("gm1", "CPoseMap"); g.call("ms", K_MAP, "Map_Add", inp={"TargetMap": "@gm1.CPoseMap", "Key": "@fs.Array Element", "Value": "@bst.Rotation"})
    # the lids as the mesh has them carry the face shape's turn, which the face shape nodes behind the pose nodes add again: taken out
    # (a pose without Eye_L / Eye_R would close or roll the lids twice; Ben 2026-12-15)
    lids = []
    for k, (b, side) in enumerate((("Eye_L", "L"), ("Eye_R", "R"))):
        q = "lid%d" % k; g.get(q + "m", "CPoseMap"); g.call(q + "f", K_MAP, "Map_Find", inp={"TargetMap": "@%sm.CPoseMap" % q, "Key": g.lit_name(q + "k", b)}); g.branch(q + "b", "@%sf.ReturnValue" % q)
        g.call(q + "u", K_MATH, "InverseTransformRotation", inp={"T": lid_turn(g, q + "t", abp, side), "Rotation": "@%sf.Value" % q})
        g.get(q + "m2", "CPoseMap"); g.call(q + "a", K_MAP, "Map_Add", inp={"TargetMap": "@%sm2.CPoseMap" % q, "Key": g.lit_name(q + "k2", b), "Value": "@%su.ReturnValue" % q})
        g.chain(q + "b", q + "a"); lids.append(q)
    g.chain("lid0a", "lid1b"); g.chain("lid0b:else", "lid1b")
    g.n("fill", "call_self", function="CPose Fill Map", inp={"index": "@entry.index"})
    g.chain("lid1a", "fill"); g.chain("lid1b:else", "fill")
    sets = []
    for i, b in enumerate(pb.BONE_NAMES[1:]):
        g.get("m%d" % i, "CPoseMap"); g.call("f%d" % i, K_MAP, "Map_Find", inp={"TargetMap": "@m%d.CPoseMap" % i, "Key": g.lit_name("k%d" % i, b)})
        g.n("w%d" % i, "set", var=pb.var_name(b), cls=P_ABP, inp={"self": abp, pb.var_name(b): "@f%d.Value" % i}); sets.append("w%d" % i)
    # pelvis
    g.call("tc", E_SCENECOMP, "K2_GetComponentToWorld", inp={"self": mesh}); g.call("cr", E_SCENECOMP, "K2_GetComponentRotation", inp={"self": mesh}); g.call("bcr", K_MATH, "BreakRotator", inp={"InRot": "@cr.ReturnValue"})
    g.call("yr", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "@bcr.Yaw"})
    g.call("yt", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "@yr.ReturnValue", "Scale": "(X=1,Y=1,Z=1)"})
    g.call("wr", K_MATH, "TransformRotation", inp={"T": "@yt.ReturnValue", "Rotation": "@bp.RootRot"}); g.call("lr", K_MATH, "InverseTransformRotation", inp={"T": "@tc.ReturnValue", "Rotation": "@wr.ReturnValue"})
    g.n("wpr", "set", var=pb.var_name("pelvis"), cls=P_ABP, inp={"self": abp, pb.var_name("pelvis"): "@lr.ReturnValue"})
    g.call("pl", E_SCENECOMP, "GetSocketLocation", inp={"self": mesh, "InSocketName": "pelvis"}); g.call("bpl", K_MATH, "BreakVector", inp={"InVec": "@pl.ReturnValue"})
    g.get("gpl", "Player"); g.call("al", E_ACTOR, "K2_GetActorLocation", inp={"self": "@gpl.Player"}); g.call("bal", K_MATH, "BreakVector", inp={"InVec": "@al.ReturnValue"})
    g.get("gcap", "CapsuleComponent", cls=E_CHARACTER); g.link("gpl.Player", "gcap.self"); g.call("hh", E_CAPSULE, "GetScaledCapsuleHalfHeight", inp={"self": "@gcap.CapsuleComponent"})
    g.call("fz", K_MATH, "Subtract_FloatFloat", inp={"A": "@bal.Z", "B": "@hh.ReturnValue"}); g.call("pz", K_MATH, "Add_FloatFloat", inp={"A": "@fz.ReturnValue", "B": "@bp.RootHeight"})
    g.call("wl", K_MATH, "MakeVector", inp={"X": "@bpl.X", "Y": "@bpl.Y", "Z": "@pz.ReturnValue"}); g.call("ll", K_MATH, "InverseTransformLocation", inp={"T": "@tc.ReturnValue", "Location": "@wl.ReturnValue"})
    g.n("wpl", "set", var=pb.PELVIS_VAR, cls=P_ABP, inp={"self": abp, pb.PELVIS_VAR: "@ll.ReturnValue"})
    # held for an animated pose (CPose Anim Write): the way Jodi faced, her floor, the pelvis' place
    g.set("syt", "CPoseYawT", inp={"CPoseYawT": "@yt.ReturnValue"}); g.set("sfz", "CPoseFloorZ", inp={"CPoseFloorZ": "@fz.ReturnValue"}); g.set("ssp", "CPoseStartPelvis", inp={"CPoseStartPelvis": "@wl.ReturnValue"})
    # gaze
    g.branch("bgz", "@bp.HasGaze"); mts = []
    for i, (morph, sign, field) in enumerate(GAZE_MORPHS):
        g.call("gv%d" % i, K_MATH, "Multiply_FloatFloat", inp={"A": "@bp." + field, "B": str(sign)}); g.call("gx%d" % i, K_MATH, "FMax", inp={"A": "@gv%d.ReturnValue" % i, "B": "0.0"})
        g.call("mt%d" % i, E_SKELMESHCOMP, "SetMorphTarget", inp={"self": mesh, "MorphTargetName": morph, "Value": "@gx%d.ReturnValue" % i, "bRemoveZeroWeight": "false"}); mts.append("mt%d" % i)
    g.set("s1", "CPoseOk", inp={"CPoseOk": "true"}); g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.ok")
    g.chain("entry", "s0", "ck", "sabp", "sn", "clm", "fs"); g.chain("ck:CastFailed", "return"); g.chain("fs", "ms")
    g.chain("fs:Completed", "lid0b"); g.chain("fill", *sets, "wpr", "wpl", "syt", "sfz", "ssp", "s1", "bgz", *mts, "return"); g.chain("bgz:else", "return")
    return fn("CPose Write Pose", [param("index", "int")], [param("ok", "bool")], graph=g)


def f_cpose_fill_map():
    """The rotations of the custom pose at `index` into CPoseMap (bone -> local rotation), over what is there. The pose is copied out of
    the list once, into CPoseTmp (CPose Write Pose and Start Custom Pose read it from there): a pure Array_Get would copy the whole pose -
    an animated one's recording too - for every pin that reads it and every loop step."""
    g = G(); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@entry.index"}); g.set("st", "CPoseTmp", inp={"CPoseTmp": "@ge.Item"})
    g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp")
    g.foreach("fb", "@bp.Bones"); g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@bp.Rot", "IndexToTest": "@fb.Array Index"}); g.branch("bv", "@vi.ReturnValue")
    g.call("gr", K_ARR, "Array_Get", inp={"TargetArray": "@bp.Rot", "Index": "@fb.Array Index"})
    g.get("gm", "CPoseMap"); g.call("ma", K_MAP, "Map_Add", inp={"TargetMap": "@gm.CPoseMap", "Key": "@fb.Array Element", "Value": "@gr.Item"})
    g.chain("entry", "st", "fb"); g.chain("fb", "bv", "ma")
    return fn("CPose Fill Map", [param("index", "int")], graph=g)


def f_attach_pose_props():
    """Each prop of `props` as a static mesh component (no collision) on the owner of `target`, attached to its bone and put at Rel.
    A mesh that does not load is skipped; an empty Mesh string is not even loaded (no error in the game's log). Returns the components made (Jodi: Start Custom Pose; the partner uses it too)."""
    g = G(); g.get("gt0", "CPosePropTmp"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gt0.CPosePropTmp"})
    g.foreach("fe", "@entry.props"); g.brk("bp", S_POSEPROP, "@fe.Array Element"); # a bare package path (/Engine/BasicShapes/Cube) gets its object name: "." + the last path segment
    g.call("hd", K_STR, "Contains", inp={"SearchIn": "@bp.Mesh", "Substring": ".", "bUseCase": "false", "bSearchFromEnd": "false"})
    g.call("sg", K_STR, "ParseIntoArray", inp={"SourceString": "@bp.Mesh", "Delimiter": "/", "CullEmptyStrings": "true"}); g.call("sgn", K_ARR, "Array_Length", inp={"TargetArray": "@sg.ReturnValue"})
    g.call("sgl", K_MATH, "Subtract_IntInt", inp={"A": "@sgn.ReturnValue", "B": "1"}); g.call("sgg", K_ARR, "Array_Get", inp={"TargetArray": "@sg.ReturnValue", "Index": "@sgl.ReturnValue"})
    g.call("pd", K_STR, "Concat_StrStr", inp={"A": "@bp.Mesh", "B": "."}); g.call("pf", K_STR, "Concat_StrStr", inp={"A": "@pd.ReturnValue", "B": "@sgg.Item"})
    g.call("ps", K_MATH, "SelectString", inp={"A": "@bp.Mesh", "B": "@pf.ReturnValue", "bPickA": "@hd.ReturnValue"})
    g.call("sp", K_SYS, "MakeSoftObjectPath", inp={"PathString": "@ps.ReturnValue"}); g.call("sr", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@sp.ReturnValue"})
    g.call("me", K_STR, "IsEmpty", inp={"InString": "@bp.Mesh"}); g.branch("bme", "@me.ReturnValue")
    g.call("lp", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@sr.ReturnValue"}); g.cast("csm", E_STMESH, "@lp.ReturnValue"); g.call("vs", K_SYS, "IsValid", inp={"Object": "@csm.AsStatic Mesh"}); g.branch("bvs", "@vs.ReturnValue")
    g.call("ow", E_ACTC, "GetOwner", inp={"self": "@entry.target"})
    g.call("tf", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
    g.call("nc", E_ACTOR, "AddComponentByClass", inp={"self": "@ow.ReturnValue", "Class": E_STMC, "bManualAttachment": "true", "RelativeTransform": "@tf.ReturnValue", "bDeferredFinish": "false"})
    g.cast("cs", E_STMC, "@nc.ReturnValue"); c = "@cs.AsStatic Mesh Component"
    g.call("mob", E_SCENECOMP, "SetMobility", inp={"self": c, "NewMobility": "Movable"})   # attached to a moving mesh
    g.call("ssm", E_STMC, "SetStaticMesh", inp={"self": c, "NewMesh": "@csm.AsStatic Mesh"})
    g.call("ce", "/Script/Engine.PrimitiveComponent", "SetCollisionEnabled", inp={"self": c, "NewType": "NoCollision"})
    g.call("att", E_SCENECOMP, "K2_AttachToComponent", inp={"self": c, "Parent": "@entry.target", "SocketName": "@bp.Bone", "LocationRule": "SnapToTarget",
                                                           "RotationRule": "SnapToTarget", "ScaleRule": "SnapToTarget", "bWeldSimulatedBodies": "false"})
    g.call("srt", E_SCENECOMP, "K2_SetRelativeTransform", inp={"self": c, "NewTransform": "@bp.Rel", "bSweep": "false", "bTeleport": "true"})
    g.get("gt1", "CPosePropTmp"); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": "@gt1.CPosePropTmp", "NewItem": c})
    g.get("gt2", "CPosePropTmp"); g.link("gt2.CPosePropTmp", "return.comps")
    g.call("vt", K_SYS, "IsValid", inp={"Object": "@entry.target"}); g.branch("bt", "@vt.ReturnValue")   # no target: nothing made, an empty list
    g.chain("entry", "clr", "bt"); g.chain("bt", "fe"); g.chain("bt:else", "return"); g.chain("fe", "bme"); g.chain("bme:else", "lp", "bvs"); g.chain("bvs", "nc", "mob", "ssm", "ce", "att", "srt", "ad"); g.chain("fe:Completed", "return")
    return fn("Attach Pose Props", [param("target", "object:" + E_SKELMESHCOMP), param("props", "struct:" + S_POSEPROP, "array")],
              [param("comps", "object:" + E_STMC, "array")], graph=g)


def f_remove_pose_props():
    """The components Attach Pose Props made, destroyed (a gone one is skipped)."""
    g = G(); g.foreach("fe", "@entry.comps"); g.call("vc", K_SYS, "IsValid", inp={"Object": "@fe.Array Element"}); g.branch("bv", "@vc.ReturnValue")
    g.call("dc", E_ACTC, "K2_DestroyComponent", inp={"self": "@fe.Array Element", "Object": "@fe.Array Element"})
    g.chain("entry", "fe"); g.chain("fe", "bv", "dc"); return fn("Remove Pose Props", [param("comps", "object:" + E_STMC, "array")], graph=g)


def f_start_custom_pose():
    """Jodi into the custom pose called `name`: she must be alive, visible, not in ragdoll mode, on a body with ABP_BodyScale. A
    running idle pose or pose of the game ends, weapon away and flashlight off as the game does for its poses, the pose is written,
    her move input is ignored (once) and the pose blends in (Custom Pose Tick). Another custom pose running: its values are replaced."""
    g = G(); g.n("ix", "call_self", function="CPose Index", inp={"name": "@entry.name"}); g.set("six", "CPoseStart", inp={"CPoseStart": "@ix.index"})
    g.get("gix", "CPoseStart"); g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gix.CPoseStart", "B": "0"}); g.branch("bfnd", "@fnd.ReturnValue")
    g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bvp", "@vp.ReturnValue")
    g.call("al", P_JODI, "Is Alive ?", inp={"self": "@gpl.Player"}); g.get("gcm", "CamMode"); g.call("nrg", K_MATH, "NotEqual_IntInt", inp={"A": "@gcm.CamMode", "B": "3"})
    g.get("gjh", "JodiHidden"); g.call("nh", K_MATH, "Not_PreBool", inp={"A": "@gjh.JodiHidden"}); g.get("gsa", "ScaleActive")
    ok = "@al.yes"
    for i, pin in enumerate(("@nrg.ReturnValue", "@nh.ReturnValue", "@gsa.ScaleActive")):
        g.call("ok%d" % i, K_MATH, "BooleanAND", inp={"A": ok, "B": pin}); ok = "@ok%d.ReturnValue" % i
    g.branch("bok", ok)
    g.n("eip", "call_self", function="End Idle Pose")
    g.get("gnx", "Action Animation Name Next", cls=P_JODI); g.link("gpl.Player", "gnx.self"); g.get("gcu", "Action Animation Name Current", cls=P_JODI); g.link("gpl.Player", "gcu.self")
    g.call("nx", K_MATH, "NotEqual_NameName", inp={"A": "@gnx.Action Animation Name Next", "B": "None"}); g.call("cu", K_MATH, "NotEqual_NameName", inp={"A": "@gcu.Action Animation Name Current", "B": "None"})
    g.call("gp", K_MATH, "BooleanOR", inp={"A": "@nx.ReturnValue", "B": "@cu.ReturnValue"}); g.branch("bgp", "@gp.ReturnValue"); g.n("sp", "call_self", function="Stop Pose Now")
    g.get("gpl2", "Player"); g.call("hw", P_JODI, "Holster Weapon", inp={"self": "@gpl2.Player", "immediately": "true"})
    g.get("gpl3", "Player"); g.call("fo", P_JODI, "Turn Off Flashlight Immediately", inp={"self": "@gpl3.Player", "use flashlight": "false"})
    g.get("gix2", "CPoseStart"); g.n("wp", "call_self", function="CPose Write Pose", inp={"index": "@gix2.CPoseStart"}); g.branch("bwp", "@wp.ok")
    g.get("gh", "CPoseHeld"); g.branch("bh", "@gh.CPoseHeld"); g.get("gpc", "PC"); g.call("ign", E_CTRL, "SetIgnoreMoveInput", inp={"self": "@gpc.PC", "bNewMoveInput": "true"}); g.set("sh", "CPoseHeld", inp={"CPoseHeld": "true"})
    g.get("gtp", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gtp.CPoseTmp")   # the pose as CPose Write Pose copied it (read only after it wrote)
    g.set("sc", "CPose", inp={"CPose": "@bp.Name"}); g.set("sf", "CPoseFade", inp={"CPoseFade": "1"}); g.n("rp", "call_self", function="Refresh Pose Marks")
    g.chain("entry", "ix", "six", "bfnd", "bvp", "bok", "eip", "bgp", "sp", "hw"); g.chain("bgp:else", "hw")
    # an animated pose: its recording into the manager's variables, frame 0 written at once; a still one: no frames
    g.call("ani", K_MATH, "Greater_IntInt", inp={"A": "@bp.Frames", "B": "1"}); g.branch("bani", "@ani.ReturnValue"); g.get("gix4", "CPoseStart")
    g.n("anl", "call_self", function="CPose Anim Load", inp={"index": "@gix4.CPoseStart"}); g.get("gab", "CPoseAbp"); g.cast("awk", P_ABP, "@gab.CPoseAbp", pure=False, miss="ignore")
    g.n("aw", "call_self", function="CPose Anim Write", inp={"abp": "@awk.AsABP Body Scale"}); g.n("sf0", "call_self", function="CPose Anim Clear")   # a still pose: an animated one running before lets its recording go
    # props: the ones still on from before off, then this pose's on Jodi's mesh (a still pose may carry them too)
    g.get("gpc0", "CPosePropComps"); g.n("rpp", "call_self", function="Remove Pose Props", inp={"comps": "@gpc0.CPosePropComps"})
    pm = jodi_mesh(g, "pjm"); g.cast("pjc", E_SKELMESHCOMP, pm); g.n("app", "call_self", function="Attach Pose Props", inp={"target": "@pjc.AsSkeletal Mesh Component", "props": "@bp.Props"})
    g.set("spc", "CPosePropComps", inp={"CPosePropComps": "@app.comps"})
    g.n("pst", "call_self", function="CPose Partner Start")   # the partner (posepartner.py): one from before goes; this pose's spawned if it brings one and it is on
    g.chain("hw", "fo", "wp", "bwp", "rpp", "app", "spc", "pst", "bani", "anl", "awk", "aw", "bh", "sc"); g.chain("bani:else", "sf0", "bh"); g.chain("awk:CastFailed", "bh")
    g.chain("bh:else", "ign", "sh", "sc"); g.chain("sc", "sf", "rp")
    return fn("Start Custom Pose", [param("name", "string")], graph=g)


def abp_alpha(g, p, value):
    """Exec ids that write `value` into APose of the instance the pose was written into (gone or another class: skipped; the caller
    wires both exits "<p>k" and "<p>k:CastFailed")."""
    g.get(p + "g", "CPoseAbp"); g.cast(p + "k", P_ABP, "@%sg.CPoseAbp" % p, pure=False, miss="ignore")
    g.n(p + "s", "set", var=pb.ALPHA, cls=P_ABP, inp={"self": "@%sk.AsABP Body Scale" % p, pb.ALPHA: value}); return p + "k", p + "s"


def f_stop_custom_pose():
    """The running custom pose blends out (Custom Pose Tick ends it at alpha 0). None running: nothing."""
    g = G(); g.get("gc", "CPose"); g.call("emp", K_STR, "IsEmpty", inp={"InString": "@gc.CPose"}); g.branch("b", "@emp.ReturnValue"); g.set("sf", "CPoseFade", inp={"CPoseFade": "-1"})
    g.chain("entry", "b"); g.chain("b:else", "sf"); return fn("Stop Custom Pose", graph=g)


def f_abort_custom_pose():
    """The running custom pose gone at once, without blending: death, ragdoll mode, another body, its deletion."""
    g = G(); g.get("gc", "CPose"); g.call("emp", K_STR, "IsEmpty", inp={"InString": "@gc.CPose"}); g.branch("b", "@emp.ReturnValue")
    k, st = abp_alpha(g, "a", "0.0"); g.n("fin", "call_self", function="CPose Finish")
    g.chain("entry", "b"); g.chain("b:else", k, st, "fin"); g.chain(k + ":CastFailed", "fin"); return fn("Abort Custom Pose", graph=g)


def f_cpose_finish():
    """The end of a custom pose: Jodi's move input back (only if it was taken, so exactly once per start), no pose running, the gaze
    back to what the Face tab holds (Apply Face), the tiles' marks."""
    g = G(); g.get("gh", "CPoseHeld"); g.branch("bh", "@gh.CPoseHeld"); g.get("gpc", "PC"); g.call("vpc", K_SYS, "IsValid", inp={"Object": "@gpc.PC"}); g.branch("bpc", "@vpc.ReturnValue")
    g.call("ign", E_CTRL, "SetIgnoreMoveInput", inp={"self": "@gpc.PC", "bNewMoveInput": "false"}); g.set("sh", "CPoseHeld", inp={"CPoseHeld": "false"})
    g.set("sc", "CPose", inp={"CPose": ""}); g.set("sf", "CPoseFade", inp={"CPoseFade": "0"}); g.set("sa", "CPoseAlpha", inp={"CPoseAlpha": "0.0"}); g.set("sabp", "CPoseAbp", inp={"CPoseAbp": "None"})
    g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bvp", "@vp.ReturnValue")
    g.n("af", "call_self", function="Apply Face"); g.n("rp", "call_self", function="Refresh Pose Marks")
    g.n("acl", "call_self", function="CPose Anim Clear")   # an animated pose's recording let go
    g.get("gpq", "CPosePropComps"); g.n("rpp", "call_self", function="Remove Pose Props", inp={"comps": "@gpq.CPosePropComps"})   # the props off Jodi, on every end
    g.get("gpq2", "CPosePropComps"); g.call("cpp", K_ARR, "Array_Clear", inp={"TargetArray": "@gpq2.CPosePropComps"})
    g.n("ppe", "call_self", function="CPose Partner End")   # the partner gone on every end (posepartner.py)
    g.chain("entry", "acl", "rpp", "cpp", "ppe", "bh", "bpc", "ign", "sh", "sc"); g.chain("bh:else", "sc"); g.chain("bpc:else", "sh"); g.chain("sc", "sf", "sa", "sabp", "bvp", "af", "rp")
    return fn("CPose Finish", graph=g)


def f_custom_pose_tick():
    """Per frame while a custom pose runs (every camera mode: free camera and photo mode are where one wants it).
    Gone at once: Jodi dead or gone, ragdoll mode, her mesh has another post-process instance than the pose was written into
    (body change, cutscene re-init). While held, Jodi's move input is kept ignored (set again if anything cleared it).
    The use key and the jump key end it as they end a pose of the game (which watches them itself;
    a custom pose is no montage, so AltUI looks) - not while the panel is open; in the normal camera also the weapon and flashlight keys. Then the alpha moves by dt / CPOSE_FADE and goes
    into APose; blended out fully, the pose ends."""
    g = G(); g.get("gc", "CPose"); g.call("emp", K_STR, "IsEmpty", inp={"InString": "@gc.CPose"}); g.branch("bon", "@emp.ReturnValue")
    g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.get("gt", "CPoseTest"); g.call("live", K_MATH, "BooleanOR", inp={"A": "@vp.ReturnValue", "B": "@gt.CPoseTest"}); g.branch("bvp", "@live.ReturnValue")
    g.branch("bt", "@gt.CPoseTest")   # the editor test has no Jodi: it only steps the alpha
    g.call("al", P_JODI, "Is Alive ?", inp={"self": "@gpl.Player"}); g.get("gcm", "CamMode"); g.call("nrg", K_MATH, "NotEqual_IntInt", inp={"A": "@gcm.CamMode", "B": "3"})
    mesh = jodi_mesh(g, "gm"); g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": mesh}); g.get("gabp", "CPoseAbp")
    g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@ppi.ReturnValue", "B": "@gabp.CPoseAbp"})
    g.call("ok0", K_MATH, "BooleanAND", inp={"A": "@al.yes", "B": "@nrg.ReturnValue"}); g.call("ok1", K_MATH, "BooleanAND", inp={"A": "@ok0.ReturnValue", "B": "@same.ReturnValue"}); g.branch("bok", "@ok1.ReturnValue")
    g.n("ab", "call_self", function="Abort Custom Pose"); g.n("ab2", "call_self", function="Abort Custom Pose")
    # Jodi held: her move input stays ignored for the whole pose. ui-test-232 3.1 (2026-12-15): during an animated pose she could walk off
    # (owner: still and animated poses both hold her). The flag is a counter on the controller; whatever cleared it, it is set again
    # here (counter 0 -> 1), so CPose Finish's single SetIgnoreMoveInput(false) still gives it back exactly once.
    g.get("hgh", "CPoseHeld"); g.branch("hbh", "@hgh.CPoseHeld"); g.get("hpc", "PC"); g.call("hvp", K_SYS, "IsValid", inp={"Object": "@hpc.PC"}); g.branch("hbv", "@hvp.ReturnValue")
    g.call("hig", E_CTRL, "IsMoveInputIgnored", inp={"self": "@hpc.PC"}); g.branch("hbi", "@hig.ReturnValue")
    g.call("hset", E_CTRL, "SetIgnoreMoveInput", inp={"self": "@hpc.PC", "bNewMoveInput": "true"})
    g.chain("hbh", "hbv", "hbi"); g.chain("hbi:else", "hset", "bpo"); g.chain("hbh:else", "bpo"); g.chain("hbv:else", "bpo"); g.chain("hbi", "bpo")
    # the keys
    g.get("gpo", "PanelOpen"); g.branch("bpo", "@gpo.PanelOpen"); g.call("ins", E_INSET, "GetInputSettings"); loops = []
    g.get("acm", "CamMode"); g.call("anc", K_MATH, "EqualEqual_IntInt", inp={"A": "@acm.CamMode", "B": "0"})
    for i, act in enumerate(END_ACTIONS + ARMED_ACTIONS):
        g.call("am%d" % i, E_INSET, "GetActionMappingByName", inp={"self": "@ins.ReturnValue", "InActionName": act}); g.foreach("fk%d" % i, "@am%d.OutMappings" % i)
        g.brk("bk%d" % i, S_ACTMAP, "@fk%d.Array Element" % i); g.get("pc%d" % i, "PC")
        g.call("jp%d" % i, E_PC, "WasInputKeyJustPressed", inp={"self": "@pc%d.PC" % i, "Key": "@bk%d.Key" % i})
        if act in ARMED_ACTIONS:   # weapon / flashlight: only in the normal camera
            g.call("ja%d" % i, K_MATH, "BooleanAND", inp={"A": "@jp%d.ReturnValue" % i, "B": "@anc.ReturnValue"}); g.branch("bj%d" % i, "@ja%d.ReturnValue" % i)
        else: g.branch("bj%d" % i, "@jp%d.ReturnValue" % i)
        g.n("st%d" % i, "call_self", function="Stop Custom Pose"); g.chain("fk%d" % i, "bj%d" % i, "st%d" % i); loops.append("fk%d" % i)
    g.chain("bpo:else", loops[0])   # GetActionMappingByName is pure: it hangs on its loop as data
    for i in range(1, len(loops)): g.chain(loops[i - 1] + ":Completed", loops[i])
    # the alpha
    g.get("ga", "CPoseAlpha"); g.get("gf", "CPoseFade"); g.call("ff", K_MATH, "Conv_IntToFloat", inp={"InInt": "@gf.CPoseFade"})
    g.call("stp", K_MATH, "Divide_FloatFloat", inp={"A": "@entry.dt", "B": str(CPOSE_FADE)}); g.call("d", K_MATH, "Multiply_FloatFloat", inp={"A": "@ff.ReturnValue", "B": "@stp.ReturnValue"})
    g.call("sum", K_MATH, "Add_FloatFloat", inp={"A": "@ga.CPoseAlpha", "B": "@d.ReturnValue"}); g.call("cl", K_MATH, "FClamp", inp={"Value": "@sum.ReturnValue", "Min": "0.0", "Max": "1.0"})
    g.set("sa", "CPoseAlpha", inp={"CPoseAlpha": "@cl.ReturnValue"}); g.get("ga2", "CPoseAlpha"); k, st = abp_alpha(g, "w", "@ga2.CPoseAlpha")
    g.get("ga3", "CPoseAlpha"); g.call("zero", K_MATH, "LessEqual_FloatFloat", inp={"A": "@ga3.CPoseAlpha", "B": "0.0"}); g.get("gf2", "CPoseFade"); g.call("out", K_MATH, "Less_IntInt", inp={"A": "@gf2.CPoseFade", "B": "0"})
    g.call("done", K_MATH, "BooleanAND", inp={"A": "@zero.ReturnValue", "B": "@out.ReturnValue"}); g.branch("bd", "@done.ReturnValue"); g.n("fin", "call_self", function="CPose Finish")
    # an animated pose: on in game time (dt: AltUI's slow motion and time stop brake it), the frames of now written - also while it blends out.
    # The editor test (CPoseTest) has no Jodi: only the frame position is worked out.
    g.get("agf", "CPoseFrames"); g.call("anim", K_MATH, "Greater_IntInt", inp={"A": "@agf.CPoseFrames", "B": "1"}); g.branch("anb", "@anim.ReturnValue")
    # game dt: Time Tick runs the manager at real speed (CustomTimeDilation = 1 / dilation) while AltUI's slow motion or time stop is on
    g.self_("tdm"); g.get("tdc", "CustomTimeDilation", cls=E_ACTOR); g.link("tdm.self", "tdc.self"); g.call("gdt", K_MATH, "Divide_FloatFloat", inp={"A": "@entry.dt", "B": "@tdc.CustomTimeDilation"})
    g.get("agt", "CPoseTime"); g.call("atp", K_MATH, "Add_FloatFloat", inp={"A": "@agt.CPoseTime", "B": "@gdt.ReturnValue"}); g.set("atm", "CPoseTime", inp={"CPoseTime": "@atp.ReturnValue"})
    g.get("agt2", "CPoseTime"); g.n("afp", "call_self", function="CPose Frame Pos", inp={"t": "@agt2.CPoseTime"})
    g.set("asi", "CPoseI", inp={"CPoseI": "@afp.i"}); g.set("asj", "CPoseJ", inp={"CPoseJ": "@afp.j"}); g.set("asa", "CPoseA", inp={"CPoseA": "@afp.a"})
    g.branch("anbt", "@gt.CPoseTest"); g.get("agab", "CPoseAbp"); g.cast("awk", P_ABP, "@agab.CPoseAbp", pure=False, miss="ignore")
    g.n("aw", "call_self", function="CPose Anim Write", inp={"abp": "@awk.AsABP Body Scale"})
    # the partner (posepartner.py): the same frames, written behind Jodi's - only while it exists and its look is in (Partner Ready)
    g.get("pgp", "CPosePartner"); g.call("pvp", K_SYS, "IsValid", inp={"Object": "@pgp.CPosePartner"}); g.get("pgr", "CPosePReady")
    g.call("pok", K_MATH, "BooleanAND", inp={"A": "@pvp.ReturnValue", "B": "@pgr.CPosePReady"}); g.branch("pbr", "@pok.ReturnValue"); g.n("pfr", "call_self", function="CPose Partner Frame")
    g.chain("anb", "atm", "asi", "asj", "asa", "anbt", "sa"); g.chain("anbt:else", "awk", "aw", "pbr", "pfr", "sa"); g.chain("pbr:else", "sa"); g.chain("awk:CastFailed", "pbr"); g.chain("anb:else", "sa")
    g.chain("entry", "bon"); g.chain("bon:else", "bvp", "bt", "anb"); g.chain("bvp:else", "ab2"); g.chain("bt:else", "bok", "hbh"); g.chain("bpo", "anb"); g.chain("bok:else", "ab")
    g.chain(loops[-1] + ":Completed", "anb"); g.chain("sa", k, st, "bd", "fin"); g.chain(k + ":CastFailed", "bd")
    return fn("Custom Pose Tick", [param("dt", "float")], graph=g)


def f_cpose_anim_load():
    """The animated custom pose at `index` into the manager's variables, once at its start (the tick then reads single values): frames,
    rate, loop, the recording and its bones, per pose bone (BONE_NAMES[1:]) its column in the recording or -1 (as animpose.columns: the
    first bone of that name, case does not matter); the pelvis tracks - an empty one as one entry: RootRot / RootHeight, no shift. Time 0."""
    g = G(); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@entry.index"}); g.set("st", "CPoseTmp", inp={"CPoseTmp": "@ge.Item"})
    g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp"); g.call("nb", K_ARR, "Array_Length", inp={"TargetArray": "@bp.Bones"})
    sets = []
    for v, val in [("CPoseFrames", "@bp.Frames"), ("CPoseRate", "@bp.Rate"), ("CPoseLoop", "@bp.Loop"), ("CPoseNb", "@nb.ReturnValue"), ("CPoseRots", "@bp.Rot"),
                   ("CPoseRecBones", "@bp.Bones"), ("CPoseRootRots", "@bp.RootRots"), ("CPoseRootHeights", "@bp.RootHeights"), ("CPoseRootShift", "@bp.RootShift"),
                   ("CPoseTime", "0.0"), ("CPoseI", "0"), ("CPoseJ", "0"), ("CPoseA", "0.0")]:
        g.set("s" + v, v, inp={v: val}); sets.append("s" + v)
    g.call("zv", K_MATH, "MakeVector", inp={"X": "0.0", "Y": "0.0", "Z": "0.0"})
    fill = []
    for k, (v, single) in enumerate([("CPoseRootRots", "@bp.RootRot"), ("CPoseRootHeights", "@bp.RootHeight"), ("CPoseRootShift", "@zv.ReturnValue")]):
        g.get("tl%d" % k, v); g.call("tn%d" % k, K_ARR, "Array_Length", inp={"TargetArray": "@tl%d.%s" % (k, v)}); g.call("te%d" % k, K_MATH, "EqualEqual_IntInt", inp={"A": "@tn%d.ReturnValue" % k, "B": "0"})
        g.branch("tb%d" % k, "@te%d.ReturnValue" % k); g.get("ta%d" % k, v); g.call("tad%d" % k, K_ARR, "Array_Add", inp={"TargetArray": "@ta%d.%s" % (k, v), "NewItem": single}); fill.append(k)
    # the columns: pose bone names once into CPoseBonesTmp, per name the first recording bone of that name
    g.get("gcc", "CPoseCols"); g.call("ccl", K_ARR, "Array_Clear", inp={"TargetArray": "@gcc.CPoseCols"})
    names = pb.BONE_NAMES[1:]
    g.n("ma", "make_array", count=len(names), type="name", inp={"[%d]" % i: g.lit_name("bn%d" % i, b) for i, b in enumerate(names)}); g.set("snm", "CPoseBonesTmp", inp={"CPoseBonesTmp": "@ma.Array"})
    g.get("gnm", "CPoseBonesTmp"); g.foreach("fo", "@gnm.CPoseBonesTmp"); g.set("sc0", "CPoseColTmp", inp={"CPoseColTmp": "-1"})
    g.get("grb", "CPoseRecBones"); g.foreach("fi", "@grb.CPoseRecBones")
    g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@fo.Array Element", "B": "@fi.Array Element"}); g.get("gct", "CPoseColTmp")
    g.call("nf", K_MATH, "EqualEqual_IntInt", inp={"A": "@gct.CPoseColTmp", "B": "-1"}); g.call("hit", K_MATH, "BooleanAND", inp={"A": "@eq.ReturnValue", "B": "@nf.ReturnValue"}); g.branch("bh", "@hit.ReturnValue")
    g.set("sc1", "CPoseColTmp", inp={"CPoseColTmp": "@fi.Array Index"}); g.get("gcc2", "CPoseCols"); g.get("gct2", "CPoseColTmp")
    g.call("acol", K_ARR, "Array_Add", inp={"TargetArray": "@gcc2.CPoseCols", "NewItem": "@gct2.CPoseColTmp"})
    g.chain("entry", "st", *sets, "tb0")
    for k in fill:
        nxt = "tb%d" % (k + 1) if k + 1 < len(fill) else "ccl"
        g.chain("tb%d" % k, "tad%d" % k, nxt); g.chain("tb%d:else" % k, nxt)
    g.chain("ccl", "snm", "fo"); g.chain("fo", "sc0", "fi"); g.chain("fi", "bh", "sc1"); g.chain("fi:Completed", "acol")
    return fn("CPose Anim Load", [param("index", "int")], graph=g)


def f_cpose_anim_clear():
    """An animated pose's recording let go: its arrays emptied, no frames (CPose Finish; Start Custom Pose for a still pose)."""
    g = G(); clr = []
    for k, v in enumerate(ANIM_ARRAYS): g.get("ag%d" % k, v); g.call("ac%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@ag%d.%s" % (k, v)}); clr.append("ac%d" % k)
    g.set("sfr", "CPoseFrames", inp={"CPoseFrames": "0"}); g.chain("entry", *clr, "sfr")
    return fn("CPose Anim Clear", graph=g)


def f_cpose_frame_pos():
    """Pure, as animpose.frame_pos: where `t` seconds lie in the loaded recording - frame i, the next frame j, the blend a between them.
    Looping: around (after the last frame comes the first); else it stays on the last frame."""
    g = G(); g.get("gr", "CPoseRate"); g.get("gf", "CPoseFrames"); g.get("gl", "CPoseLoop")
    g.call("p", K_MATH, "Multiply_FloatFloat", inp={"A": "@entry.t", "B": "@gr.CPoseRate"}); g.call("ff", K_MATH, "Conv_IntToFloat", inp={"InInt": "@gf.CPoseFrames"})
    g.call("last", K_MATH, "Subtract_IntInt", inp={"A": "@gf.CPoseFrames", "B": "1"})
    g.call("pm", K_MATH, "Percent_FloatFloat", inp={"A": "@p.ReturnValue", "B": "@ff.ReturnValue"}); g.call("il0", K_MATH, "FFloor", inp={"A": "@pm.ReturnValue"})
    g.call("il", K_MATH, "Min", inp={"A": "@il0.ReturnValue", "B": "@last.ReturnValue"})   # the float remainder can come out as exactly F
    g.call("il1", K_MATH, "Add_IntInt", inp={"A": "@il.ReturnValue", "B": "1"}); g.call("jl", K_MATH, "Percent_IntInt", inp={"A": "@il1.ReturnValue", "B": "@gf.CPoseFrames"})
    g.call("ilf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@il.ReturnValue"}); g.call("al", K_MATH, "Subtract_FloatFloat", inp={"A": "@pm.ReturnValue", "B": "@ilf.ReturnValue"})
    g.call("lastf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@last.ReturnValue"})
    g.call("pc", K_MATH, "FMin", inp={"A": "@p.ReturnValue", "B": "@lastf.ReturnValue"}); g.call("ic", K_MATH, "FFloor", inp={"A": "@pc.ReturnValue"})
    g.call("ic1", K_MATH, "Add_IntInt", inp={"A": "@ic.ReturnValue", "B": "1"}); g.call("jc", K_MATH, "Min", inp={"A": "@ic1.ReturnValue", "B": "@last.ReturnValue"})
    g.call("icf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@ic.ReturnValue"}); g.call("ac", K_MATH, "Subtract_FloatFloat", inp={"A": "@pc.ReturnValue", "B": "@icf.ReturnValue"})
    g.call("si", K_MATH, "SelectInt", inp={"A": "@il.ReturnValue", "B": "@ic.ReturnValue", "bPickA": "@gl.CPoseLoop"}); g.link("si.ReturnValue", "return.i")
    g.call("sj", K_MATH, "SelectInt", inp={"A": "@jl.ReturnValue", "B": "@jc.ReturnValue", "bPickA": "@gl.CPoseLoop"}); g.link("sj.ReturnValue", "return.j")
    g.call("sa", K_MATH, "SelectFloat", inp={"A": "@al.ReturnValue", "B": "@ac.ReturnValue", "bPickA": "@gl.CPoseLoop"}); g.link("sa.ReturnValue", "return.a")
    return fn("CPose Frame Pos", [param("t", "float")], [param("i", "int"), param("j", "int"), param("a", "float")], graph=g, pure=True)


def track_get(g, p, var_, idx):
    """A pelvis track's entry at frame `idx` (a one-entry track: that entry)."""
    g.get(p + "g", var_); g.call(p + "n", K_ARR, "Array_Length", inp={"TargetArray": "@%sg.%s" % (p, var_)}); g.call(p + "l", K_MATH, "Subtract_IntInt", inp={"A": "@%sn.ReturnValue" % p, "B": "1"})
    g.call(p + "m", K_MATH, "Min", inp={"A": idx, "B": "@%sl.ReturnValue" % p}); g.call(p, K_ARR, "Array_Get", inp={"TargetArray": "@%sg.%s" % (p, var_), "Index": "@%sm.ReturnValue" % p})
    return "@%s.Item" % p


def f_cpose_sample():
    """Pure, as animpose.sample: the rotation of recording column `col` between frames i and j (blend a), the shortest way round."""
    g = G(); g.get("gr", "CPoseRots"); g.get("gn", "CPoseNb")
    for k, f in enumerate(("i", "j")):
        g.call("m%d" % k, K_MATH, "Multiply_IntInt", inp={"A": "@entry." + f, "B": "@gn.CPoseNb"}); g.call("x%d" % k, K_MATH, "Add_IntInt", inp={"A": "@m%d.ReturnValue" % k, "B": "@entry.col"})
        g.call("r%d" % k, K_ARR, "Array_Get", inp={"TargetArray": "@gr.CPoseRots", "Index": "@x%d.ReturnValue" % k})
    g.call("rl", K_MATH, "RLerp", inp={"A": "@r0.Item", "B": "@r1.Item", "Alpha": "@entry.a", "bShortestPath": "true"}); g.link("rl.ReturnValue", "return.rot")
    return fn("CPose Sample", [param("col", "int"), param("i", "int"), param("j", "int"), param("a", "float")], [param("rot", S_ROT)], graph=g, pure=True)


def f_cpose_anim_write():
    """The frames of now (CPoseI, CPoseJ, CPoseA) into ABP_BodyScale's pose variables: every pose bone with a column in the recording
    (one fixed block per bone; a pose bone the recording lacks keeps what CPose Write Pose gave it); the pelvis from its tracks - turned
    behind the way Jodi faced at the start, into component space as CPose Write Pose does; its place the start place plus the shift
    (turned the same way), its height the floor plus the height track."""
    g = G(); g.get("gi", "CPoseI"); g.get("gj", "CPoseJ"); g.get("ga", "CPoseA"); g.get("gc", "CPoseCols")
    names = pb.BONE_NAMES[1:]
    for k, b in enumerate(names):
        g.call("c%d" % k, K_ARR, "Array_Get", inp={"TargetArray": "@gc.CPoseCols", "Index": str(k)}); g.call("h%d" % k, K_MATH, "GreaterEqual_IntInt", inp={"A": "@c%d.Item" % k, "B": "0"})
        g.branch("b%d" % k, "@h%d.ReturnValue" % k)
        g.n("s%d" % k, "call_self", function="CPose Sample", inp={"col": "@c%d.Item" % k, "i": "@gi.CPoseI", "j": "@gj.CPoseJ", "a": "@ga.CPoseA"})
        g.n("w%d" % k, "set", var=pb.var_name(b), cls=P_ABP, inp={"self": "@entry.abp", pb.var_name(b): "@s%d.rot" % k})
    # pelvis
    mesh = jodi_mesh(g, "gm"); g.call("tc", E_SCENECOMP, "K2_GetComponentToWorld", inp={"self": mesh}); g.get("gyt", "CPoseYawT")
    g.call("prl", K_MATH, "RLerp", inp={"A": track_get(g, "pr0", "CPoseRootRots", "@gi.CPoseI"), "B": track_get(g, "pr1", "CPoseRootRots", "@gj.CPoseJ"), "Alpha": "@ga.CPoseA", "bShortestPath": "true"})
    g.call("wr", K_MATH, "TransformRotation", inp={"T": "@gyt.CPoseYawT", "Rotation": "@prl.ReturnValue"}); g.call("lr", K_MATH, "InverseTransformRotation", inp={"T": "@tc.ReturnValue", "Rotation": "@wr.ReturnValue"})
    g.n("wpr", "set", var=pb.var_name("pelvis"), cls=P_ABP, inp={"self": "@entry.abp", pb.var_name("pelvis"): "@lr.ReturnValue"})
    g.call("ph", K_MATH, "Lerp", inp={"A": track_get(g, "ph0", "CPoseRootHeights", "@gi.CPoseI"), "B": track_get(g, "ph1", "CPoseRootHeights", "@gj.CPoseJ"), "Alpha": "@ga.CPoseA"})
    g.call("psh", K_MATH, "VLerp", inp={"A": track_get(g, "ps0", "CPoseRootShift", "@gi.CPoseI"), "B": track_get(g, "ps1", "CPoseRootShift", "@gj.CPoseJ"), "Alpha": "@ga.CPoseA"})
    g.call("pws", K_MATH, "TransformDirection", inp={"T": "@gyt.CPoseYawT", "Direction": "@psh.ReturnValue"}); g.get("gsp", "CPoseStartPelvis")
    g.call("pad", K_MATH, "Add_VectorVector", inp={"A": "@gsp.CPoseStartPelvis", "B": "@pws.ReturnValue"}); g.call("bpa", K_MATH, "BreakVector", inp={"InVec": "@pad.ReturnValue"})
    g.get("gfz", "CPoseFloorZ"); g.call("pz", K_MATH, "Add_FloatFloat", inp={"A": "@gfz.CPoseFloorZ", "B": "@ph.ReturnValue"})
    g.call("wl", K_MATH, "MakeVector", inp={"X": "@bpa.X", "Y": "@bpa.Y", "Z": "@pz.ReturnValue"}); g.call("ll", K_MATH, "InverseTransformLocation", inp={"T": "@tc.ReturnValue", "Location": "@wl.ReturnValue"})
    g.n("wpl", "set", var=pb.PELVIS_VAR, cls=P_ABP, inp={"self": "@entry.abp", pb.PELVIS_VAR: "@ll.ReturnValue"})
    g.chain("entry", "b0")
    for k in range(len(names)):
        nxt = "b%d" % (k + 1) if k + 1 < len(names) else "wpr"
        g.chain("b%d" % k, "w%d" % k, nxt); g.chain("b%d:else" % k, nxt)
    g.chain("wpr", "wpl")
    return fn("CPose Anim Write", [param("abp", "object:" + P_ABP)], graph=g)


def tab_fns(ts, tt, ui):
    """The Poses tab: sidebar entry "Custom" (under "Posture"), a tile per custom pose (its name is its key cpose:<name>), its menu."""
    W_BTN, W_PANEL, S_ITEM, T_POSE = ui.W_BTN, ui.W_PANEL, ui.S_ITEM, ui.T_POSE

    def f_cpose_tile_index():
        """The place of the custom pose a tile / key "cpose:<name>" stands for, -1 for any other name."""
        g = G(); g.set("s0", "CPoseStart", inp={"CPoseStart": "-1"}); g.call("ns", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"})
        g.call("isc", K_STR, "StartsWith", inp={"SourceString": "@ns.ReturnValue", "InPrefix": KEY_PREFIX, "SearchCase": "IgnoreCase"}); g.branch("bc", "@isc.ReturnValue")
        g.call("rc", K_STR, "RightChop", inp={"SourceString": "@ns.ReturnValue", "Count": str(len(KEY_PREFIX))}); g.n("ix", "call_self", function="CPose Index", inp={"name": "@rc.ReturnValue"})
        g.set("s1", "CPoseStart", inp={"CPoseStart": "@ix.index"}); g.get("gi", "CPoseStart"); g.link("gi.CPoseStart", "return.index")
        g.chain("entry", "s0", "bc", "ix", "s1", "return"); g.chain("bc:else", "return")
        return fn("CPose Tile Index", [param("name", "name")], [param("index", "int")], graph=g)

    def f_cpose_any_hidden():
        """For Pose Groups: a custom pose is hidden (chip "Hidden"). A variable of its own: the caller's Tmp ones stay untouched."""
        g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.set("h0", "CPoseHid", inp={"CPoseHid": "false"})
        g.foreach("fe", cp_arr(g, "pa")); g.brk("bp", S_JPOSE, "@fe.Array Element")
        g.n("ih", "call_self", function="Is Item Hidden", inp={"name": key_of(g, "k", "@bp.Name")}); g.branch("bh", "@ih.yes"); g.set("sh", "CPoseHid", inp={"CPoseHid": "true"})
        g.get("ghd", "CPoseHid"); g.link("ghd.CPoseHid", "return.hidden")
        g.chain("entry", "ld", "h0", "fe"); g.chain("fe", "bh", "sh"); g.chain("fe:Completed", "return")
        return fn("CPose Any Hidden", outputs=[param("hidden", "bool")], graph=g)

    def f_cpose_count_cats():
        """For Count Pose Cats: every custom pose counts for the sidebar entries "Custom" (GROUP) and "All" - as shown when the
        search and the chip keep it (the conditions of Add Custom Pose Tiles without the sidebar entry)."""
        g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.foreach("fe", cp_arr(g, "pa")); g.brk("bp", S_JPOSE, "@fe.Array Element")
        g.n("ih", "call_self", function="Is Item Hidden", inp={"name": key_of(g, "k", "@bp.Name")}); g.call("nh", K_MATH, "Not_PreBool", inp={"A": "@ih.yes"})
        g.get("gg", "PoseGroup"); g.call("gall", K_MATH, "EqualEqual_NameName", inp={"A": "@gg.PoseGroup", "B": "None"}); g.call("ghid", K_MATH, "EqualEqual_NameName", inp={"A": "@gg.PoseGroup", "B": "Hidden"})
        g.call("sh1", K_MATH, "BooleanAND", inp={"A": "@gall.ReturnValue", "B": "@nh.ReturnValue"}); g.call("sh2", K_MATH, "BooleanAND", inp={"A": "@ghid.ReturnValue", "B": "@ih.yes"}); g.call("show", K_MATH, "BooleanOR", inp={"A": "@sh1.ReturnValue", "B": "@sh2.ReturnValue"})
        g.get("gst", "PoseSearchText"); g.call("em", K_STR, "IsEmpty", inp={"InString": "@gst.PoseSearchText"})
        g.call("hit", K_STR, "Contains", inp={"SearchIn": "@bp.Name", "Substring": "@gst.PoseSearchText", "bUseCase": "false", "bSearchFromEnd": "false"}); g.call("srch", K_MATH, "BooleanOR", inp={"A": "@em.ReturnValue", "B": "@hit.ReturnValue"})
        g.call("ok", K_MATH, "BooleanAND", inp={"A": "@show.ReturnValue", "B": "@srch.ReturnValue"})
        g.n("b1", "call_self", function="Bump Pose Count", inp={"key": GROUP, "shown": "@ok.ReturnValue"}); g.n("b2", "call_self", function="Bump Pose Count", inp={"key": "All", "shown": "@ok.ReturnValue"})
        g.chain("entry", "ld", "fe"); g.chain("fe", "b1", "b2")
        return fn("CPose Count Cats", graph=g)

    def f_add_tiles(fav):
        """The custom poses' tiles behind the table rows' (fav: into the favourites block; count = how many, for its header).
        Shown: sidebar entry All or Custom (they are in no posture category and no playlist); chip All and not hidden, or chip
        Hidden and hidden (a mod's chip or Vanilla: none); the search text in the name. On a body without ABP_BodyScale the tiles are dim and say why."""
        g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.set("c0", "CPoseIdx", inp={"CPoseIdx": "0"})
        g.get("gcat", "PoseCat"); g.call("nocat0", K_MATH, "EqualEqual_NameName", inp={"A": "@gcat.PoseCat", "B": "None"}); g.call("cuscat", K_MATH, "EqualEqual_NameName", inp={"A": "@gcat.PoseCat", "B": GROUP}); g.call("nocat", K_MATH, "BooleanOR", inp={"A": "@nocat0.ReturnValue", "B": "@cuscat.ReturnValue"}); g.get("gplo", "PlOn"); g.call("npl", K_MATH, "Not_PreBool", inp={"A": "@gplo.PlOn"})
        g.call("pre0", K_MATH, "BooleanAND", inp={"A": "@nocat.ReturnValue", "B": "@npl.ReturnValue"}); pre = "@pre0.ReturnValue"
        if fav: g.get("gnf", "NoFavBlock"); g.call("nnf", K_MATH, "Not_PreBool", inp={"A": "@gnf.NoFavBlock"}); g.call("pre1", K_MATH, "BooleanAND", inp={"A": pre, "B": "@nnf.ReturnValue"}); pre = "@pre1.ReturnValue"
        g.branch("bpre", pre); g.foreach("fe", cp_arr(g, "pa")); g.brk("bp", S_JPOSE, "@fe.Array Element"); k = key_of(g, "k", "@bp.Name")
        g.n("ih", "call_self", function="Is Item Hidden", inp={"name": k}); g.n("isf", "call_self", function="Is Favorite", inp={"name": k}); g.call("nh", K_MATH, "Not_PreBool", inp={"A": "@ih.yes"})
        g.get("gg", "PoseGroup"); g.call("gall", K_MATH, "EqualEqual_NameName", inp={"A": "@gg.PoseGroup", "B": "None"})
        g.call("ghid", K_MATH, "EqualEqual_NameName", inp={"A": "@gg.PoseGroup", "B": "Hidden"})
        g.call("sh1", K_MATH, "BooleanAND", inp={"A": "@gall.ReturnValue", "B": "@nh.ReturnValue"}); g.call("sh2", K_MATH, "BooleanAND", inp={"A": "@ghid.ReturnValue", "B": "@ih.yes"}); g.call("show", K_MATH, "BooleanOR", inp={"A": "@sh1.ReturnValue", "B": "@sh2.ReturnValue"})
        g.get("gst", "PoseSearchText"); g.call("em", K_STR, "IsEmpty", inp={"InString": "@gst.PoseSearchText"})
        g.call("hit", K_STR, "Contains", inp={"SearchIn": "@bp.Name", "Substring": "@gst.PoseSearchText", "bUseCase": "false", "bSearchFromEnd": "false"}); g.call("srch", K_MATH, "BooleanOR", inp={"A": "@em.ReturnValue", "B": "@hit.ReturnValue"})
        g.call("ok0", K_MATH, "BooleanAND", inp={"A": "@show.ReturnValue", "B": "@srch.ReturnValue"}); ok = "@ok0.ReturnValue"
        if fav: g.call("ok1", K_MATH, "BooleanAND", inp={"A": ok, "B": "@isf.yes"}); ok = "@ok1.ReturnValue"
        g.branch("bok", ok)
        g.make("mi", S_ITEM, Name=k, DisplayName="@bp.Name", Icon=T_POSE)
        g.get("gcp", "CPose"); g.call("sel", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@bp.Name"})
        g.get("gsa", "ScaleActive"); g.call("dim", K_MATH, "Not_PreBool", inp={"A": "@gsa.ScaleActive"})
        g.call("tc1", K_STR, "Concat_StrStr", inp={"A": ts(g, "tco", "Tip_ConvertedOnly"), "B": "\n\n"}); g.call("tc2", K_STR, "Concat_StrStr", inp={"A": "@tc1.ReturnValue", "B": ts(g, "tcp", "Tip_CPose")})
        g.call("tsel", K_MATH, "SelectString", inp={"A": ts(g, "tcp2", "Tip_CPose"), "B": "@tc2.ReturnValue", "bPickA": "@gsa.ScaleActive"});
        # animated pose (Frames > 1): "Animated, %s s" (Frames / Rate, one decimal; Rate <= 0 never divides) under the usual tip
        g.call("isan", K_MATH, "Greater_IntInt", inp={"A": "@bp.Frames", "B": "1"}); g.call("frf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@bp.Frames"})
        g.call("rpos", K_MATH, "Greater_FloatFloat", inp={"A": "@bp.Rate", "B": "0.0"}); g.call("rsafe", K_MATH, "Max", inp={"A": "@bp.Rate", "B": "0.001"})
        g.call("dvs", K_MATH, "Divide_FloatFloat", inp={"A": "@frf.ReturnValue", "B": "@rsafe.ReturnValue"}); g.call("secs", K_MATH, "SelectFloat", inp={"A": "@dvs.ReturnValue", "B": "0.0", "bPickA": "@rpos.ReturnValue"})
        g.call("sft", K_TXT, "Conv_FloatToText", inp={"Value": "@secs.ReturnValue", "RoundingMode": "HalfToEven", "bAlwaysSign": "false", "bUseGrouping": "false", "MinimumIntegralDigits": "1", "MaximumIntegralDigits": "324", "MinimumFractionalDigits": "1", "MaximumFractionalDigits": "1"})
        g.call("sfs", K_TXT, "Conv_TextToString", inp={"InText": "@sft.ReturnValue"})
        g.call("arp", K_STR, "Replace", inp={"SourceString": ts(g, "tan", "Tip_CPoseAnim"), "From": "%s", "To": "@sfs.ReturnValue", "SearchCase": "CaseSensitive"})
        g.call("ac1", K_STR, "Concat_StrStr", inp={"A": "\n", "B": "@arp.ReturnValue"}); g.call("asel", K_MATH, "SelectString", inp={"A": "@ac1.ReturnValue", "B": "", "bPickA": "@isan.ReturnValue"})
        g.call("tfull", K_STR, "Concat_StrStr", inp={"A": "@tsel.ReturnValue", "B": "@asel.ReturnValue"})
        g.call("tip", K_TXT, "Conv_StringToText", inp={"InString": "@tfull.ReturnValue"})
        tile = ui.look_tile(g, "t", "@mi.S_ClothesItem", "@sel.ReturnValue", "true", "Add Pose Fav" if fav else "Add Pose", "@tip.ReturnValue", fav_pin="@isf.yes", dim_pin="@dim.ReturnValue")
        g.call("sam", ui.W_BTN, "Set Anim Mark", inp={"self": "@t.AsW_ClothesButton", "on": "@isan.ReturnValue"})   # the loop arrows only on an animated pose
        g.get("gpt", "PoseTiles"); g.call("apt", K_ARR, "Array_Add", inp={"TargetArray": "@gpt.PoseTiles", "NewItem": "@t.AsW_ClothesButton"})   # Refresh Pose Marks
        g.get("gn", "CPoseIdx"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gn.CPoseIdx", "B": "1"}); g.set("sn", "CPoseIdx", inp={"CPoseIdx": "@inc.ReturnValue"})
        g.get("gc", "CPoseIdx"); g.link("gc.CPoseIdx", "return.count")
        g.chain("entry", "ld", "c0", "bpre", "fe"); g.chain("fe", "bok", *tile, "sam", "apt", "sn"); g.chain("fe:Completed", "return"); g.chain("bpre:else", "return")
        return fn("Add Custom Pose Fav Tiles" if fav else "Add Custom Pose Tiles", outputs=[param("count", "int")], graph=g)

    def f_custom_pose_clicked():
        """A custom pose's tile: the running one blends out, any other starts (also one that is blending out). A body without
        ABP_BodyScale: nothing."""
        g = G(); g.get("gsa", "ScaleActive"); g.branch("bsa", "@gsa.ScaleActive"); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"})
        g.set("si", "TmpI", inp={"TmpI": "@ix.index"}); g.get("gi", "TmpI"); g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi.TmpI", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
        g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@gi.TmpI"}); g.brk("bp", S_JPOSE, "@ge.Item")
        g.get("gcp", "CPose"); g.call("same", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@bp.Name"}); g.get("gfd", "CPoseFade"); g.call("in_", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gfd.CPoseFade", "B": "0"})
        g.call("run", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@in_.ReturnValue"}); g.branch("br", "@run.ReturnValue")
        g.n("stop", "call_self", function="Stop Custom Pose"); g.n("start", "call_self", function="Start Custom Pose", inp={"name": "@bp.Name"})
        g.chain("entry", "bsa", "ix", "si", "bf", "br", "stop"); g.chain("br:else", "start")
        return fn("Custom Pose Clicked", [param("name", "name")], graph=g)

    def f_cpose_refresh_tab():
        """After the list or a mark changed: the Poses page, if open, with its sidebar and chips. The sidebar entry "Custom" chosen and
        no custom pose left: back to All; the chip "Hidden" chosen and nothing hidden any more: back to All."""
        g = G(); g.get("gpg", "Page"); g.call("isp", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Poses"}); g.branch("bp", "@isp.ReturnValue")
        g.n("ld", "call_self", function="Load Pose Save"); g.call("len", K_ARR, "Array_Length", inp={"TargetArray": cp_arr(g, "pl")}); g.call("none", K_MATH, "EqualEqual_IntInt", inp={"A": "@len.ReturnValue", "B": "0"})
        g.get("gcat", "PoseCat"); g.call("isc", K_MATH, "EqualEqual_NameName", inp={"A": "@gcat.PoseCat", "B": GROUP}); g.call("gone", K_MATH, "BooleanAND", inp={"A": "@none.ReturnValue", "B": "@isc.ReturnValue"}); g.branch("bz", "@gone.ReturnValue")
        g.set("sz", "PoseCat", inp={"PoseCat": "None"})
        g.n("col", "call_self", function="Collect Pose Rows"); g.n("pg", "call_self", function="Pose Groups"); g.get("gg", "PoseGroup")
        g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@pg.groups", "ItemToFind": "@gg.PoseGroup"}); g.call("all", K_MATH, "EqualEqual_NameName", inp={"A": "@gg.PoseGroup", "B": "None"})
        g.call("keep", K_MATH, "BooleanOR", inp={"A": "@has.ReturnValue", "B": "@all.ReturnValue"}); g.branch("bk", "@keep.ReturnValue"); g.set("sg", "PoseGroup", inp={"PoseGroup": "None"})
        g.n("rs", "call_self", function="Rebuild Pose Cats"); g.n("rc", "call_self", function="Rebuild Pose Chips"); g.n("rl", "call_self", function="Rebuild Poses")
        g.chain("entry", "bp", "ld", "bz", "sz", "col"); g.chain("bz:else", "col"); g.chain("col", "pg", "bk", "rs", "rc", "rl"); g.chain("bk:else", "sg", "rs")
        return fn("CPose Refresh Tab", graph=g)

    def f_toggle_mark(fn_name, list_var):
        """Favourite / hidden mark of a custom pose's tile (its name is the key)."""
        g = G(); g.get("gl", list_var); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gl." + list_var, "Item": "@entry.name"}); g.branch("b", "@rm.ReturnValue")
        g.get("gl2", list_var); g.call("add", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gl2." + list_var, "NewItem": "@entry.name"})
        g.n("sv", "call_self", function="Save Settings"); g.n("rt", "call_self", function="CPose Refresh Tab")
        g.chain("entry", "rm", "b", "sv"); g.chain("b:else", "add", "sv"); g.chain("sv", "rt")
        return fn(fn_name, [param("name", "name")], graph=g)

    def f_on_cpose_context():
        def pre(g):
            g.set("sci", "ContextItem", inp={"ContextItem": "@entry.name"}); g.set("sok", "ContextOriginKind", inp={"ContextOriginKind": "pose"})
            g.n("isf", "call_self", function="Is Favorite", inp={"name": "@entry.name"}); g.call("fs", K_MATH, "SelectString", inp={"A": ts(g, "fr", "Menu_FavRemove"), "B": ts(g, "fa", "Menu_FavAdd"), "bPickA": "@isf.yes"})
            g.call("ft", K_TXT, "Conv_StringToText", inp={"InString": "@fs.ReturnValue"})
            g.n("ihd", "call_self", function="Is Item Hidden", inp={"name": "@entry.name"}); g.call("hs", K_MATH, "SelectString", inp={"A": ts(g, "hu", "Menu_Unhide"), "B": ts(g, "hh", "Menu_Hide"), "bPickA": "@ihd.yes"})
            g.call("ht", K_TXT, "Conv_StringToText", inp={"InString": "@hs.ReturnValue"})
            # an animated pose with a partner: "Partner: on / off" (posepartner.py; its switch, on by default)
            g.n("pms", "call_self", function="CPose Partner Menu State", inp={"name": "@entry.name"})
            g.call("pss", K_MATH, "SelectString", inp={"A": ts(g, "pon", "Menu_CPosePartnerOn"), "B": ts(g, "poff", "Menu_CPosePartnerOff"), "bPickA": "@pms.on"})
            g.call("pst", K_TXT, "Conv_StringToText", inp={"InString": "@pss.ReturnValue"}); return ["sci", "sok", "pms"]
        g = ui.simple_menu("On CPose Context", [("CPoseFav", "@ft.ReturnValue"), ("CPoseHide", "@ht.ReturnValue"), ("CPosePartner", "@pst.ReturnValue"), ("CPoseRename", "Menu_Rename"), ("CPoseDelete", "Menu_Delete"), ("CPoseExport", "Menu_Export"), ("Cancel", "Menu_Cancel")], pre,
                           cond={"CPosePartner": "@pms.has"})
        return fn("On CPose Context", [param("name", "name")], graph=g)

    def f_pose_tile_context():
        """A right click on a tile of the Poses page: a custom pose has its own menu."""
        g = G(); g.call("ns", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.call("isc", K_STR, "StartsWith", inp={"SourceString": "@ns.ReturnValue", "InPrefix": KEY_PREFIX, "SearchCase": "IgnoreCase"}); g.branch("bc", "@isc.ReturnValue")
        g.n("cm", "call_self", function="On CPose Context", inp={"name": "@entry.name"}); g.n("pm", "call_self", function="On Pose Context", inp={"name": "@entry.name"})
        g.chain("entry", "bc", "cm"); g.chain("bc:else", "pm"); return fn("Pose Tile Context", [param("name", "name")], graph=g)

    def f_ask_rename_cpose():
        """Menu "Rename": the text field on the tile last clicked, with the pose's name (Finish Item Rename hands the text to CPose Finish Rename)."""
        g = G(); g.get("glb", "LastButton"); g.cast("cb", W_BTN, "@glb.LastButton"); g.call("cv", K_SYS, "IsValid", inp={"Object": "@cb.AsW_ClothesButton"}); g.branch("bv", "@cv.ReturnValue")
        g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"}); g.set("si", "TmpI", inp={"TmpI": "@ix.index"}); g.get("gi", "TmpI")
        g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi.TmpI", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
        g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@gi.TmpI"}); g.brk("bp", S_JPOSE, "@ge.Item")
        g.get("glb2", "LastButton"); g.set("srt", "RenameTile", inp={"RenameTile": "@glb2.LastButton"}); g.call("br", W_BTN, "Begin Rename", inp={"self": "@cb.AsW_ClothesButton", "current": "@bp.Name"})
        g.chain("entry", "bv", "ix", "si", "bf", "srt", "br"); return fn("Ask Rename CPose", [param("name", "name")], graph=g)

    def f_cpose_finish_rename():
        """Enter in the tile's rename field: the new name (trimmed; empty or unchanged: nothing) - one another pose has is refused with a notice."""
        g = G(); nm = trimmed(g, "tr", "@entry.text"); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"}); g.set("si", "TmpI", inp={"TmpI": "@ix.index"})
        g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("bemp", "@emp.ReturnValue"); g.get("gi", "TmpI")
        g.n("rn", "call_self", function="Rename Custom Pose", inp={"index": "@gi.TmpI", "name": nm}); g.branch("bok", "@rn.ok")
        g.n("pn", "call_self", function="Pop Notice", inp={"content": tt(g, "tk", "Msg_CPoseNameTaken")}); g.n("rt", "call_self", function="CPose Refresh Tab")
        g.chain("entry", "ix", "si", "bemp", "rt"); g.chain("bemp:else", "rn", "bok", "rt"); g.chain("bok:else", "pn", "rt")
        return fn("CPose Finish Rename", [param("name", "name"), param("text", "string")], graph=g)

    def f_ask_delete_cpose():
        """Menu "Delete": a second menu that names the pose, as for drawers and playlists. A fresh menu widget: this runs in the
        click on a row of the first menu, where the old widget cannot be put on screen again (fol_menu_open; the reused one of
        simple_menu never showed - play test 2026-11-23: "delete does nothing")."""
        g = G(); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"}); g.set("si", "TmpI", inp={"TmpI": "@ix.index"}); g.get("gi", "TmpI")
        g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi.TmpI", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
        g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@gi.TmpI"}); g.brk("bp", S_JPOSE, "@ge.Item")
        g.call("rp", K_STR, "Replace", inp={"SourceString": ts(g, "dy", "Playlist_DeleteYes"), "From": "%s", "To": "@bp.Name", "SearchCase": "CaseSensitive"}); g.call("dt", K_TXT, "Conv_StringToText", inp={"InString": "@rp.ReturnValue"})
        g.set("sci", "ContextItem", inp={"ContextItem": "@entry.name"})
        head, tail = ui.fol_menu_open(g, "q", fresh=True); rows = ui.menu_row(g, 0, "CPoseDeleteYes", "@dt.ReturnValue") + ui.menu_row(g, 1, "Cancel", tt(g, "qn", "Menu_Cancel")); show = ui.fol_menu_show(g, "qv")
        g.chain("entry", "ix", "si", "bf", "sci", head); g.chain(tail, *rows, show)
        return fn("Ask Delete CPose", [param("name", "name")], graph=g)

    def f_delete_cpose_tile():
        g = G(); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"}); g.set("si", "TmpI", inp={"TmpI": "@ix.index"}); g.get("gi", "TmpI")
        g.n("del", "call_self", function="Delete Custom Pose", inp={"index": "@gi.TmpI"}); g.n("rt", "call_self", function="CPose Refresh Tab")
        g.chain("entry", "ix", "si", "del", "rt"); return fn("Delete CPose Tile", [param("name", "name")], graph=g)

    return [f_cpose_tile_index(), f_cpose_any_hidden(), f_cpose_count_cats(), f_add_tiles(True), f_add_tiles(False), f_custom_pose_clicked(), f_cpose_refresh_tab(),
            f_toggle_mark("Toggle CPose Favorite", "Favorites"), f_toggle_mark("Toggle CPose Hidden", "HiddenItems"), f_on_cpose_context(), f_pose_tile_context(),
            f_ask_rename_cpose(), f_cpose_finish_rename(), f_ask_delete_cpose(), f_delete_cpose_tile()]


def share_fns(ui):
    """Sharing as JSON: kind "pose" (share_format.JPOSE_SCHEMA). The import is in gen_manager_ui's share_import_part2."""
    def f_share_add_pose():
        """The custom pose at `index` as an entry of the document: no references (a pose belongs to no mod)."""
        g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@entry.index"})
        g.set("st", "CPoseTmp", inp={"CPoseTmp": "@ge.Item"}); g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp"); rs = ui.ref_start(g)
        h, t = ui.share_entry_head(g, "pose", "@bp.Name"); g.n("w", "call_self", function="Sh W JPose", inp={"v": "@gt.CPoseTmp"}); h2, t2 = ui.share_entry_refs(g)
        g.chain("entry", "ld", "st", rs, h); g.chain(t, "w", h2)
        return fn("Share Add Pose", [param("index", "int")], graph=g)

    def f_share_export_pose():
        """Menu "Export" on a custom pose's tile: the share window with this one pose."""
        g = G(); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"}); g.set("si", "TmpI", inp={"TmpI": "@ix.index"}); g.get("gi", "TmpI")
        g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi.TmpI", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
        g.n("b", "call_self", function="Share Begin"); g.n("a", "call_self", function="Share Add Pose", inp={"index": "@gi.TmpI"}); g.n("e", "call_self", function="Share End")
        g.n("o", "call_self", function="Open Share Export", inp={"text": "@e.text"}); g.chain("entry", "ix", "si", "bf", "b", "a", "e", "o")
        return fn("Share Export Pose", [param("name", "name")], graph=g)

    return [f_share_add_pose(), f_share_export_pose(), f_share_pose_same()]


CMP_UNROLL = 8      # elements compared per loop pass
CMP_TOL = "0.005"   # half the last written decimal: what the text comparison (2 decimals) would call equal


def f_share_pose_same():
    """Share Drop Existing for kind pose: is the text's pose at `index` (ShPoses) one saved here already? Without writing a minute as text
    (2 x 111 600 rotators took 1.6 s and the editor's runaway guard): the saved pose of the same name (ShPoseIdx, exact name) is copied
    once into CPoseCmpA, the text's into CPoseCmpB. Shape first (Frames, Rate, Loop, the lengths of every list, the partner's kind and
    lists): any difference -> not the same, nothing written. Animated (Frames > 1): the frame lists element by element (tolerance
    CMP_TOL, first difference ends it), the rest as text without them. A still pose: as text, as before."""
    g = G(); g.set("s0", "CPoseSame", inp={"CPoseSame": "false"})
    g.get("gs", "ShPoses"); g.call("gb", K_ARR, "Array_Get", inp={"TargetArray": "@gs.ShPoses", "Index": "@entry.index"}); g.set("sb", "CPoseCmpB", inp={"CPoseCmpB": "@gb.Item"})
    g.get("gvB", "CPoseCmpB"); g.brk("jB", S_JPOSE, "@gvB.CPoseCmpB"); g.get("gm", "ShPoseIdx"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gm.ShPoseIdx", "Key": "@jB.Name"}); g.branch("bf", "@mf.ReturnValue")
    g.call("ga", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@mf.Value"}); g.set("sa", "CPoseCmpA", inp={"CPoseCmpA": "@ga.Item"})
    g.get("gvA", "CPoseCmpA"); g.brk("jA", S_JPOSE, "@gvA.CPoseCmpA"); g.brk("jpA", S_POSEPARTNER, "@jA.Partner"); g.brk("jpB", S_POSEPARTNER, "@jB.Partner")
    conds = []
    def c(i, fnn, a, b, **extra):
        g.call(i, K_STR if fnn == "EqualEqual_StrStr" else K_MATH, fnn, inp=dict({"A": a, "B": b}, **extra)); conds.append("@%s.ReturnValue" % i)
    c("cn", "EqualEqual_StrStr", "@jA.Name", "@jB.Name"); c("cf", "EqualEqual_IntInt", "@jA.Frames", "@jB.Frames"); c("cr", "NearlyEqual_FloatFloat", "@jA.Rate", "@jB.Rate", ErrorTolerance=CMP_TOL)
    c("cl", "EqualEqual_BoolBool", "@jA.Loop", "@jB.Loop"); c("ck", "EqualEqual_StrStr", "@jpA.Kind", "@jpB.Kind")
    for i, (S, f) in enumerate([("", f) for f in ("Bones", "Rot", "RootRots", "RootHeights", "RootShift", "Props")] + [("P", "Rot"), ("P", "Offset")]):
        g.call("la%d" % i, K_ARR, "Array_Length", inp={"TargetArray": "@j%sA.%s" % (S.lower(), f)}); g.call("lb%d" % i, K_ARR, "Array_Length", inp={"TargetArray": "@j%sB.%s" % (S.lower(), f)})
        c("cz%d" % i, "EqualEqual_IntInt", "@la%d.ReturnValue" % i, "@lb%d.ReturnValue" % i)
    ok = conds[0]
    for i, x in enumerate(conds[1:]):
        g.call("and%d" % i, K_MATH, "BooleanAND", inp={"A": ok, "B": x}); ok = "@and%d.ReturnValue" % i
    g.branch("bs", ok); g.set("s1", "CPoseSame", inp={"CPoseSame": "true"})
    g.call("an", K_MATH, "Greater_IntInt", inp={"A": "@jA.Frames", "B": "1"}); g.branch("ban", "@an.ReturnValue")
    # the frame lists, element by element: copied once into CPoseCmp*A / *B, read with Array_Get; a difference clears CPoseSame and breaks
    steps = []
    LISTS = [("RA", "RB", "", "Rot", "rot"), ("RA", "RB", "", "RootRots", "rot"), ("FA", "FB", "", "RootHeights", "float"), ("VA", "VB", "", "RootShift", "vec"),
             ("RA", "RB", "P", "Rot", "rot"), ("RA", "RB", "P", "RootRots", "rot"), ("FA", "FB", "P", "RootHeights", "float"), ("TA", "TB", "P", "Offset", "tf")]
    for i, (va, vb, S, f, kind) in enumerate(LISTS):
        p = "e%d_" % i; VA, VB = "CPoseCmp" + va, "CPoseCmp" + vb
        g.get(p + "gs", "CPoseSame"); g.branch(p + "bs", "@%sgs.CPoseSame" % p)
        g.set(p + "ca", VA, inp={VA: "@j%sA.%s" % (S.lower(), f)}); g.set(p + "cb", VB, inp={VB: "@j%sB.%s" % (S.lower(), f)})
        g.get(p + "gl", VA); g.call(p + "ln", K_ARR, "Array_Length", inp={"TargetArray": "@%sgl.%s" % (p, VA)}); g.call(p + "lm", K_MATH, "Subtract_IntInt", inp={"A": "@%sln.ReturnValue" % p, "B": "1"})
        g.call(p + "ne", K_MATH, "Greater_IntInt", inp={"A": "@%sln.ReturnValue" % p, "B": "0"}); g.branch(p + "bne", "@%sne.ReturnValue" % p)
        g.call(p + "lu", K_MATH, "Divide_IntInt", inp={"A": "@%slm.ReturnValue" % p, "B": str(CMP_UNROLL)})
        g.n(p + "fl", "macro", name="ForLoopWithBreak", inp={"First Index": "0", "Last Index": "@%slu.ReturnValue" % p})
        g.call(p + "i0", K_MATH, "Multiply_IntInt", inp={"A": "@%sfl.Index" % p, "B": str(CMP_UNROLL)}); ok = None
        for k in range(CMP_UNROLL):   # CMP_UNROLL elements per loop pass (the last index repeated past the end): the editor's runaway guard counts loop steps
            q = "%su%d" % (p, k)
            g.call(q + "a", K_MATH, "Add_IntInt", inp={"A": "@%si0.ReturnValue" % p, "B": str(k)}); g.call(q + "m", K_MATH, "Min", inp={"A": "@%sa.ReturnValue" % q, "B": "@%slm.ReturnValue" % p})
            g.get(q + "ga", VA); g.call(q + "xa", K_ARR, "Array_Get", inp={"TargetArray": "@%sga.%s" % (q, VA), "Index": "@%sm.ReturnValue" % q})
            g.get(q + "gb", VB); g.call(q + "xb", K_ARR, "Array_Get", inp={"TargetArray": "@%sgb.%s" % (q, VB), "Index": "@%sm.ReturnValue" % q})
            X, Y = "@%sxa.Item" % q, "@%sxb.Item" % q
            if kind == "rot": g.call(q + "eq", K_MATH, "EqualEqual_RotatorRotator", inp={"A": X, "B": Y, "ErrorTolerance": CMP_TOL})
            elif kind == "float": g.call(q + "eq", K_MATH, "NearlyEqual_FloatFloat", inp={"A": X, "B": Y, "ErrorTolerance": CMP_TOL})
            elif kind == "vec": g.call(q + "eq", K_MATH, "EqualEqual_VectorVector", inp={"A": X, "B": Y, "ErrorTolerance": CMP_TOL})
            else: g.call(q + "eq", K_MATH, "NearlyEqual_TransformTransform", inp={"A": X, "B": Y, "LocationTolerance": CMP_TOL, "RotationTolerance": CMP_TOL, "Scale3DTolerance": "0.0005"})
            if ok is None: ok = "@%seq.ReturnValue" % q
            else: g.call(q + "and", K_MATH, "BooleanAND", inp={"A": ok, "B": "@%seq.ReturnValue" % q}); ok = "@%sand.ReturnValue" % q
        g.call(p + "eq", K_MATH, "BooleanAND", inp={"A": ok, "B": "true"})
        g.branch(p + "be", "@%seq.ReturnValue" % p); g.set(p + "no", "CPoseSame", inp={"CPoseSame": "false"})
        g.get(p + "ca0", VA); g.call(p + "c1", K_ARR, "Array_Clear", inp={"TargetArray": "@%sca0.%s" % (p, VA)}); g.get(p + "cb0", VB); g.call(p + "c2", K_ARR, "Array_Clear", inp={"TargetArray": "@%scb0.%s" % (p, VB)})
        g.chain(p + "bs", p + "ca", p + "cb", p + "bne", p + "fl"); g.chain(p + "bne:else", p + "c1"); g.chain(p + "fl", p + "be"); g.chain(p + "be:else", p + "no", p + "fl:Break"); g.chain(p + "fl:Completed", p + "c1", p + "c2")
        steps.append((p + "bs", p + "c2", p + "bs:else"))
    # the rest as text: both without their frame lists (the name is the same already)
    def stripped(q, src, P):
        g.make(q + "pt", S_POSEPARTNER, Kind="@%s.Kind" % P, Meshes="@%s.Meshes" % P, Props="@%s.Props" % P, Bones="@%s.Bones" % P)
        return g.make(q + "mk", S_JPOSE, Name="@%s.Name" % src, Bones="@%s.Bones" % src, RootRot="@%s.RootRot" % src, RootHeight="@%s.RootHeight" % src,
                      GazeSide="@%s.GazeSide" % src, GazeUp="@%s.GazeUp" % src, HasGaze="@%s.HasGaze" % src, Frames="@%s.Frames" % src, Rate="@%s.Rate" % src,
                      Loop="@%s.Loop" % src, Props="@%s.Props" % src, Partner="@%spt.S_PosePartner" % q)
    stripped("ta", "jA", "jpA"); stripped("tb", "jB", "jpB")
    def text_cmp(q, pa, pb):
        """CPoseSame = (pa as text == pb as text). Returns (head, tail)."""
        g.get(q + "o0", "ShOut"); g.call(q + "x0", K_ARR, "Array_Clear", inp={"TargetArray": "@%so0.ShOut" % q}); g.n(q + "wa", "call_self", function="Sh W JPose", inp={"v": pa})
        g.get(q + "o1", "ShOut"); g.call(q + "ja", K_STR, "JoinStringArray", inp={"SourceArray": "@%so1.ShOut" % q, "Separator": ""}); g.set(q + "sa", "CPoseCanA", inp={"CPoseCanA": "@%sja.ReturnValue" % q})
        g.get(q + "o2", "ShOut"); g.call(q + "x1", K_ARR, "Array_Clear", inp={"TargetArray": "@%so2.ShOut" % q}); g.n(q + "wb", "call_self", function="Sh W JPose", inp={"v": pb})
        g.get(q + "o3", "ShOut"); g.call(q + "jb", K_STR, "JoinStringArray", inp={"SourceArray": "@%so3.ShOut" % q, "Separator": ""}); g.get(q + "gca", "CPoseCanA")
        g.call(q + "eq", K_STR, "EqualEqual_StrStr", inp={"A": "@%sgca.CPoseCanA" % q, "B": "@%sjb.ReturnValue" % q}); g.set(q + "se", "CPoseSame", inp={"CPoseSame": "@%seq.ReturnValue" % q})
        g.get(q + "o4", "ShOut"); g.call(q + "x2", K_ARR, "Array_Clear", inp={"TargetArray": "@%so4.ShOut" % q})
        g.chain(q + "x0", q + "wa", q + "sa", q + "x1", q + "wb", q + "se", q + "x2"); return q + "x0", q + "x2"
    th, tt = text_cmp("t_", "@tamk.S_JodiPose", "@tbmk.S_JodiPose"); g.get("gsf", "CPoseSame"); g.branch("bsf", "@gsf.CPoseSame")
    sh, st = text_cmp("u_", "@gvA.CPoseCmpA", "@gvB.CPoseCmpB")
    g.get("rs", "CPoseSame"); g.link("rs.CPoseSame", "return.same")
    g.chain("entry", "s0", "sb", "bf", "sa", "bs", "s1", "ban", steps[0][0]); g.chain("bf:else", "return"); g.chain("bs:else", "return"); g.chain("ban:else", sh); g.chain(st, "return")
    for (h, t, skip), nxt in zip(steps, [s_[0] for s_ in steps[1:]] + ["bsf"]):
        g.chain(t, nxt); g.chain(skip, nxt)
    g.chain("bsf", th); g.chain(tt, "return"); g.chain("bsf:else", "return")
    return fn("Share Pose Same", [param("index", "int")], [param("same", "bool")], graph=g)


def share_import(g, imp_name, imp_count):
    """For gen_manager_ui's share_import_part2: the poses of the text (ShPoses) into the list, every field (animated ones too). Each is copied
    once into CPoseImp (a pure Array_Get of the loop would copy the whole pose - a minute: 111 600 rotators - for every field read), named
    (a name a custom pose has already gets a number; the same pose exactly was dropped before, Share Drop Existing) and checked with
    CPose Check: anything but 0 is left out and counted as ShImpN["posebad"]. A text from AltUI 3.2 has Frames 0: a still pose, checked as
    before (bones x rotations). Returns (head, tail)."""
    import share_format as sf
    g.n("p2_ld", "call_self", function="Load Pose Save"); g.get("p2_g", "ShPoses"); g.foreach("p2_fe", "@p2_g.ShPoses")
    g.set("p2_cp", "CPoseImp", inp={"CPoseImp": "@p2_fe.Array Element"}); g.get("p2_gi", "CPoseImp"); g.brk("p2_b", S_JPOSE, "@p2_gi.CPoseImp")
    nm = imp_name(g, "p2_nm", "@p2_b.Name", "Pose"); g.n("p2_un", "call_self", function="Unique CPose Name", inp={"name": nm})
    g.make("p2_mk", S_JPOSE, Name="@p2_un.unique", **{f: "@p2_b." + f for f, _ in sf.JPOSE_SCHEMA}); g.set("p2_sm", "CPoseImp", inp={"CPoseImp": "@p2_mk." + SN})
    g.get("p2_gm", "CPoseImp"); g.n("p2_chk", "call_self", function="CPose Check", inp={"pose": "@p2_gm.CPoseImp"})
    g.call("p2_ne", K_MATH, "NotEqual_IntInt", inp={"A": "@p2_chk.code", "B": "0"}); g.branch("p2_bv", "@p2_ne.ReturnValue")
    g.get("p2_gs", "CPoseImp"); g.n("p2_st", "call_self", function="Store Custom Pose", inp={"pose": "@p2_gs.CPoseImp"}); c = imp_count(g, "p2_c", "pose"); cb = imp_count(g, "p2_cb", "posebad")
    g.chain("p2_ld", "p2_fe"); g.chain("p2_fe", "p2_cp", "p2_un", "p2_sm", "p2_chk", "p2_bv", cb); g.chain("p2_bv:else", "p2_st", c)
    return "p2_ld", "p2_fe:Completed"


def f_save_pose():
    """BPI_AltUIPoses.Save Pose: a pose a mod hands over goes onto the Poses page, Custom. CPose Check first (anything but 0: Result 2, nothing
    stored, Name empty); without Replace a taken name becomes "<name> 2" ... (Unique CPose Name), with Replace the pose of that name is
    overwritten (Result 1), else Result 0. Name = the name it was stored under. Store Custom Pose does the rest (a still pose keeps only POSE_BONES)."""
    g = G(); g.n("chk", "call_self", function="CPose Check", inp={"pose": "@entry.Pose"}); g.call("ne", K_MATH, "NotEqual_IntInt", inp={"A": "@chk.code", "B": "0"}); g.branch("bbad", "@ne.ReturnValue")
    g.set("bn", "CPoseStr", inp={"CPoseStr": ""}); g.set("br", "CPoseChk", inp={"CPoseChk": "2"})
    g.brk("bi", S_JPOSE, "@entry.Pose"); nm = trimmed(g, "tr", "@bi.Name"); g.n("un", "call_self", function="Unique CPose Name", inp={"name": nm})
    g.call("sel", K_MATH, "SelectString", inp={"A": nm, "B": "@un.unique", "bPickA": "@entry.Replace"})
    g.make("mk", S_JPOSE, Name="@sel.ReturnValue", Bones="@bi.Bones", Rot="@bi.Rot", RootRot="@bi.RootRot", RootHeight="@bi.RootHeight", GazeSide="@bi.GazeSide", GazeUp="@bi.GazeUp",
           HasGaze="@bi.HasGaze", Frames="@bi.Frames", Rate="@bi.Rate", Loop="@bi.Loop", RootRots="@bi.RootRots", RootHeights="@bi.RootHeights", RootShift="@bi.RootShift", Props="@bi.Props", Partner="@bi.Partner")
    g.n("st", "call_self", function="Store Custom Pose", inp={"pose": "@mk." + SN}); g.call("ri", K_MATH, "Conv_BoolToInt", inp={"InBool": "@st.replaced"})
    g.set("sn", "CPoseStr", inp={"CPoseStr": "@sel.ReturnValue"}); g.set("sr", "CPoseChk", inp={"CPoseChk": "@ri.ReturnValue"}); g.n("rt", "call_self", function="CPose Refresh Tab")
    g.get("gn", "CPoseStr"); g.get("gr", "CPoseChk"); g.link("gn.CPoseStr", "return.Name"); g.link("gr.CPoseChk", "return.Result")
    g.chain("entry", "chk", "bbad", "bn", "br", "return"); g.chain("bbad:else", "un", "st", "sn", "sr", "rt", "return")
    return fn("Save Pose", [param("Pose", "struct:" + S_JPOSE), param("Replace", "bool")], [param("Name", "string"), param("Result", "int")], graph=g)


def f_play_pose():
    """BPI_AltUIPoses.Play Pose: like a click on the tile (Start Custom Pose). Ok: that pose is the one running afterwards (a body without
    ABP_BodyScale, a dead or hidden Jodi, an unknown name: false)."""
    g = G(); g.n("st", "call_self", function="Start Custom Pose", inp={"name": "@entry.Name"}); g.get("gc", "CPose")
    g.call("same", K_STR, "EqualEqual_StriStri", inp={"A": "@gc.CPose", "B": "@entry.Name"}); g.call("emp", K_STR, "IsEmpty", inp={"InString": "@gc.CPose"}); g.call("ne", K_MATH, "Not_PreBool", inp={"A": "@emp.ReturnValue"})
    g.call("ok", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@ne.ReturnValue"}); g.link("ok.ReturnValue", "return.Ok")
    g.chain("entry", "st", "return")
    return fn("Play Pose", [param("Name", "string")], [param("Ok", "bool")], graph=g)


POSE_VERSION = 3


def f_pose_version():
    """BPI_AltUIPoses.Pose Version: the state of the interface; newer fields are asked for through it. 1: Save / Play / Stop Pose (AltUI 3.3);
    2: Record Pose / Stop Recording / Recording State (2026-12-15);
    3: ABP_BodyScale has the hold block for other mods (AHoldLegs / AHoldUpper / AHoldArmR, hold_legs.py; 2026-12-18)."""
    g = G()
    g.link(g.lit_int("v", str(POSE_VERSION))[1:], "return.Version"); g.chain("entry", "return")
    return fn("Pose Version", outputs=[param("Version", "int")], graph=g)


def iface_events(g):
    """The interface function without outputs is an event of the manager's event graph: Stop Pose ends the running pose like the Stop pose button."""
    g.event("ipst", BPI_POSES, "Stop Pose"); g.n("ipst_c", "call_self", function="Stop Pose Now"); g.chain("ipst", "ipst_c")


MENU_ACTIONS = [("CPoseFav", "Toggle CPose Favorite", "ContextItem"), ("CPoseHide", "Toggle CPose Hidden", "ContextItem"), ("CPoseRename", "Ask Rename CPose", "ContextItem"),
                ("CPoseDelete", "Ask Delete CPose", "ContextItem"), ("CPoseDeleteYes", "Delete CPose Tile", "ContextItem"), ("CPoseExport", "Share Export Pose", "ContextItem"),
                ("CPosePartner", "Toggle CPose Partner", "ContextItem")]


# The recorder (spec 2026-12-11 Teil 3, 2026-12-15): records what Jodi's mesh does, REC_RATE frames a second of game time (also with the
# panel closed), into an animated custom pose (Save Pose). Mods start it through BPI_AltUIPoses (Record Pose / Stop Recording /
# Recording State); it is always built, its tick costs one bool check per frame while idle.
# The player records too (owner, 2026-12-16): the burger menu at the right of the Poses tab's status bar (Pose Tools Menu) has "Start
# recording", "Start recording with zombie", "Stop recording" and the length (CPRecSecs, a setting; 0 = never set -> REC_SECONDS); the
# quick menu has the three as well. They go through the interface as a mod would; their notices are translated.
# ALTUI_POSEREC=1 at generation time (test builds only, never in a release) adds one more row to that menu: "Rec, take" (Record Pose with
# SaveWhenDone false, the pose then taken by "Stop recording") and English details in the notices.
POSEREC = os.environ.get("ALTUI_POSEREC") == "1"
REC_RATE = 30; REC_SECONDS = 5; REC_FRAMES = REC_RATE * REC_SECONDS
REC_SECS_MIN, REC_SECS_MAX, REC_SECS_STEP = 1.0, 60.0, 1.0   # the menu's length slider
REC_ACTION = "PoseRec"; REC_MENU_ACTION = "PoseTools"
S_VEC = "struct:/Script/CoreUObject.Vector"
# CPRecOn (gen_manager.py: BP_AltUILookAt reads it and is built before this part): recording (the tick's one check); CPRecT: game seconds since the start; CPRecN: frames taken; CPRecIdx / CPRecBones: per pose
# bone found in the snapshot its index there and its name; CPRecRot: all frames' rotations (frame by frame, CPRecBones per frame);
# CPRecRR / CPRecRH / CPRecRS: the pelvis tracks; CPRecYawT / CPRecP0 / CPRecFloor: the way Jodi faced, the pelvis' place, her floor at the start
REC_VARS = [var("CPRecT", "float"), var("CPRecN", "int"), var("CPRecIdx", "int", "array"), var("CPRecBones", "name", "array"),
            var("CPRecRot", S_ROT, "array"), var("CPRecRR", S_ROT, "array"), var("CPRecRH", "float", "array"), var("CPRecRS", S_VEC, "array"),
            var("CPRecYawT", "struct:/Script/CoreUObject.Transform"), var("CPRecP0", S_VEC), var("CPRecFloor", "float"),
            var("CPRecSnap", "struct:" + S_POSESNAP), var("CPRecName", "string")]
REC_ARRAYS = ["CPRecIdx", "CPRecBones", "CPRecRot", "CPRecRR", "CPRecRH", "CPRecRS"]
# "Rec 5 s + zombie" (Task 12): the nearest living zombie within REC_ZRADIUS cm of Jodi recorded along as the pose's partner - its class
# (Kind), its meshes (body, then the visible clothes), per frame the local rotation of each partner bone of skeleton 0 (posepartner's
# list; the snapshot's local transforms are relative to the real skeleton parent, as the partner AnimBP replaces them), its pelvis
# (RootRots / RootHeights) and its frame relative to Jodi's start frame (Offset) - the placement convention of posepartner.py.
# CPRecZ: the zombie; CPRecZWith: this recording takes it; CPRecZIdx / CPRecZBones: its partner bones' places in its snapshot and
# their names; CPRecZRot / RR / RH / Off: its tracks; CPRecStartT: Jodi's start frame (CPose Anchor of CPRecP0 / CPRecFloor / CPRecYawT)
REC_ZACTION = "PoseRecZombie"; REC_ZRADIUS = 300.0
REC_SACTION = "PoseRecStop"   # Stop Recording with Save (a recording ended early), then a waiting pose taken and saved
REC_TACTION = "PoseRecTake"; REC_TCAPTION = "Rec, take"   # test builds: Record Pose with SaveWhenDone false, the pose waits for Take Recording
REC_QUICK = [("recstart", "Menu_RecStart", "CPose Rec Plain"), ("reczombie", "Menu_RecZombie", "CPose Rec Zombie"), ("recstop", "Menu_RecStop", "CPose Rec Stop")]   # quick menu items
REC_ZVARS = [var("CPRecZ", "object:" + E_CHARACTER), var("CPRecZWith", "bool"), var("CPRecZKind", "string"), var("CPRecZMeshes", "string", "array"),
             var("CPRecZIdx", "int", "array"), var("CPRecZBones", "name", "array"), var("CPRecZRot", S_ROT, "array"), var("CPRecZRR", S_ROT, "array"),
             var("CPRecZRH", "float", "array"), var("CPRecZOff", "struct:/Script/CoreUObject.Transform", "array"), var("CPRecZSnap", "struct:" + S_POSESNAP),
             var("CPRecStartT", "struct:/Script/CoreUObject.Transform"), var("CPRecZBestD", "float"), var("CPRecZEntry", "string"),
             var("CPRecZMat", "object:/Script/Engine.MaterialInterface")]
REC_ZARRAYS = ["CPRecZRot", "CPRecZRR", "CPRecZRH", "CPRecZOff"]   # the tracks: emptied by CPose Rec Start and after saving
REC_ZSETUP = ["CPRecZMeshes", "CPRecZIdx", "CPRecZBones"]          # what CPose Rec Zombie finds: emptied by it and by the plain link
P_ZOMBIE_BASE = "/Game/Project/Zombie/Zombie_Base"
# CPRecMax: frames to take (Seconds x REC_RATE); CPRecLoop: the pose's Loop; CPRecNote: the test links' notices; CPRecWant: the name a mod
# asked for ("" = "Rec <n>"); CPRecRes / CPRecLast: Result and Name of the last recording (-1: none yet); CPRecOk / CPRecOutN / CPRecOutR:
# the interface functions' outputs (one return per graph)
REC_IVARS = [var("CPRecMax", "int", default=str(REC_FRAMES)), var("CPRecLoop", "bool", default="true"), var("CPRecNote", "bool"), var("CPRecWant", "string"),
             var("CPRecRes", "int", default="-1"), var("CPRecLast", "string"), var("CPRecOk", "bool"), var("CPRecOutN", "string"), var("CPRecOutR", "int"),
             # CPRecAuto: Record Pose's SaveWhenDone; false: the finished pose waits in CPRecPose (CPRecHeld) for Take Recording, Result 4
             # CPRecLidL / CPRecLidR: the face shape's lid turn (Roll x Close) at the start, taken out of the Eye_L / Eye_R columns
             var("CPRecAuto", "bool", default="true"), var("CPRecHeld", "bool"), var("CPRecPose", "struct:" + S_JPOSE),
             var("CPRecLidL", "struct:/Script/CoreUObject.Transform"), var("CPRecLidR", "struct:/Script/CoreUObject.Transform"),
             var("CPRecEyeCols", "int", "array")]
REC_MAX_SECONDS = 60.0   # as CPose Check (Frames <= Rate x 60 + 1)
VARS += REC_VARS + REC_ZVARS + REC_IVARS
MENU_ACTIONS += [(REC_ACTION, "CPose Rec Plain", None), (REC_ZACTION, "CPose Rec Zombie", None), (REC_SACTION, "CPose Rec Stop", None), (REC_MENU_ACTION, "Pose Tools Menu", None)]
if POSEREC: MENU_ACTIONS += [(REC_TACTION, "CPose Rec Take Link", None)]   # the test row: through the interface, as a mod


def rec_notice(g, p, str_pin):
    g.call(p + "t", K_TXT, "Conv_StringToText", inp={"InString": str_pin}); g.n(p, "call_self", function="Pop Notice", inp={"content": "@%st.ReturnValue" % p}); return p


def lid_turn(g, p, abp_pin, side):
    """The face shape's turn of one lid (face_shape.abp_nodes: FaceLidClose<side>, then FaceLidRoll<side>, both additive in the parent
    bone's space, Q = Roll x Close x Q_in) as a transform pin: InverseTransformRotation by it gives the lid without the face shape -
    the rotation a pose node in front of those nodes has to write (spec 2026-12-11 Teil 3, Ben 2026-12-15)."""
    g.get(p + "c", "FaceLidClose" + side, cls=P_ABP); g.link(abp_pin[1:], p + "c.self"); g.get(p + "r", "FaceLidRoll" + side, cls=P_ABP); g.link(abp_pin[1:], p + "r.self")
    g.call(p + "q", K_MATH, "ComposeRotators", inp={"A": "@%sc.FaceLidClose%s" % (p, side), "B": "@%sr.FaceLidRoll%s" % (p, side)})   # B x A: Roll after Close
    g.call(p + "t", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "@%sq.ReturnValue" % p, "Scale": "(X=1,Y=1,Z=1)"}); return "@%st.ReturnValue" % p


def f_cpose_rec_start():
    """"Rec 5 s": the recording starts (a click while one runs: nothing; no Jodi: nothing). The pose bones (BONE_NAMES[1:]) her mesh has,
    with their place in its snapshot; the references of the pelvis tracks as CPose Write Pose takes them on playback: the yaw of the mesh,
    the pelvis' world place, the floor (lower end of the capsule); frame 0 at once."""
    g = G(); g.get("gon", "CPRecOn"); g.branch("bon", "@gon.CPRecOn")
    g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bvp", "@vp.ReturnValue")
    clr = []
    for k, v in enumerate(REC_ARRAYS): g.get("ag%d" % k, v); g.call("ac%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@ag%d.%s" % (k, v)}); clr.append("ac%d" % k)
    mesh = jodi_mesh(g, "gm"); g.get("gsn", "CPRecSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": mesh, "Snapshot": "@gsn.CPRecSnap"})
    g.get("gsn2", "CPRecSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPRecSnap")
    names = pb.BONE_NAMES[1:]
    g.n("ma", "make_array", count=len(names), type="name", inp={"[%d]" % i: g.lit_name("bn%d" % i, b) for i, b in enumerate(names)})
    g.foreach("fb", "@ma.Array"); g.call("fi", K_ARR, "Array_Find", inp={"TargetArray": "@bs.BoneNames", "ItemToFind": "@fb.Array Element"})
    g.call("hf", K_MATH, "GreaterEqual_IntInt", inp={"A": "@fi.ReturnValue", "B": "0"}); g.branch("bf", "@hf.ReturnValue")
    g.get("gix", "CPRecIdx"); g.call("aix", K_ARR, "Array_Add", inp={"TargetArray": "@gix.CPRecIdx", "NewItem": "@fi.ReturnValue"})
    g.get("gbn", "CPRecBones"); g.call("abn", K_ARR, "Array_Add", inp={"TargetArray": "@gbn.CPRecBones", "NewItem": "@fb.Array Element"})
    # the references, as CPose Write Pose computes them
    mesh2 = jodi_mesh(g, "gm2"); g.call("cr", E_SCENECOMP, "K2_GetComponentRotation", inp={"self": mesh2}); g.call("bcr", K_MATH, "BreakRotator", inp={"InRot": "@cr.ReturnValue"})
    g.call("yr", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "@bcr.Yaw"})
    g.call("yt", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "@yr.ReturnValue", "Scale": "(X=1,Y=1,Z=1)"}); g.set("syt", "CPRecYawT", inp={"CPRecYawT": "@yt.ReturnValue"})
    g.call("pl", E_SCENECOMP, "GetSocketLocation", inp={"self": mesh2, "InSocketName": "pelvis"}); g.set("sp0", "CPRecP0", inp={"CPRecP0": "@pl.ReturnValue"})
    g.call("al", E_ACTOR, "K2_GetActorLocation", inp={"self": "@gpl.Player"}); g.call("bal", K_MATH, "BreakVector", inp={"InVec": "@al.ReturnValue"})
    g.get("gcap", "CapsuleComponent", cls=E_CHARACTER); g.link("gpl.Player", "gcap.self"); g.call("hh", E_CAPSULE, "GetScaledCapsuleHalfHeight", inp={"self": "@gcap.CapsuleComponent"})
    g.call("fz", K_MATH, "Subtract_FloatFloat", inp={"A": "@bal.Z", "B": "@hh.ReturnValue"}); g.set("sfz", "CPRecFloor", inp={"CPRecFloor": "@fz.ReturnValue"})
    import posepartner as ppt   # Jodi's start frame for a zombie taken along: her pelvis anchor, the same function as the partner's playback
    g.set("sst", "CPRecStartT", inp={"CPRecStartT": ppt.anchor(g, "stt", "CPRecP0", "CPRecFloor", "CPRecYawT")}); zc = []
    for k, v in enumerate(REC_ZARRAYS): g.get("zg%d" % k, v); g.call("zc%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@zg%d.%s" % (k, v)}); zc.append("zc%d" % k)
    # the face shape's lid turns (taken out of Eye_L / Eye_R per frame: the face shape nodes come behind the pose nodes and add them again
    # on playback), and where those two columns are; no ABP_BodyScale: no turn
    g.call("idt", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
    g.set("li0", "CPRecLidL", inp={"CPRecLidL": "@idt.ReturnValue"}); g.set("li1", "CPRecLidR", inp={"CPRecLidR": "@idt.ReturnValue"})
    mesh3 = jodi_mesh(g, "gm3"); g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": mesh3}); g.cast("ck", P_ABP, "@ppi.ReturnValue", pure=False)
    abp = "@ck.AsABP Body Scale"; g.set("li2", "CPRecLidL", inp={"CPRecLidL": lid_turn(g, "ltl", abp, "L")}); g.set("li3", "CPRecLidR", inp={"CPRecLidR": lid_turn(g, "ltr", abp, "R")})
    g.get("gec", "CPRecEyeCols"); g.call("ecc", K_ARR, "Array_Clear", inp={"TargetArray": "@gec.CPRecEyeCols"}); eyes = []
    for k, b in enumerate(("Eye_L", "Eye_R")):
        g.get("geb%d" % k, "CPRecBones"); g.call("efi%d" % k, K_ARR, "Array_Find", inp={"TargetArray": "@geb%d.CPRecBones" % k, "ItemToFind": g.lit_name("eln%d" % k, b)})
        g.get("gec%d" % k, "CPRecEyeCols"); g.call("eca%d" % k, K_ARR, "Array_Add", inp={"TargetArray": "@gec%d.CPRecEyeCols" % k, "NewItem": "@efi%d.ReturnValue" % k}); eyes.append("eca%d" % k)
    g.set("st", "CPRecT", inp={"CPRecT": "0.0"}); g.n("f0", "call_self", function="CPose Rec Frames", inp={"count": "1"}); g.set("sn1", "CPRecN", inp={"CPRecN": "1"})
    g.set("son", "CPRecOn", inp={"CPRecOn": "true"})
    g.chain("entry", "bon"); g.chain("bon:else", "bvp", *clr, "sn", "fb"); g.chain("fb", "bf", "aix", "abn")
    g.chain("fb:Completed", "syt", "sp0", "sfz", "sst", *zc, "li0", "li1", "ck", "li2", "li3", "ecc"); g.chain("ck:CastFailed", "ecc"); g.chain("ecc", *eyes, "st", "f0", "sn1", "son")
    return fn("CPose Rec Start", graph=g)


def f_cpose_rec_frames():
    """`count` frames onto the recording, all of what the mesh shows now (a frame that took longer than 1/REC_RATE s brings more than one
    frame due: the same pose for each, so the time stays right). Per frame the local rotation of each recorded bone (snapshot), the pelvis
    inverted against what CPose Write Pose / CPose Anim Write do on playback: world rotation turned back behind the start yaw (RootRots),
    height above the start floor (RootHeights), the way from the start place, turned back behind the start yaw, flat (RootShift)."""
    g = G(); mesh = jodi_mesh(g, "gm"); g.get("gsn", "CPRecSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": mesh, "Snapshot": "@gsn.CPRecSnap"})
    g.get("gsn2", "CPRecSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPRecSnap"); g.get("gyt", "CPRecYawT")
    g.call("pr", E_SCENECOMP, "GetSocketRotation", inp={"self": mesh, "InSocketName": "pelvis"}); g.call("rr", K_MATH, "InverseTransformRotation", inp={"T": "@gyt.CPRecYawT", "Rotation": "@pr.ReturnValue"})
    g.call("pl", E_SCENECOMP, "GetSocketLocation", inp={"self": mesh, "InSocketName": "pelvis"}); g.call("bpl", K_MATH, "BreakVector", inp={"InVec": "@pl.ReturnValue"})
    g.get("gfl", "CPRecFloor"); g.call("h", K_MATH, "Subtract_FloatFloat", inp={"A": "@bpl.Z", "B": "@gfl.CPRecFloor"})
    g.get("gp0", "CPRecP0"); g.call("d", K_MATH, "Subtract_VectorVector", inp={"A": "@pl.ReturnValue", "B": "@gp0.CPRecP0"})
    g.call("ld", K_MATH, "InverseTransformDirection", inp={"T": "@gyt.CPRecYawT", "Direction": "@d.ReturnValue"}); g.call("bld", K_MATH, "BreakVector", inp={"InVec": "@ld.ReturnValue"})
    g.call("sh", K_MATH, "MakeVector", inp={"X": "@bld.X", "Y": "@bld.Y", "Z": "0.0"})   # playback takes the height from RootHeights
    g.n("fl", "macro", name="ForLoop", inp={"First Index": "1", "Last Index": "@entry.count"})
    g.get("gix", "CPRecIdx"); g.foreach("fe", "@gix.CPRecIdx"); g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": "@bs.LocalTransforms", "Index": "@fe.Array Element"})
    g.call("bt", K_MATH, "BreakTransform", inp={"InTransform": "@gt.Item"}); g.get("grt", "CPRecRot"); g.call("art", K_ARR, "Array_Add", inp={"TargetArray": "@grt.CPRecRot", "NewItem": "@bt.Rotation"})
    g.get("grr", "CPRecRR"); g.call("arr", K_ARR, "Array_Add", inp={"TargetArray": "@grr.CPRecRR", "NewItem": "@rr.ReturnValue"})
    g.get("grh", "CPRecRH"); g.call("arh", K_ARR, "Array_Add", inp={"TargetArray": "@grh.CPRecRH", "NewItem": "@h.ReturnValue"})
    g.get("grs", "CPRecRS"); g.call("ars", K_ARR, "Array_Add", inp={"TargetArray": "@grs.CPRecRS", "NewItem": "@sh.ReturnValue"})
    # a zombie taken along ("Rec 5 s + zombie"): its frames too, as long as it exists
    g.get("gzw", "CPRecZWith"); g.get("gz", "CPRecZ"); g.call("vz", K_SYS, "IsValid", inp={"Object": "@gz.CPRecZ"}); g.call("zw", K_MATH, "BooleanAND", inp={"A": "@gzw.CPRecZWith", "B": "@vz.ReturnValue"})
    g.branch("bz", "@zw.ReturnValue"); g.n("zf", "call_self", function="CPose Rec Zombie Frames", inp={"count": "@entry.count"})
    # the frame's lids without the face shape (CPRecLidL / R, CPRecEyeCols from CPose Rec Start)
    fix = []
    for k, side in enumerate("LR"):
        q = "ey%d" % k; g.get(q + "c", "CPRecEyeCols"); g.call(q + "col", K_ARR, "Array_Get", inp={"TargetArray": "@%sc.CPRecEyeCols" % q, "Index": str(k)})
        g.call(q + "ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@%scol.Item" % q, "B": "0"}); g.branch(q + "b", "@%sok.ReturnValue" % q)
        g.get(q + "r", "CPRecRot"); g.call(q + "n", K_ARR, "Array_Length", inp={"TargetArray": "@%sr.CPRecRot" % q}); g.get(q + "x", "CPRecIdx"); g.call(q + "nb", K_ARR, "Array_Length", inp={"TargetArray": "@%sx.CPRecIdx" % q})
        g.call(q + "base", K_MATH, "Subtract_IntInt", inp={"A": "@%sn.ReturnValue" % q, "B": "@%snb.ReturnValue" % q}); g.call(q + "i", K_MATH, "Add_IntInt", inp={"A": "@%sbase.ReturnValue" % q, "B": "@%scol.Item" % q})
        g.call(q + "g", K_ARR, "Array_Get", inp={"TargetArray": "@%sr.CPRecRot" % q, "Index": "@%si.ReturnValue" % q}); g.get(q + "t", "CPRecLid" + side)
        g.call(q + "u", K_MATH, "InverseTransformRotation", inp={"T": "@%st.CPRecLid%s" % (q, side), "Rotation": "@%sg.Item" % q})
        g.call(q + "s", K_ARR, "Array_Set", inp={"TargetArray": "@%sr.CPRecRot" % q, "Index": "@%si.ReturnValue" % q, "Item": "@%su.ReturnValue" % q, "bSizeToFit": "false"})
        g.chain(q + "b", q + "s"); fix.append(q)
    g.chain("entry", "sn", "fl"); g.chain("fl", "fe"); g.chain("fe", "art"); g.chain("fe:Completed", "arr", "arh", "ars", "ey0b"); g.chain("ey0s", "ey1b"); g.chain("ey0b:else", "ey1b"); g.chain("fl:Completed", "bz", "zf")
    return fn("CPose Rec Frames", [param("count", "int")], graph=g)


def f_cpose_rec_zombie_frames():
    """`count` frames of the zombie taken along (CPose Rec Frames, after Jodi's): per partner bone its local rotation (snapshot: relative
    to the real skeleton parent); its frame - the pelvis' place across the floor, the mesh's height and yaw - relative to Jodi's start
    frame (Offset = MakeRelativeTransform(frame, CPRecStartT); playback: ComposeTransforms(Offset, CPoseStartT)); the pelvis' rotation
    relative to that frame (RootRots) and its height above it (RootHeights)."""
    g = G(); g.get("gz", "CPRecZ"); g.get("zm", "Mesh", cls=E_CHARACTER); g.link("gz.CPRecZ", "zm.self"); m = "@zm.Mesh"
    g.get("gsn", "CPRecZSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": m, "Snapshot": "@gsn.CPRecZSnap"}); g.get("gsn2", "CPRecZSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPRecZSnap")
    g.call("cl", E_SCENECOMP, "K2_GetComponentLocation", inp={"self": m}); g.call("bcl", K_MATH, "BreakVector", inp={"InVec": "@cl.ReturnValue"})
    g.call("cr", E_SCENECOMP, "K2_GetComponentRotation", inp={"self": m}); g.call("bcr", K_MATH, "BreakRotator", inp={"InRot": "@cr.ReturnValue"})
    g.call("pl", E_SCENECOMP, "GetSocketLocation", inp={"self": m, "InSocketName": "pelvis"}); g.call("bpl", K_MATH, "BreakVector", inp={"InVec": "@pl.ReturnValue"})
    g.call("pr", E_SCENECOMP, "GetSocketRotation", inp={"self": m, "InSocketName": "pelvis"})
    g.call("fv", K_MATH, "MakeVector", inp={"X": "@bpl.X", "Y": "@bpl.Y", "Z": "@bcl.Z"}); g.call("fr", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "@bcr.Yaw"})
    g.call("ft", K_MATH, "MakeTransform", inp={"Location": "@fv.ReturnValue", "Rotation": "@fr.ReturnValue", "Scale": "(X=1,Y=1,Z=1)"}); g.get("gst", "CPRecStartT")
    g.call("off", K_MATH, "MakeRelativeTransform", inp={"A": "@ft.ReturnValue", "RelativeTo": "@gst.CPRecStartT"})
    g.call("rr", K_MATH, "InverseTransformRotation", inp={"T": "@ft.ReturnValue", "Rotation": "@pr.ReturnValue"}); g.call("rh", K_MATH, "Subtract_FloatFloat", inp={"A": "@bpl.Z", "B": "@bcl.Z"})
    g.n("fl", "macro", name="ForLoop", inp={"First Index": "1", "Last Index": "@entry.count"})
    g.get("gix", "CPRecZIdx"); g.foreach("fe", "@gix.CPRecZIdx"); g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": "@bs.LocalTransforms", "Index": "@fe.Array Element"})
    g.call("bt", K_MATH, "BreakTransform", inp={"InTransform": "@gt.Item"}); g.get("grt", "CPRecZRot"); g.call("art", K_ARR, "Array_Add", inp={"TargetArray": "@grt.CPRecZRot", "NewItem": "@bt.Rotation"})
    g.get("grr", "CPRecZRR"); g.call("arr", K_ARR, "Array_Add", inp={"TargetArray": "@grr.CPRecZRR", "NewItem": "@rr.ReturnValue"})
    g.get("grh", "CPRecZRH"); g.call("arh", K_ARR, "Array_Add", inp={"TargetArray": "@grh.CPRecZRH", "NewItem": "@rh.ReturnValue"})
    g.get("gro", "CPRecZOff"); g.call("aro", K_ARR, "Array_Add", inp={"TargetArray": "@gro.CPRecZOff", "NewItem": "@off.ReturnValue"})
    g.chain("entry", "sn", "fl"); g.chain("fl", "fe"); g.chain("fe", "art"); g.chain("fe:Completed", "arr", "arh", "aro")
    return fn("CPose Rec Zombie Frames", [param("count", "int")], graph=g)


def rec_secs(g, p):
    """The recording length (CPRecSecs, the menu's slider; 0 = never set -> REC_SECONDS) -> float pin."""
    g.get(p + "g", "CPRecSecs"); g.call(p + "z", K_MATH, "Greater_FloatFloat", inp={"A": "@%sg.CPRecSecs" % p, "B": "0.0"})
    g.call(p, K_MATH, "SelectFloat", inp={"A": "@%sg.CPRecSecs" % p, "B": "%d.0" % REC_SECONDS, "bPickA": "@%sz.ReturnValue" % p}); return "@%s.ReturnValue" % p


def rec_text(g, p, ts, key, arg_pin=None):
    """A translated notice (Strings key), "%s" replaced by arg_pin -> exec id of the notice."""
    src = ts(g, p + "k", key)
    if arg_pin: g.call(p + "r", K_STR, "Replace", inp={"SourceString": src, "From": "%s", "To": arg_pin, "SearchCase": "CaseSensitive"}); src = "@%sr.ReturnValue" % p
    return rec_notice(g, p, src)


def rec_link(g, partner_pin, ts, save="true"):
    """Start recording (menu, quick menu) goes through the interface as a mod would: Record Pose ("Rec <n>", the length of the slider,
    looping, the partner), then the notices on (CPose Rec Save says "Recorded: ..." with them) and "Recording <n> s" - or that one runs
    already (the only reason Record Pose says no to these inputs)."""
    g.n("rn", "call_self", function="CPose Rec Name"); sec = rec_secs(g, "rs")
    g.n("rp", "call_self", function="Record Pose", inp={"Name": "@rn.name", "Seconds": sec, "Loop": "true", "Partner": partner_pin, "SaveWhenDone": save}); g.branch("bok", "@rp.Ok")
    g.call("rsi", K_MATH, "Round", inp={"A": sec}); g.call("rss", K_STR, "Conv_IntToString", inp={"InInt": "@rsi.ReturnValue"})
    g.set("snt", "CPRecNote", inp={"CPRecNote": "true"}); n1 = rec_text(g, "n1", ts, "Msg_RecStarted", "@rss.ReturnValue"); n2 = rec_text(g, "n2", ts, "Msg_RecBusy")
    g.chain("rn", "rp", "bok", "snt", n1); g.chain("bok:else", n2); return "rn"


def f_cpose_rec_plain(ts):
    """"Start recording": Jodi alone, through Record Pose."""
    g = G(); h = rec_link(g, "None", ts); g.chain("entry", h)
    return fn("CPose Rec Plain", graph=g)


def f_cpose_rec_take_link(ts):
    """Test builds, "Rec, take": Jodi alone, Record Pose with SaveWhenDone false (the pose waits for "Stop recording")."""
    g = G(); h = rec_link(g, "None", ts, save="false"); g.chain("entry", h)
    return fn("CPose Rec Take Link", graph=g)


def f_cpose_rec_stop(ts):
    """"Stop recording": Stop Recording with Save (CPose Rec Save says "Recorded: ..."). A recording a mod started with SaveWhenDone false
    then waits for that mod (Result 4) - the player's stop never takes it. Test builds (the row "Rec, take"): Name / Result as a notice,
    then a waiting pose taken (Take Recording) and saved - the mod's way of adding its props first."""
    g = G(); g.n("sr", "call_self", function="Stop Recording", inp={"Save": "true"})
    if not POSEREC:
        g.chain("entry", "sr"); return fn("CPose Rec Stop", graph=g)
    g.call("rs", K_STR, "Conv_IntToString", inp={"InInt": "@sr.Result"})
    g.call("a", K_STR, "Concat_StrStr", inp={"A": "Stop Recording: Result ", "B": "@rs.ReturnValue"}); g.call("b", K_STR, "Concat_StrStr", inp={"A": "@a.ReturnValue", "B": ", "})
    g.call("c", K_STR, "Concat_StrStr", inp={"A": "@b.ReturnValue", "B": "@sr.Name"}); n = rec_notice(g, "n", "@c.ReturnValue")
    g.n("rst", "call_self", function="Recording State"); g.call("w4", K_MATH, "EqualEqual_IntInt", inp={"A": "@rst.Result", "B": "4"}); g.branch("bw", "@w4.ReturnValue")
    g.n("tk", "call_self", function="Take Recording"); g.branch("btk", "@tk.Ok"); g.n("sp", "call_self", function="Save Pose", inp={"Pose": "@tk.Pose", "Replace": "false"})
    g.call("d", K_STR, "Concat_StrStr", inp={"A": "Taken and saved ", "B": "@sp.Name"}); n2 = rec_notice(g, "n2", "@d.ReturnValue")
    g.chain("entry", "sr", n, "rst", "bw", "tk", "btk", "sp", n2)
    return fn("CPose Rec Stop", graph=g)


def f_cpose_rec_zombie(ts):
    """"Start recording with zombie": the nearest living zombie within REC_ZRADIUS cm of Jodi (none: a message, no recording); its class path (Kind), its
    meshes (body first, then the visible clothes with a mesh), the partner bones of skeleton 0 it has (CPose Partner Info) with their place
    in its snapshot; then the recording starts (CPose Rec Start) and takes it along. A click while one runs: "already running"."""
    g = G(); g.get("gon", "CPRecOn"); g.branch("bon", "@gon.CPRecOn"); g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bvp", "@vp.ReturnValue")
    g.set("sz0", "CPRecZ", inp={"CPRecZ": "None"}); g.set("sd0", "CPRecZBestD", inp={"CPRecZBestD": str(REC_ZRADIUS)})
    g.call("all", K_GS, "GetAllActorsOfClass", inp={"ActorClass": P_ZOMBIE_BASE}); g.foreach("fz", "@all.OutActors"); g.cast("cz", P_ZOMBIE_BASE, "@fz.Array Element")
    g.call("al", P_ZOMBIE_BASE, "Is Alive ?", inp={"self": "@cz.AsZombie Base"})
    g.call("zl", E_ACTOR, "K2_GetActorLocation", inp={"self": "@fz.Array Element"}); g.call("jl", E_ACTOR, "K2_GetActorLocation", inp={"self": "@gpl.Player"})
    g.call("d", K_MATH, "Vector_Distance", inp={"V1": "@zl.ReturnValue", "V2": "@jl.ReturnValue"}); g.get("gbd", "CPRecZBestD")
    g.call("lt", K_MATH, "Less_FloatFloat", inp={"A": "@d.ReturnValue", "B": "@gbd.CPRecZBestD"}); g.call("ok", K_MATH, "BooleanAND", inp={"A": "@al.yes", "B": "@lt.ReturnValue"}); g.branch("bzk", "@ok.ReturnValue")
    g.cast("cc", E_CHARACTER, "@fz.Array Element"); g.set("sbz", "CPRecZ", inp={"CPRecZ": "@cc.AsCharacter"}); g.set("sbd", "CPRecZBestD", inp={"CPRecZBestD": "@d.ReturnValue"})
    g.get("gz0", "CPRecZ"); g.call("vz", K_SYS, "IsValid", inp={"Object": "@gz0.CPRecZ"}); g.branch("bvz", "@vz.ReturnValue")
    nz = rec_text(g, "nz", ts, "Msg_RecNoZombie"); nb = rec_text(g, "nb", ts, "Msg_RecBusy")
    g.get("gz1", "CPRecZ"); h = rec_link(g, "@gz1.CPRecZ", ts)
    g.chain("entry", "bon", nb); g.chain("bon:else", "bvp", "sz0", "sd0", "all", "fz"); g.chain("fz", "bzk", "sbz", "sbd"); g.chain("fz:Completed", "bvz", h); g.chain("bvz:else", nz)
    return fn("CPose Rec Zombie", graph=g)


def f_cpose_mesh_entry():
    """A partner mesh as the recording keeps it (S_PosePartner.Meshes): the skeletal mesh's path, then per material slot "|" and the path of
    its material - a dynamic instance (blood, damage) by its parent. ui-test-233 (owner, 2026-12-16): a Maniac's shirt came back in another
    colour; the game dresses zombies from ZombieClothesTable rows that pair one mesh with several material instances. posepartner's Partner
    Mats puts them back; an entry without "|" (older recordings, a mod's own) keeps the mesh's materials."""
    g = G(); g.get("sk", "SkeletalMesh", cls=E_SKINNED); g.link("entry.comp", "sk.self"); g.call("pn", K_SYS, "GetPathName", inp={"Object": "@sk.SkeletalMesh"})
    g.set("s0", "CPRecZEntry", inp={"CPRecZEntry": "@pn.ReturnValue"})
    g.call("nm", E_PRIMC, "GetNumMaterials", inp={"self": "@entry.comp"}); g.call("nm1", K_MATH, "Subtract_IntInt", inp={"A": "@nm.ReturnValue", "B": "1"})
    g.n("fm", "macro", name="ForLoop", inp={"First Index": "0", "Last Index": "@nm1.ReturnValue"})
    g.call("gm", E_PRIMC, "GetMaterial", inp={"self": "@entry.comp", "ElementIndex": "@fm.Index"}); g.set("smt", "CPRecZMat", inp={"CPRecZMat": "@gm.ReturnValue"})
    g.get("gmt", "CPRecZMat"); g.cast("cd", E_MIDYN, "@gmt.CPRecZMat", pure=False)
    g.get("par", "Parent", cls=E_MATINST); g.link("cd.AsMaterial Instance Dynamic", "par.self"); g.set("spa", "CPRecZMat", inp={"CPRecZMat": "@par.Parent"})
    g.get("gmt2", "CPRecZMat"); g.call("vm", K_SYS, "IsValid", inp={"Object": "@gmt2.CPRecZMat"}); g.call("mp", K_SYS, "GetPathName", inp={"Object": "@gmt2.CPRecZMat"})
    g.call("ep", K_MATH, "SelectString", inp={"A": "@mp.ReturnValue", "B": "", "bPickA": "@vm.ReturnValue"})
    g.get("ge", "CPRecZEntry"); g.call("cc", K_STR, "Concat_StrStr", inp={"A": "@ge.CPRecZEntry", "B": "|"}); g.call("cc2", K_STR, "Concat_StrStr", inp={"A": "@cc.ReturnValue", "B": "@ep.ReturnValue"})
    g.set("s1", "CPRecZEntry", inp={"CPRecZEntry": "@cc2.ReturnValue"})
    g.get("gr", "CPRecZEntry"); g.link("gr.CPRecZEntry", "return.entry")
    g.chain("entry", "s0", "fm"); g.chain("fm", "smt", "cd", "spa", "s1"); g.chain("cd:CastFailed", "s1"); g.chain("fm:Completed", "return")
    return fn("CPose Mesh Entry", [param("comp", "object:" + E_SKINNED)], [param("entry", "string")], graph=g)


def f_cpose_rec_zombie_setup():
    """The zombie in CPRecZ taken along by the next CPose Rec Start: its class path (Kind), its meshes (body first, then the visible clothes
    with a mesh), the partner bones of skeleton 0 it has (CPose Partner Info) with their place in its snapshot; CPRecZWith on."""
    g = G(); g.get("gz", "CPRecZ")
    # Kind: its class as a path
    g.call("cls", K_GS, "GetObjectClass", inp={"Object": "@gz.CPRecZ"}); g.call("scr", K_SYS, "Conv_ClassToSoftClassReference", inp={"Class": "@cls.ReturnValue"})
    g.call("kp", K_SYS, "Conv_SoftClassReferenceToString", inp={"SoftClassReference": "@scr.ReturnValue"}); g.set("sk", "CPRecZKind", inp={"CPRecZKind": "@kp.ReturnValue"})
    clr = []
    for k, v in enumerate(REC_ZSETUP): g.get("ag%d" % k, v); g.call("ac%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@ag%d.%s" % (k, v)}); clr.append("ac%d" % k)
    # Meshes: the body first, then every other visible skeletal mesh with a mesh (its clothes)
    g.get("zm", "Mesh", cls=E_CHARACTER); g.link("gz.CPRecZ", "zm.self"); g.get("zsk", "SkeletalMesh", cls=E_SKINNED); g.link("zm.Mesh", "zsk.self")
    g.n("bpn", "call_self", function="CPose Mesh Entry", inp={"comp": "@zm.Mesh"}); g.get("gm0", "CPRecZMeshes"); g.call("am0", K_ARR, "Array_Add", inp={"TargetArray": "@gm0.CPRecZMeshes", "NewItem": "@bpn.entry"})
    g.call("cmp", E_ACTOR, "K2_GetComponentsByClass", inp={"self": "@gz.CPRecZ", "ComponentClass": E_SKELMESHCOMP}); g.foreach("fc", "@cmp.ReturnValue")
    g.cast("ck", E_SKELMESHCOMP, "@fc.Array Element"); g.get("csk", "SkeletalMesh", cls=E_SKINNED); g.link("ck.AsSkeletal Mesh Component", "csk.self")
    g.call("ne", K_MATH, "NotEqual_ObjectObject", inp={"A": "@fc.Array Element", "B": "@zm.Mesh"}); g.call("vm", K_SYS, "IsValid", inp={"Object": "@csk.SkeletalMesh"})
    g.call("vis", E_SCENECOMP, "IsVisible", inp={"self": "@ck.AsSkeletal Mesh Component"})
    g.call("c1", K_MATH, "BooleanAND", inp={"A": "@ne.ReturnValue", "B": "@vm.ReturnValue"}); g.call("c2", K_MATH, "BooleanAND", inp={"A": "@c1.ReturnValue", "B": "@vis.ReturnValue"}); g.branch("bc", "@c2.ReturnValue")
    g.n("cpn", "call_self", function="CPose Mesh Entry", inp={"comp": "@ck.AsSkeletal Mesh Component"}); g.get("gm1", "CPRecZMeshes"); g.call("am1", K_ARR, "Array_Add", inp={"TargetArray": "@gm1.CPRecZMeshes", "NewItem": "@cpn.entry"})
    # its partner bones: place in its snapshot
    g.get("gsn", "CPRecZSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": "@zm.Mesh", "Snapshot": "@gsn.CPRecZSnap"}); g.get("gsn2", "CPRecZSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPRecZSnap")
    g.n("inf", "call_self", function="CPose Partner Info", inp={"skel": "0"}); g.foreach("fb", "@inf.names")
    g.call("fi", K_ARR, "Array_Find", inp={"TargetArray": "@bs.BoneNames", "ItemToFind": "@fb.Array Element"}); g.call("hf", K_MATH, "GreaterEqual_IntInt", inp={"A": "@fi.ReturnValue", "B": "0"}); g.branch("bf", "@hf.ReturnValue")
    g.get("gix", "CPRecZIdx"); g.call("aix", K_ARR, "Array_Add", inp={"TargetArray": "@gix.CPRecZIdx", "NewItem": "@fi.ReturnValue"})
    g.get("gbn", "CPRecZBones"); g.call("abn", K_ARR, "Array_Add", inp={"TargetArray": "@gbn.CPRecZBones", "NewItem": "@fb.Array Element"})
    g.set("sw", "CPRecZWith", inp={"CPRecZWith": "true"})
    g.chain("entry", "sk", *clr, "bpn", "am0", "fc")
    g.chain("fc", "bc", "cpn", "am1"); g.chain("fc:Completed", "sn", "inf", "fb"); g.chain("fb", "bf", "aix", "abn"); g.chain("fb:Completed", "sw")
    return fn("CPose Rec Zombie Setup", graph=g)


def f_record_pose():
    """BPI_AltUIPoses.Record Pose: a recording for a mod - REC_RATE frames a second, at most Seconds (0 < Seconds <= REC_MAX_SECONDS) - of
    Jodi alone (Partner empty) or with a zombie (Partner a Zombie_Base). Saved under Name (Save Pose, no Replace) when the time is up or on
    Stop Recording; no notices. Ok false (nothing starts): one runs already, no Jodi, Name empty, Seconds outside, Partner no zombie."""
    g = G(); g.set("s0", "CPRecOk", inp={"CPRecOk": "false"}); g.get("gon", "CPRecOn"); g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"})
    nm = trimmed(g, "tr", "@entry.Name"); g.call("ne", K_STR, "IsEmpty", inp={"InString": nm})
    g.call("s1", K_MATH, "Greater_FloatFloat", inp={"A": "@entry.Seconds", "B": "0.0"}); g.call("s2", K_MATH, "LessEqual_FloatFloat", inp={"A": "@entry.Seconds", "B": str(REC_MAX_SECONDS)})
    g.call("c0", K_MATH, "Not_PreBool", inp={"A": "@gon.CPRecOn"}); g.call("c1", K_MATH, "BooleanAND", inp={"A": "@c0.ReturnValue", "B": "@vp.ReturnValue"})
    g.call("c2", K_MATH, "Not_PreBool", inp={"A": "@ne.ReturnValue"}); g.call("c3", K_MATH, "BooleanAND", inp={"A": "@c1.ReturnValue", "B": "@c2.ReturnValue"})
    g.call("c4", K_MATH, "BooleanAND", inp={"A": "@s1.ReturnValue", "B": "@s2.ReturnValue"}); g.call("c5", K_MATH, "BooleanAND", inp={"A": "@c3.ReturnValue", "B": "@c4.ReturnValue"}); g.branch("bok", "@c5.ReturnValue")
    # the settings: frames = Seconds x REC_RATE (at least 1), Loop, the name, no notices
    g.call("fr", K_MATH, "Multiply_FloatFloat", inp={"A": "@entry.Seconds", "B": "%d.0" % REC_RATE}); g.call("rd", K_MATH, "Round", inp={"A": "@fr.ReturnValue"}); g.call("mx", K_MATH, "Max", inp={"A": "@rd.ReturnValue", "B": "1"})
    g.set("sm", "CPRecMax", inp={"CPRecMax": "@mx.ReturnValue"}); g.set("sl", "CPRecLoop", inp={"CPRecLoop": "@entry.Loop"}); g.set("sw", "CPRecWant", inp={"CPRecWant": nm}); g.set("sn", "CPRecNote", inp={"CPRecNote": "false"})
    g.set("sa", "CPRecAuto", inp={"CPRecAuto": "@entry.SaveWhenDone"}); g.set("sh", "CPRecHeld", inp={"CPRecHeld": "false"}); g.make("emp", S_JPOSE); g.set("se", "CPRecPose", inp={"CPRecPose": "@emp." + SN})   # a pose still waiting is let go
    # the partner: none, or a zombie (anything else: Ok false)
    g.call("vpa", K_SYS, "IsValid", inp={"Object": "@entry.Partner"}); g.branch("bpa", "@vpa.ReturnValue")
    g.cast("cz", P_ZOMBIE_BASE, "@entry.Partner", pure=False); g.cast("cc", E_CHARACTER, "@entry.Partner", pure=False); g.set("sz", "CPRecZ", inp={"CPRecZ": "@cc.AsCharacter"})
    g.n("zs", "call_self", function="CPose Rec Zombie Setup")
    g.set("pw", "CPRecZWith", inp={"CPRecZWith": "false"}); g.set("pk", "CPRecZKind", inp={"CPRecZKind": ""}); clr = rec_clear(g, "pc", REC_ZSETUP)
    g.n("st", "call_self", function="CPose Rec Start"); g.get("gon2", "CPRecOn"); g.set("sok", "CPRecOk", inp={"CPRecOk": "@gon2.CPRecOn"})
    g.get("gok", "CPRecOk"); g.link("gok.CPRecOk", "return.Ok")
    g.chain("entry", "s0", "bok"); g.chain("bok:else", "return"); g.chain("bok", "bpa")
    g.chain("bpa", "cz"); g.chain("cz:CastFailed", "return"); g.chain("cz", "cc"); g.chain("cc:CastFailed", "return"); g.chain("cc", "sz", "zs", "sm")
    g.chain("bpa:else", "pw", "pk", *clr, "sm"); g.chain("sm", "sl", "sw", "sn", "sa", "sh", "se", "st", "sok", "return")
    return fn("Record Pose", [param("Name", "string"), param("Seconds", "float"), param("Loop", "bool"), param("Partner", "object:" + E_ACTOR), param("SaveWhenDone", "bool")], [param("Ok", "bool")], graph=g)


def f_take_recording():
    """BPI_AltUIPoses.Take Recording: the finished recording of a Record Pose with SaveWhenDone false, unsaved, for the mod to change (props,
    the partner's body) and hand to Save Pose itself. Ok false: none waiting. It stays until the next Record Pose."""
    g = G(); g.get("gp", "CPRecPose"); g.get("gh", "CPRecHeld"); g.link("gp.CPRecPose", "return.Pose"); g.link("gh.CPRecHeld", "return.Ok"); g.chain("entry", "return")
    return fn("Take Recording", outputs=[param("Pose", "struct:" + S_JPOSE), param("Ok", "bool")], graph=g)


def f_stop_recording():
    """BPI_AltUIPoses.Stop Recording: the running recording ends now - Save true: what was taken is saved (as when the time is up), false:
    thrown away (Result 3). Name / Result of that; none running: "" and 3, the last recording's state stays."""
    g = G(); g.set("o0", "CPRecOutN", inp={"CPRecOutN": ""}); g.set("o1", "CPRecOutR", inp={"CPRecOutR": "3"})
    g.get("gon", "CPRecOn"); g.branch("bon", "@gon.CPRecOn"); g.branch("bsv", "@entry.Save")
    g.n("sv", "call_self", function="CPose Rec Save"); g.n("dr", "call_self", function="CPose Rec Drop")
    g.get("gl", "CPRecLast"); g.get("gr", "CPRecRes"); g.set("o2", "CPRecOutN", inp={"CPRecOutN": "@gl.CPRecLast"}); g.set("o3", "CPRecOutR", inp={"CPRecOutR": "@gr.CPRecRes"})
    g.get("gon_", "CPRecOutN"); g.get("gor_", "CPRecOutR"); g.link("gon_.CPRecOutN", "return.Name"); g.link("gor_.CPRecOutR", "return.Result")
    g.chain("entry", "o0", "o1", "bon", "bsv", "sv", "o2"); g.chain("bsv:else", "dr", "o2"); g.chain("o2", "o3", "return"); g.chain("bon:else", "return")
    return fn("Stop Recording", [param("Save", "bool")], [param("Name", "string"), param("Result", "int")], graph=g)


def f_recording_state():
    """BPI_AltUIPoses.Recording State: a recording running and how long (game seconds); Name / Result of the last one (-1: none yet)."""
    g = G(); g.get("a", "CPRecOn"); g.get("b", "CPRecT"); g.get("c", "CPRecLast"); g.get("d", "CPRecRes")
    g.link("a.CPRecOn", "return.Recording"); g.link("b.CPRecT", "return.Seconds"); g.link("c.CPRecLast", "return.Name"); g.link("d.CPRecRes", "return.Result")
    g.chain("entry", "return")
    return fn("Recording State", outputs=[param("Recording", "bool"), param("Seconds", "float"), param("Name", "string"), param("Result", "int")], graph=g)


def f_cpose_rec_tick():
    """Per frame while recording (Cam Tick calls it only then): game time on by dt (AltUI's slow motion and time stop brake it, as playback);
    frame k is due at k / REC_RATE s - the frames due now are taken; CPRecMax taken: saved. Jodi gone: the recording is dropped."""
    g = G(); g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bvp", "@vp.ReturnValue"); g.n("off", "call_self", function="CPose Rec Drop")
    g.self_("tdm"); g.get("tdc", "CustomTimeDilation", cls=E_ACTOR); g.link("tdm.self", "tdc.self"); g.call("gdt", K_MATH, "Divide_FloatFloat", inp={"A": "@entry.dt", "B": "@tdc.CustomTimeDilation"})   # game dt (Time Tick)
    g.get("gt", "CPRecT"); g.call("tp", K_MATH, "Add_FloatFloat", inp={"A": "@gt.CPRecT", "B": "@gdt.ReturnValue"}); g.set("st", "CPRecT", inp={"CPRecT": "@tp.ReturnValue"})
    g.get("gt2", "CPRecT"); g.call("tr", K_MATH, "Multiply_FloatFloat", inp={"A": "@gt2.CPRecT", "B": "%d.0" % REC_RATE}); g.call("fk", K_MATH, "FFloor", inp={"A": "@tr.ReturnValue"})
    g.get("gmx", "CPRecMax"); g.call("due", K_MATH, "Add_IntInt", inp={"A": "@fk.ReturnValue", "B": "1"}); g.call("tg", K_MATH, "Min", inp={"A": "@due.ReturnValue", "B": "@gmx.CPRecMax"})
    g.get("gn", "CPRecN"); g.call("cnt", K_MATH, "Subtract_IntInt", inp={"A": "@tg.ReturnValue", "B": "@gn.CPRecN"}); g.call("any", K_MATH, "Greater_IntInt", inp={"A": "@cnt.ReturnValue", "B": "0"}); g.branch("ba", "@any.ReturnValue")
    g.n("fr", "call_self", function="CPose Rec Frames", inp={"count": "@cnt.ReturnValue"}); g.set("sn", "CPRecN", inp={"CPRecN": "@tg.ReturnValue"})
    g.get("gn2", "CPRecN"); g.get("gmx2", "CPRecMax"); g.call("full", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gn2.CPRecN", "B": "@gmx2.CPRecMax"}); g.branch("bfu", "@full.ReturnValue")
    g.n("sv", "call_self", function="CPose Rec Save")
    g.chain("entry", "bvp", "st", "ba", "fr", "sn", "bfu", "sv"); g.chain("bvp:else", "off")
    return fn("CPose Rec Tick", [param("dt", "float")], graph=g)


def f_cpose_rec_name():
    """"Rec 1", "Rec 2" ... the first name no custom pose has."""
    g = G(); g.set("s0", "CPRecName", inp={"CPRecName": ""}); g.n("fl", "macro", name="ForLoop", inp={"First Index": "1", "Last Index": "999"})
    g.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@fl.Index"}); g.call("cand", K_STR, "Concat_StrStr", inp={"A": "Rec ", "B": "@is.ReturnValue"})
    g.get("gc", "CPRecName"); g.call("none", K_STR, "IsEmpty", inp={"InString": "@gc.CPRecName"}); g.branch("bn", "@none.ReturnValue")
    g.n("ix", "call_self", function="CPose Index", inp={"name": "@cand.ReturnValue"}); g.call("free", K_MATH, "EqualEqual_IntInt", inp={"A": "@ix.index", "B": "-1"}); g.branch("bf", "@free.ReturnValue")
    g.set("sc", "CPRecName", inp={"CPRecName": "@cand.ReturnValue"}); g.get("gout", "CPRecName"); g.link("gout.CPRecName", "return.name")
    g.chain("entry", "s0", "fl"); g.chain("fl", "bn", "ix", "bf", "sc"); g.chain("fl:Completed", "return")
    return fn("CPose Rec Name", outputs=[param("name", "string")], graph=g)


def rec_clear(g, p, names):
    ids = []
    for k, v in enumerate(names): g.get("%sg%d" % (p, k), v); g.call("%sc%d" % (p, k), K_ARR, "Array_Clear", inp={"TargetArray": "@%sg%d.%s" % (p, k, v)}); ids.append("%sc%d" % (p, k))
    return ids


def f_cpose_rec_drop():
    """The running recording thrown away (Stop Recording without Save, Jodi gone): Result 3, no name; its arrays let go."""
    g = G(); g.set("off", "CPRecOn", inp={"CPRecOn": "false"}); g.set("sr", "CPRecRes", inp={"CPRecRes": "3"}); g.set("sl", "CPRecLast", inp={"CPRecLast": ""})
    g.chain("entry", "off", "sr", "sl", *rec_clear(g, "a", REC_ARRAYS + REC_ZARRAYS + REC_ZSETUP))
    return fn("CPose Rec Drop", graph=g)


def f_cpose_rec_save(ts):
    """The recording as a custom pose through the manager's own Save Pose (BPI_AltUIPoses, Replace false) - or, SaveWhenDone false, kept
    in CPRecPose for Take Recording (Result 4): the frames taken (CPRecN) at
    REC_RATE, CPRecLoop (the struct has no defaults: Rate and Loop are set here), RootRot / RootHeight = frame 0, named CPRecWant (a mod's)
    or "Rec <n>"; Name and Result kept for Recording State (CPRecLast / CPRecRes); the test links' notices; the recording's arrays let go."""
    g = G(); g.set("off", "CPRecOn", inp={"CPRecOn": "false"}); g.n("rn", "call_self", function="CPose Rec Name")
    g.get("gw", "CPRecWant"); g.call("we", K_STR, "IsEmpty", inp={"InString": "@gw.CPRecWant"}); g.call("nm", K_MATH, "SelectString", inp={"A": "@rn.name", "B": "@gw.CPRecWant", "bPickA": "@we.ReturnValue"})
    g.get("gb", "CPRecBones"); g.get("gr", "CPRecRot"); g.get("grr", "CPRecRR"); g.get("grh", "CPRecRH"); g.get("grs", "CPRecRS")
    g.call("r0", K_ARR, "Array_Get", inp={"TargetArray": "@grr.CPRecRR", "Index": "0"}); g.call("h0", K_ARR, "Array_Get", inp={"TargetArray": "@grh.CPRecRH", "Index": "0"})
    # the zombie taken along as the partner (a plain recording: Kind "" = none)
    g.get("zk", "CPRecZKind"); g.get("zme", "CPRecZMeshes"); g.get("zb", "CPRecZBones"); g.get("zr", "CPRecZRot"); g.get("zrr", "CPRecZRR"); g.get("zrh", "CPRecZRH"); g.get("zo", "CPRecZOff")
    g.make("mpt", S_POSEPARTNER, Kind="@zk.CPRecZKind", Meshes="@zme.CPRecZMeshes", Bones="@zb.CPRecZBones", Rot="@zr.CPRecZRot", RootRots="@zrr.CPRecZRR", RootHeights="@zrh.CPRecZRH", Offset="@zo.CPRecZOff")
    g.get("gfn", "CPRecN"); g.get("glp", "CPRecLoop")
    g.make("mp", S_JPOSE, Name="@nm.ReturnValue", Bones="@gb.CPRecBones", Rot="@gr.CPRecRot", RootRot="@r0.Item", RootHeight="@h0.Item", GazeSide="0.0", GazeUp="0.0", HasGaze="false",
           Frames="@gfn.CPRecN", Rate="%d.0" % REC_RATE, Loop="@glp.CPRecLoop", RootRots="@grr.CPRecRR", RootHeights="@grh.CPRecRH", RootShift="@grs.CPRecRS", Partner="@mpt." + S_POSEPARTNER.rsplit("/", 1)[-1])
    g.n("sp", "call_self", function="Save Pose", inp={"Pose": "@mp." + SN, "Replace": "false"})
    g.set("sres", "CPRecRes", inp={"CPRecRes": "@sp.Result"}); g.set("slast", "CPRecLast", inp={"CPRecLast": "@sp.Name"})
    # SaveWhenDone false: the pose waits for the mod (Take Recording), unsaved - Result 4, the name it asked for
    g.get("gau", "CPRecAuto"); g.branch("bau", "@gau.CPRecAuto")
    g.set("hp", "CPRecPose", inp={"CPRecPose": "@mp." + SN}); g.set("hh", "CPRecHeld", inp={"CPRecHeld": "true"})
    g.set("hr", "CPRecRes", inp={"CPRecRes": "4"}); g.set("hl", "CPRecLast", inp={"CPRecLast": "@nm.ReturnValue"})
    clr = rec_clear(g, "a", REC_ARRAYS + REC_ZARRAYS + REC_ZSETUP); g.chain("entry", "off", "rn", "bau", "sp", "sres", "slast"); g.chain(*clr)
    g.chain("bau:else", "hp", "hh", "hr", "hl", clr[0])
    # notices: only for the player's own recordings (CPRecNote; a mod's say nothing)
    g.get("gnote", "CPRecNote"); g.branch("bnote", "@gnote.CPRecNote")
    g.call("bad", K_MATH, "EqualEqual_IntInt", inp={"A": "@sp.Result", "B": "2"}); g.branch("bb", "@bad.ReturnValue")
    n1 = rec_text(g, "n1", ts, "Msg_RecSaved", "@sp.Name"); n2 = rec_text(g, "n2", ts, "Msg_RecFailed")
    if POSEREC:   # test builds: why (CPose Check's code), in English
        g.n("chk", "call_self", function="CPose Check", inp={"pose": "@mp." + SN}); g.call("cs", K_STR, "Conv_IntToString", inp={"InInt": "@chk.code"})
        g.call("ko", K_STR, "Concat_StrStr", inp={"A": "CPose Check ", "B": "@cs.ReturnValue"}); n3 = rec_notice(g, "n3", "@ko.ReturnValue")
        g.chain("slast", "bnote", "bb", n2, "chk", n3, clr[0])
    else: g.chain("slast", "bnote", "bb", n2, clr[0])
    g.chain("bb:else", n1, clr[0]); g.chain("bnote:else", clr[0])
    return fn("CPose Rec Save", graph=g)


def f_pose_tools_menu(ts, tt, ui):
    """The burger at the right of the Poses tab's status bar (owner, 2026-12-16: the bar got too full): Measure all (while a run goes:
    "Cancel (3/120): <pose>"), Start recording / Start recording with zombie (while none runs), Stop recording (while one runs), the
    recording length (W_LinkSlider "CPRecSecs", REC_SECS_MIN..MAX s), test builds "Rec, take"; Cancel."""
    def pre(g):
        g.get("gsc", "Scanning"); g.call("nsc", K_MATH, "Not_PreBool", inp={"A": "@gsc.Scanning"})
        g.get("gon", "CPRecOn"); g.call("non", K_MATH, "Not_PreBool", inp={"A": "@gon.CPRecOn"})
        g.call("cts", K_TXT, "Conv_TextToString", inp={"InText": tt(g, "ct1", "Btn_ScanCancel")})
        g.get("gsi", "ScanIndex"); g.call("i2s", K_STR, "Conv_IntToString", inp={"InInt": "@gsi.ScanIndex"})
        g.get("gsr", "ScanRows"); g.call("sln", K_ARR, "Array_Length", inp={"TargetArray": "@gsr.ScanRows"}); g.call("l2s", K_STR, "Conv_IntToString", inp={"InInt": "@sln.ReturnValue"})
        g.call("p1", K_STR, "Concat_StrStr", inp={"A": "@cts.ReturnValue", "B": " ("}); g.call("p2", K_STR, "Concat_StrStr", inp={"A": "@p1.ReturnValue", "B": "@i2s.ReturnValue"})
        g.call("p3", K_STR, "Concat_StrStr", inp={"A": "@p2.ReturnValue", "B": "/"}); g.call("p4", K_STR, "Concat_StrStr", inp={"A": "@p3.ReturnValue", "B": "@l2s.ReturnValue"})
        g.call("p5", K_STR, "Concat_StrStr", inp={"A": "@p4.ReturnValue", "B": "): "}); g.get("gstt", "ScanTitle")
        g.call("p6", K_STR, "Concat_StrStr", inp={"A": "@p5.ReturnValue", "B": "@gstt.ScanTitle"}); g.call("sct", K_TXT, "Conv_StringToText", inp={"InString": "@p6.ReturnValue"})
        if POSEREC: g.call("tkt", K_TXT, "Conv_StringToText", inp={"InString": REC_TCAPTION})
        return []

    def post(g):
        sw = ui.create_widget(g, "rsl", W_LSLIDER); ui.set_manager(g, "rslm", W_LSLIDER, sw)
        g.call("rsli", W_LSLIDER, "Init", inp={"self": sw, "key": "CPRecSecs", "caption": ts(g, "rslt", "Lbl_RecSecs"), "value": rec_secs(g, "rslv"),
                                               "min": str(REC_SECS_MIN), "max": str(REC_SECS_MAX), "step": str(REC_SECS_STEP)})
        g.get("rslg", "Menu"); g.call("rsla", ui.W_MENU, "Add Row", inp={"self": "@rslg.Menu", "widget": sw})
        # the menu rows' own padding (W_MenuRow: 23 / 11): a link slider has none and sat on the menu's edge (owner, 2026-12-16)
        g.call("rsls", "/Script/UMG.WidgetLayoutLibrary", "SlotAsVerticalBoxSlot", inp={"Widget": sw})
        g.call("rslp", "/Script/UMG.VerticalBoxSlot", "SetPadding", inp={"self": "@rsls.ReturnValue", "InPadding": "(Left=23,Top=11,Right=23,Bottom=11)"})
        return ["rsl_cr", "rslm", "rsli", "rsla", "rslp"]

    rows = [("PoseScan", "Btn_ScanPoses"), ("PoseScanStop", "@sct.ReturnValue"), (REC_ACTION, "Menu_RecStart"), (REC_ZACTION, "Menu_RecZombie"),
            (REC_SACTION, "Menu_RecStop")] + ([(REC_TACTION, "@tkt.ReturnValue")] if POSEREC else []) + [("Cancel", "Menu_Cancel")]
    cond = {"PoseScan": "@nsc.ReturnValue", "PoseScanStop": "@gsc.Scanning", REC_ACTION: "@non.ReturnValue", REC_ZACTION: "@non.ReturnValue",
            REC_SACTION: "@gon.CPRecOn", REC_TACTION: "@non.ReturnValue"}
    g = ui.simple_menu("Pose Tools Menu", rows, pre, cond=cond, post=post, post_before="Cancel")
    return fn("Pose Tools Menu", graph=g)


def rec_fns(ts, tt, ui):
    core = [f_cpose_rec_start(), f_cpose_rec_frames(), f_cpose_rec_tick(), f_cpose_rec_name(), f_cpose_rec_save(ts), f_cpose_rec_drop(),
            f_cpose_mesh_entry(), f_cpose_rec_zombie_setup(), f_cpose_rec_zombie_frames(), f_record_pose(), f_stop_recording(), f_recording_state(), f_take_recording(),
            f_cpose_rec_plain(ts), f_cpose_rec_zombie(ts), f_cpose_rec_stop(ts), f_pose_tools_menu(ts, tt, ui)]
    return core + ([f_cpose_rec_take_link(ts)] if POSEREC else [])


def rec_tick_hook(g):
    """Cam Tick, behind Custom Pose Tick: the ids to put into its chain (a branch on CPRecOn, then CPose Rec Tick - one bool check per
    frame while not recording; the caller wires "<branch>:else" on)."""
    g.get("cprg", "CPRecOn"); g.branch("cprb", "@cprg.CPRecOn"); g.n("cprt", "call_self", function="CPose Rec Tick", inp={"dt": "@entry.dt"}); return ["cprb", "cprt"]


def play_fns():
    return [f_attach_pose_props(), f_remove_pose_props(), f_cpose_fill_map(), f_cpose_write_pose(), f_start_custom_pose(), f_stop_custom_pose(), f_abort_custom_pose(), f_cpose_finish(), f_custom_pose_tick(),
            f_cpose_anim_load(), f_cpose_anim_clear(), f_cpose_frame_pos(), f_cpose_sample(), f_cpose_anim_write(),
            f_save_pose(), f_play_pose(), f_pose_version()]


def functions(ts, tt, ui):
    """Manager functions (gen_manager_ui passes its string helpers and itself, as for playlists.py)."""
    return ([f_load_pose_save(), f_save_pose_save(), f_cpose_index(), f_cpose_check(), f_store_custom_pose(), f_rename_custom_pose(), f_delete_custom_pose(), f_unique_cpose_name()]
            + take_fns(ts, ui) + play_fns() + tab_fns(ts, tt, ui) + share_fns(ui) + rec_fns(ts, tt, ui))


DEFAULT_NAME = "Pose"   # Take Figure Pose without a name typed
TEST_SLOT = "AltUI_Poses_EdTest"


def test_hooks(g):
    """Custom events for tests/editor/test_cposes.py (the manager's event graph). Python cannot read a user struct's fields: the hooks
    put what a test asks for into TmpI / TmpStr / TmpStr2."""
    g.custom("cpt0", "Test CPose Reset"); g.set("cpt0_s", "CPoseSlot", inp={"CPoseSlot": TEST_SLOT})   # an empty list in a slot of its own, never the player's
    g.call("cpt0_c", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_POSES}); g.cast("cpt0_k", SG_POSES, "@cpt0_c.ReturnValue"); g.set("cpt0_p", "PoseSave", inp={"PoseSave": "@cpt0_k.AsSG_Poses"})
    g.call("cpt0_d", K_GS, "DeleteGameInSlot", inp={"SlotName": TEST_SLOT, "UserIndex": "0"}); g.n("cpt0_a", "call_self", function="Abort Custom Pose"); g.set("cpt0_t", "CPoseTest", inp={"CPoseTest": "false"})
    g.chain("cpt0", "cpt0_s", "cpt0_c", "cpt0_p", "cpt0_d", "cpt0_a", "cpt0_t")
    g.custom("cpt1", "Test CPose Reload"); g.set("cpt1_s", "PoseSave", inp={"PoseSave": "None"}); g.n("cpt1_l", "call_self", function="Load Pose Save"); g.chain("cpt1", "cpt1_s", "cpt1_l")
    # a pose with pelvis, spine_01, Breast_L (no pose bone), head and the rotations pitch 1, 2, 3, 4 (+ yaw `yaw` on the first)
    g.custom("cpt2", "Test Store CPose", [param("name", "string"), param("yaw", "float")])
    bones = ["pelvis", "spine_01", "Breast_L", "head"]
    g.n("cpt2_b", "make_array", count=4, type="name", inp={"[%d]" % i: g.lit_name("cpt2_n%d" % i, b) for i, b in enumerate(bones)})
    for i in range(4): g.call("cpt2_r%d" % i, K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": str(float(i + 1)), "Yaw": "@cpt2.yaw" if i == 0 else "0.0"})
    g.n("cpt2_ra", "make_array", count=4, type=S_ROT, inp={"[%d]" % i: "@cpt2_r%d.ReturnValue" % i for i in range(4)})
    g.make("cpt2_m", S_JPOSE, Name="@cpt2.name", Bones="@cpt2_b.Array", Rot="@cpt2_ra.Array", RootHeight="90.0")
    g.n("cpt2_c", "call_self", function="Store Custom Pose", inp={"pose": "@cpt2_m." + SN}); g.set("cpt2_s", "TmpI", inp={"TmpI": "@cpt2_x.ReturnValue"})
    g.call("cpt2_x", K_MATH, "Conv_BoolToInt", inp={"InBool": "@cpt2_c.replaced"}); g.chain("cpt2", "cpt2_c", "cpt2_s")
    # TmpI = how many poses, TmpStr = the name at `index`, TmpStr2 = its bones with the pitch of each ("pelvis:1|spine_01:2|...")
    g.custom("cpt3", "Test CPose Dump", [param("index", "int")]); g.n("cpt3_l", "call_self", function="Load Pose Save")
    arr = cp_arr(g, "cpt3_a"); g.call("cpt3_n", K_ARR, "Array_Length", inp={"TargetArray": arr}); g.set("cpt3_s", "TmpI", inp={"TmpI": "@cpt3_n.ReturnValue"})
    g.call("cpt3_g", K_ARR, "Array_Get", inp={"TargetArray": arr, "Index": "@cpt3.index"}); g.brk("cpt3_b", S_JPOSE, "@cpt3_g.Item"); g.set("cpt3_s1", "TmpStr", inp={"TmpStr": "@cpt3_b.Name"})
    g.set("cpt3_s2", "TmpStr2", inp={"TmpStr2": ""}); g.foreach("cpt3_f", "@cpt3_b.Bones"); g.call("cpt3_r", K_ARR, "Array_Get", inp={"TargetArray": "@cpt3_b.Rot", "Index": "@cpt3_f.Array Index"})
    g.call("cpt3_br", K_MATH, "BreakRotator", inp={"InRot": "@cpt3_r.Item"}); g.call("cpt3_ri", K_MATH, "Round", inp={"A": "@cpt3_br.Pitch"}); g.call("cpt3_rs", K_STR, "Conv_IntToString", inp={"InInt": "@cpt3_ri.ReturnValue"})
    g.call("cpt3_bn", K_STR, "Conv_NameToString", inp={"InName": "@cpt3_f.Array Element"}); g.call("cpt3_c1", K_STR, "Concat_StrStr", inp={"A": "@cpt3_bn.ReturnValue", "B": ":"})
    g.call("cpt3_c2", K_STR, "Concat_StrStr", inp={"A": "@cpt3_c1.ReturnValue", "B": "@cpt3_rs.ReturnValue"}); g.get("cpt3_t", "TmpStr2")
    g.call("cpt3_c3", K_STR, "Concat_StrStr", inp={"A": "@cpt3_t.TmpStr2", "B": "@cpt3_c2.ReturnValue"}); g.call("cpt3_c4", K_STR, "Concat_StrStr", inp={"A": "@cpt3_c3.ReturnValue", "B": "|"})
    g.set("cpt3_s3", "TmpStr2", inp={"TmpStr2": "@cpt3_c4.ReturnValue"}); g.chain("cpt3", "cpt3_l", "cpt3_s", "cpt3_s1", "cpt3_s2", "cpt3_f"); g.chain("cpt3_f", "cpt3_s3")
    g.custom("cpta", "Test Take Rag Pose", [param("index", "int")]); g.call("cpta_i", K_STR, "Conv_IntToString", inp={"InInt": "@cpta.index"})
    g.call("cpta_c", K_STR, "Concat_StrStr", inp={"A": "RagPose:0_", "B": "@cpta_i.ReturnValue"}); g.call("cpta_n", K_STR, "Conv_StringToName", inp={"InString": "@cpta_c.ReturnValue"})
    g.n("cpta_t", "call_self", function="Take Rag Pose", inp={"name": "@cpta_n.ReturnValue"}); g.chain("cpta", "cpta_t")
    # playing, without a Jodi: the state as Start Custom Pose leaves it, then the tick / stop / abort (CPoseTest: the tick only steps the alpha)
    g.custom("cptb", "Test CPose Begin", [param("name", "string")]); g.set("cptb_t", "CPoseTest", inp={"CPoseTest": "true"}); g.set("cptb_c", "CPose", inp={"CPose": "@cptb.name"})
    g.set("cptb_f", "CPoseFade", inp={"CPoseFade": "1"}); g.set("cptb_h", "CPoseHeld", inp={"CPoseHeld": "true"}); g.set("cptb_a", "CPoseAlpha", inp={"CPoseAlpha": "0.0"}); g.chain("cptb", "cptb_t", "cptb_c", "cptb_f", "cptb_h", "cptb_a")
    g.custom("cptc", "Test CPose Tick", [param("dt", "float")]); g.n("cptc_c", "call_self", function="Custom Pose Tick", inp={"dt": "@cptc.dt"}); g.chain("cptc", "cptc_c")
    g.custom("cptd", "Test Stop CPose"); g.n("cptd_c", "call_self", function="Stop Custom Pose"); g.chain("cptd", "cptd_c")
    g.custom("cpte", "Test Abort CPose"); g.n("cpte_c", "call_self", function="Abort Custom Pose"); g.chain("cpte", "cpte_c")
    # props: two props (the mesh paths asked, `bone`, Rel at (10,20,30)) through Attach Pose Props on `target` -> CPosePropComps, TmpI = how many; the removal -> TmpI = how many valid ones are left
    g.custom("cppa", "Test Attach Props", [param("target", "object:" + E_SKELMESHCOMP), param("m1", "string"), param("m2", "string"), param("bone", "name")])
    g.call("cppa_t", K_MATH, "MakeTransform", inp={"Location": "(X=10,Y=20,Z=30)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
    g.make("cppa_p1", S_POSEPROP, Mesh="@cppa.m1", Bone="@cppa.bone", Rel="@cppa_t.ReturnValue"); g.make("cppa_p2", S_POSEPROP, Mesh="@cppa.m2", Bone="@cppa.bone", Rel="@cppa_t.ReturnValue")
    g.n("cppa_a", "make_array", count=2, type="struct:" + S_POSEPROP, inp={"[0]": "@cppa_p1." + S_POSEPROP.rsplit("/", 1)[-1], "[1]": "@cppa_p2." + S_POSEPROP.rsplit("/", 1)[-1]})
    g.n("cppa_c", "call_self", function="Attach Pose Props", inp={"target": "@cppa.target", "props": "@cppa_a.Array"}); g.set("cppa_s", "CPosePropComps", inp={"CPosePropComps": "@cppa_c.comps"})
    g.get("cppa_g", "CPosePropComps"); g.call("cppa_n", K_ARR, "Array_Length", inp={"TargetArray": "@cppa_g.CPosePropComps"}); g.set("cppa_i", "TmpI", inp={"TmpI": "@cppa_n.ReturnValue"})
    g.chain("cppa", "cppa_c", "cppa_s", "cppa_i")
    g.custom("cppr", "Test Remove Props"); g.get("cppr_g", "CPosePropComps"); g.n("cppr_c", "call_self", function="Remove Pose Props", inp={"comps": "@cppr_g.CPosePropComps"})
    g.get("cppr_g2", "CPosePropComps"); g.call("cppr_cl", K_ARR, "Array_Clear", inp={"TargetArray": "@cppr_g2.CPosePropComps"}); g.chain("cppr", "cppr_c", "cppr_cl")
    g.custom("cptf", "Test Start CPose", [param("name", "string")]); g.n("cptf_c", "call_self", function="Start Custom Pose", inp={"name": "@cptf.name"}); g.chain("cptf", "cptf_c")
    # TmpStr = the running pose, TmpI = alpha in percent, TmpStr2 = "held|fade"
    g.custom("cptg", "Test CPose State"); g.get("cptg_c", "CPose"); g.set("cptg_s", "TmpStr", inp={"TmpStr": "@cptg_c.CPose"}); g.get("cptg_a", "CPoseAlpha")
    g.call("cptg_m", K_MATH, "Multiply_FloatFloat", inp={"A": "@cptg_a.CPoseAlpha", "B": "100.0"}); g.call("cptg_r", K_MATH, "Round", inp={"A": "@cptg_m.ReturnValue"}); g.set("cptg_i", "TmpI", inp={"TmpI": "@cptg_r.ReturnValue"})
    g.get("cptg_h", "CPoseHeld"); g.call("cptg_hs", K_STR, "Conv_BoolToString", inp={"InBool": "@cptg_h.CPoseHeld"}); g.get("cptg_f", "CPoseFade"); g.call("cptg_fs", K_STR, "Conv_IntToString", inp={"InInt": "@cptg_f.CPoseFade"})
    g.call("cptg_c1", K_STR, "Concat_StrStr", inp={"A": "@cptg_hs.ReturnValue", "B": "|"}); g.call("cptg_c2", K_STR, "Concat_StrStr", inp={"A": "@cptg_c1.ReturnValue", "B": "@cptg_fs.ReturnValue"})
    g.set("cptg_s2", "TmpStr2", inp={"TmpStr2": "@cptg_c2.ReturnValue"}); g.chain("cptg", "cptg_s", "cptg_i", "cptg_s2")
    # the rotations a pose brings (CPose Fill Map over an empty map): TmpStr2 = "bone:pitch|..." for the bones asked
    g.custom("cpth", "Test CPose Fill", [param("index", "int")]); g.get("cpth_m", "CPoseMap"); g.call("cpth_c", K_MAP, "Map_Clear", inp={"TargetMap": "@cpth_m.CPoseMap"})
    g.n("cpth_f", "call_self", function="CPose Fill Map", inp={"index": "@cpth.index"}); g.get("cpth_m2", "CPoseMap"); g.call("cpth_n", K_MAP, "Map_Length", inp={"TargetMap": "@cpth_m2.CPoseMap"})
    g.set("cpth_s", "TmpI", inp={"TmpI": "@cpth_n.ReturnValue"}); g.get("cpth_m3", "CPoseMap"); g.call("cpth_g", K_MAP, "Map_Find", inp={"TargetMap": "@cpth_m3.CPoseMap", "Key": g.lit_name("cpth_k", "head")})
    g.call("cpth_b", K_MATH, "BreakRotator", inp={"InRot": "@cpth_g.Value"}); g.call("cpth_r", K_MATH, "Round", inp={"A": "@cpth_b.Pitch"}); g.call("cpth_rs", K_STR, "Conv_IntToString", inp={"InInt": "@cpth_r.ReturnValue"})
    g.set("cpth_s2", "TmpStr2", inp={"TmpStr2": "@cpth_rs.ReturnValue"}); g.chain("cpth", "cpth_c", "cpth_f", "cpth_s", "cpth_s2")
    # the tab: TmpStr2 = the pose chips ("Vanilla|Hidden|" - the custom poses have none, only "Hidden" for a hidden one); a click on a pose's tile
    g.custom("cpti", "Test CPose Groups"); g.n("cpti_c", "call_self", function="Collect Pose Rows"); g.n("cpti_g", "call_self", function="Pose Groups"); g.set("cpti_s", "TmpStr2", inp={"TmpStr2": ""})
    g.foreach("cpti_f", "@cpti_g.groups"); g.call("cpti_n", K_STR, "Conv_NameToString", inp={"InName": "@cpti_f.Array Element"}); g.get("cpti_t", "TmpStr2")
    g.call("cpti_c1", K_STR, "Concat_StrStr", inp={"A": "@cpti_t.TmpStr2", "B": "@cpti_n.ReturnValue"}); g.call("cpti_c2", K_STR, "Concat_StrStr", inp={"A": "@cpti_c1.ReturnValue", "B": "|"})
    g.set("cpti_s2", "TmpStr2", inp={"TmpStr2": "@cpti_c2.ReturnValue"}); g.chain("cpti", "cpti_c", "cpti_g", "cpti_s", "cpti_f"); g.chain("cpti_f", "cpti_s2")
    # the sidebar entry "Custom": TmpI = its count, TmpI2 = how many of them the search and the chip keep
    g.custom("cptn", "Test CPose Counts"); g.n("cptn_c", "call_self", function="Count Pose Cats"); g.n("cptn_a", "call_self", function="Pose Cat Count", inp={"cat": GROUP, "filtered": "false"})
    g.n("cptn_f", "call_self", function="Pose Cat Count", inp={"cat": GROUP, "filtered": "true"}); g.set("cptn_s", "TmpI", inp={"TmpI": "@cptn_a.n"}); g.set("cptn_s2", "TmpIdx", inp={"TmpIdx": "@cptn_f.n"})
    g.chain("cptn", "cptn_c", "cptn_a", "cptn_f", "cptn_s", "cptn_s2")
    g.custom("cptj", "Test CPose Tile Index", [param("name", "name")]); g.n("cptj_c", "call_self", function="CPose Tile Index", inp={"name": "@cptj.name"}); g.set("cptj_s", "TmpI", inp={"TmpI": "@cptj_c.index"}); g.chain("cptj", "cptj_c", "cptj_s")
    g.custom("cptk", "Test CPose Toggle", [param("name", "name"), param("hidden", "bool")]); g.branch("cptk_b", "@cptk.hidden")
    g.n("cptk_h", "call_self", function="Toggle CPose Hidden", inp={"name": "@cptk.name"}); g.n("cptk_f", "call_self", function="Toggle CPose Favorite", inp={"name": "@cptk.name"}); g.chain("cptk", "cptk_b", "cptk_h"); g.chain("cptk_b:else", "cptk_f")
    # sharing: the pose at `index` as a document -> TmpStr; a document through check (drops what is here already) and import
    g.custom("cptl", "Test CPose Share Export", [param("index", "int")]); g.n("cptl_b", "call_self", function="Share Begin"); g.n("cptl_a", "call_self", function="Share Add Pose", inp={"index": "@cptl.index"})
    g.n("cptl_e", "call_self", function="Share End"); g.set("cptl_s", "TmpStr", inp={"TmpStr": "@cptl_e.text"}); g.chain("cptl", "cptl_b", "cptl_a", "cptl_e", "cptl_s")
    g.custom("cptm", "Test CPose Share Import", [param("text", "string")]); g.n("cptm_p", "call_self", function="Share Parse", inp={"text": "@cptm.text"}); g.n("cptm_c", "call_self", function="Share Check")
    g.n("cptm_i", "call_self", function="Share Import", inp={"drop_missing": "false", "save": "false"}); g.set("cptm_s", "TmpI", inp={"TmpI": "@cptm_c.left"})
    g.get("cptm_g", "ShImpN"); g.call("cptm_f", K_MAP, "Map_Find", inp={"TargetMap": "@cptm_g.ShImpN", "Key": g.lit_name("cptm_k", "posebad")}); g.set("cptm_b", "TmpIdx", inp={"TmpIdx": "@cptm_f.Value"})   # left out by CPose Check
    g.chain("cptm", "cptm_p", "cptm_c", "cptm_i", "cptm_s", "cptm_b")
    g.custom("cpt4", "Test Rename CPose", [param("index", "int"), param("name", "string")]); g.n("cpt4_c", "call_self", function="Rename Custom Pose", inp={"index": "@cpt4.index", "name": "@cpt4.name"})
    g.call("cpt4_x", K_MATH, "Conv_BoolToInt", inp={"InBool": "@cpt4_c.ok"}); g.set("cpt4_s", "TmpI", inp={"TmpI": "@cpt4_x.ReturnValue"}); g.chain("cpt4", "cpt4_c", "cpt4_s")
    g.custom("cpt5", "Test Delete CPose", [param("index", "int")]); g.n("cpt5_c", "call_self", function="Delete Custom Pose", inp={"index": "@cpt5.index"}); g.chain("cpt5", "cpt5_c")
    g.custom("cpt6", "Test Unique CPose", [param("name", "string")]); g.n("cpt6_c", "call_self", function="Unique CPose Name", inp={"name": "@cpt6.name"}); g.set("cpt6_s", "TmpStr", inp={"TmpStr": "@cpt6_c.unique"}); g.chain("cpt6", "cpt6_c", "cpt6_s")
    # a favourite / hidden mark on a pose (as the tab's menu sets it), and whether a key is marked: TmpI = favourite + 2 * hidden
    g.custom("cpt7", "Test CPose Mark", [param("name", "string"), param("hidden", "bool")]); k = key_of(g, "cpt7_k", "@cpt7.name"); g.branch("cpt7_b", "@cpt7.hidden")
    g.get("cpt7_f", "Favorites"); g.call("cpt7_af", K_ARR, "Array_AddUnique", inp={"TargetArray": "@cpt7_f.Favorites", "NewItem": k})
    g.get("cpt7_h", "HiddenItems"); g.call("cpt7_ah", K_ARR, "Array_AddUnique", inp={"TargetArray": "@cpt7_h.HiddenItems", "NewItem": k}); g.chain("cpt7", "cpt7_b", "cpt7_ah"); g.chain("cpt7_b:else", "cpt7_af")
    g.custom("cpt8", "Test CPose Marks", [param("name", "string")]); k8 = key_of(g, "cpt8_k", "@cpt8.name")
    g.get("cpt8_f", "Favorites"); g.call("cpt8_cf", K_ARR, "Array_Contains", inp={"TargetArray": "@cpt8_f.Favorites", "ItemToFind": k8}); g.call("cpt8_fi", K_MATH, "Conv_BoolToInt", inp={"InBool": "@cpt8_cf.ReturnValue"})
    g.get("cpt8_h", "HiddenItems"); g.call("cpt8_ch", K_ARR, "Array_Contains", inp={"TargetArray": "@cpt8_h.HiddenItems", "ItemToFind": k8}); g.call("cpt8_hi", K_MATH, "Conv_BoolToInt", inp={"InBool": "@cpt8_ch.ReturnValue"})
    g.call("cpt8_h2", K_MATH, "Multiply_IntInt", inp={"A": "@cpt8_hi.ReturnValue", "B": "2"}); g.call("cpt8_sum", K_MATH, "Add_IntInt", inp={"A": "@cpt8_fi.ReturnValue", "B": "@cpt8_h2.ReturnValue"})
    g.set("cpt8_s", "TmpI", inp={"TmpI": "@cpt8_sum.ReturnValue"}); g.chain("cpt8", "cpt8_s")
    g.custom("cpt9", "Test CPose Unmark", [param("name", "string")]); k9 = key_of(g, "cpt9_k", "@cpt9.name")
    g.get("cpt9_f", "Favorites"); g.call("cpt9_rf", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@cpt9_f.Favorites", "Item": k9})
    g.get("cpt9_h", "HiddenItems"); g.call("cpt9_rh", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@cpt9_h.HiddenItems", "Item": k9}); g.chain("cpt9", "cpt9_rf", "cpt9_rh")
    # CPose Check on a made pose: nbones bones, nrot rotations, nrootrots pelvis rotations, Frames / Rate as given -> TmpI = the code
    g.custom("cpzk", "Test CPose Check", [param("frames", "int"), param("rate", "float"), param("nbones", "int"), param("nrot", "int"), param("nrootrots", "int"), param("nheights", "int"), param("nshift", "int"), param("kind", "string"), param("npartrot", "int"), param("name", "string")])
    rs = []
    for k, (var_, size) in enumerate([("CPoseBonesTmp", "nbones"), ("CPoseRotsTmp", "nrot"), ("CPoseRootTmp", "nrootrots"), ("CPoseHtTmp", "nheights"), ("CPoseShTmp", "nshift"), ("CPosePRotTmp", "npartrot")]):
        g.get("cpzk_g%d" % k, var_); g.call("cpzk_z%d" % k, K_ARR, "Array_Resize", inp={"TargetArray": "@cpzk_g%d.%s" % (k, var_), "Size": "@cpzk." + size}); rs.append("cpzk_z%d" % k)
    for k, v in enumerate(["CPoseBonesTmp", "CPoseRotsTmp", "CPoseRootTmp", "CPoseHtTmp", "CPoseShTmp", "CPosePRotTmp"]): g.get("cpzk_h%d" % k, v)
    g.make("cpzk_p", S_POSEPARTNER, Kind="@cpzk.kind", Bones="@cpzk_h0.CPoseBonesTmp", Rot="@cpzk_h5.CPosePRotTmp")
    g.make("cpzk_m", S_JPOSE, Name="@cpzk.name", Bones="@cpzk_h0.CPoseBonesTmp", Rot="@cpzk_h1.CPoseRotsTmp", Frames="@cpzk.frames", Rate="@cpzk.rate", RootRots="@cpzk_h2.CPoseRootTmp",
           RootHeights="@cpzk_h3.CPoseHtTmp", RootShift="@cpzk_h4.CPoseShTmp", Partner="@cpzk_p." + S_POSEPARTNER.rsplit("/", 1)[-1])
    g.n("cpzk_c", "call_self", function="CPose Check", inp={"pose": "@cpzk_m." + SN}); g.set("cpzk_s", "TmpI", inp={"TmpI": "@cpzk_c.code"}); g.chain("cpzk", *rs, "cpzk_c", "cpzk_s")
    # the stored pose at `index`: TmpI = its CPose Check code, TmpStr = its Frames (an old save has 0: a still pose)
    g.custom("cpzl", "Test CPose Check Stored", [param("index", "int")]); g.n("cpzl_l", "call_self", function="Load Pose Save")
    g.call("cpzl_g", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "cpzl_a"), "Index": "@cpzl.index"}); g.brk("cpzl_b", S_JPOSE, "@cpzl_g.Item")
    g.n("cpzl_c", "call_self", function="CPose Check", inp={"pose": "@cpzl_g.Item"}); g.set("cpzl_s", "TmpI", inp={"TmpI": "@cpzl_c.code"})
    g.call("cpzl_f", K_STR, "Conv_IntToString", inp={"InInt": "@cpzl_b.Frames"}); g.set("cpzl_s2", "TmpStr", inp={"TmpStr": "@cpzl_f.ReturnValue"}); g.chain("cpzl", "cpzl_l", "cpzl_c", "cpzl_s", "cpzl_s2")
    # an animated pose stored: nbones bones, nrot rotations, Frames -> kept unfiltered; TmpI of the Dump shows the count (Test CPose Dump)
    g.custom("cpzm", "Test Store Animated CPose", [param("name", "string"), param("frames", "int"), param("nbones", "int"), param("nrot", "int")])
    for k, (var_, size) in enumerate([("CPoseBonesTmp", "nbones"), ("CPoseRotsTmp", "nrot")]):
        g.get("cpzm_g%d" % k, var_); g.call("cpzm_z%d" % k, K_ARR, "Array_Resize", inp={"TargetArray": "@cpzm_g%d.%s" % (k, var_), "Size": "@cpzm." + size})
    g.get("cpzm_h0", "CPoseBonesTmp"); g.get("cpzm_h1", "CPoseRotsTmp")
    g.make("cpzm_m", S_JPOSE, Name="@cpzm.name", Bones="@cpzm_h0.CPoseBonesTmp", Rot="@cpzm_h1.CPoseRotsTmp", Frames="@cpzm.frames", Rate="30.0")
    g.n("cpzm_c", "call_self", function="Store Custom Pose", inp={"pose": "@cpzm_m." + SN}); g.chain("cpzm", "cpzm_z0", "cpzm_z1", "cpzm_c")
    # BPI_AltUIPoses (tests/editor/test_cposes_anim.py): Save Pose on a made pose (nbones bones, nrot rotations, Frames / Rate, Loop set) -> TmpStr = Name, TmpI = Result
    g.custom("cpzs", "Test Iface Save Pose", [param("name", "string"), param("frames", "int"), param("rate", "float"), param("nbones", "int"), param("nrot", "int"), param("replace", "bool")])
    for k, (var_, size) in enumerate([("CPoseBonesTmp", "nbones"), ("CPoseRotsTmp", "nrot")]):
        g.get("cpzs_g%d" % k, var_); g.call("cpzs_z%d" % k, K_ARR, "Array_Resize", inp={"TargetArray": "@cpzs_g%d.%s" % (k, var_), "Size": "@cpzs." + size})
    g.get("cpzs_h0", "CPoseBonesTmp"); g.get("cpzs_h1", "CPoseRotsTmp")
    g.make("cpzs_m", S_JPOSE, Name="@cpzs.name", Bones="@cpzs_h0.CPoseBonesTmp", Rot="@cpzs_h1.CPoseRotsTmp", Frames="@cpzs.frames", Rate="@cpzs.rate", Loop="true")
    g.n("cpzs_c", "call_self", function="Save Pose", inp={"Pose": "@cpzs_m." + SN, "Replace": "@cpzs.replace"})
    g.set("cpzs_n", "TmpStr", inp={"TmpStr": "@cpzs_c.Name"}); g.set("cpzs_r", "TmpI", inp={"TmpI": "@cpzs_c.Result"})
    g.chain("cpzs", "cpzs_z0", "cpzs_z1", "cpzs_c", "cpzs_n", "cpzs_r")
    # Play Pose / Pose Version through the interface functions: TmpI = Ok (0/1) / Version
    g.custom("cpzt", "Test Iface Play Pose", [param("name", "string")]); g.n("cpzt_c", "call_self", function="Play Pose", inp={"Name": "@cpzt.name"})
    g.call("cpzt_i", K_MATH, "Conv_BoolToInt", inp={"InBool": "@cpzt_c.Ok"}); g.set("cpzt_s", "TmpI", inp={"TmpI": "@cpzt_i.ReturnValue"}); g.chain("cpzt", "cpzt_c", "cpzt_s")
    g.custom("cpzu", "Test Iface Version"); g.n("cpzu_c", "call_self", function="Pose Version"); g.set("cpzu_s", "TmpI", inp={"TmpI": "@cpzu_c.Version"}); g.chain("cpzu", "cpzu_c", "cpzu_s")
    # animated playback (tests/editor/test_cposes_anim.py): a pose of `frames` frames with the bones pelvis and HEAD (capitals: the column is
    # found case-insensitively), pelvis still, head yaw = 10 x frame; stored and loaded (CPose Anim Load) at once
    g.custom("cpzn", "Test Store Anim CPose", [param("name", "string"), param("frames", "int"), param("rate", "float"), param("loop", "bool")])
    g.get("cpzn_g", "CPoseRotsTmp"); g.call("cpzn_c", K_ARR, "Array_Clear", inp={"TargetArray": "@cpzn_g.CPoseRotsTmp"})
    g.call("cpzn_l", K_MATH, "Subtract_IntInt", inp={"A": "@cpzn.frames", "B": "1"}); g.n("cpzn_f", "macro", name="ForLoop", inp={"First Index": "0", "Last Index": "@cpzn_l.ReturnValue"})
    g.call("cpzn_r0", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "0.0"}); g.call("cpzn_fi", K_MATH, "Conv_IntToFloat", inp={"InInt": "@cpzn_f.Index"})
    g.call("cpzn_y", K_MATH, "Multiply_FloatFloat", inp={"A": "@cpzn_fi.ReturnValue", "B": "10.0"}); g.call("cpzn_r1", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "@cpzn_y.ReturnValue"})
    g.get("cpzn_g1", "CPoseRotsTmp"); g.call("cpzn_a0", K_ARR, "Array_Add", inp={"TargetArray": "@cpzn_g1.CPoseRotsTmp", "NewItem": "@cpzn_r0.ReturnValue"})
    g.get("cpzn_g2", "CPoseRotsTmp"); g.call("cpzn_a1", K_ARR, "Array_Add", inp={"TargetArray": "@cpzn_g2.CPoseRotsTmp", "NewItem": "@cpzn_r1.ReturnValue"})
    g.n("cpzn_b", "make_array", count=2, type="name", inp={"[0]": g.lit_name("cpzn_n0", "pelvis"), "[1]": g.lit_name("cpzn_n1", "HEAD")}); g.get("cpzn_g3", "CPoseRotsTmp")
    g.make("cpzn_m", S_JPOSE, Name="@cpzn.name", Bones="@cpzn_b.Array", Rot="@cpzn_g3.CPoseRotsTmp", RootHeight="90.0", Frames="@cpzn.frames", Rate="@cpzn.rate", Loop="@cpzn.loop")
    g.n("cpzn_s", "call_self", function="Store Custom Pose", inp={"pose": "@cpzn_m." + SN}); g.n("cpzn_x", "call_self", function="CPose Index", inp={"name": "@cpzn.name"})
    g.n("cpzn_ld", "call_self", function="CPose Anim Load", inp={"index": "@cpzn_x.index"})
    g.chain("cpzn", "cpzn_c", "cpzn_f"); g.chain("cpzn_f", "cpzn_a0", "cpzn_a1"); g.chain("cpzn_f:Completed", "cpzn_s", "cpzn_x", "cpzn_ld")
    # where `t` lies in the loaded pose: TmpI = frame i, TmpIdx = frame j, TmpFloat = the blend
    g.custom("cpzo", "Test CPose Frame", [param("t", "float")]); g.n("cpzo_f", "call_self", function="CPose Frame Pos", inp={"t": "@cpzo.t"})
    g.set("cpzo_i", "TmpI", inp={"TmpI": "@cpzo_f.i"}); g.set("cpzo_j", "TmpIdx", inp={"TmpIdx": "@cpzo_f.j"}); g.set("cpzo_a", "TmpFloat", inp={"TmpFloat": "@cpzo_f.a"}); g.chain("cpzo", "cpzo_i", "cpzo_j", "cpzo_a")
    # the head's yaw at `t` through its column (TmpFloat; -999: no column for the head)
    g.custom("cpzp", "Test CPose Sample Head", [param("t", "float")]); g.n("cpzp_f", "call_self", function="CPose Frame Pos", inp={"t": "@cpzp.t"})
    g.get("cpzp_c", "CPoseCols"); g.call("cpzp_g", K_ARR, "Array_Get", inp={"TargetArray": "@cpzp_c.CPoseCols", "Index": str(pb.BONE_NAMES.index("head") - 1)})
    g.call("cpzp_v", K_MATH, "GreaterEqual_IntInt", inp={"A": "@cpzp_g.Item", "B": "0"}); g.branch("cpzp_b", "@cpzp_v.ReturnValue")
    g.n("cpzp_s", "call_self", function="CPose Sample", inp={"col": "@cpzp_g.Item", "i": "@cpzp_f.i", "j": "@cpzp_f.j", "a": "@cpzp_f.a"}); g.call("cpzp_r", K_MATH, "BreakRotator", inp={"InRot": "@cpzp_s.rot"})
    g.set("cpzp_y", "TmpFloat", inp={"TmpFloat": "@cpzp_r.Yaw"}); g.set("cpzp_n", "TmpFloat", inp={"TmpFloat": "-999.0"}); g.chain("cpzp", "cpzp_b", "cpzp_y"); g.chain("cpzp_b:else", "cpzp_n")
    # the playback state: TmpI = CPoseI, TmpIdx = CPoseJ, TmpFloat = CPoseA, TmpStr = "frames|columns|time in ms"
    g.custom("cpzq", "Test CPose Anim Now"); g.get("cpzq_i", "CPoseI"); g.get("cpzq_j", "CPoseJ"); g.get("cpzq_a", "CPoseA")
    g.set("cpzq_si", "TmpI", inp={"TmpI": "@cpzq_i.CPoseI"}); g.set("cpzq_sj", "TmpIdx", inp={"TmpIdx": "@cpzq_j.CPoseJ"}); g.set("cpzq_sa", "TmpFloat", inp={"TmpFloat": "@cpzq_a.CPoseA"})
    g.get("cpzq_f", "CPoseFrames"); g.get("cpzq_c", "CPoseCols"); g.call("cpzq_n", K_ARR, "Array_Length", inp={"TargetArray": "@cpzq_c.CPoseCols"}); g.get("cpzq_t", "CPoseTime")
    g.call("cpzq_tm", K_MATH, "Multiply_FloatFloat", inp={"A": "@cpzq_t.CPoseTime", "B": "1000.0"}); g.call("cpzq_tr", K_MATH, "Round", inp={"A": "@cpzq_tm.ReturnValue"})
    parts = ["@cpzq_fs.ReturnValue", "@cpzq_ns.ReturnValue", "@cpzq_ts.ReturnValue"]
    g.call("cpzq_fs", K_STR, "Conv_IntToString", inp={"InInt": "@cpzq_f.CPoseFrames"}); g.call("cpzq_ns", K_STR, "Conv_IntToString", inp={"InInt": "@cpzq_n.ReturnValue"}); g.call("cpzq_ts", K_STR, "Conv_IntToString", inp={"InInt": "@cpzq_tr.ReturnValue"})
    g.call("cpzq_c1", K_STR, "Concat_StrStr", inp={"A": parts[0], "B": "|"}); g.call("cpzq_c2", K_STR, "Concat_StrStr", inp={"A": "@cpzq_c1.ReturnValue", "B": parts[1]})
    g.call("cpzq_c3", K_STR, "Concat_StrStr", inp={"A": "@cpzq_c2.ReturnValue", "B": "|"}); g.call("cpzq_c4", K_STR, "Concat_StrStr", inp={"A": "@cpzq_c3.ReturnValue", "B": parts[2]})
    g.set("cpzq_ss", "TmpStr", inp={"TmpStr": "@cpzq_c4.ReturnValue"}); g.chain("cpzq", "cpzq_si", "cpzq_sj", "cpzq_sa", "cpzq_ss")
    # a pose bone's column in the loaded recording (TmpI; -1: the recording lacks it); k = its place in BONE_NAMES[1:]
    g.custom("cpzr", "Test CPose Col", [param("k", "int")]); g.get("cpzr_c", "CPoseCols"); g.call("cpzr_g", K_ARR, "Array_Get", inp={"TargetArray": "@cpzr_c.CPoseCols", "Index": "@cpzr.k"})
    g.set("cpzr_s", "TmpI", inp={"TmpI": "@cpzr_g.Item"}); g.chain("cpzr", "cpzr_s")
