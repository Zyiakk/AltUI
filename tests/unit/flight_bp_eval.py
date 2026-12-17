"""bp_eval.py - a small interpreter for the generated Blueprint (bpdsl JSON), test-only. Copied from LongerGrabs (2026-11-26) and
extended for Capsule Scooter: world.lib(fn, args) hook for engine calls without a target (traces, spawn, sounds), spawn and
make_array nodes, a few more math nodes.

Runs BP_LongerGrabs's functions and event graph against fake game objects (Jodi, an enemy, their anim instances with
montages). Pure nodes (calls not on an exec chain, gets, casts) are evaluated each time a pin is pulled, as in the BP VM;
impure calls run when the exec chain reaches them and keep their outputs. Unknown library functions raise, so a new node
type is noticed. Object calls go to the Python object passed in `self` (method named like the UFunction).
"""
import math

K_MATH = "/Script/Engine.KismetMathLibrary"


def lit(v):
    if isinstance(v, (int, float, bool)) or v is None or not isinstance(v, str):
        return v
    if v in ("true", "false"):
        return v == "true"
    if v == "None":
        return None
    if v.startswith("(") and v.endswith(")") and "=" in v:     # round 3: struct literals - vector (X,Y,Z), rotator (P,Y,R)
        kv = dict(x.split("=") for x in v[1:-1].split(","))
        if set(kv) == {"X", "Y", "Z"}: return (float(kv["X"]), float(kv["Y"]), float(kv["Z"]))
        if set(kv) == {"P", "Y", "R"}: raise ValueError("rotator text %r: Unreal drops (P=,Y=,R=) silently (A7) - use Pitch= / Yaw= / Roll=" % v)
        if set(kv) == {"Pitch", "Yaw", "Roll"}: return (float(kv["Roll"]), float(kv["Pitch"]), float(kv["Yaw"]))
    if v.startswith("(") and v.endswith(")") and "," in v and "=" not in v:      # a float array's default "(1.0,2.0,...)" (Jodi's Flight round 2)
        return [float(x) for x in v[1:-1].split(",")]
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def _sanitize(x):
    """FString::SanitizeFloat: no trailing zeros, at least one decimal."""
    t = ("%.6f" % x).rstrip("0")
    return t + "0" if t.endswith(".") else t


def _vec(v):
    return tuple(float(x) for x in v)


NOT_HANDLED = object()   # world.lib returns this for calls it does not know

