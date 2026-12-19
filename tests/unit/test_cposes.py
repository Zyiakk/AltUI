"""Custom poses (cposes.py): what the generated manager carries - the struct, the save game, the list functions."""
import json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(H, "..", "..", "assets")
sys.path.insert(0, os.path.join(ASSETS, "gen"))
import pose_bones as pb


def assets_of(f): return json.load(open(os.path.join(ASSETS, f)))["assets"]


def fn_graph(name):
    """The graph of a function; a scroll-keeping one (KEEP_SCROLL) has it in "<name> Body"."""
    for want in (name + " Body", name):
        for f in ("30_manager.json", "50_manager_ui.json"):
            for a in assets_of(f):
                for e in a.get("functions", []):
                    if e.get("name") == want and e.get("graph"): return e["graph"]
    raise AssertionError(name)


def nodes(g, **kw): return [n for n in g["nodes"] if all(n.get(k) == v for k, v in kw.items())]


class Data(unittest.TestCase):
    def test_struct_and_save(self):
        mgr = assets_of("30_manager.json")
        s = next(a for a in mgr if a.get("path") == "/Game/Mod/AltUI/S_JodiPose")
        self.assertEqual([m["name"] for m in s["members"]][:8], ["Name", "Bones", "Rot", "RootRot", "RootHeight", "GazeSide", "GazeUp", "HasGaze"])   # the new fields come behind (test_animated_struct_fields)
        sg = next(a for a in mgr if a.get("path") == "/Game/Mod/AltUI/SG_Poses")
        self.assertEqual(sg["parent"], "/Script/Engine.SaveGame"); self.assertEqual([v["name"] for v in sg["variables"]], ["Poses"])

    def test_animated_struct_fields(self):
        """Animated poses (spec 2026-12-11): the old 8 fields stay in front, the new ones are appended; two small structs."""
        mgr = assets_of("30_manager.json")
        def names(path): return [m["name"] for m in next(a for a in mgr if a.get("path") == path)["members"]]
        self.assertEqual(names("/Game/Mod/AltUI/S_JodiPose"), ["Name", "Bones", "Rot", "RootRot", "RootHeight", "GazeSide", "GazeUp", "HasGaze",
                         "Frames", "Rate", "Loop", "RootRots", "RootHeights", "RootShift", "Props", "Partner"])
        self.assertEqual(names("/Game/Mod/AltUI/S_PoseProp"), ["Mesh", "Bone", "Rel"])
        self.assertEqual(names("/Game/Mod/AltUI/S_PosePartner"), ["Kind", "Meshes", "Props", "Bones", "Rot", "RootRots", "RootHeights", "Offset"])

    def test_cpose_check_signature(self):
        for a in assets_of("30_manager.json") + assets_of("50_manager_ui.json"):
            for f in a.get("functions", []):
                if f.get("name") == "CPose Check":
                    self.assertEqual([p["name"] for p in f["inputs"]], ["pose"]); self.assertEqual([p["name"] for p in f["outputs"]], ["code"]); return
        self.fail("CPose Check missing")

    def test_check_order_and_numbers(self):
        """The Blueprint follows animpose.validate: the branches run in its order (1, partner 1, 2, 3, 4, 5), each sets its code and returns."""
        import animpose
        g = fn_graph("CPose Check"); byid = {n["id"]: n for n in g["nodes"]}
        codes = []
        for c in g["exec"]:
            if len(c) == 3 and c[0].startswith("b") and c[1].startswith("set_"): codes.append((c[0], int(byid[c[1]]["in"]["CPoseChk"]), c[2]))
        self.assertEqual([b for b, _, _ in codes], ["b1", "b1p", "b2", "b3", "b4", "b5"])
        self.assertEqual([k for _, k, _ in codes], [1, 1, 2, 3, 4, 5]); self.assertTrue(all(r == "return" for _, _, r in codes))
        nxt = {c[0]: c[1] for c in g["exec"] if len(c) == 2}
        seq = ["b1", "b1p", "b2", "b3", "b4", "b5"]
        for x, y in zip(seq, seq[1:]): self.assertEqual(nxt.get(x + ":else"), y)
        self.assertEqual(nxt.get("b5:else"), "return")
        self.assertIn(str(animpose.MAX_SECONDS), json.dumps(g))

    def test_store_animated_unfiltered(self):
        g = fn_graph("Store Custom Pose")
        self.assertEqual(len(nodes(g, kind="branch", id="banim")), 1)
        ch = next(c for c in g["exec"] if "banim" in c)
        self.assertEqual(ch[ch.index("banim") + 1], "sab")   # Frames > 1: Bones and Rot copied whole, no filter loop

    def test_store_and_rename_keep_animation(self):
        for name in ("Store Custom Pose", "Rename Custom Pose"):
            mk = nodes(fn_graph(name), kind="make", struct="/Game/Mod/AltUI/S_JodiPose")
            self.assertEqual(len(mk), 1)
            for f in ("Frames", "Rate", "Loop", "RootRots", "RootHeights", "RootShift", "Props", "Partner"): self.assertIn(f, mk[0]["in"], name + f)

    def test_list_functions(self):
        for name in ("Load Pose Save", "Save Pose Save", "CPose Index", "Store Custom Pose", "Rename Custom Pose", "Delete Custom Pose", "Unique CPose Name"):
            g = fn_graph(name)
            self.assertFalse(nodes(g, kind="return_new"), name)   # one exit per graph: every branch runs into the one "return"

    def test_store_keeps_only_pose_bones(self):
        g = fn_graph("Store Custom Pose")
        arr = nodes(g, kind="make_array"); self.assertEqual(len(arr), 1); self.assertEqual(arr[0]["count"], len(pb.BONE_NAMES))
        lits = {n["id"]: n for n in g["nodes"]}
        names = [lits[v.lstrip("@").split(".")[0]]["in"]["Value"] for k, v in sorted(arr[0]["in"].items(), key=lambda kv: int(kv[0][1:-1]))]
        self.assertEqual(names, pb.BONE_NAMES)
        self.assertEqual(len(nodes(g, function="Array_Contains")), 1)
        self.assertTrue(nodes(g, function="EqualEqual_StriStri") == [] and nodes(g, function="EqualEqual_StrStr") == [])   # the name search is CPose Index
        self.assertEqual(len(nodes(fn_graph("CPose Index"), function="EqualEqual_StriStri")), 1)   # case does not matter

    def test_slot_is_a_variable(self):
        """The slot comes from CPoseSlot (default AltUI_Poses): the editor test works in a slot of its own."""
        mgr = next(a for a in assets_of("50_manager_ui.json") if a.get("path") == "/Game/Mod/AltUI/BP_AltUIManager")
        v = next(v for v in mgr["variables"] if v["name"] == "CPoseSlot"); self.assertEqual(v["default"], "AltUI_Poses")
        for name in ("Load Pose Save", "Save Pose Save"):
            for n in nodes(fn_graph(name), kind="call"):
                if "SlotName" in n.get("in", {}): self.assertTrue(n["in"]["SlotName"].startswith("@"), name)


class TakeOver(unittest.TestCase):
    """Ragdolls tab: "use for Jodi" on a Jodi copy's row and in the menu of a saved Jodi pose chip."""
    def test_row_link(self):
        g = fn_graph("Rebuild Ragdolls")
        self.assertTrue([n for n in g["nodes"] if "RagPoseTake" in json.dumps(n.get("in", {}))])
        b = next(n for n in g["nodes"] if n["id"] == "pzjb")   # only on a Jodi copy
        self.assertTrue(any(c[:2] == ["pzjb:else", "pzmb"] for c in g["exec"]), b)

    def test_action_and_menu(self):
        self.assertEqual(len(nodes(fn_graph("Ragdoll Action"), function="Take Figure Pose")), 1)
        m = fn_graph("SubTab Context")
        self.assertTrue([n for n in m["nodes"] if "CPoseTakeRag" in json.dumps(n.get("in", {}))])
        self.assertFalse([n for n in m["nodes"] if "RagPoseTake" in json.dumps(n.get("in", {}))])   # that id is the figure row's (Ragdoll Action)
        self.assertEqual(len(nodes(m, function="Jodi Rag Pose Chip")), 1)
        act = fn_graph("On Menu Action"); t = nodes(act, function="Take Rag Pose"); self.assertEqual(len(t), 1)
        self.assertEqual(t[0]["in"]["name"].split(".")[-1], "ContextItem")   # the chip right-clicked
        # the table entry that calls it is reached by the menu id: "CPoseTakeRag" == entry.name, its branch runs into the call
        eq = [n for n in nodes(act, function="EqualEqual_NameName") if n["in"].get("A") == "@entry.name" and n["in"].get("B") == "CPoseTakeRag"]
        self.assertEqual(len(eq), 1)
        br = next(n["id"] for n in act["nodes"] if n.get("kind") == "branch" and n.get("in", {}).get("Condition", "").startswith("@%s." % eq[0]["id"]))
        self.assertTrue(any([br, t[0]["id"]] == c[k:k + 2] for c in act["exec"] for k in range(len(c) - 1)), br)

    def test_menu_ids_not_caught_by_a_prefix(self):
        """ui-test-221 1.4: the chip menu's "use for Jodi" had the id "RagPoseTake" - On Menu Action hands every name starting
        with "Rag" to Ragdoll Action before its table, so Take Rag Pose never ran. No table id may start with a prefix
        On Menu Action tests on the name, except the prefixes whose branch goes on into the table either way."""
        passthrough = {"Light"}   # Close Light Menu or not, both go on (blmp / blmp:else -> bscn)
        act = fn_graph("On Menu Action")
        pre = [(n["in"]["InPrefix"], n["in"].get("SearchCase")) for n in nodes(act, function="StartsWith") if not str(n["in"].get("InPrefix", "@")).startswith("@")]
        ids = [n["in"]["B"] for n in nodes(act, function="EqualEqual_NameName") if n["in"].get("A") == "@entry.name" and not str(n["in"].get("B", "@")).startswith("@")]
        bad = [(a, p) for a in ids for p, case in pre if p not in passthrough
               and (a.startswith(p) if case == "CaseSensitive" else a.lower().startswith(p.lower()))]
        self.assertEqual(bad, [])
        self.assertIn("CPoseTakeRag", ids)

    def test_no_name_gets_a_default(self):
        """A click without a name typed did nothing, silently (play test 2026-11-23): now "Pose", "Pose 2" ..."""
        g = fn_graph("Take Figure Pose"); u = nodes(g, function="Unique CPose Name")
        self.assertEqual(len(u), 1); self.assertEqual(u[0]["in"]["name"], "Pose")
        self.assertEqual(g["exec"], [["entry", "bvi", "bj", "bemp", "un", "sn1", "pd", "st", "nt"], ["bemp:else", "sn2", "pd"]])
        self.assertEqual(next(n for n in g["nodes"] if n["id"] == "nt")["in"]["name"], "@gnm2.CPoseName")   # the notice names what was stored

    def test_only_jodi(self):
        for name in ("Take Figure Pose", "Jodi Rag Pose Chip"):
            eq = nodes(fn_graph(name), function="EqualEqual_StriStri"); self.assertEqual(len(eq), 1, name); self.assertEqual(eq[0]["in"]["B"], "Jodi")

    def test_texts(self):
        import strings as st
        for k in ("Rag_PoseTake", "Menu_PoseTake", "Msg_PoseTaken", "Msg_PoseTakenReplaced"):
            self.assertEqual(len(st.STRINGS[k]), len(st.LANGS), k); self.assertTrue(all(st.STRINGS[k]), k)
        for k in ("Msg_PoseTaken", "Msg_PoseTakenReplaced"): self.assertTrue(all("%s" in t for t in st.STRINGS[k]), k)

