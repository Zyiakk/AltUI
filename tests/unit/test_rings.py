"""Rotation rings on the limb of a frozen ragdoll / on an object last touched (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_options_cats import graph, after, calls
from strings import STRINGS, LANGS
import gen_manager, gen_manager_ui as ui, rings as rg

A = os.path.join(H, "..", "..", "assets")


def by_id(g): return {n["id"]: n for n in g["nodes"]}
def js(g): return json.dumps(g)
def rag_fn(name):
    for f in sorted(os.listdir(A)):
        if not f.endswith(".json"): continue
        for a in json.load(open(os.path.join(A, f))).get("assets", []):
            if a.get("path", "").endswith("/BP_AltUIRagdoll"):
                for fn in a.get("functions", []):
                    if fn["name"] == name: return fn["graph"]
    raise KeyError(name)


class Mesh(unittest.TestCase):
    def test_cooked_mesh_in_the_repo(self):
        d = os.path.join(A, "cooked_win", "Mod", "AltUI", "Mesh")
        for f in ("SM_Ring.uasset", "SM_Ring.uexp", "stamp.sha256"): self.assertTrue(os.path.isfile(os.path.join(d, f)), f)
        self.assertEqual(rg.RING_MESH, "/Game/Mod/AltUI/Mesh/SM_Ring"); self.assertEqual(rg.RING_MESH_R, 50.0)
        src = open(os.path.join(H, "..", "..", "scripts", "quickmenu", "ringmesh.py")).read(); self.assertIn("R, TUBE, SEG, SIDES = 50.0,", src)   # the radius the scale divides by


class Math(unittest.TestCase):
    def test_hit_takes_the_nearest_of_three_and_skips_edge_on(self):
        g = mgr_graph("Ring Hit"); b = by_id(g)
        for i in range(3):
            p = "r%d" % i
            self.assertEqual(b[p + "okd"]["in"]["B"], str(rg.RING_EDGE)); self.assertEqual(b[p + "sd"]["in"]["bPickA"], "@%sokd.ReturnValue" % p)   # no division by ~0
            self.assertEqual(b[p + "near"]["in"]["B"], "@tol.ReturnValue"); self.assertEqual(b[p + "take"]["in"], {"A": "@%shit.ReturnValue" % p, "B": "@%scl.ReturnValue" % p})
        self.assertEqual(b["r0cl"]["in"]["B"], "1000000000.0"); self.assertEqual(b["r1cl"]["in"]["B"], "@r0bt.ReturnValue"); self.assertEqual(b["r0bi"]["in"]["B"], "-1")
        self.assertEqual(b["tol"]["in"]["B"], str(rg.RING_TOL))

    def test_angle(self):
        b = by_id(mgr_graph("Ring Angle")); self.assertEqual(b["a"]["function"], "DegAtan2"); self.assertEqual(b["a"]["in"], {"Y": "@y.ReturnValue", "X": "@x.ReturnValue"})
        self.assertEqual(b["x"]["in"]["B"], "@entry.u"); self.assertEqual(b["y"]["in"]["B"], "@entry.v")

    def test_limb_frame_is_a_right_handed_triad(self):
        b = by_id(rag_fn("Ring Frame"))
        self.assertEqual(b["cs"]["in"], {"A": "@al.ReturnValue", "B": "@ref.ReturnValue"}); self.assertEqual(b["fr"]["in"], {"A": "@al.ReturnValue", "B": "@sd.ReturnValue"})   # side = long x ref, front = long x side
        self.assertEqual(b["al"]["in"]["B"], "(X=1,Y=0,Z=0)")   # no long axis (no child joint): the bone's own X
        g = rag_fn("Ring Begin"); self.assertTrue(calls(g, "Begin Turn")); self.assertEqual(by_id(g)["sa"]["in"], {"RingAxisLocal": "@gal.TurnAxisLocal"})


class Target(unittest.TestCase):
    def test_figure(self):
        g = mgr_graph("Ring Target Rag"); b = by_id(g)
        self.assertIn("clr", after(g, "bac")); self.assertNotIn("rb", after(g, "bac"))            # active figure: no rings
        self.assertEqual(b["rb"]["in"]["bone"], "@entry.bone"); self.assertIn("k1", after(g, "bok")); self.assertIn("k2", after(g, "bok:else"))   # the touched bone itself
        self.assertFalse(calls(g, "Loose Root")); self.assertEqual(b["sb"]["in"], {"RingBone": "@entry.bone"})                                      # no joint has to be loose
        self.assertEqual(b["sb2"]["in"], {"RingBone": "pelvis"})

    def test_picked_in_begin_jodi_drag(self):
        g = mgr_graph("Begin Jodi Drag"); b = by_id(g)
        ch = next(c for c in g["exec"] if c[0] == "entry"); self.assertEqual(ch[:3], ["entry", "rg_t", "rg_b"])   # a ring before anything behind it
        self.assertIn("rg_ret", after(g, "rg_b")); self.assertNotIn("pk", after(g, "rg_b")); self.assertIn("pk", after(g, "rg_b:else"))
        self.assertIn("rg_tr", after(g, "brg")); self.assertIn("rg_to", after(g, "bopk")); self.assertIn("rg_cl", after(g, "bopk:else"))
        self.assertEqual(b["rg_tr"]["in"], {"actor": "@rcs.AsBP Alt UIRagdoll", "bone": "@gpkb.RagPickBone"})

    def test_allowed(self):
        b = by_id(mgr_graph("Ring Allowed")); self.assertEqual(b["on"]["in"], {"A": "@gof.RingsOff"})
        self.assertEqual(b["ir"]["in"]["B"], "Ragdolls"); self.assertEqual(b["io"]["in"]["B"], "Objects"); self.assertEqual(b["c3"]["in"]["B"], "3")
        self.assertEqual(b["oany"]["in"], {"A": "@objok.ReturnValue", "B": "@rag.ReturnValue"}); self.assertEqual(b["po"]["in"]["B"], "@oany.ReturnValue")   # an object: also where a figure's rings show
        self.assertEqual(b["pr"]["in"]["B"], "@rag.ReturnValue")                                                                                           # a figure: not on Objects
        self.assertNotIn("Active", js(mgr_graph("Ring Allowed")))   # no look into the actor in a pure function (an object is no ragdoll)


class Drag(unittest.TestCase):
    def test_begin_only_plain_left_on_a_shown_ring(self):
        g = mgr_graph("Ring Try Begin"); b = by_id(g)
        self.assertEqual(b["a1"]["in"], {"A": "@gsh.RingShown", "B": "@nr.ReturnValue"}); self.assertEqual(b["a2"]["in"]["B"], "@ns.ReturnValue")
        self.assertIn("sd", after(g, "bok")); self.assertNotIn("sd", after(g, "bok:else")); self.assertNotIn("sd", after(g, "b:else"))
        self.assertEqual(b["m1"]["function"], "Percent_IntInt"); self.assertEqual(b["m2"]["in"]["B"], "3")       # U, V = the two other axes, in cyclic order
        self.assertIn("rb", after(g, "b1")); self.assertIn("pof", after(g, "bph")); self.assertNotIn("pof", after(g, "bph:else"))

    def test_update_turns_limb_or_actor(self):
        g = mgr_graph("Ring Drag Update"); b = by_id(g)
        self.assertEqual(b["nd"]["function"], "NormalizeAxis"); self.assertEqual(b["rot"]["in"], {"Axis": "@gax.RingAxis", "Angle": "@gd.RingDelta"})
        self.assertEqual(b["at"]["function"], "Apply Turn"); self.assertIn("at", after(g, "b1")); self.assertNotIn("ar", after(g, "b1"))
        self.assertLessEqual({"sla", "ar"}, after(g, "b1:else")); self.assertEqual(b["rv"]["in"]["Axis"], "@gax.RingAxis")
        self.assertNotIn("sdl", after(g, "bok:else"))     # edge-on while dragging: nothing moves

    def test_routed_through_the_panel_drag(self):
        g = mgr_graph("Jodi Drag"); self.assertIn("rg_u", after(g, "rg_b")); self.assertNotIn("odu", after(g, "rg_b")); self.assertIn("bob", after(g, "rg_b:else"))
        g = mgr_graph("End Jodi Drag"); self.assertIn("rg_e", after(g, "rg_b")); self.assertNotIn("ode", after(g, "rg_b")); self.assertIn("ode", after(g, "rg_b:else"))
        g = mgr_graph("Ring Drag End"); self.assertIn("pon", after(g, "b")); self.assertNotIn("pon", after(g, "b:else")); self.assertTrue(calls(g, "Obj Sel Refresh"))


class Tick(unittest.TestCase):
    def test_shown_only_when_allowed_and_frozen(self):
        g = mgr_graph("Ring Tick"); b = by_id(g)
        self.assertIn("bd", after(g, "bk3")); self.assertIn("bsh", after(g, "bact")); self.assertNotIn("fu", after(g, "bact")); self.assertIn("fu", after(g, "bact:else"))
        self.assertIn(["crt:CastFailed", "bsh"], g["exec"]); self.assertIn("k0", after(g, "bva:else"))    # the target is gone: forgotten
        self.assertEqual(len(calls(g, "MakeRotFromZ")), 3); self.assertEqual(b["sc"]["in"]["B"], str(rg.RING_MESH_R))
        self.assertEqual(b["hv2"]["in"], {"A": "@gix.RingIdx", "B": "@ht.idx", "bPickA": "@gdr.RingDrag"})   # dragged ring stays hot

    def test_in_the_manager_tick(self):
        eg = next(x for x in json.load(open(os.path.join(A, "50_manager_ui.json")))["assets"] if x["path"].endswith("/BP_AltUIManager"))["event_graph"]
        b = by_id(eg); self.assertEqual(b["trng"]["function"], "Ring Tick"); ch = next(c for c in eg["exec"] if "trng" in c); self.assertEqual(ch[ch.index("trng") - 1], "tmini")

    def test_paused_tick_hides_them_in_photo_mode(self):
        """AltUI's photo mode pauses the game in the frame it starts: the paused branch asks Ring Tick too, and Ring Allowed has no
        CamMode 2 (photo) or 1 (free camera) in it (ui-test-219 5.3)."""
        eg = next(x for x in json.load(open(os.path.join(A, "50_manager_ui.json")))["assets"] if x["path"].endswith("/BP_AltUIManager"))["event_graph"]
        b = by_id(eg); self.assertEqual(b["tpzr"]["function"], "Ring Tick"); self.assertIn("tpzr", after(eg, "tbpz")); self.assertNotIn("tpzr", after(eg, "tbpz:else"))
        cams = {n["in"]["B"] for n in mgr_graph("Ring Allowed")["nodes"] if n.get("in", {}).get("A") == "@gcm.CamMode"}; self.assertEqual(cams, {"0", "3"})

    def test_object_frame_follows_its_where(self):
        """An object with physics: the mesh simulates on its own and leaves the actor behind - the rings take the prop's Where every
        frame (dragged with the left button, falling), the actor only when it is no prop."""
        g = mgr_graph("Ring Frame Update"); b = by_id(g)
        self.assertEqual(b["wh"]["function"], "Where"); self.assertEqual(b["wh"]["in"]["self"], "@cpo.AsBP Alt UIProp"); self.assertEqual(b["pc"]["in"], {"RingC": "@wb.Location"})
        self.assertIn("cpo", after(g, "b2:else")); self.assertNotIn("oc", after(g, "cpo")); self.assertIn("oc", after(g, "cpo:CastFailed"))
        for i in range(3): self.assertEqual(b["w%d" % i]["in"]["InRot"], "@wb.Rotation"); self.assertIn("o%d" % i, after(g, "cpo"))
        self.assertIn("sr", after(g, "cpo")); self.assertIn("fc", after(g, "b2")); self.assertNotIn("cpo", after(g, "b2"))   # the figure keeps its pelvis
        tk = mgr_graph("Ring Tick"); self.assertIn("fu", after(tk, "bk3"))   # every frame while shown

    def test_built_once_without_collision(self):
        g = mgr_graph("Ring Build"); self.assertEqual(len(calls(g, "AddComponentByClass")), 3); self.assertEqual(len(calls(g, "SetCollisionEnabled")), 3)
        self.assertEqual({n["in"]["NewType"] for n in g["nodes"] if n.get("function") == "SetCollisionEnabled"}, {"NoCollision"})
        self.assertEqual({n["in"]["NewMesh"] for n in g["nodes"] if n.get("function") == "SetStaticMesh"}, {rg.RING_MESH})


class Switch(unittest.TestCase):
    def test_saved_and_in_the_status_bar(self):
        self.assertIn("RingsOff", {m for m, _, _, _ in gen_manager.SETTINGS})
        for k in ("Rag_RingsOn", "Rag_RingsOff"): self.assertEqual(len(STRINGS[k]), len(LANGS), k)
        g = mgr_graph("Rebuild Status"); b = by_id(g); self.assertEqual(b["rg_i"]["in"]["action"], "RingsToggle")
        self.assertEqual((b["rg_ir"]["in"]["B"], b["rg_io"]["in"]["B"]), ("Ragdolls", "Objects")); self.assertIn("rg_a", after(g, "rg_b")); self.assertNotIn("rg_a", after(g, "rg_b:else"))
        self.assertEqual({a: f for a, f, _ in ui.MENU_ACTIONS}["RingsToggle"], "Toggle Rings")


if __name__ == "__main__": unittest.main()
