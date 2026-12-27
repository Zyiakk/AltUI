"""2026-12-25 (spec 2026-12-25-kopfgroesse-design): head and neck bones in ABP_BodyScale, set by Apply Body Scales."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", "..")
sys.path.insert(0, os.path.join(W, "assets", "gen")); sys.path.insert(0, os.path.join(W, "scripts")); sys.path.insert(0, H)
import bodyscale_groups as bg
from test_options_cats import graph


def abp():
    import gen_bodyscale   # writes assets/25_bodyscale.json on import
    return next(a for a in json.load(open(os.path.join(W, "assets", "25_bodyscale.json")))["assets"] if a["type"] == "animblueprint")


class Abp(unittest.TestCase):
    def test_variables_and_nodes(self):
        a = abp(); vs = {v["name"]: v for v in a["variables"]}
        for v in ("Neck", "Head"): self.assertEqual(vs[v]["default"], "(X=1,Y=1,Z=1)")
        nodes = [n for n in a["nodes"] if n.get("var") in ("Neck", "Head")]
        self.assertEqual([(n["bone"], n["mode"], n["var"]) for n in nodes], [("neck_01", "Additive", "Neck"), ("head", "Additive", "Head")])
        i = a["nodes"].index(nodes[0]); self.assertEqual(a["nodes"][i - 1].get("var"), "PelvisSpine")   # right behind the GROUPS nodes


class Apply(unittest.TestCase):
    def check(self, name):
        g = graph("50_manager_ui.json", name); n = {x["id"]: x for x in g["nodes"]}
        idx = {k: i for i, (k, _) in enumerate(bg.SLIDERS)}
        mv = n["mv_Neck"]["in"]
        self.assertEqual(mv["X"], "@fg%d.Item" % idx["NeckLength"]); self.assertEqual(mv["Y"], "@fg%d.Item" % idx["NeckThick"]); self.assertEqual(mv["Z"], "@fg%d.Item" % idx["NeckThick"])
        self.assertEqual(n["mv_Head"]["in"], {"X": "@fg%d.Item" % idx["Head"], "Y": "@fg%d.Item" % idx["Head"], "Z": "@fg%d.Item" % idx["Head"]})
        for v in ("Neck", "Head"): self.assertNotIn("vo_" + v, n); self.assertNotIn("net_" + v, n)   # no body default (S_BodyScale has none)
        self.assertEqual(n["rel_Head"]["in"], {"A": "@mv_Head.ReturnValue", "B": "@mv_Neck.ReturnValue"})   # head / neck: keeps its own size
        self.assertEqual(n["set_Neck"]["in"]["Neck"], "@mv_Neck.ReturnValue"); self.assertEqual(n["set_Head"]["in"]["Head"], "@rel_Head.ReturnValue")
        chain = [x for c in g["exec"] for x in c]; self.assertIn("set_Neck", chain); self.assertIn("set_Head", chain)

    def test_jodi(self): self.check("Apply Body Scales")

    def test_followers(self): self.check("Apply Body Scales On")


if __name__ == "__main__": unittest.main()
