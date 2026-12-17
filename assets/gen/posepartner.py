"""Animated custom poses, stage 2: the pose partner (a second figure, e.g. a zombie, playing its own recorded track in sync with
Jodi). Spec: internal design notes (Teil 2).

Per partner skeleton an AnimBP ABP_AltUIPosePartner_<Name>: a main ABP (not post-process) from the skeleton's reference pose,
then the pelvis (component-space rotation from PPelvisRot, component-space position from PPelvis) and one ModifyBone node per
partner bone that replaces its local rotation from P_<bone>, all on the alpha APose (default 1) - the same node kinds as the
custom pose nodes of ABP_BodyScale (pose_bones.py), not the snapshot way of the ragdolls (a new snapshot per frame is too dear).

The partner bones are read at build time from the skeleton in the player's own game install (pakchunk0) and cached under
build/posepartner/ - nothing of the game goes into the repo. Dropped: root, ik_*, physics bones (Breast*, Hip_*), helpers (Prop*,
*Weight*, *Size*, *Socket*, Morph_*, Cam, Bag, Mouth); twist bones stay (as on Jodi). Parents come before their children."""
import json, os, re, sys
_HERE = os.path.dirname(os.path.abspath(__file__)); _REPO = os.path.normpath(os.path.join(_HERE, "..", ".."))
sys.path[:0] = [_HERE, os.path.join(_REPO, "scripts")]
from bpdsl import *
from gen_ragdoll import RAGDOLL

ROT = "struct:/Script/CoreUObject.Rotator"; VEC = "struct:/Script/CoreUObject.Vector"
ALPHA = "APose"; PELVIS_VAR = "PPelvis"; PELVIS_ROT_VAR = "PPelvisRot"
ABP_BASE = "/Game/Mod/AltUI/ABP_AltUIPosePartner"
# (name, skeleton): the regular zombie (Zombie_01, ShirtlessZombiesPack/Zombie, Avatar/*), Maniac male and female (Avatar/CorpseOld,
# CorpseYong, Corpse_Fm) and the Crawler (Crawler/Mesh/Zombie00) all run on Zombie_Skeleton (checked 2026-12-11 in the game pak)
PARTNER_SKELETONS = [("Zombie", "/Game/Mannequin/Zombie_Skeleton")]
PAK_NAME = "pakchunk0-WindowsNoEditor.pak"
JSON_NAME = "28d_posepartner.json"   # written by gen_posepartner.py; never checked in (.gitignore): it holds bone names read from the game

_DROP = re.compile(r"^(root|ik_.*|Breast.*|Hip_.*|Morph_.*|Cam|Bag|Mouth)$|Prop|Weight|Size|Socket", re.I)


def abp_path(name): return ABP_BASE + "_" + name


def var_name(bone): return PELVIS_ROT_VAR if bone == "pelvis" else "P_" + bone


def keep(bone): return not _DROP.search(bone)


def filter_bones(raw):
    """raw = [(bone, parent)] in the skeleton's order, parent as index (-1 / None = none) or name -> [(bone, kept parent or None)]:
    dropped bones out, a kept bone whose parent was dropped hangs on its nearest kept ancestor, parents before children."""
    names = [b for b, _ in raw]
    parent = {}
    for b, p in raw:
        parent[b] = (names[p] if isinstance(p, int) and p >= 0 else None) if (p is None or isinstance(p, int)) else p
    def kept_parent(b):
        p = parent.get(b)
        while p is not None and not keep(p): p = parent.get(p)
        return p
    out, done = [], set()
    def add(b):
        if b in done: return
        done.add(b)
        p = kept_parent(b)
        if p is not None: add(p)
        out.append((b, p))
    for b in names:
        if keep(b): add(b)
    return out


def _config_game():
    """GAME from config.sh (the generators also run without it sourced)."""
    try:
        with open(os.path.join(_REPO, "config.sh")) as f:
            for line in f:
                m = re.match(r'\s*export\s+GAME=("?)([^"#\n]+)\1', line)
                if m: return os.path.expanduser(os.path.expandvars(m.group(2).strip()))
    except OSError:
        pass
    return None


def game_pak():
    """The player's pakchunk0 ($GAME, else GAME from config.sh), or None."""
    game = os.environ.get("GAME") or _config_game()
    return os.path.join(game, "Content", "Paks", PAK_NAME) if game else None


def cache_dir():
    return os.path.join(os.environ.get("BUILD") or os.path.join(_REPO, "build"), "posepartner")


def _stamp(pak):
    st = os.stat(pak); return "%d:%d" % (st.st_size, int(st.st_mtime))


def read_skeleton(skeleton, pak):
    """([(bone, parent index)], [(qx, qy, qz, qw, tx, ty, tz, sx, sy, sz)]) of a USkeleton in the game pak (jasonanim.ref_skeleton reads the
    FReferenceSkeleton: its bones and their local reference transforms)."""
    import pak11_extract, jasonanim
    key = "TheKillingAntidote/Content" + skeleton[len("/Game"):]
    with pak11_extract.Pak(pak) as pk:
        ua, ue = pk.read(key + ".uasset"), pk.read(key + ".uexp")
    return jasonanim.ref_skeleton(ua, ue)


def _cached(skeleton, pak, cache_dir, need_raw):
    """The cache entry of a skeleton (build/posepartner/<asset>.json): read again from the game when the pak changed, or when the
    reference pose (raw) is asked for and the entry has none; without the game the cache; neither -> FileNotFoundError."""
    pak = pak or game_pak(); d = cache_dir or globals()["cache_dir"]()
    path = os.path.join(d, skeleton.rsplit("/", 1)[-1] + ".json")
    cached = None
    if os.path.isfile(path):
        with open(path) as f: cached = json.load(f)
    have_pak = bool(pak) and os.path.isfile(pak)
    if cached and cached.get("skeleton") == skeleton and (not have_pak or cached.get("pak") == _stamp(pak)) and (not need_raw or "raw" in cached):
        return cached
    if not have_pak:
        raise FileNotFoundError("pose partner: the game's %s was not found (set GAME in config.sh) and no cached bone list%s in %s"
                                % (PAK_NAME, " with the reference pose" if need_raw else "", d))
    raw, poses = read_skeleton(skeleton, pak)
    names = [b for b, _ in raw]
    entry = {"skeleton": skeleton, "pak": _stamp(pak), "bones": filter_bones(raw),
             "raw": [[b, names[p] if p >= 0 else None, list(t[:7])] for (b, p), t in zip(raw, poses)]}
    os.makedirs(d, exist_ok=True)
    with open(path, "w") as f: json.dump(entry, f, indent=0)
    return entry


def partner_bones(skeleton, pak=None, cache_dir=None):
    """[(bone, parent)] of a partner skeleton: read from the player's game pak (cached under build/posepartner/<asset>.json, read
    again when the pak changed); without the game the cache; neither -> FileNotFoundError."""
    return [(b, p) for b, p in _cached(skeleton, pak, cache_dir, False)["bones"]]


def skeleton_ref(skeleton, pak=None, cache_dir=None):
    """({bone: parent name or None}, {bone: (qx, qy, qz, qw, tx, ty, tz)}): every bone of the skeleton with its local reference
    transform (from the game at build time, cached like partner_bones)."""
    raw = _cached(skeleton, pak, cache_dir, True)["raw"]
    return {b: p for b, p, _ in raw}, {b: tuple(t) for b, _, t in raw}


def rotator(q):
    """FQuat::Rotator() of UE 4.27 for (x, y, z, w) -> (pitch, yaw, roll), rounded to 3 decimals."""
    import math
    X, Y, Z, W = q
    st = Z * X - W * Y; yaw = math.degrees(math.atan2(2 * (W * Z + X * Y), 1 - 2 * (Y * Y + Z * Z)))
    if st < -0.4999995: pitch = -90.0; roll = -yaw - 2 * math.degrees(math.atan2(X, W))
    elif st > 0.4999995: pitch = 90.0; roll = yaw - 2 * math.degrees(math.atan2(X, W))
    else: pitch = math.degrees(math.asin(2 * st)); roll = math.degrees(math.atan2(-2 * (W * X + Y * Z), 1 - 2 * (X * X + Y * Y)))
    r = lambda v: round(v, 3) + 0.0   # + 0.0: no -0.0
    return (r(pitch), r(yaw), r((roll + 180) % 360 - 180))


def pelvis_component(parents, ref):
    """The pelvis' reference rotation (rotator) and height in component space: its local transform behind those of its ancestors."""
    import jasonanim
    chain, b = [], "pelvis"
    while b is not None: chain.append(b); b = parents.get(b)
    q, t = (0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0)
    for b in reversed(chain):   # root first: child in component space = parent's rotation x child local
        lq, lt = ref[b][:4], ref[b][4:7]
        rt = jasonanim.qrot(q, lt); t = (t[0] + rt[0], t[1] + rt[1], t[2] + rt[2]); q = jasonanim.qmul(q, lq)
    return rotator(q), round(t[2], 3) + 0.0


def abp_vars(bones):
    return [var(ALPHA, "float", default="1.0"), var(PELVIS_VAR, VEC, default="(X=0,Y=0,Z=0)")] + [var(var_name(b), ROT, default="(P=0,Y=0,R=0)") for b, _ in bones]


def abp_nodes(bones):
    """Pelvis position and rotation (component space) first, then every other bone's local rotation, parents before children."""
    n = []
    if any(b == "pelvis" for b, _ in bones):
        n += [{"bone": "pelvis", "kind": "pose_translate", "var": PELVIS_VAR, "alpha_var": ALPHA},
              {"bone": "pelvis", "kind": "pose_rotate", "space": "component", "var": PELVIS_ROT_VAR, "alpha_var": ALPHA}]
    return n + [{"bone": b, "kind": "pose_rotate", "space": "parent", "var": var_name(b), "alpha_var": ALPHA} for b, _ in bones if b != "pelvis"]


def animblueprint_for(name, skeleton, bones):
    return animblueprint(abp_path(name), skeleton, abp_vars(bones), abp_nodes(bones), source="refpose")


def assets():
    """The partner ABPs (one per PARTNER_SKELETONS entry), bones read from the player's game at build time. The partner class is
    not here: its signatures use S_PoseProp, which 30_manager.json creates (a fresh build would fail on it in 28d)."""
    return [animblueprint_for(n, s, partner_bones(s)) for n, s in PARTNER_SKELETONS]


# ---- BP_AltUIPosePartner (Task 11): the partner figure ----
# A child class of BP_AltUIRagdoll: Copy From (mesh, clothes, hair, static attachments, materials as own copies, morph values) is
# inherited, not copied (spec deviation 3). The ragdoll's other functions come along unused; the manager never lists the partner
# among its Ragdolls, and the partner has no collision, so no click or trace of the ragdoll tools reaches it.
# Built in two steps like the manager, both in 50_manager_ui.json: the class with every variable and signature first (after
# 30_manager.json, which creates S_PoseProp, and before the manager's bodies, which may spawn it and call Setup), the bodies as an
# augment after the manager's bodies (they call the manager's Attach Pose Props / Remove Pose Props / Partner Ready), as
# gen_manager_ui does for the follower.
MGR = M + "/BP_AltUIManager"
PARTNER = M + "/BP_AltUIPosePartner"
S_POSEPROP = M + "/S_PoseProp"
PARTNER_FALLBACK = "/Game/Project/Zombie/Zombie_01.Zombie_01_C"   # the regular zombie (spec: its fixed base body when the kind is missing)
E_SKM = "/Script/Engine.SkeletalMeshComponent"; E_STMC = "/Script/Engine.StaticMeshComponent"; E_ACTC = "/Script/Engine.ActorComponent"
E_PRIMC = "/Script/Engine.PrimitiveComponent"; E_MESHC = "/Script/Engine.MeshComponent"; E_MATIF = "/Script/Engine.MaterialInterface"
MAT_SEP = "|"   # a recorded mesh entry: <mesh path>|<material of slot 0>|<material of slot 1>... (cposes: CPose Mesh Entry)
E_CAPS = "/Script/Engine.CapsuleComponent"
P_ZOMBIE_BASE = "/Game/Project/Zombie/Zombie_Base"

