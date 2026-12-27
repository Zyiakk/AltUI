"""The Reactions tab (spec 2026-12-12 lookatcam, plan Task 10): a top tab right after Face, built by the Mods tab's page builder from
AltUI's own AltUI_Entries / AltUI_Fields (reactions.py). Entries of pak AltUI show on Reactions only, all others on Mods only; each of
the two pages comes back to its own entry (ModEntry / ReactEntry); AltUI's captions, labels and choice options go through T."""
import unittest, os, sys, json, ast
H = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(H, "..", "..", "assets", "gen"); sys.path.insert(0, GEN)
ASSETS = os.path.join(H, "..", "..", "assets")
SOURCE_GEN = os.environ.get("LOOKAT_SOURCE_GEN", "")   # the look-at test chip's gen_lookat.py, when it is at hand (config.sh)
import reactions as rx
import lookat
import modui as mu

_cache = {}


def assets(f):
    if f not in _cache:
        with open(os.path.join(ASSETS, f), encoding="utf-8") as fh: _cache[f] = json.load(fh)["assets"]
    return _cache[f]


def fn_graph(name, files=("50_manager_ui.json", "30_manager.json")):
    for f in files:
        for a in assets(f):
            for e in a.get("functions", []):
                if e.get("name") == name and e.get("graph"): return e["graph"]
    raise AssertionError("function %s not found" % name)


def table(path):
    for a in assets("30_manager.json"):
        if a.get("type") == "datatable" and a.get("path") == path: return a
    raise AssertionError("table %s not found" % path)


def nodes(g): return {n["id"]: n for n in g["nodes"]}


def calls(g, function): return [n for n in g["nodes"] if n.get("function") == function]


def chained(g, *ids):
    """ids follow each other in one exec chain (directly)."""
    return any(c[j:j + len(ids)] == list(ids) for c in g["exec"] for j in range(len(c)))


class Tab(unittest.TestCase):
    def test_after_face_with_icon(self):
        import gen_manager_ui as mui, gen_textures as gt
        self.assertEqual(mui.TOP_TABS[mui.TOP_TABS.index("Face") + 1], "Reactions")
        self.assertIn("Reactions", gt.TAB_ICON_DRAW); self.assertTrue(os.path.exists(os.path.join(ASSETS, "tex", "tab_reactions.png")))
        self.assertIn(mu.M + "/T_TabReactions", [a.get("path") for a in assets("05_textures.json")])

    def test_page_widget_shared_with_mods(self):
        """Set Page: ModsHB is visible on Mods and on Reactions (one branch, an OR) - two entries would collapse it again."""
        import gen_widgets  # noqa: F401 (the page list lives in its graph)
        g = None
        for a in assets("40_widgets.json"):
            for e in a.get("functions", []):
                if e.get("name") == "Set Page": g = e["graph"]
        n = nodes(g)
        vis = [x for x in g["nodes"] if x.get("function") == "SetVisibility" and x["in"].get("InVisibility") == "Visible" and "ModsHB" in x["in"]["self"]]
        self.assertEqual(len(vis), 1)
        br = [c[c.index(vis[0]["id"]) - 1] for c in g["exec"] if vis[0]["id"] in c][0]
        cond = n[br]["in"]["Condition"][1:].split(".")[0]; self.assertEqual(n[cond]["function"], "BooleanOR")
        pages = {n[p[1:].split(".")[0]]["in"]["B"] for p in (n[cond]["in"]["A"], n[cond]["in"]["B"])}
        self.assertEqual(pages, {"Mods", "Reactions"})

    def test_select_page_builds_both_with_the_mod_builder(self):
        g = fn_graph("Select Page Body"); n = nodes(g)   # the page change itself (Select Page wraps it)
        self.assertEqual(n["ismd"]["function"], "Is Mod Page"); self.assertEqual(n["bmd"]["in"]["Condition"], "@ismd.yes")
        self.assertTrue(chained(g, "bmd", "rmd")); self.assertEqual(n["rmd"]["function"], "Rebuild Mod Page")
        g = fn_graph("Is Mod Page"); self.assertEqual(sorted(x["in"]["B"] for x in calls(g, "EqualEqual_NameName")), ["Mods", "Reactions"])

    def test_mods_tab_counts_other_mods_only(self):
        """The Mods tab shows only with an entry of another mod - AltUI's own entries would keep it on for everyone."""
        g = fn_graph("Add Top Tab"); n = nodes(g)
        self.assertEqual(n["mpk"]["in"]["page"], "Mods"); self.assertEqual(n["mln"]["in"]["TargetArray"], "@gmk.ModPageKeys")
        self.assertTrue(chained(g, "msc", "mpk", "bmods"))


