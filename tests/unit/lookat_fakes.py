"""Fake game objects for BP_AltUILookAt's Blueprint tests (lookat_bp_eval runs the generated graphs against them). BenenG47's
fakes.py of the look-at test chip v0.3 (internal design notes), ported to AltUI: the post-process
instance is AltUI's ABP_BodyScale (another body = some other AnimBP class), the manager stand-in carries what the driver reads
(and what plan Task 6 / 9 will read); the driver's Manager is set by the test as the real manager does (no lookup).

Geometry (as in game): the mesh is turned -90 yaw from the actor, so component +Y = her forward, -X = her right, +Z = up. The head
bone's axes (AltUI R6): +Y forward, +X up, +Z her right. The head = the animation's head (yaw / pitch relative to her body) turned by
what the AnimBP applies (spine_03, neck_01, head component-space rotators, alpha AHead) - directions only, about the component origin.
Rotators are (Roll, Pitch, Yaw) - bp_eval's convention.
"""
import os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "assets", "gen"), os.path.join(HERE, "..", "..", "scripts"), HERE):
    if p not in sys.path: sys.path.insert(0, p)
import lookat_bp_eval as bp_eval
from lookat_bp_eval import NOT_HANDLED
from rotmath import ue_matrix, axis_angle
from bpdsl import P_JODI, P_CPB, P_CB, P_GS2, E_CHARACTER, E_PAWN, E_ACTOR
import gen_lookat as GL
import lookat
import lookat_model as LM

HALF = 90.0
HEAD_POS = np.array([0.0, 2.0, 160.0])                  # component cm
B_REST = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])   # columns: head +X (up), +Y (fwd), +Z (her right)
EYE_OFF = {"Eye_L": np.array([7.0, 9.0, -3.2]), "Eye_R": np.array([7.0, 9.0, 3.2])}   # bone frame (X up, Y fwd, Z right)


def rmat(rot): return ue_matrix(rot[1], rot[2], rot[0])
def rot_of(m): return bp_eval._mat_rot(m)


# measured on the JodiHD chip (diag\\measure_eye_morphs.py, LOOKAT_RULES A7): degrees a full gaze morph turns the eyes (both eyes averaged)
MESH_GAZE = {"Face_Eye2Left": (36.5 + 33.8) / 2, "Face_Eye2Right": (35.0 + 37.9) / 2, "Face_Eye2Up": 25.0, "Face_Eye2Down": 24.8}

class FakeABP:
    classes = (GL.ABP,)

    def __init__(self):
        for v in lookat.ABP_ROTS: setattr(self, v, (0.0, 0.0, 0.0))
        self.AHead = 0.0; self.ALid = 0.0


class OtherABP:
    """Another body's post-process AnimBP (not ABP_BodyScale: the chip had ABP_LookAtCam, a normal AltUI chip this one)."""
    classes = ("/Game/Other/ABP_SomeBody",)


