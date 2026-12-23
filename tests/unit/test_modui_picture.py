"""Picture fields and the figure row of mod pages (internal design notes): the contract in modui.py,
the reference functions, and the generated graphs that carry it."""
import unittest, os, sys, json

H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", "..")
sys.path.insert(0, os.path.join(W, "assets", "gen"))
import modui as mu
import strings
ASSETS = os.path.join(W, "assets")


def load(fname):
    with open(os.path.join(ASSETS, fname)) as f:
        return json.load(f)["assets"]


def by_path(path):
    for f in ("30_manager.json", "40_widgets.json", "50_manager_ui.json"):
        for a in load(f):
            if a.get("path") == path: return a
    raise AssertionError(path)


def fn_graph(name, asset="/Game/Mod/AltUI/BP_AltUIManager"):
    names = []
    for f in ("30_manager.json", "40_widgets.json", "50_manager_ui.json"):
        for a in load(f):
            if a.get("path") != asset: continue
            for e in a.get("functions", []):
                names.append(e.get("name"))
                if e.get("name") in (name, name + " Body") and e.get("graph"): best = e["graph"]
    if name + " Body" in names:
        for f in ("50_manager_ui.json",):
            for a in load(f):
                for e in a.get("functions", []):
                    if e.get("name") == name + " Body" and e.get("graph"): return e["graph"]
    try: return best
    except NameError: raise AssertionError("function %s not found" % name)


def nodes(g, **kw):
    return [n for n in g["nodes"] if all(n.get(k) == v for k, v in kw.items())]


def chained(g, *ids):
    """ids follow each other in one exec chain of g (in this order, adjacent)."""
    for c in g.get("exec", []):
        for i in range(len(c) - len(ids) + 1):
            if c[i:i + len(ids)] == list(ids): return True
    return False


class Contract(unittest.TestCase):
    def test_columns_appended(self):
        names = [n for n, _, _ in mu.FIELD_MEMBERS]
        self.assertEqual(names[-4:], ["PicFolder", "PicPrefix", "PicCount", "PicDefault"])
        self.assertEqual(names[:10], ["Entry", "Key", "Type", "Label", "Min", "Max", "Step", "Options", "Order", "NoQuickMenu"])
        self.assertEqual([n for n, _, _ in mu.ENTRY_MEMBERS], ["Caption", "Actor", "Order", "PerFigure"])

    def test_type(self):
        self.assertIn("Picture", mu.TYPES); self.assertNotIn("Picture", mu.NO_WIDGET); self.assertNotIn("Picture", mu.GREYED_SKIP)
        self.assertNotIn("Picture", mu.PRESET_TYPES)   # not a preset value (spec: like Key)

    def test_pic_files(self):
        self.assertEqual(mu.pic_files(set(mu.TEST_PIC_FILES), "Pic_", 3), mu.TEST_PIC_CHIPS)
        self.assertEqual(mu.pic_files({"Deck_1.png"}, "Deck_", 0), [])
        self.assertEqual(mu.pic_files({"D_%d.png" % n for n in range(1, 200)}, "D_", 500)[-1], "D_%d.png" % mu.PIC_MAX)

    def test_thumb_name(self):
        self.assertEqual(mu.pic_thumb_name("DeadSk8/Decks", "Deck_3.jpg", (168, 672)), "DeadSk8_Decks_Deck_3_jpg_168x672.png")

    def test_thumb_units(self):
        """2026-12-19: previews in the default picture's aspect, short side PIC_THUMB_SHORT (wider than the theme's 45), long side capped."""
        S, R = mu.PIC_THUMB_SHORT, mu.PIC_THUMB_RATIO
        self.assertGreater(S, 45)
        self.assertEqual(mu.pic_thumb_units(512, 2048), (S, 4 * S))           # DeadSk8's deck: 1 : 4
        w, h = mu.pic_thumb_units(1920, 1080); self.assertAlmostEqual(w, S * 1920 / 1080); self.assertEqual(h, S)
        self.assertEqual(mu.pic_thumb_units(100, 1000), (S, R * S))           # capped
        self.assertEqual(mu.pic_thumb_units(0, 0), (S, S))                    # no default picture: square
        self.assertEqual(mu.pic_thumb_units(32, 32), (S, S))
        self.assertEqual(mu.pic_thumb_px(mu.pic_thumb_units(512, 2048)), (168, 672))

    def test_figure_rows(self):
        r = lambda i, m=1, a=True, f=False: {"Id": i, "Name": i.upper(), "Mode": m, "Active": a, "Fallen": f}
        self.assertEqual(mu.figure_rows([]), [])
        self.assertEqual(mu.figure_rows([r("npc", m=2), r("off", a=False), r("dead", f=True)]), [])
        self.assertEqual(mu.figure_rows([r("a"), r("npc", m=2), r("b")]), [("", "Jodi"), ("a", "A"), ("b", "B")])

    def test_strings_in_every_language(self):
        rows = strings.rows()
        for k in ("Lbl_FigFor", "Lbl_FigJodi", "Lbl_PicDefault", "Lbl_PicHint"):
            self.assertEqual(len(rows[k]), len(strings.LANGS)); self.assertTrue(all(rows[k].values()), k)
        for l, t in rows["Lbl_PicHint"].items():
            for ph in ("%a", "%b", "%s", ".jpeg"): self.assertIn(ph, t, l)