class Tables(unittest.TestCase):
    def test_entries(self):
        t = table("/Game/Mod/AltUI/AltUI_Entries"); self.assertEqual(t["row_struct"], mu.ENTRY_STRUCT)
        self.assertEqual(list(t["rows"]), ["Gaze"])
        import gen_lookat
        self.assertEqual(t["rows"]["Gaze"]["Actor"], gen_lookat.LOOKAT_CLASS); self.assertTrue(t["rows"]["Gaze"]["Actor"].endswith(".BP_AltUILookAt_C"))
        self.assertEqual(t["rows"]["Gaze"]["Caption"], "React_Gaze")

    def test_fields_one_per_key(self):
        t = table("/Game/Mod/AltUI/AltUI_Fields"); self.assertEqual(t["row_struct"], mu.FIELD_STRUCT); rows = list(t["rows"].values())
        self.assertEqual(t["rows"], rx.fields())
        valued = [r["Key"] for r in rows if r["Type"] not in ("Header", "Search", "Pin")]
        self.assertEqual(sorted(valued), sorted(lookat.VALUE_KEYS + ["On", "Reset"]))
        self.assertEqual(len(valued), len(set(valued)))
        self.assertEqual({r["Entry"] for r in rows}, {"Gaze"})
        self.assertEqual(len({r["Order"] for r in rows}), len(rows))
        for r in rows:
            self.assertIn(r["Type"], mu.TYPES)
            self.assertEqual(set(r) - {m for m, _, _ in mu.FIELD_MEMBERS}, set())

    def test_types_ranges_defaults(self):
        his = None
        if os.path.exists(SOURCE_GEN):
            with open(SOURCE_GEN, encoding="utf-8") as fh: tree = ast.parse(fh.read())
            for st in tree.body:
                if isinstance(st, ast.Assign) and getattr(st.targets[0], "id", "") == "RANGES": his = ast.literal_eval(st.value)
        for r in rx.fields().values():
            k = r["Key"]
            if k in lookat.DEFAULTS:
                d = lookat.DEFAULTS[k]
                if isinstance(d, bool): self.assertEqual(r["Type"], "Toggle", k)
                elif k.startswith("HeadFrom"):
                    self.assertEqual(r["Type"], "Choice", k); self.assertEqual(r["Options"], ["RG_Opt_Body", "RG_Opt_PoseHead"]); self.assertIn(d, (0.0, 1.0))
                else:
                    self.assertEqual(r["Type"], "Slider", k); self.assertLess(r["Min"], r["Max"], k); self.assertTrue(r["Min"] <= d <= r["Max"], k)
                    if his is not None: self.assertEqual((r["Min"], r["Max"], r["Step"]), tuple(float(x) for x in his[k]), k)
        f = rx.fields()
        self.assertEqual(f["RG_On"]["Type"], "Toggle"); self.assertEqual(f["RG_Reset"]["Type"], "Button"); self.assertEqual(f["RG_Reset"]["Label"], "RG_Reset")

    def test_layout_order(self):
        rows = sorted(rx.fields().values(), key=lambda r: r["Order"])
        self.assertEqual([r["Type"] for r in rows[:2]], ["Search", "Pin"]); self.assertEqual(rows[2]["Key"], "On"); self.assertEqual(rows[-1]["Key"], "Reset")
        heads = [r for r in rows if r["Type"] == "Header"]
        self.assertEqual([h["Label"] for h in heads], ["RG_H_When", "RG_H_Advanced_Situations", "RG_H_Advanced_Eyes", "RG_H_Advanced_Head",
                                                       "RG_H_Advanced_Lids", "RG_H_Advanced_Alive", "RG_H_Advanced_Reactions"])
        for h in heads: self.assertEqual(h.get("Min", 0.0), 1.0 if "Advanced" in h["Label"] else 0.0, h["Label"])
        # the sections hold the plan's keys
        sec, cur = {}, None
        for r in rows:
            if r["Type"] == "Header": cur = r["Label"]; sec[cur] = []
            elif cur: sec[cur].append(r["Key"])
        self.assertEqual(sec["RG_H_Advanced_Lids"], ["LidDown", "LidUp", "BlinkOnJump", "BlinkJump"])
        self.assertEqual(sec["RG_H_When"][:7], ["Play", "Moving", "Scoot", "Flying", "AltCams", "Photo", "Poses"])

    def test_quick_menu_only_on(self):
        for r in rx.fields().values():
            if r["Type"] in mu.QUICK_TYPES: self.assertEqual(bool(r.get("NoQuickMenu")), r["Key"] != "On", r["Key"])

    def test_label_keys(self):
        keys = rx.label_keys()
        self.assertIn("React_Gaze", keys); self.assertIn("RG_Reset", keys); self.assertIn("RG_Opt_Body", keys); self.assertIn("RG_H_When", keys)
        for k in lookat.VALUE_KEYS + ["On"]: self.assertIn("RG_" + k, keys)
        self.assertNotIn("", keys); self.assertEqual(len(keys), len(set(keys)))
        for k in keys: self.assertRegex(k, r"^[A-Za-z0-9_]+$")


