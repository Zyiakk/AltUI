"""Hold legs for other mods: a block of ModifyBone nodes in ABP_BodyScale that AltUI itself never writes.
The pelvis (component-space position and rotation) and both legs (parent-space rotations of thigh, thigh twist, calf, calf twist, foot,
ball) are REPLACED by HoldLegs_<bone> / HoldLegsPelvis on the alpha AHoldLegs (0 by default: the nodes are skipped). Unlike the custom pose
(pose_bones.py, one alpha for the whole body) only the legs and hips are held, so the upper body keeps whatever the game plays.
They stand right behind the custom pose and in front of the additive rotations for other mods (ext_bones.py), so Ext, scales, leg spacing
and Foot IK act on the held legs. Parents come before their children.
A mod casts Jodi's post-process instance to ABP_BodyScale_C, writes the variables and AHoldLegs (0..1), and sets AHoldLegs back to 0 when
it is done. The names are an interface: they stay as they are. One writer at a time.
Wish of BenenG47 (2026-12-15): Jodi's Scoot keeps her seated while the game's gun animations (fire, reload) take her upper body.
Hold upper (same wish, rounds 2 + 3): the torso (spine_01 .. spine_03), neck_01, head and the LEFT arm (clavicle to hand, twist bones
too) REPLACED in parent space by HoldUpper_<bone> on the alpha AHoldUpper, the RIGHT arm (clavicle_r to hand_r, twist bones too) by
HoldUpper_<bone> on its own alpha AHoldArmR (both 0 by default: skipped). The mod feeds them its OWN riding pose (not her finished pose),
so the block stands right after the leg hold, BEFORE Ext and the look-at: Ext (lean, head turn, arm aim) and the look-at still turn
spine_03 / neck_01 / head last (README 3.1), and the hand targets still pin the hands. Why: the game's pistol idle plays fixed
animations (no variable to swap), so the mod holds her whole upper body and lets only the right arm play the game's (aim, reload)."""
import pose_bones as pb

ROT = "struct:/Script/CoreUObject.Rotator"; VEC = "struct:/Script/CoreUObject.Vector"
ALPHA = "AHoldLegs"; PELVIS_VAR = "HoldLegsPelvis"; UPPER_ALPHA = "AHoldUpper"; ARM_R_ALPHA = "AHoldArmR"
LEG_BONES = [b for s in ("l", "r") for b, _ in pb._leg(s)]          # thigh, thigh_twist_01, calf, calf_twist_01, foot, ball per side
BONE_NAMES = ["pelvis"] + LEG_BONES
UPPER_BONES = ["spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_l", "upperarm_twist_01_l", "lowerarm_l",
               "lowerarm_twist_01_l", "hand_l"]                                   # parents first
ARM_R_BONES = ["clavicle_r", "upperarm_r", "upperarm_twist_01_r", "lowerarm_r", "lowerarm_twist_01_r", "hand_r"]   # parents first


def var_name(bone): return "HoldLegs_" + bone
def upper_var_name(bone): return "HoldUpper_" + bone


ABP_VARS = [(ALPHA, "float", "0.0"), (PELVIS_VAR, VEC, "(X=0,Y=0,Z=0)")] + [(var_name(b), ROT, "(P=0,Y=0,R=0)") for b in BONE_NAMES]
ABP_VARS += [(UPPER_ALPHA, "float", "0.0"), (ARM_R_ALPHA, "float", "0.0")] + [(upper_var_name(b), ROT, "(P=0,Y=0,R=0)") for b in UPPER_BONES + ARM_R_BONES]


def abp_nodes():
    n = [{"bone": "pelvis", "kind": "pose_translate", "var": PELVIS_VAR, "alpha_var": ALPHA},
         {"bone": "pelvis", "kind": "pose_rotate", "space": "component", "var": var_name("pelvis"), "alpha_var": ALPHA}]
    return n + [{"bone": b, "kind": "pose_rotate", "space": "parent", "var": var_name(b), "alpha_var": ALPHA} for b in LEG_BONES]


def upper_nodes():
    return ([{"bone": b, "kind": "pose_rotate", "space": "parent", "var": upper_var_name(b), "alpha_var": UPPER_ALPHA} for b in UPPER_BONES]
            + [{"bone": b, "kind": "pose_rotate", "space": "parent", "var": upper_var_name(b), "alpha_var": ARM_R_ALPHA} for b in ARM_R_BONES])
