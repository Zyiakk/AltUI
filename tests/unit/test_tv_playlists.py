"""2026-11-22 (spec 2026-11-22-playlists-tv-controls-design): video playlists in the TV tab. The TV plays a playlist by itself: it
gets the playlist's files as its Videos (Tv Set List), the places the videos were left at move along by file name."""
import unittest, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_slot_colors_per_save import chains


def calls(g, f): return [n for n in g["nodes"] if n.get("function") == f]
def by_id(g): return {n["id"]: n for n in g["nodes"]}


class TvPlaylists(unittest.TestCase):
    def test_set_list_order_of_steps(self):
        g = mgr_graph("Tv Set List"); n = by_id(g); ex = chains(g)
        c = next(c for c in ex if c[0] == "entry"); self.assertEqual(c, ["entry", "bv", "sy", "bany", "cf", "sk", "nj", "rst", "f1"])
        self.assertEqual(n["rst"]["function"], "Restore Current Playback Time")           # the playing video's place first
        self.assertEqual(n["mad"]["function"], "Map_Add"); self.assertEqual(n["mad"]["in"]["Key"], "@f1.Array Element")   # then every place by file
        self.assertIn(["f1", "bt", "mad"], ex)
        self.assertEqual(n["svd"]["var"], "Videos"); self.assertEqual(n["rsz"]["function"], "Array_Resize")
        self.assertIn(["svd", "rsz", "f3"], ex); self.assertIn(["f3", "stt"], ex)
        self.assertEqual(n["stt"]["in"]["Item"], "@mf.Value"); self.assertEqual(n["mf"]["in"]["Key"], "@f3.Array Element")

    def test_set_list_keeps_the_current_video_or_starts_the_first(self):
        g = mgr_graph("Tv Set List"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["at"]["in"]["ItemToFind"], "@gk.TvKeepFile"); self.assertIn(["f3:Completed", "sat", "bk", "sci", "sal"], ex)
        self.assertIn(["bk:else", "sc0", "bw", "pv", "sal"], ex); self.assertEqual(n["sc0"]["in"]["current video index"], "0"); self.assertEqual(n["pv"]["in"]["index"], "0")

    def test_empty_or_unknown_playlist_means_all_videos(self):
        g = mgr_graph("Tv Set List"); n = by_id(g); ex = chains(g)
        self.assertIn(["f2:Completed", "be", "sall", "id0", "svd"], ex); self.assertEqual(n["sall"]["in"]["TvNewVideos"], "@gav2.TvAllVideos"); self.assertEqual(n["id0"]["in"]["TvIdTmp"], "0")
        self.assertEqual(n["has"]["in"]["TargetArray"], "@gav.TvAllVideos")   # only files that exist

    def test_never_switched_on_nothing_happens(self):
        g = mgr_graph("Tv Set List"); n = by_id(g)
        self.assertEqual(n["bany"]["in"]["Condition"], "@any.ReturnValue"); self.assertFalse(any(c[0] == "bany:else" for c in chains(g)))

    def test_whole_list_is_taken_only_while_no_playlist_is_active(self):
        g = mgr_graph("Tv Sync Actor"); n = by_id(g); ex = chains(g)
        self.assertEqual(n["none"]["in"], {"A": "@gal.TvActiveList", "B": "0"}); self.assertIn(["entry", "bs", "bn", "sav"], ex)
        self.assertIn(["bs:else", "s0", "c1", "c2", "sla", "bn"], ex)   # another TV (level loaded): no playlist active, lists forgotten

    def test_playing_mark_follows_the_file(self):
        # play test 2026-11-22: after a video went into the active playlist the mark stayed on the video played last
        g = mgr_graph("Poll Tv"); n = by_id(g)
        self.assertEqual(n["fc"]["in"], {"A": "@gcf0.TvCurFile", "B": "@gsf.TvShownFile"}); self.assertEqual(n["ixc"]["in"], {"A": "@ixc0.ReturnValue", "B": "@fc.ReturnValue"})
        self.assertIn(["bon:else", "tcf", "bix", "ssi", "ssf", "sts", "fe"], chains(g)); self.assertEqual(by_id(mgr_graph("Rebuild Tv"))["ssf"]["var"], "TvShownFile")

    def test_play_file_sets_the_index_itself(self):
        g = mgr_graph("Tv Play File"); n = by_id(g)
        self.assertEqual(n["oth"]["in"], {"A": "@gal.TvActiveList", "B": "@entry.list"}); self.assertEqual(n["sl"]["function"], "Tv Set List")
        self.assertEqual(n["pv"]["in"]["index"], "@gat.TvCntTmp"); self.assertEqual(n["sci"]["in"]["current video index"], "@gat.TvCntTmp")

    def test_sidebar(self):
        g = mgr_graph("Rebuild Tv"); self.assertTrue(calls(g, "Tv Add Cats")); self.assertTrue(calls(g, "Tv Rows Fill")); self.assertTrue(calls(g, "Tv Sync Actor"))
        self.assertIn(["bv:else", "tcat0", "stn"], chains(g))   # the playlists are listed without a TV too
        a = mgr_graph("Tv Add Cats"); n = by_id(a)
        self.assertEqual(n["ia"]["in"]["slot"], "Vl:0"); self.assertEqual(n["capA"]["in"]["key"], "Tv_All"); self.assertEqual(n["hcap"]["in"]["key"], "Lbl_Playlists")
        self.assertEqual(n["kc"]["in"]["A"], "Vl:"); self.assertEqual(n["ni"]["in"]["slot"], "VlNew")
        s = mgr_graph("Select Slot"); self.assertIn(["entry", "bptv", "stvl"], chains(s)); self.assertEqual(by_id(s)["stvl"]["function"], "Select Tv List")
        l = mgr_graph("Select Tv List"); self.assertTrue(calls(l, "Vl New")); self.assertTrue(calls(l, "Rebuild Tv"))
        self.assertTrue(calls(mgr_graph("Select Page"), "Tv Open Page"))

    def test_rows_of_the_list_shown_and_highlight_by_file(self):
        g = mgr_graph("Rebuild Tv"); n = by_id(g)
        self.assertEqual(n["fe"]["in"]["Array"], "@grf.TvRowFiles"); self.assertEqual(n["req"]["in"], {"A": "@fe.Array Element", "B": "@gcf.TvCurFile"})
        self.assertEqual(n["rky"]["function"], "Set Key"); self.assertEqual(n["rky"]["in"]["key"], "@ain.ReturnValue")
        f = mgr_graph("Tv Rows Fill"); fn_ = by_id(f); self.assertEqual(fn_["has"]["in"]["TargetArray"], "@gav2.TvAllVideos"); self.assertEqual(fn_["it"]["function"], "Vl Items")
        p = mgr_graph("Poll Tv"); self.assertEqual(by_id(p)["eq"]["in"], {"A": "@rfg.Item", "B": "@gcf.TvCurFile"}); self.assertTrue(calls(p, "Tv Cur File"))

    def test_video_menu(self):
        g = mgr_graph("Nav Row Context"); acts = [x["in"]["action"] for x in g["nodes"] if x.get("function") == "Init"]
        self.assertEqual(acts, ["Vl:Sub", "Vl:RemoveHere", "Vl:Earlier", "Vl:Later", "Cancel"]); self.assertEqual(by_id(g)["sf"]["var"], "TvContextFile")
        self.assertEqual(by_id(g)["bl"]["in"]["Condition"], "@inl.ReturnValue")
        import json
        w = next(a for a in json.load(open(os.path.join(H, "..", "..", "assets", "40_widgets.json")))["assets"] if a.get("path", "").endswith("/W_NavRow"))
        self.assertIn("Nav Row Context", json.dumps(next(f for f in w["functions"] if f["name"] == "OnMouseButtonDown")))
        a = mgr_graph("Vl Menu Action"); self.assertTrue([x for x in a["nodes"] if x.get("var") == "TvContextFile"]); self.assertTrue([x for x in a["nodes"] if x.get("var") == "TvShownList"])

    def test_active_playlist_follows_changes_at_once(self):
        g = mgr_graph("Vl Changed"); n = by_id(g)
        self.assertEqual(n["act"]["in"], {"A": "@gal.TvActiveList", "B": "@entry.id"}); self.assertIn(["entry", "ba", "sl", "bo"], chains(g)); self.assertEqual(n["sl"]["function"], "Tv Set List")

    def test_state_line_names_the_playlist(self):
        g = mgr_graph("Tv Status"); n = by_id(g)
        self.assertEqual(n["tol"]["in"]["key"], "Tv_OnList"); self.assertEqual(n["rl2"]["in"]["From"], "%p"); self.assertEqual(n["son"]["in"]["bPickA"], "@act.ReturnValue")
        self.assertEqual(n["tle"]["in"]["key"], "Tv_ListEmpty")

    def test_panel_has_the_sidebar(self):
        import json
        js = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "40_widgets.json"))))
        for k in ("TvCats", "TvCatScroll", "TvControls", "Add Tv Cat", "Clear Tv Cats"): self.assertIn('"%s"' % k, js)


if __name__ == "__main__": unittest.main()
