# From BenenG47's look-at test chip v0.3; spec internal design notes
"""lookat_model - the per-frame behaviour of "Jodi looks at the camera" in RESTRICTED STYLE: py2bp compiles split_axis / cone_in /
step / situation into the driver's Look_* Blueprint functions, so the game runs exactly what tests\\test_model.py checks against
lookat_sim (plan Task 3, ruling T3-5; Jodi's Flight's route, FLIGHT_RULES R1: never hand-port the maths).

RESTRICTED STYLE (see py2bp.py): assignments / if-elif-else / return / calls; floats only in the state (flags = 1.0 / 0.0), no
None, no tuples in the state, no module constants inside compiled functions (literals, P["Key"], s.<name>, inp.get("k")); never
reassign a parameter; maths via clamp / min / max / abs / sqrt / dcos / dsin.

Angles in degrees: yaw + = her right, pitch + = up. Inputs (In_<k>, written by the driver each active frame):
  dt; allowed (bool, the situation + first person); cam_y / cam_p = the camera in the head reference frame; cone_y / cone_p = the cone's centre (the pose's head with a pose reference, 0 = her body - review F1); ph_y / ph_p = the pose's
  head (as the animation left it) in that frame (0 / 0 with the pose reference); eye_y / eye_p = the camera seen from the head AS IT
  IS (after our turn, T2-5); face_y / face_p = AltUI's Face tab gaze (deg, the eyes' rest); dist (cm); r1..r9 = random 0..1 (r8 smile chance, r9 tilt side - v0.2).
Outputs (S_o_*): hy / hp = the head turn to apply (on top of the pose's head), ey / ep = the eye angles (relative to the turned
head), lid (deg, + lowers; 40 = closed), on (1 while active or fading = write the AnimBP + morphs), and S_sleep (1 = master off and
faded out: the driver may stop ticking). S_mode: 0 idle, 1 notice, 2 active, 3 fading.
"""
import math

DEFAULTS = {
    "Cone": 120.0, "ConeMargin": 30.0, "MinDist": 0.0, "MaxDist": 350.0, "CheckRate": 8.0,
    "HeadShare": 85.0, "NeckShare": 40.0, "SpineShare": 25.0, "HeadYawMax": 75.0, "HeadUpMax": 60.0, "HeadDownMax": 60.0,
    "EyeSideMax": 25.0, "EyeUpMax": 15.0, "EyeDownMax": 15.0,
    "EyeSpeed": 15.0, "HeadSpeed": 4.0, "NoticeDelay": 0.25, "FadeTime": 1.0,
    "SaccadeSize": 3.5, "SaccadeMin": 0.1, "SaccadeMax": 1.0, "GlanceMin": 8.0, "GlanceMax": 16.0, "GlanceFor": 1.5,
    "GlanceSize": 33.0, "BlinkJump": 12.0, "LidDown": 0.35, "LidUp": 0.10, "FirstPersonDist": 25.0,
    "On": True, "Play": True, "Moving": True, "Panel": True, "FreeCam": True, "Photo": True, "RagCam": True, "Poses": True,
    "Closeup": True, "Saccades": True, "Glances": True, "BlinkOnJump": True, "Debug": False,
    "HeadFromPlay": 0.0, "HeadFromPanel": 0.0, "HeadFromFreeCam": 0.0, "HeadFromPhoto": 0.0, "HeadFromRagCam": 0.0,
    "HeadFromCloseup": 0.0,
    # v0.2 (spec 2026-12-11-...-v0.2-design.md): measured gaze angles (A7), Follow strength, reactions, tilt, boldness
    "GazeLeftDeg": 35.15, "GazeRightDeg": 36.45, "GazeUpDeg": 25.0, "GazeDownDeg": 24.8, "FollowStrength": 100.0,
    "NoticeBlink": True, "NoticeSmile": True, "SmileAmount": 20.0, "SmileIn": 0.3, "SmileHold": 1.5, "SmileOut": 0.8,
    "SmileChance": 70.0, "NoticeCooldown": 10.0, "Tilt": True, "TiltDeg": 15.5, "TiltAfter": 5.0, "TiltIn": 1.0,
    "Boldness": 50.0, "ShyDown": 30.0,
    # v0.3 (Ben's values of 2026-12-12 are the defaults above): her Scoot, the arms' share of the chest turn
    "Scoot": True, "ArmFollow": 0.0,
    # while AltUI's Fly is on (Ben 2026-12-13): off - a flight bends the same head and chest, looking on top of it looks odd
    "Flying": False,
}
BOOLS = tuple(k for k, v in DEFAULTS.items() if isinstance(v, bool))
IN_BOOLS = ("allowed", "photo", "panel", "pose", "closeup", "moving", "first_person", "hidden", "cutscene", "dead", "aiming", "riding", "flying")
STATE = ("mode", "t", "h_y", "h_p", "e_y", "e_p", "g_y", "g_p", "h0_y", "h0_p", "e0_y", "e0_p", "inside", "sacc_y", "sacc_p",
         "sacc_next", "glance_next", "glance_t", "glance_dir", "blink_t", "last_y", "last_p", "has_last",
         "o_hy", "o_hp", "o_ey", "o_ep", "o_lid", "o_on", "sleep", "allowed", "ref_pose",
         "snap", "notice_cd", "smile_t", "steady_t", "tilt", "tilt0", "tilt_side", "o_smile", "o_tilt",
         "quick", "fade_len", "fade_k", "side")


