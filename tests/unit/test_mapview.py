"""AltMapsUI stage 6 (internal design notes): BPI_AltUIMapView, the map in the main menu, map pictures."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_options_cats import graph, calls
import navmap as nm, gen_manager as gm


def g(name): return graph("50_manager_ui.json", name)
def js(gr): return json.dumps(gr)
def pairs(gr): return {(c[k], c[k + 1]) for c in gr["exec"] for k in range(len(c) - 1)}
def nodes(gr): return {n["id"]: n for n in gr["nodes"]}
def src(pin): return pin[1:].split(".")[0]
def reach(p, start):
    """Exec nodes reachable from `start` (a node id or an "id:pin" output) over the edge pairs p."""
    seen, todo = set(), [start]
    while todo:
        a = todo.pop()
        for x, y in p:
            if x == a and y not in seen: seen.add(y); todo.append(y)
    return seen
def init_of(gr, action):
    """The W_MapText Init node of the link with this action."""
    return [i for i, n in nodes(gr).items() if n.get("function") == "Init" and n.get("in", {}).get("action") == action]
def assets(file): return json.load(open(os.path.join(H, "..", "..", "assets", file)))["assets"]


class Interface(unittest.TestCase):
    def test_interface_asset(self):
        a = [x for x in assets("30_manager.json") if x["path"] == nm.BPI_MAPVIEW]
        self.assertEqual(len(a), 1); f = {x["name"]: x for x in a[0]["functions"]}
        self.assertEqual(sorted(f), sorted([nm.FN_HAS, nm.FN_SHOW, nm.FN_VERSION]))
        self.assertEqual([p["name"] for p in f[nm.FN_HAS]["inputs"]], ["Level"]); self.assertEqual([p["name"] for p in f[nm.FN_HAS]["outputs"]], ["Has"])
        self.assertEqual([p["name"] for p in f[nm.FN_SHOW]["inputs"]], ["Level", "Back"]); self.assertFalse(f[nm.FN_SHOW].get("outputs"))

    def test_manager_implements_it(self):
        m = [x for x in assets("50_manager_ui.json") if x["path"].endswith("/BP_AltUIManager")][0]
        self.assertIn(nm.BPI_MAPVIEW, m["interfaces"])
        r = g(nm.FN_HAS); j = js(r)
        self.assertIn("DirectoryExists", j); self.assertIn("MapHome", j); self.assertIn(nm.MAP_DIR, j); self.assertIn(nm.STYLE_DIRS[0], j)
        self.assertNotIn("MapOn", j)                      # A33: tiles are shown whether the map is switched on or not
        self.assertIn('"1"', js(g(nm.FN_VERSION)))

    def test_home_saved_and_recorded(self):
        self.assertIn("MapHome", [s[0] for s in gm.SETTINGS])
        t = g("Map Tick"); self.assertIn("MapHome", js(t)); self.assertIn("Map_Add", js(t))

    def test_new_level_saved_soon(self):
        """A level new to MapHome is saved (deferred) - else the .sav only gets it with the next changed setting (review of task 1)."""
        t = g("Map Tick"); N = {n["id"]: n for n in t["nodes"]}
        add = [i for i, n in N.items() if n.get("function") == "Map_Add" and n["in"]["TargetMap"].endswith(".MapHome")]; self.assertEqual(len(add), 1); add = add[0]
        has = [i for i, n in N.items() if n.get("function") == "Map_Contains" and n["in"]["TargetMap"].endswith(".MapHome")]; self.assertEqual(len(has), 1)
        br = [i for i, n in N.items() if n["kind"] == "branch" and n.get("in", {}).get("Condition") == "@%s.ReturnValue" % has[0]]; self.assertEqual(len(br), 1); br = br[0]
        self.assertEqual(N[add]["in"]["Key"].split(".")[1], "MapLevel"); self.assertEqual(N[has[0]]["in"]["Key"].split(".")[1], "MapLevel")
        pairs = {(c[k], c[k + 1]) for c in t["exec"] for k in range(len(c) - 1)}
        self.assertIn((br, add), pairs)                                               # known level: only the add
        sv = [b for a, b in pairs if a == br + ":else"]; self.assertEqual(len(sv), 1)   # new level: Save Settings Soon, then the add
        self.assertEqual(N[sv[0]].get("function"), "Save Settings Soon"); self.assertIn((sv[0], add), pairs)
        self.assertFalse(any(add in c[:c.index(br)] for c in t["exec"] if br in c))     # asked before the add, not after

    def test_map_has_wiring(self):
        h = g(nm.FN_HAS); N = {n["id"]: n for n in h["nodes"]}
        ret = [s for s, d in h["links"] if d == "return.Has"]; self.assertEqual(len(ret), 1)
        ok = N[ret[0].split(".")[0]]; self.assertEqual(ok["function"], "BooleanAND")
        fed = {N[v[1:].split(".")[0]]["function"] for v in ok["in"].values()}; self.assertEqual(fed, {"Map_Contains", "BooleanOR"})
        self.assertIn("@entry.Level", [n.get("in", {}).get("InName") for n in N.values()])
        # any style folder counts (MapOneStyle writes only the active style): OR over a DirectoryExists per STYLE_DIRS entry
        def leaves(nid):
            n = N[nid]
            if n["function"] != "BooleanOR": return [nid]
            return [x for v in n["in"].values() for x in leaves(v[1:].split(".")[0])]
        orr = [v for v in ok["in"].values() if N[v[1:].split(".")[0]]["function"] == "BooleanOR"][0][1:].split(".")[0]
        de = leaves(orr); self.assertEqual({N[x]["function"] for x in de}, {"DirectoryExists"})
        dirs = set()
        for x in de:
            c = N[N[x]["in"]["InPath"][1:].split(".")[0]]; dirs.add(c["in"]["B"])
        self.assertEqual(dirs, {"/" + d for d in nm.STYLE_DIRS})
        # pure: only entry -> return on the exec chain, one return
        self.assertEqual(pairs(h), {("entry", "return")})
        self.assertFalse([n for n in h["nodes"] if n["id"].startswith("return")])   # the one implicit return, no return_new


class MenuWidget(unittest.TestCase):
    def test_widget(self):
        w = assets("40_widgets.json"); paths = [a["path"] for a in w]
        mm = [a for a in w if a["path"] == nm.W_MAPMENU][0]; t = json.dumps(mm["widget_tree"])
        for name in ("MapFullLinks", "MapFullLabel", "MapFullClose", '"FullMap"'): self.assertIn(name, t)
        self.assertNotIn("MapFullLegend", t)                                       # no live markers, no legend in the menu view
        names = [f["name"] for f in mm["functions"]]
        for f in ("Clear Map Links", "Add Map Link", "Add Map Close", "Set Map Label", "Set Pad", "Get Full Map", "OnKeyDown", "OnKeyUp",
                  "OnMouseButtonDown", "OnMouseButtonUp", "OnMouseWheel"): self.assertIn(f, names)
        ku = [f for f in mm["functions"] if f["name"] == "OnKeyUp"][0]["graph"]; self.assertIn("Map Menu Close", json.dumps(ku)); self.assertIn("Escape", json.dumps(ku))
        self.assertLess(paths.index([a["path"] for a in w if a["path"].endswith("/W_NavMap")][0]), paths.index(nm.W_MAPMENU))
        sf = [a for a in w if a["path"].endswith("/W_ShotFrame")][0]; self.assertIn("Set Hint", [f["name"] for f in sf["functions"]])

    def test_menu_widget_focusable(self):
        """SetInputMode_GameAndUIEx / SetKeyboardFocus (Map Menu Open) need a focusable W_MapMenu, else Esc never reaches its OnKeyUp."""
        mm = [a for a in assets("40_widgets.json") if a["path"] == nm.W_MAPMENU][0]
        self.assertEqual(mm.get("defaults", {}).get("bIsFocusable"), "true")


class MenuView(unittest.TestCase):
    def test_show_event_opens(self):
        eg = [x for x in assets("50_manager_ui.json") if x["path"].endswith("/BP_AltUIManager")][0]
        self.assertIn(nm.FN_SHOW, json.dumps(eg)); self.assertIn("Map Menu Open", json.dumps(eg))

    def test_open(self):
        r = g("Map Menu Open"); j = js(r)
        for s in ("SceneOn", "MapHome", "Map_Find", "MapMenuOn", "MapMenuBack", "AddToViewport", "SetInputMode_GameAndUIEx", "SetKeyboardFocus",
                  "Get Full Map", "Set Pad", "MapCX", "MapCY", "MapShowBand", "MapBand", "MapOut", "GetPlayerController"): self.assertIn(s, j, s)
        for v in ("MapTex", "MapMiss"): self.assertIn(v, j)                              # the cache of another level goes
        for f in ("Map Show Label", "Map Rebuild Links", "Map Redraw"): self.assertTrue(calls(r, f), f)

    def test_open_sets_manager_on_widget_and_full_map(self):
        """W_MapMenu (Esc -> Map Menu Close) and its FullMap (mouse, wheel -> Map Press / Move / Release / Wheel) both report to us."""
        r = g("Map Menu Open"); mgr = [n for n in r["nodes"] if n["kind"] == "set" and n.get("var") == "Manager"]
        self.assertEqual(sorted(n["class"] for n in mgr), sorted([nm.W_MAPMENU, nm.W_NAVMAP]))

    def test_menu_tick_redraws(self):
        """Opened before its first layout, the view has no size yet (Map Read Size keeps the old one): redrawn every REDRAW_EVERY seconds
        while open, as Map Poll does in the Navigation tab - from the manager's tick, also with the map switched off (A33)."""
        r = g("Map Menu Tick"); j = js(r); self.assertIn("MapMenuOn", j); self.assertTrue(calls(r, "Map Redraw")); self.assertNotIn('"MapOn"', j)
        eg = [x for x in assets("50_manager_ui.json") if x["path"].endswith("/BP_AltUIManager")][0]["event_graph"]
        tick = [n for n in eg["nodes"] if n.get("function") == "Map Menu Tick"]; self.assertEqual(len(tick), 1)
        self.assertTrue(any(tick[0]["id"] in c for c in eg["exec"]))

    def test_home_inside_floor_saved(self):
        """A36: the tick keeps MapHomeIn[level] = MapBand (her inside floor, also while outside) right after MapHome; saved like MapHome."""
        self.assertIn("MapHomeIn", [s[0] for s in gm.SETTINGS]); self.assertIn("MapHomeIn", [v["name"] for v in nm.SG_VARS])
        t = g("Map Tick"); N = nodes(t)
        hi = [i for i, n in N.items() if n.get("function") == "Map_Add" and n["in"]["TargetMap"].endswith(".MapHomeIn")]; self.assertEqual(len(hi), 1); hi = hi[0]
        self.assertEqual(N[src(N[hi]["in"]["Value"])].get("var"), "MapBand"); self.assertEqual(N[hi]["in"]["Key"].split(".")[1], "MapLevel")
        h = [i for i, n in N.items() if n.get("function") == "Map_Add" and n["in"]["TargetMap"].endswith(".MapHome")][0]
        self.assertIn((h, hi), pairs(t))

    def test_open_bands_from_home(self):
        """Map Menu Open: MapBand = MapHomeIn[level] (the inside floor), MapShowBand = MapHome[level].Z, MapOut = (that == OUT_BAND)."""
        r = g("Map Menu Open"); N = nodes(r); st = {n["var"]: n for n in N.values() if n["kind"] == "set"}
        fi = N[src(st["MapBand"]["in"]["MapBand"])]; self.assertEqual(fi["function"], "Map_Find"); self.assertTrue(fi["in"]["TargetMap"].endswith(".MapHomeIn"))
        self.assertTrue(st["MapBand"]["in"]["MapBand"].endswith(".Value"))
        tr = N[src(st["MapShowBand"]["in"]["MapShowBand"])]; self.assertEqual(tr["function"], "FTrunc"); self.assertTrue(tr["in"]["A"].endswith(".Z"))
        bv = N[src(tr["in"]["A"])]; self.assertEqual(bv["function"], "BreakVector"); hf = N[src(bv["in"]["InVec"])]
        self.assertEqual(hf["function"], "Map_Find"); self.assertTrue(hf["in"]["TargetMap"].endswith(".MapHome"))
        eq = N[src(st["MapOut"]["in"]["MapOut"])]; self.assertEqual(eq["function"], "EqualEqual_IntInt")
        self.assertEqual(eq["in"]["A"], st["MapShowBand"]["in"]["MapShowBand"]); self.assertEqual(eq["in"]["B"], str(nm.OUT_BAND))

    def test_close_releases_back(self):
        r = g("Map Menu Close"); N = nodes(r); p = pairs(r)
        sbn = [i for i, n in N.items() if n["kind"] == "set" and n.get("var") == "MapMenuBack"]; self.assertEqual(len(sbn), 1)
        self.assertEqual(N[sbn[0]]["in"]["MapMenuBack"], "None")
        kf = [i for i, n in N.items() if n.get("function") == "SetKeyboardFocus"][0]; j = [b for a, b in p if a == kf]; self.assertEqual(len(j), 1)
        self.assertIn((j[0] + ":then_0", sbn[0]), p); self.assertIn(("bbv:else", j[0]), p)   # also without a valid back

    def test_branch_edges(self):
        """The menu branches the right way round: true -> the menu path, else -> the panel's."""
        p = pairs(g("Map Rebuild Links")); self.assertIn(("bmo", "mml"), p); self.assertIn(("bmo:else", "clr"), p)
        r = g("Map Redraw"); p = pairs(r); N = nodes(r); self.assertIn(("bmn", "hmm"), p); self.assertIn(("hmm", "lbm"), p); self.assertIn(("bmn:else", "mi0"), p)
        self.assertEqual((N["hmm"]["in"]["first"], N["hmm"]["in"]["last"]), (str(nm.TILE_POOL), str(nm.ARROW)))
        r = g("Map Show Label"); p = pairs(r); N = nodes(r); self.assertIn(("bmo", "slm"), p); self.assertIn(("bmo:else", "sl"), p)
        self.assertEqual(N["slm"]["class"], nm.W_MAPMENU); self.assertEqual(N["sl"]["class"], nm.W_PANEL)
        zs = [n for n in N.values() if n.get("function") == "SelectString" and n["in"].get("bPickA", "").endswith(".MapMenuOn")]; self.assertEqual(len(zs), 1)
        self.assertEqual(N[src(N[src(zs[0]["in"]["A"])]["in"]["InText"])]["in"]["key"], "Map_FloorLast")
        p = pairs(g("Map Release")); self.assertIn(("bmv:else", "bmo"), p); self.assertIn(("bmo:else", "st"), p); self.assertFalse([b for a, b in p if a == "bmo"])
        p = pairs(g("Map Rebuild Legend")); self.assertIn(("entry", "bmo"), p); self.assertIn(("bmo:else", "clr"), p); self.assertFalse([b for a, b in p if a == "bmo"])
        p = pairs(graph("50_manager_ui.json", "Scene Key")); self.assertIn(("entry", "bmo"), p); self.assertFalse([b for a, b in p if a == "bmo"])
        self.assertTrue([b for a, b in p if a == "bmo:else"])

    def test_close(self):
        r = g("Map Menu Close"); j = js(r)
        for s in ("MapMenuOn", "RemoveFromParent", "MapMenuBack", "SetKeyboardFocus", "MapTex", "MapMiss", "MapView"): self.assertIn(s, j, s)

    def test_menu_links(self):
        r = g("Map Menu Links"); j = js(r)
        for a in ("MapUp", "MapDown", "MapOutside", "MapStyle", "MapMenuClose", "Add Map Close"): self.assertIn(a, j, a)
        for a in ("MapGo", "MapRecord", "MapRetake", "MapCenter", "MapFull", "MapThumb"): self.assertNotIn('"%s"' % a, j, a)
        self.assertNotIn("Panel", j)                                                     # no panel in the main menu
        self.assertIn("MapMenuOn", js(g("Map Rebuild Links"))); self.assertTrue(calls(g("Map Rebuild Links"), "Map Menu Links"))
        self.assertIn(("MapMenuClose", "Map Menu Close"), nm.ACTIONS)

    def test_redirects(self):
        for f in ("Map Show Label", "Map Rebuild Legend", "Map Redraw", "Map Release"): self.assertIn("MapMenuOn", js(g(f)), f)
        self.assertIn("Map_FloorLast", js(g("Map Show Label"))); self.assertIn("MapMenuW", js(g("Map Show Label")))
        self.assertIn("MapMenuOn", js(graph("50_manager_ui.json", "Scene Key")))

    def test_string(self):
        from strings import STRINGS; import strings_fr, strings_ja, strings_ko, strings_pt, strings_it
        self.assertEqual(len(STRINGS["Map_FloorLast"]), 11)                              # strings.py merges fr..it in at import (6 + 5)
        for mod, d in ((strings_fr, "FR"), (strings_ja, "JA"), (strings_ko, "KO"), (strings_pt, "PT"), (strings_it, "IT")): self.assertIn("Map_FloorLast", getattr(mod, d))