class Texts(unittest.TestCase):
    """Task 11: every label key has text in all 11 languages - strings.py's six columns (en..pl) and the five extra files."""
    EXTRA = ("strings_fr", "strings_ja", "strings_ko", "strings_pt", "strings_it")

    def _extras(self):
        import importlib
        return {m: getattr(importlib.import_module(m), m.split("_")[1].upper()) for m in self.EXTRA}

    def test_six_columns_in_strings_py(self):
        """Read from the source (ast), not from the merged table: the dict literals of STRINGS = {...} and STRINGS.update({...}) hold
        en, de, zh, ru, es, pl only."""
        with open(os.path.join(GEN, "strings.py"), encoding="utf-8") as fh: tree = ast.parse(fh.read())
        src = {}
        for node in tree.body:
            d = None
            if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "STRINGS" for t in node.targets): d = node.value
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "attr", None) == "update" \
                    and getattr(node.value.func.value, "id", None) == "STRINGS" and node.value.args: d = node.value.args[0]
            if isinstance(d, ast.Dict):
                for k, v in zip(d.keys, d.values):
                    if isinstance(k, ast.Constant) and isinstance(v, ast.Tuple): src[k.value] = tuple(ast.literal_eval(e) for e in v.elts)
        for k in rx.label_keys() + ["Tab_Reactions"]:
            self.assertIn(k, src)
            self.assertEqual(len(src[k]), 6, k)
            for i, t in enumerate(src[k]): self.assertTrue(t.strip(), "%s column %d empty" % (k, i))

    def test_extra_files(self):
        for m, d in self._extras().items():
            self.assertTrue(d.get("Tab_Reactions", "").strip(), "Tab_Reactions missing in " + m)
            for k in rx.label_keys(): self.assertTrue(d.get(k, "").strip(), "%s missing in %s" % (k, m))

    def test_merged_eleven_columns(self):
        import strings
        for k in rx.label_keys() + ["Tab_Reactions"]:
            self.assertEqual(len(strings.STRINGS[k]), len(strings.LANGS), k)
            self.assertTrue(all(t.strip() for t in strings.STRINGS[k]), k)

    def test_english_from_the_plan(self):
        import strings
        en = {k: v[0] for k, v in strings.STRINGS.items()}
        for k, t in {"RG_On": "Jodi looks at the camera", "RG_AltCams": "AltUI cameras (panel, free camera, ragdolls mode camera)",
                     "RG_HeadFromAltCams": "Head turns from: AltUI cameras", "RG_Cone": "Notice angle (deg)", "RG_MaxDist": "Distance, at most (cm)",
                     "RG_Boldness": "Shy (0) or bold (100)", "RG_H_When": "When she looks", "RG_H_Advanced_Situations": "Advanced: situations",
                     "RG_H_Advanced_Eyes": "Advanced: eyes", "RG_H_Advanced_Head": "Advanced: head", "RG_H_Advanced_Lids": "Advanced: lids",
                     "RG_H_Advanced_Alive": "Advanced: alive", "RG_H_Advanced_Reactions": "Advanced: reactions", "RG_Reset": "Back to the defaults",
                     "RG_Opt_Body": "Body", "RG_Opt_PoseHead": "Pose's head", "RG_ConeMargin": "Notice angle: extra before she looks away (deg)", "React_Gaze": "Gaze", "Tab_Reactions": "Reactions"}.items():
            self.assertEqual(en[k], t, k)


