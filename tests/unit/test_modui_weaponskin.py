"""Mod File Index: weapon tables also in mods with their own extra weapon; Manage starts on Overview."""
import unittest, os, sys

H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", "..")
sys.path[:0] = [os.path.join(W, "assets", "gen"), H]
import modui as mu
from test_modui_picture import fn_graph, nodes, chained, by_path


class WeaponFilesInExtraWeaponMods(unittest.TestCase):
    def test_condition_includes_extra_weapon_table(self):
        g = fn_graph("Mod File Index")
        b = nodes(g, id="wpb")[0]
        self.assertEqual(b["in"]["Condition"], "@wxor.ReturnValue")
        x = nodes(g, id="wxor")[0]
        self.assertEqual(x["function"], "BooleanOR")
        self.assertEqual(x["in"]["B"], "@f1_x.ReturnValue")
        # f1 is the FileExists of Mod_ExtraWeaponTable
        p = nodes(g, id="f1_p")[0]
        self.assertEqual(p["in"]["B"], "Mod_ExtraWeaponTable.uasset")

    def test_tag_forces_new_index(self):
        with open(os.path.join(W, "assets", "gen", "gen_manager.py")) as f: t = f.read()
        self.assertIn('";weapons=extra"', t)


class ManageStart(unittest.TestCase):
    def test_manage_starts_on_overview(self):
        a = by_path("/Game/Mod/AltUI/BP_AltUIManager")
        v = next(v for v in a.get("variables", []) if v.get("name") == "ManageCat")
        self.assertEqual(v.get("default"), "Overview")


class Contract(unittest.TestCase):
    def test_type(self):
        self.assertEqual(mu.WEAPON_SKIN, "WeaponSkin")
        self.assertIn(mu.WEAPON_SKIN, mu.TYPES); self.assertIn(mu.WEAPON_SKIN, mu.GREYED_SKIP)
        self.assertNotIn(mu.WEAPON_SKIN, mu.TEXTUAL); self.assertNotIn(mu.WEAPON_SKIN, mu.QUICK_TYPES)
        self.assertEqual(mu.ACTORLESS, ["WeaponSkin", "Header", "Tab", "Pin", "Search"])

    def test_test_row(self):
        r = mu.TEST_FIELDS["Q_WSkin"]
        self.assertEqual((r["Key"], r["Type"], r["Label"]), ("UMP45", "WeaponSkin", "Skin"))


class SetSkin(unittest.TestCase):
    def test_set_stores_saves_dresses_all(self):
        g = fn_graph("Set Weapon Skin")
        calls = [n.get("function") for n in nodes(g, kind="call_self")]
        for f in ("Save Settings", "Apply Weapon Look", "Apply Weapon Look Followers"): self.assertIn(f, calls)
        self.assertTrue(any(n.get("function") == "Map_Add" for n in g["nodes"]))
        self.assertTrue(any(n.get("function") == "Map_Remove" for n in g["nodes"]))

    def test_followers_each_get_the_look(self):
        g = fn_graph("Apply Weapon Look Followers")
        self.assertIn("Apply Weapon Look On", [n.get("function") for n in nodes(g, kind="call_self")])
        self.assertTrue(any(n.get("var") == "FolActors" for n in g["nodes"]))

    def test_tab_click_uses_set(self):
        calls = [n.get("function") for n in nodes(fn_graph("Weapon Skin Clicked"), kind="call_self")]
        self.assertIn("Set Weapon Skin", calls); self.assertNotIn("Save Settings", calls)


if __name__ == "__main__":
    unittest.main()


