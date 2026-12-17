"""Fake game objects for Jodi's Flight's Blueprint tests (flight_bp_eval runs the generated graphs against them). BenenG47's tests/fakes.py
(from Jodi's Scoot's), cut to what BP_AltUIFlight touches: Jodi (movement mode, velocity, health, attach, her mesh + anim instance + AltUI's
ABP_BodyScale), AltUI's Foot IK driver and manager, a flat floor at FLOOR_Z. Only the imports are changed (his `stubs` is jf_common here).
Rotators are (Roll, Pitch, Yaw) - bp_eval's convention.
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "assets", "gen"), HERE):
    if p not in sys.path: sys.path.insert(0, p)
import flight_bp_eval as bp_eval
from flight_bp_eval import NOT_HANDLED
import jf_common as stubs
from bpdsl import P_JODI, P_CPB, P_CB, E_CHARACTER, E_PAWN, E_ACTOR

FLOOR_Z = 0.0
HALF_HEIGHT = 90.0
MESH_Z = -87.0                            # her body's height on the capsule: 3 cm heels


class FakeABP:
    """AltUI's ABP_BodyScale instance: the Ext block."""
    classes = (stubs.BODYSCALE,)

    def __init__(self):
        self.AExt = 0.0; self.APose = 0.0
        for b in stubs.EXT_BONES: setattr(self, "Ext_" + b, (0.0, 0.0, 0.0))
        self.writes = 0

    def ext(self, b): return getattr(self, "Ext_" + b)


class OtherABP:
    """A body whose post-process AnimBlueprint is not AltUI's (the cast fails)."""
    classes = ("/Game/Some/Other_ABP",)


# Female_Skeleton slot groups (SCOOTER_RULES fact 2026-11-26): a montage stops every other montage of its GROUP only
GROUPS = {"AdditiveAnim": "Add", "LeftArm": "SecondGroup"}
def group(slot): return GROUPS.get(slot, "DefaultGroup")
_DYN = [0]


class Montage:
    def __init__(self, name, section="Default", path=None, slot="DefaultSlot"):
        self.name = name; self.section = section; self.path = path or ("/Game/Project/Character/Jodi/Montages/" + name)
        self.slot = slot


class AnimInst:
    classes = ("/Script/Engine.AnimInstance",)

    def __init__(self):
        self.active = []                  # montages playing, last = current
        self.log = []                     # ("play" | "stop", name, blend)

    def PlaySlotAnimationAsDynamicMontage(self, a):
        name = "dyn:" + str(a["Asset"]).rsplit(".", 1)[-1]
        m = Montage(name, path=str(a["Asset"]), slot=a["SlotNodeName"]); m.blend_in = a["BlendInTime"]
        _DYN[0] += 1; m.uename = "AnimMontage_%d" % _DYN[0]              # UE: NewObject<UAnimMontage>() (AnimMontage.cpp 2933)
        for x in self.active:
            if group(x.slot) == group(m.slot): self.log.append(("cut", x.name, 0.0))        # replaced by our play (R19 checks)
        self.active = [x for x in self.active if group(x.slot) != group(m.slot)]           # one montage per slot GROUP
        self.active.append(m); self.log.append(("play", name, a["BlendInTime"])); return m

    # UE 4.27 AnimInstance.cpp: a None montage means ANY montage (IsActive / IsPlaying: any active; Stop: all of them)
    def Montage_IsActive(self, a): return bool(self.active) if a["Montage"] is None else a["Montage"] in self.active
    def Montage_IsPlaying(self, a): return self.Montage_IsActive(a)

    def Montage_Stop(self, a):
        m = a["Montage"]
        if m is None:
            for x in self.active: self.log.append(("stop", x.name, a["InBlendOutTime"]))
            self.active.clear(); self.log.append(("stop_all", None, a["InBlendOutTime"])); return
        if m in self.active: self.active.remove(m)
        self.log.append(("stop", getattr(m, "name", None), a["InBlendOutTime"]))

    fma = 1.0                             # the curve "Forward Moving Alpha" (our hang carries 1)
    def GetCurveValue(self, a): return self.fma if a["CurveName"] == "Forward Moving Alpha" else 0.0

    def GetCurrentActiveMontage(self, a): return self.active[-1] if self.active else None
    def Montage_GetCurrentSection(self, a): return a["Montage"].section if a.get("Montage") is not None else "None"
    def IsAnyMontagePlaying(self, a): return bool(self.active)

    # the GAME's side (tests call these)
    def game_stop_all(self): self.active.clear()
    def game_pose(self, name="AltUI_Pose", slot="DefaultSlot"):   # the game plays a montage ASSET (an AltUI pose, an item, a flinch)
        m = Montage(name, slot=slot)
        self.active = [x for x in self.active if group(x.slot) != group(slot)]; self.active.append(m); return m
    def game_knockdown(self, section="Front", stop_all=True):
        """Jodi's damage path: Stop All Playing Montage, except while a melee weapon is held (investigation Q2) -> then only the
        knockdown's own group (DefaultGroup) is stopped and an additive flinch survives."""
        if stop_all: self.active.clear()
        else: self.active = [x for x in self.active if group(x.slot) != "DefaultGroup"]
        self.active.append(Montage(stubs.KNOCKDOWN, section))


