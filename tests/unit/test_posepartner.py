import json, os, sys, tempfile, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
import posepartner as pp

# a small made-up skeleton in the game's storage order (parent indices), with the kinds of bones the filter must drop
SYNTH = [("root", -1), ("pelvis", 0), ("spine_01", 1), ("thigh_l", 1), ("upperarm_twist_01_l", 2), ("ik_foot_root", 0), ("ik_foot_l", 5),
         ("Breast_L", 2), ("Breast_Nipple_L", 7), ("Prop_L", 2), ("Gun_Socket", 2), ("FootWeight_l", 3), ("Mouth", 2), ("JawBone", 2), ("calf_l", 3)]


class FilterBones(unittest.TestCase):
    def test_parents_first_and_dropped_bones(self):
        bones = pp.filter_bones(SYNTH)
        names = [b for b, _ in bones]
        self.assertEqual(names, ["pelvis", "spine_01", "thigh_l", "upperarm_twist_01_l", "JawBone", "calf_l"])
        seen = set()
        for b, parent in bones:
            self.assertTrue(parent is None or parent in seen, b)
            seen.add(b)
        self.assertEqual(dict(bones)["pelvis"], None)   # its parent root is dropped
        self.assertEqual(dict(bones)["calf_l"], "thigh_l")

    def test_children_before_parents_in_storage_are_reordered(self):
        raw = [("root", -1), ("spine_01", 2), ("pelvis", 0)]   # names with parent index pointing forward (never in a cooked skeleton, but safe)
        self.assertEqual(pp.filter_bones(raw), [("pelvis", None), ("spine_01", "pelvis")])

    def test_parent_given_by_name(self):
        raw = [("root", None), ("pelvis", "root"), ("ik_hand_root", "root"), ("spine_01", "pelvis")]
        self.assertEqual(pp.filter_bones(raw), [("pelvis", None), ("spine_01", "pelvis")])

    def test_kept_child_of_dropped_bone_hangs_on_the_next_kept_ancestor(self):
        raw = [("root", -1), ("pelvis", 0), ("Breast_L", 1), ("Breast_Tip_twist_L", 2)]
        self.assertEqual(pp.filter_bones(raw), [("pelvis", None)])   # the whole physics branch goes
        raw = [("root", -1), ("pelvis", 0), ("Prop_Hip", 1), ("thigh_l", 2)]
        self.assertEqual(pp.filter_bones(raw), [("pelvis", None), ("thigh_l", "pelvis")])


class Abp(unittest.TestCase):
    BONES = [("pelvis", None), ("spine_01", "pelvis"), ("thigh_l", "pelvis"), ("calf_l", "thigh_l")]

    def test_vars(self):
        self.assertEqual(pp.var_name("spine_01"), "P_spine_01")
        self.assertEqual(pp.var_name("pelvis"), "PPelvisRot")

    def test_one_node_and_one_variable_per_bone(self):
        a = pp.animblueprint_for("Zombie", "/Game/Mannequin/Zombie_Skeleton", self.BONES)
        self.assertEqual(a["type"], "animblueprint")
        self.assertEqual(a["path"], "/Game/Mod/AltUI/ABP_AltUIPosePartner_Zombie")
        self.assertEqual(a["skeleton"], "/Game/Mannequin/Zombie_Skeleton")
        self.assertEqual(a["source"], "refpose")   # a main ABP from the reference pose, not a post-process one
        rot = [n for n in a["nodes"] if n["kind"] == "pose_rotate"]
        self.assertEqual([n["bone"] for n in rot], [b for b, _ in self.BONES])
        self.assertTrue(all(n["alpha_var"] == "APose" for n in a["nodes"]))
        self.assertEqual({n["bone"]: n["space"] for n in rot}, {"pelvis": "component", "spine_01": "parent", "thigh_l": "parent", "calf_l": "parent"})
        tr = [n for n in a["nodes"] if n["kind"] == "pose_translate"]
        self.assertEqual(tr, [{"bone": "pelvis", "kind": "pose_translate", "var": "PPelvis", "alpha_var": "APose"}])
        self.assertEqual(len(a["nodes"]), len(self.BONES) + 1)
        names = [v["name"] for v in a["variables"]]
        self.assertEqual(len(names), len(set(names)))
        for n in a["nodes"]: self.assertIn(n["var"], names)
        self.assertEqual(sorted(names), sorted(["APose", "PPelvis"] + [pp.var_name(b) for b, _ in self.BONES]))
        alpha = next(v for v in a["variables"] if v["name"] == "APose")
        self.assertEqual((alpha["type"], alpha["default"]), ("float", "1.0"))

    def test_parents_nodes_come_first(self):
        a = pp.animblueprint_for("Zombie", "/Game/Mannequin/Zombie_Skeleton", self.BONES)
        order = [n["bone"] for n in a["nodes"] if n["kind"] == "pose_rotate"]
        for b, parent in self.BONES:
            if parent: self.assertLess(order.index(parent), order.index(b))

    def test_skeletons(self):
        self.assertEqual(pp.PARTNER_SKELETONS[0], ("Zombie", "/Game/Mannequin/Zombie_Skeleton"))