LIB = {
    "Add_FloatFloat": lambda a: a["A"] + a["B"], "Subtract_FloatFloat": lambda a: a["A"] - a["B"],
    "Multiply_FloatFloat": lambda a: a["A"] * a["B"], "Divide_FloatFloat": lambda a: a["A"] / a["B"] if a["B"] else 0.0,
    "Greater_FloatFloat": lambda a: a["A"] > a["B"], "GreaterEqual_FloatFloat": lambda a: a["A"] >= a["B"],
    "Less_FloatFloat": lambda a: a["A"] < a["B"], "LessEqual_FloatFloat": lambda a: a["A"] <= a["B"],
    "FMax": lambda a: max(a["A"], a["B"]), "FMin": lambda a: min(a["A"], a["B"]),
    "Abs": lambda a: abs(a["A"]), "Exp": lambda a: math.exp(a["A"]), "Round": lambda a: int(math.floor(a["A"] + 0.5)),
    "NotEqual_FloatFloat": lambda a: a["A"] != a["B"],
    "Add_IntInt": lambda a: a["A"] + a["B"], "Subtract_IntInt": lambda a: a["A"] - a["B"],
    "EqualEqual_IntInt": lambda a: a["A"] == a["B"], "NotEqual_IntInt": lambda a: a["A"] != a["B"],
    "Greater_IntInt": lambda a: a["A"] > a["B"], "GreaterEqual_IntInt": lambda a: a["A"] >= a["B"],
    "Less_IntInt": lambda a: a["A"] < a["B"], "LessEqual_IntInt": lambda a: a["A"] <= a["B"], "Conv_IntToFloat": lambda a: float(a["InInt"]),
    "BooleanAND": lambda a: bool(a["A"]) and bool(a["B"]), "BooleanOR": lambda a: bool(a["A"]) or bool(a["B"]),
    "Not_PreBool": lambda a: not a["A"],
    "SelectFloat": lambda a: a["A"] if a["bPickA"] else a["B"], "SelectString": lambda a: a["A"] if a["bPickA"] else a["B"],
    "SelectInt": lambda a: a["A"] if a["bPickA"] else a["B"],
    "EqualEqual_NameName": lambda a: str(a["A"]) == str(a["B"]), "NotEqual_NameName": lambda a: str(a["A"]) != str(a["B"]),
    "EqualEqual_ObjectObject": lambda a: a["A"] is a["B"], "NotEqual_ObjectObject": lambda a: a["A"] is not a["B"],
    "EqualEqual_StrStr": lambda a: str(a["A"]) == str(a["B"]), "NotEqual_StrStr": lambda a: str(a["A"]) != str(a["B"]),
    "IsValid": lambda a: a["Object"] is not None and not getattr(a["Object"], "destroyed", False),   # Jodi's Flight: a destroyed object (pending kill) is invalid, as in UE
    "EqualEqual_StriStri": lambda a: str(a["A"]).lower() == str(a["B"]).lower(),   # v0.40 (KismetStringLibrary)
    "Concat_StrStr": lambda a: str(a["A"]) + str(a["B"]),
    "Conv_IntToString": lambda a: str(a["InInt"]),
    "Conv_FloatToString": lambda a: _sanitize(a["InFloat"]),
    "Conv_NameToString": lambda a: str(a["InName"]),
    "MakeVector": lambda a: (a["X"], a["Y"], a["Z"]),
    "Add_VectorVector": lambda a: tuple(x + y for x, y in zip(a["A"], a["B"])),
    "NegateVector": lambda a: tuple(-x for x in a["A"]),
    "MakeRotator": lambda a: (a.get("Roll", 0.0), a.get("Pitch", 0.0), a.get("Yaw", 0.0)),
    "BreakRotator": lambda a: {"Roll": a["InRot"][0], "Pitch": a["InRot"][1], "Yaw": a["InRot"][2]},
    "BreakVector": lambda a: {"X": a["InVec"][0], "Y": a["InVec"][1], "Z": a["InVec"][2]},
    "GreaterGreater_VectorRotator": lambda a: _rotate(a["A"], a["B"]),
    "Multiply_VectorFloat": lambda a: tuple(x * a["B"] for x in a["A"]),
    "Divide_VectorFloat": lambda a: tuple(x / a["B"] for x in a["A"]),
    "NearlyEqual_FloatFloat": lambda a: abs(a["A"] - a["B"]) <= a.get("ErrorTolerance", 1e-6),
    "Min": lambda a: min(a["A"], a["B"]), "Max": lambda a: max(a["A"], a["B"]),
    "ComposeRotators": lambda a: _compose(a["A"], a["B"]),
    "RotatorFromAxisAndAngle": lambda a: _axis_rot(a["Axis"], a["Angle"]),
    "MakeSoftObjectPath": lambda a: str(a["PathString"]),
    "MakeSoftClassPath": lambda a: str(a["PathString"]), "Conv_SoftClassPathToSoftClassRef": lambda a: a["SoftClassPath"],   # v0.74: a class by path
    "IsValidClass": lambda a: a["Class"] is not None,
    "MakeLiteralName": lambda a: str(a["Value"]),                      # round 2: assets by path = their path
    "MakeLiteralFloat": lambda a: float(a["Value"]),                   # AltUI: py2bp wraps an Array_Set literal (a wildcard pin default is dropped, test_wildcard_literals)
    "Conv_SoftObjPathToSoftObjRef": lambda a: a["SoftObjectPath"],
    # round 3: vectors / transforms (FRotator = (Roll, Pitch, Yaw); FTransform = {Translation, Rotation, Scale3D})
    "Conv_StringToName": lambda a: str(a["InString"]),
    "GetSubstring": lambda a: str(a["SourceString"])[a["StartIndex"]:a["StartIndex"] + a["Length"]],     # v0.5
    "Conv_StringToInt": lambda a: int(a["InString"]) if str(a["InString"]).lstrip("-").isdigit() else 0,
    "Multiply_IntInt": lambda a: a["A"] * a["B"],
    "Percent_IntInt": lambda a: a["A"] % a["B"] if a["B"] else 0,
    "FTrunc": lambda a: int(a["A"]),
    "NormalizeAxis": lambda a: a["Angle"] - 360.0 * math.ceil((a["Angle"] - 180.0) / 360.0),      # UE: (-180, 180]
    "Array_Length": lambda a: len(a["TargetArray"] or []),
    "Array_Get": lambda a: {"Item": a["TargetArray"][a["Index"]]},
    "EqualEqual_VectorVector": lambda a: all(abs(x - y) <= a.get("ErrorTolerance", 1e-4) for x, y in zip(a["A"], a["B"])),
    "SelectObject": lambda a: a["A"] if a["bSelectA"] else a["B"],
    # (no SelectName: UE 4.27's KismetMathLibrary has none - BPGen "function not found", v0.36)
    "NotEqual_BoolBool": lambda a: bool(a["A"]) != bool(a["B"]),
    "Multiply_VectorVector": lambda a: tuple(x * y for x, y in zip(a["A"], a["B"])),
    "FInterpTo": lambda a: _finterp(a["Current"], a["Target"], a["DeltaTime"], a["InterpSpeed"]),
    "Subtract_VectorVector": lambda a: tuple(x - y for x, y in zip(a["A"], a["B"])),
    "VSize": lambda a: math.sqrt(sum(x * x for x in a["A"])), "VSizeXY": lambda a: math.hypot(a["A"][0], a["A"][1]),   # v0.65
    "InverseTransformLocation": lambda a: _inv_transform(a["T"], a["Location"]),
    "TransformDirection": lambda a: _rotate(a["Direction"], a["T"]["Rotation"]),   # v0.52 review: UE = TransformVectorNoScale (no scale)
    "MakeTransform": lambda a: {"Translation": a["Location"], "Rotation": a["Rotation"], "Scale3D": a["Scale"]},
    "SelectVector": lambda a: a["A"] if a["bPickA"] else a["B"], "SelectRotator": lambda a: a["A"] if a["bPickA"] else a["B"],
    "Lerp": lambda a: a["A"] + a["Alpha"] * (a["B"] - a["A"]),
    "VLerp": lambda a: tuple(x + a["Alpha"] * (y - x) for x, y in zip(a["A"], a["B"])),
    "RLerp": lambda a: _rlerp(a["A"], a["B"], a["Alpha"], a.get("bShortestPath", True)),
    "ClampVectorSize": lambda a: _clamp_size(a["A"], a["Min"], a["Max"]),
    "Cross_VectorVector": lambda a: (a["A"][1] * a["B"][2] - a["A"][2] * a["B"][1], a["A"][2] * a["B"][0] - a["A"][0] * a["B"][2],
                                     a["A"][0] * a["B"][1] - a["A"][1] * a["B"][0]),
    "Dot_VectorVector": lambda a: sum(x * y for x, y in zip(a["A"], a["B"])),
    "Normal": lambda a: _clamp_size(a["A"], 1.0, 1.0) if math.sqrt(sum(x * x for x in a["A"])) > a.get("Tolerance", 1e-4) else (0.0, 0.0, 0.0),
    "DegAcos": lambda a: math.degrees(math.acos(max(-1.0, min(1.0, a["A"])))),
    "FClamp": lambda a: max(a["Min"], min(a["Max"], a["Value"])),
    "Sqrt": lambda a: math.sqrt(a["A"]) if a["A"] > 0 else 0.0,                       # Task 7 (py2bp): as UE (0 for <= 0)
    "DegSin": lambda a: math.sin(math.radians(a["A"])), "Sin": lambda a: math.sin(a["A"]), "Cos": lambda a: math.cos(a["A"]), "DegCos": lambda a: math.cos(math.radians(a["A"])),
    "DegAtan2": lambda a: math.degrees(math.atan2(a["Y"], a["X"])),
    "EqualEqual_FloatFloat": lambda a: a["A"] == a["B"],
    "LessLess_VectorRotator": lambda a: _unrotate(a["A"], a["B"]),
    # Capsule Scooter additions (2026-11-26)
    "Conv_BoolToFloat": lambda a: 1.0 if a["InBool"] else 0.0,
    "Conv_ByteToInt": lambda a: int(a["InByte"]),
    "GetForwardVector": lambda a: _rotate((1.0, 0.0, 0.0), a["InRot"]),
    "GetRightVector": lambda a: _rotate((0.0, 1.0, 0.0), a["InRot"]),
    "InvertTransform": lambda a: _invert(a["T"]),
    "Conv_VectorToString": lambda a: "X=%.3f Y=%.3f Z=%.3f" % tuple(a["InVec"]),
    "BreakTransform": lambda a: {"Location": a["InTransform"]["Translation"], "Rotation": a["InTransform"]["Rotation"],
                                 "Scale": a["InTransform"]["Scale3D"]},
}


