"""Lint of BP_AltUILookAt's graphs before BPGen sees them: BenenG47's test_lint.py of the look-at test chip v0.3
(internal design notes; Jodi's Flight / Jodi's Scoot BPGen dry-run lessons - R18: a PURE
node on an exec chain = "no exec pin" in BPGen; KismetMath / String functions must not be called on another library).
Left out: test_every_game_variable_we_use_exists_in_the_kit_or_the_stand_in - it reads his kit's .uasset files by a Windows path
and his stub_assets(); here the augments live in gen_stubs.py (10_stubs.json) and BPGen itself checks every member (Step 7 run)."""
import os
import sys

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)
import gen_lookat as gen  # noqa: E402

PURE = {"GetUpVector", "GetActorRightVector",       # v0.51: const UFUNCTIONs = pure (A71)
        "GetAnimInstance", "GetPostProcessInstance", "GetInputSettings", "GetRelativeTransform", "K2_GetActorLocation", "K2_GetActorRotation",
        "GetTransform", "K2_GetComponentToWorld", "GetScaledCapsuleHalfHeight", "GetPlayerController", "GetPlayerCharacter",
        "GetWorldDeltaSeconds", "BreakHitResult", "GetControlRotation", "IsValid", "GetPlayerCameraManager", "GetCameraLocation",
        "GetDisplayName", "GetActionMappingByName", "GetActorForwardVector", "IsActorTickEnabled", "IsComponentTickEnabled", "GetAttachParentActor", "Montage_IsActive",
        "GetCurrentActiveMontage", "GetGameTimeSinceCreation", "GetInputMouseDelta", "GetInputAnalogKeyState",
        "GetSocketRotation", "GetSocketLocation", "K2_GetComponentLocation", "GetAttachParent", "K2_GetComponentsByClass",   # v0.48 (dry run 1: const = pure)
        "Array_Get", "Array_Length", "Array_Contains", "Array_Find", "Array_IsValidIndex", "Array_LastIndex",
        "GetTimeSeconds", "GetRealTimeSeconds", "GetGameTimeInSeconds",
        "GetController", "GetAttachedActors", "IsFalling", "GetAccurateRealTime", "IsFlying",
        "Montage_GetCurrentSection", "GetClothingSimulationInteractor", "GetPathName", "GetObjectClass", "GetClassDisplayName", "IsPlaying"}   # Jodi's Flight: const / BlueprintPure   # v0.66: const = pure; v0.65 dry run 3: Pawn::GetController is const = pure (no exec pin)   # v0.39 dry run 1 (GameplayStatics time getters are pure)   # v0.38 dry run 4                                                             # v0.35: BPGen "no exec pin on fsrL"
PURE_LIBS = ("/Script/Engine.KismetMathLibrary", "/Script/Engine.KismetStringLibrary")
NOT_MATH = {"IsValid", "Conv_BoolToString", "Conv_FloatToString", "Conv_IntToString", "Concat_StrStr", "BreakHitResult", "LineTraceSingle",
            "SphereTraceSingle", "MakeSoftObjectPath", "LoadAsset_Blocking", "MakeHitResult", "ApplyPointDamage",   # v0.36
            "Contains", "StartsWith", "EndsWith", "Len", "GetObjectName", "GetDisplayName"}   # v0.51: string / system (BPGen: not found)


def graphs():
    for a in gen.build():
        if a.get("type") != "blueprint": continue
        for f in a.get("functions", []):
            yield a["path"], f["name"], f["graph"]
        if a.get("event_graph"): yield a["path"], "EventGraph", a["event_graph"]


def test_no_pure_node_on_an_exec_chain():
    bad = []
    for bp, fname, g in graphs():
        nodes = {n["id"]: n for n in g["nodes"]}
        for ch in g["exec"]:
            for x in ch:
                nid = x.split(":")[0]
                if nid in ("entry", "return") or nid not in nodes: continue
                n = nodes[nid]
                if n["kind"] == "call" and (n.get("class") in PURE_LIBS or n.get("function") in PURE): bad.append((bp, fname, nid, n.get("function")))
                if n["kind"] == "cast" and n.get("pure", True) and not n.get("impure"): bad.append((bp, fname, nid, "pure cast"))
                if n["kind"] in ("get", "make", "break", "self", "make_array"): bad.append((bp, fname, nid, n["kind"]))
    assert not bad, bad