class Wiring(unittest.TestCase):
    W = os.path.join(os.path.dirname(__file__), "..", "..")

    def test_in_the_manifest_after_the_ragdolls(self):
        m = [l.strip() for l in open(os.path.join(self.W, "assets", "manifest.txt")) if l.strip() and not l.startswith("#")]
        self.assertIn(pp.JSON_NAME, m)
        self.assertGreater(m.index(pp.JSON_NAME), m.index("28_ragdoll.json"))
        self.assertLess(m.index(pp.JSON_NAME), m.index("30_manager.json"))

    def test_generated_file_is_never_checked_in(self):   # it holds bone names read from the game
        import subprocess
        r = subprocess.run(["git", "-C", self.W, "check-ignore", "-q", "assets/" + pp.JSON_NAME])
        self.assertEqual(r.returncode, 0)


class Cache(unittest.TestCase):
    def test_cached_list_is_used_without_the_game(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "Zombie_Skeleton.json")
            with open(p, "w") as f: json.dump({"skeleton": "/Game/Mannequin/Zombie_Skeleton", "pak": None, "bones": [["pelvis", None], ["spine_01", "pelvis"]]}, f)
            self.assertEqual(pp.partner_bones("/Game/Mannequin/Zombie_Skeleton", pak="/nonexistent/pak", cache_dir=d), [("pelvis", None), ("spine_01", "pelvis")])

    def test_no_game_no_cache_says_so(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                pp.partner_bones("/Game/Mannequin/Zombie_Skeleton", pak="/nonexistent/pak", cache_dir=d)


@unittest.skipUnless(pp.game_pak() and os.path.isfile(pp.game_pak()), "the game is not installed here")
class RealSkeleton(unittest.TestCase):
    def test_zombie_skeleton(self):
        with tempfile.TemporaryDirectory() as d:
            bones = pp.partner_bones("/Game/Mannequin/Zombie_Skeleton", cache_dir=d)
            self.assertTrue(os.path.isfile(os.path.join(d, "Zombie_Skeleton.json")))
        names = [b for b, _ in bones]
        self.assertEqual(names[0], "pelvis")
        for b in ["head", "hand_l", "foot_r", "thumb_03_l", "upperarm_twist_01_r", "calf_twist_01_l"]: self.assertIn(b, names)
        self.assertFalse([b for b in names if b == "root" or b.startswith("ik_") or "Prop" in b or "Weight" in b or b.startswith("Breast")])
        seen = set()
        for b, parent in bones:
            self.assertTrue(parent is None or parent in seen, b)
            seen.add(b)


# ---- Task 11: BP_AltUIPosePartner (a child of BP_AltUIRagdoll: Copy From is inherited, never copied) ----
POLL = (0.2, 15, 2)   # gen_manager_ui's RAG_POLL, RAG_POLL_MAX, RAG_POLL_STABLE


def _fake_tt(g, id, key): g.n(id, "call_self", function="T", inp={"key": key}); return "@%s.text" % id
def _fake_ts(g, id, key): g.call(id + "_2s", "/Script/Engine.KismetTextLibrary", "Conv_TextToString", inp={"InText": _fake_tt(g, id, key)}); return "@%s_2s.ReturnValue" % id
FAKE_T = (_fake_ts, _fake_tt)   # gen_manager_ui's ts / tt


def fns(bp): return {f["name"]: f for f in bp.get("functions", [])}
def calls(f, name): return [n for n in f["graph"]["nodes"] if n.get("function") == name]
def all_nodes(bp): return [n for f in bp.get("functions", []) if "graph" in f for n in f["graph"]["nodes"]] + (bp.get("event_graph") or {}).get("nodes", [])


class PartnerClass(unittest.TestCase):
    def setUp(self):
        self.stub = pp.partner_stub(); self.aug = pp.partner_augment(*POLL); self.f = fns(self.aug)

    def test_stub_is_a_ragdoll_child(self):
        from gen_ragdoll import RAGDOLL
        self.assertEqual((self.stub["path"], self.stub["parent"], self.stub["mode"]), (pp.PARTNER, RAGDOLL, "create"))
        self.assertNotIn(pp.MGR, json.dumps(self.stub))   # signatures only; the bodies (augment) talk to the manager

    def test_augment_carries_the_bodies_and_the_stub_every_signature(self):
        self.assertEqual((self.aug["path"], self.aug["mode"]), (pp.PARTNER, "augment"))
        sigs = fns(self.stub)
        for name, f in self.f.items():
            self.assertIn("graph", f, name)
            self.assertIn(name, sigs)
            self.assertEqual((sigs[name].get("inputs"), sigs[name].get("outputs")), (f.get("inputs"), f.get("outputs")), name)
            self.assertNotIn("graph", sigs[name])
        s = sigs["Setup"]
        self.assertEqual([(p["name"], p["type"], p.get("container", "")) for p in s["inputs"]],
                         [("kind", "string", ""), ("meshes", "string", "array"), ("props", "struct:" + pp.S_POSEPROP, "array")])
        self.assertEqual([(p["name"], p["type"]) for p in s["outputs"]], [("ok", "bool")])

    def test_harmless_and_without_collision(self):
        self.assertTrue([n for n in self.f["Setup"]["graph"]["nodes"] if n.get("kind") == "call_self" and n.get("function") == "Partner Harmless"])
        h = self.f["Partner Harmless"]["graph"]["nodes"]
        dmg = [n for n in h if n.get("kind") == "set" and n.get("var") == "bCanBeDamaged"]
        self.assertEqual([n["in"]["bCanBeDamaged"] for n in dmg], ["false"])
        self.assertEqual([n["in"]["bNewActorEnableCollision"] for n in calls(self.f["Partner Harmless"], "SetActorEnableCollision")], ["false"])
        self.assertEqual([n["in"]["NewType"] for n in calls(self.f["Partner Harmless"], "SetCollisionEnabled")], ["NoCollision"])
        # after Copy From (its Setup Body gives the body the Ragdoll profile) the partner is made harmless again
        fin = self.f["Partner Finish"]["graph"]
        order = [x for ch in fin["exec"] for x in ch]
        self.assertLess(order.index("cf"), order.index("hm"))

    def test_copy_from_is_inherited_not_copied(self):
        self.assertTrue([n for n in self.f["Partner Finish"]["graph"]["nodes"] if n.get("kind") == "call_self" and n.get("function") == "Copy From"])
        used = {n.get("function") for n in all_nodes(self.aug)}
        for fn_name in ("GetMaterials", "K2_CopyMaterialInstanceParameters", "K2_GetAllMorphTargetNames"):
            self.assertNotIn(fn_name, used)

    def test_props_through_attach_pose_props(self):
        a = calls(self.f["Partner Props"], "Attach Pose Props")
        self.assertEqual(len(a), 1); self.assertEqual(a[0]["class"], pp.MGR)
        self.assertEqual(a[0]["in"]["target"], "@entry.body")
        self.assertTrue(calls(self.f["Partner Finish"], "Partner Props") or
                        [n for n in self.f["Partner Finish"]["graph"]["nodes"] if n.get("function") == "Partner Props"])

    def test_anim_bp_from_the_skeleton_list(self):
        got = [n["in"]["NewClass"] for n in calls(self.f["Partner Anim"], "SetAnimClass")]
        self.assertEqual(got, ["%s.%s_C" % (pp.abp_path(n), pp.abp_path(n).rsplit("/", 1)[1]) for n, _ in pp.PARTNER_SKELETONS])

    def test_class_falls_back_to_the_regular_zombie(self):
        self.assertEqual(pp.PARTNER_FALLBACK, "/Game/Project/Zombie/Zombie_01.Zombie_01_C")
        fb = [v for v in self.stub["variables"] if v["name"] == "FallbackKind"]
        self.assertEqual([v.get("default") for v in fb], [pp.PARTNER_FALLBACK])
        g = self.f["Partner Class"]["graph"]
        self.assertEqual(len(calls(self.f["Partner Class"], "LoadClassAsset_Blocking")), 2)
        self.assertEqual(sum(1 for n in g["nodes"] if n["kind"] == "return_new"), 2)   # fallback found / nothing (one "return" per graph)
        self.assertTrue([n for n in g["nodes"] if n.get("kind") == "get" and n.get("var") == "FallbackKind"])

    def _foreach_sources(self, fname):
        nodes = {n["id"]: n for n in self.f[fname]["graph"]["nodes"]}
        out = []
        for n in nodes.values():
            if n.get("kind") == "foreach":
                src = nodes.get(n["in"]["Array"][1:].split(".")[0])
                if src is None: continue   # a function input (entry)
                out.append((n["id"], src.get("kind"), src.get("function")))
        return out

    def test_destroy_loops_run_over_a_variable_not_a_pure_call(self):
        # a pure input is evaluated again on every iteration: destroying inside such a loop shrinks the array and skips every second element
        for fname, destroyer in (("Partner Dress", "K2_DestroyComponent"), ("Partner Finish", "K2_DestroyActor")):
            self.assertTrue(calls(self.f[fname], destroyer))
            for nid, kind, fn_ in self._foreach_sources(fname):
                self.assertEqual(kind, "get", "%s: foreach %s iterates over a pure call %s" % (fname, nid, fn_))

    def test_setup_destroys_the_previous_source(self):
        nodes = {n["id"]: n for n in self.f["Setup"]["graph"]["nodes"]}
        d = [n for n in calls(self.f["Setup"], "K2_DestroyActor") if nodes.get(n["in"]["self"][1:].split(".")[0], {}).get("var") == "PSource"]
        self.assertEqual(len(d), 1)

    def test_waits_like_the_ragdolls_then_tells_the_manager(self):
        t = calls(self.f["Setup"], "K2_SetTimer") + calls(self.f["Partner Poll"], "K2_SetTimer")
        self.assertEqual({(n["in"]["FunctionName"], n["in"]["Time"]) for n in t}, {("Partner Poll", "0.2")})
        r = calls(self.f["Partner Done"], "Partner Ready")
        self.assertEqual(len(r), 1); self.assertEqual(r[0]["class"], pp.MGR)

    def test_no_controller_no_pawn(self):
        used = {n.get("function") for n in all_nodes(self.aug)}
        self.assertNotIn("SpawnDefaultController", used)
        # the zombie that lends its look loses its controller (no AI while it waits hidden)
        self.assertTrue(calls(self.f["Setup"], "GetController") and calls(self.f["Partner Poll"], "GetController"))

    def test_manager_side(self):
        f = fns({"functions": pp.manager_functions(*FAKE_T)})
        self.assertEqual([(p["name"], p["type"]) for p in f["Partner Ready"]["inputs"]], [("partner", "object:/Script/Engine.Actor"), ("ok", "bool")])
        self.assertIn("PartnerReadyOk", [v["name"] for v in pp.MGR_VARS])


class PartnerWiring(unittest.TestCase):
    J = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "50_manager_ui.json")

    @unittest.skipUnless(os.path.isfile(J), "run assets/gen/gen_manager_ui.py first")
    def test_stub_before_and_augment_after_the_manager_bodies(self):
        with open(self.J) as f: a = json.load(f)["assets"]
        paths = [(x["path"], x.get("mode")) for x in a]
        i_mgr = paths.index((pp.MGR, "augment")); i_p = paths.index((pp.PARTNER, "augment")); i_s = paths.index((pp.PARTNER, "create"))
        self.assertLess(i_s, i_mgr)   # the manager's bodies may spawn it / call Setup
        self.assertGreater(i_p, i_mgr)
        self.assertIn("Partner Ready", [f["name"] for f in a[i_mgr]["functions"]])
        self.assertIn("PartnerReadyOk", [v["name"] for v in a[i_mgr]["variables"]])

    def test_stub_not_in_28d(self):
        # 28d comes before 30_manager.json, which creates S_PoseProp (the stub's Setup and PProps): a fresh build would fail there
        man = open(os.path.join(os.path.dirname(self.J), "manifest.txt")).read().split()
        self.assertLess(man.index(pp.JSON_NAME), man.index("30_manager.json"))
        self.assertLess(man.index("30_manager.json"), man.index("50_manager_ui.json"))
        import inspect
        self.assertNotIn("partner_stub", inspect.getsource(pp.assets))


