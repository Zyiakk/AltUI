"""Share as JSON (internal design notes): the format. AltUI writes and reads it in Blueprint (share_bp.py
generates both from the schemas here); encode() is the same writer in Python, for test data and the docs.

Document: {"altui": "share", "version": 1, "entries": [entry, ...], "mods": {pak: caption}} - keys in any order.
Entry: {"kind": "look"|"outfit"|..., "name": str, "data": {...}, "refs": [{"type", "item", "label", "mod"}, ...]}."""

FORMAT = "share"; VERSION = 1
KINDS_P1 = ["look", "outfit"]
KINDS = KINDS_P1 + ["face", "appearance", "bodypreset", "modpreset", "pose"]   # the rest: plan 2 - read, counted, skipped
REF_TYPES = ["clothes", "hair", "makeup", "skin", "body", "modentry"]

# token kinds of the Blueprint tokenizer (ShTokK)
TOK = {"{": 1, "}": 2, "[": 3, "]": 4, ":": 5, ",": 6, "str": 7, "num": 8, "true": 9, "false": 10, "null": 11,
       "bulk": 12}   # a long list of numbers after a key, as one token (its text): an animated pose's tracks (2026-12-11)
BULK_MIN = 1024       # a part between strings at least this long that is ':' + a list of only numbers becomes one "bulk" token
MAX_TOKENS = 400000   # bound of every token loop (a 50-look package has about 60 000)
MAX_LIST = 2000       # entries of one array / map that are read
MAX_FIELDS = 200      # keys of one object that are read (unknown ones included)

# value types: str (Name or String), num (float), bool, color (LinearColor -> [r, g, b, a]), bcolor (Color, bytes -> [r, g, b, a]),
# strs (array of names), nums (array of floats), map_color / map_num / map_bcolor (keys are strings), map_list (name -> MakeupDataStruct.List),
# mut (S_Mutation)
VALUE_TYPES = ["str", "num", "bool", "color", "bcolor", "strs", "nums", "map_color", "map_num", "map_bcolor", "map_list", "mut", "map_str", "rot", "rots",
               "vec", "vecs", "tf", "tfs", "props", "partner"]   # map_str: name -> string; vec [x, y, z]; tf [x, y, z, pitch, yaw, roll, sx, sy, sz];
# props: list of [mesh, bone, tf] (S_PoseProp); partner: an object of PARTNER_SCHEMA (S_PosePartner), {} = none
SNAP_SCHEMA = [("Worn", "strs"), ("Makeup", "map_list"), ("Skin", "str"), ("Hair", "str"), ("Colors", "map_color"), ("HairColor", "color"),
               ("Boobs", "num"), ("Waist", "num"), ("Hip", "num"), ("Body", "str"), ("Scales", "nums"), ("SlotColors", "map_color"),
               ("EyeColors", "map_color"), ("MakeupColors", "map_color"), ("Face", "map_num"), ("FaceAdd", "bool"), ("Mutation", "mut"),
               ("OilOn", "bool"), ("Oil", "num"), ("SlotMats", "map_str"),
               ("Damage", "map_num"),   # the damage of the look's pieces (2026-11-23); absent / empty = none kept
               ("SlotSheer", "map_color")]   # see-through slots (sheer.py, 2026-12-02: <piece>#<slot|*> -> R on, G keep pattern, A amount); absent = none
MUT_SCHEMA = [("Color", "num"), ("Glow", "num"), ("Veins", "bool"), ("Eyes", "bool"), ("Skin", "str"), ("Story", "bool")]
OUTFIT_SCHEMA = [("Pieces", "map_bcolor"), ("SlotColors", "map_color"), ("SlotMats", "map_str"), ("SlotSheer", "map_color")]   # the game's Outfit_Struct.clothes + AltUI's OutfitColors / OutfitMats of it
# part 2 (internal design notes): field names are the members of the saved structs
FACE_SCHEMA = [("Values", "map_num"), ("FaceAdd", "bool")]                                       # S_Face
BODYP_SCHEMA = [("Body", "str"), ("Factors", "nums"), ("Boobs", "num"), ("Waist", "num")]        # S_BodyPreset
MODP_SCHEMA = [("Entry", "str"), ("Values", "map_num"), ("Colors", "map_color"), ("Texts", "map_str"), ("Off", "strs")]   # S_ModPreset; Entry = "<pak>/<row>" in the export
APP_SCHEMA = [("HairstyleName", "str"), ("MakeupData", "map_list"), ("SkinName", "str"), ("HairColor", "color"), ("Waist", "num"), ("Hip", "num"),
              ("BoobsSize", "num"), ("EyeColors", "map_color"), ("MakeupColors", "map_color"), ("Mutation", "mut"), ("OilOn", "bool"), ("Oil", "num")]   # the game's MakeupPreset_Struct + AltUI's PresetColors

