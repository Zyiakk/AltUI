"""Jodi's Flight, manager side (Task 3): BP_AltUIFlight spawned in the manager's BeginPlay (Manager set before Apply Flight), Apply Flight
(IsValid -> Load Values -> Wake), the Fly... manager variables with their defaults (double tap off),
and Open Panel saving the driver's Upright Rot. Read from assets/50_manager_ui.json / 30_manager.json; Apply Flight and Open Panel's turn
are run in flight_bp_eval against the driver's own graphs."""
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)

import flight_funcs  # noqa: E402,F401  (his model defaults, before the model import)
import flight_bp_eval as bp_eval  # noqa: E402
import flight_fakes as fakes  # noqa: E402
import gen_flight  # noqa: E402
import flight_ui  # noqa: E402
from test_play_zoom import load, walk, exec_has  # noqa: E402

FLIGHT = gen_flight.FLIGHT


def mgr_fns(name="50_manager_ui.json"):
    return {o["name"]: o for o in walk(load(name)) if isinstance(o.get("graph"), dict) and "name" in o}


def nodes(graph): return {n["id"]: n for n in graph["nodes"]}


class FlightStub:
    """The manager's Flight in the manager-side run: Load Values / Wake run the driver's own graphs."""
    classes = (FLIGHT,)

    def __init__(self, r): self.r = r


setattr(FlightStub, "Load Values", lambda self, a: self.r.function("Load Values"))
setattr(FlightStub, "Wake", lambda self, a: self.r.function("Wake"))


class FlightManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ui = mgr_fns(); cls.events = None
        for o in walk(load("50_manager_ui.json")):
            if isinstance(o.get("event_graph"), dict) and str(o.get("path", "")).endswith("/BP_AltUIManager"): cls.events = o["event_graph"]
        assert cls.events is not None

    def test_begin_play_spawns_the_driver_and_sets_its_manager_first(self):
        g = self.events; n = nodes(g)
        self.assertEqual(n["sfl"]["kind"], "spawn"); self.assertEqual(n["sfl"]["class"], FLIGHT)
        self.assertEqual((n["ssfl"]["kind"], n["ssfl"]["var"]), ("set", "Flight"))
        self.assertEqual((n["smfl"]["kind"], n["smfl"]["var"], n["smfl"]["class"]), ("set", "Manager", FLIGHT))
        self.assertEqual((n["afl"]["kind"], n["afl"]["function"]), ("call_self", "Apply Flight"))
        self.assertEqual((n["sffd"]["kind"], n["sffd"]["var"], n["sffd"]["class"]), ("set", "FootDriver", FLIGHT))
        self.assertEqual(n["sffd"]["in"]["FootDriver"], "@sfk.ReturnValue")
        self.assertTrue(exec_has(g, "sfl", "ssfl", "smfl", "sffd", "afl"))
        self.assertTrue(exec_has(g, "sfk", "ssfk", "smfk", "afk", "sla", "ssla", "smla", "ala", "sfl"), "the Foot IK actor exists before the driver gets it")
        self.assertTrue(exec_has(g, "ala", "sfl"), "after the look-at spawn")

    def test_apply_flight_loads_values_then_wakes(self):
        f = self.ui["Apply Flight"]; n = nodes(f["graph"])
        self.assertEqual(n["lv"]["function"], "Load Values"); self.assertEqual(n["wk"]["function"], "Wake")
        self.assertEqual(n["lv"]["class"], FLIGHT)
        self.assertTrue(exec_has(f["graph"], "bf", "lv", "wk"))
        self.assertTrue(any(x.get("function") == "IsValid" for x in n.values()))

    def test_apply_flight_runs_the_drivers_graphs(self):
        w = fakes.World(); w.altui.FlyLean = 90.0; w.altui.FlyDoubleTap = False
        r = bp_eval.Run(gen_flight.driver(), w, {"Manager": w.altui}); r.v["LeanAll"] = 150.0; r.v["DoubleTap"] = True
        mgr = type("Mgr", (), {"classes": ("/Game/Mod/AltUI/BP_AltUIManager",), "Flight": FlightStub(r)})()
        run = bp_eval.Run({"variables": [], "functions": [self.ui["Apply Flight"]], "event_graph": {"nodes": [], "links": []}}, w, {"Flight": mgr.Flight})
        run.function("Apply Flight")
        self.assertEqual(r.v["LeanAll"], 90.0); self.assertIs(r.v["DoubleTap"], False)

    def test_open_panel_saves_the_upright_turn(self):
        g = self.ui["Open Panel"]["graph"]; n = nodes(g)
        self.assertEqual((n["ur"]["function"], n["ur"]["class"]), ("Upright Rot", FLIGHT))
        self.assertEqual(n["bfl0"]["kind"], "branch")
        self.assertTrue(exec_has(g, "rlm0", "bfl0", "smr1", "sjd"), "Flight valid: the saved turn is Upright Rot of the mesh's rotation")
        self.assertTrue(exec_has(g, "bfl0:else", "smr", "sjd") or any(ch[:1] == ["bfl0:else"] and ch[1:3] == ["smr", "sjd"] for ch in g["exec"]),
                        "no driver: the mesh's own rotation as before")
        self.assertEqual(n["smr"]["var"], "JodiMeshRot"); self.assertEqual(n["smr1"]["var"], "JodiMeshRot")

    def test_manager_variables_and_signature(self):
        mgr = next(o for o in walk(load("30_manager.json")) if str(o.get("path", "")).endswith("/BP_AltUIManager") and o.get("variables"))
        vs = {v["name"]: v for v in mgr["variables"]}
        for v in flight_ui.MGR_VARS: self.assertEqual(vs[v["name"]], v)
        self.assertNotIn("default", vs["FlyDoubleTap"]); self.assertEqual(vs["FlyLean"]["default"], "150.0")
        self.assertIn("Apply Flight", [f["name"] for f in mgr["functions"]])
        ui = next(o for o in walk(load("50_manager_ui.json")) if str(o.get("path", "")).endswith("/BP_AltUIManager") and o.get("variables"))
        self.assertEqual({v["name"]: v for v in ui["variables"]}["Flight"]["type"], "object:" + FLIGHT)

    def test_in_the_save_game(self):
        sg = [o for o in walk(load("30_manager.json")) if str(o.get("path", "")).endswith("/SG_AltUI") and o.get("variables")]
        self.assertTrue(sg)
        names = {v["name"]: v for o in sg for v in o["variables"]}
        for v in flight_ui.SG_VARS: self.assertEqual(names[v["name"]], v)


if __name__ == "__main__":
    unittest.main()


class FlightCompileOrder(unittest.TestCase):
    """BPGen compiles 30_manager -> 45_footik -> 46_lookat -> 47_flight -> 50_manager_ui. Every manager variable or function the driver
    uses must already be declared in 30_manager.json; one declared only in 50_manager_ui's augment fails BPGen with "pin ... not found"
    (build 2026-12-13: Manager.FootIK)."""

    def test_every_manager_name_the_driver_uses_is_declared_before_it(self):
        mgr = gen_flight.C.MGR
        used = set()
        for o in walk(load("47_flight.json")):
            if not isinstance(o, dict) or o.get("class") != mgr: continue
            if o.get("kind") in ("get", "set") and o.get("var"): used.add(("var", o["var"]))
            if o.get("kind") == "call" and o.get("function"): used.add(("fn", o["function"]))
        self.assertTrue(used, "the driver reads the manager")
        bp = next(o for o in walk(load("30_manager.json")) if isinstance(o, dict) and str(o.get("path", "")).endswith("/BP_AltUIManager")
                  and "variables" in o)
        have = {("var", v["name"]) for v in bp["variables"]} | {("fn", f["name"]) for f in bp.get("functions", [])}
        self.assertEqual(sorted(used - have), [])