SIGS = {   # name: (inputs, outputs) - shared by the stub (signatures) and the augment (bodies)
    "Setup": ([param("kind", "string"), param("meshes", "string", "array"), param("props", "struct:" + S_POSEPROP, "array")], [param("ok", "bool")]),
    "Partner Class": ([param("kind", "string")], [param("cls", "class:" + E_CHARACTER)]),
    "Partner Harmless": ([], []),
    "Partner Poll": ([], []),
    "Partner Finish": ([], []),
    "Partner Dress": ([param("body", "object:" + E_SKM), param("meshes", "string", "array")], []),
    "Partner Mats": ([param("comp", "object:" + E_MESHC), param("entry", "string")], []),
    "Partner Anim": ([param("body", "object:" + E_SKM)], [param("ok", "bool")]),
    "Partner Props": ([param("body", "object:" + E_SKM), param("props", "struct:" + S_POSEPROP, "array")], []),
    "Partner Done": ([param("ok", "bool")], []),
}
PARTNER_VARS = [var("PMeshes", "string", "array"), var("PProps", "struct:" + S_POSEPROP, "array"), var("PSource", "object:" + E_CHARACTER),
                var("PropComps", "object:" + E_STMC, "array"), var("Ready", "bool"), var("Ok", "bool"), var("FallbackKind", "string", default=PARTNER_FALLBACK),
                var("PollN", "int"), var("PollCnt", "int"), var("PollLast", "int"), var("PollSame", "int"), var("TmpClothes", "object:" + E_SKELMESH, "array"),
                var("TmpClothesE", "string", "array"), var("TmpMatParts", "string", "array"),
                var("PDressComps", "object:" + E_ACTC, "array"), var("PAttached", "object:" + E_ACTOR, "array"), var("TmpStr", "string"), var("TmpI", "int"), var("TmpOk", "bool")]
# the manager's side (gen_manager_ui adds them to its augment; Task 12): the partner of the running pose and its track, loaded once at the
# start so the tick reads single values (as Jodi's CPose* arrays): CPosePartner = the figure (None: no partner), CPosePReady = its
# look is in and its AnimBP runs (the tick writes it only then); CPosePCols = per bone of CPosePNames (the partner bones of its
# skeleton) its column in the recording (CPosePRecBones) or -1; CPosePRots / CPosePNb = its Rot and len(Bones); CPosePOffset /
# CPosePRootRots / CPosePRootHeights = its tracks (an empty Offset: one identity entry); CPoseStartT = Jodi's start frame (CPose Anchor);
# CPosePW = the partner's frame of now (CPose Partner Place, once per tick)
S_TF = "struct:/Script/CoreUObject.Transform"
MGR_VARS = [var("PartnerReadyOk", "bool"), var("CPosePartner", "object:" + PARTNER), var("CPosePReady", "bool"), var("CPosePCols", "int", "array"),
            var("CPosePRots", ROT, "array"), var("CPosePNb", "int"), var("CPosePOffset", S_TF, "array"), var("CPosePRootRots", ROT, "array"),
            var("CPosePRootHeights", "float", "array"), var("CPosePRecBones", "name", "array"), var("CPosePNames", "name", "array"),
            var("CPoseStartT", S_TF), var("CPosePW", S_TF), var("CPosePColTmp", "int")]
P_ARRAYS = ["CPosePCols", "CPosePRots", "CPosePOffset", "CPosePRootRots", "CPosePRootHeights", "CPosePRecBones", "CPosePNames"]   # emptied by CPose Partner End
PKEY = "cposep:"   # the settings key of a pose whose partner is switched off (list CPosePartnerOff): cposep:<pose name>; on by default
TILE_KEY = "cpose:"   # cposes.KEY_PREFIX: a custom pose's tile
S_JPOSE = M + "/S_JodiPose"; S_POSEPARTNER = M + "/S_PosePartner"; E_ANIMI = "/Script/Engine.AnimInstance"


def _fn(name, graph=None):
    i, o = SIGS[name]; return fn(name, i, o, graph=graph)


def partner_stub():
    return blueprint(PARTNER, RAGDOLL, variables=PARTNER_VARS, functions=[_fn(n) for n in SIGS])


def _load_class(g, p, path_pin):
    """A Character class by its path (blocking load); `p`b = branch on it being valid, `p`cc.AsCharacter = the class."""
    g.call(p + "sp", K_SYS, "MakeSoftClassPath", inp={"PathString": path_pin}); g.call(p + "sr", K_SYS, "Conv_SoftClassPathToSoftClassRef", inp={"SoftClassPath": "@%ssp.ReturnValue" % p})
    g.call(p + "ld", K_SYS, "LoadClassAsset_Blocking", inp={"AssetClass": "@%ssr.ReturnValue" % p})
    g.n(p + "cc", "class_cast", pure=True, cls=E_CHARACTER, inp={"Class": "@%sld.ReturnValue" % p})
    g.call(p + "iv", K_SYS, "IsValidClass", inp={"Class": "@%scc.AsCharacter" % p}); g.branch(p + "b", "@%siv.ReturnValue" % p)


def f_partner_class():
    """The class of `kind` (a Character class path, as S_PosePartner.Kind); missing or no character -> FallbackKind (the regular
    zombie); that missing too -> None."""
    g = G(); _load_class(g, "k", "@entry.kind"); g.get("gf", "FallbackKind"); _load_class(g, "f", "@gf.FallbackKind")
    g.link("kcc.AsCharacter", "return.cls"); g.n("r2", "return_new"); g.link("fcc.AsCharacter", "r2.cls"); g.n("r3", "return_new")
    g.chain("entry", "kld", "kb", "return"); g.chain("kb:else", "fld", "fb", "r2"); g.chain("fb:else", "r3")
    return _fn("Partner Class", g)


def f_partner_harmless():
    """No damage (bCanBeDamaged), no collision at all (actor and body: nothing blocks Jodi, no trace or click hits it). It is an
    Actor, so it has no controller and no AI."""
    g = G(); g.self_("me"); g.get("gb", "Body")
    g.n("dmg", "set", var="bCanBeDamaged", cls=E_ACTOR, inp={"self": "@me.self", "bCanBeDamaged": "false"})
    g.call("col", E_ACTOR, "SetActorEnableCollision", inp={"self": "@me.self", "bNewActorEnableCollision": "false"})
    g.call("bce", E_PRIMC, "SetCollisionEnabled", inp={"self": "@gb.Body", "NewType": "NoCollision"})
    g.chain("entry", "dmg", "col", "bce"); return _fn("Partner Harmless", g)


def _no_controller(g, p, actor_pin):
    """The actor's controller destroyed if it has one (no AI); returns (head, tail ids)."""
    g.cast(p + "pw", E_PAWN, actor_pin); g.call(p + "gc", E_PAWN, "GetController", inp={"self": "@%spw.AsPawn" % p})
    g.call(p + "vc", K_SYS, "IsValid", inp={"Object": "@%sgc.ReturnValue" % p}); g.branch(p + "bc", "@%svc.ReturnValue" % p)
    g.call(p + "dc", E_ACTOR, "K2_DestroyActor", inp={"self": "@%sgc.ReturnValue" % p}); g.chain(p + "bc", p + "dc")
    return p + "bc", [p + "bc:else", p + "dc"]


def f_setup(poll):
    """Setup(kind, meshes, props) -> ok: the partner hidden and harmless; the class of `kind` (or the regular zombie) spawned hidden
    at the partner's place without collision, damage or controller; then Partner Poll waits until its clothes are in (as Look Ragdoll
    Poll does), Partner Finish copies its look, and Partner Done reports to the manager (Partner Ready). ok = the wait has begun;
    false = no class at all (no Partner Ready follows then). The manager: the partner's owner, else the one in the level."""
    g = G(); g.self_("me")
    g.set("sm", "PMeshes", inp={"PMeshes": "@entry.meshes"}); g.set("spp", "PProps", inp={"PProps": "@entry.props"})
    g.set("sr", "Ready", inp={"Ready": "false"}); g.set("so", "Ok", inp={"Ok": "false"})
    g.n("hm", "call_self", function="Partner Harmless"); g.call("hid", E_ACTOR, "SetActorHiddenInGame", inp={"self": "@me.self", "bNewHidden": "true"})
    g.call("ow", E_ACTOR, "GetOwner", inp={"self": "@me.self"}); g.cast("om", MGR, "@ow.ReturnValue"); g.call("vom", K_SYS, "IsValid", inp={"Object": "@om.AsBP Alt UIManager"})
    g.branch("bom", "@vom.ReturnValue"); g.set("smo", "Manager", inp={"Manager": "@om.AsBP Alt UIManager"})
    g.call("fam", K_GS, "GetActorOfClass", inp={"ActorClass": MGR + ".BP_AltUIManager_C"}); g.cast("fmc", MGR, "@fam.ReturnValue"); g.set("smf", "Manager", inp={"Manager": "@fmc.AsBP Alt UIManager"})
    g.n("pc", "call_self", function="Partner Class", inp={"kind": "@entry.kind"}); g.call("vpc", K_SYS, "IsValidClass", inp={"Class": "@pc.cls"}); g.branch("bpc", "@vpc.ReturnValue")
    g.n("rno", "return_new")
    g.get("gold", "PSource"); g.call("vold", K_SYS, "IsValid", inp={"Object": "@gold.PSource"}); g.branch("bold", "@vold.ReturnValue")   # a second Setup: the earlier hidden zombie goes
    g.call("dold", E_ACTOR, "K2_DestroyActor", inp={"self": "@gold.PSource"})
    g.call("tf", E_ACTOR, "GetTransform", inp={"self": "@me.self"})
    g.n("sp", "spawn", inp={"SpawnTransform": "@tf.ReturnValue", "Class": "@pc.cls", "CollisionHandlingOverride": "AlwaysSpawn"})
    g.cast("spc", E_CHARACTER, "@sp.ReturnValue"); g.set("ssrc", "PSource", inp={"PSource": "@spc.AsCharacter"})
    g.get("gs", "PSource")
    g.call("shd", E_ACTOR, "SetActorHiddenInGame", inp={"self": "@gs.PSource", "bNewHidden": "true"})
    g.call("scl", E_ACTOR, "SetActorEnableCollision", inp={"self": "@gs.PSource", "bNewActorEnableCollision": "false"})
    g.n("sdm", "set", var="bCanBeDamaged", cls=E_ACTOR, inp={"self": "@gs.PSource", "bCanBeDamaged": "false"})
    ch, ct = _no_controller(g, "n", "@gs.PSource")
    g.set("p0", "PollN", inp={"PollN": "0"}); g.set("p1", "PollLast", inp={"PollLast": "-1"}); g.set("p2", "PollSame", inp={"PollSame": "0"})
    g.call("tm", K_SYS, "K2_SetTimer", inp={"Object": "@me.self", "FunctionName": "Partner Poll", "Time": str(poll[0]), "bLooping": "false"})
    g.link("vpc.ReturnValue", "return.ok")
    g.chain("entry", "sm", "spp", "sr", "so", "hm", "hid", "bom", "smo", "pc"); g.chain("bom:else", "fam", "smf", "pc")
    g.chain("pc", "bpc", "bold", "dold", "sp", "ssrc", "shd", "scl", "sdm", ch); g.chain("bold:else", "sp")
    for t in ct: g.chain(t, "p0")
    g.chain("p0", "p1", "p2", "tm", "return"); g.chain("bpc:else", "rno")
    return _fn("Setup", g)



