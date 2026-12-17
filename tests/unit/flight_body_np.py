"""Round 4: her real skin in any pose of the model, in numpy (build\\flight_body_np.npz, made by preview\\export_body.py). For floor and contact questions in the tests.
  low(o) -> {"foot_l": cm above her standing soles' level, ..., "all": the lowest of all}     (o = flight_model.outputs + optional "drop")"""
import os
import numpy as np
import flight_ext as E

_D = dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flight_body_np.npz"))); CH = [str(x) for x in _D["chain"]]; PAR = _D["parent"]; W = _D["w"]
PART = W.argmax(1); VI, VH, JI, JH = _D["v_idle"], _D["v_hang"], _D["j_idle"], _D["j_hang"]; _IX = [np.nonzero(W[:, b] > 0.001)[0] for b in range(len(CH))]


def skin(o):
    """Every kept skin point (component space, cm) in the pose the model's outputs give."""
    h = min(1.0, max(0.0, o["hang"])); V = VI + (VH - VI) * h; J = JI + (JH - JI) * h; e = E.ext_rotators(o); a = min(1.0, max(0.0, o["alpha"]))
    R = [None] * len(CH); T = [None] * len(CH)
    H = E.ue_matrix(o.get("hip_roll", 0.0), 0.0, o.get("hip_pitch", 0.0)); R[0] = np.eye(3); T[0] = np.zeros(3)
    for b in range(1, len(CH)):
        p = int(PAR[b]); q = e[CH[b]]; r = E.ue_matrix(*q) if a > 0.999 else _part(E.ue_matrix(*q), a)
        j = R[p] @ J[b] + T[p]; R[b] = r @ R[p]; T[b] = j - R[b] @ J[b]
    out = np.zeros_like(V)
    for b in range(len(CH)):
        i = _IX[b]; out[i] += W[i, b:b + 1] * (V[i] @ R[b].T + T[b])
    c = J[0]; return (out - c) @ H.T + c - np.array([0.0, 0.0, o.get("drop", 0.0)])


def _part(m, a):
    """The share a of a turn (the ModifyBone node's alpha)."""
    c = np.clip((np.trace(m) - 1.0) / 2.0, -1.0, 1.0); t = np.arccos(c)
    if t < 1e-6: return np.eye(3)
    x = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]]) / (2.0 * np.sin(t)); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); t *= a
    return np.eye(3) + np.sin(t) * K + (1.0 - np.cos(t)) * K @ K


def low(o):
    z = skin(o)[:, 2]; r = {n: float(z[PART == b].min()) for b, n in enumerate(CH) if (PART == b).any()}; r["all"] = float(z.min()); return r
