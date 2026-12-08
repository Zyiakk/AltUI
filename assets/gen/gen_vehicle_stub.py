"""Editor-test stand-in for a vehicle mod: BP_AltUITestVehicle implements BPI_AltUIVehicle plainly (Summon attaches the pilot and is
at once on board, Follow teleports to the place, Disembark sets the pilot down and parks, Dismiss destroys). Not in the pak: it lives
under /Game/Mod/AltUIMod_Test, the cook takes only Mod/AltUI. Functions of the interface without an output are events in the
implementing Blueprint (event graph), those with an output are functions."""
import os, sys, json; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *
import modui as mu, vehicles as vh

P = "/Game/Mod/%s/BP_AltUITestVehicle" % mu.TEST_MOD
E_ACTOR = "/Script/Engine.Actor"; K_MATH = "/Script/Engine.KismetMathLibrary"; E_CHAR = "/Script/Engine.Character"


def attach(g, id, pilot_pin):
    """Exec id: pilot onto this actor (snap), as a vehicle hangs its driver on its seat."""
    g.self_(id + "me")
    g.call(id, E_ACTOR, "K2_AttachToActor", inp={"self": pilot_pin, "ParentActor": "@%sme.self" % id, "SocketName": "None",
           "LocationRule": "SnapToTarget", "RotationRule": "KeepWorld", "ScaleRule": "KeepWorld", "bWeldSimulatedBodies": "false"})
    return id


def detach(g, id):
    """Exec ids: the pilot off this actor, 200 cm beside it (right)."""
    g.get(id + "p", "Pilot")
    g.call(id, E_ACTOR, "K2_DetachFromActor", inp={"self": "@%sp.Pilot" % id, "LocationRule": "KeepWorld", "RotationRule": "KeepWorld", "ScaleRule": "KeepWorld"})
    g.self_(id + "me"); g.call(id + "l", E_ACTOR, "K2_GetActorLocation", inp={"self": "@%sme.self" % id})
    g.call(id + "r", E_ACTOR, "GetActorRightVector", inp={"self": "@%sme.self" % id})
    g.call(id + "o", K_MATH, "Multiply_VectorFloat", inp={"A": "@%sr.ReturnValue" % id, "B": "200.0"})
    g.call(id + "t", K_MATH, "Add_VectorVector", inp={"A": "@%sl.ReturnValue" % id, "B": "@%so.ReturnValue" % id})
    g.call(id + "s", E_ACTOR, "K2_SetActorLocation", inp={"self": "@%sp.Pilot" % id, "NewLocation": "@%st.ReturnValue" % id, "bSweep": "false", "bTeleport": "true"})
    return [id, id + "s"]


def f_summon():
    """Accepts every pilot: attached at once, on board (State 1)."""
    g = G(); g.set("sp", "Pilot", inp={"Pilot": "@entry.Pilot"}); at = attach(g, "at", "@entry.Pilot")
    g.set("st", "State", inp={"State": str(vh.ST_FOLLOWING)}); g.n("ok", "return_new", inp={"Accepted": "true"})
    g.chain("entry", "sp", at, "st", "ok")
    return fn(vh.FN_SUMMON, graph=g)


def f_state():
    g = G(); g.get("gs", "State"); g.link("gs.State", "return.State"); g.chain("entry", "return")
    return fn(vh.FN_STATE, graph=g)


def events():
    g = G()
    # Follow: Target location + Offset turned by the Target's rotation
    g.event("fo", vh.BPI, vh.FN_FOLLOW)
    g.call("tl", E_ACTOR, "K2_GetActorLocation", inp={"self": "@fo.Target"}); g.call("tr", E_ACTOR, "K2_GetActorRotation", inp={"self": "@fo.Target"})
    g.call("ro", K_MATH, "GreaterGreater_VectorRotator", inp={"A": "@fo.Offset", "B": "@tr.ReturnValue"})
    g.call("to", K_MATH, "Add_VectorVector", inp={"A": "@tl.ReturnValue", "B": "@ro.ReturnValue"}); g.self_("fme")
    g.call("mv", E_ACTOR, "K2_SetActorLocation", inp={"self": "@fme.self", "NewLocation": "@to.ReturnValue", "bSweep": "false", "bTeleport": "true"})
    g.chain("fo", "mv")
    # Disembark: pilot beside, parked
    g.event("di", vh.BPI, vh.FN_DISEMBARK); d = detach(g, "dd"); g.set("dst", "State", inp={"State": str(vh.ST_PARKED)}); g.chain("di", *d, "dst")
    # Board: pilot onto the seat again
    g.event("bo", vh.BPI, vh.FN_BOARD); g.get("bgp", "Pilot"); at = attach(g, "ba", "@bgp.Pilot"); g.set("bst", "State", inp={"State": str(vh.ST_FOLLOWING)})
    g.chain("bo", at, "bst")
    # Dismiss: pilot down, vehicle gone
    g.event("dm", vh.BPI, vh.FN_DISMISS); d = detach(g, "mq"); g.self_("dme"); g.call("dmx", E_ACTOR, "K2_DestroyActor", inp={"self": "@dme.self"})
    g.chain("dm", *d, "dmx")
    return g


assets = [blueprint(P, E_ACTOR, interfaces=[vh.BPI], variables=[var("Pilot", "object:" + E_CHAR), var("State", "int")],
                    functions=[f_summon(), f_state()], event_graph=events())]
json.dump({"assets": assets}, open(os.path.join(os.path.dirname(__file__), "..", "36_vehicle_stub.json"), "w"), indent=1)