class Mesh:
    classes = ("/Script/Engine.SkeletalMeshComponent",)

    def __init__(self, owner):
        self.owner = owner; self.pp = FakeABP(); self.morphs = {}; self.morph_log = []
        self.anim_yaw = 0.0; self.anim_pitch = 0.0         # the pose's head, relative to her body (yaw + = her right, pitch + = up)
        self.prereqs = []; self.q = None                    # v0.3 (A8): see applied()
        self.rel_yaw = 0.0                                  # review F3: AltUI turns the MESH (panel drag, photo 'show her front'), not the actor

    # ---- geometry
    def anim_head(self):
        r = axis_angle((0.0, 0.0, 1.0), self.anim_yaw) @ axis_angle((1.0, 0.0, 0.0), self.anim_pitch)
        return r @ B_REST

    def applied(self):
        """The turn the SHOWN pose carries. A8: her simulated bodies make UE publish a pose at the end of the frame; a driver ticking after
        the mesh (the worst order - UE guarantees none unless the mesh has the driver as a prerequisite) reads the pose built with the
        turn written one frame before its last one."""
        if self.prereqs or self.q is None: return self.written()
        return self.q[0]

    def frame_end(self):
        w = self.written(); self.q = [self.q[1] if self.q else w, w]

    def AddTickPrerequisiteActor(self, a): self.prereqs.append(a["PrerequisiteActor"])

    def arm(self, k="upperarm_l"):
        """What our nodes do to an upper arm's direction: the chest's turn, then ArmRot on the arm itself (v0.3)."""
        pp = self.pp
        if not isinstance(pp, FakeABP) or pp.AHead < 0.5: return np.eye(3)
        return rmat(pp.ArmRot) @ rmat(pp.SpineRot)

    def written(self):
        pp = self.pp
        if not isinstance(pp, FakeABP) or pp.AHead < 0.5: return np.eye(3)
        return rmat(pp.HeadRot) @ rmat(pp.NeckRot) @ rmat(pp.SpineRot)

    def head(self): return self.applied() @ self.anim_head()

    def ctw_rot(self): return (0.0, 0.0, self.owner.yaw - 90.0 + self.rel_yaw)

    def to_world(self, p):
        return tuple(float(x) for x in rmat(self.ctw_rot()) @ np.asarray(p, float) + np.asarray(self.owner.loc) - np.array([0.0, 0.0, HALF]))

    # ---- engine calls
    def GetPostProcessInstance(self, a): return self.pp
    def K2_GetComponentToWorld(self, a):
        return {"Translation": self.to_world((0.0, 0.0, 0.0)), "Rotation": self.ctw_rot(), "Scale3D": (1.0, 1.0, 1.0)}

    def GetSocketTransform(self, a):
        assert a["TransformSpace"] == "RTS_Component" and a["InSocketName"] == "head", a
        return {"Translation": tuple(HEAD_POS), "Rotation": rot_of(self.head()), "Scale3D": (1.0, 1.0, 1.0)}

    def GetSocketLocation(self, a):
        n = a["InSocketName"]
        if n == "head": return self.to_world(HEAD_POS)
        return self.to_world(HEAD_POS + self.head() @ EYE_OFF[n])

    def GetMorphTarget(self, a): return self.morphs.get(str(a["MorphTargetName"]), 0.0)

    def SetMorphTarget(self, a):
        n = str(a["MorphTargetName"]); self.morphs[n] = float(a["Value"]); self.morph_log.append((n, float(a["Value"]), a["bRemoveZeroWeight"]))

    # ---- what the tests read
    def eye_mid_world(self): return np.mean([np.array(self.GetSocketLocation({"InSocketName": e})) for e in EYE_OFF], axis=0)

    def gaze_world(self):
        """The direction her eyes look (world): the final head turned by the eye morphs' angles (side about the head's up, then up).
        The angles are the REAL mesh's (measured on the JodiHD chip, LOOKAT_RULES A7, average of both eyes) - not the mod's sliders."""
        m = self.morphs
        side = m.get("Face_Eye2Right", 0.0) * MESH_GAZE["Face_Eye2Right"] - m.get("Face_Eye2Left", 0.0) * MESH_GAZE["Face_Eye2Left"]
        up = m.get("Face_Eye2Up", 0.0) * MESH_GAZE["Face_Eye2Up"] - m.get("Face_Eye2Down", 0.0) * MESH_GAZE["Face_Eye2Down"]
        h = self.head(); fwd, upv, right = h[:, 1], h[:, 0], h[:, 2]
        d = math.cos(math.radians(up)) * (math.cos(math.radians(side)) * fwd + math.sin(math.radians(side)) * right) \
            + math.sin(math.radians(up)) * upv
        return rmat(self.ctw_rot()) @ d

    def head_fwd_world(self): return rmat(self.ctw_rot()) @ self.head()[:, 1]


class Movement:
    """Her movement component: falling (a jump, or Fly switched off high up)."""
    classes = ("/Script/Engine.CharacterMovementComponent", "/Script/Engine.NavMovementComponent")
    falling = False
    def IsFalling(self, a): return self.falling


class Jodi:
    classes = (P_JODI, P_CPB, P_CB, E_CHARACTER, E_PAWN, E_ACTOR)

    def __init__(self):
        self.loc = (0.0, 0.0, HALF); self.yaw = 0.0; self.vel = (0.0, 0.0, 0.0); self.Health = 100.0
        self.Mesh = Mesh(self)
        setattr(self, "Action Animation Name Current", "None"); self.aiming = False; self.ride = None      # v0.3: aims / rides the Scoot
        self.CharacterMovement = Movement()

    def GetAttachParentActor(self, a): return self.ride

    def K2_GetActorLocation(self, a): return self.loc
    def GetVelocity(self, a): return self.vel
    def GetActorForwardVector(self, a): return (math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw)), 0.0)
    def GetActorUpVector(self, a): return (0.0, 0.0, 1.0)


setattr(Jodi, "is aimming", lambda self, a: {"yes": self.aiming})


class Scooter:
    """Jodi's Scoot: she is attached to it; its own camera is the view target (CamMode 0)."""
    classes = (E_ACTOR,)
    cls_name = "BP_CS_Scooter_C"


class CamMgr:
    classes = ("/Script/Engine.PlayerCameraManager",)
    def __init__(self, world): self.w = world
    def GetCameraLocation(self, a): return self.w.cam


class PC:
    classes = ("/Script/Engine.PlayerController",)
    def __init__(self, world): self.w = world
    def GetViewTarget(self, a): return self.w.view_target


