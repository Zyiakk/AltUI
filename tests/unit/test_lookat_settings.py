"""Look-at, manager side (plan Task 6, spec internal design notes "Speichern"): GazeOn and GazeValues saved
with AltUI's settings, BPI_AltUIMod on the driver BP_AltUILookAt (Get AltUI Value / On AltUI Changed / Get AltUI Greyed), one "AltUI
cameras" switch (AltCams) for BenenG47's Panel / FreeCam / RagCam, the driver spawned in the manager's BeginPlay and woken by Apply Gaze.

The driver runs in lookat_bp_eval against lookat_fakes (as test_lookat_gen); the manager's Apply Gaze is taken from 50_manager_ui.json and
run by the same interpreter against a stand-in for the driver that runs the driver's own Load Values / Wake."""
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)

import lookat_bp_eval as bp_eval  # noqa: E402
import lookat_fakes as fakes  # noqa: E402
from lookat_fakes import advance  # noqa: E402
import gen_lookat as GL  # noqa: E402
import gen_manager  # noqa: E402
import lookat  # noqa: E402
import lookat_model as LM  # noqa: E402
import modui as mu  # noqa: E402
from test_play_zoom import load, walk  # noqa: E402

BP = GL.driver()


def mgr_json(name):
    return next(o for o in walk(load(name)) if str(o.get("path", "")).endswith("/BP_AltUIManager") and o.get("variables"))


def mgr_fns(name="50_manager_ui.json"):
    return {o["name"]: o for o in walk(load(name)) if isinstance(o.get("graph"), dict) and "name" in o}


def targets(k): return lookat.MERGED.get(k, (k,))


class DriverStub:
    """The manager's LookAt in the manager-side run: Load Values / Wake run the driver's own graphs."""
    classes = (GL.LOOKAT,)

    def __init__(self, r): self.r = r


setattr(DriverStub, "Load Values", lambda self, a: self.r.function("Load Values"))
setattr(DriverStub, "Wake", lambda self, a: self.r.function("Wake"))


def apply_gaze_run(r):
    """The manager's Apply Gaze (from 50_manager_ui.json) with LookAt = the driver run r."""
    f = mgr_fns()["Apply Gaze"]
    bp = {"variables": [], "functions": [f], "event_graph": {"nodes": [], "links": [], "exec": []}}
    return bp_eval.Run(bp, r.world, {"LookAt": DriverStub(r)})


class Mgr(fakes.Mgr):
    """The fake manager plus the two functions the driver calls: Apply Gaze (as the real one: the driver's Load Values + Wake) and
    Save Settings (counted)."""
    def __init__(self):
        super().__init__(); self.log = []; self.driver = None


setattr(Mgr, "Apply Gaze", lambda self, a: (self.log.append("Apply Gaze"), apply_gaze_run(self.driver).function("Apply Gaze")))
setattr(Mgr, "Save Settings Soon", lambda self, a: self.log.append("Save Settings Soon"))


def new(gaze_on=False, values=None, **vals):
    w = fakes.World(); w.mgr = Mgr(); w.mgr.GazeOn = gaze_on; w.mgr.GazeValues = dict(values or {})
    r = fakes.start(BP, w, vals); w.mgr.driver = r
    return r, w


def changed(r, key, value): r.event("oc", Key=key, Value=float(value))