class MapPicture(unittest.TestCase):
    """Task 4: "Map picture" - the free cam's 4:1 frame -> SaveGames/AltUI/Thumbs/<level>/<first free n>.png (AltMapsUI's thumbnails)."""
    def test_map_thumb(self):
        r = g("Map Thumb"); j = js(r)
        for s in (nm.THUMB_DIR, "FileExists", "MapThumbN", nm.THUMB_KIND, "PhotoKind", "PhotoView", "CamMode", "PanelOpen", "MapFullOn", str(nm.THUMB_MAX)): self.assertIn(s, j, s)
        self.assertTrue(calls(r, "Capture Photo")); self.assertTrue(calls(r, "Map Read Level"))
        cap = [n for n in r["nodes"] if n.get("function") == "Capture Photo"][0]["in"]
        self.assertEqual((cap["width"], cap["height"]), (str(nm.THUMB_W), str(nm.THUMB_H))); self.assertEqual(nm.THUMB_W, 4 * nm.THUMB_H)
        self.assertIn(("MapThumb", "Map Thumb"), nm.ACTIONS)
        self.assertTrue(nm.THUMB_DIR.startswith("SaveGames/AltUI/Thumbs") and nm.THUMB_DIR.endswith("/"))

    def test_map_thumb_first_gap(self):
        """The first free number from 1, as AltMapsUI counts: the loop stops looking once one is found; nothing when all are taken."""
        r = g("Map Thumb"); p = pairs(r); N = nodes(r)
        lp = [i for i, n in N.items() if n.get("name") == "ForLoop"][0]; self.assertEqual(N[lp]["in"]["First Index"], "1")
        ex = calls(r, "FileExists")[0]; self.assertFalse([1 for a, b in p if ex in (a, b)])   # pure (BlueprintPathsLibrary): never on the exec chain
        bex = [i for i, x in N.items() if x["kind"] == "branch" and src(x["in"]["Condition"]) == ex][0]
        bfr = [a for a, b in p if b == bex][0]; self.assertEqual(N[bfr]["kind"], "branch")
        self.assertIn((lp, bfr), p)                                                        # found already: no more file checks
        sn = [b for a, b in p if a == bex + ":else"]   # a missing file -> MapThumbN = its number
        self.assertEqual(len(sn), 1); self.assertEqual(N[sn[0]]["in"]["MapThumbN"], "@%s.Index" % lp); self.assertFalse([b for a, b in p if a == bex])
        cap = calls(r, "Capture Photo")[0]; done = [b for a, b in p if a == lp + ":Completed"]; self.assertEqual(len(done), 1)
        self.assertEqual(N[done[0]]["kind"], "branch")                                     # MapThumbN > 0, else nothing
        self.assertTrue(any(cap in c for c in r["exec"] if done[0] in c))
        self.assertEqual(N[cap]["in"]["dir"].split(".")[0][1:], [i for i, n in N.items() if n.get("function") == "Concat_StrStr" and n["in"].get("B") == "@glv.MapLevel"][0])

    def test_frame_hint_and_no_fallback_photo(self):
        d = js(g("Defer Shot")); self.assertIn(nm.THUMB_KIND, d); self.assertIn("Set Hint", d); self.assertIn("Hint_MapThumbFrame", d)
        f = g("Shot Fallback"); self.assertIn(nm.THUMB_KIND, js(f)); p = pairs(f)
        self.assertIn(("esf", "bmt"), p); self.assertFalse([b for a, b in p if a == "bmt"])   # a map picture: only the frame ends
        self.assertIn(("bmt:else", "rsk"), p)

    def test_finish_photo_only_exports(self):
        """Finish Photo's last else is the preset icon (PresetIcons, Rebuild Look): a map picture stops before it."""
        r = g("Finish Photo"); p = pairs(r); N = nodes(r); self.assertIn(nm.THUMB_KIND, js(r))
        bt = [i for i, n in N.items() if n["kind"] == "branch" and N[src(n["in"]["Condition"])].get("in", {}).get("B") == nm.THUMB_KIND]; self.assertEqual(len(bt), 1)
        self.assertIn(("bbp:else", bt[0]), p); self.assertFalse([b for a, b in p if a == bt[0]]); self.assertIn((bt[0] + ":else", "prm"), p)

    def test_gate_no_photo_in_flight(self):
        """Clicked while an object/weapon icon capture (PhotoOnly) or a free cam job (PhotoFree) runs: nothing, as Capture Photo's deferral."""
        r = g("Map Thumb"); N = nodes(r); p = pairs(r)
        bgo = [i for i, n in N.items() if n["kind"] == "branch" and (("entry", i) in p)]; self.assertEqual(len(bgo), 1)
        def feeds(pin, out):   # every pure node feeding a pin
            i = src(pin); out.add(i)
            for v in N[i].get("in", {}).values():
                if isinstance(v, str) and v.startswith("@"): feeds(v, out)
            return out
        cond = feeds(N[bgo[0]]["in"]["Condition"], set())
        isv = [i for i, n in N.items() if n.get("function") == "IsValid" and "PhotoOnly" in js(N[src(n["in"]["Object"])])]; self.assertEqual(len(isv), 1)
        self.assertTrue(any(N[i].get("function") == "Not_PreBool" and N[i]["in"]["A"] == "@%s.ReturnValue" % isv[0] for i in cond))   # !IsValid(PhotoOnly)
        pf = [i for i, n in N.items() if n["kind"] == "get" and "PhotoFree" in js(n)]; self.assertEqual(len(pf), 1)
        self.assertTrue(any(N[i].get("function") == "Not_PreBool" and N[i]["in"]["A"].startswith("@%s." % pf[0]) for i in cond))   # !PhotoFree
        self.assertFalse([b for a, b in p if a == bgo[0] + ":else"])                       # gate closed: nothing runs

    def test_links(self):
        """Map picture: in the not-fullscreen chain of the panel's links (bfo:else), never in fullscreen; and next to "Turn on the map"
        with the map off (bof:else of Map Open), never in the map-on chain."""
        r = g("Map Rebuild Links"); p = pairs(r); it = init_of(r, "MapThumb"); self.assertEqual(len(it), 1)
        self.assertIn(it[0], reach(p, "bfo:else")); self.assertNotIn(it[0], reach(p, "bfo"))
        o = g("Map Open"); po = pairs(o); io = init_of(o, "MapThumb"); self.assertEqual(len(io), 1)
        self.assertIn(io[0], reach(po, "bof:else")); self.assertNotIn(io[0], reach(po, "bof"))
        ie = init_of(o, "MapEnable"); self.assertEqual(len(ie), 1); self.assertIn(ie[0], reach(po, "bof:else"))

    def test_strings(self):
        from strings import STRINGS; import strings_fr, strings_ja, strings_ko, strings_pt, strings_it
        for k in ("Map_Thumb", "Hint_MapThumbFrame"):
            self.assertEqual(len(STRINGS[k]), 11)                                          # 6 columns + fr..it merged in at import
            for mod, d in ((strings_fr, "FR"), (strings_ja, "JA"), (strings_ko, "KO"), (strings_pt, "PT"), (strings_it, "IT")): self.assertIn(k, getattr(mod, d))


if __name__ == "__main__":
    unittest.main()
