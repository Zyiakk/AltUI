"""AltUI scripts in Blueprint (assets/gen/script.py; internal design notes): the graphs. What they do
with a real script is tests/editor/test_script.py."""
import json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_share_bp import fn_graph, nodes
from test_options_cats import after
from strings import STRINGS, LANGS
import script as scr, script_format as sf, gen_manager_ui as ui


def by_id(g): return {n["id"]: n for n in g["nodes"]}
def calls(g): return [n["function"] for n in g["nodes"] if n.get("kind") == "call_self"]


class Reading(unittest.TestCase):
    def test_the_text_is_cut_once_and_goes_nowhere_else(self):
        g = fn_graph("Sc Parse"); sp = nodes(g, function="ParseIntoArray")
        self.assertEqual(len(sp), 1); self.assertEqual((sp[0]["in"]["SourceString"], sp[0]["in"]["Delimiter"], sp[0]["in"]["CullEmptyStrings"]), ("@entry.text", "\n", "false"))
        self.assertEqual([n["id"] for n in g["nodes"] if "@entry.text" in json.dumps(n.get("in", {}))], ["sp"])

    def test_lines(self):
        g = fn_graph("Sc Parse"); b = by_id(g)
        self.assertEqual(b["spl"]["in"]["line"], "@t2.ReturnValue"); self.assertEqual(b["co"]["in"]["InPrefix"], "#")
        self.assertNotIn("spl", after(g, "bk")); self.assertIn("rh", after(g, "bh:else")); self.assertIn("ar", after(g, "bh"))
        self.assertEqual(b["js"]["in"]["InPrefix"], "{"); self.assertIn("stj", after(g, "bj")); self.assertNotIn("splh", after(g, "bj")); self.assertIn("rh", after(g, "bj:else"))   # JSON: not cut into words
        self.assertNotIn("spl", after(g, "bs"))   # after a header that is not fine nothing more is read
        self.assertEqual(b["ln"]["in"], {"A": "@fe.Array Index", "B": "1"})

    def test_words(self):
        g = fn_graph("Sc Split Line"); b = by_id(g)
        self.assertEqual([(n["in"]["From"], n["in"]["To"]) for n in g["nodes"] if n["id"].startswith("es")], [("\\\\", sf.PH_BACKSLASH), ('\\"', sf.PH_QUOTE)])
        self.assertEqual(b["sp"]["in"]["Delimiter"], '"'); self.assertEqual((b["ws"]["in"]["Delimiter"], b["ws"]["in"]["CullEmptyStrings"]), (" ", "true"))
        self.assertEqual(b["fh"]["in"]["Substring"], "#"); self.assertIn("c1", after(g, "bh")); self.assertNotIn("bin", after(g, "bc"))   # after a comment the rest is dropped
        self.assertEqual([(n["in"]["From"], n["in"]["To"]) for n in g["nodes"] if n["id"].startswith("in") and n.get("function") == "Replace"], [(sf.PH_QUOTE, '"'), (sf.PH_BACKSLASH, "\\")])

    def test_header(self):
        g = fn_graph("Sc Read Header"); b = by_id(g)
        self.assertEqual((b["e0"]["function"], b["e0"]["in"]["B"], b["e1"]["in"]["B"]), ("EqualEqual_StriStri", "altui", "script"))
        self.assertEqual(b["hi"]["in"]["B"], str(sf.VERSION)); self.assertEqual((b["k1"]["in"]["A"], b["k2"]["in"]["A"]), (str(sf.KIND_NEWER), str(sf.KIND_BAD_HEADER)))
        for stop in ("b2:else", "bok:else", "bfine:else"): self.assertTrue({"stop", "stop2"} & after(g, stop), stop)

    def test_commands_are_compared_without_case(self):
        b = by_id(fn_graph("Sc Add Row"))
        for i, (name, _, _) in enumerate(sf.COMMANDS):
            self.assertEqual((b["ce%d" % i]["function"], b["ce%d" % i]["in"]["B"], b["cs%d" % i]["in"]["A"]), ("EqualEqual_StriStri", name, str(i + 1)))

    def test_mod_line(self):
        g = fn_graph("Sc Add Row"); b = by_id(g)
        self.assertEqual(b["dash"]["in"]["B"], sf.NO_MOD); self.assertEqual(b["m0"]["in"], {"ScCurMod": "None"}); self.assertIn("mad", after(g, "bcap"))
        self.assertNotIn("m1", after(g, "bm:else")); self.assertIn("amo", after(g, "bm:else"))   # a faulty mod line changes no mod; every row gets one


