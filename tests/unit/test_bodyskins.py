"""Own skins of body chips: which skin textures a pak brings, where they go (bodyskins), and the skin tables (uasset_datatable)."""
import unittest, os, sys, tempfile, shutil, struct
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "scripts"))
import bodypak, bodyskins as bs
from uasset_datatable import make_skin_table
from uasset_pkg import Package, Export
import uasset_props

MOUNT = "../../../TheKillingAntidote/Content/"
SKEL = "/Game/Project/Character/Jodi/Body/Female_Skeleton"
T_ICON, T_D, T_N = ("icon_8_4C4B98104788963F3C3C0AAA93BA7643", "diffusetexture_5_444E164149587AAB9A4CDA82DA6B8F27",
                    "normaltexture_7_0DB866674611FAB2B77D06A399E20AAB")


def package(obj, cls, refs=()):
    """A cooked package with one export <obj> of class <cls> (empty property list) and an import per (package, class, object)."""
    pkg = Package(); pkg.guid = b"\0" * 16
    data = struct.pack("<ii", pkg.name_index("None"), 0) + b"\0" * 4
    eng = pkg.add_import("/Script/CoreUObject", "Package", 0, "/Script/Engine")
    for path, icls, o in refs:
        p = pkg.add_import("/Script/CoreUObject", "Package", 0, path); pkg.add_import("/Script/Engine", icls, p, o)
    c = pkg.add_import("/Script/CoreUObject", "Class", eng, cls); cdo = pkg.add_import("/Script/Engine", cls, eng, "Default__" + cls)
    pkg.exports.append(Export(c, 0, cdo, 0, obj, 0, 0xb, data))
    pkg.depends = [[] for _ in pkg.exports]; pkg.generations = [(len(pkg.exports), 0)]
    return pkg.write()


def tex_entries(names, folder="Project/Character/Jodi/Body/Skin/"):
    """Texture packages the converter only copies (bytes need not be a real texture)."""
    out = []
    for b in names:
        out += [(folder + b + ".uasset",) + bodypak.plain_entry(b"UASSET" + b.encode()), (folder + b + ".uexp",) + bodypak.plain_entry(b"UEXP")]
    return out


def body_pak(path, skins=()):
    ua, ux = package("Female", "SkeletalMesh", [(SKEL, "Skeleton", "Female_Skeleton")])
    e = [("Project/Character/Jodi/Body/Female.uasset",) + bodypak.plain_entry(ua), ("Project/Character/Jodi/Body/Female.uexp",) + bodypak.plain_entry(ux)]
    bodypak.write_pak(path, MOUNT, [], e + tex_entries(skins), 1); return path


def skin_pak(path, names, mount=MOUNT):
    bodypak.write_pak(path, mount, [], tex_entries(names), 2); return path


def decode(pkg):
    d = tempfile.mkdtemp(); p = os.path.join(d, "t.uasset"); pkg.save(p)
    try: return next(iter(uasset_props.dump(p).values()))
    finally: shutil.rmtree(d, ignore_errors=True)


class Assign(unittest.TestCase):
    def test_game_names_replace_their_row(self):
        a = bs.assign(["skin_adeline", "skin_gudrun"])
        self.assertEqual(a["rows"], [("Skin_0", "skin_gudrun", None, "Skin_0"), ("Skin_3", "skin_adeline", None, "Skin_3")])
        self.assertEqual((a["extra"], a["unused"]), ([], []))

    def test_own_normal_only_where_the_row_has_an_own_diffuse(self):
        a = bs.assign(["skin_grace", "skin_2_n", "skin_sky_n"])
        self.assertEqual(a["rows"], [("Skin_1", "skin_grace", "skin_2_n", "Skin_1")])
        self.assertEqual(a["unused"], ["skin_sky_n"])   # sky has no own diffuse

    def test_unknown_names_are_extra_entries(self):
        a = bs.assign(["Skin_Tan", "Skin_Tan_n", "pale", "lonely_n"])
        self.assertEqual(a["rows"], []); self.assertEqual(a["extra"], [("Skin_Tan", "Skin_Tan_n"), ("pale", None)])
        self.assertEqual(a["unused"], ["lonely_n"])

    def test_case_does_not_matter(self):
        self.assertEqual(bs.assign(["Skin_Adeline", "SKIN_2_N"])["rows"], [("Skin_3", "Skin_Adeline", "SKIN_2_N", "Skin_3")])