class Constants(unittest.TestCase):
    def test_tilt_default_is_bens_note(self):
        self.assertEqual(lookat.DEFAULTS["TiltDeg"], 15)
        self.assertEqual(LM.DEFAULTS["TiltDeg"], 15.5)            # his model stays as it is

    def test_value_keys(self):
        k = lookat.VALUE_KEYS
        for gone in ("On", "Debug", "GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg", "Panel", "FreeCam", "RagCam",
                     "HeadFromPanel", "HeadFromFreeCam", "HeadFromRagCam"):
            self.assertNotIn(gone, k)
        for there in ("AltCams", "HeadFromAltCams", "RealTime", "Cone", "Play", "Scoot", "ArmFollow", "TiltDeg"):
            self.assertIn(there, k)
        self.assertEqual(len(k), len(set(k)))
        self.assertEqual(list(lookat.DEFAULTS), k)

    def test_defaults(self):
        d = lookat.DEFAULTS
        self.assertIs(d["AltCams"], True); self.assertEqual(d["HeadFromAltCams"], 0); self.assertIs(d["RealTime"], False)
        for k in lookat.VALUE_KEYS:
            if k not in lookat.MERGED and k not in ("RealTime", "TiltDeg"): self.assertEqual(d[k], LM.DEFAULTS[k], k)

    def test_merged(self):
        self.assertEqual(lookat.MERGED, {"AltCams": ("Panel", "FreeCam", "RagCam"),
                                         "HeadFromAltCams": ("HeadFromPanel", "HeadFromFreeCam", "HeadFromRagCam")})


class Saved(unittest.TestCase):
    def test_settings_rows(self):
        self.assertIn(("GazeOn", "GazeOn", "copy", None), gen_manager.SETTINGS)
        self.assertIn(("GazeValues", "GazeValues", "copy", None), gen_manager.SETTINGS)

    def test_manager_and_save_game_variables(self):
        mgr = {v["name"]: v for v in mgr_json("30_manager.json")["variables"]}
        self.assertEqual(mgr["GazeOn"]["type"], "bool"); self.assertIn(mgr["GazeOn"].get("default", "false"), ("false", None, ""))
        self.assertEqual((mgr["GazeValues"]["type"], mgr["GazeValues"].get("container"), mgr["GazeValues"].get("value_type")), ("name", "map", "float"))
        sg = next(o for o in walk(load("30_manager.json")) if str(o.get("path", "")) == gen_manager.SG and o.get("variables"))
        sv = {v["name"]: v for v in sg["variables"]}
        self.assertIn(sv["GazeOn"].get("default", "false"), ("false", None, ""))
        self.assertEqual((sv["GazeValues"].get("container"), sv["GazeValues"].get("value_type")), ("map", "float"))

    def test_driver_gaze_on_default_off(self):
        v = {x["name"]: x for x in BP["variables"]}
        self.assertEqual(v["GazeOn"]["default"], "false")


class LoadValues(unittest.TestCase):
    def check(self, r, expect):
        for k in lookat.VALUE_KEYS:
            for t in targets(k):
                want = expect.get(k, lookat.DEFAULTS[k])
                if isinstance(lookat.DEFAULTS[k], bool): self.assertIs(r.v[t], bool(want), t)
                else: self.assertAlmostEqual(r.v[t], float(want), msg=t)

    def test_empty_map_gives_the_defaults(self):
        r, w = new(); r.function("Load Values"); self.check(r, {})
        self.assertEqual(r.v["TiltDeg"], 15.0)

    def test_one_value(self):
        r, w = new(values={"Cone": 90.0}); r.function("Load Values"); self.check(r, {"Cone": 90.0})

    def test_altcams_sets_all_three(self):
        r, w = new(values={"AltCams": 0.0, "HeadFromAltCams": 1.0}); r.function("Load Values")
        for t in ("Panel", "FreeCam", "RagCam"): self.assertIs(r.v[t], False, t)
        for t in ("HeadFromPanel", "HeadFromFreeCam", "HeadFromRagCam"): self.assertEqual(r.v[t], 1.0, t)
        self.check(r, {"AltCams": 0.0, "HeadFromAltCams": 1.0})

    def test_on_follows_gaze_on(self):
        r, w = new(gaze_on=True); r.function("Load Values"); self.assertIs(r.v["On"], True); self.assertIs(r.v["GazeOn"], True)
        w.mgr.GazeOn = False; r.function("Load Values"); self.assertIs(r.v["On"], False); self.assertIs(r.v["GazeOn"], False)

    def test_gaze_angles_untouched(self):
        """The angles are the body's (the manager's BodyGaze*Deg, plan Task 9): a GazeValues key of that name changes nothing."""
        r, w = new(values={"GazeLeftDeg": 1.0}); r.function("Load Values")
        self.assertNotIn("GazeLeftDeg", r.v); self.assertEqual(w.mgr.BodyGazeLeftDeg, LM.DEFAULTS["GazeLeftDeg"])


