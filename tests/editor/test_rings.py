"""Rotation rings (spec 2026-11-23-dreh-ringe-design): the pure math on the real blueprint - which ring a ray hits, that a ring seen
edge-on is passed over, and that a turn by +x about a ring's axis moves a point's angle (in the basis of the two other axes, in
cyclic order) by +x: through RotateAngleAxis (figure / object) and through a rotator from axis and angle (a limb's Apply Turn)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal
from edtest_lib import *
M = "/Game/Mod/AltUI"
V = unreal.Vector


def hit(mgr, origin, direction):
    mgr.call_method("Test Ring Hit", args=(origin, direction)); return mgr.get_editor_property("RingIdx")


def angles(mgr, point, u, v, axis, deg):
    """(angle before, after RotateAngleAxis, after the rotator)."""
    mgr.call_method("Test Ring Angle", args=(point, u, v, axis, deg))
    return tuple(round(mgr.get_editor_property(k), 2) for k in ("RingLast", "RingDelta", "RingR"))


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    mgr.call_method("Test Ring Frame", args=(V(0, 0, 0), X, Y, Z, 20.0))
    expect("from above onto the Z ring", hit(mgr, V(20, 0, 100), V(0, 0, -1)), 2)
    expect("from the front onto the X ring", hit(mgr, V(100, 0, 20), V(-1, 0, 0)), 0)
    expect("from the side onto the Y ring", hit(mgr, V(0, 100, 20), V(0, -1, 0)), 1)
    expect("inside the ring: nothing", hit(mgr, V(5, 0, 100), V(0, 0, -1)), -1)   # RING_TOL 0.35 of r = 20: 13..27
    expect("just within the tolerance", hit(mgr, V(26, 0, 100), V(0, 0, -1)), 2)
    expect("outside the tolerance", hit(mgr, V(28, 0, 100), V(0, 0, -1)), -1)
    expect("inside, within the tolerance", hit(mgr, V(16, 0, 100), V(0, 0, -1)), 2)
    expect("behind the ray's start: nothing", hit(mgr, V(20, 0, 100), V(0, 0, 1)), -1)
    # a ray that meets two rings: the nearer one. From +X +Z diagonally down through (20, 0, 0)... the Z ring's line at x = 20 and, earlier, nothing else
    d = V(-0.70710678, 0, -0.70710678)
    expect("diagonal: the ring whose line it passes", hit(mgr, V(120, 0, 100), d), 2)
    # off centre, other radius
    mgr.call_method("Test Ring Frame", args=(V(100, 50, 0), X, Y, Z, 40.0))
    expect("moved frame", hit(mgr, V(140, 50, 300), V(0, 0, -1)), 2)
    # the sign: +30 degrees about Z moves a point on X by +30 in (X, Y); the same for the other two rings in cyclic order
    mgr.call_method("Test Ring Frame", args=(V(0, 0, 0), X, Y, Z, 20.0))
    expect("about Z in (X, Y)", angles(mgr, V(20, 0, 0), X, Y, Z, 30.0), (0.0, 30.0, 30.0))
    expect("about X in (Y, Z)", angles(mgr, V(0, 20, 0), Y, Z, X, 30.0), (0.0, 30.0, 30.0))
    expect("about Y in (Z, X)", angles(mgr, V(0, 0, 20), Z, X, Y, 30.0), (0.0, 30.0, 30.0))
    expect("a negative turn", angles(mgr, V(0, 20, 0), X, Y, Z, -45.0), (90.0, 45.0, 45.0))
    mgr.call_method("Test Ring Frame", args=(V(0, 0, 0), X, Y, Z, 20.0)); mgr.set_editor_property("RingIdx", 0)


run(main)
