# From BenenG47's look-at test chip v0.3; spec internal design notes
"""Rotation helpers for bp_eval (copied from LongerGrabs' bone_axes.py: Unreal's rotation matrix and an axis-angle matrix)."""
import numpy as np


def ue_matrix(pitch, yaw, roll):
    """Unreal's FRotationTranslationMatrix (row vectors: v' = v M) as a column-vector matrix (v' = R v)."""
    p, y, r = np.radians([pitch, yaw, roll])
    sp, cp, sy, cy, sr, cr = np.sin(p), np.cos(p), np.sin(y), np.cos(y), np.sin(r), np.cos(r)
    m = np.array([[cp * cy, cp * sy, sp],
                  [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp],
                  [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]])
    return m.T


def axis_angle(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k
