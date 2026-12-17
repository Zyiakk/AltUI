"""Gaze angles per body at runtime (plan 2026-12-12-lookatcam Task 9): the manager's Apply Body Gaze reads the four measured angles of
the body's Body_Scale row into BodyGaze*Deg (0 = a row from before 2026-12-12, or no table -> the game body's lookat.GAZE_DEFAULT_DEG);
a ragdoll copy of Jodi gets them when it is made (Spawn Ragdoll Copy) and its Gaze From Target divides by them per direction; any other
figure keeps the game body's. The look-at driver's side: test_lookat_gen.test_k17_* (the fake manager's BodyGaze*Deg).
The graphs run in lookat_bp_eval (the generated JSON)."""
import json
import os
import sys
import unittest

H = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(H, "..", "..", "scripts"), os.path.join(H, "..", "..", "assets", "gen"), H):
    if _p not in sys.path: sys.path.insert(0, _p)

import lookat_bp_eval as bp_eval  # noqa: E402
import bodyscale_groups as bg  # noqa: E402
import lookat  # noqa: E402
import rag_detail  # noqa: E402

ASSETS = os.path.join(H, "..", "..", "assets")
MGR = "/Game/Mod/AltUI/BP_AltUIManager"
RAGDOLL = "/Game/Mod/AltUI/BP_AltUIRagdoll"
BODY = ["Body" + k for k in bg.GAZE_MEMBERS]                    # BodyGazeLeftDeg, -Right, -Up, -Down
DEFAULT = dict(zip(BODY, lookat.GAZE_DEFAULT_DEG))


def asset(json_name, path):
    with open(os.path.join(ASSETS, json_name), encoding="utf-8") as f:
        return next(a for a in json.load(f)["assets"] if a.get("path") == path)


def function(bp, name):
    return next(f for f in bp["functions"] if f["name"] == name)


def chains(fn):
    return [[x.split(":")[0] if i else x for i, x in enumerate(ch)] for ch in fn["graph"]["exec"]]


def follows(fn, a, b):
    """Some exec chain of `fn` has `b` right behind `a` (a may carry its exec pin, e.g. ct:CastFailed)."""
    for ch in fn["graph"]["exec"]:
        for x, y in zip(ch, ch[1:]):
            if x == a and y.split(":")[0] == b: return True
    return False


class Defaults(unittest.TestCase):
    def test_game_body_default(self):
        self.assertEqual(lookat.GAZE_DEFAULT_DEG, (25.0, 25.0, 25.0, 24.8))
        self.assertEqual(bg.GAZE_MEMBERS, ["GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg"])

    def test_manager_variables_start_at_the_game_body(self):
        """Declared in 30_manager (BP_AltUILookAt in 46_lookat compiles before 50_manager_ui reads them), > 0 before any Apply Body."""
        vs = {v["name"]: v for v in asset("30_manager.json", MGR)["variables"]}
        for n in BODY:
            self.assertEqual(vs[n]["type"], "float", n); self.assertEqual(float(vs[n]["default"]), DEFAULT[n], n)

    def test_ragdoll_variables_start_at_the_game_body(self):
        vs = {v["name"]: v for v in asset("28_ragdoll.json", RAGDOLL)["variables"]}
        for n in BODY:
            self.assertEqual(vs[n]["type"], "float", n); self.assertEqual(float(vs[n]["default"]), DEFAULT[n], n)

    def test_no_fixed_degrees_left(self):
        self.assertFalse(hasattr(rag_detail, "GAZE_SIDE_DEG")); self.assertFalse(hasattr(rag_detail, "GAZE_UP_DEG"))