def calls(g, fn_name): return nodes(g, function=fn_name)


def game_dt_feeds(test, g, clock):
    """The clock variable `clock` adds game time: entry.dt / the manager's own CustomTimeDilation (Time Tick sets it to 1/dilation while
    AltUI's slow motion or time stop is on, so the manager's raw dt is real time)."""
    byid = {n["id"]: n for n in g["nodes"]}
    tdc = [n for n in nodes(g, kind="get") if n.get("var") == "CustomTimeDilation" and n.get("class") == "/Script/Engine.Actor"]
    test.assertEqual(len(tdc), 1, clock)
    test.assertTrue([a for a, b in g.get("links", []) if b == tdc[0]["id"] + ".self" and byid[a.split(".")[0]]["kind"] == "self"], clock)   # the manager's own
    sets = [n for n in nodes(g, kind="set") if n.get("var") == clock]; test.assertEqual(len(sets), 1, clock)
    add = byid[sets[0]["in"][clock][1:].split(".")[0]]; test.assertEqual(add.get("function"), "Add_FloatFloat")
    dv = [byid[v[1:].split(".")[0]] for v in add["in"].values() if v.startswith("@") and byid[v[1:].split(".")[0]].get("function") == "Divide_FloatFloat"]
    test.assertEqual(len(dv), 1, clock); test.assertEqual(dv[0]["in"], {"A": "@entry.dt", "B": "@%s.CustomTimeDilation" % tdc[0]["id"]})


class Play(unittest.TestCase):
    """Playing a custom pose on Jodi: written into ABP_BodyScale, blended by APose, Jodi held, ended like a pose of the game."""
    def test_write_sets_every_pose_variable(self):
        g = fn_graph("CPose Write Pose")
        sets = {n["var"] for n in nodes(g, kind="set") if n.get("class") == "/Game/Mod/AltUI/ABP_BodyScale"}
        self.assertEqual(sets, {n for n, _, _ in pb.ABP_VARS} - {pb.ALPHA})   # the alpha is the tick's
        self.assertEqual(len(calls(g, "SnapshotPose")), 1); self.assertEqual(len(calls(g, "CPose Fill Map")), 1)
        self.assertEqual(sorted(n["in"]["MorphTargetName"] for n in calls(g, "SetMorphTarget")), ["Face_Eye2Down", "Face_Eye2Left", "Face_Eye2Right", "Face_Eye2Up"])
        self.assertFalse(calls(g, "LineTraceSingle"))   # the floor is the lower end of Jodi's capsule
        self.assertEqual(len(calls(g, "GetScaledCapsuleHalfHeight")), 1)
        for n in calls(g, "MakeRotator") + calls(g, "MakeTransform"):   # no rotator literal other than zero (BPGen drops them)
            for k, v in n["in"].items(): self.assertFalse(isinstance(v, str) and v.startswith("(P="), n)

    def test_start(self):
        g = fn_graph("Start Custom Pose")
        hw = calls(g, "Holster Weapon"); self.assertEqual(len(hw), 1); self.assertEqual(hw[0]["in"]["immediately"], "true")
        fo = calls(g, "Turn Off Flashlight Immediately"); self.assertEqual(len(fo), 1); self.assertEqual(fo[0]["in"]["use flashlight"], "false")
        ign = calls(g, "SetIgnoreMoveInput"); self.assertEqual(len(ign), 1); self.assertEqual(ign[0]["in"]["bNewMoveInput"], "true")
        self.assertTrue(any(c[:2] == ["bh:else", "ign"] for c in g["exec"]))   # only when the input is not held yet: once per pose
        for f in ("End Idle Pose", "Stop Pose Now", "CPose Write Pose", "Refresh Pose Marks", "Is Alive ?"): self.assertEqual(len(calls(g, f)), 1, f)

    def test_finish_gives_the_input_back_once(self):
        g = fn_graph("CPose Finish")
        ign = calls(g, "SetIgnoreMoveInput"); self.assertEqual(len(ign), 1); self.assertEqual(ign[0]["in"]["bNewMoveInput"], "false")
        self.assertTrue(any(c[:2] == ["bh:else", "sc"] for c in g["exec"]))
        self.assertEqual(len(calls(g, "Apply Face")), 1)   # the gaze back to the Face tab's values

    def test_tick_watches_use_and_jump(self):
        g = fn_graph("Custom Pose Tick")
        self.assertEqual([n["in"]["InActionName"] for n in calls(g, "GetActionMappingByName")],
                         ["Use", "Gamepad_Use", "Jump", "Gamepad_Jump", "ToggleWeapon", "Flashlight"])
        self.assertEqual(len(calls(g, "WasInputKeyJustPressed")), 6); self.assertEqual(len(calls(g, "Stop Custom Pose")), 6)
        self.assertEqual(len(calls(g, "Abort Custom Pose")), 2); self.assertEqual(len(calls(g, "CPose Finish")), 1)
        a = [n for n in nodes(g, kind="set") if n.get("var") == "APose"]; self.assertEqual(len(a), 1)
        d = calls(g, "Divide_FloatFloat"); self.assertEqual(d[0]["in"]["B"], "0.4")

    def test_weapon_and_flashlight_end_it_in_the_normal_camera(self):
        """ui-test-232 3.2 (owner, 2026-12-16): drawing the weapon or the flashlight did not end a custom pose. Their keys end it now,
        but only with CamMode 0 (F takes the photo in photo mode; the free camera reads keys itself)."""
        g = fn_graph("Custom Pose Tick"); byid = {n["id"]: n for n in g["nodes"]}
        cm = [n for n in nodes(g, kind="get") if n.get("var") == "CamMode" and n["id"] == "acm"]; self.assertEqual(len(cm), 1)
        self.assertEqual(byid["anc"]["in"], {"A": "@acm.CamMode", "B": "0"})
        for i in (4, 5):
            self.assertEqual(byid["ja%d" % i]["in"], {"A": "@jp%d.ReturnValue" % i, "B": "@anc.ReturnValue"})
            self.assertEqual(byid["bj%d" % i]["in"]["Condition"] if "Condition" in byid["bj%d" % i].get("in", {}) else byid["bj%d" % i].get("cond"),
                             "@ja%d.ReturnValue" % i)
        for i in range(4): self.assertNotIn("ja%d" % i, byid)

    def test_tick_keeps_her_held(self):
        """ui-test-232 3.1 (2026-12-15): she walked off during an animated pose. While CPoseHeld the tick sets the move input ignored
        again whenever the controller does not ignore it (any pose, still or animated); the keys are watched after that either way."""
        g = fn_graph("Custom Pose Tick")
        self.assertEqual(len(calls(g, "IsMoveInputIgnored")), 1)
        ign = calls(g, "SetIgnoreMoveInput"); self.assertEqual(len(ign), 1); self.assertEqual(ign[0]["in"]["bNewMoveInput"], "true")
        ex = [list(c[i:i + 2]) for c in g["exec"] for i in range(len(c) - 1)]
        for pair in (["bok", "hbh"], ["hbi:else", "hset"], ["hset", "bpo"], ["hbh:else", "bpo"], ["hbv:else", "bpo"], ["hbi", "bpo"], ["bpo", "anb"]):
            self.assertIn(pair, ex)

    def test_hooks_into_the_manager(self):
        cam = fn_graph("Cam Tick"); self.assertEqual(len(calls(cam, "Custom Pose Tick")), 1)
        self.assertTrue(all("cpkt" in c for c in cam["exec"] if c[:2] == ["entry", "pz"]))   # every camera mode
        self.assertEqual(len(calls(fn_graph("Stop Pose Now"), "Stop Custom Pose")), 1)
        self.assertEqual(len(calls(fn_graph("Delete Custom Pose"), "Abort Custom Pose")), 1)
        idle = fn_graph("Idle Pose Tick"); self.assertTrue([n for n in nodes(idle, kind="get") if n.get("var") == "CPose"])

    def test_foot_ik_off_while_held(self):
        fik = next(a for a in assets_of("45_footik.json") if a.get("path", "").endswith("BP_AltUIFootIK"))
        txt = json.dumps(fik); self.assertIn("CPoseHeld", txt)
        mgr = next(a for a in assets_of("30_manager.json") if a.get("path") == "/Game/Mod/AltUI/BP_AltUIManager")
        self.assertTrue([v for v in mgr["variables"] if v["name"] == "CPoseHeld"])   # known before the driver compiles

    def test_jodi_stub(self):
        txt = json.dumps(assets_of("10_stubs.json"))
        self.assertIn('"Holster Weapon"', txt); self.assertIn('"Turn Off Flashlight Immediately"', txt)