class FakeInter:
    """A cloth item's ClothingSimulationInteractor: the gravity override."""
    classes = ("/Script/ClothingSystemRuntimeInterface.ClothingSimulationInteractor",)

    def __init__(self): self.enabled = None; self.log = []
    def EnableGravityOverride(self, a): self.enabled = tuple(a["InVector"]); self.log.append(("enable", self.enabled))
    def DisableGravityOverride(self, a): self.enabled = None; self.log.append(("disable",))


class SkelMesh:
    def __init__(self, path): self.path = path; self.name = path.rsplit("/", 1)[-1]


class SkmComp:
    """One of her worn skeletal mesh components (hair, garments)."""
    classes = ("/Script/Engine.SkeletalMeshComponent",)

    def __init__(self, name, cls_name, path, cloth=True):
        self.name = name; self.cls_name = cls_name; self.SkeletalMesh = SkelMesh(path); self.inter = FakeInter() if cloth else None

    def GetClothingSimulationInteractor(self, a): return self.inter


class Comp:
    classes = ()

    def __init__(self, owner, name): self.owner, self.name = owner, name; self.prereq = []; self.half = HALF_HEIGHT
    def GetScaledCapsuleHalfHeight(self, a): return self.half
    def SetCapsuleHalfHeight(self, a): self.half = float(a["HalfHeight"])
    def AddTickPrerequisiteActor(self, a): self.prereq.append(a["PrerequisiteActor"])


class Mesh(Comp):
    classes = ("/Script/Engine.SkeletalMeshComponent",)

    def __init__(self, owner):
        super().__init__(owner, "Mesh"); self.pp = FakeABP(); self.anim = AnimInst()
        # round 3: her body on her capsule (rotators = (Roll, Pitch, Yaw)); the game turns it -90 and keeps it at her heel height
        self.RelativeLocation = (0.0, 0.0, MESH_Z); self.RelativeRotation = (0.0, 0.0, -90.0); self.RelativeScale3D = (1.0, 1.0, 1.0)
        self.simulating = False; self.attached = True; self.pelvis = (0.0, 2.0, 95.0)      # pelvis = component space, cm
        self.writes = []                                                                  # ("both" | "rot", location, rotation, teleport)

    def IsSimulatingPhysics(self, a): return self.simulating
    def GetAttachParent(self, a): return self.owner.CapsuleComponent if self.attached else None

    def GetSocketTransform(self, a):
        assert a["InSocketName"] == "pelvis" and a["TransformSpace"] == "RTS_Component"
        return {"Translation": self.pelvis, "Rotation": (0.0, 0.0, 0.0), "Scale3D": (1.0, 1.0, 1.0)}

    def K2_SetRelativeLocationAndRotation(self, a):
        assert self.attached and not self.simulating, "a ragdoll's body was moved (GRABS_RULES R27)"
        self.RelativeLocation = tuple(a["NewLocation"]); self.RelativeRotation = bp_eval._compose(tuple(a["NewRotation"]), (0.0, 0.0, 0.0))      # round 4: kept through a quaternion (past 90 deg yaw / roll flip)
        self.writes.append(("both", self.RelativeLocation, self.RelativeRotation, str(a["bTeleport"]).lower() == "true")); return {"SweepHitResult": None}

    def K2_SetRelativeRotation(self, a):
        assert self.attached and not self.simulating, "a ragdoll's body was turned (GRABS_RULES R27)"
        self.RelativeRotation = bp_eval._compose(tuple(a["NewRotation"]), (0.0, 0.0, 0.0))
        self.writes.append(("rot", self.RelativeLocation, self.RelativeRotation, str(a["bTeleport"]).lower() == "true")); return {"SweepHitResult": None}

    def at(self, p):
        """A point of her body (component space) in her capsule's frame."""
        v = bp_eval._rotate(tuple(x * k for x, k in zip(p, self.RelativeScale3D)), self.RelativeRotation)
        return tuple(x + y for x, y in zip(self.RelativeLocation, v))

    def GetPostProcessInstance(self, a): return self.pp
    def GetClothingSimulationInteractor(self, a): return None          # her body: no cloth
    def GetAnimInstance(self, a): return self.anim