class ApplyBodyGaze(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bp = asset("50_manager_ui.json", MGR)
        cls.fn = function(cls.bp, "Apply Body Gaze")

    def run_with(self, row):
        r = bp_eval.Run({"variables": [], "functions": [self.fn]}, world=object(),
                        values=dict({"BodyDefaults": row}, **{n: -1.0 for n in BODY}))
        r.function("Apply Body Gaze")
        return [r.v[n] for n in BODY]

    def test_old_row_without_angles_gets_the_game_body(self):
        self.assertEqual(self.run_with({k: 0.0 for k in bg.GAZE_MEMBERS}), list(lookat.GAZE_DEFAULT_DEG))

    def test_measured_angles_exactly(self):
        self.assertEqual(self.run_with(dict(zip(bg.GAZE_MEMBERS, (35.15, 36.45, 26.5, 23.0)))), [35.15, 36.45, 26.5, 23.0])

    def test_each_missing_angle_on_its_own(self):
        self.assertEqual(self.run_with(dict(zip(bg.GAZE_MEMBERS, (30.0, 0.0, 22.0, 0.0)))), [30.0, 25.0, 22.0, 24.8])

    def test_no_table_reads_zero(self):
        """Without Body_Scale (standard body, no table) BodyDefaults is Apply Body's own Make S_BodyScale (m1): it sets only the
        groups, the gaze members stay 0 -> the game body's (test_old_row_without_angles_gets_the_game_body)."""
        ab = function(self.bp, "Apply Body"); m1 = next(n for n in ab["graph"]["nodes"] if n["id"] == "m1")
        set_pins = set(m1.get("in", {})) | {d.split(".", 1)[1] for d, _ in ab["graph"].get("links", []) if d.startswith("m1.")}
        self.assertFalse(set(bg.GAZE_MEMBERS) & set_pins)

    def test_apply_body_runs_it_on_every_path(self):
        """After BodyDefaults is final - the row (sdf), no table (ct:CastFailed), no Default row (row:Row Not Found) - before the scales."""
        ab = function(self.bp, "Apply Body")
        abg = next(n for n in ab["graph"]["nodes"] if n["id"] == "abg")
        self.assertEqual((abg["kind"], abg["function"]), ("call_self", "Apply Body Gaze"))
        self.assertTrue(follows(ab, "sdf", "abg")); self.assertTrue(follows(ab, "abg", "abs"))
        self.assertTrue(follows(ab, "ct:CastFailed", "abg")); self.assertTrue(follows(ab, "row:Row Not Found", "abg"))
        self.assertFalse(follows(ab, "ct:CastFailed", "abs")); self.assertFalse(follows(ab, "row:Row Not Found", "abs"))


class RagdollGaze(unittest.TestCase):
    """Gaze From Target (head bone space: +Y forward, +X up, +Z her right) with an identity head at the origin."""
    @classmethod
    def setUpClass(cls):
        cls.bp = asset("28_ragdoll.json", RAGDOLL)

    def gaze(self, target, **angles):
        vals = dict(DEFAULT); vals.update(angles)
        r = bp_eval.Run({"variables": [], "functions": [function(self.bp, "Gaze From Target")]}, world=object(), values=vals)
        head = {"Translation": (0.0, 0.0, 0.0), "Rotation": (0.0, 0.0, 0.0), "Scale3D": (1.0, 1.0, 1.0)}
        out = r.function("Gaze From Target", head=head, eyes=(0.0, 0.0, 0.0), target=target)
        return round(out["side"], 4), round(out["up"], 4)

    def test_game_body(self):
        self.assertEqual(self.gaze((0.0, 100.0, 0.0)), (0.0, 0.0))
        self.assertEqual(self.gaze((0.0, 100.0, -17.6327)), (-0.4, 0.0))     # 10 deg to her left / 25
        self.assertEqual(self.gaze((0.0, 100.0, 17.6327)), (0.4, 0.0))
        self.assertEqual(self.gaze((17.6327, 100.0, 0.0)), (0.0, 0.4))       # 10 deg up / 25 (was / 20)
        self.assertEqual(self.gaze((-17.6327, 100.0, 0.0)), (0.0, round(-10.0 / 24.8, 4)))

    def test_each_direction_by_its_own_angle(self):
        a = dict(BodyGazeLeftDeg=40.0, BodyGazeRightDeg=20.0, BodyGazeUpDeg=50.0, BodyGazeDownDeg=12.5)
        self.assertEqual(self.gaze((0.0, 100.0, -17.6327), **a), (-0.25, 0.0))
        self.assertEqual(self.gaze((0.0, 100.0, 17.6327), **a), (0.5, 0.0))
        self.assertEqual(self.gaze((17.6327, 100.0, 0.0), **a), (0.0, 0.2))
        self.assertEqual(self.gaze((-17.6327, 100.0, 0.0), **a), (0.0, -0.8))
        self.assertEqual(self.gaze((-100.0, 100.0, 100.0), **a), (1.0, -1.0))   # capped

    def test_a_copy_of_jodi_gets_her_bodys_angles(self):
        """Spawn Ragdoll Copy: the manager's BodyGaze*Deg onto the new figure, once Copy From is done (the ragdoll cannot reach the manager)."""
        sp = function(asset("50_manager_ui.json", MGR), "Spawn Ragdoll Copy"); nodes = {n["id"]: n for n in sp["graph"]["nodes"]}
        links = {d: s for d, s in sp["graph"].get("links", [])}
        main = next(ch for ch in sp["graph"]["exec"] if ch[0] == "entry")
        sets = [i for i in main if nodes.get(i, {}).get("kind") == "set" and nodes[i].get("var") in BODY]
        self.assertEqual(sorted(nodes[i]["var"] for i in sets), sorted(BODY))
        self.assertEqual(main[main.index("omu") + 1:main.index("omu") + 5], sets)   # behind Copy From and its make-up / mutation (test_fol_tab)
        for i in sets:
            n = nodes[i]; v = n["var"]; self.assertEqual(n["class"], RAGDOLL)
            src = n["in"].get(v) or "@" + links[i + "." + v]
            g = nodes[src[1:].split(".")[0]]; self.assertEqual((g["kind"], g["var"], g.get("class")), ("get", v, None))
            self.assertEqual(n["in"].get("self") or "@" + links[i + ".self"], "@sp.ReturnValue")


if __name__ == "__main__": unittest.main()