class Scan(unittest.TestCase):
    def test_altui_always_scanned(self):
        """A Mod File Index kept from before AltUI had AltUI_Entries does not list AltUI: the scan adds it itself."""
        g = fn_graph("Scan Mod Entries"); n = nodes(g)
        self.assertEqual(n["aua"]["function"], "Array_AddUnique"); self.assertEqual(n["aua"]["in"]["TargetArray"], "@gaf.ModFilesEntries")
        lit = n["aua"]["in"]["NewItem"][1:].split(".")[0]; self.assertIn("AltUI", json.dumps(n[lit]))
        self.assertTrue(any(c[-2:] == ["aua", "fm"] for c in g["exec"]))

    def test_rows_translated_at_the_scan(self):
        g = fn_graph("Scan Mod Entries"); n = nodes(g)
        self.assertEqual(n["etr"]["function"], "Mod Entry Tr"); self.assertEqual(n["add"]["in"]["Value"], "@etr.out")
        self.assertEqual(n["ftr"]["function"], "Mod Field Tr"); self.assertEqual(n["amf"]["in"]["field"], "@ftr.out")
        self.assertTrue(chained(g, "row", "etr", "pos")); self.assertTrue(chained(g, "bok", "ftr", "amf"))
        for nm in ("Mod Entry Tr", "Mod Field Tr"):
            self.assertEqual(n["etr" if "Entry" in nm else "ftr"]["in"]["pak"], "@fm.Array Element")

    def test_field_tr_only_altui_label_and_options(self):
        g = fn_graph("Mod Field Tr"); n = nodes(g)
        self.assertEqual(n["isa"]["in"]["B"], "AltUI"); self.assertTrue(chained(g, "ba:else", "sk", "return"))
        self.assertEqual(n["sk"]["in"]["TrField"], "@entry.field")                         # other mods unchanged
        mk = n["mk"]; self.assertEqual(mk["in"]["Options"], "@go3.TrOpts")
        for p in ("Entry", "Key", "Type", "Min", "Max", "Step", "Order", "NoQuickMenu", "PicFolder", "PicPrefix", "PicCount", "PicDefault"): self.assertEqual(mk["in"][p], "@bf." + p)
        # label: text -> string -> name -> T, an empty text kept (Search / Pin rows: AltUI's own hint)
        self.assertEqual(calls(g, "T")[0]["kind"], "call_self")
        ts = {x["id"] for x in calls(g, "T")}; self.assertEqual(ts, {"tlt", "tot"})
        self.assertEqual(n["tlt"]["in"]["key"], "@tln.ReturnValue"); self.assertEqual(n["tln"]["in"]["InString"], "@tls.ReturnValue")
        self.assertEqual(n["tls"]["in"]["InText"], "@bf.Label"); self.assertEqual(n["tlsel"]["in"]["bPickA"], "@tle.ReturnValue")
        self.assertEqual(n["tos"]["in"]["InText"], "@fo.Array Element"); self.assertEqual(n["fo"]["in"]["Array"], "@bf.Options")
        self.assertEqual(n["ao"]["in"]["NewItem"], "@too.ReturnValue")

    def test_entry_tr(self):
        g = fn_graph("Mod Entry Tr"); n = nodes(g)
        self.assertEqual(n["isa"]["in"]["B"], "AltUI"); self.assertEqual(n["sk"]["in"]["TrEntry"], "@entry.entry")
        self.assertEqual(n["mk"]["in"]["Caption"], "@tco.ReturnValue"); self.assertEqual(n["mk"]["in"]["Actor"], "@be.Actor")
        self.assertEqual(n["tcs"]["in"]["InText"], "@be.Caption")

    def test_language_change_scans_again(self):
        g = fn_graph("Select Language"); n = nodes(g)
        self.assertEqual(n["rms"]["in"]["ModScanned"], "false"); self.assertTrue(chained(g, "ist", "rms", "aps"))