class TabIcon(unittest.TestCase):
    """Weapons tab: a skin row's own Icon wins over the rendered photo; no photo is captured for rows that bring one."""
    def test_own_icon_reads_skin_row(self):
        g = fn_graph("Skin Own Icon")
        self.assertTrue(chained(g, "entry", "s0", "bs", "sr", "s1", "return"))   # None first, then the row's Icon
        self.assertEqual(nodes(g, id="bs")[0]["in"]["Condition"], "@sm.found")   # paints / original: no skin mod row
        self.assertEqual(nodes(g, id="s1")[0]["in"]["TmpTex2"], "@sb.Icon")
        self.assertTrue(chained(g, "bs:else", "ooi", "s2", "return"))   # no skin row: the weapon's own Original picture (None otherwise)

    def test_own_icon_first(self):
        g = fn_graph("Skin Icon")
        self.assertTrue(chained(g, "entry", "wrow", "s0", "own", "bown", "sown", "return"))   # own Icon asked before the rendered photo
        self.assertTrue(chained(g, "bown:else", "ric", "brd", "srd", "return"))   # photo only without own Icon
        self.assertTrue(chained(g, "wrow:Row Not Found", "own"))
        self.assertEqual(nodes(g, id="own")[0]["function"], "Skin Own Icon")
        self.assertEqual(nodes(g, id="bown")[0]["in"]["Condition"], "@ovl.ReturnValue")
        self.assertEqual(nodes(g, id="ovl")[0]["in"]["Object"], "@own.tex")
        self.assertEqual(nodes(g, id="sown")[0]["in"]["TmpTex"], "@own.tex")

    def test_no_capture_for_rows_with_icon(self):
        g = fn_graph("Rebuild Weapon Skins")
        oi = nodes(g, id="oi2")[0]
        self.assertEqual(oi["function"], "Skin Own Icon"); self.assertEqual(oi["in"]["row"], "@fe.Array Element")
        self.assertTrue(chained(g, "wi2", "oi2", "bwant", "smiss"))   # impure: runs before the branch that reads it
        self.assertEqual(nodes(g, id="oiv")[0]["in"]["Object"], "@oi2.tex")
        self.assertEqual(nodes(g, id="noi")[0]["in"]["A"], "@oiv.ReturnValue")
        w = nodes(g, id="want")[0]
        self.assertEqual(w["function"], "BooleanAND"); self.assertEqual({w["in"]["A"], w["in"]["B"]}, {"@want0.ReturnValue", "@noi.ReturnValue"})
        self.assertEqual(nodes(g, id="want0")[0]["in"]["A"], "@wi2.missing")
        self.assertEqual(nodes(g, id="bwant")[0]["in"]["Condition"], "@want.ReturnValue")
        # the only row Capture Weapon Icon renders is the one smiss stored, and smiss sits behind bwant
        self.assertEqual(nodes(g, id="cap")[0]["in"]["skin"], "@gnm3.TmpName3")
        self.assertEqual([n["id"] for n in nodes(g, kind="set") if n.get("var") == "TmpName3" or "TmpName3" in n.get("in", {})], ["nmiss", "smiss"])