class CMC(Comp):
    def __init__(self, owner): super().__init__(owner, "CharacterMovement"); self.mode = "MOVE_Walking"; self.MaxFlySpeed = 2500.0
    def IsFlying(self, a): return self.mode == "MOVE_Flying"
    def IsFalling(self, a): return self.mode == "MOVE_Falling"
    def IsMovingOnGround(self, a): return self.mode == "MOVE_Walking"
    def IsSwimming(self, a): return False


class SpringArm:
    classes = ("/Script/Engine.SpringArmComponent",)

    def __init__(self, owner=None):
        self.bEnableCameraLag = True; self.CameraLagSpeed = 15.0; self.CameraLagMaxDistance = 0.0; self.target = 180.0; self.TargetArmLength = 180.0
        self.owner = owner; self.TargetOffset = (0.0, 0.0, 0.0); self.prev = None

    def K2_GetComponentLocation(self, a): return tuple(x + y for x, y in zip(self.owner.loc, (0.0, 0.0, 60.0)))

    def engine_tick(self, dt):
        """USpringArmComponent::UpdateDesiredArmLocation (SpringArmComponent.cpp 119-161), the anchor only: -> its world place. PreviousDesiredLoc is
        kept with the lag off too."""
        org = tuple(x + y for x, y in zip(self.K2_GetComponentLocation({}), self.TargetOffset)); des = org
        if self.bEnableCameraLag and self.prev is not None:
            st = 1.0 / 60.0; prev = self.prev; sp = self.CameraLagSpeed
            if dt > st:
                mv = tuple((o - q) / dt for o, q in zip(org, prev)); lt = prev; rem = dt
                while rem > 1e-4:
                    a = min(st, rem); lt = tuple(l + q * a for l, q in zip(lt, mv)); rem -= a
                    prev = tuple(q + (l - q) * min(1.0, a * sp) for q, l in zip(prev, lt))
                des = prev
            else: des = tuple(q + (o - q) * min(1.0, dt * sp) for q, o in zip(prev, org))
            m = self.CameraLagMaxDistance; n = math.dist(des, org)
            if m > 0.0 and n > m: des = tuple(o + (d - o) * m / n for d, o in zip(des, org))
        self.prev = des; return des


class Controller:
    classes = ("/Script/Engine.PlayerController", "/Script/Engine.Controller")

    def __init__(self, world): self.world = world
    def GetControlRotation(self, a): return (0.0, self.world.cam_pitch, self.world.cam_yaw)
    def IsInputKeyDown(self, a): return a["Key"] in self.world.keys
    def WasInputKeyJustPressed(self, a): return a["Key"] in self.world.pressed