class Pages(unittest.TestCase):
    def test_fill_page_keys(self):
        g = fn_graph("Fill Mod Page Keys"); n = nodes(g)
        self.assertEqual(n["fe"]["in"]["Array"], "@ge.ModEntryKeys"); self.assertEqual(n["ks"]["function"], "Mod Key Split")
        self.assertEqual(n["isa"]["in"], {"A": "@ks.pak", "B": "AltUI"}); self.assertEqual(n["isr"]["in"], {"A": "@entry.page", "B": "Reactions"})
        self.assertEqual(n["eq"]["function"], "EqualEqual_BoolBool"); self.assertTrue(chained(g, "fe", "b", "ad"))

    def test_rebuild_entries_filters_by_page(self):
        g = fn_graph("Rebuild Mod Entries"); n = nodes(g)
        self.assertEqual(n["fpk"]["function"], "Fill Mod Page Keys"); self.assertEqual(n["fpk"]["in"]["page"], "@gpg.Page")
        self.assertEqual(n["fe"]["in"]["Array"], "@gk2.ModPageKeys"); self.assertEqual(n["gk2"]["var"], "ModPageKeys")
        self.assertFalse([x for x in g["nodes"] if x.get("var") == "ModEntryKeys"])
        self.assertTrue(chained(g, "scan", "fpk"))

    def test_each_page_keeps_its_entry(self):
        """ModEntry = the entry shown; an entry of the other page in it (the page changed) is swapped with ReactEntry, then kept valid."""
        g = fn_graph("Rebuild Mod Entries"); n = nodes(g)
        self.assertEqual(n["bsw"]["in"]["Condition"], "@has.ReturnValue"); self.assertEqual(n["has"]["in"]["TargetArray"], "@gk.ModPageKeys")
        self.assertTrue(chained(g, "bsw:else", "sw0", "sw1", "sw2", "bf"))
        self.assertEqual(n["sw0"]["in"]["ModEntrySwap"], "@gsw0.ModEntry"); self.assertEqual(n["sw1"]["in"]["ModEntry"], "@gsw1.ReactEntry")
        self.assertEqual(n["sw2"]["in"]["ReactEntry"], "@gsw2.ModEntrySwap")
        self.assertEqual(n["first"]["in"]["TargetArray"], "@gk0.ModPageKeys")

    def test_swapped_in_entry_must_belong_to_page(self):
        """After the swap ModEntry is checked against this page's keys (not only kept when 'any'): invalid + entries -> first entry,
        invalid + empty page -> None (never an AltUI entry on the Mods page); ReactEntry keeps what the swap put there."""
        g = fn_graph("Rebuild Mod Entries"); n = nodes(g)
        self.assertEqual(n["hasv"]["in"]["TargetArray"], "@gkv.ModPageKeys"); self.assertEqual(n["hasv"]["in"]["ItemToFind"], "@gev.ModEntry")
        self.assertEqual(n["nh"]["in"]["A"], "@hasv.ReturnValue"); self.assertEqual(n["bf"]["in"]["Condition"], "@nh.ReturnValue")
        self.assertEqual(n["bany"]["in"]["Condition"], "@any.ReturnValue"); self.assertEqual(n["len"]["in"]["TargetArray"], "@gkv.ModPageKeys")
        self.assertTrue(chained(g, "bsw:else", "sw0", "sw1", "sw2", "bf")); self.assertTrue(chained(g, "bf", "bany"))
        self.assertTrue(chained(g, "bany", "sf", "fe")); self.assertTrue(chained(g, "bany:else", "sne", "fe")); self.assertTrue(chained(g, "bf:else", "fe"))
        self.assertEqual(n["sne"]["in"], {"ModEntry": "None"}); self.assertEqual(n["sf"]["in"]["ModEntry"], "@first.Item")
        # the only writes to ModEntry: the swap-in, the first entry, None; ReactEntry only by the swap
        self.assertEqual(sorted(x["id"] for x in g["nodes"] if x.get("kind") == "set" and x["var"] == "ModEntry"), ["sf", "sne", "sw1"])
        self.assertEqual([x["id"] for x in g["nodes"] if x.get("kind") == "set" and x["var"] == "ReactEntry"], ["sw2"])

    def test_prescan_when_mods_or_reactions_on(self):
        g = fn_graph("Prescan Mod Entries"); n = nodes(g)
        self.assertEqual(n["tofG"]["in"]["page"], "Mods"); self.assertEqual(n["tofR"]["in"]["page"], "Reactions")
        self.assertEqual(n["mon"]["in"]["A"], "@tofG.off"); self.assertEqual(n["ron"]["in"]["A"], "@tofR.off")
        self.assertEqual(n["eon"]["function"], "BooleanOR"); self.assertEqual(n["eon"]["in"], {"A": "@mon.ReturnValue", "B": "@ron.ReturnValue"})
        self.assertEqual(n["sms"]["in"]["MtScan"], "@eon.ReturnValue")

    def test_react_entry_saved(self):
        import gen_manager as gm
        self.assertIn(("ReactEntry", "ReactEntry", "copy", None), gm.SETTINGS)
        sg = [a for a in assets("30_manager.json") if a.get("path") == mu.M + "/SG_AltUI"][0]
        self.assertIn("ReactEntry", [v["name"] for v in sg["variables"]])

    def test_mod_page_paths_cover_reactions(self):
        for fname, nid in (("Capturing Key", "ism"), ("Take Off Slot", "ismd")):
            n = nodes(fn_graph(fname)); self.assertEqual(n[nid]["function"], "Is Mod Page", fname)
        g = fn_graph("Mod Entry Page"); n = nodes(g)
        self.assertEqual(n["sel"]["in"]["A"], "Reactions"); self.assertEqual(n["sel"]["in"]["B"], "Mods"); self.assertEqual(n["isa"]["in"]["B"], "AltUI")
        g = fn_graph("Run Quick Item"); n = nodes(g)
        self.assertEqual(n["spm2"]["in"]["name"], "@mep.page"); self.assertEqual(n["mep"]["function"], "Mod Entry Page")

    def test_actor_found_and_greyed(self):
        """The page finds the driver by its class (GetActorOfClass on the entry's Actor - the manager spawned it) and asks it
        Get AltUI Greyed like any mod's actor."""
        g = fn_graph("Rebuild Mod Fields"); self.assertTrue(calls(g, "GetActorOfClass"))
        import gen_lookat
        self.assertIn(mu.GET_GREYED, [f["name"] for a in assets("46_lookat.json") for f in a.get("functions", [])])
        txt = json.dumps(assets("50_manager_ui.json")); self.assertIn('"function": "%s"' % mu.GET_GREYED, txt)
        self.assertEqual(gen_lookat.LOOKAT, mu.M + "/BP_AltUILookAt")