class AnimPlay(unittest.TestCase):
    """Animated poses (spec 2026-12-11): played in the manager tick from manager variables filled once at the start."""
    TICK_FNS = ("Custom Pose Tick", "CPose Anim Write", "CPose Frame Pos", "CPose Sample")

    def test_anim_write_sets_every_pose_bone_once(self):
        g = fn_graph("CPose Anim Write")
        sets = [n["var"] for n in nodes(g, kind="set") if n.get("class") == "/Game/Mod/AltUI/ABP_BodyScale"]
        for b in pb.BONE_NAMES[1:]: self.assertEqual(sets.count(pb.var_name(b)), 1, b)
        self.assertEqual(sets.count(pb.var_name("pelvis")), 1); self.assertEqual(sets.count(pb.PELVIS_VAR), 1)
        self.assertNotIn(pb.ALPHA, sets)   # the alpha stays the tick's
        self.assertEqual(len(calls(g, "CPose Sample")), len(pb.BONE_NAMES) - 1)   # one fixed block per pose bone, no loop over names
        self.assertFalse(nodes(g, kind="foreach"))

    def test_sample_is_shortest_path(self):
        g = fn_graph("CPose Sample"); rl = calls(g, "RLerp"); self.assertEqual(len(rl), 1); self.assertEqual(rl[0]["in"]["bShortestPath"], "true")
        for name in ("CPose Sample", "CPose Frame Pos"):
            f = next(f for a in assets_of("50_manager_ui.json") for f in a.get("functions", []) if f.get("name") == name); self.assertTrue(f.get("pure"), name)

    def test_load_columns_case_insensitive(self):
        g = fn_graph("CPose Anim Load")
        self.assertTrue(calls(g, "EqualEqual_NameName")); self.assertFalse(calls(g, "EqualEqual_StrStr"))
        arr = [n for n in nodes(g, kind="make_array") if n.get("count") == len(pb.BONE_NAMES) - 1]; self.assertEqual(len(arr), 1)   # the columns follow BONE_NAMES[1:]

    def test_tick_writes_only_behind_frames(self):
        g = fn_graph("Custom Pose Tick"); byid = {n["id"]: n for n in g["nodes"]}
        aw = [n["id"] for n in calls(g, "CPose Anim Write")]; self.assertEqual(len(aw), 1)
        gets = {n["id"] for n in nodes(g, kind="get") if n.get("var") == "CPoseFrames"}; self.assertTrue(gets)
        def reads_frames(nid, seen=()):
            n = byid.get(nid)
            if not n or nid in seen: return False
            if nid in gets: return True
            return any(isinstance(v, str) and v.startswith("@") and reads_frames(v[1:].split(".")[0], seen + (nid,)) for v in n.get("in", {}).values())
        guards = {n["id"] for n in nodes(g, kind="branch") if reads_frames(n["id"])}; self.assertTrue(guards)
        edges = []   # (node, out pin, next node): "x" -> "y" is x's then, "x:else" -> "y" its else
        for c in g["exec"]:
            for x, y in zip(c, c[1:]): edges.append((x.split(":")[0], x.split(":")[1] if ":" in x else "then", y.split(":")[0]))
        def reach(block):
            seen, todo = set(), ["entry"]
            while todo:
                x = todo.pop()
                if x in seen: continue
                seen.add(x); todo += [y for n, p, y in edges if n == x and not (n in block and p == "then")]
            return seen
        self.assertIn(aw[0], reach(set())); self.assertNotIn(aw[0], reach(guards))

    def test_pose_clock_in_game_time(self):
        """Review 2026-12-12: the pose clock runs in game time (AltUI's slow motion / time stop slow it), the fade stays on real dt."""
        g = fn_graph("Custom Pose Tick"); game_dt_feeds(self, g, "CPoseTime")
        self.assertEqual(calls(g, "Divide_FloatFloat")[0]["in"], {"A": "@entry.dt", "B": "0.4"})

    def test_no_struct_copies_in_the_tick(self):
        for name in self.TICK_FNS:
            g = fn_graph(name)
            self.assertFalse(calls(g, "Map_Find"), name)
            self.assertFalse([n for n in nodes(g, kind="break") if n.get("struct") == "/Game/Mod/AltUI/S_JodiPose"], name)
            self.assertFalse([n for n in nodes(g, kind="get") if n.get("var") in ("PoseSave", "Poses", "CPoseTmp")], name)

    def test_start_and_finish(self):
        st = fn_graph("Start Custom Pose")
        for f in ("CPose Anim Load", "CPose Anim Write", "CPose Anim Clear"): self.assertEqual(len(calls(st, f)), 1, f)
        self.assertTrue(any(c[:2] == ["bani:else", "sf0"] for c in st["exec"]))   # a still pose lets an animated one's recording go
        self.assertEqual(len(calls(fn_graph("CPose Finish"), "CPose Anim Clear")), 1)
        cl = fn_graph("CPose Anim Clear")
        cleared = {next(m["var"] for m in cl["nodes"] if m["id"] == n["in"]["TargetArray"][1:].split(".")[0]) for n in calls(cl, "Array_Clear")}
        self.assertEqual(cleared, {"CPoseRots", "CPoseCols", "CPoseRootRots", "CPoseRootHeights", "CPoseRootShift", "CPoseRecBones"})
        self.assertTrue([n for n in nodes(cl, kind="set") if n.get("var") == "CPoseFrames" and n["in"]["CPoseFrames"] == "0"])

    def test_props_on_jodi(self):
        """Props (Task 4): Start attaches them after writing (an earlier set removed first), Finish removes them; a missing asset is skipped."""
        st = fn_graph("Start Custom Pose")
        self.assertEqual(len(calls(st, "Attach Pose Props")), 1); self.assertEqual(len(calls(st, "Remove Pose Props")), 1)
        self.assertTrue([n for n in nodes(st, kind="set") if n.get("var") == "CPosePropComps"])
        fin = fn_graph("CPose Finish"); self.assertEqual(len(calls(fin, "Remove Pose Props")), 1)
        self.assertTrue([n for n in calls(fin, "Array_Clear") if any(m["id"] == n["in"]["TargetArray"][1:].split(".")[0] and m.get("var") == "CPosePropComps" for m in fin["nodes"])])
        at = fn_graph("Attach Pose Props")
        self.assertEqual(len(calls(at, "LoadAsset_Blocking")), 1); self.assertEqual(len(calls(at, "IsValid")), 2)
        mk = calls(at, "AddComponentByClass")[0]["id"]
        self.assertTrue([c for c in at["exec"] if c[0] == "bvs" and c[1] == mk], at["exec"])   # the creation sits behind the IsValid branch
        self.assertEqual([n["in"]["NewType"] for n in calls(at, "SetCollisionEnabled")], ["NoCollision"])
        att = calls(at, "K2_AttachToComponent"); self.assertEqual(len(att), 1)
        self.assertEqual({att[0]["in"][k] for k in ("LocationRule", "RotationRule", "ScaleRule")}, {"SnapToTarget"})
        self.assertEqual(len(calls(at, "K2_SetRelativeTransform")), 1)
        self.assertEqual(len(calls(fn_graph("Remove Pose Props"), "K2_DestroyComponent")), 1)
        self.assertEqual([n["in"]["NewMobility"] for n in calls(at, "SetMobility")], ["Movable"])
        self.assertTrue([c for c in at["exec"] if c[0] == "bvs" and c[1] == mk and c[2] == "mob"], at["exec"])   # right after creation
        self.assertTrue([c for c in at["exec"] if c[0] == "bt:else" and c[1] == "return"], at["exec"])   # an invalid target returns the empty list
        self.assertEqual(len(calls(at, "ParseIntoArray")), 1); self.assertEqual(len(calls(at, "SelectString")), 1)   # a bare package path gets its object name
        order = next(c for c in st["exec"] if "rpp" in c); self.assertEqual(order[order.index("rpp"):order.index("rpp") + 3], ["rpp", "app", "spc"])   # remove old, attach, store

    def test_prop_without_mesh_is_not_loaded(self):
        """Review 2026-12-12: a prop whose Mesh string is empty is skipped before LoadAsset_Blocking (no error/ensure in the game's log)."""
        at = fn_graph("Attach Pose Props"); byid = {n["id"]: n for n in at["nodes"]}
        em = calls(at, "IsEmpty"); self.assertEqual(len(em), 1); self.assertEqual(em[0]["in"]["InString"], "@bp.Mesh")
        br = [n for n in nodes(at, kind="branch") if n["in"]["Condition"] == "@%s.ReturnValue" % em[0]["id"]]; self.assertEqual(len(br), 1)
        lp = calls(at, "LoadAsset_Blocking")[0]["id"]
        self.assertTrue([c for c in at["exec"] if br[0]["id"] + ":else" in c and c[c.index(br[0]["id"] + ":else") + 1] == lp], at["exec"])   # only a non-empty one loads
        self.assertFalse([c for c in at["exec"] if "fe" in c and c.index("fe") + 1 < len(c) and c[c.index("fe") + 1] == lp], at["exec"])

    def test_pose_copied_once(self):
        """Review 2026-12-11: a pure Array_Get of PoseSave.Poses copies the whole pose (an animated one's recording too) for every
        reader and loop step - Fill Map, Write Pose, Anim Load and Start read the pose only from CPoseTmp, set once in the exec chain."""
        for name in ("CPose Fill Map", "CPose Write Pose", "CPose Anim Load", "Start Custom Pose"):
            g = fn_graph(name); byid = {n["id"]: n for n in g["nodes"]}
            for b in [n for n in nodes(g, kind="break") if n.get("struct") == "/Game/Mod/AltUI/S_JodiPose"]:
                src = byid[next(iter(b["in"].values()))[1:].split(".")[0]]
                self.assertEqual((src["kind"], src.get("var")), ("get", "CPoseTmp"), name)
            for fe in nodes(g, kind="foreach"):
                src = byid.get(fe["in"]["Array"][1:].split(".")[0], {})
                self.assertNotEqual(src.get("function"), "Array_Get", name)
            gets = [n for n in calls(g, "Array_Get") if "Poses" in n["in"]["TargetArray"]]
            for n in gets: self.assertTrue([s for s in nodes(g, kind="set") if s.get("var") == "CPoseTmp" and s["in"]["CPoseTmp"] == "@%s.Item" % n["id"]], name)

    def test_frame_pos_clamps_the_wrap(self):
        g = fn_graph("CPose Frame Pos"); mins = calls(g, "Min")
        self.assertTrue([n for n in mins if n["in"]["A"] == "@il0.ReturnValue" and n["in"]["B"] == "@last.ReturnValue"])

    def test_write_pose_keeps_the_start_frame(self):
        sets = {n["var"] for n in nodes(fn_graph("CPose Write Pose"), kind="set")}
        self.assertTrue({"CPoseYawT", "CPoseFloorZ", "CPoseStartPelvis"} <= sets)

