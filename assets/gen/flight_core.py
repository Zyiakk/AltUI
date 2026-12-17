# From BenenG47's Jodi's Flight v0.08; spec internal design notes
"""Jodi's Flight - the compiled behaviour: flight_model (Fly_spring / rest / reset / step) + flight_extbp (Fly_rmat / mmul / rot_of /
ext_vals) through ONE py2bp compiler (one set of S_ / In_ / L_ variables). FLIGHT_RULES R1: never hand-port the maths."""
import py2bp
import flight_model as M
import flight_extbp as XB


def compile_model():
    """-> (functions, declared variables). Page values (P["Key"]) are declared as plain floats / bools here; flight_bp gives them their
    defaults."""
    c = py2bp.Py2BP({}, bool_vars=M.BOOLS, prefix="Fly_")
    fns = [c.compile(f) for f in M.COMPILED + XB.COMPILED]
    vs = c.declared()
    for v in vs:          # round 2: the contact tables are the variable's default (no 1000-step fill function at BeginPlay)
        if v["name"] == "S_k3": v["default"] = "(" + ",".join("%.6f" % x for x in M.K3_TABLE) + ")"
    return fns, vs