def modfield_fn(name):
    for a in assets("40_widgets.json"):
        if a.get("path") == mu.M + "/W_ModField":
            for e in a.get("functions", []):
                if e.get("name") == name: return e["graph"]
    raise AssertionError("W_ModField function %s not found" % name)


class GreyedHint(unittest.TestCase):
    """Fix round 1 (standing rule 2026-11-09): a greyed row of AltUI's own page (Get AltUI Greyed: Jodi's body not converted) shows the
    converted-only tooltip like W_FaceRow (row disabled, the hint on Bg); un-greyed no tooltip; foreign mods' rows as before."""

    def _branch_chains(self, g, br):
        """the exec chain after branch `br` (true) and after `br:else`."""
        t = [c[c.index(br) + 1:] for c in g["exec"] if br in c[:-1]]
        f = [c[1:] for c in g["exec"] if c[0] == br + ":else"]
        return (t[0] if t else []), (f[0] if f else [])

    def test_own_flag_set_from_the_pak(self):
        g = fn_graph("Rebuild Mod Fields"); n = nodes(g)
        self.assertEqual(n["ohst"]["var"], "OwnHint"); self.assertEqual(n["ohst"]["in"]["OwnHint"], "@ohis.ReturnValue")
        self.assertEqual(n["ohis"]["in"]["B"], rx.PAK); self.assertEqual(n["ohks"]["function"], "Mod Key Split")
        self.assertEqual(n["ohks"]["in"]["key"], "@gohe.ModEntry"); self.assertTrue(chained(g, "fi", "mpc", "ohst"))

    def test_altui_greyed_sets_converted_only_tip(self):
        g = modfield_fn("Apply Enabled"); n = nodes(g)
        own, _ = self._branch_chains(g, "bow"); self.assertEqual(n["bow"]["in"]["Condition"], "@gow.OwnHint")
        self.assertIn("btp", own); self.assertEqual(n["btp"]["in"]["Condition"], "@otp.ReturnValue")
        self.assertEqual(n["otp"]["function"], "BooleanAND"); self.assertEqual({n["otp"]["in"]["A"], n["otp"]["in"]["B"]}, {"@olv2.Live", "@ogr.Greyed"})
        tip, clear = self._branch_chains(g, "btp")
        self.assertIn("ost", tip); self.assertEqual(n["ost"]["function"], "SetToolTip"); self.assertEqual(n["ost"]["in"]["self"], "@obg.Bg")
        self.assertEqual(n["ost"]["in"]["Widget"], "@octc.AsW_Tooltip")
        self.assertEqual(n["otti"]["in"]["text"], "@otx.text"); self.assertEqual(n["otx"]["in"]["key"], "Tip_ConvertedOnly")
        # the row disabled and dimmed, the widget itself enabled while the actor is there (an enabled ancestor shows the tooltip)
        self.assertEqual(n["oren"]["in"]["self"], "@orw.Row"); self.assertEqual(n["oren"]["in"]["bInIsEnabled"], "@on.ReturnValue")
        self.assertEqual(n["oen"]["in"]["bInIsEnabled"], "@olv.Live"); self.assertEqual(n["oro"]["in"]["InOpacity"], "@op.ReturnValue")
        for i in ("oen", "oren", "oro"): self.assertIn(i, own)

    def test_altui_ungreyed_clears_tip(self):
        g = modfield_fn("Apply Enabled"); n = nodes(g)
        _, clear = self._branch_chains(g, "btp")
        self.assertEqual(clear, ["ont"]); self.assertEqual(n["ont"]["function"], "SetToolTip")
        self.assertEqual(n["ont"]["in"]["self"], "@obg2.Bg"); self.assertEqual(n["ont"]["in"]["Widget"], "None")

    def test_foreign_rows_untouched(self):
        """not OwnHint: the widget disabled and dimmed as before, no tooltip set or cleared."""
        g = modfield_fn("Apply Enabled"); n = nodes(g)
        _, foreign = self._branch_chains(g, "bow")
        self.assertEqual(foreign, ["en", "ro"]); self.assertEqual(n["en"]["in"]["self"], "@me.self"); self.assertEqual(n["en"]["in"]["bInIsEnabled"], "@on.ReturnValue")
        self.assertEqual(n["ro"]["in"]["InOpacity"], "@op.ReturnValue")
        self.assertTrue(chained(g, "bhd:else", "bow") or any(c[:2] == ["bhd:else", "bow"] for c in g["exec"]))

    def test_greyed_own_row_takes_no_click(self):
        """the widget stays enabled for its tooltip: a press on a greyed row does nothing."""
        g = modfield_fn("OnMouseButtonDown"); n = nodes(g)
        self.assertEqual(n["bgy"]["in"]["Condition"], "@ggy.Greyed"); self.assertTrue(chained(g, "entry", "bgy", "r4"))
        self.assertEqual(n["u4"]["function"], "Unhandled")

    def test_own_hint_variable(self):
        for a in assets("40_widgets.json"):
            if a.get("path") == mu.M + "/W_ModField": self.assertIn("OwnHint", [v["name"] for v in a["variables"]])


if __name__ == "__main__":
    unittest.main()