class Tab(unittest.TestCase):
    """Poses tab: chip Custom, the custom poses' tiles, their click and menu."""
    def test_sidebar_entry_no_chip(self):
        """Play test 2026-11-23: no chip - an entry "Custom" in the sidebar under "Posture"."""
        pg = fn_graph("Pose Groups"); self.assertEqual(len(calls(pg, "CPose Any Hidden")), 1)
        self.assertNotIn("AltUI_Custom", json.dumps(pg)); self.assertNotIn("AltUI_Custom", json.dumps(fn_graph("Sort Chips"))); self.assertNotIn("Lbl_PoseCustom", json.dumps(fn_graph("Look Chip Caption")))
        self.assertEqual(len(calls(fn_graph("Count Pose Cats"), "CPose Count Cats")), 1)
        cats = fn_graph("Rebuild Pose Cats"); init = [n for n in cats["nodes"] if n.get("function") == "Init" and n.get("in", {}).get("slot") == "AltUI_Custom"]; self.assertEqual(len(init), 1)
        self.assertTrue([n for n in calls(cats, "Pose Cat Count") if n["in"]["cat"] == "AltUI_Custom"])
        bump = [n["in"]["key"] for n in calls(fn_graph("CPose Count Cats"), "Bump Pose Count")]; self.assertEqual(sorted(bump), ["All", "AltUI_Custom"])
        rt = fn_graph("CPose Refresh Tab"); self.assertEqual(len(calls(rt, "Rebuild Pose Cats")), 1)

    def test_no_pose_tile_off_while_custom(self):
        """Play test 2026-11-23: "No pose" stayed marked while a custom pose ran."""
        for name in ("Refresh Pose Marks", "Rebuild Poses"):
            g = fn_graph(name); self.assertTrue([n for n in calls(g, "IsEmpty") if "CPose" in json.dumps(n["in"])], name)

    def test_delete_asks_in_a_fresh_menu(self):
        """Play test 2026-11-23: the second menu never showed (the widget of the menu just clicked cannot be put on screen again)."""
        g = fn_graph("Ask Delete CPose"); self.assertNotIn("IsValid", [n.get("function") for n in g["nodes"]])
        self.assertTrue([n for n in g["nodes"] if n.get("function") == "Init" and n.get("in", {}).get("action") == "CPoseDeleteYes"])
        self.assertEqual(len(calls(g, "AddToViewport")), 1)

    def test_tiles(self):
        rp = fn_graph("Rebuild Poses"); self.assertEqual(len(calls(rp, "Add Custom Pose Fav Tiles")), 1); self.assertEqual(len(calls(rp, "Add Custom Pose Tiles")), 1)
        for name, add in (("Add Custom Pose Fav Tiles", "Add Pose Fav"), ("Add Custom Pose Tiles", "Add Pose")):
            g = fn_graph(name); self.assertEqual(len(calls(g, add)), 1, name)
            init = calls(g, "Init"); self.assertEqual(len(init), 1); self.assertTrue(init[0]["in"]["dim"].startswith("@"))   # dim on a body that is not converted
            self.assertEqual(len([n for n in g["nodes"] if n.get("in", {}).get("key") == "Tip_ConvertedOnly" or "Tip_ConvertedOnly" in json.dumps(n.get("in", {}))]), 1, name)
            self.assertTrue(any(c[-1] == "return" for c in g["exec"]), name)   # count: the caller adds it to its own counter (no Tmp variable shared across the call)
            self.assertFalse([n for n in nodes(g, kind="set") if n.get("var", "").startswith("Tmp")], name)
        for name in ("Add Custom Pose Fav Tiles", "Add Custom Pose Tiles"):   # animated mark + tooltip with the length: only Frames > 1, Rate <= 0 never divides
            g = fn_graph(name); sam = calls(g, "Set Anim Mark"); self.assertEqual(len(sam), 1, name)
            gt = [n for n in calls(g, "Greater_IntInt") if n["in"].get("A", "").endswith(".Frames") and n["in"].get("B") == "1"]; self.assertTrue(gt, name)
            self.assertIn("Tip_CPoseAnim", json.dumps(g)); self.assertTrue(calls(g, "Divide_FloatFloat")); self.assertTrue(calls(g, "Max")); self.assertTrue(calls(g, "Greater_FloatFloat"), name)
            self.assertEqual(calls(g, "Conv_FloatToText")[0]["in"]["MaximumFractionalDigits"], "1")
        marks = fn_graph("Refresh Pose Marks"); self.assertTrue([n for n in nodes(marks, kind="get") if n.get("var") == "CPose"])

    def test_click_and_menu(self):
        pc = fn_graph("Pose Clicked"); self.assertEqual(len(calls(pc, "Custom Pose Clicked")), 1)
        self.assertTrue(any(c[:4] == ["entry", "b", "bcpz", "cpcl"] for c in pc["exec"]))   # before the playlists and the table rows
        g = fn_graph("Custom Pose Clicked"); self.assertEqual(len(calls(g, "Start Custom Pose")), 1); self.assertEqual(len(calls(g, "Stop Custom Pose")), 1)
        self.assertEqual(len(calls(fn_graph("On Item Context"), "Pose Tile Context")), 1)
        menu = json.dumps(fn_graph("On CPose Context"))
        for act in ("CPoseFav", "CPoseHide", "CPoseRename", "CPoseDelete"): self.assertIn(act, menu)
        act = fn_graph("On Menu Action")
        for f in ("Toggle CPose Favorite", "Toggle CPose Hidden", "Ask Rename CPose", "Ask Delete CPose", "Delete CPose Tile"): self.assertEqual(len(calls(act, f)), 1, f)
        self.assertEqual(len(calls(fn_graph("Finish Item Rename"), "CPose Finish Rename")), 1)
        self.assertIn("CPoseDeleteYes", json.dumps(fn_graph("Ask Delete CPose")))

    def test_texts(self):
        import strings as st
        for k in ("Lbl_PoseCustom", "Tip_CPose", "Tip_CPoseAnim", "Msg_CPoseNameTaken"): self.assertEqual(len(st.STRINGS[k]), len(st.LANGS), k)

