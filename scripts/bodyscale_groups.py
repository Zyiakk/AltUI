#!/usr/bin/env python3
"""Bone groups of ABP_BodyScale – the single source for the generator (gen_bodyscale.py), the converter (bodypak) and the manager UI.
Groups and bones follow the Nexus body 783 (proven in game); variables stay vectors so a per-axis mode needs no ABP change.
Every node is Additive (multiplies the animated scale): Replace nodes crashed NvCloth's fabric cooker when clothes were put on
(three crashes, Additive at the same scales does not). A modified bone's children inherit the change (FCSPose re-derives them from
their local transforms), so the scale along a chain compounds: the table stores NET scales per group and Apply Body Scales sets each
node to net(group) / net(parent group) - see PARENT_GROUP."""
import hashlib

ABP_PATH = "/Game/Mod/AltUI/ABP_BodyScale"; ABP_CLASS = "ABP_BodyScale_C"
STRUCT_PATH = "/Game/Mod/AltUI/S_BodyScale"
TABLE_NAME = "Body_Scale"; ROW_NAME = "Default"
# The prefix says out loud that the pak is built for AltUI; Body_ is what releases up to 1.4.0 wrote and stays
# readable, so bodies converted with those keep working and their saved selection survives.
MOD_PREFIX = "BodyAltUI_"                   # what the converter writes
MOD_PREFIXES = ("BodyAltUI_", "Body_")      # what the manager's scan accepts

# (variable, bones, ModifyBone ScaleMode) - Additive everywhere, see above
GROUPS = [
    ("Breasts", ["Breast_L", "Breast_R"], "Additive"),
    ("GlutesHips", ["Hip_L", "Hip_R"], "Additive"),
    ("Thighs", ["thigh_l", "thigh_r"], "Additive"),
    ("LowerThighs", ["thigh_twist_01_l", "thigh_twist_01_r"], "Additive"),
    ("UpperCalfs", ["calf_l", "calf_r"], "Additive"),
    ("LowerCalfs", ["calf_twist_01_l", "calf_twist_01_r"], "Additive"),
    ("Upperarms", ["upperarm_l", "upperarm_r"], "Additive"),
    ("Lowerarms", ["lowerarm_l", "lowerarm_r"], "Additive"),
    ("Hands", ["hand_l", "hand_r"], "Additive"),
    ("Feet", ["foot_l", "foot_r"], "Additive"),
    ("Waist", ["Morph_Waist"], "Additive"),   # the game's own waist morph bone (child of spine_01, no children); added after the others - older Body_Scale rows lack it
    ("Pelvis", ["pelvis"], "Additive"),          # hip width: sideways only (AXES), children compensated (PARENT_GROUP)
    ("PelvisSpine", ["spine_01"], "Additive"),   # no factor of its own: net (1,1,1) / net(Pelvis) keeps the upper body as it was
]
# 2026-12-25 (spec kopfgroesse): head and neck - NOT in GROUPS: GROUPS is S_BodyScale (a converted body's defaults, internal member names
# carry the position, GAZE_MEMBERS follow them), so these groups have no body default (always 1) and the converter does not read them
HEAD_GROUPS = [("Neck", ["neck_01"], "Additive"), ("Head", ["head"], "Additive")]
ALL_GROUPS = GROUPS + HEAD_GROUPS   # ABP_BodyScale variables / nodes, Apply Body Scales
NO_DEFAULT = {v for v, _, _ in HEAD_GROUPS}
# per-axis weight of a slider factor (x = along the bone): axis = 1 + w * (f - 1), so 1 = the full factor, 0 = untouched. Limbs get
# thicker only, hands grow in every direction, feet longer + wider (foot: y = length, z = width); the waist follows the direction of the
# game's Female_Morph_Waist (Morph_Waist scale (-0.1, -0.4, 0) per unit -> x:y = 1:4, z untouched)
AXES = {v: (0, 1, 1) for v, _, _ in GROUPS}; AXES["Hands"] = (1, 1, 1); AXES["Waist"] = (0.25, 1, 0)
AXES["Breasts"] = (0.571, 1, 1); AXES["GlutesHips"] = (1, 1, 1)
AXES["Head"] = (1, 1, 1); AXES["Neck"] = (1, 1, 1)   # neck: every axis has its own slider (AXIS_SLIDERS), x = along the bone
# groups whose axes are driven by different sliders (x, y, z); every other group: its one slider on all three (axis_sliders)
AXIS_SLIDERS = {"Neck": ("NeckLength", "NeckThick", "NeckThick")}   # neck_01 local X = along the bone: head sits at (7.48, 0, 0) (measured 2026-12-25)
AXES["Pelvis"] = (0, 0, 1); AXES["PelvisSpine"] = (0, 0, 0)   # pelvis local Z = sideways (measured 2026-10-09, REFSKELT)
BONE_GROUP = {b: v for v, bs, _ in GROUPS for b in bs}
# nearest scaled ancestor of each group's bones (skeleton: foot < calf < thigh, calf_twist < calf, thigh_twist < thigh, hand < lowerarm < upperarm)
PARENT_GROUP = {"LowerThighs": "Thighs", "UpperCalfs": "Thighs", "LowerCalfs": "UpperCalfs", "Feet": "UpperCalfs", "Lowerarms": "Upperarms", "Hands": "Lowerarms",
                "Thighs": "Pelvis", "GlutesHips": "Pelvis", "PelvisSpine": "Pelvis", "Head": "Neck"}   # UE inherits scale per component index (FTransform::Multiply), so net / parent compensates even with other bone axes