def _invert(t):
    """FTransform::Inverse: rotation R^T, translation -R^T T / S, scale 1 / S (v0.44: a uniform scale - AltUI's body height; 1 = as
    before)."""
    import numpy as np
    s = float(t.get("Scale3D", (1.0, 1.0, 1.0))[0]) or 1.0
    r = _rotmat(t["Rotation"]); tr = -(r.T @ np.array(t["Translation"], float)) / s
    return {"Translation": tuple(float(x) for x in tr), "Rotation": _mat_rot(r.T), "Scale3D": (1.0 / s, 1.0 / s, 1.0 / s)}


def _mat_rot(m):
    """FMatrix::Rotator() of a column-vector rotation matrix -> (Roll, Pitch, Yaw)."""
    import numpy as np
    from rotmath import ue_matrix
    x, y, z = m[:, 0], m[:, 1], m[:, 2]
    pitch = math.degrees(math.atan2(x[2], math.hypot(x[0], x[1]))); yaw = math.degrees(math.atan2(x[1], x[0]))
    sy = ue_matrix(pitch, yaw, 0.0)[:, 1]
    roll = math.degrees(math.atan2(float(np.dot(z, sy)), float(np.dot(y, sy))))
    return (roll, pitch, yaw)


def _axis_rot(axis, deg):
    """UKismetMathLibrary::RotatorFromAxisAndAngle: FRotator(FQuat(axis.GetSafeNormal(), deg in rad))."""
    from rotmath import axis_angle
    if not any(axis): return (0.0, 0.0, 0.0)
    return _mat_rot(axis_angle(axis, deg))


