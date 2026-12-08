"""Rotation rings on the limb of a frozen ragdoll or on an object last touched (internal design notes).

Three rings (red, green, blue) about the axes of the part itself: static mesh components on the manager, mesh SM_Ring
(scripts/quickmenu/ringmesh.py: a thin torus of radius RING_MESH_R about Z), the joint spheres' material. A left drag on a ring turns
the part about that ring's axis only; the old ways (right drag, wheel, number fields) stay.

RingKind: 1 = a limb (RingBone = the touched bone itself: it turns about its own joint, whether that joint is loose or not), 2 = the
whole figure about its pelvis (a bone the pose cannot turn), 3 = an object about its origin. Ring Frame Update gives the centre RingC, the three unit
axes RingA0..2 (a right-handed triad: A0 x A1 = A2, cyclic) and the radius RingR, which follows the camera's distance so the rings
keep about the same size on screen.

No collision: a ring is hit by intersecting the mouse ray with its plane (Ring Hit - the point must lie near the radius; a ring
seen edge-on is passed over), the nearest one wins. While dragged, the angle of that intersection about the axis, measured in the
basis frozen at the grab (RingU, RingV), gives the turn: limb -> the figure's Apply Turn (the held pose, as the right drag), figure
and object -> the actor turned about the centre."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *

RING_MESH = M + "/Mesh/SM_Ring"; RING_MESH_R = 50.0   # the mesh's major radius, cm
RING_MAT = M + "/Mat/M_JointMarker"                   # unlit, over everything, pale behind what lies in front (material.py)
RING_NEAR, RING_FAR, RING_PALE = 30.0, 60.0, 0.4      # its depth band (cm) and the opacity behind the body
RING_SCREEN = 0.025                   # radius = camera distance x this (0.05 until 2026-11-24: asked for at half the size)
RING_MIN, RING_MAX = 3.0, 100.0       # cm
RING_TOL = 0.35                       # a hit: within this share of the radius of the ring's line (0.22 at twice the radius: the band on screen shrinks less than the ring)
RING_EDGE = 0.10                      # |cos| between ray and axis below this: seen edge-on, not grabbable
RING_PLANE_EDGE = 0.02                # while dragging: the plane is followed down to this
RING_COLORS = ("(R=0.9,G=0.1,B=0.1,A=1)", "(R=0.12,G=0.8,B=0.12,A=1)", "(R=0.2,G=0.35,B=1.0,A=1)")   # A0 / A1 / A2
RING_HOT = "(R=1.0,G=0.9,B=0.25,A=1)"                                                                # under the mouse / dragged
E_SMC = "/Script/Engine.StaticMeshComponent"; E_PRIMC = "/Script/Engine.PrimitiveComponent"; E_SCENEC = "/Script/Engine.SceneComponent"
E_MIDC = "/Script/Engine.MaterialInstanceDynamic"; E_PCM = "/Script/Engine.PlayerCameraManager"
S_VEC = "struct:/Script/CoreUObject.Vector"; S_ROT = "struct:/Script/CoreUObject.Rotator"
RAGDOLL = M + "/BP_AltUIRagdoll"; PROP = M + "/BP_AltUIProp"
RAGLOG = os.environ.get("ALTUI_RAGLOG") == "1"   # measuring build: what each click did to the rings, and what the next tick made of it (AltUI_Log.sav)
K_STRL = "/Script/Engine.KismetStringLibrary"
CONV = {"bool": ("Conv_BoolToString", "InBool"), "int": ("Conv_IntToString", "InInt"), "name": ("Conv_NameToString", "InName"), "float": ("Conv_FloatToString", "InFloat"),
        "vec": ("Conv_VectorToString", "InVec")}


def sv(g, nid, kind, pin):
    """String pin of a value (log builds)."""
    f, a = CONV[kind]; g.call(nid, K_STRL, f, inp={a: pin}); return "@%s.ReturnValue" % nid


def arm(g, p):
    """Log builds: the next Ring Tick writes what it sees. Returns the node ids to chain."""
    g.set(p + "l1", "RingLog", inp={"RingLog": "true"}); g.set(p + "l2", "RingLogShow", inp={"RingLogShow": "true"}); return [p + "l1", p + "l2"]

VARS = [var("RingKind", "int"), var("RingActor", "object:" + E_ACTOR), var("RingBone", "name"), var("RingC", S_VEC), var("RingR", "float", default="20.0"),
        *[var("RingA%d" % i, S_VEC) for i in range(3)], var("RingComps", "object:" + E_SMC, "array"), var("RingMids", "object:" + E_MIDC, "array"),
        var("RingTmp", "object:" + E_SMC), var("RingBuilt", "bool"), var("RingShown", "bool"), var("RingHover", "int", default="-1"),
        var("RingDrag", "bool"), var("RingIdx", "int"), var("RingAxis", S_VEC), var("RingU", S_VEC), var("RingV", S_VEC), var("RingLast", "float"), var("RingRePhys", "bool")]


def axis_of(g, p, idx_pin):
    """Vector pin: RingA<idx>."""
    for i in range(3): g.get("%sa%d" % (p, i), "RingA%d" % i)
    g.call(p + "e1", K_MATH, "EqualEqual_IntInt", inp={"A": idx_pin, "B": "1"}); g.call(p + "e2", K_MATH, "EqualEqual_IntInt", inp={"A": idx_pin, "B": "2"})
    g.call(p + "s1", K_MATH, "SelectVector", inp={"A": "@%sa1.RingA1" % p, "B": "@%sa0.RingA0" % p, "bPickA": "@%se1.ReturnValue" % p})
    g.call(p + "s2", K_MATH, "SelectVector", inp={"A": "@%sa2.RingA2" % p, "B": "@%ss1.ReturnValue" % p, "bPickA": "@%se2.ReturnValue" % p}); return "@%ss2.ReturnValue" % p


def plane_point(g, p, axis_pin, origin_pin, dir_pin, edge):
    """Ray (origin, unit dir) against the plane through RingC with normal axis: pins (usable, t, point). usable = not edge-on and
    in front of the ray's start."""
    g.get(p + "c", "RingC"); g.call(p + "den", K_MATH, "Dot_VectorVector", inp={"A": dir_pin, "B": axis_pin}); g.call(p + "ad", K_MATH, "Abs", inp={"A": "@%sden.ReturnValue" % p})
    g.call(p + "okd", K_MATH, "Greater_FloatFloat", inp={"A": "@%sad.ReturnValue" % p, "B": str(edge)})
    g.call(p + "sd", K_MATH, "SelectFloat", inp={"A": "@%sden.ReturnValue" % p, "B": "1.0", "bPickA": "@%sokd.ReturnValue" % p})   # never divide by ~0
    g.call(p + "co", K_MATH, "Subtract_VectorVector", inp={"A": "@%sc.RingC" % p, "B": origin_pin}); g.call(p + "num", K_MATH, "Dot_VectorVector", inp={"A": "@%sco.ReturnValue" % p, "B": axis_pin})
    g.call(p + "t", K_MATH, "Divide_FloatFloat", inp={"A": "@%snum.ReturnValue" % p, "B": "@%ssd.ReturnValue" % p}); g.call(p + "fr", K_MATH, "Greater_FloatFloat", inp={"A": "@%st.ReturnValue" % p, "B": "0.0"})
    g.call(p + "mv", K_MATH, "Multiply_VectorFloat", inp={"A": dir_pin, "B": "@%st.ReturnValue" % p}); g.call(p + "pt", K_MATH, "Add_VectorVector", inp={"A": origin_pin, "B": "@%smv.ReturnValue" % p})
    g.call(p + "ok", K_MATH, "BooleanAND", inp={"A": "@%sokd.ReturnValue" % p, "B": "@%sfr.ReturnValue" % p})
    return "@%sok.ReturnValue" % p, "@%st.ReturnValue" % p, "@%spt.ReturnValue" % p