class Field(unittest.TestCase):
    """The WeaponSkin field on mod pages: picture row, chips of the skin rows (own Icon, nothing rendered), click -> Set Weapon Skin,
    value from WeaponSkins, no mod actor needed."""
    def test_widget_shows_picture_row(self):
        g = fn_graph("Init", asset="/Game/Mod/AltUI/W_ModField")
        i = next(n["id"] for n in nodes(g, function="EqualEqual_NameName") if n.get("in", {}).get("B") == "WeaponSkin")
        k = i[2:]   # is<k> -> b<k> -> sv<k> (PicVB visible)
        self.assertEqual(nodes(g, id="b" + k)[0]["in"]["Condition"], "@%s.ReturnValue" % i)
        gp = nodes(g, id="gp" + k)[0]; self.assertEqual(gp.get("var"), "PicVB")
        self.assertTrue(chained(g, "b" + k, "sv" + k))

    def test_widget_set_text_marks_chip_for_both(self):
        g = fn_graph("Set Text", asset="/Game/Mod/AltUI/W_ModField")
        self.assertEqual(nodes(g, id="ipw")[0]["in"]["B"], "WeaponSkin"); self.assertEqual(nodes(g, id="ip0")[0]["in"]["B"], "Picture")
        o = nodes(g, id="ip")[0]; self.assertEqual(o["function"], "BooleanOR")
        self.assertEqual((o["in"]["A"], o["in"]["B"]), ("@ip0.ReturnValue", "@ipw.ReturnValue"))
        self.assertEqual(nodes(g, id="bpi")[0]["in"]["Condition"], "@ip.ReturnValue")
        self.assertTrue(chained(g, "bps:else", "ptv", "ppm", "pmk"))

    def test_chips_from_skins_for_weapon_no_render(self):
        g = fn_graph("Mod WSkin Chips")
        calls = [n.get("function") for n in nodes(g, kind="call_self")]
        for f in ("Ensure Weapon Scans", "Skins For Weapon", "Skin Own Icon", "Skin Caption", "Pic Thumb Units"): self.assertIn(f, calls)
        for f in ("Weapon Icon", "Skin Icon", "Capture Weapon Icon", "Mod Pic Thumb", "Write Thumb To"): self.assertNotIn(f, calls)
        for v in ("CurrentWeapon", "HiddenTabs", "Page"): self.assertFalse(any(n.get("var") == v for n in g["nodes"]), v)
        self.assertTrue(chained(g, "entry", "ak", "ews", "dl", "ptu", "dw_cr"))   # key registered, scans before the rows are read
        self.assertTrue(chained(g, "dtp", "dad", "sk", "fe")); self.assertTrue(chained(g, "fe", "bn", "cap", "own", "fw_cr"))
        self.assertTrue(chained(g, "ftp", "fad")); self.assertTrue(chained(g, "fe:Completed", "sh0"))
        self.assertEqual(nodes(g, id="sk")[0]["in"]["weapon"], "@bf.Key"); self.assertEqual(nodes(g, id="fe")[0]["in"]["Array"], "@sk.rows")
        self.assertEqual(nodes(g, id="ak")[0]["in"]["NewItem"], "@bf.Key")
        # the skin chip: own Icon as preview, caption from Skin Caption, group MPic:<Key>|<row>
        self.assertEqual(nodes(g, id="fvt")[0]["in"]["Object"], "@own.tex"); self.assertEqual(nodes(g, id="fst")[0]["in"]["tex"], "@own.tex")
        self.assertEqual(nodes(g, id="fci")[0]["in"]["caption"], "@ct.ReturnValue"); self.assertEqual(nodes(g, id="ct")[0]["in"]["InString"], "@cap.s")
        self.assertEqual(nodes(g, id="fci")[0]["in"]["group"], "@fn.ReturnValue"); self.assertEqual(nodes(g, id="fk")[0]["in"]["A"], "@k2.ReturnValue")
        self.assertEqual(nodes(g, id="k1")[0]["in"]["A"], mu.PIC_CHIP)
        self.assertEqual(nodes(g, id="bn")[0]["in"]["Condition"], "@nn.ReturnValue"); self.assertEqual(nodes(g, id="nn")[0]["in"]["B"], "None")
        # Original: PicDefault, caption Skin_Original, group MPic:<Key>| ("")
        self.assertEqual(nodes(g, id="dci")[0]["in"]["group"], "@dn.ReturnValue"); self.assertEqual(nodes(g, id="dn")[0]["in"]["InString"], "@k2.ReturnValue")
        self.assertEqual(nodes(g, id="tor")[0]["in"]["key"], "Skin_Original"); self.assertEqual(nodes(g, id="dst")[0]["in"]["tex"], "@dt.AsTexture2D")
        self.assertEqual(nodes(g, id="dl")[0]["in"]["Asset"], "@bf.PicDefault")

    def test_pic_chips_dispatch(self):
        g = fn_graph("Mod Pic Chips")
        self.assertEqual(nodes(g, id="wsc")[0]["function"], "Mod WSkin Chips")
        self.assertEqual(nodes(g, id="iw")[0]["in"]["B"], "WeaponSkin"); self.assertEqual(nodes(g, id="bw")[0]["in"]["Condition"], "@iw.ReturnValue")
        self.assertTrue(chained(g, "entry", "bw", "wsc")); self.assertTrue(chained(g, "bw:else", "bp", "apd", "dl", "ptu", "aps"))   # Picture as before

    def test_click_sets_skin_without_actor(self):
        g = fn_graph("Mod Pic Chosen")
        self.assertTrue(chained(g, "entry", "bw", "set", "pl2")); self.assertTrue(chained(g, "bw:else", "b", "m", "pl"))
        self.assertEqual(nodes(g, id="bw")[0]["in"]["Condition"], "@iwk.ReturnValue")
        iwk = nodes(g, id="iwk")[0]; self.assertEqual(iwk["function"], "Array_Contains"); self.assertEqual(iwk["in"]["TargetArray"], "@gwk.ModWSkinKeys")
        s = nodes(g, id="set")[0]; self.assertEqual(s["function"], "Set Weapon Skin")
        self.assertEqual(s["in"]["weapon"], iwk["in"]["ItemToFind"]); self.assertEqual(s["in"]["row"], "@rn.ReturnValue")
        self.assertEqual(nodes(g, id="rn")[0]["function"], "Conv_StringToName")   # "" -> None = original
        self.assertEqual(nodes(g, id="rn")[0]["in"]["InString"], "@pcsp.RightS")

    def test_redo_ignores_weapon_skin_chips(self):
        g = fn_graph("Mod Pic Redo")
        self.assertTrue(chained(g, "entry", "bwk")); self.assertTrue(chained(g, "bwk:else", "bfe"))
        self.assertEqual(nodes(g, id="bwk")[0]["in"]["Condition"], "@iwk.ReturnValue")

    def test_poll_sets_weapon_skin_values_first(self):
        g = fn_graph("Poll Mods")
        self.assertTrue(chained(g, "entry", "pws", "b", "fe"))   # WeaponSkin values before the actor check
        self.assertEqual(nodes(g, id="pws")[0]["function"], "Poll WSkin Fields")
        self.assertTrue(chained(g, "fe", "bsw")); self.assertTrue(chained(g, "bsw:else", "bg", "bc"))   # no mod value for WeaponSkin
        self.assertEqual(nodes(g, id="isw")[0]["in"]["B"], "WeaponSkin")

    def test_poll_wskin_fields(self):
        g = fn_graph("Poll WSkin Fields")
        self.assertTrue(chained(g, "entry", "fe")); self.assertTrue(chained(g, "fe", "b", "st"))
        self.assertEqual(nodes(g, id="is")[0]["in"]["B"], "WeaponSkin")
        self.assertEqual(nodes(g, id="fd")[0]["in"]["TargetMap"], "@gm.WeaponSkins"); self.assertEqual(nodes(g, id="fd")[0]["in"]["Key"], "@gk.Key")
        tx = nodes(g, id="tx")[0]["in"]; self.assertEqual((tx["A"], tx["B"], tx["bPickA"]), ("@vs.ReturnValue", "", "@fd.ReturnValue"))
        self.assertEqual(nodes(g, id="st")[0]["in"]["text"], "@tx.ReturnValue")
        self.assertFalse(any(n.get("var") in ("ModActor", "CurrentWeapon", "HiddenTabs", "Page") for n in g["nodes"]))

    def test_rebuild_enables_actorless_and_needs_actor(self):
        g = fn_graph("Rebuild Mod Fields")
        self.assertTrue(chained(g, "cw", "cwk", "sna0", "sa0")); self.assertEqual(nodes(g, id="sna0")[0]["in"]["ModNeedsActor"], "false")
        self.assertTrue(chained(g, "csh", "fen", "sna", "aw"))
        fen = nodes(g, id="fen")[0]; self.assertEqual(fen["in"]["yes"], "@en.ReturnValue")
        en = nodes(g, id="en")[0]["in"]; self.assertEqual(en["A"], "@av.ReturnValue")
        types = {nodes(g, id="al%d" % i)[0]["in"]["B"] for i in range(len(mu.ACTORLESS))}; self.assertEqual(types, set(mu.ACTORLESS))
        self.assertTrue(all(nodes(g, id="al%d" % i)[0]["in"]["A"] == "@bft.Type" for i in range(len(mu.ACTORLESS))))
        self.assertEqual(list(nodes(g, id="bft")[0]["in"].values()), ["@fg.Item"])   # the field this row was made from
        self.assertEqual(en["B"], nodes(g, id="nal")[0]["in"]["A"])
        nor = nodes(g, id="nor")[0]["in"]; self.assertEqual((nor["A"], nor["B"]), ("@gna.ModNeedsActor", "@nal.ReturnValue"))
        self.assertEqual(nodes(g, id="sna")[0]["in"]["ModNeedsActor"], "@nor.ReturnValue")
        # the note: Lbl_ModInactive only when the actor is missing AND a field needs it
        self.assertEqual(nodes(g, id="ba")[0]["in"]["Condition"], "@aok.ReturnValue")
        aok = nodes(g, id="aok")[0]["in"]; self.assertEqual((aok["A"], aok["B"]), ("@av2.ReturnValue", "@nna.ReturnValue"))
        self.assertEqual(nodes(g, id="nna")[0]["in"]["A"], "@gna2.ModNeedsActor")
        self.assertTrue(chained(g, "ba:else", "h3", "rmp"))

    def test_declared(self):
        a = by_path("/Game/Mod/AltUI/BP_AltUIManager")
        vs = {v.get("name"): v for v in a.get("variables", [])}
        self.assertIn("ModWSkinKeys", vs); self.assertIn("ModNeedsActor", vs)


