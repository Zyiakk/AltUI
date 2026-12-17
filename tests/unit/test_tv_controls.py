"""2026-11-22 (spec 2026-11-22-playlists-tv-controls-design): the TV tab's controls - skip 20 s / 60 s back and on, repeat the
title (the media player loops), volume (the TV's sound component), saved and applied to every TV at level start."""
import unittest, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_fol_tab import mgr_graph
from test_slot_colors_per_save import chains
import strings


def calls(g, f): return [n for n in g["nodes"] if n.get("function") == f]
def by_id(g): return {n["id"]: n for n in g["nodes"]}


class TvControls(unittest.TestCase):
    def test_skip_stays_inside_the_video(self):
        g = mgr_graph("Tv Skip"); n = by_id(g)
        self.assertEqual(n["to"]["in"], {"A": "@now.ReturnValue", "B": "@entry.secs"})
        self.assertEqual(n["cl"]["function"], "FClamp"); self.assertEqual((n["cl"]["in"]["Min"], n["cl"]["in"]["Max"]), ("0.0", "@endp.ReturnValue"))
        self.assertEqual(n["end"]["in"], {"A": "@dur.ReturnValue", "B": "1.0"}); self.assertEqual(n["endp"]["function"], "FMax")
        self.assertEqual(n["seek"]["function"], "Seek"); self.assertEqual(n["seek"]["in"]["Time"], "@ts.ReturnValue"); self.assertEqual(n["ts"]["function"], "FromSeconds")

    def test_skip_needs_a_tv_that_is_on_with_an_open_video(self):
        g = mgr_graph("Tv Skip"); n = by_id(g); c = next(c for c in chains(g) if c[0] == "entry")
        self.assertEqual(c[:6], ["entry", "bv", "bw", "bp", "bd", "seek"]); self.assertEqual(n["bw"]["in"]["Condition"], "@wk.is working")
        self.assertEqual(n["has"]["in"], {"A": "@dur.ReturnValue", "B": "0.0"})
        self.assertFalse([c for c in chains(g) if c[0].endswith(":else")])

    def test_four_skip_links(self):
        import gen_manager_ui as ui, playlists as pl
        self.assertEqual(pl.SKIPS, (-60, -20, 20, 60)); acts = {a: f for a, f, _ in ui.MENU_ACTIONS}
        self.assertEqual([acts[k] for k in ("TvSkipB60", "TvSkipB20", "TvSkipF20", "TvSkipF60")], ["Tv Skip Back 60", "Tv Skip Back 20", "Tv Skip On 20", "Tv Skip On 60"])
        for f, secs in (("Tv Skip Back 60", "-60.0"), ("Tv Skip Back 20", "-20.0"), ("Tv Skip On 20", "20.0"), ("Tv Skip On 60", "60.0")):
            self.assertEqual(by_id(mgr_graph(f))["s"]["in"]["secs"], secs)
        g = mgr_graph("Tv Add Controls"); a = [x["in"]["action"] for x in g["nodes"] if x.get("function") == "Init" and "action" in x.get("in", {})]
        self.assertEqual(a, ["TvSkipB60", "TvSkipB20", "TvSkipF20", "TvSkipF60", "TvRepeat"])
        self.assertIn(["bw:else", "sw_cr"], chains(g), "off: only the volume slider")

    def test_repeat_is_saved_and_set_on_the_player(self):
        g = mgr_graph("Tv Toggle Repeat"); self.assertTrue(calls(g, "Save Settings")); self.assertTrue(calls(g, "Tv Apply Sound")); self.assertEqual(by_id(g)["s"]["var"], "TvRepeat")
        a = mgr_graph("Tv Apply Sound"); n = by_id(a)
        # measured 2026-11-22: a looping player does not keep the TV from going on -> never looping, Tv End Tick repeats
        self.assertEqual(n["sl"]["function"], "SetLooping"); self.assertEqual(n["sl"]["in"]["Looping"], "false")
        e = mgr_graph("Tv End Tick"); m = by_id(e)
        self.assertEqual(m["br"]["in"]["Condition"] if "Condition" in m["br"].get("in", {}) else "@gr.TvRepeat", "@gr.TvRepeat")
        # play-test video 2026-11-22: opening the old file right after the TV opened the next one lost - the next video played under
        # the old index. Now: Seek 0 shortly before the end (the video never ends); an end seen all the same brings the title back
        # only once the TV's own open is done (TvForcePending).
        self.assertEqual(m["sk"]["function"], "Seek"); self.assertEqual(m["l2"]["in"], {"A": "@l1.ReturnValue", "B": "@gr.TvRepeat"}); self.assertIn(["bfp:else", "bl", "sk", "lnj"], chains(e))
        self.assertEqual(m["fsc"]["in"]["current video index"], "@gfi.TvForceIdx"); self.assertEqual(m["fpv"]["in"]["index"], "@gfi.TvForceIdx")
        self.assertIn(["entry", "bv", "bw", "bp", "bfp", "bfo", "fp0", "fz", "fsc", "fpv", "fnj"], chains(e))
        self.assertEqual(m["z0"]["function"], "Array_Set"); self.assertEqual(m["z0"]["in"]["Index"], "@gli.TvLastIdx")
        self.assertIn(["bw:else", "r0", "r1"], chains(e)); self.assertFalse(any(n_.get("function") == "Play Video" and i != "fpv" for i, n_ in m.items()))
        for f in ("Tv Skip", "Tv Play File", "Tv Set List"): self.assertEqual(by_id(mgr_graph(f))["nj"]["var"], "TvLastDur", f)
        import json
        self.assertIn('"function": "Tv End Tick"', json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json")))))
        self.assertEqual(ui_actions()["TvRepeat"], "Tv Toggle Repeat")

    def test_volume_on_every_tv(self):
        a = mgr_graph("Tv Apply Sound"); n = by_id(a)
        self.assertEqual(n["all"]["function"], "GetAllActorsOfClass"); self.assertIn(["fe", "bm", "sv", "bp", "sl"], [c[:5] for c in chains(a)])
        self.assertEqual(n["sv"]["function"], "SetVolumeMultiplier"); self.assertEqual(n["vol"]["in"], {"A": "1.0", "B": "@gq.TvQuiet"})
        self.assertIn(["bm:else", "bp"], chains(a))

    def test_volume_saved_as_quiet(self):
        g = mgr_graph("Tv Set Volume"); n = by_id(g)
        self.assertEqual(n["f"]["in"], {"A": "@entry.pct", "B": "100.0"}); self.assertEqual(n["q"]["in"], {"A": "1.0", "B": "@f.ReturnValue"}); self.assertEqual(n["s"]["var"], "TvQuiet")
        self.assertTrue(calls(g, "Save Settings Soon")); self.assertTrue(calls(g, "Tv Apply Sound"))
        ls = mgr_graph("Link Slider Changed"); self.assertEqual(by_id(ls)["isv"]["in"]["B"], "TvVolume"); self.assertEqual(by_id(ls)["tv"]["function"], "Tv Set Volume")
        c = by_id(mgr_graph("Tv Add Controls")); self.assertEqual((c["sin"]["in"]["key"], c["sin"]["in"]["min"], c["sin"]["in"]["max"], c["sin"]["in"]["step"]), ("TvVolume", "0.0", "200.0", "5.0"))
        self.assertEqual(n["c"]["in"]["Min"], "-1.0"); self.assertEqual(by_id(mgr_graph("Tv Apply Sound"))["vc"]["in"]["Max"], "2.0")

    def test_applied_at_level_start_and_after_switching_on(self):
        import json
        js = json.dumps(json.load(open(os.path.join(H, "..", "..", "assets", "50_manager_ui.json"))))
        self.assertIn('"FunctionName": "Tv Apply Sound"', js); self.assertTrue(calls(mgr_graph("Tv On"), "Tv Apply Sound"))

    def test_texts(self):
        for k in ("Btn_TvBack60", "Btn_TvBack20", "Btn_TvFwd20", "Btn_TvFwd60", "Btn_TvRepeatOn", "Btn_TvRepeatOff", "Lbl_TvVolume"): self.assertEqual(len(strings.STRINGS[k]), len(strings.LANGS), k)
        for s in strings.STRINGS["Lbl_TvVolume"]: self.assertIn("%s", s)

    def test_no_log_lines_without_the_measuring_switch(self):
        import gen_manager_ui as ui
        if ui.TVLOG: self.skipTest("measuring build")
        for f in ("Tv Skip", "Tv Apply Sound", "Tv Log Tick", "Tv End Tick"): self.assertFalse(calls(mgr_graph(f), "Log Line"), f)


def ui_actions():
    import gen_manager_ui as ui
    return {a: f for a, f, _ in ui.MENU_ACTIONS}


if __name__ == "__main__": unittest.main()