class Assets(unittest.TestCase):
    def test_figure_interface_of_its_own(self):
        bpi = by_path(mu.FIGURE_INTERFACE); self.assertEqual(bpi.get("blueprint_type"), "interface")
        self.assertEqual([(f["name"], [(p["name"], p["type"]) for p in f.get("inputs", [])], f.get("outputs", [])) for f in bpi["functions"]],
                         [("On AltUI Figure", [("Figure", "string")], [])])
        old = by_path(mu.INTERFACE)
        self.assertNotIn("On AltUI Figure", {f["name"] for f in old["functions"]})   # BPI_AltUIMod unchanged

    def test_test_actor(self):
        a = by_path(mu.TEST_FIGURE); self.assertEqual(set(a["interfaces"]), {mu.INTERFACE, mu.FIGURE_INTERFACE})


class Graphs(unittest.TestCase):
    def test_files_probe_every_extension(self):
        g = fn_graph("Mod Pic Files")
        self.assertEqual(len(nodes(g, function="FileExists")), len(mu.PIC_EXT))
        exts = {n["in"]["B"] for n in nodes(g, function="Concat_StrStr") if n["in"].get("B") in mu.PIC_EXT}
        self.assertEqual(exts, set(mu.PIC_EXT))
        self.assertEqual(nodes(g, function="Clamp")[0]["in"]["Max"], str(mu.PIC_MAX))

    def test_thumb_file_first_then_drawn(self):
        g = fn_graph("Mod Pic Thumb")
        self.assertEqual(len(nodes(g, function="ImportFileAsTexture2D")), 2)
        self.assertTrue(chained(g, "btx:else", "fi", "bvf", "wt", "sw", "return"))
        wt = nodes(g, function="Write Thumb To")[0]["in"]
        self.assertEqual((wt["w"], wt["h"]), ("@pxrX.ReturnValue", "@pxrY.ReturnValue"))   # the field's size, not square
        self.assertEqual(nodes(g, id="pxbu")[0]["in"]["InVec"], "@entry.units")
        self.assertIn(mu.PIC_THUMB_DIR, json.dumps(g))
        self.assertEqual([n["in"]["B"] for n in nodes(g, function="Concat_StrStr") if n["id"] in ("tpn1", "tpn3", "tptn")], ["_", "x", ".png"])

    def test_units_from_the_default_picture(self):
        g = fn_graph("Mod Pic Chips")
        self.assertTrue(chained(g, "bw:else", "bp", "apd", "dl", "ptu", "aps"))
        self.assertEqual(nodes(g, id="ptu")[0]["in"]["tex"], "@dt.AsTexture2D")
        self.assertEqual(nodes(g, id="th")[0]["in"]["units"], "@ptu.units")
        for p in ("d", "f"): self.assertEqual(nodes(g, id=p + "bu")[0]["in"]["InVec"], "@ptu.units")
        self.assertEqual(nodes(g, id="frt")[0]["in"]["TargetArray"], "@grt.PicRTs")
        u = fn_graph("Pic Thumb Units")
        self.assertTrue(chained(u, "entry", "b", "return")); self.assertTrue(chained(u, "b:else", "rq"))
        self.assertEqual(nodes(u, id="r")[0]["in"]["B"], str(mu.PIC_THUMB_RATIO))
        r = fn_graph("Mod Pic Redo"); self.assertEqual(nodes(r, id="pxbu")[0]["in"]["InVec"], "@fs.Value")
        # the chosen chip's name to the mod again, so it reloads the replaced file (owner, 2026-12-19: the board kept the old deck)
        self.assertTrue(chained(r, "frt", "bva", "mt", "beq", "m", "rmf"))
        self.assertEqual([(n["function"], n["in"]["Text"]) for n in r["nodes"] if n.get("kind") == "message" and n["function"] == mu.ON_TEXT], [(mu.ON_TEXT, "@pcsp.RightS")])

    def test_pic_render_targets_follow_the_size(self):
        g = fn_graph("Write Thumb To"); self.assertTrue(chained(g, "entry", "rts"))
        self.assertEqual(nodes(g, id="rts")[0]["function"], "Pic RTs")
        self.assertEqual({n["in"]["TargetArray"] for n in nodes(g, function="Array_Get")}, {"@ga%d.PicRTs" % i for i in range(4)})
        r = fn_graph("Pic RTs"); self.assertEqual(len(nodes(r, function="CreateRenderTarget2D")), 4)
        self.assertEqual(sorted(n["in"]["B"] for n in nodes(r, function="Multiply_IntInt")), sorted(["1", "2", "4", "8"] * 2))
        t = fn_graph("Write User Thumb"); self.assertEqual(nodes(t, id="rts")[0]["function"], "Thumb RTs")   # the theme as before

    def test_write_thumb_shares_the_core(self):
        a, b = fn_graph("Write User Thumb"), fn_graph("Write Thumb To")
        for g in (a, b): self.assertEqual(len(nodes(g, function="K2_DrawTexture")), 4); self.assertEqual(len(nodes(g, function="ExportRenderTarget")), 1)

    def test_rebuild_announces_the_figure_before_reading(self):
        g = fn_graph("Rebuild Mod Fields")
        self.assertTrue(chained(g, "sa", "mfr", "sl")); self.assertEqual(nodes(g, id="mfr")[0]["in"]["per"], "@be.PerFigure")
        self.assertTrue(chained(g, "fi", "mpc", "ohst"))
        r = fn_graph("Mod Figure Row")
        m = [n for n in r["nodes"] if n.get("kind") == "message"]
        self.assertEqual([(n["class"], n["function"]) for n in m], [(mu.FIGURE_INTERFACE, mu.ON_FIGURE)])
        self.assertEqual(m[0]["in"]["Figure"], "@gf2.ModFigure")

    def test_poll_reads_picture_as_text(self):
        g = fn_graph("Poll Mods"); self.assertIn(mu.PICTURE, {n["in"].get("B") for n in nodes(g, function="EqualEqual_NameName")})
        self.assertEqual(nodes(g, id="bt")[0]["in"]["Condition"], "@istx.ReturnValue")

    def test_chosen_goes_through_the_text_channel(self):
        g = fn_graph("Mod Pic Chosen"); m = [n for n in g["nodes"] if n.get("kind") == "message"]
        self.assertEqual([(n["class"], n["function"]) for n in m], [(mu.INTERFACE, mu.ON_TEXT)])
        self.assertTrue(chained(g, "m", "pl"))

    def test_chips_routed(self):
        g = fn_graph("Select SubTab")
        self.assertEqual({n["in"]["InPrefix"] for n in nodes(g, function="StartsWith") if n["id"] in ("ismp0", "ismf0")}, {mu.PIC_CHIP, mu.FIG_CHIP})
        self.assertTrue(chained(g, "entry", "bmch", "mch")); self.assertTrue(chained(g, "bmch:else", "bmpc", "mpc"))
        c = fn_graph("SubTab Context"); self.assertTrue(chained(c, "bnmpic:else", "mprd"))

    def test_figure_tag_on_spawn(self):
        g = fn_graph("Fol Spawn"); self.assertTrue(chained(g, "ma", "tga"))
        self.assertEqual(nodes(g, id="tgs")[0]["in"]["A"], mu.FIGURE_TAG); self.assertEqual(nodes(g, id="tga")[0]["function"], "Array_AddUnique")

    def test_new_entry_starts_with_jodi(self):
        self.assertTrue(chained(fn_graph("Select Mod Entry"), "cms", "sfg", "sv"))


class Widgets(unittest.TestCase):
    def test_modfield_has_picture_parts(self):
        a = by_path("/Game/Mod/AltUI/W_ModField"); fns = {f["name"] for f in a["functions"]}
        self.assertTrue({"Mark Pic", "Add Pic Chip", "Set Pic Hint"} <= fns)
        self.assertIn('"PicWrap"', json.dumps(a["widget_tree"]))

    def test_panel_figure_row(self):
        a = by_path("/Game/Mod/AltUI/W_AltUI"); fns = {f["name"] for f in a["functions"]}
        self.assertTrue({"Clear Mod Figure Chips", "Add Mod Figure Chip", "Set Mod Figure Bar"} <= fns)


if __name__ == "__main__": unittest.main()