class Jodi:
    classes = (P_JODI, P_CPB, P_CB, E_CHARACTER, E_PAWN, E_ACTOR)

    def __init__(self, world):
        self.world = world; self.loc = (0.0, 0.0, FLOOR_Z + HALF_HEIGHT); self.rot = (0.0, 0.0, 0.0); self.vel = (0.0, 0.0, 0.0)
        self.CharacterMovement = CMC(self); self.Mesh = Mesh(self); self.CapsuleComponent = Comp(self, "CapsuleComponent")
        self.Health = 100.0; self.parent = None; self.offsets = []; self.extra = []     # extra = worn hair / garment components
        self.Tags = []                                                                  # AActor::Tags (FreeTop signal)
        setattr(self, "Action Animation Name Next", "None"); setattr(self, "Action Animation Name Current", "None")
        self.SpringArm = SpringArm(self); self.inputs = []                                  # round 2: camera arm; AddMovementInput (direction, scale)
        setattr(self, "Align Rotating Mode", "None"); setattr(self, "moving focus", (0.0, 0.0, 0.0)); setattr(self, "Input Vector Worldspace", (0.0, 0.0, 0.0))
        setattr(self, "Wanna Move", False); setattr(self, "Will Move", False); setattr(self, "is First Person View", False)
        setattr(self, "Player Action State", "Stand"); setattr(self, "Input Enabled", True); setattr(self, "Capsule Half Height Stand", HALF_HEIGHT); setattr(self, "Start Jump Location", self.loc)      # round 4
        setattr(self, "Zombie Biting", None); setattr(self, "mesh position z", MESH_Z); setattr(self, "Mesh height changing", False)      # round 3: the game's heel height

    def game_tick(self, dt):
        """`update mesh height` (Character_Player_Base, every frame): eases her body's height, reading its present height back."""
        if not getattr(self, "Mesh height changing") or not self.Mesh.attached: return
        tgt = getattr(self, "mesh position z"); z0 = self.Mesh.RelativeLocation[2]; z = z0 + (tgt - z0) * min(1.0, dt * 5.0)
        if abs(tgt - z) < 0.1: setattr(self, "Mesh height changing", False); z = tgt
        self.Mesh.RelativeLocation = (0.0, 0.0, z)

    def game_heels(self, cm, animation=True):
        """`Set Mesh Height`: other shoes."""
        setattr(self, "mesh position z", cm - HALF_HEIGHT)
        if animation: setattr(self, "Mesh height changing", True)
        else: self.Mesh.RelativeLocation = (0.0, 0.0, cm - HALF_HEIGHT)

    def _local_offset(self, dz):
        """Mesh.K2_AddLocalOffset: along her mesh's OWN (perhaps leaning) up."""
        v = bp_eval._rotate((0.0, 0.0, dz), self.Mesh.RelativeRotation); self.Mesh.RelativeLocation = tuple(a + b for a, b in zip(self.Mesh.RelativeLocation, v))

    def game_jump_start(self):
        """`On Movement Falling Started` with the jump montage playing (jodi.txt): the capsule shrinks to 60, her mesh goes 10 cm DOWN (Jodi.json, offset 179; review 2026-12-13); `mesh position z` stays."""
        setattr(self, "Player Action State", "Jump"); self.CapsuleComponent.half = 60.0; self._local_offset(-10.0)

    def game_landed(self, heel=3.0):
        """`On Movement Landed` (jodi.txt): the offset back, the standing capsule, `Set Mesh Height`(heel, eased) - on EVERY landing."""
        if not self.Mesh.attached: return
        setattr(self, "Player Action State", "Stand"); self._local_offset(self.CapsuleComponent.half - HALF_HEIGHT); self.CapsuleComponent.half = HALF_HEIGHT; self.game_heels(heel)

    def game_crouch(self, on):
        """`Change Crouch State` (cpb.txt): capsule and height at once."""
        self.CapsuleComponent.half = 60.0 if on else HALF_HEIGHT
        z = 0.0 - self.CapsuleComponent.half; setattr(self, "mesh position z", z); self.Mesh.RelativeLocation = (0.0, 0.0, z)

    def AddTickPrerequisiteActor(self, a): pass

    def K2_GetActorLocation(self, a): return self.loc
    def K2_GetActorRotation(self, a): return self.rot
    def GetVelocity(self, a): return self.vel
    def GetAttachParentActor(self, a): return self.parent
    def GetActorForwardVector(self, a): y = math.radians(self.rot[2]); return (math.cos(y), math.sin(y), 0.0)
    def AddMovementInput(self, a): self.inputs.append((tuple(a["WorldDirection"]), a["ScaleValue"]))
    def K2_GetComponentsByClass(self, a):
        if "SpringArm" in str(a["ComponentClass"]): return [self.SpringArm] if self.SpringArm is not None else []
        return [self.Mesh] + list(self.extra)

    def K2_AddActorWorldOffset(self, a):
        d = a["DeltaLocation"]; self.offsets.append((tuple(d), a["bSweep"]))
        self.loc = tuple(x + y for x, y in zip(self.loc, d)); return {"SweepHitResult": None}


