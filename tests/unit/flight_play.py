"""Jodi's Flight round 3 - offline flights as BEN flies (FLIGHT_RULES R26): AltUI's Fly (speed slider 2-40 m/s, Shift x3, 4096 cm/s2, keys
along the camera) with a mouse and tapped keys, her body turning after the camera at 180 deg/s. Used by the tests and the previews.

  play(P, path, fps, sec, vmax)   one snapshot per frame: flight_model.outputs + t, x, y, z, yaw, vf / vr / vu, speed
  path(t) -> (forward, right, up, camera yaw, boost)     keys -1..1
  limb_dir(o, k)                  where a limb really points: (forward, outward, up) parts of its length, upright frame
  reversals(o, get, fps)          fast reversals (> 60 deg/s one way, then the other) per minute = what Ben calls twitching
"""
import math, random
import numpy as np
import flight_model as M
import flight_ext as E

ACC, TURN, SOLE_DROP = 4096.0, 180.0, 3.56


def ben3():
    """Ben's kept values on round 3's defaults (flight_sim.BEN)."""
    import flight_sim
    return dict(M.DEFAULTS, **flight_sim.BEN)


def _hold(t, t0, t1, v=1.0): return v if t0 < t < t1 else 0.0


def _mouse(seed=4, sec=60.0, size=9.0):
    r = random.Random(seed); t = y = 0.0; out = [(0.0, 0.0)]
    while t < sec: y += r.gauss(0.0, size); out.append((t, y)); t += r.uniform(0.08, 0.5)
    return out


_STEPS = _mouse()


def _step_yaw(t):
    y = 0.0
    for a, b in _STEPS:
        if a > t: break
        y = b
    return y


PATHS = {
    "FWD": lambda t: (_hold(t, 1, 6), 0, 0, 0.0, 0),
    "TURN": lambda t: (_hold(t, 0.5, 99), 0, 0, 0.0 if t < 3 else min(360.0, (t - 3) * 90.0), 0),
    "TURNL": lambda t: (_hold(t, 0.5, 99), 0, 0, 0.0 if t < 3 else max(-360.0, (3 - t) * 90.0), 0),
    "STRAFE": lambda t: (0, _hold(t, 1, 3.5) - _hold(t, 4, 6.5), 0, 0.0, 0),
    "BACK": lambda t: (-_hold(t, 1, 5), 0, 0, 0.0, 0),
    "RISE": lambda t: (0, 0, _hold(t, 1, 5), 0.0, 0),
    "SINK": lambda t: (0, 0, -_hold(t, 1, 5), 0.0, 0),
    "CLIMB": lambda t: (_hold(t, 1, 5), 0, _hold(t, 1, 5), 0.0, 0),
    "BOOST": lambda t: (_hold(t, 0.5, 7), 0, 0, 0.0, 1 if 2.5 < t < 4.5 else 0),
    "HANDS": lambda t: (1.0 if t % 5 < 3.6 or t % 0.6 < 0.25 else 0.0, 0, 0, _step_yaw(t), 0),
    "MOUSE": lambda t: (_hold(t, 0.5, 99), 0, 0, _step_yaw(t), 0),                                   # W held, uneven mouse
    "TAPS": lambda t: (1.0 if 0.5 < t % 4 < 2.5 or t % 0.6 < 0.25 else 0.0, 0, 0, 0.0, 0),           # W tapped
    "HOVER": lambda t: (0, 0, 0, 0.0, 0),
}