class Interface(unittest.TestCase):
    def test_implements_bpi_altuimod(self):
        self.assertIn(mu.INTERFACE, BP.get("interfaces", []))
        names = {f["name"] for f in BP["functions"]}
        self.assertTrue({mu.GET_VALUE, mu.GET_GREYED, "Load Values"} <= names)
        ev = [n for n in BP["event_graph"]["nodes"] if n.get("kind") == "event" and n.get("name") == mu.ON_CHANGED]
        self.assertEqual(len(ev), 1)

    def test_get_value(self):
        r, w = new()
        self.assertEqual(r.function(mu.GET_VALUE, Key="Cone")["Value"], 120.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="TiltDeg")["Value"], 15.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="Play")["Value"], 1.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="RealTime")["Value"], 0.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="AltCams")["Value"], 1.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="On")["Value"], 0.0)
        w.mgr.GazeValues["Cone"] = 90.0; w.mgr.GazeOn = True
        self.assertEqual(r.function(mu.GET_VALUE, Key="Cone")["Value"], 90.0)
        self.assertEqual(r.function(mu.GET_VALUE, Key="On")["Value"], 1.0)

    def test_get_value_without_manager(self):
        r, w = new(); r.v["Manager"] = None
        self.assertEqual(r.function(mu.GET_VALUE, Key="Cone")["Value"], 0.0)

    def test_changed_writes_the_manager(self):
        r, w = new(gaze_on=True)
        changed(r, "Cone", 90)
        self.assertEqual(w.mgr.GazeValues, {"Cone": 90.0})
        self.assertEqual(w.mgr.log, ["Apply Gaze", "Save Settings Soon"])
        self.assertEqual(r.v["Cone"], 90.0)                         # Apply Gaze -> Load Values
        self.assertTrue(r.me.tick_enabled)

    def test_changed_altcams(self):
        r, w = new(gaze_on=True); changed(r, "AltCams", 0)
        self.assertEqual(w.mgr.GazeValues, {"AltCams": 0.0})
        for t in ("Panel", "FreeCam", "RagCam"): self.assertIs(r.v[t], False, t)

    def test_changed_on(self):
        r, w = new(); changed(r, "On", 1)
        self.assertIs(w.mgr.GazeOn, True); self.assertEqual(w.mgr.GazeValues, {})
        self.assertEqual(w.mgr.log, ["Apply Gaze", "Save Settings Soon"]); self.assertIs(r.v["On"], True)
        changed(r, "On", 0); self.assertIs(w.mgr.GazeOn, False); self.assertIs(r.v["On"], False)

    def test_reset_button(self):
        r, w = new(gaze_on=True, values={"Cone": 90.0, "AltCams": 0.0}); r.function("Load Values")
        changed(r, "Reset", 1)
        self.assertEqual(w.mgr.GazeValues, {}); self.assertIs(w.mgr.GazeOn, True)
        self.assertEqual(r.v["Cone"], 120.0); self.assertIs(r.v["Panel"], True)
        self.assertEqual(w.mgr.log, ["Apply Gaze", "Save Settings Soon"])

    def test_greyed(self):
        r, w = new()
        for k in ("Cone", "On", "AltCams"): self.assertIs(r.function(mu.GET_GREYED, Key=k)["Greyed"], False, k)
        w.player.Mesh.pp = fakes.OtherABP()
        for k in ("Cone", "On", "AltCams"): self.assertIs(r.function(mu.GET_GREYED, Key=k)["Greyed"], True, k)
        w.player = None
        self.assertIs(r.function(mu.GET_GREYED, Key="Cone")["Greyed"], True)


