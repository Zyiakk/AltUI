#!/usr/bin/env python3
"""Generates assets/46_lookat.json: BP_AltUILookAt, the look-at driver ("Jodi looks at the camera"). Every tick (LookTick) it finds
the player's mesh, casts its post-process instance to ABP_BodyScale (another body: "no look-at body", it lets go and does nothing
else), reads the situation at CheckRate (ReadSit), measures the camera and her head every tick (Geometry), runs the compiled
behaviour model (Look_*, lookat_model via py2bp) and, while looking, writes the 7 look-at nodes of ABP_BodyScale (lookat.py) and the
gaze morphs (Push); when it lets go: zeros once and AltUI's Face tab gaze back from FaceValues (Release).
  Cost: not looking = the actor ticks CheckRate times a second; looking = every frame; switched off and faded out = no tick at all
  (the manager calls Wake). No manager (Manager unset or gone): it lets go and turns its tick off.
Origin: BenenG47's look-at test chip v0.3 (BP_LookAtCamTest, his gen_lookat.py in internal design notes/);
the graphs are his, unchanged except: Mgr / FindMgr -> the variable Manager (set by the manager before its first Wake), the pose
also counts AltUI's CPoseHeld, the lids turn about his bone-space axes as constants (LID_AXES, the values his lid_axes() gave; no
LidFlip), the ABP is AltUI's ABP_BodyScale, his four gaze angles are the body's (the manager's BodyGaze*Deg, plan Task 9). The
chip's page, SaveGame, debug window, Blueprint Loader row and FindMgr are gone.
AltUI's settings: the manager keeps GazeOn and GazeValues (saved with its settings); Load Values copies them in (GazeOn -> his On, a
missing key -> lookat.DEFAULTS, AltCams -> his Panel / FreeCam / RagCam: lookat.MERGED); the Reactions page reads and writes them
through BPI_AltUIMod on this actor (Get AltUI Value / On AltUI Changed / Get AltUI Greyed).
Other mods (plan Task 7, MOD_UI.md "Making Jodi look at a point"): SetExternalTarget / ClearExternalTarget - one owner at a time;
its target replaces the camera in Geometry only (DW), ReadSit gives the situation no camera, ExtIn / ExtOut set the model's P for the
tick (situation switches on; smile, tilt, glances, saccades off; FollowStrength x Weight) and give the player's values back.
Spec: internal design notes; his rules: internal design notes"""
import os, sys; sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
from bpdsl import *
import lookat
import lookat_model as LM
import bodyscale_groups as bg
import modui as mu

LOOKAT = M + "/BP_AltUILookAt"; LOOKAT_CLASS = LOOKAT + ".BP_AltUILookAt_C"
ABP = bg.ABP_PATH                                   # AltUI's ABP_BodyScale (the 7 look-at nodes: lookat.abp_nodes)
AB_PIN = "AsABP Body Scale"
MGR = M + "/BP_AltUIManager"; MGR_CLASS = MGR + ".BP_AltUIManager_C"
E_CMC = "/Script/Engine.CharacterMovementComponent"; E_NAV = "/Script/Engine.NavMovementComponent"; E_ACOMP = "/Script/Engine.ActorComponent"; E_PCM = "/Script/Engine.PlayerCameraManager"; E_PC_ = "/Script/Engine.PlayerController"
VEC = "struct:/Script/CoreUObject.Vector"; ROT = lookat.ROT
# zero rotators: variables keep the type default (no text); pins get a MakeRotator node (his rule A3 / R-struct)
V0 = "(X=0.0,Y=0.0,Z=0.0)"
MESH_T = "object:" + E_SKELMESHCOMP
OBJ_T = "object:/Script/CoreUObject.Object"

CLOSEUP_NAME = "Camera_Closeup"             # the game's close-up camera class (Longer Grabs' camera): class name test
MOVING_SPEED = 10.0                         # cm/s: faster = "Moving"
DT_MAX = 0.25
EYE_MORPHS = ("Face_Eye2Right", "Face_Eye2Left", "Face_Eye2Up", "Face_Eye2Down")
SMILE = "Face_Smile"                          # v0.2 notice reaction: the game's smile morph (AltUI's FaceValues key)
RESTORED = EYE_MORPHS + (SMILE,)              # given back from FaceValues when she lets go
E_LSA = "/Script/LevelSequence.LevelSequenceActor"; E_MSP = "/Script/MovieScene.MovieSceneSequencePlayer"   # cutscenes (Foot IK's check)
FROZEN = 0.01                                 # global time dilation below this = AltUI's time stop (slow motion is above)
ABP_ROTS = lookat.ABP_ROTS
SCOOT_NAME = "BP_CS_Scooter"                  # Jodi's Scoot: she is attached to it while riding (class name test)
AXIS_EASE = 12.0                              # 1/s: the pose's reference axes are eased (his A8 safety net)
# The lid turn axes in each eye bone's own space, as his chip used them (his lid_axes(): AltUI's parent-space lid axis turned into
# the bone frame by the eye's reference rotation, rounded to 4 places) - the nodes turn in bone space ("space": "bone")
LID_AXES = {"Eye_L": (0.0004, -0.0003, -1.0), "Eye_R": (0.0004, 0.0004, 1.0)}

# "look at this point" (plan Task 7): while another mod's target holds, ExtIn sets these values for the tick (ReadSit's situation and
# Look_step read them as P) and ExtOut gives the player's back - the camera situations do not apply, the per-camera reactions are off
EXT_ON = ("Play", "Moving", "Panel", "FreeCam", "Photo", "RagCam", "Poses", "Closeup", "Scoot", "Flying")
EXT_OFF = ("NoticeSmile", "Tilt", "Glances", "Saccades")
EXT_KEEP = EXT_ON + EXT_OFF + ("FollowStrength",)
EXT_SOON = 1000.0                             # SitAcc after the target came or went: ReadSit runs in this tick

EXTRA = {"RealTime": False}                   # his review F2 toggle: real speed under AltUI's Freeze / slow motion; Off (Ben v0.2)
# the gaze morphs' angles come from Jodi's body (plan Task 9): the manager's BodyGaze*Deg (Apply Body: the body's Body_Scale row, the
# game body's lookat.GAZE_DEFAULT_DEG when it has none) - his four values are no actor variables here; ReadSit and Push read the manager's
BODY_GAZE = {"GazeLeftDeg": "BodyGazeLeftDeg", "GazeRightDeg": "BodyGazeRightDeg", "GazeUpDeg": "BodyGazeUpDeg", "GazeDownDeg": "BodyGazeDownDeg"}
VALUES = {k: v for k, v in LM.DEFAULTS.items() if k not in BODY_GAZE}; VALUES.update(EXTRA)
BOOLS = [k for k, v in VALUES.items() if isinstance(v, bool)]


def value_vars():
    d = {k: lookat.DEFAULTS.get(k, v) for k, v in VALUES.items()}    # AltUI's defaults, not the model's; a stray spawn stays off
    d["On"] = False
    return [var(k, "bool", default="true" if v else "false") if k in BOOLS else var(k, "float", default=repr(float(v)))
            for k, v in d.items()]


# ---------------------------------------------------------------- graph helpers
def R(i): return "@%s.ReturnValue" % i


