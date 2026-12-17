# From BenenG47's Jodi's Flight v0.08; spec internal design notes
"""Jodi's Flight - the model's angles (flight_model.outputs) -> AltUI's 19 Ext_<bone> rotators (pitch, yaw, roll).

AltUI (ABP_BodyScale, GRABS_RULES R53 / R71): ModifyBone, Rotation Additive, Component space, weight AExt; applied PARENT FIRST (spine ->
head, clavicle -> upperarm -> lowerarm -> hand, thigh -> calf -> foot - LongerGrabs' tested assumption since v0.10). UE mesh space: she
faces +Y, her right = -X, up = +Z. Directions as LongerGrabs' bone_axes.slider_rotator: a bone's "f" = its top / far end tips forward,
"s" = to her right; limbs hang down, so their rotator is (pitch, yaw, roll) = (-s, 0, -f), the trunk's (s, 0, f).
A lower segment (lowerarm / calf) and the foot bend RELATIVE to their parent: their component-space rotator is the relative turn
conjugated by what the parent chain already turned (R_chain x R_rel x R_chain^T), so the elbow / knee stays in the limb's own plane.
ROUND 3 (P35): the ARM angles count from her torso: the upper arm's turn is conjugated by the whole torso turn T = (sp_roll, 0, sp_pitch)
(one matrix; the spine's split over three bones differs from it by under 1 deg at her 5 / 8 deg curve, 3 deg at 40 / 20). Legs hang from the hips - as before.
AExt carries the blend weight (the writer sets AExt = alpha); these are the full angles. Used by the preview (Task 4) and is the
reference for the Blueprint writer (Task 5).
"""
import numpy as np

BONES = ("spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r",
         "lowerarm_l", "lowerarm_r", "hand_l", "hand_r", "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r")
LEAN_SPLIT = (("spine_01", 0.4), ("spine_02", 0.35), ("spine_03", 0.25))      # how a lean is shared (the scooter's split)
HEAD_SPLIT = (("neck_01", 0.5), ("head", 0.5))
LIMBS = (("upperarm", "lowerarm", None), ("upperarm", "lowerarm", None), ("thigh", "calf", "foot"), ("thigh", "calf", "foot"))


def ue_matrix(pitch, yaw, roll):
    """Unreal's FRotationTranslationMatrix as a column-vector matrix (v' = R v) - LongerGrabs bone_axes.ue_matrix."""
    p, y, r = np.radians([pitch, yaw, roll])
    sp, cp, sy, cy, sr, cr = np.sin(p), np.cos(p), np.sin(y), np.cos(y), np.sin(r), np.cos(r)
    m = np.array([[cp * cy, cp * sy, sp],
                  [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp],
                  [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]])
    return m.T


def rotator(m):
    """The (pitch, yaw, roll) of a column-vector rotation matrix (inverse of ue_matrix)."""
    pitch = np.degrees(np.arcsin(np.clip(m[2, 0], -1.0, 1.0)))
    yaw = np.degrees(np.arctan2(m[1, 0], m[0, 0]))
    roll = np.degrees(np.arctan2(-m[2, 1], m[2, 2]))
    return (float(pitch), float(yaw), float(roll))


def limb_m(f, s_right):
    return ue_matrix(-s_right, 0.0, -f)


def ext_rotators(o):
    out = {b: (0.0, 0.0, 0.0) for b in BONES}
    for b, w in LEAN_SPLIT: out[b] = (o["sp_roll"] * w, 0.0, o["sp_pitch"] * w)
    for b, w in HEAD_SPLIT: out[b] = (o["head_roll"] * w, 0.0, o["head_pitch"] * w)
    T = ue_matrix(o["sp_roll"], 0.0, o["sp_pitch"])
    for k, (up, lo, ft) in enumerate(LIMBS):
        s = "l" if k % 2 == 0 else "r"; side = -1.0 if s == "l" else 1.0
        ru = limb_m(o["uf"][k], side * o["us"][k])
        rrel = limb_m(o["lf"][k], side * o["ls"][k])
        if k < 2:
            # total = T R_u (torso first, the arm's own turn inside it); additive, parent first: the bone's own rotator = T R_u T^-1
            rtot = T @ ru; out[up + "_" + s] = rotator(rtot @ T.T); out[lo + "_" + s] = rotator(rtot @ rrel @ rtot.T); continue
        out[up + "_" + s] = rotator(ru)
        out[lo + "_" + s] = rotator(ru @ rrel @ ru.T)
        if ft:
            chain = ru @ rrel
            out[ft + "_" + s] = rotator(chain @ limb_m(-o["toe"][k - 2], 0.0) @ chain.T)
    return out