class ManagerSide(unittest.TestCase):
    def test_apply_gaze_loads_and_wakes(self):
        r, w = new(gaze_on=True, values={"Cone": 90.0}); r.me.tick_enabled = False
        apply_gaze_run(r).function("Apply Gaze")
        self.assertEqual(r.v["Cone"], 90.0); self.assertIs(r.v["On"], True); self.assertTrue(r.me.tick_enabled)

    def test_apply_gaze_without_driver(self):
        f = mgr_fns()["Apply Gaze"]
        bp = {"variables": [], "functions": [f], "event_graph": {"nodes": [], "links": [], "exec": []}}
        run = bp_eval.Run(bp, fakes.World(), {"LookAt": None}); run.function("Apply Gaze")
        self.assertFalse([c for c in run.calls if c[0] in ("Load Values", "Wake", "accessed None")])

    def test_off_sleeps_and_writes_nothing(self):
        """BenenG47's test_off_sleeps_and_writes_nothing with GazeOn (the manager's) instead of On: after Apply Gaze the driver lets
        go and stops ticking."""
        r, w = new(gaze_on=False); w.cam_at(10, 0, 150)
        apply_gaze_run(r).function("Apply Gaze")
        advance(r, w, 1.0)
        self.assertFalse(r.me.tick_enabled)
        self.assertEqual(w.player.Mesh.morph_log, []); self.assertEqual(w.player.Mesh.pp.AHead, 0.0)

    def test_on_then_looks(self):
        r, w = new(gaze_on=True); w.cam_at(10, 0, 150)
        apply_gaze_run(r).function("Apply Gaze")
        advance(r, w, 3.0)
        self.assertTrue(r.me.tick_enabled); self.assertEqual(w.player.Mesh.pp.AHead, 1.0)

    def test_begin_play_spawns_after_foot_ik(self):
        g = next(o for o in walk(load("50_manager_ui.json")) if isinstance(o.get("nodes"), list) and any(n.get("id") == "afk" for n in o["nodes"]))
        nodes = {n["id"]: n for n in g["nodes"]}
        sp = [n for n in g["nodes"] if n.get("kind") == "spawn" and n.get("class") == GL.LOOKAT]
        self.assertEqual(len(sp), 1); sp = sp[0]
        self.assertEqual(sp["in"]["SpawnTransform"], nodes["sfk"]["in"]["SpawnTransform"])
        st = next(n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "LookAt" and not n.get("class"))
        self.assertEqual(st["in"]["LookAt"], "@%s.ReturnValue" % sp["id"])
        sm = next(n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "Manager" and n.get("class") == GL.LOOKAT)
        self.assertEqual(sm["in"]["self"], "@%s.ReturnValue" % sp["id"])
        self.assertEqual(nodes[sm["in"]["Manager"][1:].split(".")[0]]["kind"], "self")
        ag = next(n for n in g["nodes"] if n.get("function") == "Apply Gaze")
        ch = next(c for c in g["exec"] if "afk" in c)
        i = ch.index("afk")
        self.assertEqual(ch[i + 1:i + 5], [sp["id"], st["id"], sm["id"], ag["id"]])

    def test_manager_variable_and_stub(self):
        v = {x["name"]: x for x in next(o for o in walk(load("50_manager_ui.json")) if o.get("mode") == "augment" and str(o.get("path", "")).endswith("/BP_AltUIManager"))["variables"]}
        self.assertEqual(v["LookAt"]["type"], "object:" + GL.LOOKAT)
        sig = [f for f in mgr_json("30_manager.json").get("functions", []) if f.get("name") == "Apply Gaze"]
        self.assertEqual(len(sig), 1)


if __name__ == "__main__": unittest.main()