class M:   # noqa: F811 - BenenG47's maths helper; it shadows bpdsl's path prefix M from here on (the paths above are built)
    """m(id, fn, **pins) -> its ReturnValue (KismetMathLibrary, pure)."""
    def __init__(self, g): self.g = g
    def __call__(self, id, fn_, **inp): self.g.call(id, K_MATH, fn_, inp=inp); return R(id)
    def add(self, id, a, b): return self(id, "Add_FloatFloat", A=a, B=b)
    def sub(self, id, a, b): return self(id, "Subtract_FloatFloat", A=a, B=b)
    def mul(self, id, a, b): return self(id, "Multiply_FloatFloat", A=a, B=b)
    def div(self, id, a, b): return self(id, "Divide_FloatFloat", A=a, B=b)
    def vec(self, id, x, y, z): return self(id, "MakeVector", X=x, Y=y, Z=z)
    def vsub(self, id, a, b): return self(id, "Subtract_VectorVector", A=a, B=b)
    def vadd(self, id, a, b): return self(id, "Add_VectorVector", A=a, B=b)
    def vmul(self, id, a, k): return self(id, "Multiply_VectorFloat", A=a, B=k)
    def dot(self, id, a, b): return self(id, "Dot_VectorVector", A=a, B=b)
    def cross(self, id, a, b): return self(id, "Cross_VectorVector", A=a, B=b)
    def norm(self, id, a): return self(id, "Normal", A=a, Tolerance="0.0001")
    def AND(self, id, a, b): return self(id, "BooleanAND", A=a, B=b)
    def OR(self, id, a, b): return self(id, "BooleanOR", A=a, B=b)
    def NOT(self, id, a): return self(id, "Not_PreBool", A=a)
    def gt(self, id, a, b): return self(id, "Greater_FloatFloat", A=a, B=b)
    def lt(self, id, a, b): return self(id, "Less_FloatFloat", A=a, B=b)
    def sel(self, id, a, b, pick): return self(id, "SelectFloat", A=a, B=b, bPickA=pick)
    def rot(self, id, axis, ang): return self(id, "RotatorFromAxisAndAngle", Axis=axis, Angle=ang)
    def comp(self, id, a, b): return self(id, "ComposeRotators", A=a, B=b)


def gv(g, id, v, cls=None, obj=None):
    g.get(id, v, cls=cls)
    if obj: g.link(obj[1:], id + ".self")
    return "@%s.%s" % (id, v)


def body_gaze(g, id, key, mg):
    """The manager's measured angle for his key `key` (GazeLeftDeg ...): BODY_GAZE[key] on `mg` (callers run only with a valid manager)."""
    return gv(g, id, BODY_GAZE[key], MGR, mg)


def vlit(v): return "(X=%r,Y=%r,Z=%r)" % tuple(float(x) for x in v)


def aiming(g, p, pawn):
    """Jodi's own "is aimming" (the game's spelling; Jodi's Sky's sneezes use it) - a bool pin; false when the pawn is not Jodi."""
    g.cast(p + "cj", P_JODI, pawn); g.call(p + "im", P_JODI, "is aimming", inp={"self": "@%scj.AsJodi" % p}); return "@%sim.yes" % p


