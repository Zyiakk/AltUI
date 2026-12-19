"""Built-in body chip Survivor (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_options_cats import graph, calls
import survivor as sv

def g(name): return graph("50_manager_ui.json", name)


class Chip(unittest.TestCase):
    def test_scan_appends_the_chip(self):
        js = json.dumps(g("Scan Body Mods")); self.assertIn('"%s"' % sv.CHIP, js); self.assertIn("Body_Survivor", js)

    def test_apply_body_loads_the_game_mesh(self):
        js = json.dumps(g("Apply Body")); self.assertIn(sv.MESH, js); self.assertIn('"%s"' % sv.CHIP, js)

    def test_materials_by_slot_name_on_every_path(self):
        a = g("Apply Body"); self.assertTrue(calls(a, "Keep Slot Materials")); self.assertTrue(calls(a, "Restore Slot Materials"))
        main = next(ch for ch in a["exec"] if "ssm" in ch)
        self.assertLess(main.index("ksm"), main.index("ssm")); self.assertLess(main.index("ssm"), main.index("rsm"))
        for pre in ("sc1", "sc2", "sc3"):
            ch = next(c for c in a["exec"] if pre in c); self.assertEqual(ch[ch.index(pre) + 1], "ksm")
        r = json.dumps(g("Restore Slot Materials")); k = json.dumps(g("Keep Slot Materials"))
        for s in sv.SLOTS: self.assertIn(s, r, s); self.assertIn(s, k, s)
        self.assertIn("SetMaterialByName", r)

    def test_body_of_mesh_path(self):
        js = json.dumps(g("Body Of Mesh Path")); self.assertIn(sv.MESH.split(".")[0], js); self.assertIn(sv.CHIP, js)

    def test_callers_recognise_the_chip_from_the_path(self):
        for f, n in (("50_manager_ui.json", "Finish Look Follower"), ("50_manager_ui.json", "Fol Spawn"), ("50_manager_ui.json", "Apply Look Face")):
            self.assertTrue(calls(graph(f, n), "Body Of Mesh Path"), n)

    def test_strings(self):
        from strings import STRINGS, LANGS; self.assertEqual(len(STRINGS["Body_Survivor"]), len(LANGS))

    def test_no_reconvert_notice_on_survivor(self):
        # play test 2026-12-18: "convert it again" made no sense on the built-in chip; the notice names no bodypak version
        js = json.dumps(g("Rebuild Body")); self.assertIn('"%s"' % sv.CHIP, js)
        from strings import STRINGS; import strings_fr, strings_ja, strings_ko, strings_pt, strings_it
        for v in list(STRINGS["Msg_NoScale"]) + [m.__dict__[d]["Msg_NoScale"] for m, d in ((strings_fr, "FR"), (strings_ja, "JA"), (strings_ko, "KO"), (strings_pt, "PT"), (strings_it, "IT"))]:
            self.assertNotIn("1.4", v)


class Skins(unittest.TestCase):
    def assets(self):
        return {a.get("path"): a for a in json.load(open(os.path.join(H, "..", "..", "assets", "30_manager.json")))["assets"]}

    def test_mod_skin_table_is_written_with_imports(self):
        # BPGen cannot reference the game's textures (the editor kit lacks them: the cooked table came out with empty fields,
        # play test 2026-12-18) - scripts/survivor_skins.py writes it like bodypak / skinpak, with real imports
        sys.path.insert(0, os.path.join(H, "..", "..", "scripts")); import survivor_skins as ss
        from uasset_pkg import Package
        ua, ux = ss.build(); pkg = Package.from_bytes(ua, ux)
        names = set(pkg.names)
        for r in sv.SKIN_ROWS: self.assertIn(r, names)
        imps = {(i.object_name, i.object_number) for i in pkg.imports}
        for _, t in sv.SKINS: self.assertIn((t, 0), imps); self.assertIn((sv.SKIN_DIR + t, 0), imps)
        for x in ("skin_2_n", "/Game/Project/Character/Jodi/Body/Skin/skin_2_n"): self.assertIn((x, 0), imps)
        # icon Skin_0 stored like the game's SkinTable: name "Skin", number 1 (else no picture on the tile, play test round 2)
        for x in ("Skin", "/Game/Project/Character/Makeup/Icon/Skin"): self.assertIn((x, 1), imps)

    def test_bpgen_does_not_make_the_table(self):
        self.assertNotIn("/Game/Mod/AltUI/Mod_SkinTable", self.assets())

    def test_pak_takes_the_written_table(self):
        sh = open(os.path.join(H, "..", "..", "scripts", "pak.sh")).read(); self.assertIn("survivor_skins.py", sh)

    def test_dlc_row_lists_skin(self):
        self.assertEqual(self.assets()["/Game/Mod/AltUI/TKA_Mod_Table"]["rows"]["AltUI"]["Tables"], ["Skin"])

    def test_tooltip_string(self):
        from strings import STRINGS, LANGS; self.assertEqual(len(STRINGS["Skin_SurvivorOnly"]), len(LANGS))

    def test_display_name_uses_caption(self):
        js = json.dumps(g("Chip Skin Name")); self.assertIn(sv.CHIP + "_", js); self.assertIn("Body_Survivor", js)

    def test_locked_off_the_survivor_body(self):
        for n in ("Look Clicked", "Rebuild Look"):
            js = json.dumps(g(n)); self.assertIn('"%s"' % sv.CHIP, js, n); self.assertIn(sv.CHIP + "_", js, n)
        self.assertIn("Skin_SurvivorOnly", json.dumps(g("Rebuild Look")))

    def test_list_follows_a_body_switch(self):
        self.assertTrue(calls(g("Apply Body"), "Rebuild Look"))

    def test_look_rebuild_needs_the_open_panel(self):
        a = g("Apply Body"); js = json.dumps(a)
        self.assertIn("PanelOpen", js)
        main = next(ch for ch in a["exec"] if "blL" in ch); self.assertEqual(main[main.index("blL") + 1], "rlL")
        self.assertIn("@gpoL.PanelOpen", js)




class Head(unittest.TestCase):
    def test_face_entries(self):
        import face
        self.assertIn("FaceSurvivor", face.GROUPS)
        mine = [e for e in face.ENTRIES if e[1] == "FaceSurvivor"]
        self.assertEqual([e[3] for e in mine], sv.HEAD_MORPHS)
        for m in sv.HEAD_MORPHS: self.assertIn(m, face.MORPHS)   # followers / ragdolls take every morph of the mesh, no filter there
        self.assertNotIn("Head_1", open(os.path.join(H, "..", "..", "assets", "face", "order.json")).read())   # never the converter's list

    def test_strings(self):
        from strings import STRINGS, LANGS
        for k in ("Face_Head1", "Face_Head2", "Cat_FaceSurvivor"): self.assertEqual(len(STRINGS[k]), len(LANGS), k)

    def test_rows_greyed_off_the_chip(self):
        js = json.dumps(g("Rebuild Face Right"))
        self.assertIn('"%s"' % sv.CHIP, js); self.assertIn("Skin_SurvivorOnly", js); self.assertIn("Set Support Tip", js)

    def test_apply_body_support_own_branch(self):
        a = g("Apply Body Support"); js = json.dumps(a)
        self.assertIn('"%s"' % sv.CHIP, js); self.assertIn("Skin_SurvivorOnly", js)
        self.assertIn("BodySupportShownBody", js); self.assertIn("Head1", js)

    def test_check_body_support_sees_the_body_change(self):
        js = json.dumps(g("Check Body Support")); self.assertIn("BodySupportShownBody", js); self.assertIn("CurrentBody", js)


if __name__ == "__main__": unittest.main()
