"""reactions - the Reactions tab's entries and fields: AltUI's own AltUI_Entries / AltUI_Fields (/Game/Mod/AltUI/), drawn by the Mods
tab's page builder (MOD_UI.md). One source for the tables, the string keys of the labels and the tests.
Spec internal design notes ("Tab Reactions", "Seite Gaze").

The page builder shows the entries of pak "AltUI" on the Reactions tab and every other mod's on the Mods tab. Captions, labels and
choice options of AltUI's rows are keys of the strings table: Scan Mod Entries puts them through T (other mods' rows stay as they are).
Ranges: BenenG47's RANGES (internal design notes), defaults lookat.DEFAULTS."""
import modui as mu
import lookat

PAK = "AltUI"                                                  # the pak name of AltUI (row of DLC_MainTable, key prefix "AltUI/")
PAGE = "Reactions"                                             # the tab
ENTRIES_PATH = mu.M + "/" + mu.ENTRIES_TABLE; FIELDS_PATH = mu.M + "/" + mu.FIELDS_TABLE
LOOKAT_CLASS = mu.M + "/BP_AltUILookAt.BP_AltUILookAt_C"      # = gen_lookat.LOOKAT_CLASS (test)

ENTRIES = {"Gaze": {"Caption": "React_Gaze", "Actor": LOOKAT_CLASS, "Order": 1}}

# BenenG47's slider ranges (key -> min, max, step), copied from his generator (the test compares)
RANGES = {
    "Cone": (10, 120, 1), "ConeMargin": (0, 30, 1), "MinDist": (0, 200, 5), "MaxDist": (100, 3000, 50), "FirstPersonDist": (0, 100, 1),
    "CheckRate": (1, 30, 1), "EyeSideMax": (0, 25, 0.5), "EyeUpMax": (0, 20, 0.5), "EyeDownMax": (0, 20, 0.5), "EyeSpeed": (1, 60, 1),
    "NoticeDelay": (0, 3, 0.05), "FadeTime": (0.05, 3, 0.05), "HeadShare": (0, 100, 1), "NeckShare": (0, 100, 1), "SpineShare": (0, 100, 1), "ArmFollow": (0, 100, 1),
    "HeadYawMax": (0, 90, 1), "HeadUpMax": (0, 60, 1), "HeadDownMax": (0, 60, 1), "HeadSpeed": (0.5, 20, 0.5), "LidDown": (0, 1, 0.05),
    "LidUp": (0, 0.5, 0.01), "BlinkJump": (1, 60, 1), "SaccadeSize": (0, 5, 0.1), "SaccadeMin": (0.1, 10, 0.1), "SaccadeMax": (0.1, 10, 0.1),
    "GlanceMin": (1, 60, 1), "GlanceMax": (1, 60, 1), "GlanceFor": (0.1, 5, 0.1), "GlanceSize": (0, 40, 1),
    "FollowStrength": (0, 150, 1), "SmileAmount": (0, 100, 1), "SmileIn": (0.05, 3, 0.05), "SmileHold": (0, 10, 0.1),
    "SmileOut": (0.05, 5, 0.05), "SmileChance": (0, 100, 1), "NoticeCooldown": (0, 60, 1), "TiltDeg": (0, 20, 0.5),
    "TiltAfter": (0, 20, 0.5), "TiltIn": (0.1, 5, 0.1), "Boldness": (0, 100, 1), "ShyDown": (0, 30, 1),
}
CHOICE_OPTIONS = ["RG_Opt_Body", "RG_Opt_PoseHead"]            # "Head turns from": 0 = her body, 1 = the pose's head

# the page of "Gaze", top to bottom: ("H", id, label key, folded) = a header; a plain name = the field of that key; "On" = GazeOn
GAZE_LAYOUT = [
    "On",
    ("H", "H_When", "RG_H_When", False), "Play", "Moving", "Scoot", "Flying", "AltCams", "Photo", "Poses", "Closeup",
    "Cone", "MaxDist", "FollowStrength", "Glances", "SmileAmount", "TiltDeg", "Boldness",
    ("H", "H_Situations", "RG_H_Advanced_Situations", True), "ConeMargin", "MinDist", "FirstPersonDist", "CheckRate", "RealTime",
    "HeadFromPlay", "HeadFromAltCams", "HeadFromPhoto", "HeadFromCloseup",
    ("H", "H_Eyes", "RG_H_Advanced_Eyes", True), "EyeSideMax", "EyeUpMax", "EyeDownMax", "EyeSpeed", "NoticeDelay", "FadeTime",
    ("H", "H_Head", "RG_H_Advanced_Head", True), "HeadShare", "NeckShare", "SpineShare", "ArmFollow", "HeadYawMax", "HeadUpMax",
    "HeadDownMax", "HeadSpeed",
    ("H", "H_Lids", "RG_H_Advanced_Lids", True), "LidDown", "LidUp", "BlinkOnJump", "BlinkJump",
    ("H", "H_Alive", "RG_H_Advanced_Alive", True), "Saccades", "SaccadeSize", "SaccadeMin", "SaccadeMax", "GlanceMin", "GlanceMax",
    "GlanceFor", "GlanceSize",
    ("H", "H_Reactions", "RG_H_Advanced_Reactions", True), "NoticeBlink", "NoticeSmile", "SmileIn", "SmileHold", "SmileOut",
    "SmileChance", "NoticeCooldown", "Tilt", "TiltAfter", "TiltIn", "ShyDown",
]


def field_type(key):
    if key == "On" or isinstance(lookat.DEFAULTS.get(key), bool): return "Toggle"
    if key.startswith("HeadFrom"): return "Choice"
    return "Slider"


def fields():
    """AltUI_Fields: row name -> field (mu.FIELD_MEMBERS). Search and Pin first (the plan's order: nothing is fixed above the page), then
    GAZE_LAYOUT, the button Reset last. NoQuickMenu on every toggle and button but On."""
    out = {"RG_Search": {"Entry": "Gaze", "Key": "Search", "Type": "Search", "Label": "", "Order": 1},
           "RG_Pin": {"Entry": "Gaze", "Key": "Pin", "Type": "Pin", "Label": "", "Order": 2}}
    order = 2
    for item in GAZE_LAYOUT:
        order += 1
        if isinstance(item, tuple):
            _, hid, label, folded = item
            out["RG_" + hid] = {"Entry": "Gaze", "Key": hid, "Type": "Header", "Label": label, "Min": 1.0 if folded else 0.0, "Order": order}
            continue
        t = field_type(item); f = {"Entry": "Gaze", "Key": item, "Type": t, "Label": "RG_" + item, "Order": order}
        if t == "Slider": lo, hi, st = RANGES[item]; f.update(Min=float(lo), Max=float(hi), Step=float(st))
        elif t == "Choice": f["Options"] = list(CHOICE_OPTIONS)
        out["RG_" + item] = f
    out["RG_Reset"] = {"Entry": "Gaze", "Key": "Reset", "Type": "Button", "Label": "RG_Reset", "Order": order + 1}
    for f in out.values():
        if f["Type"] in mu.QUICK_TYPES and f["Key"] != "On": f["NoQuickMenu"] = True
    return out


def label_keys():
    """Every string key the Reactions tab's rows name (entry captions, field labels, choice options) - Task 11 fills them."""
    keys = [e["Caption"] for e in ENTRIES.values()]
    for f in fields().values():
        if f["Label"]: keys.append(f["Label"])
        keys += f.get("Options", [])
    return list(dict.fromkeys(keys))