def play(P, path, fps=90, sec=8.0, vmax=2500.0, posing=0.0, model=M, knock=None, z0=1.0e6, upright=0.0, boost=True):
    f = PATHS[path] if isinstance(path, str) else path
    s = model.new_state(); model.reset(s); dt = 1.0 / fps; vx = vy = vz = yaw = x = y = 0.0; z = z0; out = []
    for i in range(int(round(sec * fps))):
        t = i * dt; fw, rt, up, cam, b = f(t)
        yaw += max(-TURN * dt, min(TURN * dt, (cam - yaw + 180.0) % 360.0 - 180.0))
        c, q = math.cos(math.radians(cam)), math.sin(math.radians(cam)); n = max(1.0, math.sqrt(fw * fw + rt * rt + up * up)); top = vmax * (3.0 if b else 1.0) / n
        ex, ey, ez = (fw * c - rt * q) * top - vx, (fw * q + rt * c) * top - vy, up * top - vz
        n = math.sqrt(ex * ex + ey * ey + ez * ez)
        if n > 0.0: g = min(1.0, ACC * dt / n); vx += ex * g; vy += ey * g; vz += ez * g
        x += vx * dt; y += vy * dt; z = max(0.0, z + vz * dt)
        inp = dict(dt=dt, vx=vx, vy=vy, vz=vz if z > 0 else 0.0, yaw=yaw, flying=1.0, posing=posing, floor_gap=z - SOLE_DROP * s.hang, knock=0.0, falling=0.0, upright=upright)
        if boost: inp.update(vmax=vmax * (3.0 if b else 1.0), shift=1.0 if b else 0.0)             # as AltUI writes MaxFlySpeed (round 4)
        if knock and abs(t - knock[0]) < dt / 2: inp["knock"] = knock[1]
        model.step(s, inp, P); o = model.outputs(s); z = max(0.0, z + o["lift"]); cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        o.update(t=t, x=x, y=y, z=z, yaw=yaw, vf=vx * cy + vy * sy, vr=vy * cy - vx * sy, vu=vz, speed=math.sqrt(vx * vx + vy * vy + vz * vz)); out.append(o)
    return out


def at(o, t): return min(o, key=lambda f: abs(f["t"] - t))


def hips_m(o): return E.ue_matrix(o.get("hip_roll", 0.0), 0.0, o.get("hip_pitch", 0.0))


def torso_m(o, e=None):
    e = e or E.ext_rotators(o); R = np.eye(3)
    for b in ("spine_01", "spine_02", "spine_03"): R = E.ue_matrix(*e[b]) @ R
    return R


def limb_dir(o, k, frame="world", lower=False):
    """frame "world" = her upright frame (hips and torso included), "torso" = as seen from her torso (arms) / hips (legs)."""
    e = E.ext_rotators(o); s = "lr"[k % 2]; R = torso_m(o, e) if k < 2 else np.eye(3); T = R
    R = E.ue_matrix(*e[("upperarm_" if k < 2 else "thigh_") + s]) @ R
    if lower: R = E.ue_matrix(*e[("lowerarm_" if k < 2 else "calf_") + s]) @ R
    R = hips_m(o) @ R if frame == "world" else T.T @ R
    d = R @ np.array([0.0, 0.0, -1.0])
    return float(d[1]), float(d[0] if s == "l" else -d[0]), float(d[2])


def joints(o):
    """Every angle Ben sees, by name (the twitch test)."""
    r = {"hips fwd": o.get("hip_pitch", 0.0), "hips side": o.get("hip_roll", 0.0), "torso fwd": o["sp_pitch"], "torso side": o["sp_roll"], "head": o["head_pitch"]}
    for k, n in enumerate(("arm L", "arm R", "leg L", "leg R")): r[n + " fwd"], r[n + " out"], r[n + " bend"] = o["uf"][k], o["us"][k], o["lf"][k]
    return r


def reversals(o, fps, t0=0.0):
    S = [joints(f) for f in o if f["t"] >= t0]; out = {}
    for c in S[0]:
        n = last = 0
        for a, b in zip(S, S[1:]):
            v = (b[c] - a[c]) * fps
            if abs(v) > 60.0:
                g = 1 if v > 0 else -1; n += last != 0 and g != last; last = g
        out[c] = n * 60.0 / (len(S) / fps)
    return out