class Checking(unittest.TestCase):
    def test_every_command_has_its_functions(self):
        self.assertEqual(set(scr.BUILDERS), {n for n, _, _ in sf.COMMANDS})
        for name, b in scr.BUILDERS.items():
            for kind in ("valid", "check", "run"):
                if b.get(kind): fn_graph(b[kind])
            if b.get("piece"): self.assertTrue(b.get("check") and b.get("run"), name)

    def test_counts_of_arguments_come_from_the_table(self):
        g = fn_graph("Sc Valid Row"); b = by_id(g)
        for i, (name, lo, hi) in enumerate(sf.COMMANDS):
            self.assertEqual((b["c%dlo" % i]["in"]["B"], b["c%dhi" % i]["in"]["B"]), (str(lo), str(hi))); self.assertIn("c%df" % i, after(g, "c%dbn:else" % i))
        self.assertEqual(b["fu"]["in"]["key"], sf.ERR_COMMAND); self.assertIn("ml", after(g, "bok")); self.assertNotIn("ml", after(g, "c0bn"))   # mod: no piece

    def test_slot_and_worn(self):
        g = fn_graph("Sc Valid clothSlotMove"); b = by_id(g)
        self.assertEqual(b["ok"]["in"]["TargetArray"], "@gr.ScSlotRows"); self.assertEqual(b["fs"]["in"]["key"], sf.ERR_SLOT)
        self.assertEqual((b["w"]["function"], b["w"]["in"]["B"]), ("EqualEqual_StriStri", sf.WORN)); self.assertEqual(b["fw"]["in"]["key"], sf.ERR_ARGS)

    def test_check_changes_nothing(self):
        for f in ("Sc Check", "Sc Valid Row", "Sc Valid clothSlotMove", "Sc Check Row", "Sc Check clothSlotMove", "Sc Check clothSlotReset", "Sc Rate Row", "Sc Fail Row"):
            g = fn_graph(f); js = json.dumps([n for n in g["nodes"] if n.get("function") in ("Map_Add", "Map_Remove", "Sm Save", "Sm Move", "Sm Reset", "Sm Set Worn")])
            for v in ("SmSlot", "SmWorn", "Sm Save", "Sm Move", "Sm Reset"): self.assertNotIn(v, js, f)

    def test_two_passes_over_the_same_rows(self):
        g = fn_graph("Sc Check"); b = by_id(g)
        self.assertEqual((b["vr"]["function"], b["cr"]["function"]), ("Sc Valid Row", "Sc Check Row")); self.assertIn("f2", after(g, "f1:Completed"))
        self.assertEqual(b["f1_n"]["in"]["TargetArray"], "@f1_n_g.ScLn"); self.assertIn("ld", after(g, "entry"))

    def test_rating(self):
        g = fn_graph("Sc Rate Row"); b = by_id(g)
        self.assertEqual(b["isl"]["in"], {"A": "@fl.Value", "B": "@entry.index"}); self.assertIn("sup", after(g, "bl:else")); self.assertNotIn("ef", after(g, "bl:else"))
        self.assertEqual(b["ins"]["in"]["TargetArray"], "@gml.ModList"); self.assertIn("au", after(g, "bmm")); self.assertIn("iun", after(g, "bmm:else"))
        for id_, st in (("l4", sf.ST_SUPERSEDED), ("l1", sf.ST_SAME), ("l0", sf.ST_APPLY), ("l3", sf.ST_MISSING)): self.assertEqual(b[id_]["in"]["Value"], str(st))

    def test_own_slot_is_a_reset(self):
        b = by_id(fn_graph("Sc Check clothSlotMove"))
        self.assertEqual((b["eff"]["in"]["A"], b["eff"]["in"]["B"], b["eff"]["in"]["bPickA"]), (str(sf.EFF_RESET), str(sf.EFF_MOVE), "@own.ReturnValue"))
        self.assertEqual(b["os"]["in"]["bPickA"], "@fo.ReturnValue")   # a moved piece's table slot is in SmOrig


