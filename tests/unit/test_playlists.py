"""2026-11-22 (spec 2026-11-22-playlists-tv-controls-design): playlists of poses and of TV videos - data and list functions."""
import unittest, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_slot_colors_per_save import chains
import strings, strings_fr

FNS = ["Index", "Name Taken", "Next Name", "New", "Toggle Item", "Move Item", "Rename", "Move", "Delete", "Items"]
WRITERS = ["New", "Toggle Item", "Move Item", "Rename", "Move", "Delete"]


def calls(g, f): return [n for n in g["nodes"] if n.get("function") == f]
def by_id(g): return {n["id"]: n for n in g["nodes"]}


class PlaylistData(unittest.TestCase):
    def test_structs_and_save(self):
        import gen_manager as gm, json
        self.assertEqual(gm.PLAYLISTS_SLOT, "AltUI_Playlists")
        js = json.load(open(os.path.join(H, "..", "..", "assets", "30_manager.json")))["assets"]
        st = {a["path"]: a for a in js if a.get("path") in (gm.S_PLAYLIST, gm.S_VPLAYLIST, gm.SG_PLAYLISTS)}
        self.assertEqual([(m["name"], m["type"], m.get("container", "")) for m in st[gm.S_PLAYLIST]["members"]], [("Id", "int", ""), ("Name", "string", ""), ("Items", "name", "array")])
        self.assertEqual([(m["name"], m["type"], m.get("container", "")) for m in st[gm.S_VPLAYLIST]["members"]], [("Id", "int", ""), ("Name", "string", ""), ("Items", "string", "array")])
        self.assertEqual([v["name"] for v in st[gm.SG_PLAYLISTS]["variables"]], ["PoseLists", "VideoLists", "NextId"])

    def test_settings(self):
        import gen_manager as gm
        for k in ("PoseMuted", "PlaylistSecs", "TvQuiet", "TvRepeat", "PoseList"): self.assertIn((k, k, "copy", None), gm.SETTINGS)

    def test_both_kinds_have_every_function(self):
        for p in ("Pl", "Vl"):
            for f in FNS: self.assertTrue(mgr_graph("%s %s" % (p, f)), (p, f))

    def test_writers_save_and_tell(self):
        for p in ("Pl", "Vl"):
            for f in WRITERS:
                g = mgr_graph("%s %s" % (p, f))
                self.assertTrue(calls(g, "Save Playlists"), (p, f))
                self.assertTrue(calls(g, p + " Changed") or calls(g, p + " Toggle Item"), (p, f))

    def test_toggle_appends_and_removes(self):
        for p in ("Pl", "Vl"):
            g = mgr_graph(p + " Toggle Item"); n = by_id(g)
            self.assertEqual(n["ad"]["function"], "Array_Add"); self.assertEqual(n["rm"]["function"], "Array_RemoveItem")
            ex = chains(g); self.assertTrue(any(c[:2] == ["bh:else", "ad"] for c in ex)); self.assertTrue(any("rm" in c and "bh" in c for c in ex))

    def test_moves_swap_only_between_two_valid_places(self):
        for name, br in (("Move Item", "bb"), ("Move", "bok")):
            for p in ("Pl", "Vl"):
                g = mgr_graph("%s %s" % (p, name)); n = by_id(g)
                self.assertEqual((n["v1"]["function"], n["v2"]["function"]), ("Array_IsValidIndex", "Array_IsValidIndex"))
                self.assertEqual(n[br]["in"]["Condition"], "@%s.ReturnValue" % ("both" if name == "Move Item" else "ok"))
                c = next(c for c in chains(g) if "sw" in c); self.assertLess(c.index(br), c.index("sw"))
                self.assertEqual(n["sw"]["function"], "Array_Swap")

    def test_one_next_id_for_both(self):
        for p in ("Pl", "Vl"):
            n = by_id(mgr_graph(p + " New")); self.assertEqual(n["gni"]["var"], "NextId"); self.assertEqual(n["snx"]["var"], "NextId")
            self.assertTrue(n["gni"]["class"].endswith("SG_Playlists")); self.assertTrue(n["snx"]["class"].endswith("SG_Playlists"))

    def test_item_types(self):
        import playlists as pl
        self.assertEqual(pl.KINDS["Pl"][2], "name"); self.assertEqual(pl.KINDS["Vl"][2], "string")

    def test_texts(self):
        for k in ("Playlist_Word", "Lbl_Playlists", "Menu_Playlist", "Playlist_DeleteYes"):
            self.assertEqual(len(strings.STRINGS[k]), len(strings.LANGS), k); self.assertIn(k, strings_fr.FR, k)
        for s in strings.STRINGS["Playlist_DeleteYes"]: self.assertIn("%s", s)



