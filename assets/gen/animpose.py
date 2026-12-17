"""Animated custom poses (internal design notes): the reference the Blueprint follows -
checking a recording, where in it a moment lies, which column of the recording feeds which pose bone, the blend of two frames.
Rotators are (pitch, yaw, roll) in degrees; the recording is frame by frame (all bones of frame 0, then frame 1 ...)."""
import math

MAX_SECONDS = 60.0


def MAX_FRAMES(rate):
    return int(rate * MAX_SECONDS) + 1


def validate(bones, rot, frames, rate, root_rots, root_heights, root_shift):
    n = max(frames, 1)
    if len(rot) != n * len(bones): return 1
    if frames > 1 and rate <= 0: return 2
    if frames > 1 and frames > MAX_FRAMES(rate): return 3
    for track in (root_rots, root_heights, root_shift):
        if len(track) not in (0, n): return 4
    return 0


def frame_pos(t, frames, rate, loop):
    p = t * rate
    if loop:
        p = math.fmod(p, frames)
        i = int(math.floor(p)); return i, (i + 1) % frames, p - i
    p = min(p, frames - 1); i = int(math.floor(p)); return i, min(i + 1, frames - 1), p - i


def columns(pose_bones, bones):
    low = [b.lower() for b in bones]
    return [low.index(b.lower()) if b.lower() in low else -1 for b in pose_bones]


def _norm(d):
    d = math.fmod(d + 180.0, 360.0)
    return (d + 360.0 if d < 0 else d) - 180.0


def lerp_rot(r0, r1, a):
    return tuple(v0 + _norm(v1 - v0) * a for v0, v1 in zip(r0, r1))


def sample(rot, nb, col, i, j, a):
    return lerp_rot(rot[i * nb + col], rot[j * nb + col], a)