BONE_PARENT = {}
for g, pg in PARENT_GROUP.items():
    for b, pb in zip(dict((v, bs) for v, bs, _ in ALL_GROUPS)[g], dict((v, bs) for v, bs, _ in ALL_GROUPS)[pg]):
        BONE_PARENT[b] = pb


def descendants(bone):
    """Scaled bones below `bone` (transitively), from BONE_PARENT."""
    out = [b for b, pb in BONE_PARENT.items() if pb == bone]
    for b in list(out):
        out += descendants(b)
    return out
# Floor compensation (measured 2026-09-21, AltUI_Log "geom" lines): the height slider scales the mesh about its origin, which sits above the
# sole (ball_l already 4.2 cm below it: heels pose) - everything below the origin lifts by (1 - h) x its depth. The feet slider scales foot_l/r
# about the ankle (7.4 cm above the origin): the heel under the joint moves with the full factor, the toes (own ball joint) hardly at all.
# Two additive component-space translations in ABP_BodyScale put the sole back: root by S(1 - 1/h) (component space is scaled by h afterwards)
# and foot_l/r by A(f - 1). S, A are calibration constants (cm).
SOLE_BELOW_ORIGIN = 7.0   # S: sole depth below the mesh origin at scale 1
ANKLE_TO_SOLE = 10.0      # A: ankle-to-sole distance in the scaled (y/z) foot axes
SHIFTS = [("RootShift", ["root"]), ("FeetShift", ["foot_l", "foot_r"])]   # ABP vector variables (Z used) and the bones they translate
# Leg spacing: the thigh joints sideways (X = Jodi's left), the whole leg moves along. Behind the scale nodes: pelvis' scale would scale a shift
# made before it (children are derived again from their local transforms). No turning: it crosses the legs while walking (leg spacing notes, 2026-11-07)
LATE_SHIFTS = [("LegShiftL", ["thigh_l"]), ("LegShiftR", ["thigh_r"])]


def root_shift(h):
    """Component-space Z shift of the root bone for height factor h (0 at 1.0; negative = down)."""
    return SOLE_BELOW_ORIGIN * (1.0 - 1.0 / h)


def feet_shift(f):
    """Component-space Z shift of the foot bones for feet factor f (0 at 1.0; negative = down)."""
    return ANKLE_TO_SOLE * (f - 1.0)


# slider key -> groups it drives (uniform factor on y and z of every group)
SLIDERS = [("Breast", ["Breasts"]), ("Glutes", ["GlutesHips"]), ("Thighs", ["Thighs", "LowerThighs"]),
           ("Calves", ["UpperCalfs", "LowerCalfs"]), ("Arms", ["Upperarms", "Lowerarms"]), ("Hands", ["Hands"]), ("Feet", ["Feet"]),
           ("Height", []),   # no bone group: the whole mesh component is scaled (SetRelativeScale3D) - physics, cloth and attachments follow, works without the ABP
           ("Waist", ["Waist"]),   # appended last: factor arrays saved before it (8 entries) are padded (Body Scale Factors)
           # 2026-10-09 (spec body-physics): appended, the first nine keep their index
           ("Pelvis", ["Pelvis", "PelvisSpine"]),
           ("BreastAngle", []), ("GlutesAngle", []),          # ABP rotation (ROTATIONS), degrees
           ("BreastJiggle", []), ("BreastSoft", []), ("GlutesJiggle", []), ("GlutesSoft", []),   # the game's physics (Apply Body Physics); *Soft: RETIRED
           ("Nipple", []),                                     # morph "Nipple", only while the chest is uncovered
           ("LegSpacing", []),                                 # 2026-11-07: ABP translation (LATE_SHIFTS), cm per side, right = wider
           ("Head", ["Head"]), ("NeckLength", ["Neck"]), ("NeckThick", ["Neck"])]   # 2026-12-25: head + neck (HEAD_GROUPS); the neck takes two (AXIS_SLIDERS)
