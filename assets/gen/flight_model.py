# From BenenG47's Jodi's Flight v0.12; spec internal design notes
"""Jodi's Flight - the flight model (plan Task 2): reference model AND the source of the in-game Blueprint (py2bp compiles reset /
rest / spring / step into BP_JF_Flight's Fly_* functions, so the game runs exactly what tests\\test_flight_model.py checks).

RESTRICTED STYLE (py2bp, see py2bp.py's docstring): statements = assignments / if-elif-else / return / calls / `for k in range_(N)`;
floats only (k too), no tuples in the state, no None, no module constants inside compiled functions (literals, P["Key"], s.<name>);
never reassign a function parameter (py2bp reads parameters from the entry node); maths via clamp / min / max / abs / sqrt / exp /
smooth / dcos / dsin / datan2 / trunc_.

Units cm, s, deg. Unreal axes: +X forward, +Y right, +Z up; yaw + = turning right. Her frame: f = forward, r = right, u = up.
Limbs (index k): 0 arm_l, 1 arm_r, 2 leg_l, 3 leg_r. Model angles per limb, SIDE-MIRRORED:
  uf / lf = forward plane, + = the limb END swings forward;  us / ls = side plane, + = the limb END swings OUTWARD (away from her).
  uf / us = upper segment (upperarm / thigh); lf / ls = lower segment RELATIVE to the upper (lowerarm / calf):
  elbows bend forward only (lf >= 0), knees backward only (lf <= 0).
ROUND 3 (FLIGHT_RULES P34-P40): HER HIPS LEAD. hip_pitch (+ = her whole body tips forward) / hip_roll (+ = to her right) turn her body around
her pelvis (hips_bp writes them on her mesh). sp_pitch / sp_roll = the torso's own small curve ON TOP of the hips (spine_01..03 share it),
head_pitch / head_roll = what the head takes back of both. ARM angles count from HER TORSO, LEG angles from HER HIPS (flight_ext).
toe[0..1] = feet pointed (+ = toes down).
One owner per limb: target = hover pose -> full-speed pose by her forward speed share, + a drift when she flies another way; the swing
springs ride on it. hold = 1: Fly is off but the floor is near, the hang pose stays until touchdown. hair_w / cloth_w = float weights.

Physics per limb plane: a damped angular spring (semi-implicit Euler, 8 substeps per frame, dt capped at 0.1 s) toward the hang
target, driven by her acceleration in her own frame, soft-limited (a pendulum of length l feels -a/l rad/s^2); stiffness = the pendulum's
own g/l x (10 at Looseness 0 .. 1 at Looseness 100); damping ratio 0.9 .. 0.15 x Arm / LegDamp. The lower segment whips after the upper one.
Floor fold (kinematic, legs): floor_gap (cm from the HANG-pose soles to the floor) -> a soft raise r (0 above FoldDist, = -gap far
below) -> two-bone hip / knee angles so the soles stay on top; up at once, down smoothed (0.15 s).
Blends: alpha (the AExt weight) ramps linearly over BlendIn / BlendOut; hang (the hang montage weight, and the hang offsets
the limb targets and the fold) goes to 0 while an AltUI pose plays - the swing, the hips and the torso stay on top.
Knock: a pulse kicks every upper segment backward (400 deg/s x KnockJolt) and the torso (a spring of its own, settles in KnockRecover).
"""
import math

# ---------------------------------------------------------------- Python side only (tests, page, sim)
THIGH, SHIN = 39.8, 40.81         # hang-pose leg (cm), measured by pose\make_hang_pose.py (hang_pose.json) - reset() holds the same numbers
LEG = 80.3                        # hip -> ankle in the hang pose (soft knees, leg_len_cm) - the fold bends FROM this, not from a straight leg
TOE_FWD, TOE_DOWN = 2.98, 17.78   # her lowest toe point from the ankle in the hang pose (cm, her forward / down; hang_pose.json) - tests only
HIP_Z = 99.2                      # pelvis -> lowest sole in the hang pose (cm, build\\r3\\pelvis.py on her mesh) - what the hip tilt lifts her feet by

DEFAULTS = {
    "On": True, "Looseness": 75.0, "LeanAll": 150.0, "HairFloat": True, "ClothFloat": True, "MouseSteer": True,       # player options (spec 5)
    "HipFwd": 33.0, "HipBack": 20.0, "HipStrafe": 50.0, "HipBank": 50.0, "HipRise": 0.75, "HipSink": 0.0, "HipPush": 40.0,       # hips (deg)
    "HipFull": 10.0, "HipBankFull": 50.0, "HipTime": 0.5,                                                             # m/s, deg/s, s
    "TorsoFwd": -15.0, "TorsoTurn": 10.0, "HeadAhead": 75.0,
    "ArmBack": 25.0, "ArmOut": 25.0, "ArmBend": 25.0, "ArmSuper": 0.0, "LegBack": 10.0, "LegApart": 15.0, "LegBend": 25.0, "LegToes": 15.0, "Drift": 1.55,
    "ArmSwing": 2.0, "ArmDamp": 0.75, "LegSwing": 2.0, "LegDamp": 0.75, "SideDiff": 0.25, "Regain": 75.0,
    "ArmDrop": -10.0, "LegSpread": 0.0, "ToePoint": 17.5,                                                                 # the hover pose
    "BlendIn": 0.5, "BlendOut": 1.0, "LiftOnStart": 30.0, "LiftTime": 0.7, "FoldDist": 30.0, "FoldHip": -0.35, "FloorMargin": 5.0,
    "LandDepth": 45.0, "LandTime": 0.5, "LandArms": 20.0,                                           # landing with weight
    "TreadDelay": 0.0, "TreadKick": 2.0, "TreadRate": 0.25, "TreadBob": 10.0,                         # treading air
    "HairIn": 0.0, "HairOut": 3.0, "ClothIn": 0.6, "ClothOut": 3.0, "Flutter": 2.0,                  # hair / clothes (0 s = at once)
    "FastFrom": 1.3, "FastHold": 1.0, "FastArmBack": 15.0, "FastArmOut": 15.0, "FastLegApart": -2.0, "FastLegUp": 0.2, "FastArmFwd": 0.2, "BackSwing": 0.2, "SideSwing": 0.6, "FwdLegUp": 0.3, "HipBrake": 20.0, "BrakeSwing": 0.5,       # round 4: high speed, braking
    "DiveAim": 1.0, "SeatDrop": 1.0, "SeatLegs": 40.0, "RiseChest": 30.0, "HeadPath": 30.0,                                  # round 4: dive, drop, climb
    "DoubleTap": True, "TapTime": 0.2, "QuietLand": 35.0,                                                                    # tap_bp.py (round 4)
    "CamFollow": 45.0, "CamMaxBehind": 150.0, "CamDist": 1.0, "ClimbFollow": 2.0, "CamLevel": 30.0,                    # camera (control_bp)
    "HairGravity": -5.0, "ClothGravity": 15.0, "KnockJolt": 3.0, "KnockRecover": 0.75, "DebugOn": False,
}
# rounds 4 + 5: DEFAULTS = Ben's own values (his saves of v0.04 and v0.06); R3 = the defaults of v0.03, what the tests of rounds 1-3 were written for
R3 = dict(DEFAULTS, **{
    "Looseness": 50.0, "LeanAll": 100.0, "ClothFloat": False, "HipFwd": 50.0, "HipStrafe": 20.0, "HipBank": 30.0, "HipRise": 0.5, "HipSink": 10.0, "HipPush":
    10.0, "HipFull": 10.0, "HipBankFull": 120.0, "TorsoFwd": 5.0, "TorsoTurn": 8.0, "HeadAhead": 55.0, "ArmBack": 15.0, "ArmBend": 15.0, "LegBack": 8.0,
    "LegApart": 4.0, "LegBend": 18.0, "LegToes": 32.0, "Drift": 1.0, "ArmSwing": 1.0, "ArmDamp": 1.0, "LegSwing": 1.0, "LegDamp": 1.0, "SideDiff": 0.15,
    "Regain": 60.0, "ArmDrop": 0.0, "ToePoint": 0.0, "BlendIn": 0.4, "BlendOut": 0.4, "LiftOnStart": 7.0, "LiftTime": 0.5, "FoldDist": 3.0, "FoldHip": 0.0,
    "FloorMargin": 1.7, "LandTime": 0.45, "LandArms": 15.0, "TreadDelay": 3.0, "TreadKick": 12.0, "TreadRate": 0.6, "TreadBob": 3.0, "HairOut": 0.4, "ClothOut":
    0.4, "Flutter": 1.0, "CamFollow": 30.0, "ClimbFollow": 0.0, "CamLevel": 0.0, "HairGravity": 0.0, "ClothGravity": 0.0, "KnockJolt": 1.0, "KnockRecover": 0.8,
    "FastFrom": 1.3, "FastHold": 0.0, "FastArmBack": 15.0, "FastArmOut": 25.0, "FastLegApart": 4.0, "FastLegUp": 1.0, "FastArmFwd": 1.0, "BackSwing": 1.0, "SideSwing": 1.0, "FwdLegUp": 1.0, "HipBrake": 10.0, "BrakeSwing": 1.0, "DiveAim": 0.0, "SeatDrop": 0.0, "RiseChest": 0.0, "HeadPath": 0.0,
    "LandDepth": 25.0, "SeatLegs": 26.0, "TapTime": 0.3, "QuietLand": 150.0})   # (round 4's neutral)