class PosePlaylists(unittest.TestCase):
    def test_sidebar_playlists_right_after_all(self):
        g = mgr_graph("Rebuild Pose Cats"); c = next(c for c in chains(g) if c[0] == "entry")
        self.assertEqual(c[-2:], ["aa", "plc"]); self.assertEqual(by_id(g)["plc"]["function"], "Pl Add Cats")
        self.assertTrue(any(c[0] == "plc" for c in chains(g)), "the first category comes after the playlists")
        a = mgr_graph("Pl Add Cats"); n = by_id(a)
        self.assertEqual(n["hi"]["in"]["caption"], "@hcap.text"); self.assertEqual(n["hcap"]["in"]["key"], "Lbl_Playlists")
        self.assertEqual(n["ti"]["in"]["slot"], "@k.ReturnValue"); self.assertEqual(n["kc"]["in"]["A"], "Pl:"); self.assertEqual(n["ni"]["in"]["slot"], "PlNew")
        ex = chains(a); self.assertTrue(any(c[0] == "fe:Completed" and "ni" in c for c in ex)); self.assertTrue(any(c[0] == "fe" and "ti" in c and "mt" in c for c in ex))

    def test_new_entry_makes_and_selects(self):
        g = mgr_graph("Select Pose Cat"); n = by_id(g)
        self.assertEqual(n["pk"]["function"], "Pl Pick Cat"); self.assertEqual(n["s"]["in"]["PoseCat"], "@pk.cat")
        p = mgr_graph("Pl Pick Cat"); pn = by_id(p)
        self.assertEqual(pn["isn"]["in"]["B"], "PlNew"); self.assertEqual(pn["nw"]["function"], "Pl New"); self.assertEqual(pn["sl"]["var"], "PoseList")
        self.assertTrue(calls(p, "Save Settings"))

    def test_rows_in_playlist_order(self):
        g = mgr_graph("Rebuild Poses"); n = by_id(g)
        self.assertEqual(n["pfs"]["function"], "Pl Fill Shown"); self.assertEqual(n["ff"]["in"]["Array"], "@gr1.PoseShow"); self.assertEqual(n["fe"]["in"]["Array"], "@gr2.PoseShow")
        self.assertEqual(n["fpl"]["in"], {"A": "@pf.yes", "B": "@nplo.ReturnValue"})   # no favourites block in a playlist
        f = mgr_graph("Pl Fill Shown"); fn_ = by_id(f)
        self.assertEqual(fn_["it"]["function"], "Pl Items"); self.assertEqual(fn_["fe"]["in"]["Array"], "@it.items")
        self.assertEqual(fn_["has"]["in"]["TargetArray"], "@gr.PoseRows"); self.assertEqual(fn_["add"]["function"], "Array_Add")
        self.assertFalse([x for x in f["nodes"] if "Sort" in str(x.get("function", ""))])
        self.assertEqual(by_id(mgr_graph("Pose Row Passes"))["ccat2"]["in"]["B"], "@gplo.PlOn")

    def test_pose_menu_rows(self):
        acts = [x["in"]["action"] for x in mgr_graph("On Pose Context")["nodes"] if x.get("function") == "Init" and "action" in x.get("in", {})]
        for a in ("Pl:Sub", "Pl:RemoveHere", "Pl:Earlier", "Pl:Later"): self.assertIn(a, acts)
        g = mgr_graph("On Pose Context"); n = by_id(g)
        conds = {x["in"]["Condition"] for x in g["nodes"] if x.get("kind") == "branch" and x["id"].startswith("cb")}
        self.assertIn("@gplon.PlOn", conds)

    def test_menu_rows_reach_the_playlists(self):
        g = mgr_graph("On Menu Action"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["plm_p"]["in"]["InPrefix"], "Pl:"); self.assertEqual(n["vlm_p"]["in"]["InPrefix"], "Vl:")
        self.assertEqual((n["plm_a"]["function"], n["vlm_a"]["function"]), ("Pl Menu Action", "Vl Menu Action"))
        self.assertIn(["bplm:else", "bvlm", "vlm_a"], ex)
        for p in ("Pl", "Vl"):
            a = mgr_graph(p + " Menu Action")
            for f in (p + " Submenu", p + " Delete", p + " Move", p + " Move Item", p + " Toggle Item", p + " New", "Close Menu"): self.assertTrue(calls(a, f), (p, f))
            self.assertTrue(calls(a, "Begin Rename"))
            self.assertFalse(any("sub" in c and "cm" in c for c in chains(a)), "the submenu row keeps the menu open")

    def test_sidebar_right_click_and_rename(self):
        g = mgr_graph("Take Off Slot"); self.assertEqual(by_id(g)["plx"]["function"], "Playlist Slot Context")
        self.assertIn(["entry", "plx", "bplx"], chains(g))
        s = mgr_graph("Playlist Slot Context"); self.assertTrue(calls(s, "Pl Tab Menu")); self.assertTrue(calls(s, "Vl Tab Menu"))
        t = mgr_graph("Pl Tab Menu"); acts = [x["in"]["action"] for x in t["nodes"] if x.get("function") == "Init"]
        self.assertEqual(acts, ["Pl:Rename", "Pl:Up", "Pl:Down", "Pl:DelAsk", "Cancel"])
        r = mgr_graph("Playlist Finish Rename"); self.assertTrue(calls(r, "Pl Rename")); self.assertTrue(calls(r, "Vl Rename"))
        import json
        w = next(a for a in json.load(open(os.path.join(H, "..", "..", "assets", "40_widgets.json")))["assets"] if a.get("path", "").endswith("/W_SlotTab"))
        names = [f["name"] for f in w["functions"]]
        for f in ("Begin Rename", "End Rename", "OnKeyUp"): self.assertIn(f, names)
        self.assertIn("Playlist Finish Rename", json.dumps(next(f for f in w["functions"] if f["name"] == "OnKeyUp")))

    def test_deleted_chosen_playlist_goes_back_to_all(self):
        g = mgr_graph("Pl Changed"); n = by_id(g)
        self.assertEqual(n["s0"]["in"]["PoseCat"], "None"); self.assertEqual(n["s1"]["in"]["PoseList"], "0")
        self.assertEqual(n["bb"]["in"]["Condition"], "@both.ReturnValue")
        self.assertTrue(calls(g, "Rebuild Pose Cats")); self.assertTrue(calls(g, "Rebuild Poses"))

    def test_counts(self):
        self.assertTrue(calls(mgr_graph("Count Pose Cats"), "Pl Count Cats"))
        c = mgr_graph("Pl Count Cats"); self.assertTrue(calls(c, "Bump Pose Count")); self.assertTrue(calls(c, "Pose Row Shown"))