# a custom pose (S_JodiPose, cposes.py): bones and their local rotations, the pelvis' tilt and height, the gaze. A rotator ("rot",
# a list of them "rots") is [pitch, yaw, roll] in degrees, rounded to ROT_DECIMALS places
JPOSE_SCHEMA = [("Bones", "strs"), ("Rot", "rots"), ("RootRot", "rot"), ("RootHeight", "num"), ("GazeSide", "num"), ("GazeUp", "num"), ("HasGaze", "bool"),
                # animated poses (2026-12-11): Frames 0 = a still pose (a text from AltUI 3.2 has none of these: their defaults)
                ("Frames", "num"), ("Rate", "num"), ("Loop", "bool"), ("RootRots", "rots"), ("RootHeights", "nums"), ("RootShift", "vecs"), ("Props", "props"), ("Partner", "partner")]
PARTNER_SCHEMA = [("Kind", "str"), ("Meshes", "strs"), ("Props", "props"), ("Bones", "strs"), ("Rot", "rots"), ("RootRots", "rots"), ("RootHeights", "nums"), ("Offset", "tfs")]
EMPTY_STR_FIELDS = {"Kind"}   # "str" fields that are strings in their struct (a partner's Kind): missing reads as "", not "None"
INT_FIELDS = {"Frames"}   # "num" fields that are whole numbers in their struct: written without decimals, read rounded
ROT_DECIMALS = 2          # rotators, vectors and the location / rotation of a transform
SCALE_DECIMALS = 3        # the scale of a transform
TYPE_DEFAULT = {"str": "None", "num": 0.0, "bool": False, "rot": [0.0, 0.0, 0.0], "vec": [0.0, 0.0, 0.0],
                "tf": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0]}   # what a missing field reads as (lists and objects: empty)


def rot(pitch, yaw, roll):
    """A rotator as the writer puts it: three numbers rounded to ROT_DECIMALS places (whole ones as "90.0", like Conv_FloatToString)."""
    return RawJson("[" + ",".join(repr(round(float(v), ROT_DECIMALS) + 0.0) for v in (pitch, yaw, roll)) + "]")


def vec(x, y, z):
    """A vector as the writer puts it (like rot)."""
    return rot(x, y, z)


def _num(v, d): return repr(round(float(v), d) + 0.0)