N_SLIDERS = len(SLIDERS); HEIGHT_INDEX = 7
OLDEST_PADDED = 8   # shortest saved array that is padded with NEUTRAL (from before the waist slider); shorter = another layout, ignored
NEUTRAL = [1.0] * 10 + [0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0] + [1.0, 1.0, 1.0]   # factor that changes nothing, per SLIDERS entry


def axis_sliders(v):
    """Slider key per axis (x, y, z) of group v: AXIS_SLIDERS where a group has more than one slider, else its one slider three times."""
    if v in AXIS_SLIDERS: return AXIS_SLIDERS[v]
    k = next(k for k, gs in SLIDERS if v in gs); return (k, k, k)


ROTATIONS = [("BreastAngle", ["Breast_L", "Breast_R"]), ("GlutesAngle", ["Hip_L", "Hip_R"])]   # ABP Rotator variables: Roll = degrees about component X (sideways)
PHYS_BONES = {"Breast": ["Breast_L", "Breast_R"], "Glutes": ["Hip_L", "Hip_R"]}   # the game's simulated bodies (Character_Base.Enable Boobs Physics)
# Options "Clothes follow the body shape" (2026-11-15): NvCloth scales the position of a garment's collision capsules with the bone,
# never their radius (ClothingSimulationNv.cpp), so a grown body outgrows them and the cloth falls in. The switch shortens how far
# simulated cloth may leave its skinned place (SetClothMaxDistanceScale on every mesh component of the wearer): 1 - growth * GAIN,
# not below MIN; growth = the largest factor above 1 among these sliders (shrinking pulls the body away from the cloth).
CLOTH_FIT_SLIDERS = ["Breast", "Glutes", "Thighs", "Waist", "Pelvis"]
CLOTH_FIT_GAIN = 2.0; CLOTH_FIT_MIN = 0.2
RETIRED = {"BreastSoft", "GlutesSoft"}   # 2026-10-10: mass scale changes nothing - UE 4.27 joint drives are acceleration drives (ConstraintDrives.cpp
                                        # bIsAccelerationDrive = true), mass-independent. Kept as array slots (neutral) so saved arrays keep their indices; no row.
ALL_BODIES = {"Height", "BreastJiggle", "GlutesJiggle", "Nipple"}   # work without ABP_BodyScale (component / physics / morph)
DISPLAY = {"BreastAngle": "deg", "GlutesAngle": "deg", "BreastJiggle": "pct", "GlutesJiggle": "pct", "Nipple": "num", "LegSpacing": "num"}   # default "x" (x1.00)
GROUP_HEADS = {"Head": "Lbl_ScGrpHead", "Breast": "Lbl_ScGrpBody", "BreastAngle": "Lbl_ScGrpBreast", "Pelvis": "Lbl_ScGrpGlutes"}   # a heading line above these rows


def content_rows():
    """The bone-scale rows of a content view (look / outfit / preset), laid out like the Body Shape page: SLIDER_ORDER with the
    group headings, so "Angle" and "Jiggle" stand under "Breast" / "Glutes & hips" as they do there (2026-11-10: in SLIDERS order
    without headings the two pairs could not be told apart). Entries (kind, string key, slider index): kind "row" = one value
    (index into the factor array); "head" = a heading line, index = the smallest of its group's rows (shown once the saved
    array reaches that row)."""
    idx = {k: i for i, (k, _) in enumerate(SLIDERS)}
    order = [k for k in SLIDER_ORDER if k not in RETIRED]
    out = []
    for n, k in enumerate(order):
        if k in GROUP_HEADS:
            ends = [m for m in range(n + 1, len(order)) if order[m] in GROUP_HEADS]
            members = order[n:ends[0] if ends else len(order)]
            out.append(("head", GROUP_HEADS[k], min(idx[m] for m in members)))
        out.append(("row", "Lbl_Sc" + k, idx[k]))
    return out