def _finterp(cur, tgt, dt, speed):
    """FMath::FInterpTo."""
    if speed <= 0.0: return tgt
    d = tgt - cur
    if d * d < 1.0e-8: return tgt
    return cur + d * min(max(dt * speed, 0.0), 1.0)


def _compose(a, b):
    """UE ComposeRotators(A, B) = FRotator(FQuat(B) * FQuat(A)): A first, then B (round 2 tilt). Rotators as (Roll, Pitch, Yaw);
    matrix -> rotator as FMatrix::Rotator() (engine source)."""
    import numpy as np
    from rotmath import ue_matrix
    m = ue_matrix(b[1], b[2], b[0]) @ ue_matrix(a[1], a[2], a[0])
    x, y, z = m[:, 0], m[:, 1], m[:, 2]
    pitch = math.degrees(math.atan2(x[2], math.hypot(x[0], x[1]))); yaw = math.degrees(math.atan2(x[1], x[0]))
    sy = ue_matrix(pitch, yaw, 0.0)[:, 1]
    roll = math.degrees(math.atan2(float(np.dot(z, sy)), float(np.dot(y, sy))))
    return (roll, pitch, yaw)


def _rotmat(rot):
    """Column-vector rotation matrix of a rotator (Roll, Pitch, Yaw) - Unreal's FRotationMatrix."""
    from rotmath import ue_matrix
    return ue_matrix(rot[1], rot[2], rot[0])


def _inv_transform(t, loc):
    """FTransform::InverseTransformPosition: R^T (L - T) / S."""
    import numpy as np
    d = np.array(loc, float) - np.array(t["Translation"], float)
    v = _rotmat(t["Rotation"]).T @ d / np.array(t.get("Scale3D", (1.0, 1.0, 1.0)), float)
    return tuple(float(x) for x in v)


def _rotate(v, rot):
    """FRotator::RotateVector (round 3: the full rotation; round 1-2 tests used yaw only, same result)."""
    import numpy as np
    return tuple(float(x) for x in _rotmat(rot) @ np.array(v, float))