class State:
    pass


class Inp(dict):
    pass


def new_state():
    s = State()
    for k in STATE: setattr(s, k, 0.0)
    s.glance_t = -1.0; s.glance_dir = 1.0; s.smile_t = -1.0
    return s


def inputs(dt, allowed, cam, ph, eye, face, dist, rnd, cone=None):
    cone = ph if cone is None else cone                 # review F1: the cone's centre (the sim's pose_head unless told otherwise)
    d = Inp(dt=dt, allowed=bool(allowed), cam_y=cam[0], cam_p=cam[1], ph_y=ph[0], ph_p=ph[1], eye_y=eye[0], eye_p=eye[1],
            face_y=face[0], face_p=face[1], dist=dist, cone_y=cone[0], cone_p=cone[1])
    for i, r in enumerate(rnd, 1): d["r%d" % i] = r
    return d


def sit_inputs(cam_mode, **flags):
    d = Inp(cam_mode=float(cam_mode))
    for k in IN_BOOLS[1:]: d[k] = bool(flags.get(k, False))
    return d


def outputs(s):
    return {"head_yaw": s.o_hy, "head_pitch": s.o_hp, "eye_side": s.o_ey, "eye_up": s.o_ep, "lid": s.o_lid,
            "active": s.o_on > 0.5, "sleep": s.sleep > 0.5, "smile": s.o_smile, "tilt": s.o_tilt}


# maths helpers - py2bp maps these names to Blueprint nodes
def clamp(x, lo, hi): return max(lo, min(hi, x))
def dcos(a): return math.cos(math.radians(a))
def dsin(a): return math.sin(math.radians(a))
sqrt = math.sqrt


# ---------------------------------------------------------------- compiled (py2bp), in this order
def split_axis(a, share, hlo, hhi, elo, ehi):
    """Total angle -> head part (its share + what the eyes cannot reach, within the head limits) and eye part (lookat_sim.split)."""
    h = share * a
    e = a - h
    if e > ehi:
        h = a - ehi
    elif e < elo:
        h = a - elo
    h = clamp(h, hlo, hhi)
    e = clamp(a - h, elo, ehi)
    return h, e


