"""Bone rotations for other mods: a block of ModifyBone nodes in ABP_BodyScale that AltUI itself never writes.
Per bone one node that ADDS a component-space rotation to this frame's animated bone (its children follow), all on the alpha AExt
(0 by default: the nodes are skipped). They stand behind the custom pose and in front of every other node of the ABP, so scales,
leg spacing and Foot IK act on the turned body. Parents come before their children.
A mod casts Jodi's post-process instance to ABP_BodyScale_C, writes Ext_<bone> (Rotator) and AExt (0..1), and sets AExt back to 0
when it is done. The names are an interface: they stay as they are. One writer at a time - AltUI does not arbitrate between mods.
Wish of BenenG47 (2026-11-25), for live bone sliders on Jodi during a scene of his mod.
Hands (2026-11-25): at the very end of the chain, behind Foot IK, one Two Bone IK per hand that puts the hand at Ext_HandL / R, a
place in Jodi's component space, on a weight of its own (AExt_HandL / R). The hand keeps its animated rotation, the elbow bends
in its animated plane, the arm never stretches (a target out of reach: the arm points at it)."""
ROT = "struct:/Script/CoreUObject.Rotator"; VEC = "struct:/Script/CoreUObject.Vector"
ALPHA = "AExt"
EXT_BONES = (["spine_01", "spine_02", "spine_03", "neck_01", "head"]
             + [b + s for s in ("_l", "_r") for b in ("clavicle", "upperarm", "lowerarm", "hand")]
             + [b + s for s in ("_l", "_r") for b in ("thigh", "calf", "foot")])


def var_name(bone): return "Ext_" + bone


HANDS = [("hand_l", "lowerarm_l", "Ext_HandL", "AExt_HandL"), ("hand_r", "lowerarm_r", "Ext_HandR", "AExt_HandR")]   # bone, joint, target, weight
ABP_VARS = ([(ALPHA, "float", "0.0")] + [(var_name(b), ROT, "(P=0,Y=0,R=0)") for b in EXT_BONES]
            + [(v, VEC, "(X=0,Y=0,Z=0)") for _, _, v, _ in HANDS] + [(a, "float", "0.0") for _, _, _, a in HANDS])


def abp_nodes():
    return [{"bone": b, "kind": "rotate", "var": var_name(b), "alpha_var": ALPHA} for b in EXT_BONES]


def hand_nodes():
    return [{"bone": b, "kind": "twoboneik", "joint_bone": j, "var": v, "alpha_var": a, "effector_space": "component"} for b, j, v, a in HANDS]