def f_hit():
    """The ring under the ray (origin, unit dir): idx 0..2 or -1, and the point on its plane. A ring counts when the ray meets its plane
    within RING_TOL x radius of its line; the nearest to the ray's start wins."""
    g = G(); best_t, best_i, best_p = "1000000000.0", "-1", "(X=0,Y=0,Z=0)"
    g.get("gr", "RingR"); g.call("tol", K_MATH, "Multiply_FloatFloat", inp={"A": "@gr.RingR", "B": str(RING_TOL)})
    for i in range(3):
        p = "r%d" % i; g.get(p + "ax", "RingA%d" % i); ok, t, pt = plane_point(g, p, "@%sax.RingA%d" % (p, i), "@entry.origin", "@entry.dir", RING_EDGE)
        g.get(p + "c2", "RingC"); g.call(p + "d", K_MATH, "Vector_Distance", inp={"V1": pt, "V2": "@%sc2.RingC" % p}); g.get(p + "r", "RingR")
        g.call(p + "e", K_MATH, "Subtract_FloatFloat", inp={"A": "@%sd.ReturnValue" % p, "B": "@%sr.RingR" % p}); g.call(p + "ae", K_MATH, "Abs", inp={"A": "@%se.ReturnValue" % p})
        g.call(p + "near", K_MATH, "Less_FloatFloat", inp={"A": "@%sae.ReturnValue" % p, "B": "@tol.ReturnValue"}); g.call(p + "hit", K_MATH, "BooleanAND", inp={"A": ok, "B": "@%snear.ReturnValue" % p})
        g.call(p + "cl", K_MATH, "Less_FloatFloat", inp={"A": t, "B": best_t}); g.call(p + "take", K_MATH, "BooleanAND", inp={"A": "@%shit.ReturnValue" % p, "B": "@%scl.ReturnValue" % p})
        if i < 2: g.call(p + "bt", K_MATH, "SelectFloat", inp={"A": t, "B": best_t, "bPickA": "@%stake.ReturnValue" % p})   # the last ring's nearest distance is asked by no one
        g.call(p + "bi", K_MATH, "SelectInt", inp={"A": str(i), "B": best_i, "bPickA": "@%stake.ReturnValue" % p})
        g.call(p + "bp", K_MATH, "SelectVector", inp={"A": pt, "B": best_p, "bPickA": "@%stake.ReturnValue" % p})
        best_t, best_i, best_p = "@%sbt.ReturnValue" % p, "@%sbi.ReturnValue" % p, "@%sbp.ReturnValue" % p
    g.link(best_i[1:], "return.idx"); g.link(best_p[1:], "return.point")
    return fn("Ring Hit", [param("origin", S_VEC), param("dir", S_VEC)], [param("idx", "int"), param("point", S_VEC)], graph=g, pure=True)


def f_plane_point():
    """While dragging: the ray's point on the plane of the dragged ring (normal RingAxis); ok false = edge-on or behind the camera."""
    g = G(); g.get("gax", "RingAxis"); ok, t, pt = plane_point(g, "p", "@gax.RingAxis", "@entry.origin", "@entry.dir", RING_PLANE_EDGE)
    g.link(ok[1:], "return.ok"); g.link(pt[1:], "return.point")
    return fn("Ring Plane Point", [param("origin", S_VEC), param("dir", S_VEC)], [param("ok", "bool"), param("point", S_VEC)], graph=g, pure=True)


def f_angle():
    """Degrees of `point` about the ring's centre in the basis (u, v): 0 along u, 90 along v. A turn by +x about u x v adds x."""
    g = G(); g.get("gc", "RingC"); g.call("d", K_MATH, "Subtract_VectorVector", inp={"A": "@entry.point", "B": "@gc.RingC"})
    g.call("x", K_MATH, "Dot_VectorVector", inp={"A": "@d.ReturnValue", "B": "@entry.u"}); g.call("y", K_MATH, "Dot_VectorVector", inp={"A": "@d.ReturnValue", "B": "@entry.v"})
    g.call("a", K_MATH, "DegAtan2", inp={"Y": "@y.ReturnValue", "X": "@x.ReturnValue"}); g.link("a.ReturnValue", "return.deg")
    return fn("Ring Angle", [param("point", S_VEC), param("u", S_VEC), param("v", S_VEC)], [param("deg", "float")], graph=g, pure=True)