class Files(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_skin_files_any_mount(self):
        from pakio import open_pak
        p = skin_pak(os.path.join(self.d, "a.pak"), ["skin_hye"])
        q = bodypak.write_pak(os.path.join(self.d, "b.pak"), MOUNT + "Project/Character/Jodi/Body/Skin/", [], [("/skin_hye.uasset",) + bodypak.plain_entry(b"x")], 3)
        self.assertEqual(list(bs.skin_files(open_pak(p))), ["skin_hye"])
        self.assertEqual(sorted(bs.skin_files(open_pak(os.path.join(self.d, "b.pak")))["skin_hye"]), [".uasset"])

    def test_gather_later_source_wins(self):
        from pakio import open_pak
        a = open_pak(skin_pak(os.path.join(self.d, "a.pak"), ["skin_hye", "skin_sky"]))
        b = open_pak(skin_pak(os.path.join(self.d, "b.pak"), ["Skin_Hye"]))
        found, notes = bs.gather([("a.pak", a), ("b.pak", b)])
        self.assertEqual(sorted(found), ["Skin_Hye", "skin_sky"]); self.assertEqual(found["Skin_Hye"][0], "b.pak")
        self.assertEqual(notes, ["Skin_Hye from b.pak replaces the one from a.pak"])

    def test_texture_object_falls_back_to_the_file_name(self):
        from pakio import open_pak
        pk = open_pak(skin_pak(os.path.join(self.d, "a.pak"), ["skin_hye"]))
        self.assertEqual(bs.texture_object(pk, bs.skin_files(pk)["skin_hye"][".uasset"], "skin_hye"), "skin_hye")


class SkinTable(unittest.TestCase):
    def test_named_table_with_own_object_names(self):
        pkg = make_skin_table("/Game/Mod/BodyAltUI_T", [("Skin_3", bs.ICON_DIR + "Skin_3", "Skin_3", "/Game/Mod/BodyAltUI_T/Skin/adeline2",
                                                        bs.VANILLA_SKIN + "skin_2_n", "skin_adeline")], table_name="BodyAltUI_T_Skins")
        t = decode(pkg); r = t["rows"]["Skin_3"]
        self.assertEqual(pkg.exports[0].object_name, "BodyAltUI_T_Skins"); self.assertIn("/Game/Mod/BodyAltUI_T/BodyAltUI_T_Skins", pkg.names)
        self.assertEqual(r[T_ICON], "import:Skin_3 (Texture2D)"); self.assertEqual(r[T_D], "import:skin_adeline (Texture2D)")
        self.assertEqual(r[T_N], "import:skin_2_n (Texture2D)")

    def test_default_name_is_mod_skintable(self):
        pkg = make_skin_table("/Game/Mod/X", [])
        self.assertEqual(pkg.exports[0].object_name, "Mod_SkinTable"); self.assertEqual(decode(pkg)["rows"], {})


from pak11_extract import Pak
import realmods


def pak_key(rel):
    return rel if "/" in rel else "/" + rel


def table(pak, rel):
    """The decoded table <rel>.uasset of a pak and the package paths it imports."""
    pk = Pak(pak); ua, ux = pk.read(pak_key(rel + ".uasset")), pk.read(pak_key(rel + ".uexp")); pk.f.close()
    d = tempfile.mkdtemp(); p = os.path.join(d, "t.uasset")
    open(p, "wb").write(ua); open(p[:-len(".uasset")] + ".uexp", "wb").write(ux)
    try: t = next(iter(uasset_props.dump(p).values()))
    finally: shutil.rmtree(d, ignore_errors=True)
    return t, {im.object_name for im in Package.from_bytes(ua, ux).imports if im.class_name == "Package"}


def files_of(pak):
    pk = Pak(pak); out = sorted(pk.files); pk.f.close(); return out


T_TABLES = "Tables_21_CE3E42574FF40670AE5465BCDC6ABBCB"


class Convert(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def p(self, n):
        return os.path.join(self.d, n)

    def test_all_five_in_the_body_pak(self):
        names = ["skin_gudrun", "skin_grace", "skin_sky", "skin_adeline", "skin_hye"]
        out, log = bodypak.convert(body_pak(self.p("My_P.pak"), names), name="BodyAltUI_My", out_dir=self.d)
        t, imps = table(out, "BodyAltUI_My_Skins")
        self.assertEqual(sorted(t["rows"]), bs.ROWS)
        self.assertEqual(t["rows"]["Skin_3"][T_D], "import:skin_adeline (Texture2D)"); self.assertEqual(t["rows"]["Skin_3"][T_N], "import:skin_2_n (Texture2D)")
        self.assertIn("/Game/Mod/BodyAltUI_My/Skin/skin_adeline", imps); self.assertIn(bs.VANILLA_SKIN + "skin_2_n", imps)   # normal of the game
        m, _ = table(out, "Mod_SkinTable")
        self.assertEqual(sorted(m["rows"]), sorted("BodyAltUI_My_" + n for n in names))
        self.assertEqual(table(out, "TKA_Mod_Table")[0]["rows"]["BodyAltUI_My"][T_TABLES], ["Skin"])
        self.assertIn("Skin/skin_hye.uexp", files_of(out))
        self.assertFalse([x for x in log["dropped"] if "/Skin/" in x])
        self.assertEqual(bodypak.skins_line(log), "own skins: skin_gudrun -> Skin_0 (game normal), skin_grace -> Skin_1 (game normal), "
                         "skin_sky -> Skin_2 (game normal), skin_adeline -> Skin_3 (game normal), skin_hye -> Skin_4 (game normal)")

    def test_separate_skin_pak(self):
        sk = skin_pak(self.p("Skins.pak"), ["skin_grace", "skin_2_n", "skin_custom", "skin_sky_n"])
        out, log = bodypak.convert(body_pak(self.p("B_P.pak")), name="BodyAltUI_B", out_dir=self.d, skins=[sk])
        t, _ = table(out, "BodyAltUI_B_Skins"); self.assertEqual(list(t["rows"]), ["Skin_1"])
        self.assertEqual(t["rows"]["Skin_1"][T_N], "import:skin_2_n (Texture2D)")
        m, imps = table(out, "Mod_SkinTable")
        self.assertEqual(sorted(m["rows"]), ["BodyAltUI_B_skin_custom", "BodyAltUI_B_skin_grace"])
        self.assertEqual(m["rows"]["BodyAltUI_B_skin_custom"][T_ICON], "import:Skin_0 (Texture2D)")   # unknown name: icon of Skin_0
        self.assertIn("/Game/Mod/BodyAltUI_B/Skin/skin_2_n", imps); self.assertIn(bs.VANILLA_SKIN + "skin_2_n", imps)   # own for grace, game for custom
        self.assertEqual(log["skins_unused"], ["skin_sky_n"]); self.assertNotIn("Skin/skin_sky_n.uasset", files_of(out))
        self.assertFalse([x for x in log["dropped"] if "skin_" in x])
        self.assertEqual(bodypak.skins_line(log), "own skins: skin_grace -> Skin_1 (own normal), skin_custom -> extra entry (game normal)")
        self.assertEqual(log["skin_sources"], ["B_P.pak", "Skins.pak"])

    def test_unused_skin_in_body_pak_listed_once(self):
        out, log = bodypak.convert(body_pak(self.p("B_P.pak"), ["skin_grace", "skin_sky_n"]), name="BodyAltUI_B", out_dir=self.d)
        self.assertEqual(log["skins_unused"], ["skin_sky_n"]); self.assertEqual(log["dropped"], [])

    def test_later_skin_pak_wins(self):
        sk = skin_pak(self.p("Hye.pak"), ["skin_hye"])
        out, log = bodypak.convert(body_pak(self.p("B_P.pak"), ["skin_hye"]), name="BodyAltUI_B", out_dir=self.d, skins=[sk])
        self.assertEqual(log["skins"], [{"file": "skin_hye", "row": "Skin_4", "normal": "game", "source": "Hye.pak"}])
        self.assertEqual(log["skin_notes"], ["skin_hye from Hye.pak replaces the one from B_P.pak"])
        self.assertIn("Project/Character/Jodi/Body/Skin/skin_hye.uasset", log["dropped"])   # the body pak's copy is not used

    def test_skin_pak_without_skins_is_an_error(self):
        bodypak.write_pak(self.p("O.pak"), MOUNT, [], tex_entries(["x"], "Project/Other/"), 4)
        with self.assertRaises(SystemExit) as e:
            bodypak.convert(body_pak(self.p("B_P.pak")), name="BodyAltUI_B", out_dir=self.d, skins=[self.p("O.pak")])
        self.assertIn("no skin textures in O.pak", str(e.exception))

    def test_body_without_skins_unchanged(self):
        out, log = bodypak.convert(body_pak(self.p("B_P.pak")), name="BodyAltUI_B", out_dir=self.d)
        self.assertEqual([f for f in files_of(out) if "Skin" in f], [])
        self.assertEqual(table(out, "TKA_Mod_Table")[0]["rows"]["BodyAltUI_B"][T_TABLES], [])
        self.assertEqual(log["skins"], []); self.assertIsNone(bodypak.skins_line(log))

    def test_check_skin_refs(self):
        entries = [("Skin/skin_hye.uasset", b"", {})]
        ok = ("Skin_4", bs.ICON_DIR + "Skin_4", "Skin_4", "/Game/Mod/BodyAltUI_B/Skin/skin_hye", bs.VANILLA_SKIN + "skin_2_n")
        bad = ("Skin_3", bs.ICON_DIR + "Skin_3", "Skin_3", "/Game/Mod/BodyAltUI_B/Skin/skin_adeline", "/Game/Elsewhere/n")
        self.assertEqual(bodypak.check_skin_refs("BodyAltUI_B", entries, [("Mod_SkinTable", [ok])]), [])
        errs = bodypak.check_skin_refs("BodyAltUI_B", entries, [("Mod_SkinTable", [bad])])
        self.assertEqual(len(errs), 2); self.assertTrue(all(e.startswith("Mod_SkinTable/Skin_3: ") for e in errs))


ELYSIA = realmods.find("Elysia_P.pak"); PUSSY = realmods.find("Jodi_New_Pussy.pak"); MYBODY = realmods.find("MY_Body_Mesh_P.pak")


@unittest.skipUnless(ELYSIA and PUSSY, "real mod paks missing (TKA_MOD_STORE / TKA_MOD_ARCHIVE)")
class RealBodies(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_elysia_adeline_with_own_normal(self):
        out, log = bodypak.convert(ELYSIA, name="BodyAltUI_ElysiaT", out_dir=self.d)
        t, imps = table(out, "BodyAltUI_ElysiaT_Skins")
        self.assertEqual(list(t["rows"]), ["Skin_3"]); self.assertIn("/Game/Mod/BodyAltUI_ElysiaT/Skin/skin_2_n", imps)
        self.assertEqual(bodypak.skins_line(log), "own skins: skin_adeline -> Skin_3 (own normal)")
        self.assertEqual(log["status"], "ok")

    def test_new_pussy_hye_with_game_normal(self):
        out, log = bodypak.convert(PUSSY, name="BodyAltUI_PussyT", out_dir=self.d)
        t, imps = table(out, "BodyAltUI_PussyT_Skins")
        self.assertEqual(list(t["rows"]), ["Skin_4"]); self.assertIn(bs.VANILLA_SKIN + "skin_2_n", imps)
        self.assertNotIn("Jodi/Body/Skin/skin_hye.uasset", log["dropped"]); self.assertEqual(log["status"], "ok")


@unittest.skipUnless(MYBODY, "MY Body pak missing (TKA_MOD_STORE)")
class MyBody(unittest.TestCase):
    def test_my_body_five_rows(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        out, log = bodypak.convert(MYBODY, name="BodyAltUI_MyBodyT", out_dir=d)
        t, _ = table(out, "BodyAltUI_MyBodyT_Skins"); m, _ = table(out, "Mod_SkinTable")
        self.assertEqual(sorted(t["rows"]), bs.ROWS); self.assertEqual(len(m["rows"]), 5)
        self.assertEqual({x["normal"] for x in log["skins"]}, {"game"})
        self.assertEqual(table(out, "TKA_Mod_Table")[0]["rows"]["BodyAltUI_MyBodyT"][T_TABLES], ["Skin"])
        self.assertEqual(log["status"], "ok")


if __name__ == "__main__":
    unittest.main()