def cone_in(cy, cp, py, pp, dist, was, P):
    """1 = the camera direction (cy, cp) is inside the cone around the head (py, pp): enter below Cone, leave above Cone +
    ConeMargin (was = 1 inside last frame); MinDist..MaxDist (lookat_sim.in_cone)."""
    c = dcos(cp) * dcos(cy) * dcos(pp) * dcos(py) + dcos(cp) * dsin(cy) * dcos(pp) * dsin(py) + dsin(cp) * dsin(pp)
    lim = P["Cone"] + P["ConeMargin"] * was
    ok = 0.0
    if dist >= P["MinDist"] and dist <= P["MaxDist"] and c >= dcos(lim):
        ok = 1.0
    return ok


def master_on(P):
    """1 when the mod may look at all (master switch and at least one situation); also used while no look-at body is worn (review F5)."""
    on = 0.0
    if P["On"] and (P["Play"] or P["Moving"] or P["Panel"] or P["FreeCam"] or P["Photo"] or P["RagCam"] or P["Poses"] or P["Closeup"] or P["Scoot"] or P["Flying"]):
        on = 1.0
    return on


def step(s, inp, P):
    """One frame (lookat_sim.step with the eyes always aimed from the real head, T2-5)."""
    dt = inp.get("dt")
    mon = master_on(P)
    master = mon > 0.5
    rest_y = inp.get("face_y")
    rest_p = inp.get("face_p")
    ins = cone_in(inp.get("cam_y"), inp.get("cam_p"), inp.get("cone_y"), inp.get("cone_p"), inp.get("dist"), s.inside, P)   # F1
    if not master:
        ins = 0.0
    s.inside = ins
    want = master and inp.get("allowed") and ins > 0.5
    if s.notice_cd > 0.0:
        s.notice_cd = s.notice_cd - dt
    # v0.2: Boldness reshapes the glances (50 = the glance sliders as they are, 100 = never, 0 = x0.25 interval, x2 long, down)
    shy = clamp((50.0 - P["Boldness"]) / 50.0, 0.0, 1.0)
    bo = clamp((P["Boldness"] - 50.0) / 50.0, 0.0, 0.99)
    gmul = (1.0 - 0.75 * shy) / (1.0 - bo)
    gfor = P["GlanceFor"] * (1.0 + shy)
    gon = P["Glances"] and P["Boldness"] < 99.5
    if s.snap > 0.5:
        # v0.2: cutscene / dead / hidden -> the look ends in this frame, no fade
        want = False
        s.mode = 0.0
        s.blink_t = 0.0
        s.smile_t = -1.0
        s.tilt = 0.0
    if want:
        if s.mode < 0.5:
            s.mode = 1.0
            s.t = 0.0
        elif s.mode > 2.5:
            s.mode = 2.0
            s.g_y = s.h_y + s.e_y
            s.g_p = s.h_p + s.e_p
    else:
        if s.mode > 1.5 and s.mode < 2.5:
            s.mode = 3.0
            s.t = 0.0
            s.h0_y = s.h_y
            s.h0_p = s.h_p
            s.e0_y = s.e_y
            s.e0_p = s.e_p
            s.tilt0 = s.tilt
            s.fade_k = 1.0
            s.fade_len = P["FadeTime"]
            if s.quick > 0.5:
                s.fade_len = min(0.2, P["FadeTime"])
        elif s.mode > 2.5 and s.quick > 0.5 and s.fade_len > 0.2:
            # v0.3: she starts aiming while a slow look-away runs -> the rest of it in 0.2 s, from where it is
            s.fade_k = s.fade_k * max(0.0, 1.0 - s.t / max(s.fade_len, 0.001))
            s.fade_len = 0.2
            s.t = 0.0
            s.h0_y = s.h_y
            s.h0_p = s.h_p
            s.e0_y = s.e_y
            s.e0_p = s.e_p
            s.tilt0 = s.tilt
        elif s.mode > 0.5 and s.mode < 1.5:
            s.mode = 0.0
    fadef = 1.0
    if s.mode > 0.5 and s.mode < 1.5:
        s.t = s.t + dt
        if s.t >= P["NoticeDelay"] - 0.000000001:
            s.mode = 2.0
            s.sacc_next = P["SaccadeMin"] + inp.get("r1") * (P["SaccadeMax"] - P["SaccadeMin"])
            s.sacc_y = 0.0
            s.sacc_p = 0.0
            s.glance_next = (P["GlanceMin"] + inp.get("r2") * (P["GlanceMax"] - P["GlanceMin"])) * gmul
            s.glance_t = -1.0
            s.has_last = 0.0
            s.g_y = s.h_y + s.e_y
            s.g_p = s.h_p + s.e_p
            s.steady_t = 0.0
            s.tilt_side = 0.0
            if s.notice_cd <= 0.0:
                # v0.2 notice reaction: a soft blink + (by chance) a small smile, at most once per NoticeCooldown
                if P["NoticeBlink"]:
                    s.blink_t = 0.15
                if P["NoticeSmile"] and inp.get("r8") < P["SmileChance"] * 0.01:
                    s.smile_t = 0.0
                s.notice_cd = P["NoticeCooldown"]
    if s.mode > 1.5 and s.mode < 2.5:
        if P["Saccades"]:
            s.sacc_next = s.sacc_next - dt
            if s.sacc_next <= 0.0:
                ang = inp.get("r3") * 360.0
                rad = P["SaccadeSize"] * sqrt(inp.get("r4"))
                s.sacc_y = rad * dcos(ang)
                s.sacc_p = rad * dsin(ang)
                s.sacc_next = P["SaccadeMin"] + inp.get("r5") * (P["SaccadeMax"] - P["SaccadeMin"])
        else:
            s.sacc_y = 0.0
            s.sacc_p = 0.0
        goff = 0.0
        goffp = 0.0
        if gon:
            if s.glance_t >= 0.0:
                s.glance_t = s.glance_t + dt
                if s.glance_t >= gfor - 0.000000001:
                    s.glance_t = -1.0
                    s.glance_next = (P["GlanceMin"] + inp.get("r6") * (P["GlanceMax"] - P["GlanceMin"])) * gmul
            else:
                s.glance_next = s.glance_next - dt
                if s.glance_next <= 0.0:
                    s.glance_t = 0.0
                    s.glance_dir = 1.0 if inp.get("r7") < 0.5 else -1.0
            if s.glance_t >= 0.0:
                goff = s.glance_dir * P["GlanceSize"]
                goffp = 0.0 - shy * P["ShyDown"]
        else:
            s.glance_t = -1.0
        # v0.3 (A8, K19): nearly behind her, left and right are the same place (+-180) - she keeps the side she is on until the camera is
        # 20 deg clear on the other one, else her head swings over at each small movement
        camy = inp.get("cam_y")
        if abs(camy) <= 160.0 or s.side == 0.0:
            s.side = 1.0 if camy >= 0.0 else -1.0
        if s.side * camy < 0.0:
            camy = camy + s.side * 360.0
        eyey = inp.get("eye_y")
        if abs(camy) > 90.0 and s.side * eyey < -90.0:
            eyey = eyey + s.side * 360.0
        cy = camy + goff
        cp = inp.get("cam_p") + goffp
        # v0.2 Follow strength: scales the head share and the head limits (capped at 90 / 70 / 70 deg, never below the limits set)
        fs = P["FollowStrength"] * 0.01
        sh = min(1.0, P["HeadShare"] * 0.01 * fs)
        hym = min(P["HeadYawMax"] * fs, max(P["HeadYawMax"], 90.0))
        hum = min(P["HeadUpMax"] * fs, max(P["HeadUpMax"], 70.0))
        hdm = min(P["HeadDownMax"] * fs, max(P["HeadDownMax"], 70.0))
        hy, ey = split_axis(cy, sh, 0.0 - hym, hym, 0.0 - P["EyeSideMax"], P["EyeSideMax"])
        hp, ep = split_axis(cp, sh, 0.0 - hdm, hum, 0.0 - P["EyeDownMax"], P["EyeUpMax"])
        gty = hy + ey - inp.get("ph_y")
        gtp = hp + ep - inp.get("ph_p")
        if s.has_last > 0.5 and P["BlinkOnJump"]:
            if sqrt((gty - s.last_y) * (gty - s.last_y) + (gtp - s.last_p) * (gtp - s.last_p)) > P["BlinkJump"]:
                s.blink_t = 0.15
        s.last_y = gty
        s.last_p = gtp
        s.has_last = 1.0
        # T3-10: the gaze target = the camera seen from the head as it was measured (eye input + last frame's turn); the gaze eases
        # at EyeSpeed, the head at HeadSpeed, the eyes = gaze - head now (they make up for the head at once)
        tgy = eyey + s.h_y + goff + s.sacc_y
        tgp = inp.get("eye_p") + s.h_p + s.sacc_p + goffp
        kh = min(1.0, P["HeadSpeed"] * dt)
        s.h_y = s.h_y + (hy - inp.get("ph_y") - s.h_y) * kh
        s.h_p = s.h_p + (hp - inp.get("ph_p") - s.h_p) * kh
        ke = min(1.0, P["EyeSpeed"] * dt)
        s.g_y = s.g_y + (tgy - s.g_y) * ke
        s.g_p = s.g_p + (tgp - s.g_p) * ke
        s.e_y = clamp(s.g_y - s.h_y, 0.0 - P["EyeSideMax"], P["EyeSideMax"])
        s.e_p = clamp(s.g_p - s.h_p, 0.0 - P["EyeDownMax"], P["EyeUpMax"])
        s.g_y = s.h_y + s.e_y
        s.g_p = s.h_p + s.e_p
        # v0.2 head tilt: after TiltAfter s of steady eye contact (no glance), roll TiltDeg to a random side over TiltIn
        if s.glance_t >= 0.0:
            s.steady_t = 0.0
            s.tilt_side = 0.0
        else:
            s.steady_t = s.steady_t + dt
        tt = 0.0
        if P["Tilt"] and s.steady_t >= P["TiltAfter"]:
            if s.tilt_side == 0.0:
                s.tilt_side = 1.0 if inp.get("r9") < 0.5 else -1.0
            tt = s.tilt_side * P["TiltDeg"]
        rate = P["TiltDeg"] / max(P["TiltIn"], 0.001) * dt
        s.tilt = s.tilt + clamp(tt - s.tilt, 0.0 - rate, rate)
    elif s.mode > 2.5:
        s.t = s.t + dt
        f = max(0.0, 1.0 - s.t / max(s.fade_len, 0.001))
        fadef = f * s.fade_k
        s.h_y = s.h0_y * f
        s.h_p = s.h0_p * f
        s.tilt = s.tilt0 * f
        s.e_y = rest_y + (s.e0_y - rest_y) * f
        s.e_p = rest_p + (s.e0_p - rest_p) * f
        if f <= 0.0:
            s.mode = 0.0
    if s.mode < 1.5:
        s.h_y = 0.0
        s.h_p = 0.0
        s.e_y = rest_y
        s.e_p = rest_p
        s.sacc_y = 0.0
        s.sacc_p = 0.0
        s.glance_t = -1.0
        s.has_last = 0.0
        s.smile_t = -1.0
        s.steady_t = 0.0
        s.tilt = 0.0
        s.tilt_side = 0.0
        s.side = 0.0
    # v0.2 smile envelope (rise SmileIn, hold SmileHold, fall SmileOut), scaled by the look's fade
    sm = 0.0
    if s.smile_t >= 0.0:
        s.smile_t = s.smile_t + dt
        if s.smile_t < P["SmileIn"]:
            sm = s.smile_t / max(P["SmileIn"], 0.001)
        elif s.smile_t < P["SmileIn"] + P["SmileHold"]:
            sm = 1.0
        else:
            sm = 1.0 - (s.smile_t - P["SmileIn"] - P["SmileHold"]) / max(P["SmileOut"], 0.001)
            if sm <= 0.0:
                sm = 0.0
                s.smile_t = -1.0
    blink = s.blink_t > 0.0
    if blink:
        s.blink_t = s.blink_t - dt
    lid = 0.0
    if s.e_p < 0.0:
        lid = P["LidDown"] * 40.0 * (0.0 - s.e_p) / max(P["EyeDownMax"], 0.001)
    else:
        lid = 0.0 - P["LidUp"] * 40.0 * s.e_p / max(P["EyeUpMax"], 0.001)
    if blink:
        lid = 40.0
    s.o_hy = s.h_y
    s.o_hp = s.h_p
    s.o_ey = s.e_y
    s.o_ep = s.e_p
    s.o_lid = lid
    s.o_on = 1.0 if s.mode > 1.5 else 0.0
    s.o_smile = P["SmileAmount"] * 0.01 * sm * fadef
    s.o_tilt = s.tilt
    s.sleep = 1.0 if (not master) and s.mode < 0.5 else 0.0