BOOLS = ("On", "HairFloat", "ClothFloat", "DebugOn", "MouseSteer", "DoubleTap")

RANGES = {   # slider ranges (min, max) of every number - the page uses them; tests run the model at both ends
    "Looseness": (0.0, 100.0), "LeanAll": (0.0, 150.0),
    "HipFwd": (0.0, 90.0), "HipBack": (0.0, 60.0), "HipStrafe": (0.0, 60.0), "HipBank": (0.0, 60.0), "HipRise": (0.0, 1.0), "HipSink": (0.0, 60.0),
    "HipPush": (0.0, 40.0), "HipFull": (2.0, 40.0), "HipBankFull": (30.0, 360.0), "HipTime": (0.15, 2.0),
    "TorsoFwd": (-30.0, 40.0), "TorsoTurn": (0.0, 40.0), "HeadAhead": (0.0, 100.0),
    "ArmBack": (-30.0, 60.0), "ArmOut": (0.0, 80.0), "ArmBend": (0.0, 90.0), "ArmSuper": (0.0, 1.0),
    "LegBack": (-30.0, 40.0), "LegApart": (0.0, 30.0), "LegBend": (0.0, 90.0), "LegToes": (-20.0, 50.0), "Drift": (0.0, 3.0),
    "ArmSwing": (0.0, 2.0), "ArmDamp": (0.3, 3.0), "LegSwing": (0.0, 2.0), "LegDamp": (0.3, 3.0), "SideDiff": (0.0, 0.5), "Regain": (0.0, 100.0),
    "ArmDrop": (-30.0, 30.0), "LegSpread": (0.0, 30.0), "ToePoint": (-20.0, 50.0),
    "BlendIn": (0.1, 2.0), "BlendOut": (0.1, 2.0), "LiftOnStart": (0.0, 30.0), "LiftTime": (0.0, 2.0),
    "FoldDist": (1.0, 60.0), "FoldHip": (-0.6, 0.6), "FloorMargin": (0.0, 5.0),
    "LandDepth": (0.0, 45.0), "LandTime": (0.15, 1.5), "LandArms": (0.0, 45.0),
    "TreadDelay": (0.0, 15.0), "TreadKick": (0.0, 30.0), "TreadRate": (0.1, 2.0), "TreadBob": (0.0, 15.0),
    "HairIn": (0.0, 3.0), "HairOut": (0.0, 3.0), "ClothIn": (0.0, 3.0), "ClothOut": (0.0, 3.0), "Flutter": (0.0, 2.0),
    "FastFrom": (1.1, 3.0), "FastHold": (0.0, 1.0), "FastArmBack": (-30.0, 60.0), "FastArmOut": (0.0, 80.0), "FastLegApart": (-2.0, 30.0), "FastLegUp": (0.0, 1.0), "FastArmFwd": (0.0, 1.0), "BackSwing": (0.0, 1.0), "SideSwing": (0.0, 1.0), "FwdLegUp": (0.0, 1.0), "HipBrake": (0.0, 40.0), "BrakeSwing": (0.0, 2.0),
    "DiveAim": (0.0, 1.0), "SeatDrop": (0.0, 1.0), "SeatLegs": (0.0, 40.0), "RiseChest": (0.0, 45.0), "HeadPath": (0.0, 45.0),
    "HairGravity": (-20.0, 100.0), "ClothGravity": (-20.0, 100.0), "TapTime": (0.15, 0.6), "QuietLand": (0.0, 200.0),
    "CamFollow": (1.0, 60.0), "CamMaxBehind": (0.0, 1000.0), "CamDist": (0.5, 3.0), "ClimbFollow": (0.0, 2.0), "CamLevel": (0.0, 45.0),
    "KnockJolt": (0.0, 3.0), "KnockRecover": (0.2, 3.0),
}

CAPS = {     # the literals inside step() - test_caps_never_exceeded checks the outputs against these
    "arm_uf": (-75.0, 150.0), "leg_uf": (-45.0, 100.0), "arm_us": (-20.0, 90.0), "leg_us": (-4.0, 40.0),
    "arm_lf": (0.0, 110.0), "leg_lf": (-140.0, 0.0), "arm_ls": (-10.0, 10.0), "leg_ls": (-5.0, 5.0),
    "sp_pitch": (-60.0, 60.0), "sp_roll": (-60.0, 60.0), "head_pitch": (-60.0, 60.0), "head_roll": (-60.0, 60.0),
    "hip_pitch": (-90.0, 135.0), "hip_roll": (-60.0, 60.0),
}

ARRAYS4 = ("hus", "uf", "ufv", "us", "usv", "lf", "lfv", "ls", "lsv", "o_uf", "o_us", "o_lf", "o_ls", "k3lo", "k3hi")
ARRAYS2 = ("toe",)
# k3lo / k3hi: each arm's contact limits found last frame (P19); 4 slots although only the arms use them: Blueprint evaluates both
# sides of "leg < 0.5 and x < s.k3lo[k]" (no short circuit) - the legs read slots 2-3 (2 slots = out of range, caught by bp parity)


class State:
    pass


class FArr(list):
    """A float array indexed like Blueprint's Array_Get / Array_Set (index FTrunc(i)): py2bp code may index with a float."""
    def __getitem__(self, i): return list.__getitem__(self, int(i) if isinstance(i, float) else i)
    def __setitem__(self, i, v): list.__setitem__(self, int(i) if isinstance(i, float) else i, v)


def new_state():
    s = State()
    for a in ARRAYS4: setattr(s, a, FArr([0.0] * 4))
    for a in ARRAYS2: setattr(s, a, FArr([0.0] * 2))
    s.ext = FArr([0.0] * 57)          # flight_extbp.ext_vals: the 19 Ext rotators (pitch, yaw, roll each)
    s.cmx = s.cmy = s.cmz = 0.0; s.cgl = 15.0; s.cgm = s.ctc = 0.0       # the camera trail (cam_reset / cam_step), the game's own lag
    s.k3 = FArr(K3_TABLE)             # flight_k3: the arms' contact tables (FLIGHT_RULES P19 / P24) = the Blueprint variable's default
    return s


def outputs(s):
    return {"uf": list(s.o_uf), "us": list(s.o_us), "lf": list(s.o_lf), "ls": list(s.o_ls), "toe": list(s.toe),
            "sp_pitch": s.sp_pitch, "sp_roll": s.sp_roll, "head_pitch": s.head_pitch, "head_roll": s.head_roll,
            "hip_pitch": s.hip_pitch, "hip_roll": s.hip_roll, "wfull": s.wfull, "hold": s.hold,
            "alpha": s.alpha, "hang": s.hang, "lift": s.lift, "rec": s.rec,
            "hair_w": s.hair_w, "cloth_w": s.cloth_w, "land": s.land, "drop": s.drop, "fast": s.fast, "brake": s.bk, "dive": s.dv, "seat": s.sw, "rise": s.cl, "awake": s.awake, "tread": s.tread,
            "flut_x": s.flut_x, "flut_y": s.flut_y, "flut_z": s.flut_z}


# maths helpers - py2bp maps these names to Blueprint nodes
def clamp(x, lo, hi): return max(lo, min(hi, x))
def smooth(cur, target, tau, dt): return target + (cur - target) * math.exp(-dt / tau)
def dcos(a): return math.cos(math.radians(a))
def dsin(a): return math.sin(math.radians(a))
def datan2(y, x): return math.degrees(math.atan2(y, x))
def trunc_(x): return float(int(x))
sqrt = math.sqrt
exp = math.exp
range_ = range


# ---------------------------------------------------------------- compiled (py2bp), in this order
def spring(x, v, tgt, k, c, f, h, lo, hi):
    """One semi-implicit Euler step of a damped angular spring; a soft cushion (stiff spring + damping) over the last 15 deg before a
    limit that lies beyond the target (at Looseness 100 the limbs slammed flat into the hard stops, sim 2026-12-11), then the hard stop
    [lo, hi] as a backstop (its speed into the stop is dropped)."""
    acc = 0.0 - k * (x - tgt) - c * v + f
    shi = max(hi - 15.0, tgt)
    slo = min(lo + 15.0, tgt)
    if x > shi and hi > tgt + 15.0:
        acc = acc - 400.0 * (x - shi) - 28.0 * v
    if x < slo and lo < tgt - 15.0:
        acc = acc - 400.0 * (x - slo) - 28.0 * v
    nv = v + acc * h
    nx = x + nv * h
    if nx < lo:
        nx = lo
        nv = max(nv, 0.0)
    if nx > hi:
        nx = hi
        nv = min(nv, 0.0)
    return nx, nv


def softcap(x, c):
    """x up to 0.85 c unchanged, then easing toward c (never reached): a limit she leans INTO, not against."""
    m = 0.85 * c
    a = abs(x)
    y = a
    if a > m:
        y = m + (c - m) * (1.0 - exp((m - a) / max(c - m, 0.001)))
    if x < 0.0:
        y = 0.0 - y
    return y


