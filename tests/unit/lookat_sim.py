"""lookat_sim - the driver's maths for "Jodi looks at the camera", in Python (plan Task 1).

The generated Blueprint (gen_lookat.py) is tested against these functions. Angles in degrees: yaw + = her right, pitch + = up.

Frames (ledger T0-1, T1-1): the caller gives the camera direction `cam` and the head as the pose / game left it `pose_head`,
both as (yaw, pitch) in the REFERENCE frame:
  "body" reference = the pelvis's facing (play: replaces the game's aim offset - the head lands on target whatever the game
                     turned above the pelvis);
  "pose" reference = the pose's own head, so pose_head = (0, 0) and the turn is added on top of the pose.
`step` returns the additive head turn (head_yaw / head_pitch, on top of pose_head) and the final eye angles relative to
the actual head (eye_side / eye_up), the lid angle and the four eye morph values.
"""
import math

import numpy as np

DEFAULTS = {
    # cone
    "Cone": 120.0, "ConeMargin": 30.0, "MinDist": 0.0, "MaxDist": 350.0, "CheckRate": 8.0,
    # head
    "HeadShare": 85.0, "NeckShare": 40.0, "SpineShare": 25.0, "HeadYawMax": 75.0, "HeadUpMax": 60.0, "HeadDownMax": 60.0,
    # eyes (full morph at 25 deg side / 20 deg up: rag_detail.py)
    "EyeSideMax": 25.0, "EyeUpMax": 15.0, "EyeDownMax": 15.0,
    # timing
    "EyeSpeed": 15.0, "HeadSpeed": 4.0, "NoticeDelay": 0.25, "FadeTime": 1.0,
    # alive
    "SaccadeSize": 3.5, "SaccadeMin": 0.1, "SaccadeMax": 1.0, "GlanceMin": 8.0, "GlanceMax": 16.0, "GlanceFor": 1.5,
    "GlanceSize": 33.0, "BlinkJump": 12.0,
    # lids (fraction of the 40 deg full lid close at full gaze down / up)
    "LidDown": 0.35, "LidUp": 0.10,
    "FirstPersonDist": 25.0,
    # toggles (1 on / 0 off)
    "On": 1, "Play": 1, "Moving": 1, "Panel": 1, "FreeCam": 1, "Photo": 1, "RagCam": 1, "Poses": 1, "Closeup": 1,
    "Saccades": 1, "Glances": 1, "BlinkOnJump": 1, "Debug": 0,
    # head reference per situation: 0 = Body (pelvis), 1 = Pose's head
    "HeadFromPlay": 0, "HeadFromPanel": 0, "HeadFromFreeCam": 0, "HeadFromPhoto": 0, "HeadFromRagCam": 0, "HeadFromCloseup": 0,
    # v0.2: gaze morph angles MEASURED on the chip's mesh (LOOKAT_RULES A7: AltUI's 25 / 20 were never measured), Follow strength,
    # reactions, tilt, boldness (the random parts - smile chance, tilt side, boldness - are checked on lookat_model only)
    "GazeLeftDeg": 35.15, "GazeRightDeg": 36.45, "GazeUpDeg": 25.0, "GazeDownDeg": 24.8, "FollowStrength": 100.0,
    "NoticeBlink": 1, "NoticeSmile": 1, "SmileAmount": 20.0, "SmileIn": 0.3, "SmileHold": 1.5, "SmileOut": 0.8,
    "SmileChance": 70.0, "NoticeCooldown": 10.0, "Tilt": 1, "TiltDeg": 15.5, "TiltAfter": 5.0, "TiltIn": 1.0,
    "Boldness": 50.0, "ShyDown": 30.0,
    # v0.3 (Ben's values of 2026-12-12 are the defaults above): her Scoot, the arms' share of the chest turn
    "Scoot": 1, "ArmFollow": 0.0,
    "Flying": 0,     # Ben 2026-12-13: off, a flight stays a flight
}
SITUATIONS = ["Play", "Moving", "Panel", "FreeCam", "Photo", "RagCam", "Poses", "Closeup", "Scoot", "Flying"]
LID_DEG, BLINK_TIME = 40.0, 0.15
EYE_MORPHS = ("Face_Eye2Right", "Face_Eye2Left", "Face_Eye2Up", "Face_Eye2Down")


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def gaze_angles(head_rot, eyes, target):
    """(side, up) of `target` seen from `eyes` in the head bone frame (+Y forward, +X up, +Z her right; head_rot = 3x3, its
    columns the bone axes in world space) - AltUI's Gaze From Target, unclamped, in degrees."""
    l = np.asarray(head_rot).T @ (np.asarray(target, float) - np.asarray(eyes, float))
    return math.degrees(math.atan2(l[2], l[1])), math.degrees(math.atan2(l[0], math.hypot(l[1], l[2])))