class Share(unittest.TestCase):
    """Sharing as JSON: kind "pose"."""
    def test_format(self):
        import share_format as sf
        self.assertIn("pose", sf.KINDS); self.assertTrue({"rot", "rots"} <= set(sf.VALUE_TYPES))
        s = next(a for a in assets_of("30_manager.json") if a.get("path") == "/Game/Mod/AltUI/S_JodiPose")
        self.assertEqual([f for f, _ in sf.JPOSE_SCHEMA], [m["name"] for m in s["members"] if m["name"] != "Name"])   # every field, the animated ones included
        self.assertEqual(sf.encode({"R": sf.rot(1.234567, -90.0, 0.004)}), '{"R":[1.23,-90.0,0.0]}')
        self.assertEqual(sf.encode(sf.rot(-0.001, 359.996, 12.5)), "[0.0,360.0,12.5]")

    def test_rotator_primitives(self):
        w = fn_graph("Sh W Rot"); self.assertEqual(len(calls(w, "Round")), 3)
        self.assertEqual({n["in"]["B"] for n in calls(w, "Multiply_FloatFloat") + calls(w, "Divide_FloatFloat")}, {"100.0"})
        r = fn_graph("Sh R Rot"); self.assertEqual(len(calls(r, "Sh R Num")), 3); self.assertEqual(len(calls(r, "MakeRotator")), 1)
        mk = calls(r, "MakeRotator")[0]["in"]; self.assertEqual((mk["Pitch"], mk["Yaw"], mk["Roll"]), ("@rPitch.n", "@rYaw.n", "@rRoll.n"))   # the text's order: pitch, yaw, roll

    def test_writer_and_reader(self):
        import share_format as sf
        w = fn_graph("Sh W JPose"); self.assertEqual([n["in"]["k"] for n in calls(w, "Sh W Key")], [f for f, _ in sf.JPOSE_SCHEMA])
        self.assertEqual((len(calls(w, "Sh W Rot")), len(calls(w, "Sh W Rots"))), (1, 2))   # RootRot; Rot and RootRots written as whole lists
        self.assertEqual(len(calls(w, "Sh W Partner Opt")), 1); self.assertEqual(len(calls(w, "Sh W Int")), 1)   # Frames as a whole number
        r = fn_graph("Sh R JPose"); self.assertEqual(len(calls(r, "Sh R Rot")), 3)   # RootRot, the elements of Rot and RootRots
        self.assertEqual(len(calls(r, "Sh R Bulk Rots")), 2); self.assertEqual(len(calls(r, "Sh R Bulk Vecs")), 1); self.assertEqual(len(calls(r, "Sh R Partner")), 1)
        self.assertEqual(len(calls(fn_graph("Share Read Entry"), "Sh R JPose")), 1)

    def test_export_and_import(self):
        import share_format as sf
        self.assertEqual(len(calls(fn_graph("Share Add Pose"), "Sh W JPose")), 1)
        self.assertEqual(len(calls(fn_graph("Share Export Pose"), "Share Add Pose")), 1)
        self.assertIn("CPoseExport", json.dumps(fn_graph("On CPose Context")))
        self.assertEqual(len(calls(fn_graph("On Menu Action"), "Share Export Pose")), 1)
        imp = fn_graph("Share Import")
        self.assertEqual(len(calls(imp, "Unique CPose Name")), 1); self.assertEqual(len(calls(imp, "Store Custom Pose")), 1)   # unique names, bones filtered again
        self.assertEqual(len(calls(imp, "CPose Check")), 1); self.assertFalse([n for n in imp["nodes"] if n["id"] in ("p2_nb", "p2_nr", "p2_eq")])   # CPose Check instead of the length test
        mk = next(n for n in imp["nodes"] if n["id"] == "p2_mk"); self.assertEqual(set(mk["in"]), {"Name"} | {f for f, _ in sf.JPOSE_SCHEMA})   # every field, the animated ones too
        self.assertIn('"posebad"', json.dumps(imp))   # left out and counted
        dx = fn_graph("Share Drop Existing"); self.assertEqual(len(calls(dx, "Share Pose Same")), 1); self.assertEqual(len(calls(dx, "Sh W JPose")), 0)   # poses compared without writing them
        self.assertIn("ShPoseIdx", json.dumps(dx))
        self.assertEqual([n for n in imp["nodes"] if n["id"] == "p2_cp"][0]["in"], {"CPoseImp": "@p2_fe.Array Element"})   # the pose copied once per loop pass
        self.assertEqual(len(calls(fn_graph("Share Selected Text"), "Share Add Pose")), 1)
        self.assertTrue([n for n in calls(fn_graph("Share Page Keys"), "Concat_StrStr") if n["in"].get("A") == "pose:"])

    def test_pose_same_gates_on_shape_then_elements(self):
        """A duplicate minute: shape first (no write on a difference), the frame lists element by element with a tolerance, the rest as text."""
        g = fn_graph("Share Pose Same"); js = json.dumps(g)
        self.assertEqual(len(calls(g, "Sh W JPose")), 4)   # still pose (both), animated rest without the lists (both)
        for f in ("EqualEqual_RotatorRotator", "NearlyEqual_FloatFloat", "EqualEqual_VectorVector", "NearlyEqual_TransformTransform"): self.assertTrue(calls(g, f), f)
        self.assertEqual({n["in"]["ErrorTolerance"] for n in calls(g, "EqualEqual_RotatorRotator")}, {"0.005"})
        self.assertEqual(len([n for n in g["nodes"] if n.get("name") == "ForLoopWithBreak"]), 8)
        for a in ("CPoseCmpA", "CPoseCmpB"): self.assertEqual(len([n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == a]), 1)   # each pose copied once
        lens = calls(g, "Array_Length"); self.assertGreaterEqual(len(lens), 16)
        # every element read comes from a member variable
        self.assertEqual(len(calls(g, "EqualEqual_RotatorRotator")), 4 * 8)   # 8 elements per loop pass (editor runaway guard)
        for n in calls(g, "Array_Get"):
            if n["id"].startswith("e"): self.assertTrue(n["in"]["TargetArray"].split(".")[1].startswith("CPoseCmp"), n)

    def test_import_link_on_the_poses_page(self):
        g = fn_graph("Rebuild Status")
        pages = [n["in"]["B"] for n in calls(g, "EqualEqual_NameName") if n["in"].get("B") == "Poses"]
        self.assertTrue(pages)
        self.assertIn("ShareImport", json.dumps(g))

    def test_texts(self):
        import strings as st
        for k in ("Share_H_pose", "Share_N_pose"): self.assertEqual(len(st.STRINGS[k]), len(st.LANGS), k)
        self.assertTrue(all("%n" in t for t in st.STRINGS["Share_N_pose"]))


class ModInterface(unittest.TestCase):
    """BPI_AltUIPoses (spec 2026-12-11): the four functions, the manager implements them, Save Pose checks before it stores."""
    PATH = "/Game/Mod/AltUI/BPI_AltUIPoses"

    def iface(self):
        return next(a for a in assets_of("30_manager.json") if a.get("path") == self.PATH)

    def test_interface_functions_and_pins(self):
        a = self.iface(); self.assertEqual(a["blueprint_type"], "interface")
        sig = {f["name"]: ([p["name"] for p in f.get("inputs", [])], [p["name"] for p in f.get("outputs", [])]) for f in a["functions"]}
        self.assertEqual(sig, {"Save Pose": (["Pose", "Replace"], ["Name", "Result"]), "Play Pose": (["Name"], ["Ok"]), "Stop Pose": ([], []), "Pose Version": ([], ["Version"]),
                              "Record Pose": (["Name", "Seconds", "Loop", "Partner", "SaveWhenDone"], ["Ok"]), "Stop Recording": (["Save"], ["Name", "Result"]),
                              "Recording State": ([], ["Recording", "Seconds", "Name", "Result"]), "Take Recording": ([], ["Pose", "Ok"])})
        save = next(f for f in a["functions"] if f["name"] == "Save Pose")
        self.assertEqual(save["inputs"][0]["type"], "struct:/Game/Mod/AltUI/S_JodiPose")

    def test_manager_implements_it(self):
        mgr = next(a for a in assets_of("50_manager_ui.json") if a.get("path") == "/Game/Mod/AltUI/BP_AltUIManager")
        self.assertIn(self.PATH, mgr.get("interfaces", []))

    def test_save_pose_checks_first(self):
        g = fn_graph("Save Pose")
        chk = calls(g, "CPose Check"); st = calls(g, "Store Custom Pose"); self.assertEqual((len(chk), len(st)), (1, 1))
        main = next(c for c in g["exec"] if c[0] == "entry")
        self.assertEqual(main[:3], ["entry", chk[0]["id"], "bbad"])   # the check is the first thing that happens
        self.assertNotIn(st[0]["id"], main)   # code != 0 (the branch's own way): no store
        ok = next(c for c in g["exec"] if c[0] == "bbad:else"); self.assertIn(st[0]["id"], ok)
        self.assertEqual(len(calls(g, "Unique CPose Name")), 1)

    def test_play_and_version(self):
        self.assertEqual(len(calls(fn_graph("Play Pose"), "Start Custom Pose")), 1)
        self.assertIn('"Value": "3"', json.dumps(fn_graph("Pose Version")))   # 2: the recorder (2026-12-15); 3: the hold block in ABP_BodyScale (2026-12-18)
        # Stop Pose has no output, so it is an event of the manager (its function of the same name is "Stop Pose Now": a graph name cannot be used twice)
        ev = next(a for a in assets_of("50_manager_ui.json") if a.get("path") == "/Game/Mod/AltUI/BP_AltUIManager")["event_graph"]
        e = [n for n in ev["nodes"] if n.get("kind") == "event" and n.get("name") == "Stop Pose"]; self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["class"], self.PATH); self.assertTrue([n for n in ev["nodes"] if n.get("function") == "Stop Pose Now"])

    def test_uassets_copies(self):
        d = os.path.join(H, "..", "..", "uassets")
        for n in ("BPI_AltUIPoses", "S_JodiPose", "S_PoseProp", "S_PosePartner"):
            self.assertTrue(os.path.exists(os.path.join(d, n + ".uasset")), n)


GEN = os.path.join(ASSETS, "gen")
REC_GEN = r"""
import os, sys, json, runpy
sys.path.insert(0, sys.argv[1]); import bpdsl
out = {}
def write(path, assets): out[os.path.basename(path)] = list(assets)   # nothing lands in assets/: the repo keeps the release variant
bpdsl.write = write
runpy.run_path(os.path.join(sys.argv[1], "gen_manager_ui.py"), run_name="__main__")
json.dump(out["50_manager_ui.json"], open(sys.argv[2], "w"))
"""