class GS:
    classes = (P_GS2,)
    def __init__(self, world): self.w = world


setattr(GS, "Is In Photo Mode", lambda self, a: {"yes": self.w.photo})


class Mgr:
    """AltUI's manager: what the driver reads (CamMode, PanelOpen, JodiHidden, IdlePoseOn, CPoseHeld, FaceValues) and what plan Task 6 / 9
    will (FreezeOn, GazeOn, GazeValues, BodyGaze*Deg). CPose (the custom pose's name, "" = none) is set and cleared together with
    CPoseHeld in AltUI (cposes.py Start Custom Pose / CPose Finish); the driver reads CPoseHeld, so setting CPose sets both here."""
    classes = (GL.MGR,)

    def __init__(self):
        self.CamMode = 0; self.PanelOpen = False; self.JodiHidden = False; self.IdlePoseOn = False; self.CPoseHeld = False
        self.CPRecOn = False   # AltUI's recorder running (cposes.py): the look counts it as hidden
        self.FaceValues = {}; self.FreezeOn = False; self.GazeOn = False; self.GazeValues = {}; self.FlyOn = False
        for k, mv in GL.BODY_GAZE.items(): setattr(self, mv, float(LM.DEFAULTS[k]))   # Jodi's body as Apply Body Gaze leaves it: BenenG47's
        # measured angles (= MESH_GAZE, the fake mesh's real turn) - his driver tests keep their numbers, now from the manager

    @property
    def CPose(self): return getattr(self, "_cpose", "")

    @CPose.setter
    def CPose(self, v): self._cpose = v; self.CPoseHeld = v != ""


class Other:
    """Some other actor (a cutscene camera)."""
    classes = (E_ACTOR,)
    cls_name = "CineCameraActor"


class Closeup:
    classes = (E_ACTOR,)
    cls_name = "Camera_Closeup_C"


class World:
    def __init__(self, dt=1.0 / 60.0, mgr=True):
        self.dt = dt; self.t = 0.0; self.rng = random.Random(1)
        self.player = Jodi(); self.mgr = Mgr() if mgr else None
        self.class_lookups = []                             # (no lookups: the manager sets the driver's Manager itself)
        self.pc = PC(self); self.cam_mgr = CamMgr(self); self.gs = GS(self)
        self.photo = False; self.view_target = self.player; self.cam = (300.0, 0.0, 160.0)
        self.slots = {}; self.timers = []; self.created = []; self.cleared = []
        self.real_t = 0.0                                   # real seconds (UGameplayStatics::GetRealTimeSeconds, not dilated)
        self.dilation = 1.0                                 # review F2: global time dilation (AltUI freeze 0.0001, slow-mo)
        self.sequences = []; self.seq_lookups = []          # v0.2: level sequences (cutscenes) in the world, and each lookup of them

    def lib(self, fn, a, run):
        if fn == "GetPlayerCameraManager": return self.cam_mgr
        if fn == "GetGameState": return self.gs
        if fn == "Create": self.created.append(a["WidgetType"]); return None
        if fn == "DoesSaveGameExist": return a["SlotName"] in self.slots
        if fn == "LoadGameFromSlot": return __import__("copy").deepcopy(self.slots.get(a["SlotName"]))
        if fn == "K2_SetTimer": self.timers.append((a["FunctionName"], a["Time"], a["bLooping"])); return None
        if fn == "K2_ClearTimer": self.cleared.append(a["FunctionName"]); return None
        if fn == "GetGlobalTimeDilation": return self.dilation
        if fn == "GetRealTimeSeconds": return self.real_t
        if fn == "GetObjectClass": return getattr(a["Object"], "cls_name", type(a["Object"]).__name__) if a["Object"] is not None else None
        if fn == "GetClassDisplayName": return str(a["Class"]) if a["Class"] is not None else "None"
        if fn == "Contains":
            x, y = str(a["SearchIn"]), str(a["Substring"])
            return (y in x) if str(a.get("bUseCase")).lower() == "true" else (y.lower() in x.lower())
        if fn == "EqualEqual_NameName": return str(a["A"]) == str(a["B"])
        if fn == "NotEqual_NameName": return str(a["A"]) != str(a["B"])
        if fn == "GetAllActorsOfClass":
            if str(a["ActorClass"]) == "/Script/LevelSequence.LevelSequenceActor":   # v0.2: the cutscene check (class-hashed lookup)
                self.seq_lookups.append(self.t); return {"OutActors": list(self.sequences)}   # UE: an out pin, not a return value
            raise AssertionError("world scan: GetAllActorsOfClass %s" % a["ActorClass"])
        return NOT_HANDLED

    # ---- test helpers
    def cam_at(self, side, up, dist):
        """The camera `dist` cm from her eyes, `side` deg to her right and `up` deg up of her body's facing (rest head)."""
        j = self.player; y = math.radians(j.yaw + side); p = math.radians(up)
        mid = j.Mesh.eye_mid_world()
        self.cam = tuple(float(x) for x in mid + dist * np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)]))

    def mesh_cam_at(self, side, up, dist):
        """As cam_at, measured from her MESH's facing (differs from the actor's while AltUI has turned the mesh)."""
        self.cam_at(side + self.player.Mesh.rel_yaw, up, dist)

    def miss_deg(self):
        """Angle between where her eyes look and the camera (seen from her eye midpoint)."""
        j = self.player.Mesh; g = j.gaze_world(); d = np.array(self.cam) - j.eye_mid_world()
        c = float(np.dot(g, d) / (np.linalg.norm(g) * np.linalg.norm(d)))
        return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def advance(r, w, seconds):
    """The engine's ticking of the actor: nothing while its tick is off; with an interval the tick fires once the interval passed,
    with the time since its last tick (UE CalculateDeltaTime)."""
    acc = getattr(r, "_acc", 0.0)
    for _ in range(int(round(seconds / w.dt))):          # seconds = REAL seconds; game time runs at the global dilation
        if hasattr(w.player.Mesh, "frame_end"): w.player.Mesh.frame_end()      # the mesh evaluated the turn written so far
        gdt = w.dt * w.dilation
        w.t += gdt; w.real_t += w.dt
        if not r.me.tick_enabled: acc = 0.0; continue
        acc += gdt                                         # the interval counts world (dilated) time, not the actor's own dilation
        if acc + 1e-12 >= r.me.tick_interval:
            r.event("tk", DeltaSeconds=acc * r.me.CustomTimeDilation); acc = 0.0   # UE: TickActor(DeltaTime * CustomTimeDilation)
    r._acc = acc