def tf(loc=(0.0, 0.0, 0.0), rot_=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    """A transform as the writer puts it: [x, y, z, pitch, yaw, roll, sx, sy, sz]."""
    return RawJson("[" + ",".join([_num(v, ROT_DECIMALS) for v in tuple(loc) + tuple(rot_)] + [_num(v, SCALE_DECIMALS) for v in scale]) + "]")


def write_value(t, v, field=None):
    """A value of type t as share_bp's writer puts it (v: Python data - numbers, lists, dicts for a partner / tuples for props)."""
    if t == "num" and field in INT_FIELDS: return int(round(v))
    if t in ("rot", "vec"): return rot(*v)
    if t in ("rots", "vecs"): return [rot(*x) for x in v]
    if t == "tf": return tf(v[0:3], v[3:6], v[6:9])
    if t == "tfs": return [tf(x[0:3], x[3:6], x[6:9]) for x in v]
    if t == "props": return [[m, b, write_value("tf", x)] for m, b, x in v]
    if t == "partner": return write_schema(PARTNER_SCHEMA, v) if v and v.get("Kind") else {}
    if t == "num": return float(v)
    return v


def write_schema(schema, values):
    """{field: value} of a schema as the writer puts it - every field, in schema order (missing ones: their defaults)."""
    return {f: write_value(t, values.get(f, read_value(t, None, f)), f) for f, t in schema}


def read_value(t, v, field=None):
    """A value of type t as the reader takes it from parsed JSON (None = the field is missing: its default)."""
    if v is None:
        if t == "num" and field in INT_FIELDS: return 0
        if t == "str" and field in EMPTY_STR_FIELDS: return ""
        if t in TYPE_DEFAULT: return list(TYPE_DEFAULT[t]) if isinstance(TYPE_DEFAULT[t], list) else TYPE_DEFAULT[t]
        return {} if t.startswith("map_") or t in ("mut", "partner") else []
    if t == "num": return int(round(v)) if field in INT_FIELDS else float(v)
    if t in ("rot", "vec", "tf"): return [float(x) for x in v]
    if t in ("rots", "vecs", "tfs"): return [[float(x) for x in e] for e in v]
    if t == "nums": return [float(x) for x in v]
    if t == "props": return [(m, b, [float(x) for x in x9]) for m, b, x9 in v]
    if t == "partner": return read_schema(PARTNER_SCHEMA, v) if v else {}
    return v


def read_schema(schema, data):
    """The data object of an entry into {field: value}; unknown keys are left, missing fields get their defaults."""
    return {f: read_value(t, data.get(f), f) for f, t in schema}


class RawJson(str):
    """Text the encoder takes as it is."""


ESCAPES = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\t": "\\t", "\r": "\\r"}   # the only escapes the writer uses; other control characters go


def esc(s):
    return '"' + "".join(ESCAPES.get(c, "" if ord(c) < 32 else c) for c in s) + '"'


def encode(v):
    """The writer of share_bp in Python: no spaces; floats with 6 decimals (Blueprint's Conv_FloatToString writes the shortest form,
    "1.5" - the same number for every JSON reader)."""
    if isinstance(v, RawJson): return str(v)
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, int): return str(v)
    if isinstance(v, float): return "%.6f" % v
    if isinstance(v, str): return esc(v)
    if isinstance(v, list): return "[" + ",".join(encode(x) for x in v) + "]"
    if isinstance(v, dict): return "{" + ",".join(esc(str(k)) + ":" + encode(x) for k, x in v.items()) + "}"
    raise TypeError(type(v))


def sample_look(i):
    """A look of realistic size for tests (about 3 KB)."""
    worn = ["Piece_%d_%d" % (i, k) for k in range(12)]
    return {"kind": "look", "name": "Look %d ä" % i,
            "data": {"Worn": worn, "Makeup": {"Eye": {"List": ["EyeA"]}, "Lips": {"List": ["LipB", "LipC"]}}, "Skin": "Skin_1", "Hair": "Hair_%d" % i,
                     "Colors": {w: [0.5, 0.25, 0.125, 1.0] for w in worn}, "HairColor": [0.2, 0.1, 0.05, 1.0], "Boobs": 0.5, "Waist": 0.25, "Hip": 0.0,
                     "Body": "BodyAltUI_Test", "Scales": [1.0] * 17, "SlotColors": {w + "#0": [1.0, 0.0, 0.0, 1.0] for w in worn[:6]},
                     "EyeColors": {"Iris": [0.1, 0.2, 0.3, 1.0]}, "MakeupColors": {}, "Face": {"Smile": 0.5}, "FaceAdd": False,
                     "Mutation": {"Color": 0.0, "Glow": 0.0, "Veins": False, "Eyes": False, "Skin": "None", "Story": False}, "OilOn": False, "Oil": 0.0, "SlotMats": {worn[0] + "#1": worn[1] + "#0"},
                     "Damage": {worn[2]: 0.25}},   # a look that keeps damage (2026-11-23); the writer always writes the field
            "refs": [{"type": "clothes", "item": w, "label": "Piece %d" % k, "mod": "Mod_%d" % (k % 3)} for k, w in enumerate(worn)]}