def situation(s, inp, P):
    """lookat_sim.situation: any applicable situation switched off -> not allowed; a playing pose -> the pose reference, else the
    HeadFrom choice of the leading camera (close-up > photo > free cam > ragdolls cam > panel > play)."""
    photo = inp.get("photo") or (inp.get("cam_mode") > 1.5 and inp.get("cam_mode") < 2.5)
    fcam = inp.get("cam_mode") > 0.5 and inp.get("cam_mode") < 1.5
    rcam = inp.get("cam_mode") > 2.5
    anycam = inp.get("closeup") or photo or fcam or rcam or inp.get("panel")
    ok = P["On"] and not (inp.get("first_person") or inp.get("hidden") or inp.get("cutscene") or inp.get("dead") or inp.get("aiming"))
    if inp.get("closeup") and not P["Closeup"]:
        ok = False
    if photo and not P["Photo"]:
        ok = False
    if fcam and not P["FreeCam"]:
        ok = False
    if rcam and not P["RagCam"]:
        ok = False
    if inp.get("panel") and not P["Panel"]:
        ok = False
    if inp.get("riding") and not P["Scoot"]:
        ok = False
    if inp.get("flying") and not P["Flying"]:
        ok = False
    if (not anycam) and (not inp.get("riding")) and (not inp.get("flying")) and not P["Play"]:
        ok = False
    if inp.get("pose") and not P["Poses"]:
        ok = False
    if inp.get("moving") and (not inp.get("riding")) and (not inp.get("flying")) and not P["Moving"]:
        ok = False
    hf = P["HeadFromPlay"]
    if inp.get("panel"):
        hf = P["HeadFromPanel"]
    if rcam:
        hf = P["HeadFromRagCam"]
    if fcam:
        hf = P["HeadFromFreeCam"]
    if photo:
        hf = P["HeadFromPhoto"]
    if inp.get("closeup"):
        hf = P["HeadFromCloseup"]
    s.allowed = 1.0 if ok else 0.0
    s.snap = 1.0 if inp.get("cutscene") or inp.get("dead") or inp.get("hidden") else 0.0
    s.quick = 1.0 if inp.get("aiming") else 0.0
    s.ref_pose = 1.0 if inp.get("pose") or hf > 0.5 else 0.0


COMPILED = [split_axis, cone_in, master_on, step, situation]


def compile_model():
    """-> (Blueprint functions Look_*, declared variables S_* / In_* / L_*). Page values P["Key"] are declared here as plain
    floats / bools; gen_lookat gives them their defaults."""
    import py2bp
    c = py2bp.Py2BP({}, bool_vars=BOOLS + IN_BOOLS, prefix="Look_")
    fns = [c.compile(f) for f in COMPILED]
    return fns, c.declared()
