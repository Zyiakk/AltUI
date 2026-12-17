import os, sys, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "scripts"), os.path.dirname(__file__)]
import realmods
from pakio import open_pak
from uasset_pkg import Package
import morphwrite as mw
import skelmesh_read as sr


def load(name):
    with open_pak(realmods.find(name)) as pk:
        k = next(k for k in pk.files if k.lower().endswith("female.uasset"))
        return Package.from_bytes(pk.read(k), pk.read(k[:-7] + ".uexp"))


@unittest.skipUnless(realmods.have("BodyAltUI_JodiHD.pak"), "JodiHD chip not in the store")
class JodiHD(unittest.TestCase):
    def test_reads_existing_morphs(self):
        m = mw.read_morphs(load("BodyAltUI_JodiHD.pak"))
        self.assertEqual(len(m), 21); self.assertIn("Face_Smile", m); self.assertEqual(len(m["Face_Smile"]), 1)

    def test_append_round_trip(self):
        pkg = load("BodyAltUI_JodiHD.pak"); mesh = sr.read_mesh(pkg)
        lod = mw.MorphLod([(5, (0.0, 1.5, 0.0), (0.0, 0.0, 0.0)), (9, (0.0, 1.0, 0.0), (0.0, 0.0, 0.0))], len(mesh.lods[0].positions), [0])
        new = mw.add_morphs(pkg, [("AUIFace_Test_Pos", [lod])])
        ua, ux = pkg.write(); back = Package.from_bytes(ua, ux)
        m = mw.read_morphs(back)
        self.assertEqual(len(m), 22); self.assertEqual([d[0] for d in m["AUIFace_Test_Pos"][0].deltas], [5, 9])
        self.assertAlmostEqual(m["AUIFace_Test_Pos"][0].deltas[0][1][1], 1.5, places=5)
        self.assertEqual(mw.mesh_morph_refs(back)[-1], new[0] + 1)          # MorphTargets lists the new export
        self.assertEqual(sr.read_mesh(back).lods[0].positions[:50], mesh.lods[0].positions[:50])   # mesh data untouched

    def test_new_export_follows_reference_morph(self):
        pkg = load("BodyAltUI_JodiHD.pak"); ref = next(e for e in pkg.exports if e.object_name == "Face_Smile")
        i = mw.add_morphs(pkg, [("AUIFace_Test_Pos", [mw.MorphLod([(1, (0.0, 1.0, 0.0), (0.0, 0.0, 0.0))], 1, [0])])])[0]
        e = pkg.exports[i]; mesh = pkg.exports[sr.mesh_export(pkg)]
        for a in ("class_index", "template_index", "outer_index", "object_flags", "is_asset", "not_always_loaded",
                  "deps_ser_before_ser", "deps_create_before_ser", "deps_ser_before_create", "deps_create_before_create"):
            self.assertEqual(getattr(e, a), getattr(ref, a), a)
        self.assertEqual(e.data[:37], ref.data[:37])                          # BaseSkelMesh -> the mesh, then None
        self.assertIn(i + 1, mesh.deps_create_before_ser)

    def test_full_read_of_real_chip(self):
        m = sr.read_mesh(load("BodyAltUI_JodiHD.pak"))
        self.assertEqual(len(m.lods), 1); self.assertIn("Eye_L", m.bones)
        lod = m.lods[0]; self.assertEqual(len(lod.uv0), len(lod.positions)); self.assertEqual(max(lod.indices) + 1, len(lod.positions))

    def test_rename_export(self):
        pkg = load("BodyAltUI_JodiHD.pak"); mw.rename_export(pkg, "Face_Smile", "AUIFace_SpikeOld")
        m = mw.read_morphs(Package.from_bytes(*pkg.write()))
        self.assertIn("AUIFace_SpikeOld", m); self.assertNotIn("Face_Smile", m)


@unittest.skipUnless(realmods.have("Jodithicctest4_P.pak"), "Thicc not in the store")
class ThiccNoMorphs(unittest.TestCase):
    def test_first_morph_adds_import_and_property(self):
        pkg = load("Jodithicctest4_P.pak"); self.assertEqual(mw.read_morphs(pkg), {})
        n = len(sr.read_mesh(pkg).lods[0].positions)
        mw.add_morphs(pkg, [("Face_Smile", [mw.MorphLod([(0, (0.0, 1.0, 0.0), (0.0, 0.0, 0.0))], n, [0])])])
        back = Package.from_bytes(*pkg.write())
        self.assertEqual(list(mw.read_morphs(back)), ["Face_Smile"])
        self.assertTrue(back.find_import("Class", "MorphTarget"))
        self.assertEqual(len(sr.read_mesh(back).lods[0].positions), n)


if __name__ == "__main__":
    unittest.main()
