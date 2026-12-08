"""Custom poses (a ragdoll pose played on Jodi): the bones a pose turns, shared by ABP_BodyScale (gen_bodyscale.py) and the manager.
Body, fingers, lids and the twist bones of Female_Skeleton - no physics bones (Breast_*, Hip_*), no helpers (Prop_*, *Weight_*,
*Size_*, Morph_Waist, Cam, Bag), no Mouth, no root. Parents come before their children (a node reads its parent's result).
Per bone one ModifyBone node that replaces the local rotation (pelvis: component space, plus its position), all on the alpha APose;
they stand in front of every other node of the ABP, so scales, leg spacing and Foot IK act on the posed body.
Spec: internal design notes"""
ROT = "struct:/Script/CoreUObject.Rotator"; VEC = "struct:/Script/CoreUObject.Vector"
ALPHA = "APose"; PELVIS_VAR = "PosePelvis"
_FINGERS = ["thumb", "index", "middle", "ring", "pinky"]


def _arm(s):
    out = [("clavicle_" + s, "spine_03"), ("upperarm_" + s, "clavicle_" + s), ("upperarm_twist_01_" + s, "upperarm_" + s),
           ("lowerarm_" + s, "upperarm_" + s), ("lowerarm_twist_01_" + s, "lowerarm_" + s), ("hand_" + s, "lowerarm_" + s)]
    for f in _FINGERS:
        out += [("%s_01_%s" % (f, s), "hand_" + s), ("%s_02_%s" % (f, s), "%s_01_%s" % (f, s)), ("%s_03_%s" % (f, s), "%s_02_%s" % (f, s))]
    return out


def _leg(s):
    return [("thigh_" + s, "pelvis"), ("thigh_twist_01_" + s, "thigh_" + s), ("calf_" + s, "thigh_" + s), ("calf_twist_01_" + s, "calf_" + s),
            ("foot_" + s, "calf_" + s), ("ball_" + s, "foot_" + s)]


POSE_BONES = ([("pelvis", None), ("spine_01", "pelvis"), ("spine_02", "spine_01"), ("spine_03", "spine_02")] + _arm("l") + _arm("r")
              + [("neck_01", "spine_03"), ("head", "neck_01"), ("Eye_L", "head"), ("Eye_R", "head")] + _leg("l") + _leg("r"))
BONE_NAMES = [b for b, _ in POSE_BONES]


def var_name(bone): return "Pose_" + bone


ABP_VARS = [(ALPHA, "float", "0.0"), (PELVIS_VAR, VEC, "(X=0,Y=0,Z=0)")] + [(var_name(b), ROT, "(P=0,Y=0,R=0)") for b in BONE_NAMES]


def abp_nodes():
    n = [{"bone": "pelvis", "kind": "pose_translate", "var": PELVIS_VAR, "alpha_var": ALPHA},
         {"bone": "pelvis", "kind": "pose_rotate", "space": "component", "var": var_name("pelvis"), "alpha_var": ALPHA}]
    return n + [{"bone": b, "kind": "pose_rotate", "space": "parent", "var": var_name(b), "alpha_var": ALPHA} for b in BONE_NAMES[1:]]