def in_cone(face_fwd, to_cam, was_in, p):
    """Camera inside the cone around `face_fwd`: enter below Cone, leave above Cone + ConeMargin; MinDist..MaxDist."""
    d = float(np.linalg.norm(to_cam))
    if d < p["MinDist"] or d > p["MaxDist"]:
        return False
    c = float(np.dot(face_fwd, to_cam)) / (float(np.linalg.norm(face_fwd)) * d)
    return c >= math.cos(math.radians(p["Cone"] + (p["ConeMargin"] if was_in else 0.0)))


def _split_axis(a, share, head_lo, head_hi, eye_lo, eye_hi):
    h = share * a
    e = a - h
    if e > eye_hi: h = a - eye_hi
    elif e < eye_lo: h = a - eye_lo
    h = clamp(h, head_lo, head_hi)
    return h, clamp(a - h, eye_lo, eye_hi)


def split(side, up, p):
    """Total angle to the camera -> head part (its share + what the eyes cannot reach, within the head limits) + eye part.
    v0.2 Follow strength scales the share and the head limits (capped at 90 / 70 / 70 deg, never below the limits set)."""
    fs = p["FollowStrength"] / 100.0
    s = min(1.0, p["HeadShare"] / 100.0 * fs)
    hym = min(p["HeadYawMax"] * fs, max(p["HeadYawMax"], 90.0))
    hum = min(p["HeadUpMax"] * fs, max(p["HeadUpMax"], 70.0))
    hdm = min(p["HeadDownMax"] * fs, max(p["HeadDownMax"], 70.0))
    hy, ey = _split_axis(side, s, -hym, hym, -p["EyeSideMax"], p["EyeSideMax"])
    hp, ep = _split_axis(up, s, -hdm, hum, -p["EyeDownMax"], p["EyeUpMax"])
    return {"head_yaw": hy, "head_pitch": hp, "eye_side": ey, "eye_up": ep}


def head_rotations(head_yaw, head_pitch, p):
    """The head turn over the bones: SpineShare % on spine_03, NeckShare % of the rest on neck_01, the rest on head."""
    sp = p["SpineShare"] / 100.0
    nk = (1.0 - sp) * p["NeckShare"] / 100.0
    hd = 1.0 - sp - nk
    return {b: (head_yaw * f, head_pitch * f) for b, f in (("spine_03", sp), ("neck_01", nk), ("head", hd))}


def lids(eye_up, p, blink=False):
    """Lid angle (+ lowers): LidDown of the full close at full gaze down, LidUp lifts at full gaze up; blink = closed."""
    if blink:
        return LID_DEG
    if eye_up < 0:
        return p["LidDown"] * LID_DEG * (-eye_up / p["EyeDownMax"])
    return -p["LidUp"] * LID_DEG * (eye_up / p["EyeUpMax"])


def eye_morphs(side, up, p):
    """Final eye angles -> the four gaze morphs (0..1 each), full morph = the measured Gaze*Deg of that direction (A7)."""
    return {"Face_Eye2Right": clamp(side / p["GazeRightDeg"], 0.0, 1.0), "Face_Eye2Left": clamp(-side / p["GazeLeftDeg"], 0.0, 1.0),
            "Face_Eye2Up": clamp(up / p["GazeUpDeg"], 0.0, 1.0), "Face_Eye2Down": clamp(-up / p["GazeDownDeg"], 0.0, 1.0)}


def situation(s, p):
    """(allowed, reference): any applicable situation switched off -> not allowed; a playing pose -> "pose" reference,
    else the HeadFrom choice of the leading camera situation (close-up > photo > free cam > ragdolls cam > panel > play)."""
    if not p["On"] or s["first_person"] or s["hidden"] or s["cutscene"] or s["dead"] or s.get("aiming"):
        return False, "body"
    photo = s["photo"] or s["cam_mode"] == 2
    cams = [("Closeup", s["closeup"]), ("Photo", photo), ("FreeCam", s["cam_mode"] == 1), ("RagCam", s["cam_mode"] == 3),
            ("Panel", s["panel"])]
    applicable = [k for k, on in cams if on]
    lead = applicable[0] if applicable else "Play"
    if not applicable:
        applicable.append("Scoot" if s.get("riding") else "Flying" if s.get("flying") else "Play")
    elif s.get("riding"): applicable.append("Scoot")
    elif s.get("flying"): applicable.append("Flying")
    if s["pose"]: applicable.append("Poses")
    if s["moving"] and not s.get("riding") and not s.get("flying"): applicable.append("Moving")
    allowed = all(p[k] for k in applicable)
    ref = "pose" if s["pose"] else ("pose" if p["HeadFrom" + lead] else "body")
    return allowed, ref