def ease2(x, v, tgt, om, dt):
    """The exact motion of a damped spring (damping ratio 0.85, speed om rad/s) toward tgt over dt: the same at every frame rate."""
    d = x - tgt
    e = exp(0.0 - 0.85 * om * dt)
    wd = om * 0.526783
    a = wd * dt * 57.29578
    nx = tgt + e * (d * dcos(a) + (v + 0.85 * om * d) / wd * dsin(a))
    nv = e * (v * dcos(a) - (om * om * d + 0.85 * om * v) / wd * dsin(a))
    return nx, nv


def rest(s):
    """Everything that moves back to rest (not the smoothed velocity: a flight started at speed must not see a jump)."""
    s.alpha = 0.0
    s.hang = 0.0
    s.lift = 0.0
    s.ap = 0.0
    s.hp = 0.0
    s.tw = 0.0
    s.hairp = 0.0
    s.clothp = 0.0
    s.hair_w = 0.0
    s.cloth_w = 0.0
    s.hold = 0.0
    s.holdt = 0.0
    s.offok = 0.0
    s.lrem = 0.0
    s.lph = 0.0
    s.ltot = 0.0
    s.vdm = 0.0
    s.wair = 0.0
    s.wt = 0.0
    s.been = 0.0
    s.landok = 0.0
    s.lt = 100.0
    s.lamp = 0.0
    s.land = 0.0
    s.awake = 0.0
    s.drop = 0.0
    s.gnd = 0.0
    s.fk = 1.0
    s.fast = 0.0
    s.bk = 0.0
    s.dv = 0.0
    s.sw = 0.0
    s.lgu = 0.0
    s.fh = 0.0
    s.fst = 0.0
    s.cl = 0.0
    s.vn = 0.0
    s.shup = 0.0
    s.hdx = 0.0
    s.hds = 0.0
    s.tt = 0.0
    s.tread = 0.0
    s.tph = 0.0
    s.bob = 0.0
    s.flph = 0.0
    s.flut_x = 0.0
    s.flut_y = 0.0
    s.flut_z = 0.0
    s.hpx = 0.0
    s.hpv = 0.0
    s.hrx = 0.0
    s.hrv = 0.0
    s.tpx = 0.0
    s.tpv = 0.0
    s.trx = 0.0
    s.trv = 0.0
    s.hip_pitch = 0.0
    s.hip_roll = 0.0
    s.wfull = 0.0
    s.arf = 0.0
    s.j = 0.0
    s.jv = 0.0
    s.jg = 0.0
    s.kt = 100.0
    s.rz = 0.0
    s.rzv = 0.0
    s.ctup = 0.0
    s.sp_pitch = 0.0
    s.sp_roll = 0.0
    s.head_pitch = 0.0
    s.head_roll = 0.0
    s.calmt = 0.0
    s.rec = 0.0
    s.recf = 0.0
    for k in range_(4):
        s.uf[k] = 0.0
        s.ufv[k] = 0.0
        s.us[k] = 0.0
        s.usv[k] = 0.0
        s.lf[k] = 0.0
        s.lfv[k] = 0.0
        s.ls[k] = 0.0
        s.lsv[k] = 0.0
        s.o_uf[k] = 0.0
        s.o_us[k] = 0.0
        s.o_lf[k] = 0.0
        s.o_ls[k] = 0.0
        s.hus[k] = 88.0
        s.k3lo[k] = -20.0
        s.k3hi[k] = 110.0
    for k in range_(2):
        s.toe[k] = 0.0


def reset(s):
    """BeginPlay: the hang-pose leg (THIGH / SHIN above - Task 3) and everything at rest."""
    s.thigh = 39.8
    s.shin = 40.81
    s.leg = 80.3
    s.hipz = 99.2
    s.was = 0.0
    s.svx = 0.0
    s.svy = 0.0
    s.svz = 0.0
    rest(s)


