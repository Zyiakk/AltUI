"""Jodi's Flight driver (BP_AltUIFlight): the names and graph helpers BenenG47's generators share. His gen_common.py (the helpers, the Engine
class names, the rotator / vector literals) together with the names his stubs.py gave to AltUI's assets, here with AltUI's real paths.
The mod path is MOD ("/Game/Mod/AltUI"); `M` stays the math helper class his parts use (bpdsl's own `M`, the mod path string, is MOD).
The paths of the manager, Foot IK and ABP_BodyScale are written out here and not imported from gen_lookat / gen_footik (importing those
writes their JSON): test_flight_gen compares them with the generated assets."""
import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join(_HERE, "..", "..", "scripts")):
    if _p not in sys.path: sys.path.insert(0, _p)
from bpdsl import *  # noqa: F401,F403
import bpdsl as _bpdsl
from bpdsl import G, K_MATH
import bodyscale_groups as bg
import ext_bones as eb

MOD = _bpdsl.M                                      # "/Game/Mod/AltUI" (the name M below is the math helper class)
BP_PATH = MOD + "/BP_AltUIFlight"
ANIM = MOD + "/A_JF_Hang"
HANG = ANIM

MGR = MOD + "/BP_AltUIManager"; MGR_CLASS = MGR + ".BP_AltUIManager_C"
FOOTIK = MOD + "/BP_AltUIFootIK"; FOOTIK_CLASS = FOOTIK + ".BP_AltUIFootIK_C"
BODYSCALE = bg.ABP_PATH; BS_AS = "AsABP Body Scale"  # the cast pin's name (as gen_lookat.AB_PIN)
EXT_BONES = list(eb.EXT_BONES)                      # AltUI's 19 (no pelvis)
FEMALE_SKEL = SK_FEMALE                             # noqa: F405  (bpdsl)
KNOCKDOWN = "Female_KnockDown"                      # the game's montage name (/Game/Project/Character/Jodi/Montages/Female_KnockDown)

E_SKM = "/Script/Engine.SkeletalMeshComponent"; E_ANIMI = "/Script/Engine.AnimInstance"; E_NAV = "/Script/Engine.NavMovementComponent"
E_CAPS = "/Script/Engine.CapsuleComponent"; E_ACOMP = "/Script/Engine.ActorComponent"; E_CMC = "/Script/Engine.CharacterMovementComponent"
E_CHAR = "/Script/Engine.Character"; E_SKINNED = "/Script/Engine.SkinnedMeshComponent"
ROT = "struct:/Script/CoreUObject.Rotator"; VEC = "struct:/Script/CoreUObject.Vector"
ZR = "(Pitch=0.0,Yaw=0.0,Roll=0.0)"           # never (P=,Y=,R=): Unreal drops it silently (SCOOTER_RULES A7)


def cls(path): return "%s.%s_C" % (path, path.rsplit("/", 1)[1])
def obj(path): return "%s.%s" % (path, path.rsplit("/", 1)[1])
def vec(x, y, z): return "(X=%r,Y=%r,Z=%r)" % (float(x), float(y), float(z))


class M:
    """m("id", "Fn", A=..., B=...) -> "@id.ReturnValue" for KismetMathLibrary calls (pure)."""
    def __init__(self, g): self.g = g

    def __call__(self, id, f, **inp):
        self.g.call(id, K_MATH, f, inp=inp); return "@%s.ReturnValue" % id


def getv(g, id, var):
    g.get(id, var); return "@%s.%s" % (id, var)


def comp(g, id, who, name, owner_cls="/Script/Engine.Character"):
    """Pure: a component variable of an object (who = pin ref)."""
    g.get(id, name, cls=owner_cls); g.link(who[1:], id + ".self"); return "@%s.%s" % (id, name)