def _unrotate(v, rot):
    """FRotator::UnrotateVector (KismetMathLibrary LessLess_VectorRotator)."""
    import numpy as np
    return tuple(float(x) for x in _rotmat(rot).T @ np.array(v, float))


def _norm_axis(a):
    a = math.fmod(a, 360.0)
    a = a + 360.0 if a < 0 else a
    return a - 360.0 if a > 180.0 else a


def _rlerp(a, b, t, shortest=True):
    """UKismetMathLibrary::RLerp, shortest path: A + Alpha x (B - A).GetNormalized() (per component)."""
    if not shortest:
        return tuple(x + t * (y - x) for x, y in zip(a, b))
    return tuple(x + t * _norm_axis(y - x) for x, y in zip(a, b))


def _clamp_size(v, lo, hi):
    """FVector::GetClampedToSize(Min, Max)."""
    n = math.sqrt(sum(x * x for x in v))
    if n < 1e-8: return (0.0, 0.0, 0.0)
    k = max(lo, min(hi, n)) / n
    return tuple(x * k for x in v)


def _fmt(n, digits):
    return ("%." + str(digits) + "f") % n


class _AccessedNone:
    """v0.36: a member call on a None target - Unreal logs "Accessed None" and every output reads its type's zero (false / 0 / None)."""


ACCESSED_NONE = _AccessedNone()


def _pick(res, out):
    """An output pin of a call result: a dict of pins, or a struct (dict) / value returned as ReturnValue."""
    if res is ACCESSED_NONE:
        return False
    if isinstance(res, dict) and out in res:
        return res[out]
    if out == "ReturnValue":
        return res
    raise KeyError(out)


class Actor:
    """The mod's own actor (self)."""
    classes = ()

    component_factory = {}            # round 3: class path -> fake component (AddComponentByClass)

    def __init__(self):
        self.tick_on = True           # Jodi's Flight round 2: SetActorTickEnabled
        self.prereqs = []             # round 3: AddTickPrerequisiteActor (the engine adds each actor once)
        self.components = []

    def SetActorTickEnabled(self, a): self.tick_on = bool(a["bEnabled"])
    input_on = False
    def EnableInput(self, a): self.input_on = a["PlayerController"] is not None            # round 4: the Space event

    def AddComponentByClass(self, a):
        c = self.component_factory[a["Class"]](); self.components.append(c); return c

    def AddTickPrerequisiteActor(self, a):
        if a["PrerequisiteActor"] not in self.prereqs: self.prereqs.append(a["PrerequisiteActor"])

    def RemoveTickPrerequisiteActor(self, a):
        if a["PrerequisiteActor"] in self.prereqs: self.prereqs.remove(a["PrerequisiteActor"])


def _type_default(t):
    """A Blueprint variable without a default starts at its type's zero."""
    if t == "int": return 0
    if t == "float": return 0.0
    if t == "bool": return False
    if t in ("string", "name"): return "" if t == "string" else "None"
    if t.endswith(("Vector", "Rotator")): return (0.0, 0.0, 0.0)
    return None


class Run:
    def __init__(self, bp, world, values=None):
        self.bp = bp
        self.world = world
        self.v = {}
        for var in bp.get("variables", []):
            d = var.get("default")
            if d is not None: self.v[var["name"]] = lit(d)
            elif var.get("container"): self.v[var["name"]] = {"array": [], "map": {}}.get(var["container"])
            else: self.v[var["name"]] = _type_default(var.get("type", ""))   # round 3: as UE - 0 / false / "" / zero structs
        if values:
            self.v.update(values)
        self.fns = {f["name"]: f for f in bp.get("functions", [])}
        self.me = Actor()
        self.binds = []                       # (delegate, target, event node id) of every bind_event run (Jodi's Flight round 2)
        self.calls = []                       # (function, args) of every object / library call that changes something

    # ---- entry points
    def function(self, name, **args):
        f = self.fns[name]
        return Frame(self, f["graph"], args).run("entry")

    def event(self, node_id, **params):
        """An event node; its output pins (e.g. On AltUI Changed's Key / Value) are the params."""
        f = Frame(self, self.bp["event_graph"], params); f.event_node = node_id
        return f.run(node_id)

    def tick(self):
        """ReceiveTick of the event graph."""
        eg = self.bp["event_graph"]
        tid = next(n["id"] for n in eg["nodes"] if n["kind"] == "event" and n.get("name") == "ReceiveTick")
        return self.event(tid)