class OriginalTile(unittest.TestCase):
    """The Original tile (skin and model section) of a weapon that brings its own picture: the WeaponSkin field's PicDefault, else an
    extra weapon's item Icon - never a rendered photo, and none is captured for it (play test 2026-12-23, Pale Dragon)."""
    def test_weapon_orig_icon_order(self):
        g = fn_graph("Weapon Orig Icon")
        self.assertTrue(chained(g, "entry", "scn", "s0", "bf", "s1", "return"))
        self.assertEqual(nodes(g, id="scn")[0]["function"], "Scan Mod Entries")
        self.assertEqual(nodes(g, id="f")[0]["in"]["TargetMap"], "@gm.WeaponOrigIcon"); self.assertEqual(nodes(g, id="f")[0]["in"]["Key"], "@entry.weapon")
        self.assertEqual(nodes(g, id="bf")[0]["in"]["Condition"], "@fv.ReturnValue"); self.assertEqual(nodes(g, id="s1")[0]["in"]["OrigIconTmp"], "@f.Value")
        self.assertTrue(chained(g, "bf:else", "bx", "wrow", "s2", "return")); self.assertTrue(chained(g, "bx:else", "return"))
        xc = nodes(g, id="xc")[0]; self.assertEqual(xc["in"]["TargetArray"], "@gx.ExtraItemRows"); self.assertEqual(xc["in"]["ItemToFind"], "@entry.weapon")
        self.assertEqual(nodes(g, id="s2")[0]["in"]["OrigIconTmp"], "@wbr.Icon")
        self.assertEqual(nodes(g, id="s0")[0]["in"]["OrigIconTmp"], "None")

    def test_orig_own_icon_only_for_none(self):
        g = fn_graph("Orig Own Icon")
        self.assertEqual(nodes(g, id="isn")[0]["in"]["B"], "None"); self.assertEqual(nodes(g, id="isn")[0]["in"]["A"], "@entry.row")
        self.assertTrue(chained(g, "entry", "bn", "woi", "return")); self.assertTrue(chained(g, "bn:else", "rnone"))
        w = nodes(g, id="woi")[0]; self.assertEqual(w["function"], "Weapon Orig Icon"); self.assertEqual(w["in"]["weapon"], "@gcw.CurrentWeapon")

    def test_skin_own_icon_original(self):
        g = fn_graph("Skin Own Icon")
        self.assertEqual(nodes(g, id="ooi")[0]["function"], "Orig Own Icon"); self.assertEqual(nodes(g, id="ooi")[0]["in"]["row"], "@entry.row")
        self.assertEqual(nodes(g, id="s2")[0]["in"]["TmpTex2"], "@ooi.tex")
        # Skin Icon and the capture queue of Rebuild Weapon Skins both read Skin Own Icon: the original gets that picture and no photo
        self.assertEqual(nodes(fn_graph("Skin Icon"), id="own")[0]["function"], "Skin Own Icon")
        self.assertEqual(nodes(fn_graph("Rebuild Weapon Skins"), id="oi2")[0]["function"], "Skin Own Icon")

    def test_model_icon_original_first(self):
        g = fn_graph("Model Icon")
        self.assertTrue(chained(g, "entry", "wrow", "s0", "ooi", "bov", "sov", "return"))   # before the rendered photo
        self.assertTrue(chained(g, "wrow:Row Not Found", "ooi")); self.assertTrue(chained(g, "bov:else", "bown"))
        self.assertTrue(chained(g, "bown:else", "ric"))
        self.assertEqual(nodes(g, id="ooi")[0]["function"], "Orig Own Icon"); self.assertEqual(nodes(g, id="ooi")[0]["in"]["row"], "@entry.row")
        self.assertEqual(nodes(g, id="bov")[0]["in"]["Condition"], "@oov.ReturnValue"); self.assertEqual(nodes(g, id="oov")[0]["in"]["Object"], "@ooi.tex")
        self.assertEqual(nodes(g, id="sov")[0]["in"]["TmpTex"], "@ooi.tex")

    def test_no_model_capture_for_original_with_picture(self):
        g = fn_graph("Rebuild Weapon Models")
        for p in ("f", "a"):
            oo = nodes(g, id=p + "oo")[0]; self.assertEqual(oo["function"], "Orig Own Icon")
            self.assertTrue(chained(g, p + "wi", p + "oo", p + "bw")); self.assertTrue(chained(g, p + "bw", p + "sm"))
            self.assertEqual(nodes(g, id=p + "ov")[0]["in"]["Object"], "@%soo.tex" % p); self.assertEqual(nodes(g, id=p + "nv")[0]["in"]["A"], "@%sov.ReturnValue" % p)
            wt = nodes(g, id=p + "wt")[0]["in"]; self.assertEqual({wt["A"], wt["B"]}, {"@%swt0.ReturnValue" % p, "@%snv.ReturnValue" % p})
            self.assertEqual(nodes(g, id=p + "wt0")[0]["in"]["A"], "@%swi.missing" % p)
            self.assertEqual(nodes(g, id=p + "bw")[0]["in"]["Condition"], "@%swt.ReturnValue" % p)

    def test_scan_fills_weapon_orig_icon(self):
        g = fn_graph("Scan Mod Entries")
        self.assertTrue(chained(g, "cfcn", "cwo", "pck")); self.assertEqual(nodes(g, id="cwo")[0]["in"]["TargetMap"], "@gwoc.WeaponOrigIcon")
        self.assertTrue(chained(g, "amf", "wsb", "wsl", "wsvb", "wsa"))
        self.assertEqual(nodes(g, id="wsi")[0]["in"], {"A": "@bff.Type", "B": "WeaponSkin"}); self.assertEqual(nodes(g, id="wsb")[0]["in"]["Condition"], "@wsi.ReturnValue")
        self.assertEqual(nodes(g, id="wsl")[0]["in"]["Asset"], "@bff.PicDefault")
        a = nodes(g, id="wsa")[0]["in"]; self.assertEqual((a["TargetMap"], a["Key"], a["Value"]), ("@gwo.WeaponOrigIcon", "@bff.Key", "@wsc.AsTexture2D"))

    def test_merge_remembers_extra_item_rows(self):
        g = fn_graph("Merge Extra Tables")
        self.assertTrue(chained(g, "m0_fr", "m0_xa", "m0_ex", "m0_b", "m0_ap"))
        xa = nodes(g, id="m0_xa")[0]; self.assertEqual(xa["function"], "Array_AddUnique"); self.assertEqual(xa["in"]["TargetArray"], "@m0_gx.ExtraItemRows")
        self.assertEqual(xa["in"]["NewItem"], "@m0_fr.Array Element")
        self.assertFalse(nodes(g, id="m1_xa"))   # WeaponTable rows are not item rows

    def test_declared(self):
        vs = {v.get("name"): v for v in by_path("/Game/Mod/AltUI/BP_AltUIManager").get("variables", [])}
        for v in ("WeaponOrigIcon", "ExtraItemRows", "OrigIconTmp"): self.assertIn(v, vs)