def _dir(yaw, pitch):
    y, q = math.radians(yaw), math.radians(pitch)
    return np.array([math.cos(q) * math.cos(y), math.cos(q) * math.sin(y), math.sin(q)])


def new_state(seed=0):
    return {"mode": "idle", "t": 0.0, "h": [0.0, 0.0], "e": [0.0, 0.0], "g": [0.0, 0.0], "h0": [0.0, 0.0], "e0": [0.0, 0.0], "inside": False,
            "rng": np.random.default_rng(seed), "sacc": (0.0, 0.0), "sacc_next": None, "glance_next": None, "glance_t": -1.0,
            "glance_dir": 1.0, "blink_t": 0.0, "last_et": None, "notice_cd": 0.0, "side": 0.0}


def _rest(face, p):
    """AltUI's Face tab gaze (Right - Left, Up - Down morph values) -> degrees, with the same measured angles (A7, R12)."""
    return [face[0] * (p["GazeRightDeg"] if face[0] > 0 else p["GazeLeftDeg"]),
            face[1] * (p["GazeUpDeg"] if face[1] > 0 else p["GazeDownDeg"])]


def _smooth(v, t, k):
    return v + (t - v) * min(1.0, k)


def step(st, inp, dt, p):
    """One frame. inp: allowed, cam (yaw, pitch), pose_head (yaw, pitch), dist (cm), face (Face tab gaze -1..1 side, up).
    Modes: idle (rest, low-rate checks) -> notice (NoticeDelay, nothing moves) -> active -> fading (linear over FadeTime)."""
    master = bool(p["On"]) and any(p[k] for k in SITUATIONS)
    rest = _rest(inp["face"], p)
    ph = inp["pose_head"]
    cone = inp.get("cone", ph)                                  # review F1: the cone's centre (default: the reference head)
    st["inside"] = master and in_cone(_dir(*cone), _dir(*inp["cam"]) * inp["dist"], st["inside"], p)
    want = master and inp["allowed"] and st["inside"]
    rng = st["rng"]
    if st["notice_cd"] > 0:
        st["notice_cd"] -= dt
    if want:
        if st["mode"] == "idle":
            st["mode"], st["t"] = "notice", 0.0
        elif st["mode"] == "fading":
            st["mode"] = "active"
            st["g"] = [st["h"][i] + st["e"][i] for i in (0, 1)]
    elif st["mode"] in ("active", "fading"):
        if st["mode"] == "active":
            st["mode"], st["t"], st["h0"], st["e0"] = "fading", 0.0, list(st["h"]), list(st["e"])
    elif st["mode"] == "notice":
        st["mode"] = "idle"
    blink = False
    if st["mode"] == "notice":
        st["t"] += dt
        if st["t"] >= p["NoticeDelay"] - 1e-9:
            st["mode"] = "active"
            st["sacc_next"] = rng.uniform(p["SaccadeMin"], p["SaccadeMax"]); st["sacc"] = (0.0, 0.0)
            st["glance_next"] = rng.uniform(p["GlanceMin"], p["GlanceMax"]); st["glance_t"] = -1.0
            st["last_et"] = None
            st["g"] = [st["h"][i] + st["e"][i] for i in (0, 1)]   # = the Face tab gaze: the eyes start where they are
            if st["notice_cd"] <= 0:                              # v0.2 notice blink (the smile is checked on lookat_model)
                if p["NoticeBlink"]:
                    st["blink_t"] = BLINK_TIME
                st["notice_cd"] = p["NoticeCooldown"]
    if st["mode"] == "active":
        # alive: saccade and glance timers
        if p["Saccades"]:
            st["sacc_next"] -= dt
            if st["sacc_next"] <= 0:
                a, r = rng.uniform(0, 2 * math.pi), p["SaccadeSize"] * math.sqrt(rng.uniform(0, 1))
                st["sacc"] = (r * math.cos(a), r * math.sin(a))
                st["sacc_next"] = rng.uniform(p["SaccadeMin"], p["SaccadeMax"])
        else:
            st["sacc"] = (0.0, 0.0)
        g_off = 0.0
        if p["Glances"]:
            if st["glance_t"] >= 0:
                st["glance_t"] += dt
                if st["glance_t"] >= p["GlanceFor"] - 1e-9:
                    st["glance_t"] = -1.0; st["glance_next"] = rng.uniform(p["GlanceMin"], p["GlanceMax"])
            else:
                st["glance_next"] -= dt
                if st["glance_next"] <= 0:
                    st["glance_t"] = 0.0; st["glance_dir"] = 1.0 if rng.uniform() < 0.5 else -1.0
            if st["glance_t"] >= 0:
                g_off = st["glance_dir"] * p["GlanceSize"]
        cyaw = inp["cam"][0]                                    # v0.3 (K19): the side she is on is kept within 20 deg of straight behind
        if abs(cyaw) <= 160.0 or st["side"] == 0.0: st["side"] = 1.0 if cyaw >= 0 else -1.0
        if st["side"] * cyaw < 0: cyaw += 360.0 * st["side"]
        cam = (cyaw + g_off, inp["cam"][1])
        sp = split(cam[0], cam[1], p)
        ht = [sp["head_yaw"] - ph[0], sp["head_pitch"] - ph[1]]
        # the gaze (head + eyes, relative to the pose's head) moves at EyeSpeed; the eyes are gaze minus head, so they make
        # up for the slower head (ruling T1-2: no overshoot of the total gaze)
        gt = [sp["head_yaw"] + sp["eye_side"] - ph[0], sp["head_pitch"] + sp["eye_up"] - ph[1]]
        if st["last_et"] is not None and p["BlinkOnJump"] and math.hypot(gt[0] - st["last_et"][0], gt[1] - st["last_et"][1]) > p["BlinkJump"]:
            st["blink_t"] = BLINK_TIME
        st["last_et"] = gt
        h_prev = list(st["h"])
        st["h"] = [_smooth(st["h"][i], ht[i], p["HeadSpeed"] * dt) for i in (0, 1)]
        if inp.get("eye_cam") is not None:
            # ruling T2-5: the camera as seen from the real (turned) head - the head turn moves the eyes, so cam - head
            # overshoots; the eyes aim at what they really see (closed loop). Ruling T3-10: the GAZE (eye_cam + the head turn it
            # was measured with) eases at EyeSpeed and the eyes = gaze - the head as it is now, so they make up for the head at
            # once (no drift while the head turns, no overshoot)
            ec = list(inp["eye_cam"])
            if abs(cyaw) > 90.0 and st["side"] * ec[0] < -90.0: ec[0] += 360.0 * st["side"]
            tgt = [ec[0] + h_prev[0] + g_off + st["sacc"][0], ec[1] + h_prev[1] + st["sacc"][1]]
            st["g"] = [_smooth(st["g"][i], tgt[i], p["EyeSpeed"] * dt) for i in (0, 1)]
            st["e"] = [clamp(st["g"][0] - st["h"][0], -p["EyeSideMax"], p["EyeSideMax"]),
                       clamp(st["g"][1] - st["h"][1], -p["EyeDownMax"], p["EyeUpMax"])]
            st["g"] = [st["h"][i] + st["e"][i] for i in (0, 1)]
        else:
            tgt = [gt[0] + st["sacc"][0], gt[1] + st["sacc"][1]]
            st["g"] = [_smooth(st["g"][i], tgt[i], p["EyeSpeed"] * dt) for i in (0, 1)]
            st["e"] = [clamp(st["g"][0] - st["h"][0], -p["EyeSideMax"], p["EyeSideMax"]),
                       clamp(st["g"][1] - st["h"][1], -p["EyeDownMax"], p["EyeUpMax"])]
    elif st["mode"] == "fading":
        st["t"] += dt
        f = max(0.0, 1.0 - st["t"] / p["FadeTime"])
        st["h"] = [v * f for v in st["h0"]]
        st["e"] = [rest[i] + (st["e0"][i] - rest[i]) * f for i in (0, 1)]
        if f <= 0.0:
            st["mode"] = "idle"
    if st["mode"] in ("idle", "notice"):
        st["h"], st["e"] = [0.0, 0.0], list(rest)
        st["sacc"], st["glance_t"], st["last_et"] = (0.0, 0.0), -1.0, None
    if st["blink_t"] > 0:
        blink = True; st["blink_t"] -= dt
    mode = "off" if not master else ("active" if st["mode"] in ("active", "fading") else "idle")
    return {"head_yaw": st["h"][0], "head_pitch": st["h"][1], "eye_side": st["e"][0], "eye_up": st["e"][1],
            "lid": lids(st["e"][1], p, blink), "morphs": eye_morphs(st["e"][0], st["e"][1], p), "mode": mode,
            "sleep": (not master) and st["mode"] == "idle", "saccade": st["sacc"], "glance": st["glance_t"] >= 0}
