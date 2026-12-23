"""Followers run outside the play area (spec 2026-12-19-follower-rennen): the follower's AI controller and the manager's NavMesh growth."""
import json, os, unittest
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")


def asset(fname, suffix):
    return next(a for a in json.load(open(os.path.join(A, fname)))["assets"] if a["path"].endswith(suffix))


class FollowerAI(unittest.TestCase):
    def test_controller_class(self):
        fol = asset("29b_follower.json", "/BP_AltUIFollower")
        self.assertEqual(fol["defaults"]["AIControllerClass"], "/Game/Mod/AltUI/BP_AltUIFollowerAI.BP_AltUIFollowerAI_C")
        ai = asset("29b_follower.json", "/BP_AltUIFollowerAI")
        self.assertEqual(ai["parent"], "/Game/Project/Character/Npc/Female/Npc_Female_Controller")   # its own Decide Next State (bCanWalkOffLedges)

    def test_decide_next_state(self):
        ai = asset("29b_follower.json", "/BP_AltUIFollowerAI")
        f = next(f for f in ai["functions"] if f["name"] == "Decide Next State")
        self.assertTrue(f.get("override"))
        nodes = {n["id"]: n for n in f["graph"]["nodes"]}
        par = nodes["par"]; self.assertEqual((par["kind"], par["class"]), ("call_parent", "/Game/Project/Character/Npc/Female/Npc_Female_Controller"))
        ex = f["graph"]["exec"]
        self.assertIn(["entry", "bown", "jf", "of", "par", "bgo", "jt", "ot"], ex)   # own Jog back first, the game decides, then ours
        self.assertIn(["bown:else", "par"], ex)
        self.assertEqual(nodes["jt"]["in"]["Jog"], "true"); self.assertEqual(nodes["jf"]["in"]["Jog"], "false")
        self.assertEqual(nodes["far"]["in"]["B"], "600.0"); self.assertEqual(nodes["w2"]["in"]["B"], "2")
        self.assertEqual(nodes["tag"]["in"]["Tag"], "AltUIFolDirectOff")


class GrowNav(unittest.TestCase):
    def test_apply_fol_run(self):
        mgr = asset("50_manager_ui.json", "/BP_AltUIManager")
        g = next(f["graph"] for f in mgr["functions"] if f["name"] == "Apply Fol Run")
        calls = [n.get("function") for n in g["nodes"]]
        for fn in ("SetMobility", "SetActorScale3D", "K2_SetActorLocation", "OnNavigationBoundsUpdated", "GetAllActorsOfClass"):
            self.assertIn(fn, calls)
        nodes = {n["id"]: n for n in g["nodes"]}
        self.assertEqual(nodes["mob"]["in"]["NewMobility"], "Movable")
        self.assertIn(["fe:Completed", "bgo", "ssc", "slc", "mob", "ssa", "sla", "ou", "sgr"], g["exec"])   # frozen values before the volume moves
        self.assertEqual(nodes["bdo"]["in"]["Condition"], "@gdo.FolDirectOff")   # running without a path: own option, tag only while off
        self.assertIn(["entry", "bpv", "bdo", "tad", "bok"], g["exec"]); self.assertIn(["bdo:else", "trm", "bok"], g["exec"])
        self.assertEqual(nodes["go"]["in"]["B"], "@gon2.FolRunOn")

    def test_called_at_level_start(self):
        mgr = asset("50_manager_ui.json", "/BP_AltUIManager")
        eg = mgr["event_graph"]
        self.assertTrue(any("aofj" in c and "afr" in c and c.index("afr") == c.index("aofj") + 1 for c in eg["exec"]))

    def test_setting_saved(self):
        import sys; sys.path.insert(0, os.path.join(A, "gen"))
        import gen_manager
        self.assertIn(("FolRunOn", "FolRunOn", "copy", None), gen_manager.SETTINGS)   # NavMesh grown: off by default (owner 2026-12-21)
        self.assertIn(("FolDirectOff", "FolDirectOff", "copy", None), gen_manager.SETTINGS)   # running without a path: on by default
        self.assertNotIn("FolRunOff", [k for k, *_ in gen_manager.SETTINGS])


if __name__ == "__main__":
    unittest.main()