# ---- Task 12: the partner played in step with Jodi ----
# The per-bone code (one setter per partner bone) holds bone names read from the game: it is generated into the git-ignored
# PLAY_JSON_NAME (after 50_manager_ui.json), never into the checked-in 50_manager_ui.json, which holds only its signatures.
SYN_BONES = [("pelvis", None), ("spine_01", "pelvis"), ("thigh_l", "pelvis"), ("calf_l", "thigh_l")]
SYN_SKEL = ("Zombie", "/Game/Mannequin/Zombie_Skeleton", SYN_BONES, {"spine_01": (1.0, 2.0, 3.0), "thigh_l": (0.0, 0.0, 180.0), "calf_l": (-5.5, 0.0, 0.0)}, (0.0, -90.0, 90.0), 97.5)


class PlayGen(unittest.TestCase):
    def setUp(self):
        self.aug = pp.play_augment([SYN_SKEL]); self.f = fns(self.aug)
        self.sigs = fns({"functions": pp.manager_functions(*FAKE_T)})

    def test_a_manager_augment_of_bodies_whose_signatures_are_in_50(self):
        self.assertEqual((self.aug["path"], self.aug["mode"]), (pp.MGR, "augment"))
        self.assertEqual(set(self.f), set(pp.PLAY_SIGS))
        for name, f in self.f.items():
            self.assertIn("graph", f, name)
            self.assertNotIn("graph", self.sigs[name], name)   # 50 carries the signature only
            self.assertEqual((self.sigs[name].get("inputs"), self.sigs[name].get("outputs")), (f.get("inputs"), f.get("outputs")), name)

    def test_never_checked_in_and_built_after_the_manager_ui(self):
        import subprocess
        W = os.path.join(os.path.dirname(__file__), "..", "..")
        self.assertEqual(subprocess.run(["git", "-C", W, "check-ignore", "-q", "assets/" + pp.PLAY_JSON_NAME]).returncode, 0)
        m = [l.strip() for l in open(os.path.join(W, "assets", "manifest.txt")) if l.strip() and not l.startswith("#")]
        self.assertGreater(m.index(pp.PLAY_JSON_NAME), m.index("50_manager_ui.json"))
        ui = open(os.path.join(W, "assets", "50_manager_ui.json")).read() if os.path.isfile(os.path.join(W, "assets", "50_manager_ui.json")) else ""
        self.assertNotIn("P_thigh_twist_01_l", ui)   # no partner bone variable in the checked-in file

    def test_write_sets_every_partner_bone_once_from_its_column(self):
        g = self.f["CPose Partner Write"]["graph"]; abp = pp.abp_path("Zombie")
        sets = [n["var"] for n in g["nodes"] if n.get("kind") == "set" and n.get("class") == abp]
        self.assertEqual(sorted(sets), sorted([pp.var_name(b) for b, _ in SYN_BONES if b != "pelvis"] + [pp.PELVIS_VAR, pp.PELVIS_ROT_VAR]))
        self.assertEqual(len(calls(self.f["CPose Partner Write"], "CPose PSample")), len(SYN_BONES) - 1)
        self.assertFalse([n for n in g["nodes"] if n.get("kind") in ("foreach", "macro")])
        self.assertFalse(calls(self.f["CPose Partner Write"], "Map_Find"))
        cols = [n for n in g["nodes"] if n.get("kind") == "get" and n.get("var") == "CPosePCols"]; self.assertEqual(len(cols), 1)
        casts = [n for n in g["nodes"] if n.get("kind") == "cast"]; self.assertEqual([c["class"] for c in casts], [abp])
        self.assertFalse(casts[0].get("pure"))

    def test_bones_the_recording_lacks_get_the_reference_pose(self):
        g = self.f["CPose Partner Ref"]["graph"]; abp = pp.abp_path("Zombie")
        sets = {n["var"]: n for n in g["nodes"] if n.get("kind") == "set" and n.get("class") == abp}
        self.assertEqual(set(sets), {pp.var_name(b) for b, _ in SYN_BONES if b != "pelvis"})
        byid = {n["id"]: n for n in g["nodes"]}
        mr = byid[sets["P_spine_01"]["in"]["P_spine_01"][1:].split(".")[0]]
        self.assertEqual((mr["function"], mr["in"]["Pitch"], mr["in"]["Yaw"], mr["in"]["Roll"]), ("MakeRotator", "1.0", "2.0", "3.0"))   # never a rotator literal
        lt = [n for n in calls(self.f["CPose Partner Ref"], "Less_IntInt") if n["in"]["B"] == "0"]; self.assertEqual(len(lt), len(SYN_BONES) - 1)   # only a column of -1

    def test_info_and_skeleton(self):
        g = self.f["CPose Partner Info"]["graph"]
        arr = [n for n in g["nodes"] if n.get("kind") == "make_array"]; self.assertEqual(len(arr), 1); self.assertEqual(arr[0]["count"], len(SYN_BONES))
        self.assertEqual([n["in"]["Value"] for n in calls(self.f["CPose Partner Info"], "MakeLiteralName")], [b for b, _ in SYN_BONES])
        self.assertTrue([n for n in calls(self.f["CPose Partner Info"], "MakeRotator") if (n["in"]["Pitch"], n["in"]["Yaw"], n["in"]["Roll"]) == ("0.0", "-90.0", "90.0")])
        self.assertEqual([n["in"]["Value"] for n in calls(self.f["CPose Partner Info"], "MakeLiteralFloat")], ["97.5"])
        sk = self.f["CPose Partner Skel"]["graph"]
        self.assertEqual(sorted(n["in"]["Value"] for n in calls(self.f["CPose Partner Skel"], "MakeLiteralInt")), ["-1", "0"])
        self.assertEqual(sum(1 for n in sk["nodes"] if n["kind"] == "return_new"), 1)

    def test_rotator_of_a_quaternion(self):
        import math
        self.assertEqual(pp.rotator((0.0, 0.0, 0.0, 1.0)), (0.0, 0.0, 0.0))
        s = math.sin(math.radians(45)); c = math.cos(math.radians(45))
        self.assertEqual(pp.rotator((0.0, 0.0, s, c)), (0.0, 90.0, 0.0))    # yaw 90
        self.assertEqual(pp.rotator((s, 0.0, 0.0, c)), (0.0, 0.0, -90.0))   # FQuat::Rotator: roll sign as UE (atan2(-2(wx+yz), ...))

    def test_reference_of_the_pelvis_in_component_space(self):
        raw = [("root", None, (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)), ("pelvis", "root", (0.0, 0.0, 0.0, 1.0, 1.0, 2.0, 97.5))]
        rot, z = pp.pelvis_component(dict((b, p) for b, p, _ in raw), dict((b, t) for b, _, t in raw))
        self.assertEqual((rot, z), ((0.0, 0.0, 0.0), 97.5))

    def test_cache_keeps_the_reference_pose(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "Zombie_Skeleton.json")
            with open(p, "w") as f: json.dump({"skeleton": "/Game/Mannequin/Zombie_Skeleton", "pak": None, "bones": [["pelvis", None]],
                                               "raw": [["root", None, [0, 0, 0, 1, 0, 0, 0]], ["pelvis", "root", [0, 0, 0, 1, 0, 0, 90]]]}, f)
            parents, ref = pp.skeleton_ref("/Game/Mannequin/Zombie_Skeleton", pak="/nonexistent/pak", cache_dir=d)
            self.assertEqual(parents["pelvis"], "root"); self.assertEqual(ref["pelvis"][6], 90)
            with open(p, "w") as f: json.dump({"skeleton": "/Game/Mannequin/Zombie_Skeleton", "pak": None, "bones": [["pelvis", None]]}, f)
            with self.assertRaises(FileNotFoundError): pp.skeleton_ref("/Game/Mannequin/Zombie_Skeleton", pak="/nonexistent/pak", cache_dir=d)


