"""Face shape (internal design notes): the sliders of the Face tab's face shape block, read from
assets/face/order.json (the converter's own list - one source). A slider drives AUIFace_<Area>_<Kind>_Pos at max(v,0) and _Neg at
max(-v,0); eye sliders also move the lid bones Eye_L / Eye_R (ABP_BodyScale, parent = head space) by the chip's Face_Morphs rows."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from facefield import FACE_VERSION, MORPH_PREFIX  # noqa: E402
from rag_detail import LID_AXIS  # noqa: E402  (the blink's closing axis per lid, parent = head space; FaceLidClose turns about it)

_ORDER = json.load(open(os.path.join(os.path.dirname(__file__), "..", "face", "order.json"), encoding="utf-8"))
GROUP_PREFIX = "FS_"
RANGE = 1.25   # a face shape row runs -RANGE..+RANGE (W_FaceRow.Range); every weight is clamped to 0..RANGE where it is applied
               # (Apply Face Shape On) - morph weights above 1 extrapolate linearly (spec 2026-12-11 section 3)
AREAS = [a["area"] for a in _ORDER["areas"]]
# (key, area, kind, morph +, morph -, lids, since): since = the first Face_Morphs version (FACE_VERSION) that has the slider; a
# row works on a chip whose version (row Default) is >= since (face shape v2, spec 2026-12-11-augenform-und-reichweite-design.md)
ENTRIES = [("FS_%s_%s" % (a["area"], k["kind"]), a["area"], k["kind"], "%s%s_%s_Pos" % (MORPH_PREFIX, a["area"], k["kind"]),
            "%s%s_%s_Neg" % (MORPH_PREFIX, a["area"], k["kind"]), bool(k.get("lids")), int(k.get("since", 1))) for a in _ORDER["areas"] for k in a["kinds"]]
SINCES = sorted({e[6] for e in ENTRIES})
MIN_SINCE = SINCES[0]      # a chip below this has no face shape at all (FaceShapeOk)
MORPHS = [m for e in ENTRIES for m in (e[3], e[4])]
LID_ENTRIES = [e for e in ENTRIES if e[5]]
VEC = "struct:/Script/CoreUObject.Vector"; ROT = "struct:/Script/CoreUObject.Rotator"
LID_VARS = [("FaceLidMoveL", "vec", "Eye_L", "translate"), ("FaceLidMoveR", "vec", "Eye_R", "translate"),
            ("FaceLidGrowL", "vec", "Eye_L", "scale"), ("FaceLidGrowR", "vec", "Eye_R", "scale"),
            ("FaceLidRollL", "rot", "Eye_L", "rotate"), ("FaceLidRollR", "rot", "Eye_R", "rotate"),
            # face shape v2 (Eyes_Shape): the lid partly closed (+) / opened (-) about LID_AXIS, Face_Morphs LidCloseL / LidCloseR
            ("FaceLidCloseL", "rot", "Eye_L", "rotate"), ("FaceLidCloseR", "rot", "Eye_R", "rotate")]
_DEFAULT = {"translate": "(X=0,Y=0,Z=0)", "scale": "(X=1,Y=1,Z=1)", "rotate": "(P=0,Y=0,R=0)"}
ABP_VARS = [(n, VEC if t == "vec" else ROT, _DEFAULT[k]) for n, t, _, k in LID_VARS]


def group(area):
    return GROUP_PREFIX + area


def abp_nodes():
    """Per lid bone: translate (head space), scale (Additive), rotate (head space) - after the blink additive (BPGen puts every
    Apply Additive in front of the bone nodes). The close turns (FaceLidClose*) come first: about the blink's own axis right
    behind it, before move / grow / roll - the order tools/face/face_measure.py (and with it the sheets) applies."""
    out = []
    for n, _, bone, kind in sorted(LID_VARS, key=lambda v: not v[0].startswith("FaceLidClose")):
        if kind == "scale":
            out.append({"bone": bone, "mode": "Additive", "var": n})
        else:
            out.append({"bone": bone, "kind": kind, "space": "parent", "var": n})
    return out