# ---------------------------------------------------------------- functions
def f_read_sit():
    """The situation -> In_* -> Look_situation. Run at CheckRate. Without a valid Manager LookTick never gets here."""
    g = G(); m = M(g)
    PAWN = gv(g, "gpw", "LcPawn"); MG = gv(g, "gmg", "Manager")
    sets = []
    def s(id, var_, val): g.set(id, var_, inp={var_: val}); sets.append(id)
    # defaults (not Jodi)
    for id, v, val in (("d0", "In_photo", "false"), ("d1", "In_panel", "false"), ("d2", "In_cam_mode", "0.0"), ("d3", "In_hidden", "false"),
                       ("d4", "In_face_y", "0.0"), ("d5", "In_face_p", "0.0"), ("d6", "PoseMgr", "false"), ("d7", "PoseAct", "false"),
                       ("d8", "In_dead", "false"), ("d9", "In_smile0", "0.0"), ("d10", "In_aiming", "false")):
        g.set(id, v, inp={v: val})
    # photo mode: the game's (TKA_GameState) - AltUI's CamMode 2 is added in Look_situation
    g.call("gs", K_GS, "GetGameState"); g.cast("cgs", P_GS2, R("gs"), pure=False)
    g.call("ipm", P_GS2, "Is In Photo Mode", inp={"self": "@cgs.AsTKA Game State"}); g.set("sph", "In_photo", inp={"In_photo": "@ipm.yes"})
    # AltUI's manager
    g.call("ivm", K_SYS, "IsValid", inp={"Object": MG}); g.branch("bmg", R("ivm"))
    g.set("mp", "In_panel", inp={"In_panel": gv(g, "gpo", "PanelOpen", MGR, MG)})
    g.set("mc", "In_cam_mode", inp={"In_cam_mode": m("cmf", "Conv_IntToFloat", InInt=gv(g, "gcm", "CamMode", MGR, MG))})
    # AltUI's recorder running (cposes.py, CPRecOn): counts as hidden - the look ends at once, else the recording would carry the turn
    # and playback (During poses) would add it again (spec 2026-12-11 Teil 3)
    g.set("mh", "In_hidden", inp={"In_hidden": m.OR("hrec", gv(g, "gjh", "JodiHidden", MGR, MG), gv(g, "grec", "CPRecOn", MGR, MG))})
    # flying = AltUI's Fly, and after it until she stands again: Fly off high up = she falls, still in the flight's landing (a jump without Fly is not it)
    g.call("flf", E_NAV, "IsFalling", inp={"self": gv(g, "gcm3", "CharacterMovement", E_CHARACTER, PAWN)})
    g.set("mfl", "In_flying", inp={"In_flying": m.OR("flo", gv(g, "gfl", "FlyOn", MGR, MG), m.AND("fla", gv(g, "gifl", "In_flying"), R("flf")))})
    # a pose of AltUI: its idle pose or a custom pose (CPoseHeld: set and cleared together with the manager's CPose name)
    g.set("mpo", "PoseMgr", inp={"PoseMgr": m.OR("pmo", gv(g, "gip", "IdlePoseOn", MGR, MG), gv(g, "gcph", "CPoseHeld", MGR, MG))})
    fv = gv(g, "gfv", "FaceValues", MGR, MG); mv = {}
    for i, n in enumerate(RESTORED):
        g.call("mf%d" % i, K_MAP, "Map_Find", inp={"TargetMap": fv, "Key": g.lit_name("mk%d" % i, n)}); mv[n] = "@mf%d.Value" % i   # typed key: a literal on the wildcard pin is dropped (test_wildcard_literals)
    # the Face tab's morph values -> degrees with the body's measured angles (the manager's), the same ones Push uses the other way (his A7 / R12)
    g.set("mfy", "In_face_y", inp={"In_face_y": m.sub("fy", m.mul("fyr", mv["Face_Eye2Right"], body_gaze(g, "ggr", "GazeRightDeg", MG)),
                                                      m.mul("fyl", mv["Face_Eye2Left"], body_gaze(g, "ggl", "GazeLeftDeg", MG)))})
    g.set("mfp", "In_face_p", inp={"In_face_p": m.sub("fp", m.mul("fgpu", mv["Face_Eye2Up"], body_gaze(g, "ggu", "GazeUpDeg", MG)),
                                                      m.mul("fgpd", mv["Face_Eye2Down"], body_gaze(g, "ggd", "GazeDownDeg", MG)))})
    g.set("msm", "In_smile0", inp={"In_smile0": mv[SMILE]})
    # Jodi: a game / pose-mod montage (Action Animation Name Current), dead, aiming
    g.cast("cj", P_JODI, PAWN, pure=False)
    g.set("jpa", "PoseAct", inp={"PoseAct": m("anc", "NotEqual_NameName", A=gv(g, "gac", "Action Animation Name Current", P_JODI, "@cj.AsJodi"), B="None")})
    g.set("jdd", "In_dead", inp={"In_dead": m("hdd", "LessEqual_FloatFloat", A=gv(g, "ghp", "Health", P_CB, "@cj.AsJodi"), B="0.0")})
    g.set("jam", "In_aiming", inp={"In_aiming": aiming(g, "a", PAWN)})
    # the rest
    s("spo", "In_pose", m.OR("pos", gv(g, "gpa", "PoseAct"), gv(g, "gpm", "PoseMgr")))
    g.call("pc", K_GS, "GetPlayerController", inp={"PlayerIndex": "0"})
    g.call("vt", E_PC_, "GetViewTarget", inp={"self": R("pc")})
    g.call("oc", K_GS, "GetObjectClass", inp={"Object": R("vt")}); g.call("cn", K_SYS, "GetClassDisplayName", inp={"Class": R("oc")})
    g.call("ics", K_STR, "Contains", inp={"SearchIn": R("cn"), "Substring": CLOSEUP_NAME, "bUseCase": "false", "bSearchFromEnd": "false"})
    s("scl", "In_closeup", R("ics"))
    notme = m("nme", "NotEqual_ObjectObject", A=R("vt"), B=PAWN)
    quiet = m.AND("qt0", m.NOT("ncl", gv(g, "gcl", "In_closeup")), m.lt("cm0", gv(g, "gcm2", "In_cam_mode"), "0.5"))
    quiet = m.AND("qt1", quiet, m.NOT("nph", m.OR("pp", gv(g, "gph", "In_photo"), gv(g, "gpn", "In_panel"))))
    g.n("sqp", "call_self", function="SeqPlaying"); sets.append("sqp")          # a playing level sequence, camera cut or not
    # riding = she is attached to her scooter; its own camera (the view target then) is no cutscene
    g.call("rap", E_ACTOR, "GetAttachParentActor", inp={"self": PAWN}); g.call("roc", K_GS, "GetObjectClass", inp={"Object": R("rap")})
    g.call("rcn", K_SYS, "GetClassDisplayName", inp={"Class": R("roc")})
    g.call("ris", K_STR, "Contains", inp={"SearchIn": R("rcn"), "Substring": SCOOT_NAME, "bUseCase": "false", "bSearchFromEnd": "false"})
    s("srd", "In_riding", R("ris"))
    notride = m.NOT("nrd", m.AND("rd2", gv(g, "grid", "In_riding"), m("rvt", "EqualEqual_ObjectObject", A=R("vt"), B=R("rap"))))
    s("scu", "In_cutscene", m.OR("cut1", m.AND("cut", m.AND("cut2", notme, notride), quiet), "@sqp.yes"))
    g.call("vel", E_ACTOR, "GetVelocity", inp={"self": PAWN})
    s("smv", "In_moving", m.gt("mov", m("vs", "VSize", A=R("vel")), repr(MOVING_SPEED)))
    MESH = gv(g, "gms", "LcMesh")
    g.call("pcm", K_GS, "GetPlayerCameraManager", inp={"PlayerIndex": "0"}); g.call("cl", E_PCM, "GetCameraLocation", inp={"self": R("pcm")})
    g.call("hl", E_SCENECOMP, "GetSocketLocation", inp={"self": MESH, "InSocketName": "head"})
    s("sfp", "In_first_person", m.lt("fp1", m("fpd", "VSize", A=m.vsub("fpv", R("cl"), R("hl"))), gv(g, "gfd", "FirstPersonDist")))
    # look target (spec 2026-12-12): with another mod's target the camera situations do not apply - no photo / panel / free cam / close-up
    # for Look_situation (its HeadFrom choice = play); first person above and the cutscene check keep the real camera
    g.branch("bxt", gv(g, "gxo", "ExtOn"))
    for id, v, val in (("xph", "In_photo", "false"), ("xpn", "In_panel", "false"), ("xcm", "In_cam_mode", "0.0"), ("xcl", "In_closeup", "false")):
        g.set(id, v, inp={v: val})
    g.chain("bxt", "xph", "xpn", "xcm", "xcl", "sit"); g.chain("bxt:else", "sit")
    sets.append("bxt")
    g.n("sit", "call_self", function="Look_situation")
    g.chain("entry", "d0", "d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "d9", "d10", "cgs", "ipm", "sph", "bmg")
    g.chain("cgs:CastFailed", "bmg")
    g.chain("bmg", "mp", "mc", "mh", "mfl", "mpo", "mfy", "mfp", "msm", "cj"); g.chain("bmg:else", "cj")
    g.chain("cj", "jpa", "jdd", "jam", *sets); g.chain("cj:CastFailed", sets[0])
    return fn("ReadSit", graph=g)


def f_geometry():
    """Every tick: the camera and her head in component space -> In_cam_* / In_ph_* (head reference frame), In_eye_* (from the head as
    it is), In_dist. Vectors are cached in variables so each later node reads a value, not the whole chain again."""
    g = G(); m = M(g)
    MESH = gv(g, "gms", "LcMesh")
    g.call("ctw", E_SCENECOMP, "K2_GetComponentToWorld", inp={"self": MESH}); CTW = R("ctw")
    g.call("ht", E_SCENECOMP, "GetSocketTransform", inp={"self": MESH, "InSocketName": "head", "TransformSpace": "RTS_Component"})
    seq = []
    def s(id, var_, val): g.set(id, var_, inp={var_: val}); seq.append(id)
    for v, d in (("HF", (0, 1, 0)), ("HU", (1, 0, 0)), ("HZ", (0, 0, 1))):      # head bone: +Y forward, +X up, +Z her right
        s("s" + v, v, m("td" + v, "TransformDirection", T=R("ht"), Direction=vlit(d)))
    tot = gv(g, "gtr", "TotalRot")
    # the animation's head = the shown one without our turn. With the pose as reference its axes are eased (his A8) - a frame the
    # mesh skipped can then not feed back into the turn; straight = her body is the reference, or she is not looking yet
    raw = m.OR("raw", m.lt("rwp", gv(g, "grp0", "S_ref_pose"), "0.5"), m.lt("rwm", gv(g, "gmo0", "S_mode"), "0.5"))
    ez = m.sel("ez", "1.0", m("ezm", "FMin", A=m.mul("ezd", gv(g, "gdt0", "In_dt"), repr(AXIS_EASE)), B="1.0"), raw)
    for v, h, u in (("AF", "HF", "uf"), ("AU", "HU", "uu")):
        un = m(u, "LessLess_VectorRotator", A=gv(g, "g" + h.lower(), h), B=tot)
        s("s" + v, v, m.norm("n" + v, m("l" + v, "VLerp", A=gv(g, "go" + v, v), B=un, Alpha=ez)))
    g.call("pcm", K_GS, "GetPlayerCameraManager", inp={"PlayerIndex": "0"}); g.call("cl", E_PCM, "GetCameraLocation", inp={"self": R("pcm")})
    g.call("el", E_SCENECOMP, "GetSocketLocation", inp={"self": MESH, "InSocketName": "Eye_L"})
    g.call("er", E_SCENECOMP, "GetSocketLocation", inp={"self": MESH, "InSocketName": "Eye_R"})
    # look target (spec 2026-12-12): another mod's target replaces the camera here and only here (README section 5) - DW = target - eye
    # middle; ExtPoint is found on its own exec path in front (ext_point) so no node reads a missing actor
    XON = gv(g, "gxon", "ExtOn")
    s("sDW", "DW", m.vsub("dw", m("xsel", "SelectVector", A=gv(g, "gxpt", "ExtPoint"), B=R("cl"), bPickA=XON),
                          m.vmul("mid", m.vadd("es", R("el"), R("er")), "0.5")))
    DW = gv(g, "gdw", "DW")
    # look target (spec 2026-12-12): no distance limit for it - In_dist = MinDist passes cone_in's MinDist..MaxDist test
    s("sdi", "In_dist", m.sel("xdi", gv(g, "gxmd", "MinDist"), m("vs", "VSize", A=DW), gv(g, "gxon2", "ExtOn")))
    s("sD", "D", m.norm("dn", m("itd", "InverseTransformDirection", T=CTW, Direction=DW)))
    bf = vlit((0, 1, 0)); bu = vlit((0, 0, 1))      # her body = the MESH's facing (+Y fwd, +Z up in component space); AltUI turns the mesh
    rp = m.gt("rp", gv(g, "grp", "S_ref_pose"), "0.5")
    s("sRF", "RefF", m("sf", "SelectVector", A=gv(g, "gaf", "AF"), B=bf, bPickA=rp))
    s("sRU0", "RefU", m("su", "SelectVector", A=gv(g, "gau", "AU"), B=bu, bPickA=rp))
    F = gv(g, "grf", "RefF")
    s("sRR", "RefR", m.norm("rr", m.cross("rc", gv(g, "gru", "RefU"), F)))                 # Cross(up, fwd) = her right
    s("sRU", "RefU", m.cross("ru", F, gv(g, "grr", "RefR")))
    def angles(p, v):
        x = m.dot(p + "x", v, gv(g, p + "gf", "RefF")); y = m.dot(p + "y", v, gv(g, p + "gr", "RefR")); z = m.dot(p + "z", v, gv(g, p + "gu", "RefU"))
        return m(p + "yaw", "DegAtan2", Y=y, X=x), m(p + "pit", "DegAtan2", Y=z, X=m(p + "h", "Sqrt", A=m.add(p + "hs", m.mul(p + "xx", x, x), m.mul(p + "yy", y, y))))
    D = gv(g, "gd", "D")
    cy, cp = angles("c", D); s("scy", "In_cam_y", cy); s("scp", "In_cam_p", cp)
    py, pp = angles("p", gv(g, "gaf2", "AF")); s("spy", "In_ph_y", py); s("spp", "In_ph_p", pp)
    # the cone's centre = the pose's head with a pose reference, her body (0, 0) otherwise (his review F1)
    rp2 = m.gt("rp2", gv(g, "grp2", "S_ref_pose"), "0.5")
    s("scny", "In_cone_y", m.sel("cny", gv(g, "gpy2", "In_ph_y"), "0.0", rp2)); s("scnp", "In_cone_p", m.sel("cnp", gv(g, "gpp2", "In_ph_p"), "0.0", rp2))
    # look target (spec 2026-12-12): no cone for it - the cone's centre = the target's direction, so cone_in always finds it inside
    xon3 = gv(g, "gxon3", "ExtOn")
    s("sxcy", "In_cone_y", m.sel("xcy", gv(g, "gxcy", "In_cam_y"), gv(g, "gxcy0", "In_cone_y"), xon3))
    s("sxcp", "In_cone_p", m.sel("xcp", gv(g, "gxcp", "In_cam_p"), gv(g, "gxcp0", "In_cone_p"), xon3))
    ly = m.dot("ly", D, gv(g, "ghf2", "HF")); lx = m.dot("lx", D, gv(g, "ghu2", "HU")); lz = m.dot("lz", D, gv(g, "ghz2", "HZ"))
    s("sey", "In_eye_y", m("eyy", "DegAtan2", Y=lz, X=ly))
    s("sep", "In_eye_p", m("eyp", "DegAtan2", Y=lx, X=m("eh", "Sqrt", A=m.add("ehs", m.mul("lyy", ly, ly), m.mul("lzz", lz, lz)))))
    ext_point(g, seq[0])
    g.chain(*seq)
    return fn("Geometry", graph=g)


def ext_point(g, nxt):
    """Geometry's front part: ExtPoint = the target actor's socket (on its root skeletal mesh, else its first skeletal mesh component),
    the actor's location without a socket or mesh, ExtLocation without a valid actor. Runs only while ExtOn; every path goes on
    to nxt."""
    m = M(g); A = gv(g, "gxa", "ExtActor"); SO = gv(g, "gxs", "ExtSocket")
    g.branch("bxon", gv(g, "gxon0", "ExtOn"))
    g.call("ivxa", K_SYS, "IsValid", inp={"Object": A}); g.branch("bxa", R("ivxa"))
    g.branch("bxs", m("xhs", "NotEqual_NameName", A=SO, B="None"))
    g.call("xrt", E_ACTOR, "K2_GetRootComponent", inp={"self": A}); g.cast("xcr", E_SKELMESHCOMP, R("xrt"), pure=False)
    g.call("xsr", E_SCENECOMP, "GetSocketLocation", inp={"self": "@xcr.AsSkeletal Mesh Component", "InSocketName": SO})
    g.call("xgc", E_ACTOR, "GetComponentByClass", inp={"self": A, "ComponentClass": E_SKELMESHCOMP})
    g.cast("xcc", E_SKELMESHCOMP, R("xgc"), pure=False)
    g.call("xsc", E_SCENECOMP, "GetSocketLocation", inp={"self": "@xcc.AsSkeletal Mesh Component", "InSocketName": SO})
    g.call("xal", E_ACTOR, "K2_GetActorLocation", inp={"self": A})
    g.set("xp_r", "ExtPoint", inp={"ExtPoint": R("xsr")}); g.set("xp_c", "ExtPoint", inp={"ExtPoint": R("xsc")})
    g.set("xp_a", "ExtPoint", inp={"ExtPoint": R("xal")}); g.set("xp_l", "ExtPoint", inp={"ExtPoint": gv(g, "gxl", "ExtLocation")})
    g.chain("entry", "bxon", "bxa", "bxs", "xcr", "xp_r", nxt); g.chain("xcr:CastFailed", "xcc", "xp_c", nxt)
    g.chain("xcc:CastFailed", "xp_a"); g.chain("bxs:else", "xp_a", nxt); g.chain("bxa:else", "xp_l", nxt); g.chain("bxon:else", nxt)


def f_set_external_target():
    """For other mods: "look at this point" instead of the camera. Owner = the caller's object (one owner at a time; the same owner
    may call again to change the target); Target = an actor to follow (Socket on its skeletal mesh, None = the actor's location),
    else Location (world); Weight 0..1 scales FollowStrength. ok = false and nothing changes when Owner is not valid or another
    valid owner holds the target. The target ends with ClearExternalTarget or when Owner is gone."""
    g = G(); m = M(g); g.self_("me")
    g.get("go", "ExtOwner"); g.call("ivc", K_SYS, "IsValid", inp={"Object": "@go.ExtOwner"})
    other = m.AND("oth", R("ivc"), m("ne", "NotEqual_ObjectObject", A="@go.ExtOwner", B="@entry.Owner"))
    g.call("ivn", K_SYS, "IsValid", inp={"Object": "@entry.Owner"})
    ok = m.AND("ok", R("ivn"), m.NOT("nob", other))
    g.branch("bok", ok)
    g.set("sO", "ExtOwner", inp={"ExtOwner": "@entry.Owner"}); g.set("sL", "ExtLocation", inp={"ExtLocation": "@entry.Location"})
    g.set("sA", "ExtActor", inp={"ExtActor": "@entry.Target"}); g.set("sS", "ExtSocket", inp={"ExtSocket": "@entry.Socket"})
    g.set("sW", "ExtWeight", inp={"ExtWeight": m("cw", "FClamp", Value="@entry.Weight", Min="0.0", Max="1.0")})
    g.call("te", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": "true"})
    g.link(ok[1:], "return.ok")   # read again at the return: after the sets the owner is Owner -> still true; refused -> false
    g.chain("entry", "bok", "sO", "sL", "sA", "sS", "sW", "te", "return"); g.chain("bok:else", "return")
    return fn("SetExternalTarget", [param("Owner", OBJ_T), param("Location", VEC), param("Target", "object:" + E_ACTOR),
                                    param("Socket", "name"), param("Weight", "float")], [param("ok", "bool")], graph=g)


def f_clear_external_target():
    """Ends Owner's target: back to the camera (the look fades over FadeTime when the camera is not in view). ok = false and
    nothing changes when another valid owner holds the target."""
    g = G(); m = M(g); g.self_("me")
    g.get("go", "ExtOwner"); g.call("ivc", K_SYS, "IsValid", inp={"Object": "@go.ExtOwner"})
    mine = m.OR("mine", m("eq", "EqualEqual_ObjectObject", A="@go.ExtOwner", B="@entry.Owner"), m.NOT("gone", R("ivc")))
    g.branch("bmy", mine)
    g.set("sO", "ExtOwner", inp={"ExtOwner": "None"}); g.set("sA", "ExtActor", inp={"ExtActor": "None"})
    g.set("sS", "ExtSocket", inp={"ExtSocket": "None"}); g.set("sL", "ExtLocation", inp={"ExtLocation": V0})
    g.set("sW", "ExtWeight", inp={"ExtWeight": "0.0"})
    g.call("te", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": "true"})
    g.link(mine[1:], "return.ok")   # after the sets nobody holds it -> true; another owner's -> false
    g.chain("entry", "bmy", "sO", "sA", "sS", "sL", "sW", "te", "return"); g.chain("bmy:else", "return")
    return fn("ClearExternalTarget", [param("Owner", OBJ_T)], [param("ok", "bool")], graph=g)


def f_ext_in():
    """Each tick before the situation and the model: ExtOn = the target's owner is valid (gone = as ClearExternalTarget); a change
    makes ReadSit run now; with a target the player's EXT_KEEP values are kept and EXT_ON on, EXT_OFF off, FollowStrength x
    ExtWeight - the model's inputs P, the model itself unchanged. ExtOut gives them back after Look_step."""
    g = G(); m = M(g)
    g.call("iv", K_SYS, "IsValid", inp={"Object": gv(g, "go", "ExtOwner")}); g.set("son", "ExtOn", inp={"ExtOn": R("iv")})
    g.branch("bch", m("ch", "NotEqual_BoolBool", A=gv(g, "gon", "ExtOn"), B=gv(g, "gsn", "ExtSeen")))
    g.set("sac", "SitAcc", inp={"SitAcc": repr(EXT_SOON)}); g.set("ssn", "ExtSeen", inp={"ExtSeen": gv(g, "gon2", "ExtOn")})
    g.branch("bon", gv(g, "gon3", "ExtOn"))
    seq = []
    for i, k in enumerate(EXT_KEEP):
        g.set("k%d" % i, "Keep_" + k, inp={"Keep_" + k: gv(g, "gk%d" % i, k)}); seq.append("k%d" % i)
    for i, k in enumerate(EXT_ON + EXT_OFF):
        g.set("o%d" % i, k, inp={k: "true" if k in EXT_ON else "false"}); seq.append("o%d" % i)
    g.set("ofs", "FollowStrength", inp={"FollowStrength": m.mul("fsw", gv(g, "gkfs", "Keep_FollowStrength"), gv(g, "gxw", "ExtWeight"))})
    seq.append("ofs")
    g.chain("entry", "son", "bch", "sac", "ssn", "bon", *seq); g.chain("bch:else", "bon")
    return fn("ExtIn", graph=g)


def f_ext_out():
    """After Look_step: the player's values back (ExtIn kept them)."""
    g = G(); g.branch("bon", gv(g, "gon", "ExtOn")); seq = []
    for i, k in enumerate(EXT_KEEP):
        g.set("r%d" % i, k, inp={k: gv(g, "gk%d" % i, "Keep_" + k)}); seq.append("r%d" % i)
    g.chain("entry", "bon", *seq)
    return fn("ExtOut", graph=g)


def f_seq_playing():
    """yes = a level sequence (the game's cutscenes) is playing - Foot IK's check, at CheckRate (a class-hashed actor lookup)."""
    g = G(); g.set("s0", "SeqOn", inp={"SeqOn": "false"})
    g.call("ga", K_GS, "GetAllActorsOfClass", inp={"ActorClass": E_LSA}); g.set("cp", "SeqLoop", inp={"SeqLoop": "@ga.OutActors"})
    g.get("gl", "SeqLoop"); g.foreach("fe", "@gl.SeqLoop")
    g.cast("cs", E_LSA, "@fe.Array Element"); g.call("sp", E_LSA, "GetSequencePlayer", inp={"self": "@cs.AsLevelSequenceActor"})
    g.call("ip", E_MSP, "IsPlaying", inp={"self": R("sp")}); g.branch("bp", R("ip")); g.set("s1", "SeqOn", inp={"SeqOn": "true"})
    g.get("go", "SeqOn"); g.link("go.SeqOn", "return.yes")
    g.chain("entry", "s0", "ga", "cp", "fe"); g.chain("fe:LoopBody", "bp", "s1"); g.chain("fe:Completed", "return")   # his R13: LoopBody explicit
    return fn("SeqPlaying", outputs=[param("yes", "bool")], graph=g)


def f_write_morph():
    """Written only when the mesh's value differs (AltUI's Apply Face wipes the morphs on its events; the next frame rewrites)."""
    g = G(); m = M(g); MESH = gv(g, "gms", "LcMesh")
    g.call("cur", E_SKELMESHCOMP, "GetMorphTarget", inp={"self": MESH, "MorphTargetName": "@entry.morph"})
    g.branch("b", m.gt("ch", m("ab", "Abs", A=m.sub("d", R("cur"), "@entry.value")), "0.001"))
    g.call("set", E_SKELMESHCOMP, "SetMorphTarget", inp={"self": MESH, "MorphTargetName": "@entry.morph", "Value": "@entry.value",
                                                    "bRemoveZeroWeight": "false"})
    g.chain("entry", "b", "set")
    return fn("WriteMorph", [param("morph", "name"), param("value", "float")], graph=g)


def f_restore_morphs():
    """The Face tab gaze back (FaceValues: key -> its value; missing or no manager -> 0 and back to the animation)."""
    g = G(); MESH = gv(g, "gms", "LcMesh"); MG = gv(g, "gmg", "Manager")
    g.call("ivs", K_SYS, "IsValid", inp={"Object": MESH}); g.branch("bms", R("ivs"))
    g.call("ivm", K_SYS, "IsValid", inp={"Object": MG}); g.branch("bmg", R("ivm"))
    fv = gv(g, "gfv", "FaceValues", MGR, MG)
    have, none = [], []
    for i, n in enumerate(RESTORED):
        g.call("mf%d" % i, K_MAP, "Map_Find", inp={"TargetMap": fv, "Key": g.lit_name("mk%d" % i, n)}); g.branch("bf%d" % i, "@mf%d.ReturnValue" % i)   # typed key (see ReadSit)
        g.call("sv%d" % i, E_SKELMESHCOMP, "SetMorphTarget", inp={"self": MESH, "MorphTargetName": n, "Value": "@mf%d.Value" % i, "bRemoveZeroWeight": "false"})
        g.call("sz%d" % i, E_SKELMESHCOMP, "SetMorphTarget", inp={"self": MESH, "MorphTargetName": n, "Value": "0.0", "bRemoveZeroWeight": "true"})
        g.call("sn%d" % i, E_SKELMESHCOMP, "SetMorphTarget", inp={"self": MESH, "MorphTargetName": n, "Value": "0.0", "bRemoveZeroWeight": "true"})
        have.append(i); none.append("sn%d" % i)
    g.chain("entry", "bms", "bmg", "bf0")
    for i in have:
        nxt = "bf%d" % (i + 1) if i + 1 < len(RESTORED) else None
        g.chain("bf%d" % i, "sv%d" % i, *([nxt] if nxt else [])); g.chain("bf%d:else" % i, "sz%d" % i, *([nxt] if nxt else []))
    g.chain("bmg:else", *none)
    return fn("RestoreMorphs", graph=g)


def f_push():
    """While looking: the head turn over spine_03 / neck_01 / head (component space: pitch about the reference's right, then yaw about
    its up), the upper arms, the lids (bone space, LID_AXES), alphas 1, the gaze morphs + smile; TotalRot = what the head got."""
    g = G(); m = M(g); AB = gv(g, "gab", "LcABP"); MG = gv(g, "gmg", "Manager")   # LookTick runs Push only with a valid manager
    fs = m.div("fs", gv(g, "gss", "SpineShare"), "100.0")
    fnk = m.mul("fn", m.sub("fn0", "1.0", fs), m.div("fn1", gv(g, "gns", "NeckShare"), "100.0"))
    fh = m.sub("fh", m.sub("fh0", "1.0", fs), fnk)
    r_, u_ = gv(g, "grr", "RefR"), gv(g, "gru", "RefU"); hy, hp = gv(g, "ghy", "S_o_hy"), gv(g, "ghp", "S_o_hp")
    seq = []
    def s(id, var_, val): g.set(id, var_, inp={var_: val}); seq.append(id)
    for v, f in (("RotS", fs), ("RotN", fnk), ("RotH", fh)):
        turn = m.comp("c" + v, m.rot("p" + v, r_, m.mul("pa" + v, m.mul("pn" + v, hp, "-1.0"), f)), m.rot("y" + v, u_, m.mul("ya" + v, hy, f)))
        if v == "RotH":     # head tilt: a roll about the head's forward (as measured this frame), on the head bone only
            turn = m.comp("cTl", turn, m.rot("tl", gv(g, "ghf", "HF"), gv(g, "gtl", "S_o_tilt")))
        s("s" + v, v, turn)
    # the upper arms give back the part of the chest's turn they do not follow: first the turn undone, then its share (his A9)
    fa = m.mul("fa", fs, m.div("fa1", gv(g, "gaw", "ArmFollow"), "100.0"))
    part = m.comp("cRotA", m.rot("pRotA", r_, m.mul("paA", m.mul("pnA", hp, "-1.0"), fa)), m.rot("yRotA", u_, m.mul("yaA", hy, fa)))
    s("sRotA", "RotA", m.comp("caA", m("inA", "NegateRotator", A=gv(g, "grsA", "RotS")), part))
    s("sTR", "TotalRot", m.comp("tr", m.comp("tr0", gv(g, "grs", "RotS"), gv(g, "grn", "RotN")), gv(g, "grh", "RotH")))
    lid = gv(g, "gld", "S_o_lid")
    vals = [("SpineRot", gv(g, "grs2", "RotS")), ("NeckRot", gv(g, "grn2", "RotN")), ("HeadRot", gv(g, "grh2", "RotH")),
            ("ArmRot", gv(g, "gra2", "RotA")),
            ("LidRotL", m.rot("ll", vlit(LID_AXES["Eye_L"]), lid)), ("LidRotR", m.rot("lr", vlit(LID_AXES["Eye_R"]), lid)), ("AHead", "1.0"), ("ALid", "1.0")]
    for v, val in vals:
        g.n("a" + v, "set", var=v, cls=ABP, inp={"self": AB, v: val}); seq.append("a" + v)
    # degrees -> morph weight with the angles measured on the body (his A7): Jodi's body's, from the manager (plan Task 9)
    ey, ep = gv(g, "gey", "S_o_ey"), gv(g, "gep", "S_o_ep")
    mv = {"Face_Eye2Right": m("mr", "FClamp", Value=m.div("sdr", ey, body_gaze(g, "ggr", "GazeRightDeg", MG)), Min="0.0", Max="1.0"),
          "Face_Eye2Left": m("ml", "FClamp", Value=m.div("sdl", m.mul("nsd", ey, "-1.0"), body_gaze(g, "ggl", "GazeLeftDeg", MG)), Min="0.0", Max="1.0"),
          "Face_Eye2Up": m("mu", "FClamp", Value=m.div("udu", ep, body_gaze(g, "ggu", "GazeUpDeg", MG)), Min="0.0", Max="1.0"),
          "Face_Eye2Down": m("md", "FClamp", Value=m.div("udd", m.mul("nud", ep, "-1.0"), body_gaze(g, "ggd", "GazeDownDeg", MG)), Min="0.0", Max="1.0"),
          SMILE: m("msm", "FClamp", Value=m.add("smv", gv(g, "gs0", "In_smile0"), gv(g, "gsm", "S_o_smile")), Min="0.0", Max="1.0")}
    for i, n in enumerate(RESTORED):
        g.n("w%d" % i, "call_self", function="WriteMorph", inp={"morph": n, "value": mv[n]}); seq.append("w%d" % i)
    g.set("swr", "Written", inp={"Written": "true"})
    g.chain("entry", *seq, "swr")
    return fn("Push", graph=g)


def f_release():
    """Letting go: zeros once (alphas 0 = UE skips the nodes), TotalRot 0, the Face tab gaze back."""
    g = G(); m = M(g); AB = gv(g, "gab", "LcABP"); ZR = m("zr", "MakeRotator", Roll="0.0", Pitch="0.0", Yaw="0.0")
    g.call("iv", K_SYS, "IsValid", inp={"Object": AB}); g.branch("bv", R("iv"))
    seq = []
    for v in ABP_ROTS + lookat.ABP_ALPHAS:
        g.n("z" + v, "set", var=v, cls=ABP, inp={"self": AB, v: ZR if v in ABP_ROTS else "0.0"}); seq.append("z" + v)
    g.set("str", "TotalRot", inp={"TotalRot": ZR}); g.n("rm", "call_self", function="RestoreMorphs")
    g.set("swr", "Written", inp={"Written": "false"})
    g.chain("entry", "bv", *seq, "str"); g.chain("bv:else", "str"); g.chain("str", "rm", "swr")
    return fn("Release", graph=g)


def f_reset_model():
    """Another body, no Jodi or no manager: the model back to idle, nothing applied."""
    g = G(); m = M(g); seq = []; ZR = m("zr", "MakeRotator", Roll="0.0", Pitch="0.0", Yaw="0.0")
    for v, val in (("S_mode", "0.0"), ("S_t", "0.0"), ("S_h_y", "0.0"), ("S_h_p", "0.0"), ("S_e_y", "0.0"), ("S_e_p", "0.0"),
                   ("S_g_y", "0.0"), ("S_g_p", "0.0"), ("S_inside", "0.0"), ("S_blink_t", "0.0"), ("S_has_last", "0.0"),
                   ("S_glance_t", "-1.0"), ("S_o_on", "0.0"), ("S_smile_t", "-1.0"), ("S_tilt", "0.0"), ("S_tilt_side", "0.0"),
                   ("S_steady_t", "0.0"), ("S_o_smile", "0.0"), ("S_o_tilt", "0.0"), ("S_side", "0.0"), ("Written", "false"), ("TotalRot", ZR)):
        g.set("s" + v, v, inp={v: val}); seq.append("s" + v)
    g.chain("entry", *seq)
    return fn("ResetModel", graph=g)


def f_look_tick():
    g = G(); m = M(g); g.self_("me")
    # AltUI: no manager (unset or gone) -> let go once, idle, tick off (Wake turns it on again)
    g.call("ivmg", K_SYS, "IsValid", inp={"Object": gv(g, "gmgr", "Manager")}); g.branch("bmv", R("ivmg"))
    g.set("rnm", "Reason", inp={"Reason": "no manager"})
    g.branch("bwm", gv(g, "gwm", "Written")); g.n("rlm", "call_self", function="Release"); g.n("rsmm", "call_self", function="ResetModel")
    g.call("stem", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": "false"})
    # his review F2: AltUI's Freeze / slow motion - this actor at real speed with RealTime on (dt real); RealTime off: game speed
    g.call("gtd", K_GS, "GetGlobalTimeDilation", inp={"WorldContextObject": "@me.self"})
    td = m.sel("tdr", m("tdm", "FMax", A=R("gtd"), B="0.0001"), "1.0", gv(g, "grt", "RealTime"))
    g.n("sctd", "set", var="CustomTimeDilation", cls=E_ACTOR, inp={"self": "@me.self", "CustomTimeDilation": m.div("tdi", "1.0", td)})
    # AltUI's time stop with RealTime off -> nothing runs (she stays frozen like the rest); slow motion runs at game speed
    g.branch("bfz", m.AND("frz", m.lt("frl", R("gtd"), repr(FROZEN)), m("nrtf", "Not_PreBool", A=gv(g, "grtf", "RealTime"))))
    g.call("gpc", K_GS, "GetPlayerCharacter", inp={"PlayerIndex": "0"}); PAWN = R("gpc")
    g.call("ivp", K_SYS, "IsValid", inp={"Object": PAWN}); g.branch("bvp", R("ivp"))
    MESH = gv(g, "gm", "Mesh", E_CHARACTER, PAWN)
    g.set("spw", "LcPawn", inp={"LcPawn": PAWN}); g.set("sms", "LcMesh", inp={"LcMesh": MESH})
    g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": MESH})
    g.cast("cab", ABP, R("ppi"), pure=False); AB = "@cab." + AB_PIN
    # his A8 / R14: her mesh ticks AFTER us - the pose we read is then always the one built with the turn we wrote last. Once per
    # AnimBP instance (= per mesh / chip change); the engine keeps each prerequisite once
    g.branch("bor", m("onw", "NotEqual_ObjectObject", A=AB, B=gv(g, "gor", "OrderABP")))
    g.call("ord", E_ACOMP, "AddTickPrerequisiteActor", inp={"self": MESH, "PrerequisiteActor": "@me.self"})
    g.set("sor", "OrderABP", inp={"OrderABP": AB})
    g.set("sab", "LcABP", inp={"LcABP": AB}); g.set("srs", "Reason", inp={"Reason": "ok"})
    g.set("sdt", "In_dt", inp={"In_dt": m("dtc", "FMin", A="@entry.dt", B=repr(DT_MAX))}); DT = gv(g, "gdt", "In_dt")
    # the situation at CheckRate (every tick while not looking: the tick itself runs at CheckRate then)
    ci = m.div("ci", "1.0", m("crm", "FMax", A=gv(g, "gcr", "CheckRate"), B="0.1"))
    acc = m.add("acc", gv(g, "gsa", "SitAcc"), DT)
    due = m.OR("due", m("d1", "GreaterEqual_FloatFloat", A=acc, B=ci), m.lt("d2", gv(g, "gmo", "S_mode"), "0.5"))
    # aiming is looked at every frame - a change reads the situation at once (his A11)
    g.branch("bdue", m.OR("due2", due, m("aic", "NotEqual_BoolBool", A=aiming(g, "t", gv(g, "gpw2", "LcPawn")), B=gv(g, "gai", "In_aiming"))))
    g.n("rsit", "call_self", function="ReadSit"); g.set("sa0", "SitAcc", inp={"SitAcc": "0.0"}); g.set("sa1", "SitAcc", inp={"SitAcc": acc})
    g.n("geo", "call_self", function="Geometry")
    g.set("sal", "In_allowed", inp={"In_allowed": m.gt("alw", gv(g, "gal", "S_allowed"), "0.5")})
    rnd = []
    for i in range(1, 10):
        g.set("r%d" % i, "In_r%d" % i, inp={"In_r%d" % i: m("rf%d" % i, "RandomFloatInRange", Min="0.0", Max="1.0")}); rnd.append("r%d" % i)
    g.n("stp", "call_self", function="Look_step")
    g.n("xin", "call_self", function="ExtIn"); g.n("xout", "call_self", function="ExtOut")   # look target (spec 2026-12-12): P for this tick
    g.branch("bon", m.gt("on", gv(g, "gon", "S_o_on"), "0.5")); g.n("psh", "call_self", function="Push")
    g.branch("bwr", gv(g, "gwr", "Written")); g.n("rel", "call_self", function="Release")
    # tick rate: CheckRate while not looking, every frame from the notice on
    idle = m.lt("idl", gv(g, "gmo2", "S_mode"), "0.5")
    want = m.sel("want", ci, "0.0", m.AND("iwi", idle, m("nrt", "Not_PreBool", A=gv(g, "grt2", "RealTime"))))   # F2: RealTime -> real-clock gate
    g.branch("biv", m("ne", "NotEqual_FloatFloat", A=want, B=gv(g, "gci", "CurInt")))
    g.call("sti", E_ACTOR, "SetActorTickInterval", inp={"self": "@me.self", "TickInterval": want})
    g.set("sci", "CurInt", inp={"CurInt": want})
    # switched off and faded out: no tick at all until Wake
    g.branch("bsl", m.gt("slp", gv(g, "gsl", "S_sleep"), "0.5"))
    g.call("ste", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": "false"})
    # not a look-at body / no Jodi
    g.set("rnb", "Reason", inp={"Reason": "no look-at body"}); g.set("rnj", "Reason", inp={"Reason": "no Jodi"})
    g.branch("bwf", gv(g, "gwf", "Written")); g.n("rmf", "call_self", function="RestoreMorphs"); g.n("rsm", "call_self", function="ResetModel")
    g.chain("entry", "bmv", "sctd", "bfz"); g.chain("bfz:else", "bvp", "spw", "sms", "cab", "bor", "ord", "sor", "sab", "srs", "sdt", "xin", "bdue", "rsit", "sa0", "geo")
    g.chain("bmv:else", "rnm", "bwm", "rlm", "rsmm", "stem"); g.chain("bwm:else", "rsmm")
    g.chain("bor:else", "sab")
    g.chain("bdue:else", "sa1", "geo")
    g.chain("geo", "sal", *rnd, "stp", "xout", "bon", "psh", "biv")
    g.chain("bon:else", "bwr", "rel", "biv"); g.chain("bwr:else", "biv")
    g.chain("biv", "sti", "sci", "bsl"); g.chain("biv:else", "bsl"); g.chain("bsl", "ste")
    g.chain("bvp:else", "rnj", "bwf"); g.chain("cab:CastFailed", "rnb", "bwf")
    # his review F5: no look-at body -> Look_step does not run, so S_sleep is set here (= switched off), else the check ran forever
    g.n("msl", "call_self", function="Look_master_on")
    g.set("ssl", "S_sleep", inp={"S_sleep": m.sel("mss", "0.0", "1.0", m.gt("mgt", "@msl.ReturnValue", "0.5"))})
    g.chain("bwf", "rmf", "rsm"); g.chain("bwf:else", "rsm"); g.chain("rsm", "msl", "ssl", "biv")
    return fn("LookTick", [param("dt", "float")], graph=g)


def f_wake():
    """The manager calls this after setting Manager and after a change of the look-at values (the tick sleeps when there is nothing
    to do)."""
    g = G(); g.self_("me"); g.call("te", E_ACTOR, "SetActorTickEnabled", inp={"self": "@me.self", "bEnabled": "true"}); g.chain("entry", "te")
    return fn("Wake", graph=g)


# ---------------------------------------------------------------- AltUI's settings (plan Task 6; spec "Speichern")
def f_load_values():
    """The manager's GazeOn / GazeValues -> the actor variables (Apply Gaze calls this, then Wake). GazeOn -> On (his master switch);
    each key of lookat.VALUE_KEYS: its value in GazeValues, missing -> lookat.DEFAULTS; switches as value != 0; a MERGED key sets all
    its parts (AltCams = his Panel, FreeCam, RagCam). Without a manager nothing changes (LookTick lets go then anyway)."""
    g = G(); m = M(g); MG = gv(g, "gmg", "Manager")
    g.call("iv", K_SYS, "IsValid", inp={"Object": MG}); g.branch("bv", R("iv"))
    g.set("son", "GazeOn", inp={"GazeOn": gv(g, "ggo", "GazeOn", MGR, MG)}); g.set("smon", "On", inp={"On": gv(g, "ggo2", "GazeOn")})
    vals = gv(g, "ggv", "GazeValues", MGR, MG); seq = ["son", "smon"]
    for i, k in enumerate(lookat.VALUE_KEYS):
        d = lookat.DEFAULTS[k]; is_bool = isinstance(d, bool)
        g.call("f%d" % i, K_MAP, "Map_Find", inp={"TargetMap": vals, "Key": g.lit_name("k%d" % i, k)})   # typed key (test_wildcard_literals)
        v = m.sel("v%d" % i, "@f%d.Value" % i, repr(float(d)), "@f%d.ReturnValue" % i)
        if is_bool: v = m("b%d" % i, "NotEqual_FloatFloat", A=v, B="0.0")
        for j, t in enumerate(lookat.MERGED.get(k, (k,))):
            g.set("s%d_%d" % (i, j), t, inp={t: v}); seq.append("s%d_%d" % (i, j))
    g.chain("entry", "bv", *seq)
    return fn("Load Values", graph=g)


def f_get_value():
    """BPI_AltUIMod Get AltUI Value(Key): On -> the manager's GazeOn (0 / 1); any other key -> its value in GazeValues, missing ->
    lookat.DEFAULTS (switches 0 / 1; an unknown key 0). No manager: 0."""
    g = G(); m = M(g); MG = gv(g, "gmg", "Manager"); K = "@entry.Key"
    g.call("iv", K_SYS, "IsValid", inp={"Object": MG}); g.branch("bv", R("iv"))
    d = "0.0"
    for i, k in enumerate(lookat.VALUE_KEYS):
        d = m.sel("d%d" % i, repr(float(lookat.DEFAULTS[k])), d, m("e%d" % i, "EqualEqual_NameName", A=K, B=k))
    g.call("f", K_MAP, "Map_Find", inp={"TargetMap": gv(g, "ggv", "GazeValues", MGR, MG), "Key": K})
    v = m.sel("fv", "@f.Value", d, "@f.ReturnValue")
    on = m.sel("onv", "1.0", "0.0", gv(g, "ggo", "GazeOn", MGR, MG))
    g.set("st", "ValueOut", inp={"ValueOut": m.sel("out", on, v, m("eon", "EqualEqual_NameName", A=K, B="On"))})
    g.set("sz", "ValueOut", inp={"ValueOut": "0.0"})
    g.link(gv(g, "gvo", "ValueOut")[1:], "return.Value")
    g.chain("entry", "bv", "st", "return"); g.chain("bv:else", "sz", "return")
    return fn(mu.GET_VALUE, graph=g)


def f_get_greyed():
    """BPI_AltUIMod Get AltUI Greyed(Key): every field greyed while Jodi's body is not converted for AltUI (her post-process instance is
    no ABP_BodyScale - the look-at nodes are not there) or there is no Jodi."""
    g = G(); m = M(g)
    g.call("gpc", K_GS, "GetPlayerCharacter", inp={"PlayerIndex": "0"}); PAWN = R("gpc")
    g.call("ivp", K_SYS, "IsValid", inp={"Object": PAWN}); g.branch("bvp", R("ivp"))
    g.call("ppi", E_SKELMESHCOMP, "GetPostProcessInstance", inp={"self": gv(g, "gm", "Mesh", E_CHARACTER, PAWN)})
    g.cast("cab", ABP, R("ppi")); g.call("iva", K_SYS, "IsValid", inp={"Object": "@cab." + AB_PIN})
    g.set("sg", "GreyedOut", inp={"GreyedOut": m.NOT("ng", R("iva"))}); g.set("sgt", "GreyedOut", inp={"GreyedOut": "true"})
    g.link(gv(g, "ggo", "GreyedOut")[1:], "return.Greyed")
    g.chain("entry", "bvp", "sg", "return"); g.chain("bvp:else", "sgt", "return")
    return fn(mu.GET_GREYED, graph=g)


def on_changed(g):
    """BPI_AltUIMod On AltUI Changed(Key, Value), in the event graph: On -> the manager's GazeOn; the button Reset ("Back to the
    defaults") -> GazeValues emptied (GazeOn stays); any other key -> GazeValues[Key] = Value. Then the manager's Apply Gaze (Load Values
    + Wake here) and Save Settings - as Foot IK's options."""
    m = M(g); g.event("oc", mu.INTERFACE_CLASS, mu.ON_CHANGED)
    MG = gv(g, "ocm", "Manager"); g.call("ociv", K_SYS, "IsValid", inp={"Object": MG}); g.branch("ocbv", R("ociv"))
    g.branch("ocbo", m("ocko", "EqualEqual_NameName", A="@oc.Key", B="On"))
    g.n("ocso", "set", var="GazeOn", cls=MGR, inp={"self": MG, "GazeOn": m.gt("ocgt", "@oc.Value", "0.5")})
    g.branch("ocbr", m("ockr", "EqualEqual_NameName", A="@oc.Key", B="Reset"))
    g.call("occl", K_MAP, "Map_Clear", inp={"TargetMap": gv(g, "ocgv", "GazeValues", MGR, MG)})
    g.call("ocad", K_MAP, "Map_Add", inp={"TargetMap": gv(g, "ocgv2", "GazeValues", MGR, MG), "Key": "@oc.Key", "Value": "@oc.Value"})
    g.call("ocag", MGR, "Apply Gaze", inp={"self": MG}); g.call("ocsv", MGR, "Save Settings Soon", inp={"self": MG})
    g.chain("oc", "ocbv", "ocbo", "ocso", "ocag", "ocsv"); g.chain("ocbo:else", "ocbr", "occl", "ocag"); g.chain("ocbr:else", "ocad", "ocag")


def event_graph():
    g = G(); g.self_("me"); m = M(g)
    g.event("bp0", E_ACTOR, "ReceiveBeginPlay")
    ci = m.div("ci", "1.0", m("crm", "FMax", A=gv(g, "gcr", "CheckRate"), B="0.1"))
    ci0 = m.sel("ci0", ci, "0.0", m("nrt0", "Not_PreBool", A=gv(g, "grt0", "RealTime")))   # his review F2: RealTime -> real-clock gate, no interval
    g.call("sti", E_ACTOR, "SetActorTickInterval", inp={"self": "@me.self", "TickInterval": ci0}); g.set("sci", "CurInt", inp={"CurInt": ci0})
    g.chain("bp0", "sti", "sci")
    # ticks: idle + RealTime -> the full check only when 1 / CheckRate REAL seconds passed (his review F2), with that time as dt
    g.event("tk", E_ACTOR, "ReceiveTick"); g.n("lt", "call_self", function="LookTick", inp={"dt": "@tk.DeltaSeconds"})
    g.branch("bgate", m.AND("gidl", m.lt("gmo", gv(g, "ggmo", "S_mode"), "0.5"), gv(g, "ggrt", "RealTime")))
    g.call("rts", K_GS, "GetRealTimeSeconds", inp={"WorldContextObject": "@me.self"})
    el = m.sub("gel", R("rts"), gv(g, "glr", "LastReal"))
    gci = m.div("gci", "1.0", m("gcrm", "FMax", A=gv(g, "ggcr", "CheckRate"), B="0.1"))
    g.branch("bdue2", m("gge", "GreaterEqual_FloatFloat", A=el, B=gci))
    g.set("slr", "LastReal", inp={"LastReal": R("rts")}); g.n("lt2", "call_self", function="LookTick", inp={"dt": el})
    g.chain("tk", "bgate", "bdue2", "slr", "lt2"); g.chain("bgate:else", "lt")
    on_changed(g)
    return g


def work_vars():
    o = "object:"; f = lambda n, d="0.0": var(n, "float", default=d)
    return [var("Reason", "string", default="off"), var("Manager", o + MGR),
            var("GazeOn", "bool", default="false"),    # AltUI's "Jodi looks at the camera": the manager's GazeOn, copied in by Load Values (-> On)
            var("ValueOut", "float"), var("GreyedOut", "bool"),   # Get AltUI Value / Greyed: the answer of the branch taken
            var("LcPawn", o + E_CHARACTER), var("LcMesh", MESH_T), var("LcABP", o + ABP), var("OrderABP", o + ABP), f("SitAcc"),
            f("LastReal", "-1000.0"), f("CurInt", "-1.0"), var("Written", "bool", default="false"),
            var("PoseMgr", "bool", default="false"), var("PoseAct", "bool", default="false"), var("TotalRot", ROT),
            f("In_smile0"), var("SeqOn", "bool", default="false"), var("SeqLoop", "object:" + E_ACTOR, "array"),
            *[var(v, ROT) for v in ("RotS", "RotN", "RotH", "RotA")],
            *[var(v, VEC, default=V0) for v in ("HF", "HU", "HZ", "AF", "AU", "DW", "D", "RefF", "RefU", "RefR")],
            # "look at this point" (SetExternalTarget): the owner's target; ExtOn / ExtSeen / ExtPoint / Keep_* = the driver's own
            var("ExtOwner", OBJ_T), var("ExtLocation", VEC, default=V0), var("ExtActor", o + E_ACTOR), var("ExtSocket", "name"),
            f("ExtWeight"), var("ExtOn", "bool", default="false"), var("ExtSeen", "bool", default="false"), var("ExtPoint", VEC, default=V0),
            *[var("Keep_" + k, "bool" if k in BOOLS else "float", **({"default": "false"} if k in BOOLS else {"default": "0.0"})) for k in EXT_KEEP]]


def driver():
    """BP_AltUILookAt: the compiled model (Look_*), the values (one actor variable per lookat_model.DEFAULTS key), the work
    variables, the functions."""
    fns, decl = LM.compile_model()
    vv = {v["name"]: v for v in decl}
    for v in value_vars() + work_vars(): vv[v["name"]] = v        # defaults win over the model's bare declarations
    vv["S_glance_t"] = var("S_glance_t", "float", default="-1.0"); vv["S_glance_dir"] = var("S_glance_dir", "float", default="1.0")
    vv["S_smile_t"] = var("S_smile_t", "float", default="-1.0")      # no smile running (lookat_model.new_state)
    funcs = [f_read_sit(), f_seq_playing(), f_geometry(), f_write_morph(), f_restore_morphs(), f_push(), f_release(),
             f_reset_model(), f_look_tick(), f_wake(), f_load_values(), f_get_value(), f_get_greyed(),
             f_set_external_target(), f_clear_external_target(), f_ext_in(), f_ext_out()]
    return blueprint(LOOKAT, E_ACTOR, interfaces=[mu.INTERFACE], variables=list(vv.values()), functions=fns + funcs, event_graph=event_graph())


def build():
    return [driver()]


assets = build()
write(os.path.join(os.path.dirname(__file__), "..", "46_lookat.json"), assets)