def test_chained_ids_exist():
    bad = []
    for bp, fname, g in graphs():
        ids = {n["id"] for n in g["nodes"]} | {"entry", "return"}
        has_return = any(l[1].startswith("return.") for l in g.get("links", []))
        for ch in g["exec"]:
            for x in ch:
                nid = x.split(":")[0]
                if nid not in ids: bad.append((bp, fname, nid))
                if nid == "return" and not has_return and fname not in ("Use Item",): bad.append((bp, fname, "return without outputs"))
    assert not bad, bad


def test_math_library_only_math():
    bad = [(bp, f, n["id"], n["function"]) for bp, f, g in graphs() for n in g["nodes"]
           if n["kind"] == "call" and n.get("class") == "/Script/Engine.KismetMathLibrary" and n.get("function") in NOT_MATH]
    assert not bad, bad


IMPURE_PREFIX = ("K2_Set", "Set", "Play", "Montage_", "Add", "Remove", "Ignore", "LineTrace", "SphereTrace", "StopMovement", "K2_Destroy",
                 "K2_Attach", "K2_Detach", "Put Item", "GetActorOfClass", "LoadAsset", "LoadClassAsset", "ClearExternal", "SetExternal", "Init", "PuffAway",
                 "GetOff", "Start", "CapsuleLanded", "Enable", "Disable", "Create", "K2_AddActor")


def test_impure_calls_are_on_a_chain():                           # an impure node off every chain is PRUNED: its outputs read as defaults
    bad = []                                                      # (GetOff's room traces always said "free", first full BPGen run)
    for bp, fname, g in graphs():
        on = {x.split(":")[0] for ch in g["exec"] for x in ch}
        for n in g["nodes"]:
            if n["kind"] == "call" and n.get("class") not in PURE_LIBS and n.get("function") not in PURE                     and str(n.get("function", "")).startswith(IMPURE_PREFIX) and n["id"] not in on:
                bad.append((bp.rsplit("/", 1)[1], fname, n["id"], n["function"]))
            if n["kind"] in ("call_self", "spawn", "set", "branch", "foreach") and n["id"] not in on:
                bad.append((bp.rsplit("/", 1)[1], fname, n["id"], n["kind"]))
    assert not bad, bad


import re
ROT_BAD = re.compile(r"\(P=")


def _strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from _strings(v)
    elif isinstance(o, list):
        for v in o: yield from _strings(v)


def test_rotator_text_uses_pitch_yaw_roll():          # A7: "(P=..,Y=..,R=..)" is dropped by Unreal without a warning
    bad = sorted({(a["path"].rsplit("/", 1)[1], s) for a in gen.build() for s in _strings(a) if ROT_BAD.search(s)})
    assert not bad, bad


# v0.32: BPGen failed on "spbh.bStartPenetrating" - UE 4.27's Break Hit Result pins (read from the BPGen error, 2026-11-26)
HIT_PINS = {"bBlockingHit", "bInitialOverlap", "Time", "Distance", "Location", "ImpactPoint", "Normal", "ImpactNormal", "PhysMat",
            "HitActor", "HitComponent", "HitBoneName", "HitItem", "ElementIndex", "FaceIndex", "TraceStart", "TraceEnd"}


def test_break_hit_result_pins_exist():
    bad = []
    for bp, fname, g in graphs():
        hits = {n["id"] for n in g["nodes"] if n.get("function") == "BreakHitResult"}
        refs = [v[1:] for n in g["nodes"] for v in (n.get("in") or {}).values() if isinstance(v, str) and v.startswith("@")]
        refs += [a for a, b in g.get("links", [])]
        for r in refs:
            nid, _, pin = r.partition(".")
            if nid in hits and pin not in HIT_PINS: bad.append((bp, fname, r))
    assert not bad, bad