class PartnerPlay(unittest.TestCase):
    """Stage 2 (Task 12): the partner spawned with an animated pose, played in the same tick from the same frames, gone with it."""
    def test_tick_writes_partner_only_behind_the_check(self):
        g = fn_graph("Custom Pose Tick"); byid = {n["id"]: n for n in g["nodes"]}
        pf = [n["id"] for n in calls(g, "CPose Partner Frame")]; self.assertEqual(len(pf), 1)
        def reads(nid, var, seen=()):
            n = byid.get(nid)
            if not n or nid in seen: return False
            if n.get("kind") == "get" and n.get("var") == var: return True
            return any(isinstance(v, str) and v.startswith("@") and reads(v[1:].split(".")[0], var, seen + (nid,)) for v in n.get("in", {}).values())
        guards = {n["id"] for n in nodes(g, kind="branch") if reads(n["id"], "CPosePartner") and reads(n["id"], "CPosePReady")}
        self.assertEqual(len(guards), 1)
        self.assertTrue([n for n in calls(g, "IsValid") if reads(n["id"], "CPosePartner")])
        edges = []
        for c in g["exec"]:
            for x, y in zip(c, c[1:]): edges.append((x.split(":")[0], x.split(":")[1] if ":" in x else "then", y.split(":")[0]))
        def reach(block):
            seen, todo = set(), ["entry"]
            while todo:
                x = todo.pop()
                if x in seen: continue
                seen.add(x); todo += [y for n, p, y in edges if n == x and not (n in block and p == "then")]
            return seen
        self.assertIn(pf[0], reach(set())); self.assertNotIn(pf[0], reach(guards))
        aw = calls(g, "CPose Anim Write")[0]["id"]
        self.assertTrue(any(c[k] == aw and c[k + 1] in guards for c in g["exec"] for k in range(len(c) - 1)))   # right behind Jodi's frame

    def test_partner_written_even_when_jodis_cast_fails(self):
        """Both exits of Jodi's ABP cast lead to the partner's guard: a Jodi without ABP_BodyScale does not stop the partner."""
        g = fn_graph("Custom Pose Tick"); byid = {n["id"]: n for n in g["nodes"]}
        aw = calls(g, "CPose Anim Write")[0]; cast = aw["in"]["abp"][1:].split(".")[0]
        guard = next(c[k + 1] for c in g["exec"] for k in range(len(c) - 1) if c[k] == aw["id"])
        self.assertEqual(byid[guard].get("kind"), "branch")
        self.assertTrue(any(c[k] == cast + ":CastFailed" and c[k + 1] == guard for c in g["exec"] for k in range(len(c) - 1)))

    def test_jodis_anchor_is_set_before_the_partner_starts(self):
        """CPose Write Pose sets CPoseStartPelvis / CPoseFloorZ / CPoseYawT; CPose Partner Start (which builds the anchor) runs after it."""
        g = fn_graph("Start Custom Pose"); order = [x.split(":")[0] for c in g["exec"] for x in c]
        wp = calls(g, "CPose Write Pose")[0]["id"]; ps = calls(g, "CPose Partner Start")[0]["id"]
        self.assertLess(order.index(wp), order.index(ps))
        wg = fn_graph("CPose Write Pose")
        self.assertEqual({n["var"] for n in nodes(wg, kind="set")} & {"CPoseStartPelvis", "CPoseFloorZ", "CPoseYawT"}, {"CPoseStartPelvis", "CPoseFloorZ", "CPoseYawT"})

    def test_finish_destroys_the_partner(self):
        fin = fn_graph("CPose Finish"); self.assertEqual(len(calls(fin, "CPose Partner End")), 1)
        e = fn_graph("CPose Partner End"); self.assertEqual(len(calls(e, "K2_DestroyActor")), 1); self.assertEqual(len(calls(e, "Remove Pose Props")), 1)
        for name in ("Abort Custom Pose",): self.assertTrue(calls(fn_graph(name), "CPose Finish"))

    def test_start_brings_the_partner(self):
        st = fn_graph("Start Custom Pose"); p = calls(st, "CPose Partner Start"); self.assertEqual(len(p), 1)
        order = next(c for c in st["exec"] if p[0]["id"] in c)
        self.assertLess(order.index("spc"), order.index(p[0]["id"]))   # after Jodi's own props, before the frames are loaded
        self.assertLess(order.index(p[0]["id"]), order.index("bani"))

    def test_menu_switch(self):
        m = fn_graph("On CPose Context"); js = json.dumps(m)
        self.assertIn("CPosePartner", js); self.assertIn("Menu_CPosePartnerOn", js); self.assertIn("Menu_CPosePartnerOff", js)
        self.assertTrue(calls(m, "CPose Partner Menu State"))
        act = fn_graph("On Menu Action"); self.assertEqual(len(calls(act, "Toggle CPose Partner")), 1)

    def test_texts_in_every_language(self):
        import strings as st
        for k in ("Menu_CPosePartnerOn", "Menu_CPosePartnerOff", "Msg_CPosePartnerMissing"):
            self.assertEqual(len(st.STRINGS[k]), len(st.LANGS), k); self.assertTrue(all(st.STRINGS[k]), k)
        self.assertEqual(len(st.LANGS), 11)

    def test_switch_follows_rename_and_delete(self):
        self.assertIn('"cposep:"', json.dumps(fn_graph("Rename Custom Pose")))
        d = fn_graph("Delete Custom Pose"); self.assertIn('"cposep:"', json.dumps(d))
        self.assertTrue([n for n in nodes(d, kind="get") if n.get("var") == "CPosePartnerOff"])

    def test_partner_is_no_enemy_and_no_ragdoll(self):
        """The partner never goes into the lists Kill all / Remove all / the Enemies count / the Ragdolls tab work on."""
        for a in assets_of("50_manager_ui.json"):
            for f in a.get("functions", []):
                for n in (f.get("graph") or {}).get("nodes", []):
                    if n.get("function") in ("Array_Add", "Array_AddUnique") and n.get("in", {}).get("NewItem", "").startswith("@"):
                        src = next((m for m in f["graph"]["nodes"] if m["id"] == n["in"]["NewItem"][1:].split(".")[0]), {})
                        self.assertNotEqual(src.get("var"), "CPosePartner", f["name"])