def start(bp, world, values=None):
    """A driver run on `world`: Manager set as AltUI's manager sets it (world.mgr, None without), then BeginPlay."""
    import gen_lookat as GL
    base = dict(GL.VALUES); base["On"] = True       # what the manager's Load Values sets (the actor's own defaults are AltUI's, On false)
    base.update(values or {})
    r = bp_eval.Run(bp, world, base); r.v["Manager"] = world.mgr
    r.event("bp0")
    return r


# ---------------------------------------------------------------- "look at this point" (plan Task 7): other mods' objects
class Owner:
    """Another mod's actor that holds the look target (SetExternalTarget's Owner); destroyed = gone (IsValid false, as in UE)."""
    classes = (E_ACTOR,)

    def __init__(self): self.destroyed = False


class PropMesh:
    """A skeletal mesh component with sockets (world locations); an unknown socket = the component's location (UE)."""
    classes = ("/Script/Engine.SkeletalMeshComponent", "/Script/Engine.SceneComponent", "/Script/Engine.ActorComponent")

    def __init__(self, loc, sockets=None): self.loc = tuple(loc); self.sockets = dict(sockets or {})
    def GetSocketLocation(self, a): return tuple(self.sockets.get(str(a["InSocketName"]), self.loc))


class Capsule:
    """A character's root: no skeletal mesh (its mesh is a further component)."""
    classes = ("/Script/Engine.CapsuleComponent", "/Script/Engine.SceneComponent", "/Script/Engine.ActorComponent")


class Prop:
    """An actor she can be told to look at: its location, its root component and its other components (GetComponentByClass)."""
    classes = (E_ACTOR,)

    def __init__(self, loc, root=None, comps=()):
        self.loc = tuple(loc); self.root = root; self.comps = [c for c in (root,) + tuple(comps) if c is not None]; self.destroyed = False

    def K2_GetActorLocation(self, a): return self.loc
    def K2_GetRootComponent(self, a): return self.root

    def GetComponentByClass(self, a):
        return next((c for c in self.comps if str(a["ComponentClass"]) in getattr(c, "classes", ())), None)


def point_at(world, side, up, dist):
    """A world point `dist` cm from her eyes, `side` deg to her right and `up` deg up of her body's facing (as World.cam_at)."""
    j = world.player; y = math.radians(j.yaw + side); p = math.radians(up)
    return tuple(float(x) for x in j.Mesh.eye_mid_world() + dist * np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)]))


def miss_deg_to(world, point):
    """As World.miss_deg, to any world point."""
    j = world.player.Mesh; g = j.gaze_world(); d = np.array(point) - j.eye_mid_world()
    c = float(np.dot(g, d) / (np.linalg.norm(g) * np.linalg.norm(d)))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))