class PlayPosePlaylist(unittest.TestCase):
    def test_tick_runs_before_the_repeat_tick(self):
        import json
        js = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json"))))
        self.assertIn('"plpt", "plt"', js); self.assertEqual(by_id(mgr_graph("Pl Play Tick"))["st"]["var"], "ListPlayTime")

    def test_tick_counts_only_while_a_playlist_plays(self):
        g = mgr_graph("Pl Play Tick"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["on"]["in"], {"A": "@gid.ListPlayId", "B": "0"}); self.assertEqual(n["b0"]["in"]["Condition"], "@on.ReturnValue")
        c = next(c for c in ex if c[0] == "entry"); self.assertLess(c.index("b0"), c.index("st"))

    def test_time_up_or_ended_without_repeat_changes_the_pose(self):
        g = mgr_graph("Pl Play Tick"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["up"]["function"], "GreaterEqual_FloatFloat"); self.assertEqual(n["up"]["in"]["B"], "@sec.ReturnValue")
        self.assertEqual(n["sec"]["in"]["B"], "60.0")   # never set -> 60 s
        self.assertIn("nx", next(c for c in ex if c[0] == "entry")); self.assertEqual(n["nx"]["function"], "Pl Play Next")
        self.assertEqual(n["go"]["in"], {"A": "@ended.ReturnValue", "B": "@nlo.ReturnValue"}); self.assertEqual(n["nlo"]["in"]["A"], "@glo.PoseLoop")
        self.assertIn(["bup:else", "bgo", "nx2"], ex)

    def test_ends_on_movement_death_scan_or_another_pose(self):
        g = mgr_graph("Pl Play Tick"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["still"]["in"]["B"], "0.1"); self.assertEqual(n["k1"]["in"], {"A": "@al.yes", "B": "@still.ReturnValue"})
        self.assertEqual(n["k2"]["in"], {"A": "@nsc.ReturnValue", "B": "@mine.ReturnValue"})
        self.assertIn(["bk:else", "stop2"], ex); self.assertIn(["bv:else", "stop"], ex); self.assertEqual(n["stop2"]["function"], "Pl Stop Play")

    def test_next_skips_missing_rows_and_wraps(self):
        g = mgr_graph("Pl Pick Next"); n = by_id(g)
        self.assertEqual(n["cand"]["function"], "Percent_IntInt"); self.assertEqual(n["cand"]["in"]["B"], "@n.ReturnValue")
        self.assertEqual(n["has"]["in"]["TargetArray"], "@gr.PoseRows"); self.assertEqual(n["take"]["in"], {"A": "@has.ReturnValue", "B": "@none.ReturnValue"})

    def test_change_is_a_stop_and_a_click_and_keeps_the_playlist(self):
        g = mgr_graph("Pl Play Next"); c = next(c for c in chains(g) if c[0] == "entry")
        self.assertEqual(c[-4:], ["b1", "sp", "pc", "b0"]); n = by_id(g)
        self.assertEqual((n["b1"]["in"]["ListPlayBusy"], n["b0"]["in"]["ListPlayBusy"]), ("true", "false")); self.assertEqual(n["pc"]["function"], "Pose Clicked")
        s = mgr_graph("Stop Pose Now"); self.assertEqual(next(c for c in chains(s) if c[0] == "entry")[1], "plq"); self.assertEqual(by_id(s)["plq"]["function"], "Pl Stop If Free")
        f = mgr_graph("Pl Stop If Free"); self.assertIn(["b:else", "sp"], chains(f)); self.assertEqual(by_id(f)["b"]["in"]["Condition"], "@gb.ListPlayBusy")
        r = next(c for c in chains(mgr_graph("Pose Loop Tick")) if c[0] == "entry"); self.assertEqual(r[r.index("plb1"):r.index("plb0") + 1], ["plb1", "sp", "plb0"])

    def test_click_on_a_tile_of_a_playlist_plays_it_from_there(self):
        # play test 2026-11-22: a click on a tile of the playlist shown starts the playlist at that pose (not only the pose);
        # no playlist shown: the running one jumps. Not for the pose the playlist runs right now.
        k = mgr_graph("Pl Click"); n = by_id(k)
        self.assertEqual(n["tid"]["in"]["B"], "@gid.ListPlayId"); self.assertEqual(n["tid"]["in"]["bPickA"], "@sp.ReturnValue"); self.assertEqual(n["it"]["in"], {"id": "@tid.ReturnValue"})
        self.assertEqual(n["pl"]["in"], {"id": "@tid.ReturnValue", "from": "@entry.name"}); self.assertEqual(n["cur"]["in"], {"A": "@same.ReturnValue", "B": "@runs.ReturnValue"})
        self.assertIn(["entry", "b", "it", "bh", "pl", "st2", "return"], chains(k))

    def test_props_swept_while_the_stopped_pose_blends_out(self):
        # play test 2026-11-22: a pose mod's glass (spawned by a notify, lives 8 s) stood in the next pose of a playlist - the stopped
        # montage blends out for 0.4 s and its notify spawns the prop again. Stop Pose notes the mods and what was there; the tick
        # destroys new actors while Jodi has no action animation and a montage still plays.
        s = mgr_graph("Stop Pose Now"); n = by_id(s); c = next(c for c in chains(s) if c[0] == "entry")
        self.assertEqual(c[c.index("bsw"):], ["bsw", "swk", "swm", "swm2", "swt", "kp", "cmr"]); self.assertIn(["bsw:else", "cmr"], chains(s))
        self.assertEqual(n["swk"]["in"], {"SweepKnown": "@gpk.PoseKnown"}); self.assertEqual(n["kp"]["function"], "Kill Pose Props")
        t = mgr_graph("Pose Prop Sweep Tick"); m = by_id(t)
        self.assertEqual(m["go"]["in"], {"A": "@mp.ReturnValue", "B": "@ncu.ReturnValue"}); self.assertEqual(m["mp"]["function"], "IsAnyMontagePlaying")
        self.assertIn(["entry", "b", "bv", "bg", "kp", "st"], chains(t)); self.assertIn(["bg:else", "s1"], chains(t))
        k = by_id(mgr_graph("Kill New Props")); self.assertEqual(k["has"]["in"]["TargetArray"], "@gpk.SweepKnown"); self.assertEqual(k["dst"]["function"], "K2_DestroyActor")
        # the montage's own mod counts too (a pack installed in two editions shares its rows)
        pc = mgr_graph("Pose Clicked"); q = by_id(pc); self.assertEqual(q["ppm"]["function"], "Pose Path Mod"); self.assertEqual(q["apk"]["function"], "Array_Append")
        pm = by_id(mgr_graph("Pose Path Mod")); self.assertEqual(pm["sw"]["in"]["InPrefix"], "/Game/Mod/"); self.assertEqual(pm["rc"]["in"]["Count"], "10")
        import json
        self.assertIn('"function": "Pose Prop Sweep Tick"', json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json")))))

    def test_posture_heading(self):
        g = mgr_graph("Rebuild Pose Cats"); n = by_id(g)
        self.assertEqual(n["pchc"]["key"] if "key" in n["pchc"] else "Lbl_PosePosture", "Lbl_PosePosture"); self.assertIn("Lbl_PosePosture", strings.STRINGS)
        c = chains(g); self.assertTrue(any(x[-5:] == ["bph", "pch_cr", "pchm", "pchi", "pcha"] for x in c)); self.assertTrue(any(x[0] == "bph:else" for x in c))

    def test_click_on_a_tile_of_the_playing_playlist_jumps(self):
        g = mgr_graph("Pose Clicked"); self.assertIn(["bcpz:else", "plk", "bplk"], chains(g)); self.assertEqual(by_id(g)["plk"]["function"], "Pl Click")
        k = mgr_graph("Pl Click"); n = by_id(k)
        self.assertEqual(n["same"]["in"], {"A": "@glr.ListPlayRow", "B": "@entry.name"}); self.assertEqual(n["pl"]["function"], "Pl Play"); self.assertEqual(n["pl"]["in"]["from"], "@entry.name")

    def test_links_and_slider(self):
        g = mgr_graph("Rebuild Pose Links"); self.assertTrue(calls(g, "Pl Add Links"))
        a = mgr_graph("Pl Add Links"); n = by_id(a)
        self.assertEqual((n["lac"]["in"]["A"], n["lac"]["in"]["B"]), ("PlStop", "PlPlay")); self.assertEqual(n["sin"]["in"]["key"], "PlaylistSecs")
        self.assertEqual((n["sin"]["in"]["min"], n["sin"]["in"]["max"], n["sin"]["in"]["step"]), ("10.0", "600.0", "5.0"))
        import gen_manager_ui as ui
        acts = {a_: f for a_, f, _ in ui.MENU_ACTIONS}; self.assertEqual((acts["PlPlay"], acts["PlStop"]), ("Pl Play Shown", "Stop Pose Now"))
        self.assertTrue(calls(mgr_graph("Select Pose Cat"), "Rebuild Pose Links"))
        ls = mgr_graph("Link Slider Changed"); self.assertEqual(by_id(ls)["ss"]["var"], "PlaylistSecs"); self.assertTrue(calls(ls, "Save Settings Soon"))

    def test_emptied_playing_playlist_stops(self):
        g = mgr_graph("Pl Changed"); n = by_id(g); self.assertEqual(n["pst"]["in"], {"A": "@ppl.ReturnValue", "B": "@pem.ReturnValue"}); self.assertEqual(n["psp"]["function"], "Stop Pose Now")



class PoseMute(unittest.TestCase):
    def test_tick_stops_only_this_pose_s_sound(self):
        g = mgr_graph("Pose Mute Tick"); n = by_id(g)
        self.assertEqual(n["mut"]["in"], {"TargetArray": "@gm2.PoseMuted", "ItemToFind": "@gcu.Action Animation Name Current"})
        self.assertEqual(n["bvm"]["in"]["Condition"], "@vm.ReturnValue"); self.assertEqual(n["vm"]["in"]["Object"], "@mu.Music")
        self.assertEqual(n["same"]["in"], {"A": "@ms.Sound", "B": "@br.Sound"}); self.assertEqual(n["a1"]["in"], {"A": "@same.ReturnValue", "B": "@vs.ReturnValue"})
        c = next(c for c in chains(g) if c[0] == "entry"); self.assertEqual(c[:9], ["entry", "ba", "bv", "bm", "row", "cgs", "bvm", "bs", "stop"])
        self.assertEqual(n["stop"]["function"], "Stop"); self.assertEqual(len([x for x in g["nodes"] if x.get("function") == "Stop"]), 1)

    def test_tick_runs_every_frame(self):
        import json
        self.assertIn('"plpt", "plt", "pmt"', json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json")))))

    def test_menu_row_only_with_a_sound(self):
        g = mgr_graph("On Pose Context"); rows = {x["in"]["action"]: x for x in g["nodes"] if x.get("function") == "Init" and "action" in x.get("in", {})}
        self.assertEqual(rows["PoseMute"]["in"]["caption"], "@mutx.ReturnValue")
        self.assertIn("@phs.yes", {x["in"]["Condition"] for x in g["nodes"] if x.get("kind") == "branch" and x["id"].startswith("cb")})
        self.assertIn("phs", next(c for c in chains(g) if c[0] == "entry"))
        n = by_id(g); self.assertEqual((n["muu"]["in"]["key"], n["mum"]["in"]["key"]), ("Menu_PoseUnmute", "Menu_PoseMute"))
        import gen_manager_ui as ui
        self.assertIn(("PoseMute", "Toggle Pose Muted", "ContextItem"), ui.MENU_ACTIONS)

    def test_saved_and_marked(self):
        t = mgr_graph("Toggle Pose Muted"); self.assertTrue(calls(t, "Save Settings")); self.assertTrue(calls(t, "Refresh Pose Marks"))
        self.assertTrue(calls(mgr_graph("Refresh Pose Marks"), "Set Sound Muted")); self.assertTrue(calls(mgr_graph("Rebuild Poses"), "Set Sound Muted"))
        import json
        w = next(a for a in json.load(open(os.path.join(H, "..", "..", "assets", "40_widgets.json")))["assets"] if a.get("path", "").endswith("/W_ClothesButton"))
        f = next(f for f in w["functions"] if f["name"] == "Set Sound Muted"); self.assertIn("T_SoundOff", json.dumps(f)); self.assertIn("T_Sound\"", json.dumps(f))

    def test_stub_and_texture(self):
        import json, gen_textures
        st = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "10_stubs.json")))); self.assertIn('"Music"', st)
        self.assertEqual(gen_textures.T_SOUND_OFF.rsplit("/", 1)[-1], "T_SoundOff")


if __name__ == "__main__": unittest.main()
