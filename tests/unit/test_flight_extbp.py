"""Plan Task 5: the Ext conversion in restricted style (flight_extbp, compiled to Blueprint as Fly_ext_vals) = flight_ext.ext_rotators,
in Python and in the compiled Blueprint (bp_eval). s.ext[3 i + 0 / 1 / 2] = pitch / yaw / roll of flight_ext.BONES[i]."""
import random
from flight_funcs import pytest
import flight_model as M
import flight_ext as FE
import flight_extbp as XB


def _random_out(rng):
    o = {k: [rng.uniform(-60, 60) for _ in range(4)] for k in ("uf", "us", "lf", "ls")}
    o["toe"] = [rng.uniform(-30, 30) for _ in range(2)]
    for k in ("sp_pitch", "sp_roll", "head_pitch", "head_roll"): o[k] = rng.uniform(-30, 30)
    return o


def _state_from(o):
    s = M.new_state()
    for k in ("uf", "us", "lf", "ls"): setattr(s, "o_" + k, M.FArr(o[k]))
    s.toe = M.FArr(o["toe"])
    for k in ("sp_pitch", "sp_roll", "head_pitch", "head_roll"): setattr(s, k, o[k])
    return s


def _close(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d) < 1e-6


def test_extbp_matches_flight_ext():
    rng = random.Random(7)
    for _ in range(200):
        o = _random_out(rng); s = _state_from(o)
        XB.ext_vals(s)
        ref = FE.ext_rotators(o)
        for i, b in enumerate(FE.BONES):
            for j in range(3):
                assert _close(s.ext[3 * i + j], ref[b][j]), (b, j, s.ext[3 * i + j], ref[b][j])


def test_compiled_ext_matches_python():
    import flight_bp_eval as bp_eval, flight_core
    fns, vs = flight_core.compile_model()
    bp = {"variables": vs, "functions": fns, "event_graph": {"nodes": [], "links": [], "exec": []}}
    rng = random.Random(3)
    for _ in range(20):
        o = _random_out(rng); s = _state_from(o); XB.ext_vals(s)
        r = bp_eval.Run(bp, NoWorld(), values=dict(M.DEFAULTS))
        for k in ("uf", "us", "lf", "ls"): r.v["S_o_" + k] = list(o[k])
        r.v["S_toe"] = list(o["toe"])
        for k in ("sp_pitch", "sp_roll", "head_pitch", "head_roll"): r.v["S_" + k] = o[k]
        r.function("Fly_ext_vals")
        assert len(r.v["S_ext"]) == 57
        for i in range(57): assert abs(r.v["S_ext"][i] - s.ext[i]) < 1e-4, i


class NoWorld:       # (his test_compile.NoWorld: the compiled functions touch no engine library here)
    def lib(self, fn, a, run):
        import flight_bp_eval as bp_eval
        return bp_eval.NOT_HANDLED


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