def f_partner_poll(poll):
    """Every `poll` s: the lending zombie's visible skeletal meshes with a mesh counted; the same count POLL_STABLE times in a row (or
    POLL_MAX polls) -> Partner Finish, else again. Its controller goes on every poll (as Look Ragdoll Poll). Zombie gone -> Done(false)."""
    t, mx, stable = poll
    g = G(); g.self_("me"); g.get("gs", "PSource"); g.call("vs", K_SYS, "IsValid", inp={"Object": "@gs.PSource"}); g.branch("bvs", "@vs.ReturnValue")
    g.n("dno", "call_self", function="Partner Done", inp={"ok": "false"})
    ch, ct = _no_controller(g, "n", "@gs.PSource")
    g.set("c0", "PollCnt", inp={"PollCnt": "0"})
    g.call("cmp", E_ACTOR, "K2_GetComponentsByClass", inp={"self": "@gs.PSource", "ComponentClass": E_SKM}); g.foreach("fe", "@cmp.ReturnValue")
    g.cast("ck", E_SKM, "@fe.Array Element"); g.get("gsk", "SkeletalMesh", cls=E_SKINNED); g.link("ck.AsSkeletal Mesh Component", "gsk.self")
    g.call("vm", K_SYS, "IsValid", inp={"Object": "@gsk.SkeletalMesh"}); g.call("vis", E_SCENECOMP, "IsVisible", inp={"self": "@ck.AsSkeletal Mesh Component"})
    g.call("okc", K_MATH, "BooleanAND", inp={"A": "@vm.ReturnValue", "B": "@vis.ReturnValue"}); g.branch("bok", "@okc.ReturnValue")
    g.get("gc", "PollCnt"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gc.PollCnt", "B": "1"}); g.set("sc", "PollCnt", inp={"PollCnt": "@inc.ReturnValue"})
    g.get("gc2", "PollCnt"); g.get("gl", "PollLast"); g.call("same", K_MATH, "EqualEqual_IntInt", inp={"A": "@gc2.PollCnt", "B": "@gl.PollLast"}); g.branch("bsame", "@same.ReturnValue")
    g.get("gsa", "PollSame"); g.call("si", K_MATH, "Add_IntInt", inp={"A": "@gsa.PollSame", "B": "1"}); g.set("ss1", "PollSame", inp={"PollSame": "@si.ReturnValue"}); g.set("ss0", "PollSame", inp={"PollSame": "0"})
    g.get("gc3", "PollCnt"); g.set("swl", "PollLast", inp={"PollLast": "@gc3.PollCnt"})
    g.get("gn", "PollN"); g.call("ni", K_MATH, "Add_IntInt", inp={"A": "@gn.PollN", "B": "1"}); g.set("sn", "PollN", inp={"PollN": "@ni.ReturnValue"})
    g.get("gs2", "PollSame"); g.call("st", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gs2.PollSame", "B": str(stable)})
    g.get("gn2", "PollN"); g.call("to", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gn2.PollN", "B": str(mx)})
    g.call("done", K_MATH, "BooleanOR", inp={"A": "@st.ReturnValue", "B": "@to.ReturnValue"}); g.branch("bd", "@done.ReturnValue")
    g.n("fin", "call_self", function="Partner Finish")
    g.call("tm", K_SYS, "K2_SetTimer", inp={"Object": "@me.self", "FunctionName": "Partner Poll", "Time": str(t), "bLooping": "false"})
    g.chain("entry", "bvs", ch); g.chain("bvs:else", "dno")
    for x in ct: g.chain(x, "c0")
    g.chain("c0", "fe"); g.chain("fe", "bok", "sc"); g.chain("fe:Completed", "bsame", "ss1", "swl"); g.chain("bsame:else", "ss0", "swl")
    g.chain("swl", "sn", "bd", "fin"); g.chain("bd:else", "tm")
    return _fn("Partner Poll", g)


def f_partner_finish():
    """The zombie's clothes are in: its look copied onto Body (the ragdoll's Copy From), harmless again (Copy From's Setup Body gives the
    body the Ragdoll profile), the zombie goes - its crystal cleared and its attached actors destroyed first (its on destroyed would drop
    them into the level); then the recording's meshes, the partner AnimBP, the props, and the result to the manager."""
    # The partner drops the lender's crystal and its attached actors instead of moving them. The Shatterer's gas tank, held by a physics
    # constraint, is not handled; the Shatterer is not a partner kind.
    g = G(); g.get("gs", "PSource")
    g.n("cf", "call_self", function="Copy From", inp={"source": "@gs.PSource"}); g.n("hm", "call_self", function="Partner Harmless")
    g.cast("zb", P_ZOMBIE_BASE, "@gs.PSource", pure=False); g.n("ncr", "set", var="Crystal", cls=P_ZOMBIE_BASE, inp={"self": "@zb.AsZombie Base", "Crystal": "None"})
    g.call("gaa", E_ACTOR, "GetAttachedActors", inp={"self": "@gs.PSource", "bResetArray": "true"}); g.set("saa", "PAttached", inp={"PAttached": "@gaa.OutActors"}); g.get("gat", "PAttached"); g.foreach("fa", "@gat.PAttached")
    g.call("da", E_ACTOR, "K2_DestroyActor", inp={"self": "@fa.Array Element"})
    g.call("dz", E_ACTOR, "K2_DestroyActor", inp={"self": "@gs.PSource"}); g.set("cz", "PSource", inp={"PSource": "None"})
    g.get("gb", "Body"); g.get("gm", "PMeshes"); g.n("dr", "call_self", function="Partner Dress", inp={"body": "@gb.Body", "meshes": "@gm.PMeshes"})
    g.get("gb2", "Body"); g.n("an", "call_self", function="Partner Anim", inp={"body": "@gb2.Body"}); g.set("sok", "TmpOk", inp={"TmpOk": "@an.ok"})
    g.get("gb3", "Body"); g.get("gp", "PProps"); g.n("pr", "call_self", function="Partner Props", inp={"body": "@gb3.Body", "props": "@gp.PProps"})
    g.get("gok", "TmpOk"); g.n("dn", "call_self", function="Partner Done", inp={"ok": "@gok.TmpOk"})
    g.chain("entry", "cf", "hm", "zb", "ncr", "saa", "fa"); g.chain("zb:CastFailed", "saa")   # GetAttachedActors is const (pure)
    g.chain("fa", "da"); g.chain("fa:Completed", "dz", "cz", "dr", "an", "sok", "pr", "dn")
    return _fn("Partner Finish", g)


def f_partner_dress():
    """The recording's meshes on `body`: meshes[0] (a skeletal mesh that loads) becomes the body mesh, its material overrides cleared
    (the copied ones belong to the old mesh). The clothes meshes[1..]: if at least one loads, the copied clothes go and the loadable
    ones are put on as new skeletal mesh components following the body (master pose); none loads -> the class's own clothes stay.
    New components on the body's owner (the partner itself)."""
    g = G()
    g.call("len", K_ARR, "Array_Length", inp={"TargetArray": "@entry.meshes"}); g.call("has", K_MATH, "Greater_IntInt", inp={"A": "@len.ReturnValue", "B": "0"}); g.branch("bh", "@has.ReturnValue")
    g.call("m0", K_ARR, "Array_Get", inp={"TargetArray": "@entry.meshes", "Index": "0"})
    g.call("pp0", K_STR, "ParseIntoArray", inp={"SourceString": "@m0.Item", "Delimiter": MAT_SEP, "CullEmptyStrings": "false"})
    g.call("mp0", K_ARR, "Array_Get", inp={"TargetArray": "@pp0.ReturnValue", "Index": "0"})
    g.call("sp0", K_SYS, "MakeSoftObjectPath", inp={"PathString": "@mp0.Item"}); g.call("sr0", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@sp0.ReturnValue"})
    g.call("ld0", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@sr0.ReturnValue"}); g.cast("ck0", E_SKELMESH, "@ld0.ReturnValue")
    g.call("v0", K_SYS, "IsValid", inp={"Object": "@ck0.AsSkeletal Mesh"}); g.branch("b0", "@v0.ReturnValue")
    g.call("ssk", E_SKINNED, "SetSkeletalMesh", inp={"self": "@entry.body", "NewMesh": "@ck0.AsSkeletal Mesh", "bReinitPose": "true"})
    g.call("nm", E_PRIMC, "GetNumMaterials", inp={"self": "@entry.body"}); g.call("nm1", K_MATH, "Subtract_IntInt", inp={"A": "@nm.ReturnValue", "B": "1"})
    g.n("fm", "macro", name="ForLoop", inp={"First Index": "0", "Last Index": "@nm1.ReturnValue"})
    g.call("smt", E_PRIMC, "SetMaterial", inp={"self": "@entry.body", "ElementIndex": "@fm.Index"})
    g.call("m0b", K_ARR, "Array_Get", inp={"TargetArray": "@entry.meshes", "Index": "0"}); g.n("bmt", "call_self", function="Partner Mats", inp={"comp": "@entry.body", "entry": "@m0b.Item"})
    # the clothes that load
    g.get("gt0", "TmpClothes"); g.call("ct", K_ARR, "Array_Clear", inp={"TargetArray": "@gt0.TmpClothes"})
    g.get("ge0", "TmpClothesE"); g.call("cte", K_ARR, "Array_Clear", inp={"TargetArray": "@ge0.TmpClothesE"})
    g.foreach("fc", "@entry.meshes"); g.call("gi", K_MATH, "Greater_IntInt", inp={"A": "@fc.Array Index", "B": "0"}); g.branch("bgi", "@gi.ReturnValue")
    g.call("ppc", K_STR, "ParseIntoArray", inp={"SourceString": "@fc.Array Element", "Delimiter": MAT_SEP, "CullEmptyStrings": "false"})
    g.call("mpc", K_ARR, "Array_Get", inp={"TargetArray": "@ppc.ReturnValue", "Index": "0"})
    g.call("spc", K_SYS, "MakeSoftObjectPath", inp={"PathString": "@mpc.Item"}); g.call("src", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@spc.ReturnValue"})
    g.call("ldc", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@src.ReturnValue"}); g.cast("ckc", E_SKELMESH, "@ldc.ReturnValue")
    g.call("vc", K_SYS, "IsValid", inp={"Object": "@ckc.AsSkeletal Mesh"}); g.branch("bvc", "@vc.ReturnValue")
    g.get("gt1", "TmpClothes"); g.call("ac", K_ARR, "Array_Add", inp={"TargetArray": "@gt1.TmpClothes", "NewItem": "@ckc.AsSkeletal Mesh"})
    g.get("ge1", "TmpClothesE"); g.call("ace", K_ARR, "Array_Add", inp={"TargetArray": "@ge1.TmpClothesE", "NewItem": "@fc.Array Element"})
    g.get("gt2", "TmpClothes"); g.call("nc", K_ARR, "Array_Length", inp={"TargetArray": "@gt2.TmpClothes"}); g.call("hc", K_MATH, "Greater_IntInt", inp={"A": "@nc.ReturnValue", "B": "0"}); g.branch("bhc", "@hc.ReturnValue")
    # the copied clothes go: every skeletal mesh component of the owner but the body
    g.call("ow", E_ACTC, "GetOwner", inp={"self": "@entry.body"})
    g.call("cmp", E_ACTOR, "K2_GetComponentsByClass", inp={"self": "@ow.ReturnValue", "ComponentClass": E_SKM}); g.set("scmp", "PDressComps", inp={"PDressComps": "@cmp.ReturnValue"}); g.get("gdc", "PDressComps"); g.foreach("fo", "@gdc.PDressComps")
    g.call("nb", K_MATH, "NotEqual_ObjectObject", inp={"A": "@fo.Array Element", "B": "@entry.body"}); g.branch("bnb", "@nb.ReturnValue")
    g.call("dc", E_ACTC, "K2_DestroyComponent", inp={"self": "@fo.Array Element", "Object": "@fo.Array Element"})
    g.get("gt3", "TmpClothes"); g.foreach("fn", "@gt3.TmpClothes")
    g.call("tf", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
    g.call("ad", E_ACTOR, "AddComponentByClass", inp={"self": "@ow.ReturnValue", "Class": E_SKM, "bManualAttachment": "true", "RelativeTransform": "@tf.ReturnValue", "bDeferredFinish": "false"})
    g.cast("cad", E_SKM, "@ad.ReturnValue"); nk = "@cad.AsSkeletal Mesh Component"
    g.call("att", E_SCENECOMP, "K2_AttachToComponent", inp={"self": nk, "Parent": "@entry.body", "SocketName": "None", "LocationRule": "SnapToTarget",
                                                           "RotationRule": "SnapToTarget", "ScaleRule": "SnapToTarget", "bWeldSimulatedBodies": "false"})
    g.call("nsk", E_SKINNED, "SetSkeletalMesh", inp={"self": nk, "NewMesh": "@fn.Array Element", "bReinitPose": "true"})
    g.call("nmp", E_SKINNED, "SetMasterPoseComponent", inp={"self": nk, "NewMasterBoneComponent": "@entry.body", "bForceUpdate": "true"})
    g.call("ncl", E_PRIMC, "SetCollisionEnabled", inp={"self": nk, "NewType": "NoCollision"})
    g.get("ge2", "TmpClothesE"); g.call("gce", K_ARR, "Array_Get", inp={"TargetArray": "@ge2.TmpClothesE", "Index": "@fn.Array Index"})
    g.n("cmt", "call_self", function="Partner Mats", inp={"comp": nk, "entry": "@gce.Item"})
    g.chain("entry", "bh", "ld0", "b0", "ssk", "fm"); g.chain("bh:else", "ct"); g.chain("b0:else", "ct"); g.chain("fm", "smt"); g.chain("fm:Completed", "bmt", "ct")
    g.chain("ct", "cte", "fc"); g.chain("fc", "bgi", "ldc", "bvc", "ac", "ace"); g.chain("fc:Completed", "bhc", "scmp", "fo"); g.chain("fo", "bnb", "dc"); g.chain("fo:Completed", "fn")
    g.chain("fn", "ad", "att", "nsk", "nmp", "ncl", "cmt")
    return _fn("Partner Dress", g)


def f_partner_mats():
    """A recorded mesh entry's materials on `comp`: the entry is the mesh path, then MAT_SEP and the path of each material slot's material
    (cposes: CPose Mesh Entry). Slot i gets part i+1 if that loads as a material; an empty or unloadable part leaves the slot as it is.
    An entry without materials (recordings before 2026-12-16) changes nothing. ui-test-233 (owner, 2026-12-16): a Maniac's shirt came back
    in another colour - the game dresses zombies from ZombieClothesTable rows that pair one mesh with several material instances."""
    g = G(); g.call("pa", K_STR, "ParseIntoArray", inp={"SourceString": "@entry.entry", "Delimiter": MAT_SEP, "CullEmptyStrings": "false"})
    g.set("sp", "TmpMatParts", inp={"TmpMatParts": "@pa.ReturnValue"}); g.get("gp", "TmpMatParts"); g.foreach("fe", "@gp.TmpMatParts")
    g.call("gi", K_MATH, "Greater_IntInt", inp={"A": "@fe.Array Index", "B": "0"}); g.call("ne", K_STR, "IsEmpty", inp={"InString": "@fe.Array Element"})
    g.call("nn", K_MATH, "Not_PreBool", inp={"A": "@ne.ReturnValue"}); g.call("ok", K_MATH, "BooleanAND", inp={"A": "@gi.ReturnValue", "B": "@nn.ReturnValue"}); g.branch("bo", "@ok.ReturnValue")
    g.call("sop", K_SYS, "MakeSoftObjectPath", inp={"PathString": "@fe.Array Element"}); g.call("sor", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@sop.ReturnValue"})
    g.call("ld", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@sor.ReturnValue"}); g.cast("cm", E_MATIF, "@ld.ReturnValue", pure=False, miss="ignore")
    g.call("sl", K_MATH, "Subtract_IntInt", inp={"A": "@fe.Array Index", "B": "1"})
    g.call("sm", E_PRIMC, "SetMaterial", inp={"self": "@entry.comp", "ElementIndex": "@sl.ReturnValue", "Material": "@cm.AsMaterial Interface"})
    g.chain("entry", "sp", "fe"); g.chain("fe", "bo", "ld", "cm", "sm")
    return _fn("Partner Mats", g)


def f_partner_anim():
    """The partner AnimBP of the body's skeleton: tried in PARTNER_SKELETONS order until an anim instance exists (the engine drops one
    whose skeleton is not the mesh's - as the ragdoll's Setup Body); ok = one took. The manager writes its variables like Jodi's."""
    g = G(); ends = ["entry"]
    for i, (name, _) in enumerate(PARTNER_SKELETONS):
        a = abp_path(name); g.call("sa%d" % i, E_SKM, "SetAnimClass", inp={"self": "@entry.body", "NewClass": "%s.%s_C" % (a, a.rsplit("/", 1)[1])})
        if i == 0:
            g.chain("entry", "sa0"); ends = ["sa0"]; continue
        g.call("gai%d" % i, E_SKM, "GetAnimInstance", inp={"self": "@entry.body"}); g.call("vai%d" % i, K_SYS, "IsValid", inp={"Object": "@gai%d.ReturnValue" % i})
        g.branch("bai%d" % i, "@vai%d.ReturnValue" % i)
        for e in ends: g.chain(e, "bai%d" % i)
        g.chain("bai%d:else" % i, "sa%d" % i); ends = ["bai%d" % i, "sa%d" % i]
    g.call("gai", E_SKM, "GetAnimInstance", inp={"self": "@entry.body"}); g.call("vai", K_SYS, "IsValid", inp={"Object": "@gai.ReturnValue"})
    g.link("vai.ReturnValue", "return.ok")
    for e in ends: g.chain(e, "return")
    return _fn("Partner Anim", g)


def f_partner_props():
    """The props through the manager's Attach Pose Props (Task 4, the same as Jodi's) on `body`; earlier ones removed first."""
    g = G(); g.get("gm", "Manager"); g.call("vm", K_SYS, "IsValid", inp={"Object": "@gm.Manager"}); g.branch("bm", "@vm.ReturnValue")
    g.get("gp0", "PropComps"); g.call("rp", MGR, "Remove Pose Props", inp={"self": "@gm.Manager", "comps": "@gp0.PropComps"})
    g.call("ap", MGR, "Attach Pose Props", inp={"self": "@gm.Manager", "target": "@entry.body", "props": "@entry.props"}); g.set("sp", "PropComps", inp={"PropComps": "@ap.comps"})
    g.chain("entry", "bm", "rp", "ap", "sp"); return _fn("Partner Props", g)


def f_partner_done():
    """Ready, Ok = ok; the manager hears it (Partner Ready(partner, ok))."""
    g = G(); g.self_("me"); g.set("sr", "Ready", inp={"Ready": "true"}); g.set("so", "Ok", inp={"Ok": "@entry.ok"})
    g.get("gm", "Manager"); g.call("vm", K_SYS, "IsValid", inp={"Object": "@gm.Manager"}); g.branch("bm", "@vm.ReturnValue")
    g.call("pr", MGR, "Partner Ready", inp={"self": "@gm.Manager", "partner": "@me.self", "ok": "@entry.ok"})
    g.chain("entry", "sr", "so", "bm", "pr"); return _fn("Partner Done", g)


def partner_events():
    """EndPlay: a zombie still lending its look goes too. Test hooks for tests/editor/test_posepartner.py (TmpStr / TmpI / TmpOk)."""
    g = G(); g.event("ep", E_ACTOR, "ReceiveEndPlay"); g.get("gs", "PSource"); g.call("vs", K_SYS, "IsValid", inp={"Object": "@gs.PSource"}); g.branch("bvs", "@vs.ReturnValue")
    g.call("ds", E_ACTOR, "K2_DestroyActor", inp={"self": "@gs.PSource"}); g.chain("ep", "bvs", "ds")
    g.custom("tc", "Test Partner Class", [param("kind", "string")]); g.n("tc_c", "call_self", function="Partner Class", inp={"kind": "@tc.kind"})
    g.call("tc_n", K_SYS, "GetClassDisplayName", inp={"Class": "@tc_c.cls"}); g.set("tc_s", "TmpStr", inp={"TmpStr": "@tc_n.ReturnValue"}); g.chain("tc", "tc_c", "tc_s")
    # Dress + Anim + Props on `body` (a mesh of another actor in the test), two props (m1, m2 at `bone`, Rel at (10,20,30)) as cposes' Test Attach Props
    g.custom("td", "Test Partner Dress", [param("body", "object:" + E_SKM), param("meshes", "string", "array"), param("m1", "string"), param("m2", "string"), param("bone", "name")])
    g.n("td_d", "call_self", function="Partner Dress", inp={"body": "@td.body", "meshes": "@td.meshes"})
    g.n("td_a", "call_self", function="Partner Anim", inp={"body": "@td.body"}); g.set("td_o", "TmpOk", inp={"TmpOk": "@td_a.ok"})
    g.call("td_t", K_MATH, "MakeTransform", inp={"Location": "(X=10,Y=20,Z=30)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
    sn = S_POSEPROP.rsplit("/", 1)[-1]
    g.make("td_p1", S_POSEPROP, Mesh="@td.m1", Bone="@td.bone", Rel="@td_t.ReturnValue"); g.make("td_p2", S_POSEPROP, Mesh="@td.m2", Bone="@td.bone", Rel="@td_t.ReturnValue")
    g.n("td_pa", "make_array", count=2, type="struct:" + S_POSEPROP, inp={"[0]": "@td_p1." + sn, "[1]": "@td_p2." + sn})
    g.n("td_p", "call_self", function="Partner Props", inp={"body": "@td.body", "props": "@td_pa.Array"})
    g.get("td_g", "PropComps"); g.call("td_l", K_ARR, "Array_Length", inp={"TargetArray": "@td_g.PropComps"}); g.set("td_i", "TmpI", inp={"TmpI": "@td_l.ReturnValue"})
    g.chain("td", "td_d", "td_a", "td_o", "td_p", "td_i")
    # an actor reference cannot be set on a class default object from Python: the manager (or None) set here, PropComps emptied
    g.custom("tm", "Test Partner Set Manager", [param("mgr", "object:" + E_ACTOR)]); g.cast("tm_c", MGR, "@tm.mgr"); g.set("tm_s", "Manager", inp={"Manager": "@tm_c.AsBP Alt UIManager"})
    g.get("tm_g", "PropComps"); g.call("tm_x", K_ARR, "Array_Clear", inp={"TargetArray": "@tm_g.PropComps"}); g.chain("tm", "tm_s", "tm_x")
    g.custom("th", "Test Partner Harmless"); g.n("th_c", "call_self", function="Partner Harmless"); g.chain("th", "th_c")
    g.custom("tr", "Test Partner Remove Props"); g.get("tr_m", "Manager"); g.get("tr_g", "PropComps")
    g.call("tr_c", MGR, "Remove Pose Props", inp={"self": "@tr_m.Manager", "comps": "@tr_g.PropComps"}); g.get("tr_g2", "PropComps"); g.call("tr_x", K_ARR, "Array_Clear", inp={"TargetArray": "@tr_g2.PropComps"})
    g.chain("tr", "tr_c", "tr_x")
    return g


def partner_augment(poll_time, poll_max, poll_stable):
    """The bodies (in 50_manager_ui.json after the manager's; gen_manager_ui passes RAG_POLL, RAG_POLL_MAX, RAG_POLL_STABLE)."""
    poll = (poll_time, poll_max, poll_stable)
    return blueprint(PARTNER, mode="augment", variables=[var("Manager", "object:" + MGR)],
                     functions=[f_partner_class(), f_partner_harmless(), f_setup(poll), f_partner_poll(poll), f_partner_finish(), f_partner_dress(), f_partner_mats(),
                                f_partner_anim(), f_partner_props(), f_partner_done()],
                     event_graph=partner_events())


# ---- Task 12: the manager plays the partner in step with Jodi ----
# Placement convention (the recorder in cposes.py and the playback use the same): a figure's FRAME is a yaw-only transform (scale 1).
# Jodi's start frame CPoseStartT = CPose Anchor(her own anchor): her pelvis' X/Y and her floor (Z) at the start, the way she faced -
# exactly what her pelvis track is played against (CPose Write Pose: CPoseStartPelvis / CPoseFloorZ / CPoseYawT) and recorded against
# (CPose Rec Start: CPRecP0 / CPRecFloor / CPRecYawT), so the pair keeps contact even if the pelvis-to-mesh offset differs between
# recording and playback. The partner's frame per recorded frame: its
# pelvis' place across the floor (X, Y), its mesh component's height (Z, the floor under the capsule) and its mesh component's yaw.
# Offset[f] = that frame relative to Jodi's start frame (MakeRelativeTransform(frame, CPoseStartT)); playback puts the partner actor
# at ComposeTransforms(Offset blended, CPoseStartT) - its Body sits at the actor with rotation 0, so the body faces as the zombie's mesh
# faced (that is the zombie's capsule yaw - 90). The pelvis: RootRots = its rotation relative to the frame, RootHeights = its height
# above the frame (cm); its component-space place is then (0, 0, height / the actor's scale) - right above the frame's origin, which
# is where the recorder put the frame. The actor keeps its own scale (Copy From gives it the lender's): only place and rotation are set.

def f_anchor():
    """Pure: Jodi's start frame from her own anchor - `pelvis` (its X / Y), `floor` (Z), the rotation of `yawt` (yaw only); scale 1."""
    g = G(); g.call("bv", K_MATH, "BreakVector", inp={"InVec": "@entry.pelvis"}); g.call("bt", K_MATH, "BreakTransform", inp={"InTransform": "@entry.yawt"})
    g.call("mv", K_MATH, "MakeVector", inp={"X": "@bv.X", "Y": "@bv.Y", "Z": "@entry.floor"})
    g.call("mt", K_MATH, "MakeTransform", inp={"Location": "@mv.ReturnValue", "Rotation": "@bt.Rotation", "Scale": "(X=1,Y=1,Z=1)"}); g.link("mt.ReturnValue", "return.t")
    return fn("CPose Anchor", [param("pelvis", VEC), param("floor", "float"), param("yawt", S_TF)], [param("t", S_TF)], graph=g, pure=True)


def anchor(g, p, pelvis_var, floor_var, yawt_var):
    """CPose Anchor called on three manager variables (the playback's or the recorder's anchor). Returns the transform pin."""
    for k, v in (("p", pelvis_var), ("f", floor_var), ("y", yawt_var)): g.get(p + k, v)
    g.n(p, "call_self", function="CPose Anchor", inp={"pelvis": "@%sp.%s" % (p, pelvis_var), "floor": "@%sf.%s" % (p, floor_var), "yawt": "@%sy.%s" % (p, yawt_var)})
    return "@%s.t" % p


def _pkey(g, p, name_str_pin):
    """cposep:<pose name> as a name (the switch's key in CPosePartnerOff)."""
    g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": PKEY, "B": name_str_pin}); g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def _tile_name(g, p, key_pin):
    """The pose name of a tile key cpose:<name>."""
    g.call(p + "s", K_STR, "Conv_NameToString", inp={"InName": key_pin}); g.call(p, K_STR, "RightChop", inp={"SourceString": "@%ss.ReturnValue" % p, "Count": str(len(TILE_KEY))})
    return "@%s.ReturnValue" % p


def _track_get(g, p, var_, idx):
    """A track's entry at frame `idx` (a one-entry track: that entry) - as cposes.track_get."""
    g.get(p + "g", var_); g.call(p + "n", K_ARR, "Array_Length", inp={"TargetArray": "@%sg.%s" % (p, var_)}); g.call(p + "l", K_MATH, "Subtract_IntInt", inp={"A": "@%sn.ReturnValue" % p, "B": "1"})
    g.call(p + "m", K_MATH, "Min", inp={"A": idx, "B": "@%sl.ReturnValue" % p}); g.call(p, K_ARR, "Array_Get", inp={"TargetArray": "@%sg.%s" % (p, var_), "Index": "@%sm.ReturnValue" % p})
    return "@%s.Item" % p


# bodies in PLAY_JSON_NAME (generated from the game's skeletons at build time), signatures here in 50_manager_ui.json
PLAY_SIGS = {
    "CPose Partner Skel": ([param("abp", "object:" + E_ANIMI)], [param("skel", "int")]),
    "CPose Partner Info": ([param("skel", "int")], [param("names", "name", "array"), param("prot", ROT), param("pz", "float")]),
    "CPose Partner Write": ([param("abp", "object:" + E_ANIMI), param("i", "int"), param("j", "int"), param("a", "float"), param("prot", ROT), param("ploc", VEC)], []),
    "CPose Partner Ref": ([param("abp", "object:" + E_ANIMI)], []),
}
PLAY_JSON_NAME = "55_posepartner_play.json"   # written by gen_posepartner.py; never checked in (.gitignore): bone names and reference pose from the game


def _play_fn(name, graph=None):
    i, o = PLAY_SIGS[name]; return fn(name, i, o, graph=graph)


def f_mgr_partner_ready():
    """The partner's look is in (ok) or not. A partner that is no longer the pose's (the pose ended or another started): nothing. Not ok,
    or its body runs no partner AnimBP: the pose goes on alone, with the message. Else: the columns for its skeleton, the bones the
    recording lacks at their reference pose, the frame of now written and placed - then it shows (it was spawned hidden)."""
    g = G(); g.set("s", "PartnerReadyOk", inp={"PartnerReadyOk": "@entry.ok"})
    g.get("gp", "CPosePartner"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.CPosePartner"}); g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@entry.partner", "B": "@gp.CPosePartner"})
    g.call("ours", K_MATH, "BooleanAND", inp={"A": "@vp.ReturnValue", "B": "@same.ReturnValue"}); g.branch("bo", "@ours.ReturnValue")
    g.branch("bk", "@entry.ok"); g.n("f1", "call_self", function="CPose Partner Fail")
    g.get("gp2", "CPosePartner"); g.get("gb", "Body", cls=RAGDOLL); g.link("gp2.CPosePartner", "gb.self")
    g.call("ai", E_SKM, "GetAnimInstance", inp={"self": "@gb.Body"}); g.n("sk", "call_self", function="CPose Partner Skel", inp={"abp": "@ai.ReturnValue"})
    g.call("hs", K_MATH, "GreaterEqual_IntInt", inp={"A": "@sk.skel", "B": "0"}); g.branch("bs", "@hs.ReturnValue"); g.n("f2", "call_self", function="CPose Partner Fail")
    g.n("co", "call_self", function="CPose Partner Cols", inp={"skel": "@sk.skel"}); g.n("rf", "call_self", function="CPose Partner Ref", inp={"abp": "@ai.ReturnValue"})
    g.set("sr", "CPosePReady", inp={"CPosePReady": "true"}); g.n("fr", "call_self", function="CPose Partner Frame")
    g.get("gp3", "CPosePartner"); g.call("sh", E_ACTOR, "SetActorHiddenInGame", inp={"self": "@gp3.CPosePartner", "bNewHidden": "false"})
    g.chain("entry", "s", "bo", "bk", "sk", "bs", "co", "rf", "sr", "fr", "sh"); g.chain("bk:else", "f1"); g.chain("bs:else", "f2")
    return fn("Partner Ready", [param("partner", "object:" + E_ACTOR), param("ok", "bool")], graph=g)


def f_partner_wanted():
    """The pose in CPoseTmp brings a partner and it is on: animated (Frames > 1), a Kind, not switched off (cposep:<name> not in CPosePartnerOff)."""
    g = G(); g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp"); g.brk("pt", S_POSEPARTNER, "@bp.Partner")
    g.call("an", K_MATH, "Greater_IntInt", inp={"A": "@bp.Frames", "B": "1"}); g.call("ke", K_STR, "IsEmpty", inp={"InString": "@pt.Kind"}); g.call("kn", K_MATH, "Not_PreBool", inp={"A": "@ke.ReturnValue"})
    g.get("go", "CPosePartnerOff"); g.call("hc", K_ARR, "Array_Contains", inp={"TargetArray": "@go.CPosePartnerOff", "ItemToFind": _pkey(g, "k", "@bp.Name")}); g.call("on", K_MATH, "Not_PreBool", inp={"A": "@hc.ReturnValue"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@an.ReturnValue", "B": "@kn.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@on.ReturnValue"})
    g.link("a2.ReturnValue", "return.yes"); g.chain("entry", "return")
    return fn("CPose Partner Wanted", outputs=[param("yes", "bool")], graph=g)


def f_partner_load():
    """The partner's track of the pose in CPoseTmp into the manager's variables, once (the tick reads single values); an empty Offset
    becomes one identity entry (the partner stands at Jodi's start frame); the columns come with Partner Ready (they need its skeleton)."""
    g = G(); g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp"); g.brk("pt", S_POSEPARTNER, "@bp.Partner")
    g.call("nb", K_ARR, "Array_Length", inp={"TargetArray": "@pt.Bones"}); sets = []
    for v, val in [("CPosePRots", "@pt.Rot"), ("CPosePRecBones", "@pt.Bones"), ("CPosePNb", "@nb.ReturnValue"), ("CPosePOffset", "@pt.Offset"),
                   ("CPosePRootRots", "@pt.RootRots"), ("CPosePRootHeights", "@pt.RootHeights"), ("CPosePReady", "false")]:
        g.set("s" + v, v, inp={v: val}); sets.append("s" + v)
    clr = []
    for k, v in enumerate(("CPosePCols", "CPosePNames")): g.get("cg%d" % k, v); g.call("cc%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@cg%d.%s" % (k, v)}); clr.append("cc%d" % k)
    g.get("go", "CPosePOffset"); g.call("on", K_ARR, "Array_Length", inp={"TargetArray": "@go.CPosePOffset"}); g.call("oe", K_MATH, "EqualEqual_IntInt", inp={"A": "@on.ReturnValue", "B": "0"}); g.branch("boe", "@oe.ReturnValue")
    g.call("id", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Scale": "(X=1,Y=1,Z=1)"})   # rotation: none given = zero (no rotator literal)
    g.get("go2", "CPosePOffset"); g.call("oa", K_ARR, "Array_Add", inp={"TargetArray": "@go2.CPosePOffset", "NewItem": "@id.ReturnValue"})
    g.chain("entry", *sets, *clr, "boe", "oa")
    return fn("CPose Partner Load", graph=g)


def f_partner_start():
    """Start Custom Pose: a partner still there from before goes; the pose in CPoseTmp brings one and it is on: its track loaded, Jodi's
    start frame taken, the partner spawned (hidden, see Setup) at its first frame and dressed as the recording (Setup); no actor or
    Setup false: the message, the pose runs alone. Setup true: Partner Ready follows (after the look is in)."""
    g = G(); g.self_("me"); g.n("end", "call_self", function="CPose Partner End"); g.n("wa", "call_self", function="CPose Partner Wanted"); g.branch("bw", "@wa.yes")
    g.n("ld", "call_self", function="CPose Partner Load"); g.set("sst", "CPoseStartT", inp={"CPoseStartT": anchor(g, "st", "CPoseStartPelvis", "CPoseFloorZ", "CPoseYawT")})
    g.get("go", "CPosePOffset"); g.call("o0", K_ARR, "Array_Get", inp={"TargetArray": "@go.CPosePOffset", "Index": "0"}); g.get("gst", "CPoseStartT")
    g.call("tf", K_MATH, "ComposeTransforms", inp={"A": "@o0.Item", "B": "@gst.CPoseStartT"})
    g.n("sp", "spawn", cls=PARTNER, inp={"SpawnTransform": "@tf.ReturnValue", "CollisionHandlingOverride": "AlwaysSpawn", "Owner": "@me.self"}); g.set("spp", "CPosePartner", inp={"CPosePartner": "@sp.ReturnValue"})
    g.get("gp", "CPosePartner"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.CPosePartner"}); g.branch("bvp", "@vp.ReturnValue"); g.n("f1", "call_self", function="CPose Partner Fail")
    g.get("gt", "CPoseTmp"); g.brk("bp", S_JPOSE, "@gt.CPoseTmp"); g.brk("pt", S_POSEPARTNER, "@bp.Partner"); g.get("gp2", "CPosePartner")
    g.call("su", PARTNER, "Setup", inp={"self": "@gp2.CPosePartner", "kind": "@pt.Kind", "meshes": "@pt.Meshes", "props": "@pt.Props"}); g.branch("bsu", "@su.ok")
    g.n("f2", "call_self", function="CPose Partner Fail")
    g.chain("entry", "end", "wa", "bw", "ld", "sst", "sp", "spp", "bvp", "su", "bsu"); g.chain("bvp:else", "f1"); g.chain("bsu:else", "f2")
    return fn("CPose Partner Start", graph=g)


def f_partner_end(): 
    """The partner gone (every end of a pose runs through CPose Finish, which calls this; Start Custom Pose too): its props removed,
    the actor destroyed (its EndPlay takes a zombie still lending its look along); its track let go."""
    g = G(); g.get("gp", "CPosePartner"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.CPosePartner"}); g.branch("bvp", "@vp.ReturnValue")
    g.get("gpc", "PropComps", cls=PARTNER); g.link("gp.CPosePartner", "gpc.self"); g.n("rp", "call_self", function="Remove Pose Props", inp={"comps": "@gpc.PropComps"})
    g.call("da", E_ACTOR, "K2_DestroyActor", inp={"self": "@gp.CPosePartner"})
    g.set("sn", "CPosePartner", inp={"CPosePartner": "None"}); g.set("sr", "CPosePReady", inp={"CPosePReady": "false"})
    clr = []
    for k, v in enumerate(P_ARRAYS): g.get("ag%d" % k, v); g.call("ac%d" % k, K_ARR, "Array_Clear", inp={"TargetArray": "@ag%d.%s" % (k, v)}); clr.append("ac%d" % k)
    g.chain("entry", "bvp", "rp", "da", "sn"); g.chain("bvp:else", "sn"); g.chain("sn", "sr", *clr)
    return fn("CPose Partner End", graph=g)


def f_partner_fail(tt):
    """The partner could not be placed (no class, no actor, Setup or its look failed): the message, once per start - each start ends in
    at most one failure - and the partner gone; Jodi's pose goes on alone."""
    g = G(); g.n("pn", "call_self", function="Pop Notice", inp={"content": tt(g, "tm", "Msg_CPosePartnerMissing")}); g.n("end", "call_self", function="CPose Partner End")
    g.chain("entry", "pn", "end"); return fn("CPose Partner Fail", graph=g)


def f_partner_cols():
    """Per partner bone of skeleton `skel` (CPose Partner Info: CPosePNames) its column in the recording (the first bone of that name;
    names compare without case) or -1 - as CPose Anim Load does for Jodi; an empty pelvis track gets the reference pelvis. Its height
    (component space) is turned into world cm like recorded RootHeights: times the Body's world scale Z (CPose Partner Frame divides by it)."""
    g = G(); g.n("inf", "call_self", function="CPose Partner Info", inp={"skel": "@entry.skel"}); g.set("snm", "CPosePNames", inp={"CPosePNames": "@inf.names"})
    g.get("gpp", "CPosePartner"); g.get("gpb", "Body", cls=RAGDOLL); g.link("gpp.CPosePartner", "gpb.self")
    g.call("bsc", E_SCENECOMP, "K2_GetComponentScale", inp={"self": "@gpb.Body"}); g.call("bscb", K_MATH, "BreakVector", inp={"InVec": "@bsc.ReturnValue"})
    g.call("pzw", K_MATH, "Multiply_FloatFloat", inp={"A": "@inf.pz", "B": "@bscb.Z"})
    fills = []
    for k, (v, val) in enumerate([("CPosePRootRots", "@inf.prot"), ("CPosePRootHeights", "@pzw.ReturnValue")]):
        g.get("tl%d" % k, v); g.call("tn%d" % k, K_ARR, "Array_Length", inp={"TargetArray": "@tl%d.%s" % (k, v)}); g.call("te%d" % k, K_MATH, "EqualEqual_IntInt", inp={"A": "@tn%d.ReturnValue" % k, "B": "0"})
        g.branch("tb%d" % k, "@te%d.ReturnValue" % k); g.get("ta%d" % k, v); g.call("tad%d" % k, K_ARR, "Array_Add", inp={"TargetArray": "@ta%d.%s" % (k, v), "NewItem": val}); fills.append(k)
    g.get("gcc", "CPosePCols"); g.call("ccl", K_ARR, "Array_Clear", inp={"TargetArray": "@gcc.CPosePCols"})
    g.get("gnm", "CPosePNames"); g.foreach("fo", "@gnm.CPosePNames"); g.set("sc0", "CPosePColTmp", inp={"CPosePColTmp": "-1"})
    g.get("grb", "CPosePRecBones"); g.foreach("fi", "@grb.CPosePRecBones")
    g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@fo.Array Element", "B": "@fi.Array Element"}); g.get("gct", "CPosePColTmp")
    g.call("nf", K_MATH, "EqualEqual_IntInt", inp={"A": "@gct.CPosePColTmp", "B": "-1"}); g.call("hit", K_MATH, "BooleanAND", inp={"A": "@eq.ReturnValue", "B": "@nf.ReturnValue"}); g.branch("bh", "@hit.ReturnValue")
    g.set("sc1", "CPosePColTmp", inp={"CPosePColTmp": "@fi.Array Index"}); g.get("gcc2", "CPosePCols"); g.get("gct2", "CPosePColTmp")
    g.call("acol", K_ARR, "Array_Add", inp={"TargetArray": "@gcc2.CPosePCols", "NewItem": "@gct2.CPosePColTmp"})
    g.chain("entry", "inf", "snm", "tb0"); g.chain("tb0", "tad0", "tb1"); g.chain("tb0:else", "tb1"); g.chain("tb1", "tad1", "ccl"); g.chain("tb1:else", "ccl")
    g.chain("ccl", "fo"); g.chain("fo", "sc0", "fi"); g.chain("fi", "bh", "sc1"); g.chain("fi:Completed", "acol")
    return fn("CPose Partner Cols", [param("skel", "int")], graph=g)


def f_psample():
    """Pure, as CPose Sample for the partner's recording: column `col` between frames i and j (blend a), the shortest way round."""
    g = G(); g.get("gr", "CPosePRots"); g.get("gn", "CPosePNb")
    for k, f in enumerate(("i", "j")):
        g.call("m%d" % k, K_MATH, "Multiply_IntInt", inp={"A": "@entry." + f, "B": "@gn.CPosePNb"}); g.call("x%d" % k, K_MATH, "Add_IntInt", inp={"A": "@m%d.ReturnValue" % k, "B": "@entry.col"})
        g.call("r%d" % k, K_ARR, "Array_Get", inp={"TargetArray": "@gr.CPosePRots", "Index": "@x%d.ReturnValue" % k})
    g.call("rl", K_MATH, "RLerp", inp={"A": "@r0.Item", "B": "@r1.Item", "Alpha": "@entry.a", "bShortestPath": "true"}); g.link("rl.ReturnValue", "return.rot")
    return fn("CPose PSample", [param("col", "int"), param("i", "int"), param("j", "int"), param("a", "float")], [param("rot", ROT)], graph=g, pure=True)


def f_partner_place():
    """Pure: the partner's frame at frames i / j / blend a in the world: Offset blended (place linear, rotation the shortest way) behind
    Jodi's start frame (ComposeTransforms(Offset, CPoseStartT))."""
    g = G(); oi = _track_get(g, "oi", "CPosePOffset", "@entry.i"); oj = _track_get(g, "oj", "CPosePOffset", "@entry.j")
    g.call("bi", K_MATH, "BreakTransform", inp={"InTransform": oi}); g.call("bj", K_MATH, "BreakTransform", inp={"InTransform": oj})
    g.call("lo", K_MATH, "VLerp", inp={"A": "@bi.Location", "B": "@bj.Location", "Alpha": "@entry.a"})
    g.call("ro", K_MATH, "RLerp", inp={"A": "@bi.Rotation", "B": "@bj.Rotation", "Alpha": "@entry.a", "bShortestPath": "true"})
    g.call("mt", K_MATH, "MakeTransform", inp={"Location": "@lo.ReturnValue", "Rotation": "@ro.ReturnValue", "Scale": "(X=1,Y=1,Z=1)"}); g.get("gst", "CPoseStartT")
    g.call("ct", K_MATH, "ComposeTransforms", inp={"A": "@mt.ReturnValue", "B": "@gst.CPoseStartT"}); g.link("ct.ReturnValue", "return.t")
    return fn("CPose Partner Place", [param("i", "int"), param("j", "int"), param("a", "float")], [param("t", S_TF)], graph=g, pure=True)


def f_partner_root():
    """Pure: the partner's pelvis at frames i / j / blend a: rotation relative to its frame (the shortest way), height above it (cm)."""
    g = G(); g.call("rl", K_MATH, "RLerp", inp={"A": _track_get(g, "r0", "CPosePRootRots", "@entry.i"), "B": _track_get(g, "r1", "CPosePRootRots", "@entry.j"), "Alpha": "@entry.a", "bShortestPath": "true"})
    g.call("hl", K_MATH, "Lerp", inp={"A": _track_get(g, "h0", "CPosePRootHeights", "@entry.i"), "B": _track_get(g, "h1", "CPosePRootHeights", "@entry.j"), "Alpha": "@entry.a"})
    g.link("rl.ReturnValue", "return.rot"); g.link("hl.ReturnValue", "return.h")
    return fn("CPose Partner Root", [param("i", "int"), param("j", "int"), param("a", "float")], [param("rot", ROT), param("h", "float")], graph=g, pure=True)


def f_partner_frame():
    """Per tick behind Jodi's frame (Custom Pose Tick, only with a partner that is ready), from the same CPoseI / CPoseJ / CPoseA: the
    actor to its frame (place and rotation; its scale stays), the pelvis from its tracks into component space, the bones through its
    AnimBP (CPose Partner Write). Its APose stays 1: it does not blend with Jodi's alpha, it goes with the end of the pose."""
    g = G(); g.get("gi", "CPoseI"); g.get("gj", "CPoseJ"); g.get("ga", "CPoseA"); ija = {"i": "@gi.CPoseI", "j": "@gj.CPoseJ", "a": "@ga.CPoseA"}
    g.n("pl", "call_self", function="CPose Partner Place", inp=ija); g.set("sw", "CPosePW", inp={"CPosePW": "@pl.t"})
    g.get("gp", "CPosePartner"); g.get("gw", "CPosePW"); g.call("bw", K_MATH, "BreakTransform", inp={"InTransform": "@gw.CPosePW"})
    g.call("sl", E_ACTOR, "K2_SetActorLocationAndRotation", inp={"self": "@gp.CPosePartner", "NewLocation": "@bw.Location", "NewRotation": "@bw.Rotation", "bSweep": "false", "bTeleport": "true"})
    g.get("gb", "Body", cls=RAGDOLL); g.link("gp.CPosePartner", "gb.self"); g.call("ctw", E_SCENECOMP, "K2_GetComponentToWorld", inp={"self": "@gb.Body"})
    g.n("rt", "call_self", function="CPose Partner Root", inp=ija)
    g.call("wr", K_MATH, "TransformRotation", inp={"T": "@gw.CPosePW", "Rotation": "@rt.rot"}); g.call("lr", K_MATH, "InverseTransformRotation", inp={"T": "@ctw.ReturnValue", "Rotation": "@wr.ReturnValue"})
    g.call("up", K_MATH, "MakeVector", inp={"X": "0.0", "Y": "0.0", "Z": "@rt.h"}); g.call("wl", K_MATH, "TransformLocation", inp={"T": "@gw.CPosePW", "Location": "@up.ReturnValue"})
    g.call("ll", K_MATH, "InverseTransformLocation", inp={"T": "@ctw.ReturnValue", "Location": "@wl.ReturnValue"})
    g.call("ai", E_SKM, "GetAnimInstance", inp={"self": "@gb.Body"})
    g.n("wr8", "call_self", function="CPose Partner Write", inp={"abp": "@ai.ReturnValue", **ija, "prot": "@lr.ReturnValue", "ploc": "@ll.ReturnValue"})
    g.chain("entry", "sw", "sl", "wr8")
    return fn("CPose Partner Frame", graph=g)


def f_toggle_partner():
    """Menu "Partner: on / off" of a custom pose's tile (`name` = its key cpose:<name>): cposep:<name> in / out of CPosePartnerOff, saved.
    Switched off while that pose runs: its partner goes at once; switched on: it comes with the next start."""
    g = G(); nm = _tile_name(g, "tn", "@entry.name"); k = _pkey(g, "k", nm)
    g.get("go", "CPosePartnerOff"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@go.CPosePartnerOff", "Item": k}); g.branch("b", "@rm.ReturnValue")
    g.get("go2", "CPosePartnerOff"); g.call("ad", K_ARR, "Array_AddUnique", inp={"TargetArray": "@go2.CPosePartnerOff", "NewItem": k})
    g.n("sv", "call_self", function="Save Settings"); g.n("sv2", "call_self", function="Save Settings")
    g.get("gc", "CPose"); g.call("run", K_STR, "EqualEqual_StriStri", inp={"A": "@gc.CPose", "B": nm}); g.branch("br", "@run.ReturnValue"); g.n("end", "call_self", function="CPose Partner End")
    g.chain("entry", "rm", "b", "sv"); g.chain("b:else", "ad", "sv2", "br", "end")
    return fn("Toggle CPose Partner", [param("name", "name")], graph=g)


def f_partner_menu_state():
    """For the tile menu (`name` = cpose:<name>): has = the pose is animated and brings a partner (the menu row "Partner: on / off" only
    then), on = its partner is not switched off."""
    import cposes as cp
    g = G(); g.n("ld", "call_self", function="Load Pose Save"); g.n("ix", "call_self", function="CPose Tile Index", inp={"name": "@entry.name"})
    g.set("s0", "CPoseOk", inp={"CPoseOk": "false"}); g.call("vi", K_ARR, "Array_IsValidIndex", inp={"TargetArray": cp.cp_arr(g, "pv"), "IndexToTest": "@ix.index"}); g.branch("bvi", "@vi.ReturnValue")
    g.call("ge", K_ARR, "Array_Get", inp={"TargetArray": cp.cp_arr(g, "pg"), "Index": "@ix.index"}); g.brk("bp", S_JPOSE, "@ge.Item"); g.brk("pt", S_POSEPARTNER, "@bp.Partner")
    g.call("an", K_MATH, "Greater_IntInt", inp={"A": "@bp.Frames", "B": "1"}); g.call("ke", K_STR, "IsEmpty", inp={"InString": "@pt.Kind"}); g.call("kn", K_MATH, "Not_PreBool", inp={"A": "@ke.ReturnValue"})
    g.call("hp", K_MATH, "BooleanAND", inp={"A": "@an.ReturnValue", "B": "@kn.ReturnValue"}); g.set("s1", "CPoseOk", inp={"CPoseOk": "@hp.ReturnValue"})
    g.get("go", "CPosePartnerOff"); g.call("hc", K_ARR, "Array_Contains", inp={"TargetArray": "@go.CPosePartnerOff", "ItemToFind": _pkey(g, "k", _tile_name(g, "tn", "@entry.name"))})
    g.call("on", K_MATH, "Not_PreBool", inp={"A": "@hc.ReturnValue"}); g.get("gok", "CPoseOk")
    g.link("gok.CPoseOk", "return.has"); g.link("on.ReturnValue", "return.on")
    g.chain("entry", "ld", "ix", "s0", "bvi", "s1", "return"); g.chain("bvi:else", "return")
    return fn("CPose Partner Menu State", [param("name", "name")], [param("has", "bool"), param("on", "bool")], graph=g)


def manager_functions(ts, tt):
    """The manager's partner functions (gen_manager_ui passes its string helpers); the per-bone ones only as signatures (bodies: play_augment)."""
    return [f_mgr_partner_ready(), f_anchor(), f_partner_wanted(), f_partner_load(), f_partner_start(), f_partner_end(), f_partner_fail(tt), f_partner_cols(),
            f_psample(), f_partner_place(), f_partner_root(), f_partner_frame(), f_toggle_partner(), f_partner_menu_state()] + [_play_fn(n) for n in PLAY_SIGS]


# ---- PLAY_JSON_NAME: the per-bone bodies, from the game's skeleton at build time ----
def _abp_cast(g, p, abp_pin, name):
    g.cast(p, abp_path(name), abp_pin, pure=False, miss="ignore"); return "@%s.AsABP" % p


def f_play_skel(skels):
    """The index of the PARTNER_SKELETONS entry whose AnimBP `abp` is (the partner's body runs the one of its skeleton), -1: none."""
    g = G(); prev = "entry"
    for k, (name, *_rest) in enumerate(skels):
        _abp_cast(g, "c%d" % k, "@entry.abp", name); r = "return" if k == 0 else "r%d" % k
        if k: g.n(r, "return_new")
        g.link(g.lit_int("l%d" % k, str(k))[1:], r + ".skel"); g.chain(prev, "c%d" % k, r); prev = "c%d:CastFailed" % k
    g.n("rf", "return_new"); g.link(g.lit_int("lf", "-1")[1:], "rf.skel"); g.chain(prev, "rf")
    return _play_fn("CPose Partner Skel", g)


def f_play_info(skels):
    """Skeleton `skel`'s partner bones (the AnimBP's, parents first), its reference pelvis rotation and height (component space)."""
    g = G(); prev = "entry"
    for k, (name, _sk, bones, _ref, prot, pz) in enumerate(skels):
        g.call("e%d" % k, K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.skel", "B": str(k)}); g.branch("b%d" % k, "@e%d.ReturnValue" % k)
        g.n("a%d" % k, "make_array", count=len(bones), type="name", inp={"[%d]" % i: g.lit_name("n%d_%d" % (k, i), b) for i, (b, _) in enumerate(bones)})
        g.call("pr%d" % k, K_MATH, "MakeRotator", inp={"Pitch": str(prot[0]), "Yaw": str(prot[1]), "Roll": str(prot[2])})
        r = "return" if k == 0 else "r%d" % k
        if k: g.n(r, "return_new")
        g.link("a%d.Array" % k, r + ".names"); g.link("pr%d.ReturnValue" % k, r + ".prot"); g.link(g.lit_float("z%d" % k, str(pz))[1:], r + ".pz")
        g.chain(prev, "b%d" % k, r); prev = "b%d:else" % k
    g.n("rf", "return_new"); g.chain(prev, "rf")
    return _play_fn("CPose Partner Info", g)


def _bone_blocks(g, skels, block):
    """Per skeleton: an impure cast of entry.abp to its AnimBP, then `block(g, p, a, cast_pin, m, bone)` per partner bone but the
    pelvis - a branch whose both exits run into the next block. Returns nothing; a failed cast tries the next skeleton."""
    prev = "entry"
    for k, (name, _sk, bones, *_r) in enumerate(skels):
        a = abp_path(name); c = _abp_cast(g, "c%d" % k, "@entry.abp", name)
        head = block(g, "h%d" % k, a, c, None, None)   # once per skeleton (or None)
        g.chain(prev, "c%d" % k); tails = ["c%d" % k]
        if head:
            for t in tails: g.chain(t, head[0])
            if len(head) > 1: g.chain(*head)
            tails = [head[-1]]
        for m, (b, _) in enumerate(bones):
            if b == "pelvis": continue
            br, w = block(g, "k%d_%d" % (k, m), a, c, m, b)
            for t in tails: g.chain(t, br)
            g.chain(br, w); tails = [br + ":else", w]
        prev = "c%d:CastFailed" % k


def f_play_write(skels):
    """The frames of now into the partner AnimBP of its skeleton: the pelvis (component space, worked out by CPose Partner Frame), then
    every other partner bone with a column in the recording (one fixed block per bone, as CPose Anim Write for Jodi; no loop, no map)."""
    g = G(); g.get("gc", "CPosePCols")
    def block(g, p, a, c, m, b):
        if b is None:
            g.n(p + "r", "set", var=PELVIS_ROT_VAR, cls=a, inp={"self": c, PELVIS_ROT_VAR: "@entry.prot"}); g.n(p + "l", "set", var=PELVIS_VAR, cls=a, inp={"self": c, PELVIS_VAR: "@entry.ploc"})
            return [p + "r", p + "l"]
        g.call(p + "c", K_ARR, "Array_Get", inp={"TargetArray": "@gc.CPosePCols", "Index": str(m)}); g.call(p + "h", K_MATH, "GreaterEqual_IntInt", inp={"A": "@%sc.Item" % p, "B": "0"})
        g.branch(p + "b", "@%sh.ReturnValue" % p)
        g.n(p + "s", "call_self", function="CPose PSample", inp={"col": "@%sc.Item" % p, "i": "@entry.i", "j": "@entry.j", "a": "@entry.a"})
        g.n(p + "w", "set", var=var_name(b), cls=a, inp={"self": c, var_name(b): "@%ss.rot" % p}); return p + "b", p + "w"
    _bone_blocks(g, skels, block)
    return _play_fn("CPose Partner Write", g)


def f_play_ref(skels):
    """Once when the partner is ready: every partner bone the recording lacks (column -1) at its reference rotation (MakeRotator, read from
    the game's skeleton at build time) - else its variable would hold 0 and the Replace node would twist it."""
    g = G(); g.get("gc", "CPosePCols"); refs = {name: ref for name, _sk, _b, ref, *_r in skels}
    def block(g, p, a, c, m, b):
        if b is None: return None
        name = next(n for n, _sk, bs, *_r in skels if abp_path(n) == a)
        pr, ya, ro = refs[name].get(b, (0.0, 0.0, 0.0))
        g.call(p + "c", K_ARR, "Array_Get", inp={"TargetArray": "@gc.CPosePCols", "Index": str(m)}); g.call(p + "h", K_MATH, "Less_IntInt", inp={"A": "@%sc.Item" % p, "B": "0"})
        g.branch(p + "b", "@%sh.ReturnValue" % p); g.call(p + "r", K_MATH, "MakeRotator", inp={"Pitch": str(pr), "Yaw": str(ya), "Roll": str(ro)})
        g.n(p + "w", "set", var=var_name(b), cls=a, inp={"self": c, var_name(b): "@%sr.ReturnValue" % p}); return p + "b", p + "w"
    _bone_blocks(g, skels, block)
    return _play_fn("CPose Partner Ref", g)


def play_augment(skels):
    """skels = [(name, skeleton, bones, {bone: local reference rotator}, pelvis reference rotator, pelvis reference height)]: the manager
    augment with the bodies of PLAY_SIGS (in PLAY_JSON_NAME, after 50_manager_ui.json)."""
    return blueprint(MGR, mode="augment", functions=[f_play_skel(skels), f_play_info(skels), f_play_write(skels), f_play_ref(skels)])


def play_skeletons():
    """PARTNER_SKELETONS with their bones and reference pose from the player's game (cached)."""
    out = []
    for name, sk in PARTNER_SKELETONS:
        bones = partner_bones(sk); parents, ref = skeleton_ref(sk)
        prot, pz = pelvis_component(parents, ref)
        out.append((name, sk, bones, {b: rotator(ref[b][:4]) for b, _ in bones}, prot, pz))
    return out


def play_assets():
    return [play_augment(play_skeletons())]


def manager_test_hooks(g):
    """Custom events for tests/editor/test_posepartner.py (the manager's event graph); results in TmpI / TmpStr / TmpFloat."""
    import cposes as cp
    SN = S_JPOSE.rsplit("/", 1)[-1]; PN = S_POSEPARTNER.rsplit("/", 1)[-1]
    def rot(id_, yaw): g.call(id_, K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": yaw}); return "@%s.ReturnValue" % id_
    # a 2-frame pose at 1 frame/s, not looping, Jodi: pelvis + head still; partner `kind`: bones SPINE_01 (capitals: found without case) and
    # pelvis, spine_01 yaw 0 -> 20, pelvis tracks yaw 0 -> 40 and 50 -> 70 cm, Offset (0,0,0) yaw 0 -> (100,0,0) yaw 90
    g.custom("pz1", "Test Store Partner CPose", [param("name", "string"), param("kind", "string")])
    g.n("pz1_jb", "make_array", count=2, type="name", inp={"[0]": g.lit_name("pz1_n0", "pelvis"), "[1]": g.lit_name("pz1_n1", "head")})
    g.n("pz1_jr", "make_array", count=4, type=ROT, inp={"[%d]" % i: rot("pz1_r%d" % i, "0.0") for i in range(4)})
    g.n("pz1_pb", "make_array", count=2, type="name", inp={"[0]": g.lit_name("pz1_m0", "SPINE_01"), "[1]": g.lit_name("pz1_m1", "pelvis")})
    g.n("pz1_pr", "make_array", count=4, type=ROT, inp={"[0]": rot("pz1_q0", "0.0"), "[1]": rot("pz1_q1", "0.0"), "[2]": rot("pz1_q2", "20.0"), "[3]": rot("pz1_q3", "0.0")})
    g.n("pz1_rr", "make_array", count=2, type=ROT, inp={"[0]": rot("pz1_u0", "0.0"), "[1]": rot("pz1_u1", "40.0")})
    g.n("pz1_rh", "make_array", count=2, type="float", inp={"[0]": g.lit_float("pz1_h0", "50.0"), "[1]": g.lit_float("pz1_h1", "70.0")})
    g.call("pz1_o0", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": rot("pz1_v0", "0.0"), "Scale": "(X=1,Y=1,Z=1)"})
    g.call("pz1_o1", K_MATH, "MakeTransform", inp={"Location": "(X=100,Y=0,Z=0)", "Rotation": rot("pz1_v1", "90.0"), "Scale": "(X=1,Y=1,Z=1)"})
    g.n("pz1_of", "make_array", count=2, type=S_TF, inp={"[0]": "@pz1_o0.ReturnValue", "[1]": "@pz1_o1.ReturnValue"})
    g.make("pz1_p", S_POSEPARTNER, Kind="@pz1.kind", Bones="@pz1_pb.Array", Rot="@pz1_pr.Array", RootRots="@pz1_rr.Array", RootHeights="@pz1_rh.Array", Offset="@pz1_of.Array")
    g.make("pz1_m", S_JPOSE, Name="@pz1.name", Bones="@pz1_jb.Array", Rot="@pz1_jr.Array", RootHeight="90.0", Frames="2", Rate="1.0", Loop="false", Partner="@pz1_p." + PN)
    g.n("pz1_s", "call_self", function="Store Custom Pose", inp={"pose": "@pz1_m." + SN}); g.chain("pz1", "pz1_s")
    # the stored pose `name` loaded as Start Custom Pose would (its frames, CPose Partner Wanted -> TmpI, the partner track, the columns of skeleton 0)
    g.custom("pz2", "Test CPose Partner Load", [param("name", "string")]); g.n("pz2_x", "call_self", function="CPose Index", inp={"name": "@pz2.name"})
    g.n("pz2_l", "call_self", function="CPose Anim Load", inp={"index": "@pz2_x.index"}); g.n("pz2_w", "call_self", function="CPose Partner Wanted")
    g.call("pz2_i", K_MATH, "Conv_BoolToInt", inp={"InBool": "@pz2_w.yes"}); g.set("pz2_s", "TmpI", inp={"TmpI": "@pz2_i.ReturnValue"})
    g.n("pz2_p", "call_self", function="CPose Partner Load"); g.n("pz2_c", "call_self", function="CPose Partner Cols", inp={"skel": "0"})
    g.chain("pz2", "pz2_x", "pz2_l", "pz2_w", "pz2_s", "pz2_p", "pz2_c")
    # Jodi's start frame at (x, 0, 0), yaw `yaw`
    g.custom("pz3", "Test CPose Partner Start T", [param("x", "float"), param("yaw", "float")]); g.call("pz3_v", K_MATH, "MakeVector", inp={"X": "@pz3.x", "Y": "0.0", "Z": "0.0"})
    g.call("pz3_t", K_MATH, "MakeTransform", inp={"Location": "@pz3_v.ReturnValue", "Rotation": rot("pz3_r", "@pz3.yaw"), "Scale": "(X=1,Y=1,Z=1)"})
    g.set("pz3_s", "CPoseStartT", inp={"CPoseStartT": "@pz3_t.ReturnValue"}); g.chain("pz3", "pz3_s")
    # the partner's values at the frames of now: TmpFloat = yaw of `bone` from its column (-999: no column), TmpStr = "x|y|yaw|pelvis yaw|height" (rounded)
    g.custom("pz4", "Test CPose Partner Now", [param("bone", "name")]); g.get("pz4_gi", "CPoseI"); g.get("pz4_gj", "CPoseJ"); g.get("pz4_ga", "CPoseA")
    ija = {"i": "@pz4_gi.CPoseI", "j": "@pz4_gj.CPoseJ", "a": "@pz4_ga.CPoseA"}
    g.get("pz4_gn", "CPosePNames"); g.call("pz4_f", K_ARR, "Array_Find", inp={"TargetArray": "@pz4_gn.CPosePNames", "ItemToFind": "@pz4.bone"}); g.set("pz4_n", "TmpFloat", inp={"TmpFloat": "-999.0"})
    g.call("pz4_h", K_MATH, "GreaterEqual_IntInt", inp={"A": "@pz4_f.ReturnValue", "B": "0"}); g.branch("pz4_b", "@pz4_h.ReturnValue")
    g.get("pz4_gc", "CPosePCols"); g.call("pz4_c", K_ARR, "Array_Get", inp={"TargetArray": "@pz4_gc.CPosePCols", "Index": "@pz4_f.ReturnValue"})
    g.call("pz4_h2", K_MATH, "GreaterEqual_IntInt", inp={"A": "@pz4_c.Item", "B": "0"}); g.branch("pz4_b2", "@pz4_h2.ReturnValue")
    g.n("pz4_s", "call_self", function="CPose PSample", inp={"col": "@pz4_c.Item", **ija}); g.call("pz4_sb", K_MATH, "BreakRotator", inp={"InRot": "@pz4_s.rot"}); g.set("pz4_y", "TmpFloat", inp={"TmpFloat": "@pz4_sb.Yaw"})
    g.n("pz4_p", "call_self", function="CPose Partner Place", inp=ija); g.call("pz4_pb", K_MATH, "BreakTransform", inp={"InTransform": "@pz4_p.t"})
    g.call("pz4_pv", K_MATH, "BreakVector", inp={"InVec": "@pz4_pb.Location"}); g.call("pz4_pr", K_MATH, "BreakRotator", inp={"InRot": "@pz4_pb.Rotation"})
    g.n("pz4_r", "call_self", function="CPose Partner Root", inp=ija); g.call("pz4_rr", K_MATH, "BreakRotator", inp={"InRot": "@pz4_r.rot"})
    parts = ["@pz4_pv.X", "@pz4_pv.Y", "@pz4_pr.Yaw", "@pz4_rr.Yaw", "@pz4_r.h"]; prev = None
    for k, v in enumerate(parts):
        g.call("pz4_ro%d" % k, K_MATH, "Round", inp={"A": v}); g.call("pz4_st%d" % k, K_STR, "Conv_IntToString", inp={"InInt": "@pz4_ro%d.ReturnValue" % k}); cur = "@pz4_st%d.ReturnValue" % k
        if prev: g.call("pz4_c%d" % k, K_STR, "Concat_StrStr", inp={"A": prev, "B": "|"}); g.call("pz4_d%d" % k, K_STR, "Concat_StrStr", inp={"A": "@pz4_c%d.ReturnValue" % k, "B": cur}); cur = "@pz4_d%d.ReturnValue" % k
        prev = cur
    g.set("pz4_ss", "TmpStr", inp={"TmpStr": prev})
    g.chain("pz4", "pz4_n", "pz4_b", "pz4_b2", "pz4_y", "pz4_ss"); g.chain("pz4_b:else", "pz4_ss"); g.chain("pz4_b2:else", "pz4_ss")
    # the switch: TmpI = CPose Partner Wanted for the stored pose `name` (CPoseTmp filled as Start does); Toggle as the tile menu does
    g.custom("pz5", "Test CPose Partner Wanted", [param("name", "string")]); g.n("pz5_x", "call_self", function="CPose Index", inp={"name": "@pz5.name"})
    g.n("pz5_f", "call_self", function="CPose Fill Map", inp={"index": "@pz5_x.index"}); g.n("pz5_w", "call_self", function="CPose Partner Wanted")
    g.call("pz5_i", K_MATH, "Conv_BoolToInt", inp={"InBool": "@pz5_w.yes"}); g.set("pz5_s", "TmpI", inp={"TmpI": "@pz5_i.ReturnValue"}); g.chain("pz5", "pz5_x", "pz5_f", "pz5_w", "pz5_s")
    g.custom("pz6", "Test CPose Partner Toggle", [param("name", "string")]); g.call("pz6_c", K_STR, "Concat_StrStr", inp={"A": TILE_KEY, "B": "@pz6.name"})
    g.call("pz6_n", K_STR, "Conv_StringToName", inp={"InString": "@pz6_c.ReturnValue"}); g.n("pz6_t", "call_self", function="Toggle CPose Partner", inp={"name": "@pz6_n.ReturnValue"})
    g.n("pz6_m", "call_self", function="CPose Partner Menu State", inp={"name": "@pz6_n.ReturnValue"}); g.call("pz6_h", K_MATH, "Conv_BoolToInt", inp={"InBool": "@pz6_m.has"})
    g.call("pz6_o", K_MATH, "Conv_BoolToInt", inp={"InBool": "@pz6_m.on"}); g.call("pz6_o2", K_MATH, "Multiply_IntInt", inp={"A": "@pz6_o.ReturnValue", "B": "2"})
    g.call("pz6_sum", K_MATH, "Add_IntInt", inp={"A": "@pz6_h.ReturnValue", "B": "@pz6_o2.ReturnValue"}); g.set("pz6_s", "TmpI", inp={"TmpI": "@pz6_sum.ReturnValue"})   # has + 2 x on, after the toggle
    g.chain("pz6", "pz6_t", "pz6_m", "pz6_s")
    # a partner actor made by the test (spawning crashes the commandlet) as the running pose's, ready
    g.custom("pz7", "Test CPose Partner Set", [param("partner", "object:" + PARTNER)]); g.set("pz7_s", "CPosePartner", inp={"CPosePartner": "@pz7.partner"})
    g.set("pz7_r", "CPosePReady", inp={"CPosePReady": "true"}); g.chain("pz7", "pz7_s", "pz7_r")
    # the Enemies tab's count and its Kill all / Remove all with a partner on: TmpI = the count
    g.custom("pz8", "Test CPose Partner Not Enemy"); g.n("pz8_c", "call_self", function="Enemy Alive Count"); g.set("pz8_s", "TmpI", inp={"TmpI": "@pz8_c.n"})
    g.n("pz8_k", "call_self", function="Enemy Kill All"); g.n("pz8_r", "call_self", function="Enemy Remove All"); g.chain("pz8", "pz8_c", "pz8_s", "pz8_k", "pz8_r")
    # the placement convention both ways: frame F (fx, fy, yaw fyaw) -> Offset relative to the start frame S (sx, 0, 0, yaw syaw) as the
    # recorder takes it -> composed back as playback does; TmpStr = "x|y|yaw" (rounded), F again
    g.custom("pz9", "Test CPose Partner Round Trip", [param("fx", "float"), param("fy", "float"), param("fyaw", "float"), param("sx", "float"), param("syaw", "float")])
    g.call("pz9_fv", K_MATH, "MakeVector", inp={"X": "@pz9.fx", "Y": "@pz9.fy", "Z": "0.0"}); g.call("pz9_f", K_MATH, "MakeTransform", inp={"Location": "@pz9_fv.ReturnValue", "Rotation": rot("pz9_fr", "@pz9.fyaw"), "Scale": "(X=1,Y=1,Z=1)"})
    g.call("pz9_sv", K_MATH, "MakeVector", inp={"X": "@pz9.sx", "Y": "0.0", "Z": "0.0"}); g.call("pz9_s", K_MATH, "MakeTransform", inp={"Location": "@pz9_sv.ReturnValue", "Rotation": rot("pz9_sr", "@pz9.syaw"), "Scale": "(X=1,Y=1,Z=1)"})
    g.call("pz9_o", K_MATH, "MakeRelativeTransform", inp={"A": "@pz9_f.ReturnValue", "RelativeTo": "@pz9_s.ReturnValue"}); g.call("pz9_w", K_MATH, "ComposeTransforms", inp={"A": "@pz9_o.ReturnValue", "B": "@pz9_s.ReturnValue"})
    g.call("pz9_b", K_MATH, "BreakTransform", inp={"InTransform": "@pz9_w.ReturnValue"}); g.call("pz9_bv", K_MATH, "BreakVector", inp={"InVec": "@pz9_b.Location"}); g.call("pz9_br", K_MATH, "BreakRotator", inp={"InRot": "@pz9_b.Rotation"})
    prev = None
    for k, v in enumerate(["@pz9_bv.X", "@pz9_bv.Y", "@pz9_br.Yaw"]):
        g.call("pz9_ro%d" % k, K_MATH, "Round", inp={"A": v}); g.call("pz9_st%d" % k, K_STR, "Conv_IntToString", inp={"InInt": "@pz9_ro%d.ReturnValue" % k}); cur = "@pz9_st%d.ReturnValue" % k
        if prev: g.call("pz9_c%d" % k, K_STR, "Concat_StrStr", inp={"A": prev, "B": "|"}); g.call("pz9_d%d" % k, K_STR, "Concat_StrStr", inp={"A": "@pz9_c%d.ReturnValue" % k, "B": cur}); cur = "@pz9_d%d.ReturnValue" % k
        prev = cur
    g.set("pz9_ss", "TmpStr", inp={"TmpStr": prev}); g.chain("pz9", "pz9_ss")
    # the anchor both ways with a different pelvis-to-mesh offset: recorded with Jodi's pelvis at (rx, ry), played with it at (qx, qy),
    # both on floor `floor`, facing `yaw`; the zombie frame F (fx, fy, floor, fyaw) -> Offset against CPose Anchor(rec) -> playback sets
    # CPoseStartPelvis / CPoseFloorZ / CPoseYawT as CPose Write Pose does and takes CPoseStartT as CPose Partner Start does (anchor());
    # TmpStr = "x - qx|y - qy|z - floor|yaw" of the composed place (rounded): the partner relative to Jodi's pelvis, as recorded
    g.custom("pza", "Test CPose Partner Anchor Trip", [param(n, "float") for n in ("rx", "ry", "qx", "qy", "floor", "yaw", "fx", "fy", "fyaw")])
    g.call("pza_yt", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": rot("pza_yr", "@pza.yaw"), "Scale": "(X=1,Y=1,Z=1)"})
    g.call("pza_rv", K_MATH, "MakeVector", inp={"X": "@pza.rx", "Y": "@pza.ry", "Z": "@pza.floor"})
    g.n("pza_ra", "call_self", function="CPose Anchor", inp={"pelvis": "@pza_rv.ReturnValue", "floor": "@pza.floor", "yawt": "@pza_yt.ReturnValue"})
    g.call("pza_fv", K_MATH, "MakeVector", inp={"X": "@pza.fx", "Y": "@pza.fy", "Z": "@pza.floor"})
    g.call("pza_f", K_MATH, "MakeTransform", inp={"Location": "@pza_fv.ReturnValue", "Rotation": rot("pza_fr", "@pza.fyaw"), "Scale": "(X=1,Y=1,Z=1)"})
    g.call("pza_o", K_MATH, "MakeRelativeTransform", inp={"A": "@pza_f.ReturnValue", "RelativeTo": "@pza_ra.t"})
    g.call("pza_pz", K_MATH, "Add_FloatFloat", inp={"A": "@pza.floor", "B": "90.0"}); g.call("pza_qv", K_MATH, "MakeVector", inp={"X": "@pza.qx", "Y": "@pza.qy", "Z": "@pza_pz.ReturnValue"})
    g.set("pza_s1", "CPoseStartPelvis", inp={"CPoseStartPelvis": "@pza_qv.ReturnValue"}); g.set("pza_s2", "CPoseFloorZ", inp={"CPoseFloorZ": "@pza.floor"})
    g.set("pza_s3", "CPoseYawT", inp={"CPoseYawT": "@pza_yt.ReturnValue"}); g.set("pza_s4", "CPoseStartT", inp={"CPoseStartT": anchor(g, "pza_an", "CPoseStartPelvis", "CPoseFloorZ", "CPoseYawT")})
    g.get("pza_gs", "CPoseStartT"); g.call("pza_w", K_MATH, "ComposeTransforms", inp={"A": "@pza_o.ReturnValue", "B": "@pza_gs.CPoseStartT"})
    g.call("pza_b", K_MATH, "BreakTransform", inp={"InTransform": "@pza_w.ReturnValue"}); g.call("pza_bv", K_MATH, "BreakVector", inp={"InVec": "@pza_b.Location"}); g.call("pza_br", K_MATH, "BreakRotator", inp={"InRot": "@pza_b.Rotation"})
    g.call("pza_dx", K_MATH, "Subtract_FloatFloat", inp={"A": "@pza_bv.X", "B": "@pza.qx"}); g.call("pza_dy", K_MATH, "Subtract_FloatFloat", inp={"A": "@pza_bv.Y", "B": "@pza.qy"})
    g.call("pza_dz", K_MATH, "Subtract_FloatFloat", inp={"A": "@pza_bv.Z", "B": "@pza.floor"})
    prev = None
    for k, v in enumerate(["@pza_dx.ReturnValue", "@pza_dy.ReturnValue", "@pza_dz.ReturnValue", "@pza_br.Yaw"]):
        g.call("pza_ro%d" % k, K_MATH, "Round", inp={"A": v}); g.call("pza_st%d" % k, K_STR, "Conv_IntToString", inp={"InInt": "@pza_ro%d.ReturnValue" % k}); cur = "@pza_st%d.ReturnValue" % k
        if prev: g.call("pza_c%d" % k, K_STR, "Concat_StrStr", inp={"A": prev, "B": "|"}); g.call("pza_d%d" % k, K_STR, "Concat_StrStr", inp={"A": "@pza_c%d.ReturnValue" % k, "B": cur}); cur = "@pza_d%d.ReturnValue" % k
        prev = cur
    g.set("pza_ss", "TmpStr", inp={"TmpStr": prev}); g.chain("pza", "pza_s1", "pza_s2", "pza_s3", "pza_s4", "pza_ss")
