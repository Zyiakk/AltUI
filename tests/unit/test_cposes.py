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
        self.assertEqual([m["name"] for m in s["members"]], ["Name", "Bones", "Rot", "RootRot", "RootHeight", "GazeSide", "GazeUp", "HasGaze"])
        sg = next(a for a in mgr if a.get("path") == "/Game/Mod/AltUI/SG_Poses")
        self.assertEqual(sg["parent"], "/Script/Engine.SaveGame"); self.assertEqual([v["name"] for v in sg["variables"]], ["Poses"])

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
            self.assertEqual(len(st.STRINGS[k]), 7, k); self.assertTrue(all(st.STRINGS[k]), k)
        for k in ("Msg_PoseTaken", "Msg_PoseTakenReplaced"): self.assertTrue(all("%s" in t for t in st.STRINGS[k]), k)

def calls(g, fn_name): return nodes(g, function=fn_name)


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
        for f in ("End Idle Pose", "Stop Pose", "CPose Write Pose", "Refresh Pose Marks", "Is Alive ?"): self.assertEqual(len(calls(g, f)), 1, f)

    def test_finish_gives_the_input_back_once(self):
        g = fn_graph("CPose Finish")
        ign = calls(g, "SetIgnoreMoveInput"); self.assertEqual(len(ign), 1); self.assertEqual(ign[0]["in"]["bNewMoveInput"], "false")
        self.assertTrue(any(c[:2] == ["bh:else", "sc"] for c in g["exec"]))
        self.assertEqual(len(calls(g, "Apply Face")), 1)   # the gaze back to the Face tab's values

    def test_tick_watches_use_and_jump(self):
        g = fn_graph("Custom Pose Tick")
        self.assertEqual([n["in"]["InActionName"] for n in calls(g, "GetActionMappingByName")], ["Use", "Gamepad_Use", "Jump", "Gamepad_Jump"])
        self.assertEqual(len(calls(g, "WasInputKeyJustPressed")), 4); self.assertEqual(len(calls(g, "Stop Custom Pose")), 4)
        self.assertEqual(len(calls(g, "Abort Custom Pose")), 2); self.assertEqual(len(calls(g, "CPose Finish")), 1)
        a = [n for n in nodes(g, kind="set") if n.get("var") == "APose"]; self.assertEqual(len(a), 1)
        d = calls(g, "Divide_FloatFloat"); self.assertEqual(d[0]["in"]["B"], "0.4")

    def test_hooks_into_the_manager(self):
        cam = fn_graph("Cam Tick"); self.assertEqual(len(calls(cam, "Custom Pose Tick")), 1)
        self.assertTrue(all("cpkt" in c for c in cam["exec"] if c[:2] == ["entry", "pz"]))   # every camera mode
        self.assertEqual(len(calls(fn_graph("Stop Pose"), "Stop Custom Pose")), 1)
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
        for k in ("Lbl_PoseCustom", "Tip_CPose", "Msg_CPoseNameTaken"): self.assertEqual(len(st.STRINGS[k]), 7, k)

class Share(unittest.TestCase):
    """Sharing as JSON: kind "pose"."""
    def test_format(self):
        import share_format as sf
        self.assertIn("pose", sf.KINDS); self.assertTrue({"rot", "rots"} <= set(sf.VALUE_TYPES))
        s = next(a for a in assets_of("30_manager.json") if a.get("path") == "/Game/Mod/AltUI/S_JodiPose")
        self.assertEqual([f for f, _ in sf.JPOSE_SCHEMA], [m["name"] for m in s["members"] if m["name"] != "Name"])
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
        self.assertEqual(len(calls(w, "Sh W Rot")), 2)   # RootRot, and the element of Rot
        r = fn_graph("Sh R JPose"); self.assertEqual(len(calls(r, "Sh R Rot")), 2)
        self.assertEqual(len(calls(fn_graph("Share Read Entry"), "Sh R JPose")), 1)

    def test_export_and_import(self):
        self.assertEqual(len(calls(fn_graph("Share Add Pose"), "Sh W JPose")), 1)
        self.assertEqual(len(calls(fn_graph("Share Export Pose"), "Share Add Pose")), 1)
        self.assertIn("CPoseExport", json.dumps(fn_graph("On CPose Context")))
        self.assertEqual(len(calls(fn_graph("On Menu Action"), "Share Export Pose")), 1)
        imp = fn_graph("Share Import")
        self.assertEqual(len(calls(imp, "Unique CPose Name")), 1); self.assertEqual(len(calls(imp, "Store Custom Pose")), 1)   # unique names, bones filtered again
        self.assertEqual(len(calls(fn_graph("Share Drop Existing"), "Sh W JPose")), 2)   # saved poses and the text's, compared as the export writes them
        self.assertEqual(len(calls(fn_graph("Share Selected Text"), "Share Add Pose")), 1)
        self.assertTrue([n for n in calls(fn_graph("Share Page Keys"), "Concat_StrStr") if n["in"].get("A") == "pose:"])

    def test_import_link_on_the_poses_page(self):
        g = fn_graph("Rebuild Status")
        pages = [n["in"]["B"] for n in calls(g, "EqualEqual_NameName") if n["in"].get("B") == "Poses"]
        self.assertTrue(pages)
        self.assertIn("ShareImport", json.dumps(g))

    def test_texts(self):
        import strings as st
        for k in ("Share_H_pose", "Share_N_pose"): self.assertEqual(len(st.STRINGS[k]), 7, k)
        self.assertTrue(all("%n" in t for t in st.STRINGS["Share_N_pose"]))

if __name__ == "__main__":
    unittest.main()