class Frame:
    def __init__(self, run, graph, entry):
        self.r = run
        self.nodes = {n["id"]: n for n in graph["nodes"]}
        self.into = {}
        for a, b in graph.get("links", []):
            self.into[b] = a
        self.next = {}
        on_chain = set()
        for ch in graph["exec"]:
            for a, b in zip(ch, ch[1:]):
                self.next[a if ":" in a else a + ":then"] = b
            on_chain |= {x.split(":")[0] for x in ch}
        self.on_chain = on_chain
        self.entry = entry
        self.cache = {}
        self.graph = graph

    def inputs(self, nid):
        n = self.nodes[nid]
        out = {k: self.val(v) for k, v in n.get("in", {}).items()}
        for dst, src in self.into.items():
            d_id, d_pin = dst.split(".", 1)
            if d_id == nid:
                out[d_pin] = self.val("@" + src)
        return out

    def val(self, ref):
        if not (isinstance(ref, str) and ref.startswith("@")):
            return lit(ref)
        nid, out = ref[1:].split(".", 1)
        if nid == "entry":
            return self.entry[out]
        if nid in self.cache:
            c = self.cache[nid]
            if isinstance(c, dict) and "__obj" in c and out.startswith("As"):
                return c["__obj"]
            return _pick(c, out)
        n = self.nodes[nid]
        k = n["kind"]
        if k == "get":
            if n.get("class"):
                obj = self.inputs(nid).get("self")
                return getattr(obj, n["var"])
            return self.r.v[n["var"]]
        if k == "call":
            if nid in self.on_chain:              # v0.40: an impure node not run in this call (a branch skipped it) - Unreal reads its
                self.r.calls.append(("unexecuted", n.get("function"), None))   # outputs as defaults and never runs it (the old lazy
                return _pick(ACCESSED_NONE, out)                                   # run re-ran skipped traces for every read)
            res = self.invoke(nid)
            return _pick(res, out)
        if k == "class_cast":                  # Jodi's Flight round 2: the class itself (a child of Actor)
            return self.inputs(nid).get("Class")
        if k == "cast":
            obj = self.inputs(nid).get("Object")
            ok = obj is not None and n["class"] in getattr(obj, "classes", ())
            return ok if out == "bSuccess" else (obj if ok else None)
        if k == "self":
            return self.r.me
        if k == "event" and nid == getattr(self, "event_node", None):
            return self.entry[out]
        if k == "make_array":
            ins = self.inputs(nid); return [ins[k2] for k2 in sorted(ins, key=lambda x: int(x.strip("[]")))]
        if k == "make":                        # round 3: Make <struct> = a dict of its fields
            return self.inputs(nid)
        if k == "break":
            v = list(self.inputs(nid).values())[0]
            return v[out]
        raise KeyError("pin of node kind %s (%s)" % (k, ref))

    def invoke(self, nid):
        n = self.nodes[nid]
        args = self.inputs(nid)
        fn_ = n["function"]
        if n["kind"] == "call_self":
            res = Frame(self.r, self.r.fns[fn_]["graph"], args).run("entry")
            return res
        cls = n.get("class", "")
        if fn_ == "GetPlayerCharacter":
            return self.r.world.player
        if fn_ == "GetWorldDeltaSeconds":
            return self.r.world.dt
        if fn_ == "IsGamePaused":
            return getattr(self.r.world, "paused", False)
        if fn_ == "GetActorOfClass":            # round 3: AltUI's BP_AltUIFootIK (the world's driver, or None); v0.5: by class
            w = self.r.world; c = str(args.get("ActorClass", ""))
            getattr(w, "class_lookups", []).append(c)
            if c in getattr(w, "by_class", {}): return w.by_class[c]
            return getattr(w, "driver", None) if "FootIK" in c else None
        if fn_ == "SpawnSoundAttached" and not hasattr(self.r.world, "lib"):   # v0.5 (Longer Grabs fakes); worlds with lib record it there
            from fakes import FakeSound
            if args.get("Sound") is None: return None
            s = FakeSound(self.r.world, args["Sound"], args.get("AttachToComponent"), str(args.get("AttachPointName", "")),
                          args.get("VolumeMultiplier", 1.0))
            self.r.world.sounds.append(s); return s
        if fn_ == "GetTimeSeconds":
            return getattr(self.r.world, "t", 0.0)
        if fn_ == "Array_Add":
            args["TargetArray"].append(args["NewItem"]); return len(args["TargetArray"]) - 1
        if fn_ == "Array_Find":                   # v0.41 (objects by identity)
            arr = args["TargetArray"] or []
            return next((i for i, x in enumerate(arr) if x is args["ItemToFind"] or (not hasattr(x, "__dict__") and x == args["ItemToFind"])), -1)
        if fn_ == "Array_Set":
            arr, i = args["TargetArray"], int(args["Index"])
            if i >= len(arr) and str(args.get("bSizeToFit")).lower() == "true":   # v0.65: UE grows the array (py2bp track ring)
                arr.extend([type(args["Item"])() if isinstance(args["Item"], (int, float)) else None] * (i + 1 - len(arr)))
            arr[i] = args["Item"]; return None
        if fn_ == "Array_Append":
            args["TargetArray"].extend(args["SourceArray"] or []); return None
        if fn_ == "Array_Remove":                 # v0.38 (by index)
            del args["TargetArray"][args["IndexToRemove"]]; return None
        if fn_ == "Array_AddUnique":              # third review 3 (actor tags)
            arr = args["TargetArray"]
            if args["NewItem"] in arr: return -1
            arr.append(args["NewItem"]); return len(arr) - 1
        if fn_ == "Array_RemoveItem":
            arr = args["TargetArray"]; n0 = len(arr); arr[:] = [x for x in arr if x != args["Item"]]; return n0 != len(arr)
        if fn_ == "ActorHasTag":
            return args["Tag"] in getattr(args["self"], "Tags", [])
        if fn_ == "Array_Clear":
            args["TargetArray"].clear(); return None
        if fn_ == "GetPlayerController":         # v0.5: the camera check (view target) and the fight-back key
            return getattr(self.r.world, "pc", None)
        if fn_ == "CreateSaveGameObject":       # Save: a plain object takes the variables; writing it is a no-op here
            _SG = type("_SG", (), {"classes": (str(args["SaveGameClass"]).rsplit(".", 1)[0],)})
            return _SG()
        if fn_ == "SaveGameToSlot":
            self.r.saves = getattr(self.r, "saves", 0) + 1
            if hasattr(self.r.world, "slots"):                                 # v0.64: a real slot (maps copied, as a written file)
                import copy; self.r.world.slots[args["SlotName"]] = copy.deepcopy(args["SaveGameObject"])
            return True
        if fn_ == "Map_Clear":
            args["TargetMap"].clear(); return None
        if fn_ == "Map_Add":                     # final review I1: the page's value map (the dict object lives in run.v)
            args["TargetMap"][str(args["Key"])] = args["Value"]; return None
        if fn_ == "Map_Contains": return str(args["Key"]) in args["TargetMap"]
        if fn_ == "Map_Remove": return args["TargetMap"].pop(str(args["Key"]), None) is not None
        if fn_ == "Map_Find":
            m = args["TargetMap"]; k = str(args["Key"])
            return {"Value": m.get(k, 0.0), "ReturnValue": k in m}
        if fn_ == "RandomFloatInRange":          # v0.5: the world's random source (tests seed it)
            return self.r.world.rng.uniform(args["Min"], args["Max"])
        if fn_ == "RandomIntegerInRange":
            return self.r.world.rng.randint(args["Min"], args["Max"])
        if fn_ == "LoadAsset_Blocking":
            return self.r.world.load(args["Asset"])
        if fn_ == "LoadClassAsset_Blocking":     # v0.74 / v1.8: the AltUI check; a world without load_class has every class
            lc = getattr(self.r.world, "load_class", None); return args["AssetClass"] if lc is None else lc(args["AssetClass"])
        if fn_ == "GetPathName":
            return getattr(args["Object"], "path", "") if args["Object"] is not None else ""
        if fn_ in LIB and cls.startswith("/Script/Engine.Kismet"):
            return LIB[fn_](args)
        hook = getattr(self.r.world, "lib", None)
        if hook is not None:
            res = hook(fn_, args, self.r)
            if res is not NOT_HANDLED:
                self.r.calls.append((fn_, None, args)); return res
        target = args.get("self")
        if target is not None and hasattr(target, fn_):
            res = getattr(target, fn_)(args)
            self.r.calls.append((fn_, target, args))
            return res
        if "self" in args and target is None and not cls.startswith("/Script/Engine.Kismet"):
            self.r.calls.append(("accessed None", fn_, args)); return ACCESSED_NONE     # as Unreal: zero outputs
        raise NotImplementedError("call %s.%s (self=%r)" % (cls, fn_, target))

    def run_from(self, cur):
        """v0.5: run an exec chain from node id `cur` until it ends (a loop body)."""
        if cur: self.run(cur, at=True)

    def run(self, start, at=False):
        cur = start if start != "entry" else self.next.get("entry:then")
        if start != "entry":
            cur = self.next.get(start + ":then")
        if at: cur = start                         # v0.5 (run_from): start AT this node, not after it
        while cur and cur != "return":
            nid, pin = (cur.split(":") + [None])[:2]
            n = self.nodes[nid]
            k = n["kind"]
            nxt = self.next.get(nid + ":then")
            if k == "set":
                args = self.inputs(nid)
                value = args[n["var"]]
                if n.get("class"):
                    setattr(args["self"], n["var"], value)
                    self.r.calls.append(("set " + n["var"], args["self"], {"value": value}))
                else:
                    self.r.v[n["var"]] = list(value) if isinstance(value, list) else value   # UE: setting an array var copies it
                    value = self.r.v[n["var"]]                                                # its output pin = the variable (the copy)
                self.cache[nid] = {n["var"]: value}
            elif k == "spawn":
                args = self.inputs(nid)
                self.cache[nid] = self.r.world.spawn(args["Class"], args["SpawnTransform"])
                self.r.calls.append(("spawn", None, args))
            elif k in ("call", "call_self"):
                self.cache[nid] = self.invoke(nid)
            elif k == "bind_event":
                self.r.binds.append((n["delegate"], self.inputs(nid)["self"], nid + "_ev"))
            elif k == "foreach":                   # v0.5: ForEachLoop - the body per element, then Completed
                arr = list(self.inputs(nid).get("Array") or [])
                for i, el in enumerate(arr):
                    self.cache[nid] = {"Array Element": el, "Array Index": i}
                    self.run_from(self.next.get(nid + ":LoopBody"))
                nxt = self.next.get(nid + ":Completed")
            elif k == "macro" and n.get("name") == "ForLoop":   # v0.65 (py2bp range_): Loop Body (= then) per index, then Completed
                a = self.inputs(nid)
                for i in range(int(a["First Index"]), int(a["Last Index"]) + 1):
                    self.cache[nid] = {"Index": i}
                    self.run_from(self.next.get(nid + ":then"))
                nxt = self.next.get(nid + ":Completed")
            elif k == "get_row":                   # v0.5: a data-table row (RowNotFound unwired = the chain ends)
                args = self.inputs(nid)
                row = getattr(self.r.world, "tables", {}).get(n["table"], {}).get(str(args["RowName"]))
                self.cache[nid] = {"OutRow": row, "ReturnValue": row is not None}
                if row is None: nxt = None
            elif k == "branch":
                c = self.inputs(nid)["Condition"]
                nxt = self.next.get(nid + ":then") if c else self.next.get(nid + ":else")
            elif k == "cast":
                obj = self.inputs(nid).get("Object")
                ok = obj is not None and n["class"] in getattr(obj, "classes", ())
                self.cache[nid] = {"bSuccess": ok, "__obj": obj if ok else None}
                nxt = self.next.get(nid + ":then") if ok else self.next.get(nid + ":CastFailed")
            else:
                raise NotImplementedError("exec node kind %s" % k)
            cur = nxt
        outs = {}
        for dst, src in self.into.items():
            if dst.startswith("return."):
                outs[dst.split(".", 1)[1]] = self.val("@" + src)
        return outs
