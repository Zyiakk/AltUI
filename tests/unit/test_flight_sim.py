"""Plan Task 4: flight_sim.py runs the scripted paths through flight_model and writes the curves + per-frame Ext angles for the preview."""
import json, os
import flight_funcs  # sets up sys.path (assets/gen) before the sim imports
import flight_sim


def test_sim_writes_every_path(tmp_path):
    flight_sim.main(["all", "--out", str(tmp_path)])
    names = sorted(os.listdir(tmp_path))
    assert len([n for n in names if n.endswith(".png")]) == 8
    assert len([n for n in names if n.endswith(".json")]) == 24
    d = json.load(open(os.path.join(tmp_path, "dash_50.json")))
    assert d["fps"] == 30 and len(d["frames"]) == int(6 * 30)
    f = d["frames"][80]
    assert set(f) >= {"t", "x", "y", "z", "yaw", "out", "ext"} and len(f["ext"]) == 19


def test_floor_and_lift(tmp_path):
    flight_sim.main(["start", "rise_sink", "--out", str(tmp_path)])
    s = json.load(open(os.path.join(tmp_path, "start_50.json")))["frames"]
    assert s[0]["z"] == 0.0 and max(f["z"] for f in s) >= 3.5           # lifted off the floor when flying starts (soles 3.56 lower)
    r = json.load(open(os.path.join(tmp_path, "rise_sink_50.json")))["frames"]
    assert min(f["z"] for f in r) == 0.0                                 # AltUI's flight stops her at the floor
    assert min(f["out"]["lf"][2] for f in r if f["z"] == 0.0) < -10.0    # legs fold there - knees bend back, feet up behind her


def test_landing_toes_stay_out():
    """Preview 2026-12-11: sinking at 300 cm/s onto the floor (rise_sink), the toes went 1.3 cm into it - the legs' forward swing lowered
    the bent-back ankles. Every looseness, every frame on the floor: the toe point (2-D leg + toe, tests/test_flight_model) >= -0.5 cm."""
    import sys as _s; _s.path.insert(0, os.path.dirname(__file__))
    from test_flight_model import _sole_above_floor
    for L in flight_sim.LOOSE:
        for f in flight_sim.run("rise_sink", L)["frames"]:
            if f["z"] < 10.0:
                for k in (2, 3):
                    v = _sole_above_floor(f["out"], k, f["z"] - flight_sim.SOLE_DROP * f["out"]["hang"])
                    assert v >= -0.5, (L, f["t"], k, v)


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
