"""Custom poses: a pose a Jodi ragdoll copy was put into by hand, taken over for Jodi herself
(internal design notes).

A list of its own in Saved/SaveGames/AltUI_Poses.sav (SG_Poses.Poses, S_JodiPose) - apart from the ragdoll poses (SG_Ragdolls):
a pose gets here only by "use for Jodi" and lives on its own from then on. Of the bones a ragdoll pose carries only the ones
of pose_bones.POSE_BONES are kept. Names are unique, case does not matter (they end up in FNames: tile "cpose:<name>", which is
also the key in Favorites / HiddenItems)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *
from gen_manager import S_JPOSE, SG_POSES, POSE_SLOT
import pose_bones as pb

KEY_PREFIX = "cpose:"
GROUP = "AltUI_Custom"   # the Poses tab's sidebar entry of the custom poses, under "Posture" (no pose category or chapter row can be this)
S_ROT = "struct:/Script/CoreUObject.Rotator"
E_INSET = "/Script/Engine.InputSettings"; S_ACTMAP = "/Script/Engine.InputActionKeyMapping"; E_ANIMI = "/Script/Engine.AnimInstance"
E_CAPSULE = "/Script/Engine.CapsuleComponent"; S_POSESNAP = "/Script/Engine.PoseSnapshot"
CPOSE_FADE = 0.4   # seconds to blend the pose in and out, as the game's Stop Action Animation blends its montages out
END_ACTIONS = ["Use", "Gamepad_Use", "Jump", "Gamepad_Jump"]   # the game's input actions that end a pose of its own; AltUI has to watch them for a custom pose
GAZE_MORPHS = [("Face_Eye2Right", 1.0, "GazeSide"), ("Face_Eye2Left", -1.0, "GazeSide"), ("Face_Eye2Up", 1.0, "GazeUp"), ("Face_Eye2Down", -1.0, "GazeUp")]   # as the ragdoll's Set Gaze
SN = S_JPOSE.rsplit("/", 1)[-1]

# PoseSave: the save object (Load Pose Save); CPoseSlot: its slot (a test uses one of its own);
# CPose: the pose Jodi is in ("" = none), CPoseAlpha 0..1 = ABP_BodyScale.APose, CPoseFade +1 in / -1 out, CPoseHeld = the move input is ignored for it
VARS = [var("PoseSave", "object:" + SG_POSES), var("CPoseSlot", "string", default=POSE_SLOT),
        var("CPose", "string"), var("CPoseAlpha", "float"), var("CPoseFade", "int"),   # CPoseHeld: gen_manager.py (the Foot IK driver reads it)
        var("CPoseAbp", "object:/Script/Engine.AnimInstance"),   # the post-process instance the pose was written into: another one (body change, cutscene re-init) ends it
        var("CPoseTmp", "struct:" + S_JPOSE), var("CPoseSnap", "struct:/Script/Engine.PoseSnapshot"), var("CPoseMap", "name", "map", value_type=S_ROT), var("CPoseStart", "int"), var("CPoseTest", "bool"),
        var("CPoseIdx", "int"), var("CPoseOk", "bool"), var("CPoseHid", "bool"), var("CPoseStr", "string"), var("CPoseName", "string"), var("CPoseBonesTmp", "name", "array"), var("CPoseRotsTmp", S_ROT, "array")]


def cp_arr(g, p):
    """PoseSave.Poses as a pin (after Load Pose Save)."""
    g.get(p + "s", "PoseSave"); g.get(p, "Poses", cls=SG_POSES); g.link(p + "s.PoseSave", p + ".self"); return "@%s.Poses" % p


def key_of(g, p, name_pin):
    """The tile / favourites name of a pose: cpose:<name>."""
    g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": KEY_PREFIX, "B": name_pin}); g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p})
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


def f_store_custom_pose():
    """Into PoseSave.Poses and onto disk: the name trimmed (empty: nothing); of the bones only those of POSE_BONES, each with its
    rotation; the same name (case does not matter) is replaced in its place, otherwise added. replaced: it took a pose's place."""
    g = G(); g.brk("bi", S_JPOSE, "@entry.pose"); nm = trimmed(g, "tr", "@bi.Name")
    g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); g.call("emp", K_STR, "IsEmpty", inp={"InString": nm}); g.branch("bemp", "@emp.ReturnValue")
    g.get("cb0", "CPoseBonesTmp"); g.call("clb", K_ARR, "Array_Clear", inp={"TargetArray": "@cb0.CPoseBonesTmp"})
    g.get("cr0", "CPoseRotsTmp"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@cr0.CPoseRotsTmp"})
    g.n("ba", "make_array", count=len(pb.BONE_NAMES), type="name", inp={"[%d]" % i: g.lit_name("bn%d" % i, b) for i, b in enumerate(pb.BONE_NAMES)})
    g.foreach("fb", "@bi.Bones"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@ba.Array", "ItemToFind": "@fb.Array Element"})
    g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@bi.Rot", "IndexToTest": "@fb.Array Index"})   # a pose with fewer rotations than bones: the rest is left out
    g.call("keep", K_MATH, "BooleanAND", inp={"A": "@has.ReturnValue", "B": "@vi.ReturnValue"}); g.branch("bk", "@keep.ReturnValue")
    g.get("cb1", "CPoseBonesTmp"); g.call("ab", K_ARR, "Array_Add", inp={"TargetArray": "@cb1.CPoseBonesTmp", "NewItem": "@fb.Array Element"})
    g.call("gr", K_ARR, "Array_Get", inp={"TargetArray": "@bi.Rot", "Index": "@fb.Array Index"})
    g.get("cr1", "CPoseRotsTmp"); g.call("ar", K_ARR, "Array_Add", inp={"TargetArray": "@cr1.CPoseRotsTmp", "NewItem": "@gr.Item"})
    g.get("cb2", "CPoseBonesTmp"); g.get("cr2", "CPoseRotsTmp")
    g.make("mp", S_JPOSE, Name=nm, Bones="@cb2.CPoseBonesTmp", Rot="@cr2.CPoseRotsTmp", RootRot="@bi.RootRot", RootHeight="@bi.RootHeight",
           GazeSide="@bi.GazeSide", GazeUp="@bi.GazeUp", HasGaze="@bi.HasGaze")
    g.n("ix", "call_self", function="CPose Index", inp={"name": nm}); g.call("fnd", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bf", "@fnd.ReturnValue")
    g.call("set", K_ARR, "Array_Set", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@ix.index", "Item": "@mp." + SN, "bSizeToFit": "false"}); g.set("s1", "CPoseOk", inp={"CPoseOk": "true"})
    g.call("add", K_ARR, "Array_Add", inp={"TargetArray": cp_arr(g, "pb"), "NewItem": "@mp." + SN})
    g.n("sv", "call_self", function="Save Pose Save"); g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.replaced")
    g.chain("entry", "s0", "bemp", "return"); g.chain("bemp:else", "clb", "clr", "fb"); g.chain("fb", "bk", "ab", "ar")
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
    g.get("gcp", "CPose"); g.get("gold2", "CPoseStr"); g.call("run", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@gold2.CPoseStr"}); g.branch("brun", "@run.ReturnValue")
    g.set("scp", "CPose", inp={"CPose": nm})
    g.call("ge2", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pg2"), "Index": "@entry.index"}); g.brk("bo2", S_JPOSE, "@ge2.Item")
    g.make("mp", S_JPOSE, Name=nm, Bones="@bo2.Bones", Rot="@bo2.Rot", RootRot="@bo2.RootRot", RootHeight="@bo2.RootHeight", GazeSide="@bo2.GazeSide", GazeUp="@bo2.GazeUp", HasGaze="@bo2.HasGaze")
    g.call("set", K_ARR, "Array_Set", inp={"TargetArray": cp_arr(g, "ps"), "Index": "@entry.index", "Item": "@mp." + SN, "bSizeToFit": "false"})
    g.n("sv", "call_self", function="Save Pose Save"); g.n("ss", "call_self", function="Save Settings"); g.set("s1", "CPoseOk", inp={"CPoseOk": "true"})
    g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.ok")
    g.chain("entry", "s0", "ld", "bpre", "ix", "bok", "sold", fav[0], fav[1], fav[2], hid[0]); g.chain(fav[1] + ":else", hid[0])
    g.chain(hid[0], hid[1], hid[2], "brun"); g.chain(hid[1] + ":else", "brun"); g.chain("brun", "scp", "set"); g.chain("brun:else", "set")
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
    g.call("rm", K_ARR, "Array_Remove", inp={"TargetArray": cp_arr(g, "pr"), "IndexToRemove": "@entry.index"})
    g.n("sv", "call_self", function="Save Pose Save"); g.n("ss", "call_self", function="Save Settings")
    g.get("gcp", "CPose"); g.get("gold2", "CPoseStr"); g.call("run", K_STR, "EqualEqual_StriStri", inp={"A": "@gcp.CPose", "B": "@gold2.CPoseStr"}); g.branch("brun", "@run.ReturnValue")
    g.n("ab", "call_self", function="Abort Custom Pose")
    g.chain("entry", "ld", "bv", "sold", "brun", "ab", "rf"); g.chain("brun:else", "rf"); g.chain("rf", "rh", "rm", "sv", "ss")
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
    end of her capsule). The gaze morphs as on the ragdoll. A body without ABP_BodyScale: ok = false, nothing written."""
    g = G(); g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); mesh = jodi_mesh(g, "gm")
    g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": mesh}); g.cast("ck", P_ABP, "@ppi.ReturnValue", pure=False, miss="ignore"); abp = "@ck.AsABP Body Scale"
    g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@entry.index"}); g.brk("bp", S_JPOSE, "@ge.Item")
    g.set("sabp", "CPoseAbp", inp={"CPoseAbp": "@ppi.ReturnValue"})
    # 1. the mesh's own local rotations, 2. the pose's on top
    g.get("gsn", "CPoseSnap"); g.call("sn", E_SKELMESHCOMP, "SnapshotPose", inp={"self": mesh, "Snapshot": "@gsn.CPoseSnap"}); g.get("gsn2", "CPoseSnap"); g.brk("bs", S_POSESNAP, "@gsn2.CPoseSnap")
    g.get("gm0", "CPoseMap"); g.call("clm", K_MAP, "Map_Clear", inp={"TargetMap": "@gm0.CPoseMap"})
    g.foreach("fs", "@bs.BoneNames"); g.call("gst", K_ARR, "Array_Get", inp={"TargetArray": "@bs.LocalTransforms", "Index": "@fs.Array Index"}); g.call("bst", K_MATH, "BreakTransform", inp={"InTransform": "@gst.Item"})
    g.get("gm1", "CPoseMap"); g.call("ms", K_MAP, "Map_Add", inp={"TargetMap": "@gm1.CPoseMap", "Key": "@fs.Array Element", "Value": "@bst.Rotation"})
    g.n("fill", "call_self", function="CPose Fill Map", inp={"index": "@entry.index"})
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
    # gaze
    g.branch("bgz", "@bp.HasGaze"); mts = []
    for i, (morph, sign, field) in enumerate(GAZE_MORPHS):
        g.call("gv%d" % i, K_MATH, "Multiply_FloatFloat", inp={"A": "@bp." + field, "B": str(sign)}); g.call("gx%d" % i, K_MATH, "FMax", inp={"A": "@gv%d.ReturnValue" % i, "B": "0.0"})
        g.call("mt%d" % i, E_SKELMESHCOMP, "SetMorphTarget", inp={"self": mesh, "MorphTargetName": morph, "Value": "@gx%d.ReturnValue" % i, "bRemoveZeroWeight": "false"}); mts.append("mt%d" % i)
    g.set("s1", "CPoseOk", inp={"CPoseOk": "true"}); g.get("gok", "CPoseOk"); g.link("gok.CPoseOk", "return.ok")
    g.chain("entry", "s0", "ck", "sabp", "sn", "clm", "fs"); g.chain("ck:CastFailed", "return"); g.chain("fs", "ms")
    g.chain("fs:Completed", "fill", *sets, "wpr", "wpl", "s1", "bgz", *mts, "return"); g.chain("bgz:else", "return")
    return fn("CPose Write Pose", [param("index", "int")], [param("ok", "bool")], graph=g)


def f_cpose_fill_map():
    """The rotations of the custom pose at `index` into CPoseMap (bone -> local rotation), over what is there."""
    g = G(); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@entry.index"}); g.brk("bp", S_JPOSE, "@ge.Item")
    g.foreach("fb", "@bp.Bones"); g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@bp.Rot", "IndexToTest": "@fb.Array Index"}); g.branch("bv", "@vi.ReturnValue")
    g.call("gr", K_ARR, "Array_Get", inp={"TargetArray": "@bp.Rot", "Index": "@fb.Array Index"})
    g.get("gm", "CPoseMap"); g.call("ma", K_MAP, "Map_Add", inp={"TargetMap": "@gm.CPoseMap", "Key": "@fb.Array Element", "Value": "@gr.Item"})
    g.chain("entry", "fb"); g.chain("fb", "bv", "ma")
    return fn("CPose Fill Map", [param("index", "int")], graph=g)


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
    g.call("gp", K_MATH, "BooleanOR", inp={"A": "@nx.ReturnValue", "B": "@cu.ReturnValue"}); g.branch("bgp", "@gp.ReturnValue"); g.n("sp", "call_self", function="Stop Pose")
    g.get("gpl2", "Player"); g.call("hw", P_JODI, "Holster Weapon", inp={"self": "@gpl2.Player", "immediately": "true"})
    g.get("gpl3", "Player"); g.call("fo", P_JODI, "Turn Off Flashlight Immediately", inp={"self": "@gpl3.Player", "use flashlight": "false"})
    g.get("gix2", "CPoseStart"); g.n("wp", "call_self", function="CPose Write Pose", inp={"index": "@gix2.CPoseStart"}); g.branch("bwp", "@wp.ok")
    g.get("gh", "CPoseHeld"); g.branch("bh", "@gh.CPoseHeld"); g.get("gpc", "PC"); g.call("ign", E_CTRL, "SetIgnoreMoveInput", inp={"self": "@gpc.PC", "bNewMoveInput": "true"}); g.set("sh", "CPoseHeld", inp={"CPoseHeld": "true"})
    g.get("gix3", "CPoseStart"); g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp_arr(g, "pa"), "Index": "@gix3.CPoseStart"}); g.brk("bp", S_JPOSE, "@ge.Item")
    g.set("sc", "CPose", inp={"CPose": "@bp.Name"}); g.set("sf", "CPoseFade", inp={"CPoseFade": "1"}); g.n("rp", "call_self", function="Refresh Pose Marks")
    g.chain("entry", "ix", "six", "bfnd", "bvp", "bok", "eip", "bgp", "sp", "hw"); g.chain("bgp:else", "hw")
    g.chain("hw", "fo", "wp", "bwp", "bh", "sc"); g.chain("bh:else", "ign", "sh", "sc"); g.chain("sc", "sf", "rp")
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
    g.chain("entry", "bh", "bpc", "ign", "sh", "sc"); g.chain("bh:else", "sc"); g.chain("bpc:else", "sh"); g.chain("sc", "sf", "sa", "sabp", "bvp", "af", "rp")
    return fn("CPose Finish", graph=g)


def f_custom_pose_tick():
    """Per frame while a custom pose runs (every camera mode: free camera and photo mode are where one wants it).
    Gone at once: Jodi dead or gone, ragdoll mode, her mesh has another post-process instance than the pose was written into
    (body change, cutscene re-init). The use key and the jump key end it as they end a pose of the game (which watches them itself;
    a custom pose is no montage, so AltUI looks) - not while the panel is open. Then the alpha moves by dt / CPOSE_FADE and goes
    into APose; blended out fully, the pose ends."""
    g = G(); g.get("gc", "CPose"); g.call("emp", K_STR, "IsEmpty", inp={"InString": "@gc.CPose"}); g.branch("bon", "@emp.ReturnValue")
    g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.get("gt", "CPoseTest"); g.call("live", K_MATH, "BooleanOR", inp={"A": "@vp.ReturnValue", "B": "@gt.CPoseTest"}); g.branch("bvp", "@live.ReturnValue")
    g.branch("bt", "@gt.CPoseTest")   # the editor test has no Jodi: it only steps the alpha
    g.call("al", P_JODI, "Is Alive ?", inp={"self": "@gpl.Player"}); g.get("gcm", "CamMode"); g.call("nrg", K_MATH, "NotEqual_IntInt", inp={"A": "@gcm.CamMode", "B": "3"})
    mesh = jodi_mesh(g, "gm"); g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": mesh}); g.get("gabp", "CPoseAbp")
    g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@ppi.ReturnValue", "B": "@gabp.CPoseAbp"})
    g.call("ok0", K_MATH, "BooleanAND", inp={"A": "@al.yes", "B": "@nrg.ReturnValue"}); g.call("ok1", K_MATH, "BooleanAND", inp={"A": "@ok0.ReturnValue", "B": "@same.ReturnValue"}); g.branch("bok", "@ok1.ReturnValue")
    g.n("ab", "call_self", function="Abort Custom Pose"); g.n("ab2", "call_self", function="Abort Custom Pose")
    # the keys
    g.get("gpo", "PanelOpen"); g.branch("bpo", "@gpo.PanelOpen"); g.call("ins", E_INSET, "GetInputSettings"); loops = []
    for i, act in enumerate(END_ACTIONS):
        g.call("am%d" % i, E_INSET, "GetActionMappingByName", inp={"self": "@ins.ReturnValue", "InActionName": act}); g.foreach("fk%d" % i, "@am%d.OutMappings" % i)
        g.brk("bk%d" % i, S_ACTMAP, "@fk%d.Array Element" % i); g.get("pc%d" % i, "PC")
        g.call("jp%d" % i, E_PC, "WasInputKeyJustPressed", inp={"self": "@pc%d.PC" % i, "Key": "@bk%d.Key" % i}); g.branch("bj%d" % i, "@jp%d.ReturnValue" % i)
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
    g.chain("entry", "bon"); g.chain("bon:else", "bvp", "bt", "sa"); g.chain("bvp:else", "ab2"); g.chain("bt:else", "bok", "bpo", "sa"); g.chain("bok:else", "ab")
    g.chain(loops[-1] + ":Completed", "sa"); g.chain("sa", k, st, "bd", "fin"); g.chain(k + ":CastFailed", "bd")
    return fn("Custom Pose Tick", [param("dt", "float")], graph=g)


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
        g.call("tsel", K_MATH, "SelectString", inp={"A": ts(g, "tcp2", "Tip_CPose"), "B": "@tc2.ReturnValue", "bPickA": "@gsa.ScaleActive"}); g.call("tip", K_TXT, "Conv_StringToText", inp={"InString": "@tsel.ReturnValue"})
        tile = ui.look_tile(g, "t", "@mi.S_ClothesItem", "@sel.ReturnValue", "true", "Add Pose Fav" if fav else "Add Pose", "@tip.ReturnValue", fav_pin="@isf.yes", dim_pin="@dim.ReturnValue")
        g.get("gpt", "PoseTiles"); g.call("apt", K_ARR, "Array_Add", inp={"TargetArray": "@gpt.PoseTiles", "NewItem": "@t.AsW_ClothesButton"})   # Refresh Pose Marks
        g.get("gn", "CPoseIdx"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gn.CPoseIdx", "B": "1"}); g.set("sn", "CPoseIdx", inp={"CPoseIdx": "@inc.ReturnValue"})
        g.get("gc", "CPoseIdx"); g.link("gc.CPoseIdx", "return.count")
        g.chain("entry", "ld", "c0", "bpre", "fe"); g.chain("fe", "bok", *tile, "apt", "sn"); g.chain("fe:Completed", "return"); g.chain("bpre:else", "return")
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
            g.call("ht", K_TXT, "Conv_StringToText", inp={"InString": "@hs.ReturnValue"}); return ["sci", "sok"]
        g = ui.simple_menu("On CPose Context", [("CPoseFav", "@ft.ReturnValue"), ("CPoseHide", "@ht.ReturnValue"), ("CPoseRename", "Menu_Rename"), ("CPoseDelete", "Menu_Delete"), ("CPoseExport", "Menu_Export"), ("Cancel", "Menu_Cancel")], pre)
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

    return [f_share_add_pose(), f_share_export_pose()]


def share_import(g, imp_name, imp_count):
    """For gen_manager_ui's share_import_part2: the poses of the text (ShPoses) into the list. One whose bones and rotations do not
    match in number is left out; a name a custom pose has already gets a number (the same pose exactly was dropped before, Share
    Drop Existing). Returns (head, tail)."""
    g.n("p2_ld", "call_self", function="Load Pose Save"); g.get("p2_g", "ShPoses"); g.foreach("p2_fe", "@p2_g.ShPoses"); g.brk("p2_b", S_JPOSE, "@p2_fe.Array Element")
    g.call("p2_nb", K_ARR, "Array_Length", inp={"TargetArray": "@p2_b.Bones"}); g.call("p2_nr", K_ARR, "Array_Length", inp={"TargetArray": "@p2_b.Rot"})
    g.call("p2_eq", K_MATH, "EqualEqual_IntInt", inp={"A": "@p2_nb.ReturnValue", "B": "@p2_nr.ReturnValue"}); g.branch("p2_bv", "@p2_eq.ReturnValue")
    nm = imp_name(g, "p2_nm", "@p2_b.Name", "Pose"); g.n("p2_un", "call_self", function="Unique CPose Name", inp={"name": nm})
    g.make("p2_mk", S_JPOSE, Name="@p2_un.unique", Bones="@p2_b.Bones", Rot="@p2_b.Rot", RootRot="@p2_b.RootRot", RootHeight="@p2_b.RootHeight", GazeSide="@p2_b.GazeSide", GazeUp="@p2_b.GazeUp", HasGaze="@p2_b.HasGaze")
    g.n("p2_st", "call_self", function="Store Custom Pose", inp={"pose": "@p2_mk." + SN}); c = imp_count(g, "p2_c", "pose")
    g.chain("p2_ld", "p2_fe"); g.chain("p2_fe", "p2_bv", "p2_un", "p2_st", c)
    return "p2_ld", "p2_fe:Completed"


MENU_ACTIONS = [("CPoseFav", "Toggle CPose Favorite", "ContextItem"), ("CPoseHide", "Toggle CPose Hidden", "ContextItem"), ("CPoseRename", "Ask Rename CPose", "ContextItem"),
                ("CPoseDelete", "Ask Delete CPose", "ContextItem"), ("CPoseDeleteYes", "Delete CPose Tile", "ContextItem"), ("CPoseExport", "Share Export Pose", "ContextItem")]


def play_fns():
    return [f_cpose_fill_map(), f_cpose_write_pose(), f_start_custom_pose(), f_stop_custom_pose(), f_abort_custom_pose(), f_cpose_finish(), f_custom_pose_tick()]


def functions(ts, tt, ui):
    """Manager functions (gen_manager_ui passes its string helpers and itself, as for playlists.py)."""
    return ([f_load_pose_save(), f_save_pose_save(), f_cpose_index(), f_store_custom_pose(), f_rename_custom_pose(), f_delete_custom_pose(), f_unique_cpose_name()]
            + take_fns(ts, ui) + play_fns() + tab_fns(ts, tt, ui) + share_fns(ui))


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
    g.n("cptm_i", "call_self", function="Share Import", inp={"drop_missing": "false", "save": "false"}); g.set("cptm_s", "TmpI", inp={"TmpI": "@cptm_c.left"}); g.chain("cptm", "cptm_p", "cptm_c", "cptm_i", "cptm_s")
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