def step(s, inp, P):
    """One frame. inp: dt, vx, vy, vz (cm/s, world), yaw (deg), flying, posing, floor_gap (cm), knock (0, +1 hit from the front, -1 from behind), falling (1 = the game's Falling movement mode: between Fly off and the floor), upright (1 = no lean at all: first person), vmax (cm/s, her MaxFlySpeed now), shift (1 = AltUI's x3 key held)."""
    dt = clamp(inp.get("dt", 0.016), 0.0001, 0.1)
    fly = inp.get("flying", 0.0) > 0.5 and P["On"]
    pose = inp.get("posing", 0.0) > 0.5
    # round 4 (P43): the margin and the fold's reach are for flying only - from Fly off on they fade out, her soles meet the real floor
    if fly:
        s.fk = smooth(s.fk, 1.0, 0.15, dt)
    else:
        s.fk = smooth(s.fk, 0.0, 0.05, dt)
    high = inp.get("floor_gap", 1000000000.0) + 3.56 * s.hang       # her standing soles above the floor (3.56 = hang_pose.json sole_drop_cm)
    gap = inp.get("floor_gap", 1000000000.0) - P["FloorMargin"] * s.fk   # her real soles sat 0.65 cm lower than the 2-D leg says (mesh check 2026-12-11)
    # her change of speed (from a velocity smoothed over 0.08 s, else one uneven frame is a kick), then all in her own frame
    nvx = smooth(s.svx, inp.get("vx", 0.0), 0.08, dt)
    nvy = smooth(s.svy, inp.get("vy", 0.0), 0.08, dt)
    nvz = smooth(s.svz, inp.get("vz", 0.0), 0.08, dt)
    ax = clamp((nvx - s.svx) / dt, -4000.0, 4000.0)
    ay = clamp((nvy - s.svy) / dt, -4000.0, 4000.0)
    az = clamp((nvz - s.svz) / dt, -4000.0, 4000.0)
    s.svx = nvx
    s.svy = nvy
    s.svz = nvz
    cy = dcos(inp.get("yaw", 0.0))
    sy = dsin(inp.get("yaw", 0.0))
    af = ax * cy + ay * sy
    ar = 0.0 - ax * sy + ay * cy
    vf = nvx * cy + nvy * sy
    vr = 0.0 - nvx * sy + nvy * cy
    vu = nvz
    amag = sqrt(af * af + ar * ar + az * az)
    spd = sqrt(vf * vf + vr * vr + vu * vu)
    # HIPS (round 3). Which way she flies (shares of her own forward / right / up, together 0 standing .. 1 from HipFull on, soft at both ends)
    wx = clamp(spd / max(P["HipFull"] * 100.0, 100.0), 0.0, 1.0)
    s.wfull = wx * wx * (3.0 - 2.0 * wx)
    df = vf / max(spd, 1.0) * s.wfull
    dr = vr / max(spd, 1.0) * s.wfull
    du = vu / max(spd, 1.0) * s.wfull
    # round 4 (P44): high speed counts against her NORMAL flying speed = MaxFlySpeed while Shift is up (AltUI writes 3 x into it while Shift is held)
    if inp.get("shift", 0.0) > 0.5:
        s.shup = 0.0
        s.vn = max(s.vn, inp.get("vmax", 0.0) / 3.0)       # (Fly on with Shift held: AltUI's x 3 may come a frame later)
    else:
        s.shup = s.shup + dt
        if s.shup > 0.1 or s.vn < 1.0:
            s.vn = inp.get("vmax", 0.0)
    s.fast = 0.0
    if s.vn > 1.0:
        fx = clamp((spd / max(s.vn, 1.0) - P["FastFrom"]) / 0.7, 0.0, 1.0)
        s.fast = fx * fx * (3.0 - 2.0 * fx)
    # (Ben 2026-12-13: speeding up with Shift threw her legs high up behind her. Shift down (from a hover too, review) or still fast: FastLegUp squared x the backward swing, and the steady pose nearer to her body's line)
    lgt = s.fast
    if s.vn > 1.0 and inp.get("shift", 0.0) > 0.5:
        lgt = 1.0
    lgtau = 0.25
    if lgt > s.lgu:
        lgtau = 0.03
    s.lgu = smooth(s.lgu, lgt, lgtau, dt)
    lgk = 1.0 - (1.0 - P["FastLegUp"]) * s.lgu            # her legs' steady pose: 1 = as at normal speed, 0 = straight in line with her body
    fla0 = min(P["FastLegApart"], 0.0) * lgk * lgk       # (straight legs side by side: her feet meet at -1, bent ones at -3)
    # braking = pushed against the way she flies (blended below 2 m/s); in fast, out over 0.15 s: the last push of a stop is still braking
    # (only straight against it, from 31 deg to 16 deg off: in a fast turn she loses speed too, and that is banking, not a stop)
    bkt = clamp((0.0 - (af * vf + ar * vr + az * vu) / max(amag * spd, 1.0) - 0.86) / 0.1, 0.0, 1.0) * max(clamp(spd / 200.0, 0.0, 1.0), s.bk) * clamp(amag / 400.0, 0.0, 1.0)      # (a stop stays a stop to the end)
    # (the same seen from above: W let go in a climb stops her forward flight while she goes on up)
    vh = sqrt(vf * vf + vr * vr)
    ah = sqrt(af * af + ar * ar)
    bkt = max(bkt, clamp((0.0 - (af * vf + ar * vr) / max(ah * vh, 1.0) - 0.86) / 0.1, 0.0, 1.0) * clamp(vh / 200.0, 0.0, 1.0) * clamp(ah / 400.0, 0.0, 1.0))
    # (W into a dive: her forward flight taken away, whatever the rest does)
    bkt = max(bkt, clamp((0.0 - af * vf / max(abs(vf), 1.0) - 400.0) / 1000.0, 0.0, 1.0) * clamp(abs(vf) / 200.0, 0.0, 1.0) * clamp((0.0 - az) / 1000.0, 0.0, 1.0))
    bktau = 0.15
    if bkt > s.bk:
        bktau = 0.03
    s.bk = smooth(s.bk, bkt, bktau, dt)
    # round 5 (Ben 2026-12-13: "have her maintain the high speed pose"): at high speed with Shift down she feels the push of speeding up all the time - in the lean,
    # in her limbs and in their looseness - so the pose of speeding up stays. Ends with Shift, with braking, and when she flies sideways.
    # v0.09: s.fh is signed: 1 = pushed forward, -1 = pushed backward (flying backwards; not in the seat-first drop)
    fht = 0.0
    if inp.get("shift", 0.0) > 0.5 and fly:
        fht = P["FastHold"] * s.fast * clamp(vf / max(spd, 1.0) / 0.34, 0.0 - 1.0 + s.sw, 1.0) * (1.0 - s.bk)
    s.fh = smooth(s.fh, fht, 0.12, dt)
    afh = af + (max(af, 4000.0) - af) * max(s.fh, 0.0) + (min(af, 0.0 - 4000.0) - af) * max(0.0 - s.fh, 0.0)
    amagh = max(amag, 4000.0 * abs(s.fh))
    # the dive, the drop and the climb (P45). fs = how far from straight down she still flies forward (complete from 20 deg on)
    upr = 1.0 - clamp(inp.get("upright", 0.0), 0.0, 1.0)
    fs = clamp(vf / max(spd, 1.0) / 0.34, 0.0, 1.0)
    fs = fs * fs * (3.0 - 2.0 * fs)
    vdn = max(0.0 - vu, 0.0)
    down = datan2(vdn, max(vf, 1.0))                                         # 0 level .. 90 straight down
    # near the floor both are over in time: back to normal 0.35 s before it at her speed, and always below 1 m
    ft = clamp((high / max(vdn, 1.0) - 0.35) / 0.6, 0.0, 1.0)
    fh2 = clamp((high - 100.0) / 200.0, 0.0, 1.0)
    floorw = ft * ft * (3.0 - 2.0 * ft) * fh2 * fh2 * (3.0 - 2.0 * fh2)
    dx = clamp(down / 45.0, 0.0, 1.0)
    s.dv = dx * dx * (3.0 - 2.0 * dx) * fs * s.wfull * floorw * upr
    qx = clamp((vdn / max(spd, 1.0) - 0.15) / 0.5, 0.0, 1.0)
    s.sw = qx * qx * (3.0 - 2.0 * qx) * (1.0 - fs) * s.wfull * floorw * upr * clamp(P["SeatDrop"], 0.0, 1.0)
    cx = clamp((vu / max(spd, 1.0) - 0.15) / 0.5, 0.0, 1.0)
    s.cl = cx * cx * (3.0 - 2.0 * cx) * s.wfull * upr
    # the bank follows how fast her flight direction turns (deg / s) - not the sideways push, which grows with her speed (P38)
    om = (nvx * ay - nvy * ax) / (nvx * nvx + nvy * nvy + 40000.0) * 57.3
    bx = clamp(om / max(P["HipBankFull"], 30.0), -1.0, 1.0)
    bank = bx * (1.5 - 0.5 * bx * bx) * df
    push = (P["HipPush"] + (P["HipBrake"] - P["HipPush"]) * s.bk) * afh / (abs(afh) + 800.0)
    push = push * (1.0 - clamp(down / 20.0, 0.0, 1.0) * fs * clamp(P["DiveAim"] * 2.0, 0.0, 1.0))                     # (into a dive she tips, she does not rear up first)
    la = P["LeanAll"] / 100.0 * (1.0 - clamp(inp.get("upright", 0.0), 0.0, 1.0))
    tgp = max(df, 0.0) * P["HipFwd"] * (1.0 - (1.0 - P["HipRise"]) * max(du, 0.0)) + min(df, 0.0) * P["HipBack"] + max(0.0 - du, 0.0) * P["HipSink"] + push
    tgr = dr * P["HipStrafe"] + bank * P["HipBank"]
    tgp = softcap(tgp * la, min(max(60.0, P["HipFwd"] + P["HipPush"]) * max(la, 0.01), 90.0))
    tgr = softcap(tgr * la, min(max(40.0, max(P["HipStrafe"], P["HipBank"])) * max(la, 0.01), 60.0))
    # head first along her path (90 + down = exactly along it, at most 135), or seat first (pose B: 25 deg back)
    tgp = tgp + (min(90.0 + down, 135.0) - tgp) * s.dv * clamp(P["DiveAim"], 0.0, 1.0)
    tgp = tgp + (-25.0 - tgp) * s.sw
    hw = 5.0 / max(P["HipTime"], 0.1)
    hx, hv = ease2(s.hpx, s.hpv, tgp, hw, dt)
    s.hpx = hx
    s.hpv = hv
    hy, hz = ease2(s.hrx, s.hrv, tgr, hw * 0.5, dt)        # sideways heavier: small mouse corrections must not rock her (P38)
    s.hrx = hy
    s.hrv = hz
    # the torso's own small curve: the same movement, a little slower (beside the hips, not behind them)
    tx, tv = ease2(s.tpx, s.tpv, P["TorsoFwd"] * df * la * (1.0 - s.sw) + 38.0 * s.sw - P["RiseChest"] * s.cl, hw * 0.667, dt)
    s.tpx = tx
    s.tpv = tv
    ty, tz = ease2(s.trx, s.trv, P["TorsoTurn"] * bank * la, hw * 0.45, dt)
    s.trx = ty
    s.trv = tz
    # Fly off with the floor less than half a second away: her hang pose stays on until she touches it (the game's falling pose flashed in between)
    air = inp.get("falling", 0.0) > 0.5
    rgap = inp.get("floor_gap", 1000000000.0)
    if fly:
        s.hold = 0.0
        s.holdt = 0.0
        s.offok = 1.0
    else:
        if s.offok > 0.5:
            s.offok = 0.0
            fh = max(rgap - P["FloorMargin"] * s.fk, 0.0)
            if fh > 0.5 and inp.get("vz", 0.0) + sqrt(inp.get("vz", 0.0) * inp.get("vz", 0.0) + 1960.0 * min(fh, 10000.0)) < 490.0:
                s.hold = 1.0
        s.holdt = s.holdt + dt
        if s.holdt > 0.55 or (s.holdt > 0.1 and not air):
            s.hold = 0.0
    look = fly or s.hold > 0.5
    # blends
    # (round 2, T2: the phases ap / hp run linearly, what is SEEN is eased: 0.6 of a full slow start and slow end)
    if look:
        s.ap = min(1.0, s.ap + dt / max(P["BlendIn"], 0.05))
    else:
        s.ap = max(0.0, s.ap - dt / max(P["BlendOut"], 0.05))
    if fly:
        s.tw = min(1.0, s.tw + dt / max(P["BlendIn"], 0.05))
        s.hairp = min(1.0, s.hairp + dt / max(P["HairIn"], 0.0001))
        s.clothp = min(1.0, s.clothp + dt / max(P["ClothIn"], 0.0001))
    else:
        s.tw = max(0.0, s.tw - dt / max(P["BlendOut"], 0.05))
        s.hairp = max(0.0, s.hairp - dt / max(P["HairOut"], 0.0001))
        s.clothp = max(0.0, s.clothp - dt / max(P["ClothOut"], 0.0001))
    tq = s.tw * s.tw * (3.0 - 2.0 * s.tw)
    s.hip_pitch = clamp(s.hpx * tq, -90.0, 135.0)
    s.hip_roll = clamp(s.hrx * tq, -60.0, 60.0)
    # tilted around her hips her feet are higher than when she hangs straight down (her lower foot by a roll a little less)
    ctl = dcos(s.hip_pitch) * dcos(s.hip_roll)
    # (a leg that swings against the tilt hangs straight down again: the lower leg's own tilt counts, from last frame's swing)
    tl0 = abs(clamp(s.hip_pitch - s.uf[2], min(s.hip_pitch, 0.0), max(s.hip_pitch, 0.0)))
    tl1 = abs(clamp(s.hip_pitch - s.uf[3], min(s.hip_pitch, 0.0), max(s.hip_pitch, 0.0)))
    ctu = max(s.hipz * (1.0 - dcos(min(tl0, tl1)) * dcos(s.hip_roll)) - 9.0 * abs(dsin(s.hip_roll)), 0.0)
    # ... but toes pointed further than in the hang (and tipped by the lean) reach lower again
    ctu = ctu - 15.0 * max(dsin(clamp(s.toe[0] + s.hip_pitch - min(s.uf[2], s.uf[3]), 0.0, 90.0)) - dsin(max(P["ToePoint"], 0.0)), 0.0) * s.hang
    hang_t = 1.0 if look and not pose else 0.0
    if hang_t > s.hp:
        s.hp = min(hang_t, s.hp + dt / max(P["BlendIn"], 0.05))
    else:
        s.hp = max(hang_t, s.hp - dt / max(P["BlendOut"], 0.05))
    q = s.ap + (s.ap * s.ap * (3.0 - 2.0 * s.ap) - s.ap) * 0.6            # the flying look's weight
    s.hang = s.hp + (s.hp * s.hp * (3.0 - 2.0 * s.hp) - s.hp) * 0.6
    s.hair_w = s.hairp * s.hairp * (3.0 - 2.0 * s.hairp)                  # hair / clothes gravity: 0 = their own .. 1 = floating
    s.cloth_w = s.clothp * s.clothp * (3.0 - 2.0 * s.clothp)
    # lift on the first flying frame near the floor - not while posing (the hang and its sole drop are not applied; third review 2)
    s.lift = 0.0
    if fly and s.was < 0.5 and not pose and gap < P["LiftOnStart"] + 5.0:
        s.ltot = P["LiftOnStart"]
        s.lrem = P["LiftOnStart"]
        s.lph = 0.0
    if not fly:
        s.lrem = 0.0
    if s.lrem > 0.0:                                               # round 2 (P23): spread over LiftTime, eased (0 = at once, as v0.01)
        s.lph = min(1.0, s.lph + dt / max(P["LiftTime"], 0.0001))
        left = s.ltot * (1.0 - s.lph * s.lph * (3.0 - 2.0 * s.lph))
        s.lift = s.lrem - left
        s.lrem = left
    s.was = 1.0 if fly and not pose else 0.0                       # fourth review 3: the lift waits for the pose to end (hang starts then)
    gap = gap + s.lift + s.lrem                                    # the lift moves her up (the fold must not see the floor first)
    # round 2 (T3) landing with weight. Touchdown = her feet reach the floor after a flight: sinking with Fly on (the game holds her there),
    # or Fly off -> the game's Falling -> not Falling any more. Its size follows the speed she came down with (full from 300 cm/s).
    landon = P["LandDepth"] > 0.0 or P["LandArms"] > 0.0
    s.vdm = max(0.0 - inp.get("vz", 0.0), s.vdm - 1000.0 * dt)
    touch = 0.0
    if fly:
        s.wair = 1.0
        s.wt = 0.0
        s.been = 0.0
        if rgap + ctu > P["FloorMargin"] + 8.0:
            s.landok = 1.0
        if s.landok > 0.5 and rgap + ctu < P["FloorMargin"] + 1.0 and inp.get("vz", 0.0) > -20.0:
            touch = 1.0
    else:
        s.wt = s.wt + dt
        if air:
            s.been = 1.0
        if s.wair > 0.5 and not air and (s.been > 0.5 or (s.wt > 0.1 and rgap < P["FloorMargin"] + 8.0)):   # (Fly off: the game needs a frame or
            # two to start falling; never fallen and no floor under her = a grab, a bed, "Flying look" off: no landing - review 2)
            touch = 1.0
            s.wair = 0.0
            s.gnd = 1.0
        if s.wt > 10.0 or (s.wt > 0.5 and s.been < 0.5):                   # (half a second without a fall: there is no landing to wait for)
            s.wair = 0.0
    if touch > 0.5:
        s.landok = 0.0
        if landon and s.vdm > 50.0:
            s.lt = 0.0
            s.lamp = clamp((s.vdm - 50.0) / 250.0, 0.0, 1.0)              # from nothing at 0.5 m/s (P39: never below 35 % made the hops kick)
    s.lt = min(s.lt + dt, 100.0)
    lu = clamp(s.lt / max(P["LandTime"], 0.05), 0.0, 1.0)
    lu1 = clamp(lu / 0.3, 0.0, 1.0)
    lu2 = clamp((lu - 0.3) / 0.7, 0.0, 1.0)
    s.land = lu1 * lu1 * (3.0 - 2.0 * lu1) * (1.0 - lu2 * lu2 * (3.0 - 2.0 * lu2)) * s.lamp
    # what she wears on top of the game's animation: the flying look at weight q; while landing the weight is 1 and the flying part is
    # scaled by q inside the angles instead (the absorb must show although the flying look is already gone)
    s.alpha = q
    scl = 1.0
    if lu < 1.0 and s.land > 0.0:
        s.alpha = 1.0
        scl = q
    s.awake = 1.0
    if s.ap <= 0.0 and s.tw <= 0.0 and not fly and s.hairp <= 0.0 and s.clothp <= 0.0 and lu >= 1.0 and (s.wair < 0.5 or not landon):
        rest(s)
        return
    # floor fold (legs): raise r, then hip / knee of a two-bone leg with the foot under the hip
    # (round 3, P39: the floor is seen 0.16 s ahead along her fall and the raise eases up to it - bending only in the last two frames kicked)
    fd = 8.0 + (max(P["FoldDist"], 1.0) - 8.0) * s.fk           # (Fly off: 8 cm = a soft beginning; the body comes down by the rest)
    need = 0.0
    # (... but never THROUGH it: her capsule stops where her standing soles rest (the hang soles are 3.56 lower) - she tucked her legs 43 deg too far in a dive)
    straighten = clamp((ctu - s.ctup) / dt, -500.0, 500.0)                                  # her feet also come down when she straightens up
    rest_gap = max(rgap + 3.56, 0.0)                                                        # 3.56 = hang_pose.json sole_drop_cm (test_standing_gap_...)
    gapt = gap + ctu + max(min(nvz + straighten, 0.0) * 0.16, min(straighten, 0.0) * 0.16 - rest_gap)
    s.ctup = ctu
    if gapt < fd:
        need = (fd - gapt) * (fd - gapt) / (4.0 * fd)
    if gapt < 0.0 - fd:
        need = 0.0 - gapt
    need = min(need, (s.thigh + s.shin) * 0.6)
    rw = 9.0 + 16.0 * (1.0 - s.fk)
    if need > s.rz:
        rw = 25.0
    rz1, rz2 = ease2(s.rz, s.rzv, need, rw, dt)
    s.rz = max(rz1, 0.0)
    s.rzv = rz2
    # Ben 2026-12-11: the legs bend BEHIND her (kneeling in the air), not a crouch: the thigh stays as it hangs (+ FoldHip x the knee bend,
    # forward), the knee bends back until the ankle is `raise` higher. Angles are ADDED to the hang leg (soft knees: hip -> ankle = s.leg):
    # shin angle from straight down = -acos((leg - raise - thigh cos(hip)) / shin) (- = behind).
    rr = s.rz * s.hang / max(ctl, 0.5)
    b1 = clamp((s.thigh * s.thigh + s.leg * s.leg - s.shin * s.shin) / (2.0 * s.thigh * s.leg), -1.0, 1.0)
    hip0 = datan2(sqrt(1.0 - b1 * b1), b1)
    x0 = clamp((s.leg - s.thigh * dcos(hip0)) / s.shin, -1.0, 1.0)
    sh0 = 0.0 - datan2(sqrt(1.0 - x0 * x0), x0)
    x1 = clamp((s.leg - rr - s.thigh * dcos(hip0)) / s.shin, -1.0, 1.0)
    bendk = 0.0 - datan2(sqrt(1.0 - x1 * x1), x1) - sh0
    fold_hip = 0.0 - P["FoldHip"] * bendk
    x2 = clamp((s.leg - rr - s.thigh * dcos(hip0 + fold_hip)) / s.shin, -1.0, 1.0)
    fold_knee = 0.0 - datan2(sqrt(1.0 - x2 * x2), x2) - hip0 - fold_hip - (sh0 - hip0)
    # round 2 (N2) treading air: hovering still for TreadDelay -> slow leg kicks in turn and a gentle bob (laid on top of the swing, so the
    # sliders say exactly how much); any push ends it at once
    if fly and not pose and spd < 50.0 and rgap > 20.0:
        s.tt = s.tt + dt
    else:
        s.tt = 0.0
    trt = 0.0
    trtau = 0.5
    if s.tt > P["TreadDelay"]:
        trt = 1.0
        trtau = 0.8
    s.tread = smooth(s.tread, trt, trtau, dt)
    if trt < 0.5 and s.tread < 0.001:
        s.tread = 0.0
        s.tph = 0.0
    else:
        s.tph = s.tph + 360.0 * P["TreadRate"] * dt
    if s.tph > 360.0:
        s.tph = s.tph - 360.0
    bobn = P["TreadBob"] * 0.5 * dsin(s.tph) * s.tread
    if fly:
        s.lift = s.lift + bobn - s.bob
    s.bob = bobn
    # round 2 (N3) flutter: a pull against her velocity (in g) added to the float gravity, swinging across it at FlutterRate - never the
    # cloth's wind (R7, that is Jodi's Sky's); calm below 50 cm/s
    s.flph = s.flph + 360.0 * 3.0 * dt
    if s.flph > 360.0:
        s.flph = s.flph - 360.0
    flamp = P["Flutter"] * 0.6 * clamp((spd - 50.0) / 750.0, 0.0, 1.0)
    fldx = nvx / max(spd, 1.0)
    fldy = nvy / max(spd, 1.0)
    flsw = 0.35 * dsin(s.flph)
    s.flut_x = flamp * (0.0 - fldx - fldy * flsw)
    s.flut_y = flamp * (0.0 - fldy + fldx * flsw)
    s.flut_z = flamp * (0.2 * dsin(2.0 * s.flph) - nvz / max(spd, 1.0))
    # knock pulse: +1 = hit from the front, -1 = from behind. The torso is thrown away from the hit and the limbs LAG (swing toward the
    # hit): she folds around the blow (torso and limbs both thrown back looked like a dive, preview 2026-12-11)
    kdir = 0.0
    if inp.get("knock", 0.0) > 0.5:
        kdir = 1.0
    if inp.get("knock", 0.0) < -0.5:
        kdir = -1.0
    knock = abs(kdir) > 0.5
    # round 2 (P20): the hit throws the torso to a peak set by KnockJolt alone (19 deg at 1.0 = round 1's default look), then she comes
    # back to herself over KnockRecover: the torso eases back AND her limbs' control returns in that same time
    s.kt = min(s.kt + dt, 100.0)
    if knock:
        s.jg = clamp(s.j - 20.0 * P["KnockJolt"] * kdir, -40.0, 40.0)
        s.kt = 0.0
    krec = max(P["KnockRecover"], 0.2)
    ku = clamp((s.kt - 0.12) / max(krec - 0.17, 0.05), 0.0, 1.0)
    jtgt = s.jg * (1.0 - ku * ku * (3.0 - 2.0 * ku))
    kc = clamp(s.kt / krec, 0.0, 1.0)
    ctrl = kc * kc * (3.0 - 2.0 * kc)                  # how much of her control is back after the last hit
    # recovery (Ben 2026-12-11): once her motion calms down (below 400 cm/s2, steady cruising counts as calm) for 0.2 s she takes control of
    # her limbs back: they firm up toward Looseness x (1 - Regain %), in over 0.5 s, out over 0.08 s. After a hit: over KnockRecover (ctrl above).
    if amagh < 400.0:
        s.calmt = s.calmt + dt
    else:
        s.calmt = 0.0
    rtgt = 0.0
    if s.calmt > 0.2:
        rtgt = 1.0
    rtau = 0.08
    if rtgt > s.recf:
        rtau = 0.5
    s.recf = smooth(s.recf, rtgt, rtau, dt)
    s.rec = min(s.recf, ctrl)     # a hit knocks her control out at once (only stiffness changes: the limbs' angles and speeds stay continuous)
    # limbs
    # torso lean + knock jolt (before the limbs since P19: the arms' contact limits read this frame's lean)
    h = dt / 8.0
    for j in range_(8):
        jx, jvv = spring(s.j, s.jv, jtgt, 1600.0, 64.0, 0.0, h, -60.0, 60.0)
        s.j = jx
        s.jv = jvv
    s.sp_pitch = clamp((s.tpx + s.j) * scl + P["LandDepth"] * 0.25 * s.land, -60.0, 60.0)
    s.sp_roll = clamp(s.trx * scl, -60.0, 60.0)
    ha = clamp(P["HeadAhead"], 0.0, 100.0) / 100.0                          # she looks where she flies: the head takes back its share of the whole tilt
    # (round 4: plus along her path: down in a dive, up in a climb; in the drop only that - down between her legs)
    hdt = P["HeadPath"] * (s.dv * (1.0 - s.sw) + s.sw - s.cl) * tq * s.hang
    s.hdx = smooth(s.hdx, hdt, 0.15, dt)
    s.hds = smooth(s.hds, s.sw, 0.15, dt)
    s.head_pitch = clamp(clamp(0.0 - ha * (s.sp_pitch + s.hip_pitch), -60.0, 60.0) * (1.0 - s.hds) + s.hdx, -60.0, 60.0)
    s.head_roll = clamp(0.0 - ha * (s.sp_roll + s.hip_roll), -60.0, 60.0)
    # the push her limbs feel: soft-limited (a full stop from 25 m/s must not throw them 2.5 x as far as one from 10)
    asoft = 1.0 / sqrt(1.0 + (amag / 2500.0) * (amag / 2500.0))
    asofth = 1.0 / sqrt(1.0 + (amagh / 2500.0) * (amagh / 2500.0))
    # sideways as if she never flew faster than 7 m/s (the push of a turn grows with the speed), over 0.2 s: a real turn or strafe swings
    # her limbs, the small corrections of a hand on the mouse do not (P38)
    s.arf = smooth(s.arf, ar * asoft * min(1.0, 700.0 / max(spd, 700.0)), 0.2, dt)
    # the limb targets' shares: forward (the full-speed pose), backward, rising, sinking; sup = arms stretched forward ("Superman")
    pw = max(df, 0.0)
    pb = max(0.0 - df, 0.0)
    pu = max(du, 0.0)
    pd = max(0.0 - du, 0.0) * (1.0 - s.sw)
    pw = pw + (s.wfull - pw) * s.dv * clamp(P["DiveAim"], 0.0, 1.0)         # (a dive is full flight, not half of it)
    bsw = 1.0 + (P["BrakeSwing"] - 1.0) * s.bk
    seat = s.sw * s.hang
    sup = clamp(P["ArmSuper"], 0.0, 1.0)
    # v0.09 (Ben 2026-12-13): flying backwards at high speed her arms stay at her body, as her legs do (P56): what drift and hover opening keep of themselves
    # v0.12 (Ben 2026-12-13): a start forward with W. s.fst = most of the push is straight forward (fades over 0.8 s; a long turn never is); while her hips are
    # tipped further than her steady lean her legs stay in line with her body, the knees bend as she comes back up (P61)
    fstt = clamp((af / max(amag, 400.0) - 0.25) / 0.25, 0.0, 1.0)
    fsta = 0.8
    if fstt > s.fst:
        fsta = 0.02
    s.fst = smooth(s.fst, fstt, fsta, dt)
    ovr = clamp((s.hip_pitch - max(df, 0.0) * P["HipFwd"] * la - 5.0) / 25.0, 0.0, 1.0) * (1.0 - s.dv) * (1.0 - s.bk) * s.fst
    lgs = 1.0 - (1.0 - P["FwdLegUp"]) * ovr
    lgs = lgs + (P["FastLegUp"] - lgs) * s.lgu
    agk = 1.0 - (1.0 - P["FastArmFwd"]) * s.lgu * clamp((0.0 - vf) / 200.0, 0.0, 1.0)
    for kq in range_(4):
        k = 3.0 - kq          # legs first (P19 round 3: an arm's contact limit reads the same-side leg of this frame)
        leg = 1.0 if k > 1.5 else 0.0
        side = 2.0 * (k - 2.0 * trunc_(k * 0.5)) - 1.0
        length = 60.0 + 25.0 * leg
        gain = 57.3 / length
        swing = P["ArmSwing"] + (P["LegSwing"] - P["ArmSwing"]) * leg
        settle = P["ArmDamp"] + (P["LegDamp"] - P["ArmDamp"]) * leg
        whip = 0.5 * swing
        loose = clamp(P["Looseness"], 0.0, 100.0) / 100.0 * (1.0 - s.rec * clamp(P["Regain"], 0.0, 100.0) / 100.0)
        mult = 1.0 + 9.0 * (1.0 - loose)
        zeta = 0.9 - 0.75 * loose
        kside = 1.0 + P["SideDiff"] * 0.5 * side
        kk = 980.0 / length * mult * kside
        cc = 2.0 * zeta * settle * sqrt(kk)
        kl = kk * 2.0
        cl = 2.0 * zeta * settle * sqrt(kl)
        # (arms: her lean tips them up behind her - the swing stops at shoulder height unless "Arms: back" itself asks for more)
        lo_uf = 0.0 - 45.0 * leg - min(75.0, max(88.0 - max(s.hip_pitch + s.sp_pitch, 0.0), max(max(P["ArmBack"], P["FastArmBack"] * s.fast), 0.0) * (1.0 + P["SideDiff"]) + 15.5)) * (1.0 - leg)
        hi_uf = 75.0 + 25.0 * leg + 75.0 * sup * (1.0 - leg)        # arms stretched forward: up to 150
        lo_us = -20.0 + (20.0 + fla0 * s.fast) * leg   # legs: 0 (P19 rounds 3-4: her calves / feet meet at -5..-7.5 measured; 0 keeps a 5 deg margin)
        lo_lf = 0.0 - 140.0 * leg
        hi_lf = 110.0 - 110.0 * leg
        lo_ls = -10.0 + 5.0 * leg
        hi_ls = 10.0 - 5.0 * leg
        # K3 (P19): her body stops the arm - the inward angle and the elbow bend limited by the contact maps for this swing and
        # the torso lean (last frame's), roll counted toward this arm (left: sp_roll, right: -sp_roll)
        # (the limits found after last frame's substeps, looking 0.1 s ahead along the swing; applied below as a stiff cushion inside
        # the substeps, NOT as hard stops: a hard stop pinned the elbow to a limit sweeping 12 deg / frame = a pop - fifth review 1)
        # this limb's target (round 3: ONE owner, P34): hover pose -> full-speed pose by her forward share, a little uneven left / right
        uneven = P["SideDiff"] * side
        full_f = 0.0 - (P["ArmBack"] + (P["FastArmBack"] - P["ArmBack"]) * s.fast) * (1.0 + uneven)
        full_f = full_f + (140.0 - full_f) * sup
        full_f = full_f + (0.0 - P["LegBack"] * lgs * (1.0 + uneven) - full_f) * leg
        full_s = P["ArmOut"] + (P["FastArmOut"] - P["ArmOut"]) * s.fast
        full_s = full_s + (6.0 - full_s) * sup
        full_s = full_s + (P["LegApart"] + (max(P["FastLegApart"], fla0) - P["LegApart"]) * s.fast - full_s) * leg
        full_l = P["ArmBend"] * (1.0 - uneven) * (1.0 - sup)
        full_l = full_l + (0.0 - P["LegBend"] * lgs * (1.0 - uneven) - full_l) * leg
        hov_s = P["LegSpread"] * leg - max(P["ArmDrop"], P["ArmDrop"] * agk) * (1.0 - leg)
        # flying another way the limbs lag behind the movement
        tfn = full_f * pw + P["Drift"] * (15.0 - 5.0 * leg) * pb * (agk + (1.0 - agk) * leg)
        tsn = hov_s + (full_s - hov_s) * pw + P["Drift"] * (0.0 - 15.0 * dr * side + (20.0 * pd * (1.0 - s.fast) - 10.0 * pu) * (1.0 - leg))      # (high speed: arms closed, sinking or not)
        tln = full_l * pw - P["Drift"] * 10.0 * pd * leg
        # the drop, seat first (pose B of Ben 2026-12-12): legs up and open in front of her, arms out and up, a little uneven
        tfn = tfn + ((30.0 + 48.0 * leg) * (1.0 + 0.06 * side * (2.0 * leg - 1.0)) - tfn) * s.sw
        tsn = tsn + (68.0 + (P["SeatLegs"] - 68.0) * leg + 4.0 * side * (1.0 - leg) - tsn) * s.sw
        tln = tln + (12.0 - 34.0 * leg - tln) * s.sw
        tfn = clamp(tfn * s.hang, lo_uf + 8.0, hi_uf - 8.0)
        # an arm never points higher than her shoulder (P36): how far out it may go with her body tilted tiltp forward and rolled rollup toward
        # the other side (the arm's direction turned by both: up = 0 where tan(out) = (cos tiltp + tan(fwd) sin tiltp) / tan(rollup))
        rollup = max(0.0 - side * (s.hip_roll + s.sp_roll), 0.0)
        tiltp = clamp(s.hip_pitch + s.sp_pitch, -60.0, 80.0)
        roomf = min(tfn, s.uf[k])
        room = datan2(dcos(tiltp) * dcos(roomf) + dsin(roomf) * dsin(tiltp), dsin(rollup) / max(dcos(rollup), 0.2) * dcos(roomf))
        room = clamp(room - 2.0, 8.0, 88.0)
        room = room + (88.0 - room) * max(sup * pw, s.dv)                    # (head down there is no "above her shoulder" - level flight and turns only)
        # (eased: for a level arm it is all or nothing - the limit came down in one frame and the arm jumped 16-24 deg with it, also in v0.03)
        rmt = 0.08
        if room < s.hus[k]:
            rmt = 0.03
        s.hus[k] = smooth(s.hus[k], room, rmt, dt)
        room = s.hus[k]
        # (arms stretched forward, only with ArmSuper: past 90 deg of swing "out" leads over her head - the higher the arm, the less; it swept across her face)
        room = min(room, max(88.0 - max(s.uf[k] - 80.0, 0.0) * 1.6, 8.0))
        hi_us = 40.0 + (max(room, s.k3lo[k * (1.0 - leg)] + 5.0) - 40.0) * (1.0 - leg)        # (her body comes first: the arm is never pressed into it)
        tsn = min(tsn * s.hang, hi_us - 5.0)
        tln = clamp(tln * s.hang, lo_lf, hi_lf)
        ff = 0.0 - afh * asofth * gain * swing * bsw
        if ff < 0.0:
            fw0 = 1.0 + (P["FwdLegUp"] * P["FwdLegUp"] - 1.0) * (1.0 - s.bk) * s.fst
            ff = ff * (1.0 + (fw0 + (P["FastLegUp"] * P["FastLegUp"] - fw0) * s.lgu - 1.0) * leg)
        if ff > 0.0 and vf < 0.0:
            # v0.10 (Ben 2026-12-13: "legs and arms going so far up with the first press of S"): BackSwing at normal speed, the high speed values with Shift
            bk0 = P["BackSwing"] * P["BackSwing"]
            bk1 = P["FastArmFwd"] + (P["FastLegUp"] - P["FastArmFwd"]) * leg
            ff = ff * (1.0 + (bk0 + (bk1 * bk1 - bk0) * s.lgu - 1.0) * clamp((0.0 - vf) / 200.0, 0.0, 1.0))
        if ff > 0.0:
            # v0.11 (Ben 2026-12-13): pushed back while she still flies forward or sideways - not a straight stop (BrakeSwing), not backwards yet (BackSwing)
            ff = ff * (1.0 + (P["SideSwing"] * P["SideSwing"] - 1.0) * (1.0 - s.bk) * (1.0 - clamp((0.0 - vf) / 200.0, 0.0, 1.0)))
        fsd = 0.0 - s.arf * side * gain * swing * bsw
        if knock:
            s.ufv[k] = s.ufv[k] + 400.0 * P["KnockJolt"] * kdir
        for j in range_(8):
            v0f = s.ufv[k]
            v0s = s.usv[k]
            x1, v1 = spring(s.uf[k], s.ufv[k], tfn, kk, cc, ff, h, lo_uf, hi_uf)
            s.uf[k] = x1
            s.ufv[k] = v1
            x2, v2 = spring(s.us[k], s.usv[k], tsn, kk, cc, fsd, h, lo_us, hi_us)
            if leg < 0.5 and x2 < s.k3lo[k]:
                x2 = s.k3lo[k]                                            # her body stops the arm (hard: a cushion let ArmDrop press it in)
                v2 = max(v2, 0.0)
            s.us[k] = x2
            s.usv[k] = v2
            x3, v3 = spring(s.lf[k], s.lfv[k], tln, kl, cl, 0.0 - whip * (v1 - v0f) / h, h, lo_lf, hi_lf)
            if leg < 0.5 and x3 > s.k3hi[k]:
                v3 = v3 - (1600.0 * (x3 - s.k3hi[k]) + 64.0 * v3) * h      # ... and straightens the elbow (stiff cushion, ~25 ms; 4x stiffer brought the pop back)
            s.lf[k] = x3
            s.lfv[k] = v3
            x4, v4 = spring(s.ls[k], s.lsv[k], 0.0, kl, cl, 0.0 - whip * (v2 - v0s) / h, h, lo_ls, hi_ls)
            s.ls[k] = x4
            s.lsv[k] = v4
        if leg < 0.5:
            # P19: the limits for where the swing ended this frame AND 0.1 s ahead along it (the stricter) - used by next frame's cushion
            rsg = 0.0 - side * s.sp_roll
            ufn = clamp(s.uf[k], lo_uf, hi_uf)
            ufa = clamp(s.uf[k] + s.ufv[k] * 0.1, lo_uf, hi_uf)
            ulo, lfh = k3_arm(s, ufn, s.sp_pitch, rsg)
            ula, lfa = k3_arm(s, ufa, s.sp_pitch, rsg)
            lgx = k3_leg(s, ufn, s.sp_pitch, rsg, s.o_uf[k + 2.0], s.o_us[k + 2.0])   # the same-side leg, already moved this frame (legs first)
            lga = k3_leg(s, ufa, s.sp_pitch, rsg, s.o_uf[k + 2.0], s.o_us[k + 2.0])
            ulo = max(ulo, lgx)
            ula = max(ulo, max(ula, lga))
            # the maps are of the HANG pose: on an AltUI pose they mean nothing - no limits while posing (fifth review 6; NOT faded with
            # the hang weight: that dropped them during every blend-in, 5 cm into her hip at the largest ArmDrop)
            kw = 1.0
            if pose:
                kw = 0.0
            # round 2: this frame's own limit also holds the angle SEEN (a fast lean outran last frame's); a bent elbow that is late makes the upper
            # arm give it room (smooth: the elbow is never snapped straight); up to 1 deg more while she blends in or out (maps = the full hang)
            late = max(s.lf[k] - lfh - 8.0, 0.0) * 0.5
            now_us = -20.0 + (ulo + late + (4.7 + clamp(0.0 - rsg, 0.0, 5.0)) * s.hang * (1.0 - s.hang) + 20.0) * kw
            ula = -20.0 + (ula + 20.0) * kw
            lfh = min(lfh, lfa)
            lfh = 110.0 - (110.0 - lfh) * kw
            s.k3lo[k] = ula
            s.k3hi[k] = lfh
            lfo = lfh + 25.0                     # the elbow SEEN: at most 25 deg past its limit (whip x 2 at full looseness threw it 75 past)
        else:
            now_us = -20.0
            lfo = 200.0
        kick = P["TreadKick"] * s.tread * leg
        ouf = clamp(s.uf[k] + fold_hip * leg + kick * side * dsin(s.tph), lo_uf, hi_uf)
        tknee = 0.0 - kick * 0.75 * (1.0 - side * dsin(s.tph + 60.0))
        lfk = min(s.lf[k], lfo) + fold_knee * leg
        if leg > 0.5 and rr > 0.001:
            # the floor as a LIMIT, solved after the swing: the knee bends at least as far back as keeps the ankle `rr` up with the thigh
            # where it really is now (a forward swing of a bent-back leg lowers the ankle: toes 1.3 cm in the floor, preview 2026-12-11)
            afl = hip0 + ouf                         # NOT `af` (her forward acceleration, read by the next leg and the lean)
            xk = clamp((s.leg - rr - s.thigh * dcos(afl)) / s.shin, -1.0, 1.0)
            kneed = 0.0 - datan2(sqrt(1.0 - xk * xk), xk) - afl - (sh0 - hip0)
            lfk = min(s.lf[k], kneed)
        # landing: the knee gives LandDepth, the thigh half of it forward (her foot stays under her), the arms go out
        s.o_uf[k] = clamp(ouf * scl + P["LandDepth"] * 0.5 * s.land * leg, lo_uf, hi_uf)
        s.o_lf[k] = clamp((lfk + tknee) * scl - P["LandDepth"] * s.land * leg, lo_lf, hi_lf)
        # her legs meet again behind each other when both open wide with the thighs high (> 75) or far back with the knees bent (leg maps)
        hi_o = max(hi_us, now_us) - 20.0 * leg * max(clamp((s.o_uf[k] - 75.0) / 25.0, 0.0, 1.0), clamp((0.0 - s.o_lf[k] - 80.0) / 40.0, 0.0, 1.0) * clamp((0.0 - s.o_uf[k] - 15.0) / 15.0, 0.0, 1.0))
        # (straight knees past 92 deg forward: her feet and calves cross from 10 deg of spread on - leg map 2026-12-12, build\legmap.txt)
        hi_o = hi_o - 12.0 * leg * clamp((s.o_lf[k] + 30.0) / 30.0, 0.0, 1.0) * clamp((s.o_uf[k] - 92.0) / 8.0, 0.0, 1.0)
        s.o_us[k] = clamp(max(s.us[k], now_us) * scl + P["LandArms"] * s.land * (1.0 - leg), lo_us, hi_o)
        # (the forearm's own inward swing counts too: 0.55 = the hand's share of the arm's length; the room left = what the upper arm has over)
        s.o_ls[k] = clamp(max(s.ls[k], 0.0 - max(s.us[k] - now_us, 0.0) / 0.55) * scl, lo_ls, hi_ls)
    # toes: pointed while hanging / streamlined; landing = on the balls of her feet: the bent leg lifts the ankle by r, the foot tips just
    # far enough down (asin(r / 15 cm)) that the toes stay on the floor
    lth = P["LandDepth"] * 0.5 * s.land
    ltr = clamp(s.leg * (1.0 - dcos(lth)) / 15.0, 0.0, 0.95)
    ltoe = datan2(ltr, sqrt(1.0 - ltr * ltr)) * s.fk - lth             # (Fly off: the body comes down instead, the foot stays flat)
    toeh = (P["ToePoint"] + (P["LegToes"] - P["ToePoint"]) * max(pw, pu * clamp(P["Drift"], 0.0, 1.0))) * s.hang * scl * (1.0 - s.sw) + 25.0 * seat * scl + ltoe
    s.toe[0] = toeh
    s.toe[1] = toeh
    # round 4 (P43): the landing lowers her BODY by what her legs take away, her soles stay on the floor. Her soles above her standing level, from the angles seen:
    # (two-bone leg between her standing legs and the hang pose, the foot = heel / ball standing, toe / heel hanging; build\\r4\\solefit.py: 1 cm rms on her mesh)
    sole = 100.0
    for k in range_(2):
        kl = k + 2.0
        st0 = (4.5 - 7.7 * k) * (1.0 - s.hang) + hip0 * s.hang
        ss0 = (0.0 - 5.4 - 6.1 * k) * (1.0 - s.hang) + sh0 * s.hang
        wt = st0 + s.o_uf[kl] * s.alpha - s.hip_pitch
        ws = ss0 + (s.o_uf[kl] + s.o_lf[kl]) * s.alpha - s.hip_pitch
        tip = (s.toe[k] - s.o_uf[kl] - s.o_lf[kl]) * s.alpha + s.hip_pitch
        fts = max(11.5 * dcos(tip) - 6.0 * dsin(tip), 14.9 * dcos(tip) + 7.5 * dsin(tip))
        fth = max(17.64 * dcos(tip) + 4.36 * dsin(tip), 14.0 * dcos(tip) - 5.0 * dsin(tip))
        sole = min(sole, 95.2 - (s.thigh * dcos(wt) + s.shin * dcos(ws) + fts + (fth - fts + 0.5 * k) * s.hang) * dcos(s.o_us[kl] * s.alpha))
        sole = min(sole, 95.2 - (s.thigh * dcos(wt) + 7.0) * dcos(s.o_us[kl] * s.alpha))      # her knee (7 cm of flesh below the joint): the lowest point after a steep dive
    if air:
        s.gnd = 0.0
    dwt = s.gnd                                                        # 1 from touchdown on; over the last 0.12 s of the fall it comes in
    if air and s.wair > 0.5:
        dwt = 1.0 - clamp(high / max(s.vdm * 0.12, 3.0), 0.0, 1.0)
        dwt = dwt * dwt * (3.0 - 2.0 * dwt)
    if fly:
        s.gnd = 0.0
        s.drop = smooth(s.drop, 0.0, P["BlendIn"] * 0.2, dt)
        if abs(s.drop) < 0.05:
            s.drop = 0.0
    else:
        # (like a fall, never a step; a little below 0 = up: between the hang pose and standing her feet reach 2 cm through the floor)
        s.drop = clamp(dwt * max(sole, -4.0), s.drop - 500.0 * dt, s.drop + max(150.0, s.vdm * 0.6) * dt)