class FootDriver:
    classes = (stubs.FOOTIK,)

    def __init__(self): self.owner = None; self.log = []

    def SetExternalOwner(self, a):
        self.log.append(("set", a["Feet"], a["Contact"]))
        if self.owner is not None and self.owner is not a["Owner"]: return {"ok": False}
        self.owner = a["Owner"]; return {"ok": True}

    def ClearExternalOwner(self, a):
        self.log.append(("clear",))
        if self.owner is a["Owner"]: self.owner = None


class AltUIManager:
    """AltUI's panel as far as her body is concerned (gen_manager_ui.py: Open Panel / Close Panel / Jodi Drag)."""
    classes = (stubs.MGR,)

    def __init__(self, world):
        self.world = world; self.PanelOpen = False; self.rot = None; self.QuickOpen = False; self.SceneOn = False; self.CamMode = 0; self.toggles = 0
        self.flight = None                                   # the driver's Run (set by new()): Open Panel asks it for Upright Rot
        self.FootIK = None                                   # BP_AltUIFootIK (the world's driver)
        self.CPoseHeld = False; self.CPoseFrames = 0         # AltUI's held custom pose / its animated frames
        self.FlyLook = True; self.FlyDoubleTap = False; self.FlyMouseSteer = True; self.FlyLooseness = 75.0; self.FlyLean = 150.0
        self.FlyHairFloat = True; self.FlyClothFloat = True
        setattr(self, "Fly Toggle", self.fly_toggle)
    def fly_toggle(self, a=None):
        j = self.world.player; self.toggles += 1; on = j.CharacterMovement.mode != "MOVE_Flying"; j.CharacterMovement.mode = "MOVE_Flying" if on else "MOVE_Falling"
        if not on: setattr(j, "Start Jump Location", j.loc)                                # the game's On Movement Falling Started
    def open(self):
        """Open Panel (gen_manager_ui.py f_open): the turn it saves is the driver's Upright Rot of the mesh's rotation."""
        cur = self.world.player.Mesh.RelativeRotation; self.PanelOpen = True
        self.rot = self.flight.function("Upright Rot", cur=cur)["rot"] if self.flight is not None else cur
    def close(self): self.PanelOpen = False; self.world.player.Mesh.RelativeRotation = self.rot
    def drag(self, deg): m = self.world.player.Mesh; m.RelativeRotation = bp_eval._compose(m.RelativeRotation, (0.0, 0.0, deg))