class Recorder(unittest.TestCase):
    """The recorder (spec 2026-12-11 Teil 3): always built, started by mods through BPI_AltUIPoses (Record Pose / Stop Recording /
    Recording State), and by the player through the Poses burger menu and the quick menu (2026-12-16). ALTUI_POSEREC=1 at generation
    time adds only the test row "Rec, take" and English details."""
    REC_FNS = ("CPose Rec Start", "CPose Rec Tick", "CPose Rec Frames", "CPose Rec Save", "CPose Rec Name")
    on = None

    @classmethod
    def with_switch(cls):
        if cls.on is None:
            import subprocess, tempfile
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, "ui.json"); env = dict(os.environ, ALTUI_POSEREC="1")
                subprocess.run([sys.executable, "-c", REC_GEN, GEN, out], env=env, check=True, stdout=subprocess.DEVNULL)
                cls.on = json.load(open(out))
        return cls.on

    @staticmethod
    def fns(assets): return {f["name"]: f.get("graph") for a in assets for f in a.get("functions", [])}

    def test_release_has_the_recorder_and_the_menu(self):
        """Owner, 2026-12-16: the player records in the release too - the burger menu of the Poses status bar and the quick menu, with
        translated notices; only the test row "Rec, take" and the English details need ALTUI_POSEREC."""
        ui = assets_of("50_manager_ui.json"); f = self.fns(ui); js = json.dumps(ui)
        for n in self.REC_FNS + ("CPose Rec Drop", "CPose Rec Zombie Setup", "CPose Rec Zombie Frames", "Record Pose", "Stop Recording", "Recording State",
                                 "CPose Rec Plain", "CPose Rec Zombie", "CPose Rec Stop", "Pose Tools Menu"): self.assertIn(n, f)
        self.assertNotIn("CPose Rec Take Link", f)
        for w in ('"Rec, take"', '"PoseRecTake"', 'Stop Recording: Result', 'Taken and saved', 'Rec 5 s'): self.assertFalse(w in js, w)
        stp = f["CPose Rec Stop"]; self.assertFalse(calls(stp, "Take Recording")); self.assertFalse(calls(stp, "Pop Notice"))   # never takes a mod's pose
        self.assertFalse(calls(f["CPose Rec Start"], "Pop Notice")); self.assertTrue(calls(f["CPose Rec Save"], "Pop Notice"))
        for k in ("Msg_RecSaved", "Msg_RecFailed"): self.assertIn(k, json.dumps(f["CPose Rec Save"]))
        for k in ("Msg_RecStarted", "Msg_RecBusy"): self.assertIn(k, json.dumps(f["CPose Rec Plain"]))
        for k in ("Msg_RecNoZombie", "Msg_RecBusy"): self.assertIn(k, json.dumps(f["CPose Rec Zombie"]))

    def test_status_bar_left_loop_stop_right_import_burger(self):
        st = self.fns(assets_of("50_manager_ui.json"))["Rebuild Status"]; byid = {n["id"]: n for n in st["nodes"]}
        chain = next(c for c in st["exec"] if c[0] == "bps")
        adds = [(byid[x]["function"], byid[byid[x]["in"]["widget"][1:].split(".")[0].replace("_cr", "")]["id"] if False else x) for x in chain if byid.get(x, {}).get("function", "").startswith("Add Status")]
        inits = [byid[x]["in"].get("action") for x in chain if byid.get(x, {}).get("function") == "Init" and "action" in byid[x]["in"]]
        self.assertEqual(inits, ["PoseLoop", "PoseStop", "ShareImport", "PoseTools"])
        self.assertEqual([byid[x]["function"] for x in chain if byid.get(x, {}).get("function", "").startswith("Add Status")],
                         ["Add Status Left", "Add Status Left", "Add Status Right", "Add Status Right"])
        burger = next(n for n in calls(st, "Init") if n["in"].get("action") == "PoseTools"); self.assertTrue(burger["in"]["icon"].endswith("/T_Burger"))
        tip = [n for n in calls(st, "SetToolTip") if n["id"] == "pbgt"]; self.assertEqual(len(tip), 1)   # AltUI's W_Tooltip, not the engine's text tooltip
        self.assertFalse([n for n in calls(st, "SetToolTipText") if n["id"].startswith("pbg")])
        self.assertTrue([n for n in calls(st, "Init") if n["id"] == "pbgti" and n["class"].endswith("/W_Tooltip")])
        for a in ("PoseRec", "PoseRecZombie", "PoseRecStop", "PoseScan"): self.assertFalse([n for n in calls(st, "Init") if n["in"].get("action") == a], a)

    def test_burger_menu(self):
        f = self.fns(assets_of("50_manager_ui.json")); m = f["Pose Tools Menu"]; js = json.dumps(m)
        acts = [n["in"]["action"] for n in m["nodes"] if n.get("function") == "Init" and "action" in n.get("in", {})]
        self.assertEqual(acts, ["PoseScan", "PoseScanStop", "PoseRec", "PoseRecZombie", "PoseRecStop", "Cancel"])
        sl = [n for n in m["nodes"] if n.get("function") == "Init" and n["in"].get("key") == "CPRecSecs"]; self.assertEqual(len(sl), 1)
        self.assertEqual((sl[0]["in"]["min"], sl[0]["in"]["max"], sl[0]["in"]["step"]), ("1.0", "60.0", "1.0"))
        for k in ("Menu_RecStart", "Menu_RecZombie", "Menu_RecStop", "Lbl_RecSecs", "Btn_ScanPoses"): self.assertIn(k, js)
        ex = [list(c[i:i + 2]) for c in m["exec"] for i in range(len(c) - 1)]
        self.assertIn(["ma4", "rsl_cr"], ex); self.assertIn(["rsla", "rslp"], ex); self.assertIn(["rslp", "mr5_cr"], ex)   # the slider (padded like a menu row) after "Stop recording", before Cancel
        oma = json.dumps(f["On Menu Action"]); self.assertIn('"Pose Tools Menu"', oma); self.assertIn('"CPose Rec Plain"', oma)
        lc = f["Link Slider Changed"]; self.assertIn('"CPRecSecs"', json.dumps(lc)); self.assertTrue([n for n in nodes(lc, kind="set") if n.get("var") == "CPRecSecs"])
        import gen_manager as gm; self.assertIn(("CPRecSecs", "CPRecSecs"), {(a, b) for a, b, _, _ in gm.SETTINGS})

    def test_length_from_the_setting(self):
        """Start recording takes the slider's length (CPRecSecs; 0 = never set -> 5 s)."""
        g = self.fns(assets_of("50_manager_ui.json"))["CPose Rec Plain"]; byid = {n["id"]: n for n in g["nodes"]}
        rp = calls(g, "Record Pose")[0]; sel = byid[rp["in"]["Seconds"][1:].split(".")[0]]
        self.assertEqual(sel["function"], "SelectFloat"); self.assertEqual(sel["in"]["B"], "5.0")
        self.assertEqual(byid[sel["in"]["A"][1:].split(".")[0]]["var"], "CPRecSecs")

    def test_quick_menu_items(self):
        f = self.fns(assets_of("50_manager_ui.json")); q = f["Run Quick Item"]
        for fn_ in ("CPose Rec Plain", "CPose Rec Zombie", "CPose Rec Stop"): self.assertEqual(len(calls(q, fn_)), 1, fn_)

    def test_interface_has_the_recorder(self):
        bpi = next(a for a in assets_of("30_manager.json") if a.get("path", "").endswith("BPI_AltUIPoses"))
        fs = {x["name"]: x for x in bpi["functions"]}
        self.assertEqual([p["name"] for p in fs["Record Pose"]["inputs"]], ["Name", "Seconds", "Loop", "Partner", "SaveWhenDone"])
        self.assertEqual([p["name"] for p in fs["Take Recording"]["outputs"]], ["Pose", "Ok"])
        self.assertEqual([p["name"] for p in fs["Record Pose"]["outputs"]], ["Ok"])
        self.assertEqual([p["name"] for p in fs["Stop Recording"]["outputs"]], ["Name", "Result"])
        self.assertEqual([p["name"] for p in fs["Recording State"]["outputs"]], ["Recording", "Seconds", "Name", "Result"])
        f = self.fns(assets_of("50_manager_ui.json")); self.assertIn('"3"', json.dumps(f["Pose Version"]))

    def test_record_pose_checks_and_settings(self):
        """Ok false without starting: one running, no Jodi, empty name, Seconds outside (0, 60], a partner that is no Zombie_Base.
        Frames = Round(Seconds x 30), at least 1; Loop and the name as given; no notices."""
        g = self.fns(assets_of("50_manager_ui.json"))["Record Pose"]; js = json.dumps(g); byid = {n["id"]: n for n in g["nodes"]}
        self.assertIn("60.0", js); self.assertTrue(calls(g, "Round")); self.assertTrue(calls(g, "Trim"))
        casts = [n for n in g["nodes"] if n.get("kind") == "cast"]; self.assertTrue(any(n.get("class", n.get("cls", "")).endswith("Zombie_Base") or "Zombie_Base" in json.dumps(n) for n in casts))
        self.assertIn(["cz:CastFailed", "return"], g["exec"])
        sets = {n.get("var"): n for n in nodes(g, kind="set")}
        self.assertEqual(sets["CPRecNote"]["in"]["CPRecNote"], "false"); self.assertEqual(sets["CPRecLoop"]["in"]["CPRecLoop"], "@entry.Loop")
        self.assertEqual(len(calls(g, "CPose Rec Start")), 1); self.assertEqual(len(calls(g, "CPose Rec Zombie Setup")), 1)
        self.assertIn(["bok:else", "return"], g["exec"])

    def test_stop_recording_saves_or_drops(self):
        g = self.fns(assets_of("50_manager_ui.json"))["Stop Recording"]
        self.assertEqual(len(calls(g, "CPose Rec Save")), 1); self.assertEqual(len(calls(g, "CPose Rec Drop")), 1)
        self.assertIn(["bon:else", "return"], g["exec"])
        d = self.fns(assets_of("50_manager_ui.json"))["CPose Rec Drop"]; sets = {n.get("var"): n["in"] for n in nodes(d, kind="set")}
        self.assertEqual(sets["CPRecRes"]["CPRecRes"], "3"); self.assertEqual(sets["CPRecOn"]["CPRecOn"], "false")

    def test_save_when_done_false_keeps_the_pose(self):
        """SaveWhenDone false (Ben 2026-12-15): no Save Pose; the pose waits in CPRecPose for Take Recording, Result 4, the asked name."""
        f = self.fns(assets_of("50_manager_ui.json")); g = f["CPose Rec Save"]; sets = {n.get("var"): n["in"] for n in nodes(g, kind="set")}
        self.assertIn(["bau:else", "hp", "hh", "hr", "hl", "ac0"], g["exec"]); self.assertEqual(sets["CPRecHeld"]["CPRecHeld"], "true")
        self.assertEqual([n["in"]["CPRecRes"] for n in nodes(g, kind="set") if n.get("var") == "CPRecRes" and n["id"] == "hr"], ["4"])
        rp = {n.get("var"): n["in"] for n in nodes(f["Record Pose"], kind="set")}
        self.assertEqual(rp["CPRecAuto"]["CPRecAuto"], "@entry.SaveWhenDone"); self.assertEqual(rp["CPRecHeld"]["CPRecHeld"], "false")
        t = f["Take Recording"]; self.assertIn(["gp.CPRecPose", "return.Pose"], t["links"]); self.assertIn(["gh.CPRecHeld", "return.Ok"], t["links"])

    def test_lids_without_the_face_shape(self):
        """Eye_L / Eye_R: the face shape's turn (Roll x Close, additive in parent space behind the pose nodes) is taken out - per recorded
        frame (CPose Rec Frames) and for the start values of a pose without lid bones (CPose Write Pose)."""
        f = self.fns(assets_of("50_manager_ui.json")); st = f["CPose Rec Start"]
        cr = calls(st, "ComposeRotators"); self.assertEqual(len(cr), 2)
        byid = {n["id"]: n for n in st["nodes"]}
        for c in cr: self.assertEqual((byid[c["in"]["A"][1:].split(".")[0]]["var"][:12], byid[c["in"]["B"][1:].split(".")[0]]["var"][:11]), ("FaceLidClose", "FaceLidRoll"))
        fr = f["CPose Rec Frames"]; inv = [n for n in calls(fr, "InverseTransformRotation") if "CPRecLid" in json.dumps(n) or n["id"].startswith("ey")]
        self.assertEqual(len([n for n in calls(fr, "Array_Set")]), 2); self.assertEqual(len([n for n in inv if n["id"].startswith("ey")]), 2)
        wp = f["CPose Write Pose"]; self.assertEqual(len([n for n in calls(wp, "InverseTransformRotation") if n["id"].startswith("lid")]), 2)
        order = [x.split(":")[0] for c in wp["exec"] for x in c]; self.assertLess(order.index("lid1b"), order.index("fill"))

    def test_gaze_off_while_recording(self):
        """LookAt counts a running recording as a hidden Jodi: the turn would be in the recording and added again on playback."""
        la = json.dumps(assets_of("46_lookat.json")); self.assertIn('"CPRecOn"', la)
        g = next(f["graph"] for a in assets_of("46_lookat.json") for f in a.get("functions", []) + a.get("graphs", []) if "CPRecOn" in json.dumps(f.get("graph", f)))
        st = [n["in"]["In_hidden"] for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "In_hidden"]; self.assertTrue(any("hrec" in v for v in st), st)

    def test_switch_adds_the_take_row(self):
        ui = self.with_switch(); f = self.fns(ui)
        for n in self.REC_FNS + ("CPose Rec Take Link",): self.assertIn(n, f)
        m = f["Pose Tools Menu"]; acts = [n["in"]["action"] for n in m["nodes"] if n.get("function") == "Init" and "action" in n.get("in", {})]
        self.assertIn("PoseRecTake", acts); self.assertIn("Rec, take", json.dumps(m))
        self.assertTrue(calls(f["CPose Rec Frames"], "SnapshotPose"))

    def test_tick_costs_one_bool_when_idle(self):
        """Cam Tick: a branch on CPRecOn before the call; the call only on its true exit."""
        t = self.fns(self.with_switch())["Cam Tick"]; c = calls(t, "CPose Rec Tick"); self.assertEqual(len(c), 1)
        self.assertEqual(c[0]["in"], {"dt": "@entry.dt"})
        br = [n for n in t["nodes"] if n.get("kind") == "branch" and "CPRecOn" in json.dumps(n)]
        gets = [n for n in t["nodes"] if n.get("kind") == "get" and n.get("var") == "CPRecOn"]
        self.assertEqual(len(gets), 1); self.assertEqual(len(br), 1)
        b, cid = br[0]["id"], c[0]["id"]
        self.assertTrue(any(x[i] == b and x[i + 1] == cid for x in t["exec"] for i in range(len(x) - 1)))   # the call on the branch's true exit
        self.assertFalse(any(x[i + 1] == cid and x[i] != b for x in t["exec"] for i in range(len(x) - 1)))   # and only there
        self.assertTrue(any(x[0] == br[0]["id"] + ":else" for x in t["exec"]))

    def test_game_time_30_per_second(self):
        """Sampling in game time: Cam Tick's dt adds up, frame k is due at k/30 s; CPRecMax frames (the links: 150), then it saves."""
        f = self.fns(self.with_switch()); tk = f["CPose Rec Tick"]; js = json.dumps(tk)
        self.assertIn("@entry.dt", js); self.assertIn("30.0", js); self.assertIn('"CPRecMax"', js)
        self.assertTrue(calls(tk, "CPose Rec Drop"))
        self.assertEqual(len(calls(tk, "CPose Rec Save")), 1); self.assertEqual(len(calls(tk, "CPose Rec Frames")), 1)

    def test_links_go_through_the_interface(self):
        """Menu and quick menu call the interface as a mod would: Record Pose (looping), Stop Recording (Save true); the test row
        with SaveWhenDone false, the test build's stop then takes and saves it."""
        f = self.fns(self.with_switch())
        rp = calls(f["CPose Rec Plain"], "Record Pose"); self.assertEqual(len(rp), 1); self.assertEqual(rp[0]["in"]["Loop"], "true")
        self.assertFalse(calls(f["CPose Rec Plain"], "CPose Rec Start"))
        sr = calls(f["CPose Rec Stop"], "Stop Recording"); self.assertEqual(sr[0]["in"]["Save"], "true")
        tl = calls(f["CPose Rec Take Link"], "Record Pose"); self.assertEqual(tl[0]["in"]["SaveWhenDone"], "false")
        self.assertEqual(rp[0]["in"]["SaveWhenDone"], "true")
        stp = f["CPose Rec Stop"]; self.assertTrue(calls(stp, "Take Recording")); self.assertTrue(calls(stp, "Save Pose")); self.assertTrue(calls(stp, "Recording State"))

    def test_rec_clock_in_game_time(self):
        """Review 2026-12-12: the recorder's clock is game time too (entry.dt / the manager's CustomTimeDilation)."""
        game_dt_feeds(self, self.fns(self.with_switch())["CPose Rec Tick"], "CPRecT")

    def test_saved_through_the_interface(self):
        """Rate 30 and Loop true set explicitly (struct fields have no defaults), saved through Save Pose, a message."""
        g = self.fns(self.with_switch())["CPose Rec Save"]
        mk = next(n for n in g["nodes"] if n.get("kind") == "make" and n.get("struct", "").endswith("S_JodiPose"))
        byid = {n["id"]: n for n in g["nodes"]}; src = lambda pin: byid[mk["in"][pin][1:].split(".")[0]].get("var")
        self.assertEqual(mk["in"]["Rate"], "30.0"); self.assertEqual(src("Loop"), "CPRecLoop"); self.assertEqual(src("Frames"), "CPRecN")
        for k in ("Bones", "Rot", "RootRots", "RootHeights", "RootShift"): self.assertIn(k, mk["in"])
        sp = calls(g, "Save Pose"); self.assertEqual(len(sp), 1); self.assertEqual(sp[0]["kind"], "call_self"); self.assertEqual(sp[0]["in"]["Replace"], "false")
        self.assertIn("Msg_RecSaved", json.dumps(g)); self.assertTrue(calls(g, "Pop Notice"))
        self.assertIn("Rec ", json.dumps(self.fns(self.with_switch())["CPose Rec Name"]))

    def test_root_tracks_invert_playback(self):
        """CPose Write Pose / Anim Write: world rot = TransformRotation(yawT, RootRot), place = start + TransformDirection(yawT, shift),
        Z = floor + height. The recorder inverts that against the start: InverseTransformRotation / InverseTransformDirection with the
        yaw transform taken at the start, height = pelvis Z - floor Z at the start."""
        f = self.fns(self.with_switch()); fr = f["CPose Rec Frames"]; s = f["CPose Rec Start"]
        self.assertTrue(calls(fr, "InverseTransformRotation")); self.assertTrue(calls(fr, "InverseTransformDirection"))
        self.assertTrue(calls(fr, "GetSocketRotation")); self.assertTrue(calls(fr, "GetSocketLocation"))
        self.assertTrue([n for n in calls(s, "GetSocketLocation") if n["in"].get("InSocketName") == "pelvis"])
        self.assertTrue(calls(s, "GetScaledCapsuleHalfHeight")); self.assertTrue(calls(s, "MakeTransform"))


    def test_zombie_link_records_the_nearest_living_zombie(self):
        ui = self.with_switch(); f = self.fns(ui)
        self.assertEqual(len(calls(f["On Menu Action"], "CPose Rec Zombie")), 1)
        z = f["CPose Rec Zombie"]; js = json.dumps(z)
        self.assertTrue([n for n in calls(z, "GetAllActorsOfClass") if n["in"]["ActorClass"].endswith("Zombie_Base")])
        self.assertIn("300.0", js); self.assertTrue(calls(z, "Is Alive ?")); self.assertTrue(calls(f["Record Pose"], "CPose Rec Zombie Setup"))
        zs = f["CPose Rec Zombie Setup"]; self.assertTrue(calls(zs, "CPose Partner Info"))
        self.assertTrue(calls(zs, "Conv_SoftClassReferenceToString")); self.assertEqual(len(calls(zs, "CPose Mesh Entry")), 2)   # body + each piece
        self.assertTrue(calls(z, "Record Pose"))   # through the interface, as a mod

    def test_recorder_impure_calls_are_in_the_exec_chain(self):
        """GetAllActorsOfClass is impure: outside the exec chain the compiler prunes it and its ForEach has no array (build 2026-12-12
        failed with ALTUI_POSEREC=1: 2 compile errors in CPose Rec Zombie)."""
        f = self.fns(self.with_switch())
        for name, g in f.items():
            if not g or not name.startswith("CPose Rec"): continue
            ids = {i.split(":")[0] for c in g["exec"] for i in c}
            for n in calls(g, "GetAllActorsOfClass"): self.assertIn(n["id"], ids, name)

    def test_zombie_frames_use_the_playback_convention(self):
        """Offset = MakeRelativeTransform(zombie frame, Jodi's start frame) - playback composes Offset x CPoseStartT; both start frames
        are made by the same helper (posepartner.start_t); local rotations from the snapshot (relative to the real parent)."""
        f = self.fns(self.with_switch()); zf = f["CPose Rec Zombie Frames"]; byid = {n["id"]: n for n in zf["nodes"]}
        mr = calls(zf, "MakeRelativeTransform"); self.assertEqual(len(mr), 1)
        self.assertEqual(byid[mr[0]["in"]["RelativeTo"][1:].split(".")[0]].get("var"), "CPRecStartT")
        self.assertTrue(calls(zf, "SnapshotPose")); self.assertTrue(calls(zf, "InverseTransformRotation"))
        added = {byid[n["in"]["TargetArray"][1:].split(".")[0]].get("var") for n in calls(zf, "Array_Add")}
        self.assertEqual(added, {"CPRecZRot", "CPRecZRR", "CPRecZRH", "CPRecZOff"})
        self.assertTrue([n for n in nodes(f["CPose Rec Start"], kind="set") if n.get("var") == "CPRecStartT"])
        self.assertTrue(calls(f["CPose Rec Frames"], "CPose Rec Zombie Frames"))

    def test_recorder_anchor_is_jodis_pelvis(self):
        """Jodi's start frame for the zombie = her own anchor as her pelvis track records it: X/Y of CPRecP0 (the pelvis at the start),
        Z = CPRecFloor, yaw of CPRecYawT - through CPose Anchor, the same function playback uses (not her mesh's place)."""
        g = self.fns(self.with_switch())["CPose Rec Start"]; byid = {n["id"]: n for n in g["nodes"]}
        an = calls(g, "CPose Anchor"); self.assertEqual(len(an), 1)
        src = lambda pin: byid[an[0]["in"][pin][1:].split(".")[0]]
        self.assertEqual([(src(p).get("kind"), src(p).get("var")) for p in ("pelvis", "floor", "yawt")], [("get", "CPRecP0"), ("get", "CPRecFloor"), ("get", "CPRecYawT")])
        st = next(n for n in nodes(g, kind="set") if n.get("var") == "CPRecStartT"); self.assertEqual(st["in"]["CPRecStartT"], "@%s.t" % an[0]["id"])
        order = [x.split(":")[0] for c in g["exec"] for x in c]
        for v in ("CPRecP0", "CPRecFloor", "CPRecYawT"):
            sv = next(n["id"] for n in nodes(g, kind="set") if n.get("var") == v); self.assertLess(order.index(sv), order.index(st["id"]), v)

    def test_saved_with_the_partner(self):
        g = self.fns(self.with_switch())["CPose Rec Save"]
        mk = next(n for n in g["nodes"] if n.get("kind") == "make" and n.get("struct", "").endswith("S_PosePartner"))
        for k in ("Kind", "Meshes", "Bones", "Rot", "RootRots", "RootHeights", "Offset"): self.assertIn(k, mk["in"])
        jp = next(n for n in g["nodes"] if n.get("kind") == "make" and n.get("struct", "").endswith("S_JodiPose"))
        self.assertEqual(jp["in"]["Partner"], "@%s.S_PosePartner" % mk["id"])


