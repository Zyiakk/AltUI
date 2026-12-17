"""lookat - shared constants of the look-at nodes in ABP_BodyScale (ABP generator, driver and tests).
From BenenG47's look-at test chip v0.3 (lookat_model.py / the chip generator); spec internal design notes"""
ROT = "struct:/Script/CoreUObject.Rotator"
ABP_ROTS = ["SpineRot", "NeckRot", "HeadRot", "ArmRot", "LidRotL", "LidRotR"]
ABP_ALPHAS = ["AHead", "ALid"]
# the rotators carry no default text (the type default is the zero rotator; BPGen cannot parse a default text there - his rule A3),
# the alphas 0.0: alpha 0 = UE skips the node
ABP_VARS = [(n, ROT, None) for n in ABP_ROTS] + [(n, "float", "0.0") for n in ABP_ALPHAS]
TURNED = ("spine_03", "neck_01", "head")
GAZE_DEFAULT_DEG = (25.0, 25.0, 25.0, 24.8)   # left, right, up, down: the game body's; a Body_Scale row without measured angles (0) uses these


def abp_nodes():
    """BenenG47's look-at nodes (test chip v0.3): spine_03 / neck_01 / head + the upper arms, additive component-space turns
    (alpha AHead); Eye_L / Eye_R the lids, additive bone-space turns (alpha ALid). Alpha 0 = UE skips the node."""
    return [{"bone": "spine_03", "kind": "rotate", "var": "SpineRot", "alpha_var": "AHead"},
            {"bone": "neck_01", "kind": "rotate", "var": "NeckRot", "alpha_var": "AHead"},
            {"bone": "head", "kind": "rotate", "var": "HeadRot", "alpha_var": "AHead"},
            {"bone": "upperarm_l", "kind": "rotate", "var": "ArmRot", "alpha_var": "AHead"},
            {"bone": "upperarm_r", "kind": "rotate", "var": "ArmRot", "alpha_var": "AHead"},
            {"bone": "Eye_L", "kind": "rotate", "var": "LidRotL", "alpha_var": "ALid", "space": "bone"},
            {"bone": "Eye_R", "kind": "rotate", "var": "LidRotR", "alpha_var": "ALid", "space": "bone"}]


# ---------------------------------------------------------------- AltUI's settings of the look-at (spec "Seite Gaze" / "Speichern")
# The page's keys (the "Gaze" entry of the Reactions tab) = the keys of GazeValues (manager, saved with AltUI's settings; only what the
# player changed is in it, a missing key counts with DEFAULTS). Not in it: On (its own setting GazeOn), the four gaze angles (they come
# from Jodi's body: the manager's BodyGaze*Deg, plan Task 9), Debug (his test chip only). His three switches Panel /
# FreeCam / RagCam and their "Head turns from" are one key each in AltUI (his wish): MERGED - the one value sets all three.
import lookat_model as _LM   # noqa: E402

MERGED = {"AltCams": ("Panel", "FreeCam", "RagCam"), "HeadFromAltCams": ("HeadFromPanel", "HeadFromFreeCam", "HeadFromRagCam")}
_NOT_ON_PAGE = ("On", "Debug", "GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg")


def _value_keys():
    keys = []
    for k in _LM.DEFAULTS:
        if k in _NOT_ON_PAGE: continue
        merged = next((m for m, parts in MERGED.items() if k in parts), None)
        if merged is None: keys.append(k)
        elif merged not in keys: keys.append(merged)       # in the place of the first of its three
    return keys + ["RealTime"]                             # his review F2 toggle (gen_lookat.EXTRA), Advanced > Situations


VALUE_KEYS = _value_keys()
DEFAULTS = {k: _LM.DEFAULTS.get(k) for k in VALUE_KEYS}
DEFAULTS.update({"AltCams": True, "HeadFromAltCams": 0.0, "RealTime": False})   # HeadFrom 0 = her body
DEFAULTS["TiltDeg"] = 15.0   # BenenG47's note for AltUI: 15 (his model keeps 15.5; lookat_model.py stays his)