def f_allowed():
    """Rings may show: the switch on, a target that still exists, and the page its kind belongs to - a figure: the panel open on
    Ragdolls (normal camera) or the Ragdolls mode (frozen or not: Ring Tick looks at that); an object: the panel open on Objects
    (normal camera), and wherever a figure's rings may show - objects are clicked and posed there as well."""
    g = G(); g.get("gof", "RingsOff"); g.call("on", K_MATH, "Not_PreBool", inp={"A": "@gof.RingsOff"}); g.get("gk", "RingKind"); g.call("hk", K_MATH, "NotEqual_IntInt", inp={"A": "@gk.RingKind", "B": "0"})
    g.get("ga", "RingActor"); g.call("va", K_SYS, "IsValid", inp={"Object": "@ga.RingActor"})
    g.get("gcm", "CamMode"); g.call("c0", K_MATH, "EqualEqual_IntInt", inp={"A": "@gcm.CamMode", "B": "0"}); g.call("c3", K_MATH, "EqualEqual_IntInt", inp={"A": "@gcm.CamMode", "B": "3"})
    g.get("gpo", "PanelOpen"); g.get("gpg", "Page"); g.call("ir", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Ragdolls"}); g.call("io", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Objects"})
    g.call("p0", K_MATH, "BooleanAND", inp={"A": "@gpo.PanelOpen", "B": "@c0.ReturnValue"})
    g.call("rp", K_MATH, "BooleanAND", inp={"A": "@p0.ReturnValue", "B": "@ir.ReturnValue"}); g.call("rag", K_MATH, "BooleanOR", inp={"A": "@rp.ReturnValue", "B": "@c3.ReturnValue"})
    g.call("objok", K_MATH, "BooleanAND", inp={"A": "@p0.ReturnValue", "B": "@io.ReturnValue"}); g.call("k3", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "3"})
    g.call("oany", K_MATH, "BooleanOR", inp={"A": "@objok.ReturnValue", "B": "@rag.ReturnValue"})
    g.call("nk3", K_MATH, "Not_PreBool", inp={"A": "@k3.ReturnValue"}); g.call("po", K_MATH, "BooleanAND", inp={"A": "@k3.ReturnValue", "B": "@oany.ReturnValue"})
    g.call("pr", K_MATH, "BooleanAND", inp={"A": "@nk3.ReturnValue", "B": "@rag.ReturnValue"}); g.call("pok", K_MATH, "BooleanOR", inp={"A": "@po.ReturnValue", "B": "@pr.ReturnValue"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@on.ReturnValue", "B": "@hk.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@va.ReturnValue"})
    g.call("a3", K_MATH, "BooleanAND", inp={"A": "@a2.ReturnValue", "B": "@pok.ReturnValue"}); g.link("a3.ReturnValue", "return.yes")
    return fn("Ring Allowed", [], [param("yes", "bool")], graph=g, pure=True)


def f_build():
    """Once: the three ring components on the manager - absolute transform, SM_Ring, an own instance of the joint spheres' material in
    the ring's colour, no collision, no shadow, hidden."""
    g = G(); g.get("gb", "RingBuilt"); g.call("nb", K_MATH, "Not_PreBool", inp={"A": "@gb.RingBuilt"}); g.branch("b", "@nb.ReturnValue"); tail = ["entry", "b"]
    for i in range(3):
        p = "c%d" % i; g.self_(p + "me"); g.call(p + "tf", K_MATH, "MakeTransform", inp={"Location": "(X=0,Y=0,Z=0)", "Rotation": "(Pitch=0,Yaw=0,Roll=0)", "Scale": "(X=1,Y=1,Z=1)"})
        g.call(p + "nc", E_ACTOR, "AddComponentByClass", inp={"self": "@%sme.self" % p, "Class": E_SMC, "bManualAttachment": "false", "RelativeTransform": "@%stf.ReturnValue" % p, "bDeferredFinish": "false"})
        g.cast(p + "cs", E_SMC, "@%snc.ReturnValue" % p); g.set(p + "st", "RingTmp", inp={"RingTmp": "@%scs.AsStatic Mesh Component" % p}); g.get(p + "gm", "RingTmp"); m = "@%sgm.RingTmp" % p
        g.call(p + "ab", E_SCENEC, "SetAbsolute", inp={"self": m, "bNewAbsoluteLocation": "true", "bNewAbsoluteRotation": "true", "bNewAbsoluteScale": "true"})
        g.call(p + "sm", E_SMC, "SetStaticMesh", inp={"self": m, "NewMesh": RING_MESH}); g.call(p + "mt", E_PRIMC, "SetMaterial", inp={"self": m, "ElementIndex": "0", "Material": RING_MAT})
        g.call(p + "md", E_PRIMC, "CreateDynamicMaterialInstance", inp={"self": m, "ElementIndex": "0", "SourceMaterial": "None", "OptionalName": "None"})
        g.call(p + "pn", E_MIDC, "SetScalarParameterValue", inp={"self": "@%smd.ReturnValue" % p, "ParameterName": "Near", "Value": str(RING_NEAR)})
        g.call(p + "pf", E_MIDC, "SetScalarParameterValue", inp={"self": "@%smd.ReturnValue" % p, "ParameterName": "Far", "Value": str(RING_FAR)})
        g.call(p + "pp", E_MIDC, "SetScalarParameterValue", inp={"self": "@%smd.ReturnValue" % p, "ParameterName": "Pale", "Value": str(RING_PALE)})
        g.call(p + "pc", E_MIDC, "SetVectorParameterValue", inp={"self": "@%smd.ReturnValue" % p, "ParameterName": "Color", "Value": RING_COLORS[i]})
        g.get(p + "gmi", "RingMids"); g.call(p + "ami", K_ARR, "Array_Add", inp={"TargetArray": "@%sgmi.RingMids" % p, "NewItem": "@%smd.ReturnValue" % p})
        g.get(p + "gcs", "RingComps"); g.call(p + "acs", K_ARR, "Array_Add", inp={"TargetArray": "@%sgcs.RingComps" % p, "NewItem": m})
        g.call(p + "ce", E_PRIMC, "SetCollisionEnabled", inp={"self": m, "NewType": "NoCollision"}); g.call(p + "sh", E_PRIMC, "SetCastShadow", inp={"self": m, "NewCastShadow": "false"})
        g.call(p + "vi", E_SCENEC, "SetVisibility", inp={"self": m, "bNewVisibility": "false", "bPropagateToChildren": "false"})
        tail += [p + "nc", p + "st", p + "ab", p + "sm", p + "mt", p + "md", p + "pn", p + "pf", p + "pp", p + "pc", p + "ami", p + "acs", p + "ce", p + "sh", p + "vi"]
    g.set("sb", "RingBuilt", inp={"RingBuilt": "true"}); g.chain(*tail, "sb")
    return fn("Ring Build", graph=g)


def f_frame_update():
    """RingC / RingA0..2 from the target as it is now, RingR from the camera's distance. Limb: the figure's Ring Frame (joint, long
    axis, the two across); figure: its pelvis and the actor's axes; object: where it is as a whole (BP_AltUIProp.Where: the actor, or
    the mesh simulating on its own) - followed every frame, so the rings stay on an object dragged with the left button or falling."""
    g = G(); g.get("gk", "RingKind"); g.call("k1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "1"}); g.branch("b1", "@k1.ReturnValue")
    g.get("ga", "RingActor"); g.cast("cr", RAGDOLL, "@ga.RingActor"); g.call("rf", RAGDOLL, "Ring Frame", inp={"self": "@cr.AsBP Alt UIRagdoll"})
    g.set("lc", "RingC", inp={"RingC": "@rf.center"}); limb = ["lc"]
    for i, pin in enumerate(("long", "side", "front")): g.set("l%d" % i, "RingA%d" % i, inp={"RingA%d" % i: "@rf.%s" % pin}); limb.append("l%d" % i)
    # figure / object: the actor's own axes; the centre is the pelvis (figure) or the origin (object)
    g.get("ga2", "RingActor"); g.call("ar", E_ACTOR, "K2_GetActorRotation", inp={"self": "@ga2.RingActor"}); g.call("al", E_ACTOR, "K2_GetActorLocation", inp={"self": "@ga2.RingActor"})
    g.cast("cr2", RAGDOLL, "@ga2.RingActor"); g.get("gbd", "Body", cls=RAGDOLL); g.link("cr2.AsBP Alt UIRagdoll", "gbd.self"); g.call("pv", E_SCENEC, "GetSocketLocation", inp={"self": "@gbd.Body", "InSocketName": "pelvis"})
    g.call("k2", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "2"}); g.branch("b2", "@k2.ReturnValue")
    g.set("fc", "RingC", inp={"RingC": "@pv.ReturnValue"}); g.set("oc", "RingC", inp={"RingC": "@al.ReturnValue"})
    act = []
    for i, f in enumerate(("GetForwardVector", "GetRightVector", "GetUpVector")):
        g.call("v%d" % i, K_MATH, f, inp={"InRot": "@ar.ReturnValue"}); g.set("a%d" % i, "RingA%d" % i, inp={"RingA%d" % i: "@v%d.ReturnValue" % i}); act.append("a%d" % i)
    # object: its Where (gen_prop.py) - with physics on the mesh simulates on its own and leaves the actor behind (dragged with the left
    # button, falling, settling); the actor only catches up when physics stops (a ring grab did that: the rings jumped, ui-test-219 2026-12-07)
    g.cast("cpo", PROP, "@ga2.RingActor", pure=False); g.call("wh", PROP, "Where", inp={"self": "@cpo.AsBP Alt UIProp"}); g.call("wb", K_MATH, "BreakTransform", inp={"InTransform": "@wh.where"})
    g.set("pc", "RingC", inp={"RingC": "@wb.Location"}); obj = []
    for i, f in enumerate(("GetForwardVector", "GetRightVector", "GetUpVector")):
        g.call("w%d" % i, K_MATH, f, inp={"InRot": "@wb.Rotation"}); g.set("o%d" % i, "RingA%d" % i, inp={"RingA%d" % i: "@w%d.ReturnValue" % i}); obj.append("o%d" % i)
    # radius: about the same size on screen
    g.get("gpc", "PC"); g.get("gcmg", "PlayerCameraManager", cls=E_PC); g.link("gpc.PC", "gcmg.self"); g.call("cl", E_PCM, "GetCameraLocation", inp={"self": "@gcmg.PlayerCameraManager"})
    g.get("gc", "RingC"); g.call("ds", K_MATH, "Vector_Distance", inp={"V1": "@cl.ReturnValue", "V2": "@gc.RingC"}); g.call("rr", K_MATH, "Multiply_FloatFloat", inp={"A": "@ds.ReturnValue", "B": str(RING_SCREEN)})
    g.call("rc", K_MATH, "FClamp", inp={"Value": "@rr.ReturnValue", "Min": str(RING_MIN), "Max": str(RING_MAX)}); g.set("sr", "RingR", inp={"RingR": "@rc.ReturnValue"})
    g.chain("entry", "b1", *limb, "sr"); g.chain("b1:else", "b2", "fc", *act, "sr"); g.chain("b2:else", "cpo", "pc", *obj, "sr"); g.chain("cpo:CastFailed", "oc", act[0])
    return fn("Ring Frame Update", graph=g)


def f_target_rag(ui):
    """A figure's part was touched: frozen -> the rings go to that part's own joint (the figure's Ring Begin holds the pose and finds
    the limb's long axis) - no joint has to be loose for it; a bone the pose cannot turn -> the whole figure; active -> no rings."""
    g = G(); g.cast("cr", RAGDOLL, "@entry.actor"); g.get("gac", "Active", cls=RAGDOLL); g.link("cr.AsBP Alt UIRagdoll", "gac.self"); g.branch("bac", "@gac.Active")
    g.n("clr", "call_self", function="Ring Clear")
    g.set("sa", "RingActor", inp={"RingActor": "@entry.actor"})
    g.call("rb", RAGDOLL, "Ring Begin", inp={"self": "@cr.AsBP Alt UIRagdoll", "bone": "@entry.bone"}); g.branch("bok", "@rb.ok")
    g.set("k1", "RingKind", inp={"RingKind": "1"}); g.set("sb", "RingBone", inp={"RingBone": "@entry.bone"}); g.set("k2", "RingKind", inp={"RingKind": "2"}); g.set("sb2", "RingBone", inp={"RingBone": "pelvis"})
    g.chain("entry", "bac", "clr"); g.chain("bac:else", "sa", "rb", "bok", "k1", "sb"); g.chain("bok:else", "k2", "sb2")
    if RAGLOG:
        g.get("lk", "RingKind"); g.get("lac", "Active", cls=RAGDOLL); g.link("cr.AsBP Alt UIRagdoll", "lac.self")
        ui.log(g, "trg", ["ring target rag bone=", sv(g, "lsb", "name", "@entry.bone"), " active=", sv(g, "lsa", "bool", "@lac.Active"), " kind=", sv(g, "lsk", "int", "@lk.RingKind")])
        a = arm(g, "a")
        for e in ("clr", "sb", "sb2"): g.chain(e, *a, "lgtrg")
    return fn("Ring Target Rag", [param("actor", "object:" + E_ACTOR), param("bone", "name")], graph=g)


def f_target_obj(ui):
    g = G(); g.set("sa", "RingActor", inp={"RingActor": "@entry.actor"}); g.set("k", "RingKind", inp={"RingKind": "3"}); g.chain("entry", "sa", "k")
    if RAGLOG: ui.log(g, "tob", ["ring target obj"]); g.chain("k", *arm(g, "a"), "lgtob")
    return fn("Ring Target Obj", [param("actor", "object:" + E_ACTOR)], graph=g)


def f_clear(ui):
    g = G(); g.set("k", "RingKind", inp={"RingKind": "0"}); g.set("a", "RingActor", inp={"RingActor": "None"}); g.chain("entry", "k", "a")
    if RAGLOG: ui.log(g, "clr", ["ring clear"]); g.chain("a", *arm(g, "a"), "lgclr")
    return fn("Ring Clear", graph=g)


def f_tick(ui):
    """Every frame (not paused): rings shown where Ring Allowed says so - the frame taken from the target, the three components
    placed (turned so the mesh's Z is the ring's axis, scaled to RingR), the ring under the mouse (or the dragged one) in the hot
    colour; else hidden. A target that is gone is forgotten."""
    g = G(); g.n("al", "call_self", function="Ring Allowed"); g.branch("b", "@al.yes")
    # not allowed: hide once; forget a target that no longer exists
    g.get("gsh", "RingShown"); g.branch("bsh", "@gsh.RingShown"); g.get("gcs0", "RingComps"); g.foreach("fh", "@gcs0.RingComps")
    g.call("hv", E_SCENEC, "SetVisibility", inp={"self": "@fh.Array Element", "bNewVisibility": "false", "bPropagateToChildren": "false"}); g.set("s0", "RingShown", inp={"RingShown": "false"})
    g.get("ga", "RingActor"); g.call("va", K_SYS, "IsValid", inp={"Object": "@ga.RingActor"}); g.branch("bva", "@va.ReturnValue"); g.set("k0", "RingKind", inp={"RingKind": "0"})
    # allowed; a figure only while frozen
    g.get("gk", "RingKind"); g.call("k3", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "3"}); g.branch("bk3", "@k3.ReturnValue")
    g.get("gar", "RingActor"); g.cast("crt", RAGDOLL, "@gar.RingActor", pure=False); g.get("gac", "Active", cls=RAGDOLL); g.link("crt.AsBP Alt UIRagdoll", "gac.self"); g.branch("bact", "@gac.Active")
    g.n("bd", "call_self", function="Ring Build"); g.n("fu", "call_self", function="Ring Frame Update")
    head = ui.mouse_ray(g, "m"); g.n("ht", "call_self", function="Ring Hit", inp={"origin": "@mmw.WorldLocation", "dir": "@mmw.WorldDirection"})
    g.get("gdr", "RingDrag"); g.get("gix", "RingIdx"); g.call("hv2", K_MATH, "SelectInt", inp={"A": "@gix.RingIdx", "B": "@ht.idx", "bPickA": "@gdr.RingDrag"}); g.set("sh", "RingHover", inp={"RingHover": "@hv2.ReturnValue"})
    g.get("gr", "RingR"); g.call("sc", K_MATH, "Divide_FloatFloat", inp={"A": "@gr.RingR", "B": str(RING_MESH_R)}); g.call("sv", K_MATH, "MakeVector", inp={"X": "@sc.ReturnValue", "Y": "@sc.ReturnValue", "Z": "@sc.ReturnValue"})
    tail = []
    for i in range(3):
        p = "r%d" % i; g.get(p + "cs", "RingComps"); g.call(p + "g", K_ARR, "Array_Get", inp={"TargetArray": "@%scs.RingComps" % p, "Index": str(i)}); m = "@%sg.Item" % p
        g.get(p + "c", "RingC"); g.call(p + "l", E_SCENEC, "K2_SetWorldLocation", inp={"self": m, "NewLocation": "@%sc.RingC" % p, "bSweep": "false", "bTeleport": "true"})
        g.get(p + "a", "RingA%d" % i); g.call(p + "rz", K_MATH, "MakeRotFromZ", inp={"Z": "@%sa.RingA%d" % (p, i)})
        g.call(p + "r", E_SCENEC, "K2_SetWorldRotation", inp={"self": m, "NewRotation": "@%srz.ReturnValue" % p, "bSweep": "false", "bTeleport": "true"})
        g.call(p + "s", E_SCENEC, "SetWorldScale3D", inp={"self": m, "NewScale": "@sv.ReturnValue"})
        g.call(p + "v", E_SCENEC, "SetVisibility", inp={"self": m, "bNewVisibility": "true", "bPropagateToChildren": "false"})
        g.get(p + "h", "RingHover"); g.call(p + "eq", K_MATH, "EqualEqual_IntInt", inp={"A": "@%sh.RingHover" % p, "B": str(i)})
        g.call(p + "col", K_MATH, "SelectColor", inp={"A": RING_HOT, "B": RING_COLORS[i], "bPickA": "@%seq.ReturnValue" % p})
        g.get(p + "mi", "RingMids"); g.call(p + "mg", K_ARR, "Array_Get", inp={"TargetArray": "@%smi.RingMids" % p, "Index": str(i)})
        g.call(p + "pc", E_MIDC, "SetVectorParameterValue", inp={"self": "@%smg.Item" % p, "ParameterName": "Color", "Value": "@%scol.ReturnValue" % p})
        tail += [p + "l", p + "r", p + "s", p + "v", p + "pc"]
    g.set("s1", "RingShown", inp={"RingShown": "true"})
    first, last = ["entry"], []
    if RAGLOG:
        g.get("q0", "RingLog"); g.branch("qb0", "@q0.RingLog"); g.set("qc0", "RingLog", inp={"RingLog": "false"})
        g.get("qk", "RingKind"); g.get("qa", "RingActor"); g.call("qv", K_SYS, "IsValid", inp={"Object": "@qa.RingActor"}); g.cast("qcr", RAGDOLL, "@qa.RingActor"); g.get("qac", "Active", cls=RAGDOLL); g.link("qcr.AsBP Alt UIRagdoll", "qac.self")
        g.get("qof", "RingsOff"); g.get("qpo", "PanelOpen"); g.get("qpg", "Page"); g.get("qcm", "CamMode"); g.get("qsh", "RingShown")
        ui.log(g, "tk0", ["ring tick allowed=", sv(g, "qs0", "bool", "@al.yes"), " kind=", sv(g, "qs1", "int", "@qk.RingKind"), " actor=", sv(g, "qs2", "bool", "@qv.ReturnValue"),
                          " active=", sv(g, "qs3", "bool", "@qac.Active"), " off=", sv(g, "qs4", "bool", "@qof.RingsOff"), " panel=", sv(g, "qs5", "bool", "@qpo.PanelOpen"),
                          " page=", sv(g, "qs6", "name", "@qpg.Page"), " cam=", sv(g, "qs7", "int", "@qcm.CamMode"), " shown=", sv(g, "qs8", "bool", "@qsh.RingShown")])
        g.chain("entry", "qb0", "qc0", "lgtk0", "b"); g.chain("qb0:else", "b"); first = []
        g.get("q1", "RingLogShow"); g.branch("qb1", "@q1.RingLogShow"); g.set("qc1", "RingLogShow", inp={"RingLogShow": "false"})
        g.get("qc", "RingC"); g.get("qr", "RingR"); g.get("qh", "RingHover"); g.get("qpc", "PC"); g.get("qpm", "PlayerCameraManager", cls=E_PC); g.link("qpc.PC", "qpm.self"); g.call("qcl", E_PCM, "GetCameraLocation", inp={"self": "@qpm.PlayerCameraManager"})
        g.get("qx0", "RingA0"); g.get("qx1", "RingA1"); g.get("qx2", "RingA2"); g.get("qcs", "RingComps"); g.call("qcn", K_ARR, "Array_Length", inp={"TargetArray": "@qcs.RingComps"})
        g.call("qcg", K_ARR, "Array_Get", inp={"TargetArray": "@qcs.RingComps", "Index": "0"}); g.call("qwl", E_SCENEC, "K2_GetComponentLocation", inp={"self": "@qcg.Item"}); g.call("qvi", E_SCENEC, "IsVisible", inp={"self": "@qcg.Item"})
        ui.log(g, "tk1", ["ring shown c=", sv(g, "qt0", "vec", "@qc.RingC"), " r=", sv(g, "qt1", "float", "@qr.RingR"), " cam=", sv(g, "qt2", "vec", "@qcl.ReturnValue"), " a0=", sv(g, "qt3", "vec", "@qx0.RingA0"),
                          " a1=", sv(g, "qt4", "vec", "@qx1.RingA1"), " a2=", sv(g, "qt5", "vec", "@qx2.RingA2"), " hover=", sv(g, "qt6", "int", "@qh.RingHover"), " comps=", sv(g, "qt7", "int", "@qcn.ReturnValue"),
                          " comp0=", sv(g, "qt8", "vec", "@qwl.ReturnValue"), " visible=", sv(g, "qt9", "bool", "@qvi.ReturnValue")])
        last = ["qb1", "qc1", "lgtk1"]
    g.chain(*first, "b", "bk3", "bd", "fu", head, "sh", *tail, "s1", *last); g.chain("bk3:else", "crt", "bact", "bsh"); g.chain("bact:else", "bd"); g.chain("crt:CastFailed", "bsh"); g.chain("b:else", "bsh", "fh"); g.chain("fh", "hv"); g.chain("fh:Completed", "s0", "bva"); g.chain("bsh:else", "bva"); g.chain("bva:else", "k0")
    return fn("Ring Tick", graph=g)


def f_try_begin(ui):
    """A click in the free area, before anything else is picked: plain left on a shown ring starts dragging it. The basis for the
    angle (RingU, RingV: the two other axes, so that U x V = the ring's axis) and the axis are frozen here; a limb gets a fresh Ring
    Begin (the pose held as it is now), an object with physics holds still until the drag ends."""
    g = G(); g.get("gsh", "RingShown"); g.call("nr", K_MATH, "Not_PreBool", inp={"A": "@entry.right"}); g.call("ns", K_MATH, "Not_PreBool", inp={"A": "@entry.shift"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@gsh.RingShown", "B": "@nr.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@ns.ReturnValue"}); g.branch("b", "@a2.ReturnValue")
    head = ui.mouse_ray(g, "m"); g.n("ht", "call_self", function="Ring Hit", inp={"origin": "@mmw.WorldLocation", "dir": "@mmw.WorldDirection"})
    g.set("si", "RingIdx", inp={"RingIdx": "@ht.idx"}); g.get("gi", "RingIdx"); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi.RingIdx", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
    g.call("i1", K_MATH, "Add_IntInt", inp={"A": "@gi.RingIdx", "B": "1"}); g.call("m1", K_MATH, "Percent_IntInt", inp={"A": "@i1.ReturnValue", "B": "3"})
    g.call("i2", K_MATH, "Add_IntInt", inp={"A": "@gi.RingIdx", "B": "2"}); g.call("m2", K_MATH, "Percent_IntInt", inp={"A": "@i2.ReturnValue", "B": "3"})
    g.set("sax", "RingAxis", inp={"RingAxis": axis_of(g, "x", "@gi.RingIdx")}); g.set("su", "RingU", inp={"RingU": axis_of(g, "u", "@m1.ReturnValue")}); g.set("sv", "RingV", inp={"RingV": axis_of(g, "v", "@m2.ReturnValue")})
    g.set("sp", "RingC2", inp={"RingC2": "@ht.point"}); g.get("gp", "RingC2"); g.get("gu", "RingU"); g.get("gv", "RingV")
    g.n("an", "call_self", function="Ring Angle", inp={"point": "@gp.RingC2", "u": "@gu.RingU", "v": "@gv.RingV"}); g.set("sl", "RingLast", inp={"RingLast": "@an.deg"})
    g.set("sd", "RingDrag", inp={"RingDrag": "true"})
    g.get("gk", "RingKind"); g.call("k1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "1"}); g.branch("b1", "@k1.ReturnValue")
    g.get("ga", "RingActor"); g.cast("cr", RAGDOLL, "@ga.RingActor", pure=False, miss="ignore"); g.get("gb", "RingBone"); g.call("rb", RAGDOLL, "Ring Begin", inp={"self": "@cr.AsBP Alt UIRagdoll", "bone": "@gb.RingBone"})
    g.call("k3", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "3"}); g.branch("b3", "@k3.ReturnValue")
    g.get("ga3", "RingActor"); g.cast("cp", PROP, "@ga3.RingActor", pure=False, miss="ignore"); g.get("gph", "Physics", cls=PROP); g.link("cp.AsBP Alt UIProp", "gph.self"); g.branch("bph", "@gph.Physics")
    g.call("pof", PROP, "Set Physics", inp={"self": "@cp.AsBP Alt UIProp", "on": "false"}); g.set("srp", "RingRePhys", inp={"RingRePhys": "true"})
    g.set("s00", "RingDrag", inp={"RingDrag": "false"}); g.get("gdr", "RingDrag"); g.link("gdr.RingDrag", "return.hit")
    g.chain("entry", *(["lgtry"] if RAGLOG else []), "s00", "b", head, "si", "bok", *(["lgtryh"] if RAGLOG else []), "sax", "su", "sv", "sp", "sl", "sd", "b1", "cr", "rb", "return"); g.chain("b1:else", "b3", "cp", "bph", "pof", "srp", "return")
    g.chain("b:else", "return"); g.chain("bok:else", "return"); g.chain("b3:else", "return"); g.chain("bph:else", "return")
    if RAGLOG:   # entry -> log -> the rest
        g.get("lk", "RingKind"); g.get("lsh", "RingShown")
        ui.log(g, "try", ["ring try right=", sv(g, "ls0", "bool", "@entry.right"), " shift=", sv(g, "ls1", "bool", "@entry.shift"), " shown=", sv(g, "ls2", "bool", "@lsh.RingShown"), " kind=", sv(g, "ls3", "int", "@lk.RingKind")])
        ui.log(g, "tryh", ["ring grabbed idx=", sv(g, "ls4", "int", "@gi.RingIdx")])
    return fn("Ring Try Begin", [param("right", "bool"), param("shift", "bool")], [param("hit", "bool")], graph=g)


def f_drag_update(ui):
    """Dragging a ring: the mouse ray's point on the ring's plane, its angle in the frozen basis; the change since the last frame turns
    the part about the ring's axis - a limb through the figure's Apply Turn, a figure / object as an actor about the centre."""
    g = G(); head = ui.mouse_ray(g, "m"); g.n("pp", "call_self", function="Ring Plane Point", inp={"origin": "@mmw.WorldLocation", "dir": "@mmw.WorldDirection"}); g.branch("bok", "@pp.ok")
    g.get("gu", "RingU"); g.get("gv", "RingV"); g.n("an", "call_self", function="Ring Angle", inp={"point": "@pp.point", "u": "@gu.RingU", "v": "@gv.RingV"})
    g.get("gl", "RingLast"); g.call("df", K_MATH, "Subtract_FloatFloat", inp={"A": "@an.deg", "B": "@gl.RingLast"}); g.call("nd", K_MATH, "NormalizeAxis", inp={"Angle": "@df.ReturnValue"})
    g.set("sdl", "RingDelta", inp={"RingDelta": "@nd.ReturnValue"}); g.set("sl", "RingLast", inp={"RingLast": "@an.deg"})
    g.get("gd", "RingDelta"); g.get("gax", "RingAxis"); g.call("rot", K_MATH, "RotatorFromAxisAndAngle", inp={"Axis": "@gax.RingAxis", "Angle": "@gd.RingDelta"})
    g.get("gk", "RingKind"); g.call("k1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "1"}); g.branch("b1", "@k1.ReturnValue")
    g.get("ga", "RingActor"); g.cast("cr", RAGDOLL, "@ga.RingActor", pure=False, miss="ignore"); g.call("at", RAGDOLL, "Apply Turn", inp={"self": "@cr.AsBP Alt UIRagdoll", "delta": "@rot.ReturnValue"})
    # actor about the centre: its origin swings round the centre, then it turns
    g.get("ga2", "RingActor"); g.call("al", E_ACTOR, "K2_GetActorLocation", inp={"self": "@ga2.RingActor"}); g.get("gc", "RingC"); g.call("of", K_MATH, "Subtract_VectorVector", inp={"A": "@al.ReturnValue", "B": "@gc.RingC"})
    g.call("rv", K_MATH, "RotateAngleAxis", inp={"InVect": "@of.ReturnValue", "AngleDeg": "@gd.RingDelta", "Axis": "@gax.RingAxis"}); g.call("nl", K_MATH, "Add_VectorVector", inp={"A": "@gc.RingC", "B": "@rv.ReturnValue"})
    g.call("sla", E_ACTOR, "K2_SetActorLocation", inp={"self": "@ga2.RingActor", "NewLocation": "@nl.ReturnValue", "bSweep": "false", "bTeleport": "true"})
    g.call("ar", E_ACTOR, "K2_AddActorWorldRotation", inp={"self": "@ga2.RingActor", "DeltaRotation": "@rot.ReturnValue", "bSweep": "false", "bTeleport": "true"})
    g.chain("entry", head, "bok", "sdl", "sl", "b1", "cr", "at"); g.chain("b1:else", "sla", "ar")
    return fn("Ring Drag Update", graph=g)


def f_drag_end():
    """The ring is let go: an object held still simulates again, its number fields follow."""
    g = G(); g.set("sd", "RingDrag", inp={"RingDrag": "false"}); g.get("grp", "RingRePhys"); g.branch("b", "@grp.RingRePhys"); g.set("s0", "RingRePhys", inp={"RingRePhys": "false"})
    g.get("ga", "RingActor"); g.cast("cp", PROP, "@ga.RingActor", pure=False, miss="ignore"); g.call("pon", PROP, "Set Physics", inp={"self": "@cp.AsBP Alt UIProp", "on": "true"})
    g.get("gk", "RingKind"); g.call("k3", K_MATH, "EqualEqual_IntInt", inp={"A": "@gk.RingKind", "B": "3"}); g.branch("b3", "@k3.ReturnValue")
    g.get("gs", "ObjSel"); g.call("sv", K_SYS, "IsValid", inp={"Object": "@gs.ObjSel"}); g.branch("bsv", "@sv.ReturnValue"); g.n("rf", "call_self", function="Obj Sel Refresh")
    g.chain("entry", "sd", "b", "s0", "cp", "pon", "b3"); g.chain("b:else", "b3"); g.chain("b3", "bsv", "rf")
    return fn("Ring Drag End", graph=g)


def f_toggle():
    """Status bar link "Rotation rings: on / off" (Ragdolls and Objects): saved; the tick hides or shows them."""
    g = G(); g.get("g", "RingsOff"); g.call("n", K_MATH, "Not_PreBool", inp={"A": "@g.RingsOff"}); g.set("s", "RingsOff", inp={"RingsOff": "@n.ReturnValue"})
    g.n("sv", "call_self", function="Save Settings"); g.n("rs", "call_self", function="Rebuild Status"); g.chain("entry", "s", "sv", "rs")
    return fn("Toggle Rings", graph=g)


VARS += [var("RingC2", S_VEC), var("RingDelta", "float")]
if RAGLOG: VARS += [var("RingLog", "bool"), var("RingLogShow", "bool")]


def functions(ui):
    """For gen_manager_ui. ui = that module (mouse_ray), passed in - this module is imported by it."""
    return [f_hit(), f_plane_point(), f_angle(), f_allowed(), f_build(), f_frame_update(), f_target_rag(ui), f_target_obj(ui), f_clear(ui), f_tick(ui), f_try_begin(ui),
            f_drag_update(ui), f_drag_end(), f_toggle()]


def test_hooks(g):
    """Custom events for tests/editor/test_rings.py: a ring frame set by hand, then the pure functions asked."""
    g.custom("trg0", "Test Ring Frame", [param("c", S_VEC), param("a0", S_VEC), param("a1", S_VEC), param("a2", S_VEC), param("r", "float")])
    g.set("trg0_c", "RingC", inp={"RingC": "@trg0.c"}); g.set("trg0_r", "RingR", inp={"RingR": "@trg0.r"}); t = ["trg0", "trg0_c", "trg0_r"]
    for i in range(3): g.set("trg0_a%d" % i, "RingA%d" % i, inp={"RingA%d" % i: "@trg0.a%d" % i}); t.append("trg0_a%d" % i)
    g.chain(*t)
    g.custom("trg1", "Test Ring Hit", [param("origin", S_VEC), param("dir", S_VEC)]); g.n("trg1_h", "call_self", function="Ring Hit", inp={"origin": "@trg1.origin", "dir": "@trg1.dir"})
    g.set("trg1_i", "RingIdx", inp={"RingIdx": "@trg1_h.idx"}); g.set("trg1_p", "RingC2", inp={"RingC2": "@trg1_h.point"}); g.chain("trg1", "trg1_i", "trg1_p")
    # the angle of `point` in (u, v), and of the same point turned by `deg` about `axis` (RotateAngleAxis, as Ring Drag Update turns an actor)
    g.custom("trg2", "Test Ring Angle", [param("point", S_VEC), param("u", S_VEC), param("v", S_VEC), param("axis", S_VEC), param("deg", "float")])
    g.n("trg2_a", "call_self", function="Ring Angle", inp={"point": "@trg2.point", "u": "@trg2.u", "v": "@trg2.v"}); g.set("trg2_s", "RingLast", inp={"RingLast": "@trg2_a.deg"})
    g.get("trg2_c", "RingC"); g.call("trg2_o", K_MATH, "Subtract_VectorVector", inp={"A": "@trg2.point", "B": "@trg2_c.RingC"})
    g.call("trg2_r", K_MATH, "RotateAngleAxis", inp={"InVect": "@trg2_o.ReturnValue", "AngleDeg": "@trg2.deg", "Axis": "@trg2.axis"}); g.call("trg2_n", K_MATH, "Add_VectorVector", inp={"A": "@trg2_c.RingC", "B": "@trg2_r.ReturnValue"})
    g.n("trg2_b", "call_self", function="Ring Angle", inp={"point": "@trg2_n.ReturnValue", "u": "@trg2.u", "v": "@trg2.v"}); g.set("trg2_t", "RingDelta", inp={"RingDelta": "@trg2_b.deg"})
    # ... and through a rotator (RotatorFromAxisAndAngle, as a limb's Apply Turn gets it): the vector turned by it
    g.call("trg2_q", K_MATH, "RotatorFromAxisAndAngle", inp={"Axis": "@trg2.axis", "Angle": "@trg2.deg"}); g.call("trg2_qv", K_MATH, "GreaterGreater_VectorRotator", inp={"A": "@trg2_o.ReturnValue", "B": "@trg2_q.ReturnValue"})
    g.call("trg2_qn", K_MATH, "Add_VectorVector", inp={"A": "@trg2_c.RingC", "B": "@trg2_qv.ReturnValue"}); g.n("trg2_qa", "call_self", function="Ring Angle", inp={"point": "@trg2_qn.ReturnValue", "u": "@trg2.u", "v": "@trg2.v"})
    g.set("trg2_qs", "RingR", inp={"RingR": "@trg2_qa.deg"}); g.chain("trg2", "trg2_s", "trg2_t", "trg2_qs")