# v0.38 dry run 2: "The current value (0, 0, 0) of the 'Z' pin is invalid: 'Z' in action 'Make Rot from Z' must have an input wired into
# it ('by ref' params expect a valid input)". These KismetMath params are const FVector& - a typed-in value is refused: wire a node.
BY_REF = {"MakeRotFromX": ("X",), "MakeRotFromY": ("Y",), "MakeRotFromZ": ("Z",), "MakeRotFromXY": ("X", "Y"), "MakeRotFromXZ": ("X", "Z"),
          "MakeRotFromYX": ("Y", "X"), "MakeRotFromYZ": ("Y", "Z"), "MakeRotFromZX": ("Z", "X"), "MakeRotFromZY": ("Z", "Y")}


def test_by_ref_vector_pins_are_wired():
    bad = [(bp, f, n["id"], p) for bp, f, g in graphs() for n in g["nodes"] if n.get("function") in BY_REF
           for p in BY_REF[n["function"]] if not str(n.get("in", {}).get(p, "")).startswith("@")]
    assert not bad, bad


# v0.38 dry run 3: "link refused who.ReturnValue -> as.player: Object Reference is not compatible with Character Base Object Reference".
# KismetMath SelectObject returns a plain UObject* (not a wildcard): never wire it into a typed object pin - branch into two calls.
def test_no_select_object():
    bad = [(bp, f, n["id"]) for bp, f, g in graphs() for n in g["nodes"] if n.get("function") == "SelectObject"]
    assert not bad, bad


# v0.38 dry run 5: "function not found /Script/Engine.ActorComponent::DestroyComponent" - the Blueprint names of these are K2_*.
K2_NAMES = {"DestroyComponent": "K2_DestroyComponent", "DestroyActor": "K2_DestroyActor", "AttachToComponent": "K2_AttachToComponent",
            "DetachFromActor": "K2_DetachFromActor", "GetActorLocation": "K2_GetActorLocation", "SetActorLocation": "K2_SetActorLocation"}


def test_blueprint_names_of_k2_functions():
    bad = [(bp, f, n["id"], n["function"]) for bp, f, g in graphs() for n in g["nodes"] if n.get("function") in K2_NAMES]
    assert not bad, bad


def test_no_function_named_like_a_variable():           # v0.40 dry run 1: "exec: no exec pin on entry or vrt" (VoiceRestore = both)
    bad = []
    for a in gen.build():
        if a.get("type") != "blueprint": continue
        vs = {v["name"] for v in a.get("variables", [])}
        bad += [(a["path"], f["name"]) for f in a.get("functions", []) if f["name"] in vs]
    assert not bad, bad


IMPURE = {"GetAllActorsOfClass", "SetMorphTarget", "SpawnDecalAtLocation", "ApplyPointDamage", "SetStaticMesh", "CreateDynamicMaterialInstance",
          "SetScalarParameterValue", "SpawnSoundAttached", "PlaySoundAtLocation", "Change Ragdoll State", "Change Ragdoll Impulse", "Array_Add",
          "Array_Set", "Array_Remove", "Get Audio Envelope Value",
          "EnableGravityOverride", "DisableGravityOverride", "SetStrength", "SetSpeed", "SetRadius", "SetMinimumGustAmount",   # v0.45 (A57)
          "SetMaximumGustAmount", "K2_SetRelativeLocation", "Array_Clear"}


def test_no_known_impure_node_off_the_exec_chain():
    """v0.41 dry run 3: GetAllActorsOfClass left off SlamTick's chain - Unreal PRUNES an impure node with no exec wire ("will instead
    be read as default") and the foreach got an empty array (compile error). bp_eval ran it lazily and passed."""
    bad = []
    for bp, fname, g in graphs():
        on = {x.split(":")[0] for ch in g["exec"] for x in ch}
        for n in g["nodes"]:
            if n["kind"] == "call" and n.get("function") in IMPURE and n["id"] not in on: bad.append((bp, fname, n["id"], n.get("function")))
    assert not bad, bad


def test_no_variable_declared_twice():
    """v0.64: a new setting took the name of an internal variable (BrakeOn) - the two overwrote each other."""
    for a in gen.build():
        names = [v["name"] for v in a.get("variables", [])] if a.get("type") == "blueprint" else []
        assert len(names) == len(set(names)), (a["path"], sorted({n for n in names if names.count(n) > 1}))


import lookat_funcs  # noqa: E402
load_tests = lookat_funcs.load_functions(sys.modules[__name__])