def cam_reset(s, inp):
    """A flight starts: the trail the game's own lag has at this speed (s.cgl = its lag speed, s.cgm = its longest distance), so the camera does
    not step when ours takes over."""
    f = clamp(s.cgl, 1.0, 59.99)
    k = f / (1.0 - f / 60.0)
    s.ctc = 1.0 / k
    s.cmx = 0.0 - inp.get("vx", 0.0) / k
    s.cmy = 0.0 - inp.get("vy", 0.0) / k
    s.cmz = 0.0 - inp.get("vz", 0.0) / k
    n = sqrt(s.cmx * s.cmx + s.cmy * s.cmy + s.cmz * s.cmz)
    if s.cgm > 0.5 and n > s.cgm:
        s.cmx = s.cmx * s.cgm / n
        s.cmy = s.cmy * s.cgm / n
        s.cmz = s.cmz * s.cgm / n


def cam_step(s, inp, P):
    """Round 4 (P41): how far the camera trails behind her (cm, world, from her to the camera's anchor) - written as the spring arm's
    TargetOffset with Unreal's own lag off. Built on her velocity: exact for any frame time, and the same whether we tick before or after her movement.
    CamFollow f = Unreal's lag speed at an even 60 fps (its lag leaves out one frame's movement): real speed f / (1 - f / 60), glued at 60.
    s.ctc = the follow time in use: eased from the game's own (0.2 s), so neither the take-over nor the slider steps."""
    f = clamp(P["CamFollow"], 1.0, 60.0)
    tc = (1.0 - f / 60.0) / f
    s.ctc = tc + (s.ctc - tc) * exp(0.0 - inp.get("dt", 0.016) / 0.2)
    e = 0.0
    w = 0.0
    if s.ctc > 0.0002:
        e = exp(0.0 - inp.get("dt", 0.016) / s.ctc)
        w = (1.0 - e) * s.ctc
    s.cmx = s.cmx * e - inp.get("vx", 0.0) * w
    s.cmy = s.cmy * e - inp.get("vy", 0.0) * w
    s.cmz = (s.cmz - s.lift) * e - inp.get("vz", 0.0) * w
    n = sqrt(s.cmx * s.cmx + s.cmy * s.cmy + s.cmz * s.cmz)
    if P["CamMaxBehind"] > 0.5 and n > P["CamMaxBehind"]:
        s.cmx = s.cmx * P["CamMaxBehind"] / n
        s.cmy = s.cmy * P["CamMaxBehind"] / n
        s.cmz = s.cmz * P["CamMaxBehind"] / n


from flight_k3 import k3_arm, k3_leg, TABLE as K3_TABLE  # noqa: E402  (generated; it imports clamp / trunc_ from here)

COMPILED = (spring, softcap, ease2, rest, k3_arm, k3_leg, reset, step, cam_reset, cam_step)