class World:
    def __init__(self, dt=1.0 / 60.0):
        self.dt = dt; self.t = 0.0; self.player = Jodi(self); self.driver = FootDriver(); self.rng = random.Random(1)
        self.altui = AltUIManager(self); self.altui.FootIK = self.driver
        self.by_class = {stubs.FOOTIK_CLASS: self.driver, stubs.MGR_CLASS: self.altui}; self.class_lookups = []
        self.cam_yaw = 0.0; self.cam_pitch = 0.0; self.pc = Controller(self)
        self.keys = set(); self.pressed = set(); self.real = 0.0                                  # round 4: keys held / pressed this frame
        self.wall_x = None; self.signals = True                                       # round 2: False = the movement signal is not delivered
        self.slots = {}; self.timers = []; self.created = []       # Task 8: the save slot, timers, the debug widget (not made here)

    def lib(self, fn, a, run):
        if fn == "GetPlayerController": return self.pc
        if fn == "GetRealTimeSeconds": return self.t
        if fn == "Create": self.created.append(a["WidgetType"]); return None
        if fn == "DoesSaveGameExist": return a["SlotName"] in self.slots
        if fn == "LoadGameFromSlot": return __import__("copy").deepcopy(self.slots.get(a["SlotName"]))
        if fn == "K2_SetTimer": self.timers.append((a["FunctionName"], a["Time"], a["bLooping"])); return None
        if fn == "SphereTraceSingle":                                                       # (review 2026-12-13: a ball against the wall across X)
            s, e, rad = a["Start"], a["End"], float(a["Radius"])
            w = self.wall_x; sg = 0.0 if w is None or w == s[0] else (1.0 if w > s[0] else -1.0)
            if sg == 0.0 or (e[0] - s[0]) * sg <= 0.0 or (e[0] - w) * sg + rad <= 0.0: return {"ReturnValue": False, "OutHit": {"ImpactPoint": (0.0, 0.0, 0.0), "Location": (0.0, 0.0, 0.0)}}
            k = min(max((w - sg * rad - s[0]) / (e[0] - s[0]), 0.0), 1.0); q = tuple(x + (y - x) * k for x, y in zip(s, e))
            return {"ReturnValue": True, "OutHit": {"ImpactPoint": (w, q[1], q[2]), "Location": q}}
        if fn == "LineTraceSingle":
            s, e = a["Start"], a["End"]
            if abs(s[0] - e[0]) + abs(s[1] - e[1]) > 0.001 and self.wall_x is not None:                    # a wall across X (the camera's trail)
                k = (self.wall_x - s[0]) / (e[0] - s[0]) if e[0] != s[0] else -1.0; hit = 0.0 <= k <= 1.0
                q = tuple(x + (y - x) * k for x, y in zip(s, e)) if hit else (0.0, 0.0, 0.0); return {"ReturnValue": hit, "OutHit": {"ImpactPoint": q, "Location": q}}
            hit = s[2] >= FLOOR_Z >= e[2]
            return {"ReturnValue": hit, "OutHit": {"ImpactPoint": (s[0], s[1], FLOOR_Z) if hit else (0.0, 0.0, 0.0),
                                                   "Location": (s[0], s[1], FLOOR_Z) if hit else (0.0, 0.0, 0.0)}}
        if fn == "BreakHitResult": return dict(a["Hit"]) if isinstance(a["Hit"], dict) else {"ImpactPoint": (0.0, 0.0, 0.0)}
        if fn == "GetObjectName": return getattr(a["Object"], "uename", getattr(a["Object"], "name", "None")) if a["Object"] is not None else "None"
        if fn == "Conv_BoolToString": return "true" if a["InBool"] else "false"
        if fn == "GetObjectClass": return getattr(a["Object"], "cls_name", type(a["Object"]).__name__)
        if fn == "GetClassDisplayName": return str(a["Class"])
        if fn == "Contains":
            x, y = str(a["SearchIn"]), str(a["Substring"])
            return (y in x) if str(a.get("bUseCase")).lower() == "true" else (y.lower() in x.lower())
        if fn == "StartsWith":
            x, y = str(a["SourceString"]), str(a["InPrefix"])
            return x.startswith(y) if a.get("SearchCase") == "CaseSensitive" else x.lower().startswith(y.lower())
        if fn == "EqualEqual_NameName": return str(a["A"]) == str(a["B"])
        if fn == "NotEqual_NameName": return str(a["A"]) != str(a["B"])
        return NOT_HANDLED

    # helpers for tests
    def fly(self, on=True): self.player.CharacterMovement.mode = "MOVE_Flying" if on else "MOVE_Walking"

    def move(self, vel, yaw=None):
        j = self.player; j.vel = tuple(float(x) for x in vel)
        j.loc = tuple(p + v * self.dt for p, v in zip(j.loc, j.vel))
        if j.loc[2] < FLOOR_Z + HALF_HEIGHT: j.loc = (j.loc[0], j.loc[1], FLOOR_Z + HALF_HEIGHT)
        if yaw is not None: j.rot = (0.0, 0.0, float(yaw))