class Running(unittest.TestCase):
    def test_rows_to_apply_and_missing_ones(self):
        g = fn_graph("Sc Run"); b = by_id(g)
        self.assertEqual((b["isa"]["in"]["B"], b["ism"]["in"]["B"]), (str(sf.ST_APPLY), str(sf.ST_MISSING))); self.assertEqual(b["nc"]["in"]["A"], "@entry.clean")
        self.assertLessEqual({"Sc Run clothSlotMove", "Sc Run clothSlotReset"}, set(calls(g)))
        tail = [n for n in ("sv", "bc", "ft", "rs", "df", "rc") if n in after(g, "fl:Completed")]; self.assertEqual(len(tail), 6)
        self.assertEqual(len([n for n in g["nodes"] if n.get("function") in ("Sm Save", "Build Catalog")]), 2)   # once, not per piece

    def test_reset_leaves_the_file_too(self):
        g = fn_graph("Sc Run clothSlotReset"); self.assertEqual(len(nodes(g, function="Map_Remove")), 3); self.assertIn('"var": "Slots"', json.dumps(g))
        g = fn_graph("Sc Run clothSlotMove"); self.assertEqual(len(nodes(g, function="Map_Remove")), 4); self.assertIn("xr3", after(g, "bm:else")); self.assertIn("aw", after(g, "bw")); self.assertIn("rw", after(g, "bw:else"))

    def test_names_go_in_as_the_game_spells_them(self):
        """Editor test 2026-11-24: "zeta_neck" / "DRESS" from a script ended up in the file as written."""
        b = by_id(fn_graph("Sc Run clothSlotMove"))
        self.assertEqual(b["cs"]["in"]["InName"], "@bi.Name"); self.assertEqual(b["ps"]["in"]["bPickA"], "@fi.ReturnValue"); self.assertEqual(b["pc"]["in"]["InString"], "@ps.ReturnValue")
        self.assertEqual(b["slot"]["in"], {"TargetArray": "@gr2.ScSlotRows", "Index": "@si.ReturnValue"}); self.assertEqual(b["ad"]["in"]["Value"], "@slot.Item")

    def test_the_check_button_takes_a_script_first(self):
        g = fn_graph("Share Check Click"); b = by_id(g)
        self.assertEqual(b["sc_p"]["function"], "Sc Parse"); self.assertIn("sc_c", after(g, "sc_b")); self.assertNotIn("ps", after(g, "sc_b")); self.assertIn("ps", after(g, "sc_b:else"))

    def test_choices(self):
        g = fn_graph("Sc Check Click"); js = json.dumps(g)
        for a in ("ScriptAll", "ScriptClean", "ShareClose"): self.assertIn(a, js)
        acts = {a for a, _, _ in ui.MENU_ACTIONS}
        for a, f in scr.ACTIONS: self.assertIn(a, acts); fn_graph(f)
        self.assertIn("se", after(g, "bok:else")); self.assertNotIn("ck", after(g, "bok:else"))


class Export(unittest.TestCase):
    def test_header_and_command_names_from_the_format(self):
        js = json.dumps(fn_graph("Sc Export Text"))
        for s in ("altui script %d" % sf.VERSION, "clothSlotMove ", "clothSlotReset ", "mod -", " worn", "   # "): self.assertIn(json.dumps(s)[1:-1], js)

    def test_groups_in_order(self):
        g = fn_graph("Sc Groups"); self.assertIn("p1fe", after(g, "p0fe:Completed")); self.assertIn("p2fe", after(g, "p1fe:Completed"))
        b = by_id(g); self.assertEqual((b["p1lk"]["in"]["Value"], b["p2lk"]["in"]["Value"]), (scr.GRP_BASE, scr.GRP_GONE))

    def test_page(self):
        g = fn_graph("Rebuild Share Page"); self.assertIn("Sc Page Section", calls(g))
        js = json.dumps(fn_graph("Sc Page Section"))
        for a in ("ScAll", "ScNone", "ScExport", "ScExportUndo", scr.TICK_PREFIX): self.assertIn(a, js)

    def test_quoting(self):
        b = by_id(fn_graph("Sc Word")); self.assertEqual([b["c%d" % i]["in"]["Substring"] for i in range(len(sf.NEEDS_QUOTES))], list(sf.NEEDS_QUOTES))


class Texts(unittest.TestCase):
    def test_seven_languages(self):
        keys = [k for k in STRINGS if k.startswith("Script_")]; self.assertGreaterEqual(len(keys), 21)
        for k in keys + ["Share_HintImport"]:
            self.assertEqual(len(STRINGS[k]), len(LANGS), k)
            for t in STRINGS[k]: self.assertTrue(t.strip(), k)
        for k in (sf.ERR_COMMAND, sf.ERR_ARGS, sf.ERR_SLOT): self.assertIn(k, STRINGS)
        for k, phs in (("Script_ErrLine", ("%n", "%s")), ("Script_MissMod", ("%mod", "%n")), ("Script_Unknown", ("%n", "%lines")), ("Script_Done", ("%a", "%b")), ("Script_Pieces", ("%n",))):
            for t in STRINGS[k]:
                for ph in phs: self.assertIn(ph, t, k)


if __name__ == "__main__": unittest.main()