class PartnerManager(unittest.TestCase):
    """The manager's partner functions (in 50_manager_ui.json): spawn, readiness, placement, end, menu switch."""
    def setUp(self): self.f = fns({"functions": pp.manager_functions(*FAKE_T)})

    def test_ready_ignores_a_stale_partner_and_shows_it_after_the_first_frame(self):
        r = self.f["Partner Ready"]; g = r["graph"]
        self.assertTrue(calls(r, "EqualEqual_ObjectObject"))
        self.assertEqual(len([n for n in g["nodes"] if n.get("function") == "CPose Partner Fail"]), 2)   # ok false / no partner AnimBP
        hid = calls(r, "SetActorHiddenInGame"); self.assertEqual([n["in"]["bNewHidden"] for n in hid], ["false"])
        order = [x for c in g["exec"] for x in c]
        fr = next(n["id"] for n in g["nodes"] if n.get("function") == "CPose Partner Frame")
        self.assertLess(order.index(fr), order.index(hid[0]["id"]))
        for fn_ in ("CPose Partner Skel", "CPose Partner Cols", "CPose Partner Ref"): self.assertTrue([n for n in g["nodes"] if n.get("function") == fn_], fn_)

    def test_message_once_in_either_failure(self):
        fail = self.f["CPose Partner Fail"]
        self.assertTrue([n for n in fail["graph"]["nodes"] if n.get("in", {}).get("key") == "Msg_CPosePartnerMissing"])
        self.assertTrue([n for n in fail["graph"]["nodes"] if n.get("function") == "CPose Partner End"])
        st = self.f["CPose Partner Start"]["graph"]
        self.assertEqual(len([n for n in st["nodes"] if n.get("function") == "CPose Partner Fail"]), 2)   # no actor / Setup false
        for name, f in self.f.items():
            if name != "CPose Partner Fail": self.assertNotIn("Msg_CPosePartnerMissing", json.dumps(f), name)

    def test_start_ends_the_old_one_then_spawns_hidden_through_setup(self):
        st = self.f["CPose Partner Start"]; g = st["graph"]
        order = [x for c in g["exec"] for x in c]
        end = next(n["id"] for n in g["nodes"] if n.get("function") == "CPose Partner End")
        wanted = next(n["id"] for n in g["nodes"] if n.get("function") == "CPose Partner Wanted")
        sp = [n for n in g["nodes"] if n.get("kind") == "spawn"]; self.assertEqual([n.get("class") for n in sp], [pp.PARTNER])
        su = calls(st, "Setup"); self.assertEqual(len(su), 1); self.assertEqual(su[0]["class"], pp.PARTNER)
        self.assertLess(order.index(end), order.index(wanted)); self.assertLess(order.index(wanted), order.index(sp[0]["id"]))
        self.assertTrue(calls(st, "ComposeTransforms"))

    def test_end_removes_props_and_destroys(self):
        e = self.f["CPose Partner End"]; g = e["graph"]; byid = {n["id"]: n for n in g["nodes"]}
        d = calls(e, "K2_DestroyActor"); self.assertEqual(len(d), 1)
        self.assertEqual(byid[d[0]["in"]["self"][1:].split(".")[0]].get("var"), "CPosePartner")
        self.assertTrue(calls(e, "Remove Pose Props"))
        sets = {n["var"]: n["in"][n["var"]] for n in g["nodes"] if n.get("kind") == "set"}
        self.assertEqual((sets.get("CPosePartner"), sets.get("CPosePReady")), ("None", "false"))

    def test_jodis_start_frame_is_her_pelvis_anchor(self):
        """CPoseStartT = CPose Anchor(CPoseStartPelvis, CPoseFloorZ, CPoseYawT) - the anchor her own playback uses (CPose Write Pose),
        not her mesh's place: the pair stays together when the pelvis-to-mesh offset differs between recording and playback."""
        st = self.f["CPose Partner Start"]; g = st["graph"]; byid = {n["id"]: n for n in g["nodes"]}
        an = calls(st, "CPose Anchor"); self.assertEqual(len(an), 1)
        src = lambda pin: byid[an[0]["in"][pin][1:].split(".")[0]]
        self.assertEqual([(src(p).get("kind"), src(p).get("var")) for p in ("pelvis", "floor", "yawt")], [("get", "CPoseStartPelvis"), ("get", "CPoseFloorZ"), ("get", "CPoseYawT")])
        sst = next(n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "CPoseStartT"); self.assertEqual(sst["in"]["CPoseStartT"], "@%s.t" % an[0]["id"])
        self.assertFalse(calls(st, "K2_GetComponentLocation")); self.assertFalse(calls(st, "K2_GetComponentRotation"))

    def test_anchor_function(self):
        """CPose Anchor (pure): location (pelvis X, pelvis Y, floor), rotation = the yaw transform's rotation, scale 1."""
        a = self.f["CPose Anchor"]; g = a["graph"]; byid = {n["id"]: n for n in g["nodes"]}; self.assertTrue(a.get("pure"))
        self.assertEqual([p["name"] for p in a["inputs"]], ["pelvis", "floor", "yawt"]); self.assertEqual([p["name"] for p in a["outputs"]], ["t"])
        mt = calls(a, "MakeTransform"); self.assertEqual(len(mt), 1); mv = byid[mt[0]["in"]["Location"][1:].split(".")[0]]
        self.assertEqual((mv["function"], mv["in"]["Z"]), ("MakeVector", "@entry.floor"))
        bv = byid[mv["in"]["X"][1:].split(".")[0]]; self.assertEqual((bv["in"]["InVec"], mv["in"]["X"].split(".")[1], mv["in"]["Y"].split(".")[1]), ("@entry.pelvis", "X", "Y"))
        bt = byid[mt[0]["in"]["Rotation"][1:].split(".")[0]]; self.assertEqual((bt["function"], bt["in"]["InTransform"], mt[0]["in"]["Rotation"].split(".")[1]), ("BreakTransform", "@entry.yawt", "Rotation"))
        self.assertEqual(mt[0]["in"]["Scale"], "(X=1,Y=1,Z=1)")
        self.assertIn([mt[0]["id"] + ".ReturnValue", "return.t"], [list(l) for l in g["links"]])

    def test_load_has_no_rotator_literal(self):
        for n in calls(self.f["CPose Partner Load"], "MakeTransform"): self.assertNotIn("Rotation", n["in"])

    def test_reference_height_fallback_in_world_units(self):
        """An empty height track gets the reference pelvis height (component space) times the Body's world scale Z: recorded heights
        are world cm, and CPose Partner Frame divides by that scale (InverseTransformLocation against the Body)."""
        c = self.f["CPose Partner Cols"]; g = c["graph"]; byid = {n["id"]: n for n in g["nodes"]}
        sc = calls(c, "K2_GetComponentScale"); self.assertEqual(len(sc), 1)
        self.assertEqual(byid[sc[0]["in"]["self"][1:].split(".")[0]].get("var"), "Body")
        mul = [n for n in calls(c, "Multiply_FloatFloat") if "@inf.pz" in n["in"].values()]; self.assertEqual(len(mul), 1)
        adds = [n for n in calls(c, "Array_Add") if n["in"]["NewItem"] == "@%s.ReturnValue" % mul[0]["id"]]; self.assertEqual(len(adds), 1)
        self.assertFalse([n for n in calls(c, "Array_Add") if n["in"]["NewItem"] == "@inf.pz"])

    def test_placement_convention(self):
        """Offset = the partner's frame relative to Jodi's start frame (CPoseStartT); playback composes them (Offset x StartT), Offset
        blended linearly in place and the shortest way in rotation; the actor keeps its own scale (no SetActorTransform)."""
        pl = self.f["CPose Partner Place"]; g = pl["graph"]; byid = {n["id"]: n for n in g["nodes"]}
        self.assertTrue(pl.get("pure"))
        ct = calls(pl, "ComposeTransforms"); self.assertEqual(len(ct), 1)
        self.assertEqual(byid[ct[0]["in"]["B"][1:].split(".")[0]].get("var"), "CPoseStartT")
        self.assertEqual([n["in"]["bShortestPath"] for n in calls(pl, "RLerp")], ["true"]); self.assertTrue(calls(pl, "VLerp"))
        fr = self.f["CPose Partner Frame"]
        self.assertTrue(calls(fr, "K2_SetActorLocationAndRotation")); self.assertFalse(calls(fr, "K2_SetActorTransform"))
        self.assertEqual(len([n for n in fr["graph"]["nodes"] if n.get("function") == "CPose Partner Write"]), 1)

    def test_no_struct_copies_in_the_tick(self):
        for name in ("CPose Partner Frame", "CPose Partner Place", "CPose Partner Root", "CPose PSample"):
            g = self.f[name]["graph"]
            self.assertFalse(calls(self.f[name], "Map_Find"), name)
            self.assertFalse([n for n in g["nodes"] if n.get("kind") == "break" and n.get("struct", "").rsplit("/", 1)[-1] in ("S_JodiPose", "S_PosePartner")], name)
            self.assertFalse([n for n in g["nodes"] if n.get("kind") == "get" and n.get("var") in ("PoseSave", "Poses", "CPoseTmp")], name)
            self.assertFalse(calls(self.f[name], "GetAllActorsOfClass"), name)

    def test_switch_per_pose(self):
        w = self.f["CPose Partner Wanted"]; self.assertIn('"cposep:"', json.dumps(w)); self.assertTrue(calls(w, "Array_Contains"))
        t = self.f["Toggle CPose Partner"]; self.assertTrue(calls(t, "Save Settings") or [n for n in t["graph"]["nodes"] if n.get("function") == "Save Settings"])
        self.assertTrue([n for n in t["graph"]["nodes"] if n.get("function") == "CPose Partner End"])   # off while it runs: gone at once
        import gen_manager as gm
        self.assertIn(("CPosePartnerOff", "CPosePartnerOff", "copy", None), gm.SETTINGS)


if __name__ == "__main__":
    unittest.main()