if __name__ == "__main__":
    unittest.main()


class PartnerMaterials(unittest.TestCase):
    """ui-test-233 (owner, 2026-12-16): a Maniac's shirt came back in another colour. The game dresses zombies from ZombieClothesTable rows
    that pair one mesh with several material instances; the recording kept only the mesh. Now every mesh entry carries its materials
    ("<mesh>|<mat 0>|<mat 1>..."), a dynamic instance by its parent, and the partner puts them back slot by slot."""
    def test_entry_has_mesh_then_materials(self):
        g = fn_graph("CPose Mesh Entry"); byid = {n["id"]: n for n in g["nodes"]}
        self.assertEqual(len(calls(g, "GetMaterial")), 1); self.assertEqual(byid["cc"]["in"]["B"], "|")
        self.assertEqual(byid["cd"]["class"] if "class" in byid["cd"] else byid["cd"].get("cls"), "/Script/Engine.MaterialInstanceDynamic")
        ex = [list(c[i:i + 2]) for c in g["exec"] for i in range(len(c) - 1)]
        for pair in (["entry", "s0"], ["s0", "fm"], ["fm", "smt"], ["cd", "spa"], ["spa", "s1"], ["cd:CastFailed", "s1"], ["fm:Completed", "return"]):
            self.assertIn(pair, ex)

    def test_partner_puts_them_back(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen")); import posepartner as pp
        self.assertEqual(pp.MAT_SEP, "|")
        d = pp.f_partner_dress()["graph"] if isinstance(pp.f_partner_dress(), dict) and "graph" in pp.f_partner_dress() else pp.f_partner_dress()
        txt = json.dumps(d); self.assertEqual(txt.count('"Partner Mats"'), 2)   # the body and every new clothes component
        self.assertEqual(txt.count('"ParseIntoArray"'), 2)                      # the mesh path is part 0 of the entry
        m = json.dumps(pp.f_partner_mats()); self.assertIn('"SetMaterial"', m); self.assertIn('"LoadAsset_Blocking"', m)

