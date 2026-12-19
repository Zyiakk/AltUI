"""A Key field of a mod page whose row has Min >= 1 also takes mouse buttons (2026-12-17, for DeadSk8 0.2.0).

While such a field waits, a press of LeftMouseButton, RightMouseButton, MiddleMouseButton, ThumbMouseButton or
ThumbMouseButton2 is the new key; the wheel never is; only Escape cancels. The click that started the wait does not count:
the wait is armed (KeyWaitArmed) only once that click's button has been released. Without Min everything stays as it was:
a click cancels the wait."""
import unittest, os, json

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
MGR = "/Game/Mod/AltUI/BP_AltUIManager"
BUTTONS = {"LeftMouseButton", "RightMouseButton", "MiddleMouseButton", "ThumbMouseButton", "ThumbMouseButton2"}


def asset(file, path):
    for a in json.load(open(os.path.join(ASSETS, file)))["assets"]:
        if a.get("path") == path: return a
    raise AssertionError(path + " not generated")


def fn(file, path, name):
    for f in asset(file, path).get("functions", []):
        if f["name"] == name: return f
    raise AssertionError("%s.%s not generated" % (path, name))


def mgr(name): return fn("50_manager_ui.json", MGR, name)["graph"]


def nodes(g): return {n["id"]: n for n in g["nodes"]}


def after(g, start):
    """Node ids reachable over exec links from the exec output `start` ("id" or "id:pin")."""
    adj = {}
    for chain in g["exec"]:
        for a, b in zip(chain, chain[1:]): adj.setdefault(a, set()).add(b.split(":")[0])
    seen, stack = set(), list(adj.get(start, ()))
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x); stack += [y for k, v in adj.items() if k.split(":")[0] == x for y in v]
    return seen


def sets(g, var, value=None):
    return [n["id"] for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == var and (value is None or n["in"].get(var) == value)]


def calls(g, function): return [n["id"] for n in g["nodes"] if n.get("function") == function]


class KeyFieldMouse(unittest.TestCase):
    def test_manager_variables(self):
        v = {x["name"]: x["type"] for x in asset("30_manager.json", MGR)["variables"]}
        self.assertEqual(v.get("KeyWaitMouse"), "bool"); self.assertEqual(v.get("KeyWaitArmed"), "bool")

    def test_begin_reads_min_and_disarms(self):
        g = mgr("Begin Key Capture"); n = nodes(g)
        self.assertTrue(sets(g, "KeyWaitArmed", "false"), "the starting click must not count: not armed yet")
        ge = [i for i in calls(g, "GreaterEqual_FloatFloat") if n[i]["in"].get("B") in ("1", "1.0")]
        self.assertEqual(len(ge), 1, "Min >= 1 of the field decides")
        self.assertIn("Min", json.dumps(g))
        wm = sets(g, "KeyWaitMouse"); self.assertEqual(len(wm), 1)
        self.assertEqual(n[wm[0]]["in"]["KeyWaitMouse"], "@%s.ReturnValue" % ge[0])
        reach = after(g, "entry"); self.assertTrue(set(wm) <= reach and set(sets(g, "KeyWaitArmed")) <= reach)

    def test_armed_on_the_release_of_the_starting_click(self):
        g = mgr("Arm Key Wait"); self.assertTrue(sets(g, "KeyWaitArmed", "true"))
        mu = fn("40_widgets.json", "/Game/Mod/AltUI/W_ModField", "OnMouseButtonUp")["graph"]
        begin = calls(mu, "Begin Key Capture"); arm = calls(mu, "Arm Key Wait")
        self.assertEqual(len(begin), 1); self.assertEqual(len(arm), 1)
        self.assertIn(arm[0], after(mu, begin[0]), "armed after the wait began, in the release of the starting click")

    def test_end_of_wait_clears_mouse_mode(self):
        for name in ("Key Captured", "Cancel Key Capture"):
            self.assertTrue(sets(mgr(name), "KeyWaitMouse", "false"), name)

    def test_key_wait_mouse(self):
        f = fn("50_manager_ui.json", MGR, "Key Wait Mouse"); g = f["graph"]; n = nodes(g)
        self.assertEqual([(p["name"], p["type"]) for p in f["inputs"]], [("button", "struct:/Script/InputCore.Key")])
        self.assertEqual([(p["name"], p["type"]) for p in f["outputs"]], [("taken", "bool")])
        js = json.dumps(g)
        for v in ("KeyWaitMouse", "KeyWaitArmed", "KeyCapture", "QuickCapture", "BindCapture"): self.assertIn('"%s"' % v, js, v)
        keys = {n[i]["in"].get("B") for i in calls(g, "EqualEqual_KeyKey")}
        self.assertEqual(keys, BUTTONS, "exactly the five buttons")
        self.assertNotIn("MouseScroll", js, "the wheel is never a key")
        kc = calls(g, "Key Captured"); self.assertEqual(len(kc), 1)
        self.assertEqual(n[kc[0]]["in"].get("pressed"), "@entry.button")
        # without mouse mode: not taken (the panel cancels as before); with it: always taken (only Esc cancels)
        rets = [x for x in g["nodes"] if x.get("kind") in ("return", "return_new")]
        self.assertEqual({x.get("in", {}).get("taken") for x in rets}, {"true", "false"})

    def test_panel_preview_click(self):
        g = fn("40_widgets.json", "/Game/Mod/AltUI/W_AltUI", "OnPreviewMouseButtonDown")["graph"]; n = nodes(g)
        kw = calls(g, "Key Wait Mouse"); self.assertEqual(len(kw), 1)
        self.assertIn("PointerEvent_GetEffectingButton", json.dumps(g))
        br = [i for i in n if n[i].get("kind") == "branch" and n[i]["in"].get("Condition") == "@%s.taken" % kw[0]]; self.assertEqual(len(br), 1)
        cn = calls(g, "Cancel Key Capture"); self.assertEqual(len(cn), 1)
        self.assertIn(cn[0], after(g, br[0] + ":else"), "cancel only when the field takes no mouse")
        self.assertNotIn(cn[0], after(g, br[0]), "a taken click does not cancel")

    def test_panel_double_click(self):
        # a quick second click arrives as a double click, not as a press: the panel takes it as well
        g = fn("40_widgets.json", "/Game/Mod/AltUI/W_AltUI", "OnMouseButtonDoubleClick")["graph"]
        self.assertTrue(calls(g, "Key Wait Mouse")); self.assertTrue(calls(g, "Capturing Key"))

    def test_escape_still_cancels(self):
        g = fn("40_widgets.json", "/Game/Mod/AltUI/W_AltUI", "OnPreviewKeyDown")["graph"]; n = nodes(g)
        esc = [i for i in calls(g, "EqualEqual_KeyKey") if n[i]["in"].get("B") == "Escape"]
        br = [i for i in n if n[i].get("kind") == "branch" and n[i]["in"].get("Condition") in ["@%s.ReturnValue" % e for e in esc]]
        self.assertTrue(any(c in after(g, b) for b in br for c in calls(g, "Cancel Key Capture")))


if __name__ == "__main__":
    unittest.main()