def member_internal(i, name):
    """Internal name of member i of S_BodyScale (same formula as bpdsl.struct: <Name>_<2+2i>_<MD5(path/name)>)."""
    return "%s_%d_%s" % (name, 2 + 2 * i, hashlib.md5((STRUCT_PATH + "/" + name).encode()).hexdigest().upper())


# 2026-12-12 (look-at): degrees one full gaze morph (Face_Eye2Left/Right/Up/Down) turns the eyes on this body (average of both
# eyes, or the single measurable eye), measured by bodypak (gazemeasure.py), float members APPENDED behind the groups - the groups
# keep their index and internal name; a table written before has none of them and reads 0 (the manager's Apply Body Gaze then
# uses the game body's angles, lookat.GAZE_DEFAULT_DEG)
GAZE_MEMBERS = ["GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg"]


def struct_members():
    """(member, internal name, "vector" | "float") of S_BodyScale in struct order: the groups (vectors), then GAZE_MEMBERS (floats)."""
    kinds = [(v, "vector") for v, _, _ in GROUPS] + [(v, "float") for v in GAZE_MEMBERS]
    return [(v, member_internal(i, v), k) for i, (v, k) in enumerate(kinds)]


FACTOR_MIN, FACTOR_MAX = 0.5, 2.0
# per-slider factor ranges (in-game findings 2026-09-19): height 1.2 still fits through doors, feet tip beyond 1.1, hands/arms/legs bend
RANGES = {"Height": (0.9, 1.2), "Feet": (0.8, 1.1), "Hands": (0.8, 1.3), "Arms": (0.7, 2.0), "Calves": (0.8, 1.8), "Thighs": (0.8, 1.8), "Breast": (0.7, 1.7),
          "Waist": (1.5, 0.6)}   # waist: reversed (left = wider) like the game's own waist slider; 0.6 on y = one more full vanilla morph
RANGES.update({"Pelvis": (0.8, 1.3), "BreastAngle": (-15.0, 15.0), "GlutesAngle": (-15.0, 15.0), "BreastJiggle": (0.0, 1.0), "GlutesJiggle": (0.0, 1.0),
               "Nipple": (-1.0, 1.0), "LegSpacing": (-3.0, 3.0),
               "Head": (0.8, 1.25), "NeckLength": (0.8, 1.4), "NeckThick": (0.8, 1.4)})   # start values, tuned in the game test
SLIDER_ORDER = ["Height", "Head", "NeckLength", "NeckThick", "Breast", "Waist", "Glutes", "Thighs", "Calves", "Arms", "Hands", "Feet",
                "BreastAngle", "BreastJiggle", "Nipple", "Pelvis", "LegSpacing", "GlutesAngle", "GlutesJiggle"]   # rows on the Body Shape page (the factor array keeps SLIDERS' order)
FIRST_ROWS = ["Height", "Breast", "Waist", "Glutes", "Thighs", "Calves", "Arms", "Hands", "Feet"]   # rows whose panel texts are listed by hand (gen_widgets PANEL_TEXTS); the others follow from SLIDER_ORDER
# The game's breast / waist values are the Alpha of an "Apply Additive" node in Jodi_Anim (Female_Morph_Breasts = scale of Breast_L/R,
# Female_Morph_Waist = scale of Morph_Waist); FInputScaleBias::ApplyTo clamps that Alpha to 0..1 in the engine (InputScaleBias.cpp), so
# values outside 0..1 change nothing (checked 2026-09-21, an extended -0.5..1.5 range had no visible effect). Beyond 100 % the bone
# slider "Breast" (Breast_L/R via ABP_BodyScale) takes over.
VANILLA_RANGE = (0.0, 1.0)


def factor_range(key):
    """(factor at slider 0, factor at slider 1) - may be descending (Waist)."""
    return RANGES.get(key, (FACTOR_MIN, FACTOR_MAX))


def slider_factor(v, key=None):
    """Slider 0..1 -> factor within the slider's range."""
    lo, hi = factor_range(key); return lo + (hi - lo) * v


def slider_value(f, key=None):
    lo, hi = factor_range(key); return (f - lo) / (hi - lo)
