import os, sys, json, unittest
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"), os.path.join(os.path.dirname(__file__), "..", "..", "scripts")]
import face_shape as fs
import bodyscale_groups as bg


class FaceShape(unittest.TestCase):
    def test_entries_follow_order(self):
        self.assertEqual(fs.ENTRIES[0][0], "FS_Eyes_" + fs.ENTRIES[0][2])
        self.assertTrue(all(e[3] == "AUIFace_%s_%s_Pos" % (e[1], e[2]) and e[4] == "AUIFace_%s_%s_Neg" % (e[1], e[2]) for e in fs.ENTRIES))
        self.assertEqual(fs.AREAS, ["Eyes", "Brows", "Forehead", "Nose", "Cheeks", "Lips", "Chin", "Jaw", "Ears"])

    def test_since_per_entry(self):
        """Face shape v2: ten sliders since version 2 (7th field of ENTRIES, from order.json), the 30 older ones since 1."""
        new = ["Eyes_Shape", "Brows_Depth", "Nose_Hump", "Cheeks_Lower", "Lips_Depth", "Lips_UpperDepth", "Lips_LowerDepth",
               "Lips_Height", "Jaw_Depth", "Ears_Length"]
        self.assertEqual(fs.FACE_VERSION, 2); self.assertEqual(fs.MIN_SINCE, 1)
        self.assertEqual(len(fs.ENTRIES), 40); self.assertTrue(all(len(e) == 7 for e in fs.ENTRIES))
        self.assertEqual(sorted("%s_%s" % (e[1], e[2]) for e in fs.ENTRIES if e[6] == 2), sorted(new))
        self.assertEqual(len([e for e in fs.ENTRIES if e[6] == 1]), 30)
        self.assertTrue(next(e for e in fs.ENTRIES if e[0] == "FS_Eyes_Shape")[5])
        self.assertEqual(fs.SINCES, [1, 2])
        # new ones at the end of their area
        for a in fs.AREAS:
            s = [e[6] for e in fs.ENTRIES if e[1] == a]; self.assertEqual(s, sorted(s), a)

    def test_order_flags_match_facefield(self):
        import facefield as ff
        o = ff.load_order()
        self.assertEqual([("FS_%s_%s" % (x["area"], x["kind"]), x["lids"], x["since"]) for x in o], [(e[0], e[5], e[6]) for e in fs.ENTRIES])
        self.assertTrue(next(x for x in o if x["area"] == "Jaw" and x["kind"] == "Depth")["open"])   # the bite moves on purpose

    def test_every_entry_has_a_field(self):
        d = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "face")
        for e in fs.ENTRIES:
            self.assertTrue(os.path.exists(os.path.join(d, "%s_%s.json" % (e[1], e[2]))), e[0])

    def test_abp_nodes(self):
        n = fs.abp_nodes()
        self.assertEqual({x["bone"] for x in n}, {"Eye_L", "Eye_R"})
        self.assertTrue(all(x.get("space") == "parent" for x in n if x.get("kind") in ("translate", "rotate")))
        self.assertTrue(all(x.get("mode") == "Additive" for x in n if x.get("kind") is None))

    def test_lid_close_vars(self):
        """Face shape v2 (Eyes_Shape): per lid bone a rotator FaceLidClose about the blink's closing axis (rag_detail.LID_AXIS)."""
        import rag_detail as rd
        self.assertEqual(fs.LID_VARS[-2:], [("FaceLidCloseL", "rot", "Eye_L", "rotate"), ("FaceLidCloseR", "rot", "Eye_R", "rotate")])
        self.assertIn(("FaceLidCloseL", fs.ROT, "(P=0,Y=0,R=0)"), fs.ABP_VARS); self.assertIn(("FaceLidCloseR", fs.ROT, "(P=0,Y=0,R=0)"), fs.ABP_VARS)
        self.assertIs(fs.LID_AXIS, rd.LID_AXIS)

    def test_close_node_before_roll(self):
        """The close turn sits right behind the blink additive (BPGen puts every Apply Additive in front of the bone nodes), ahead
        of the lid's move / grow / roll: the blink and the close turn about the same axis, the roll comes after both - as
        tools/face/face_measure.py (and with it the sheets) applies them."""
        n = fs.abp_nodes()
        for s in "LR":
            vs = [x["var"] for x in n if x["bone"] == "Eye_" + s]
            self.assertEqual(vs[0], "FaceLidClose" + s)
            self.assertEqual(sorted(vs), sorted(v for v, _, b, _ in fs.LID_VARS if b == "Eye_" + s))
            c = next(x for x in n if x["var"] == "FaceLidClose" + s)
            self.assertEqual((c["kind"], c["space"]), ("rotate", "parent"))

    def test_lid_deg_one_value(self):
        import facefield as ff, rag_detail as rd
        self.assertEqual(ff.LID_DEG, rd.LID_DEG)

    def test_struct_members_in_facemorph_order(self):
        """S_FaceMorph (30_manager.json) has facemorph.MEMBERS in their order, LidCloseL / LidCloseR last, with the internal names
        the converter writes (member_internal)."""
        import facemorph as fm
        a = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "30_manager.json")))["assets"]
        st = next(x for x in a if x.get("type") == "struct" and x.get("path") == fm.STRUCT_PATH)
        self.assertEqual([m["name"] for m in st["members"]], [n for n, _ in fm.MEMBERS])
        self.assertEqual([m["name"] for m in st["members"]][-2:], ["LidCloseL", "LidCloseR"])
        for i, m in enumerate(st["members"]): self.assertEqual(m["internal_name"], fm.member_internal(i, m["name"]), m["name"])

    def test_no_name_clash(self):
        taken = {v for v, _, _ in bg.GROUPS} | {v for v, _ in bg.SHIFTS + bg.LATE_SHIFTS} | {v for v, _ in bg.ROTATIONS}
        self.assertFalse(taken & {n for n, _, _ in fs.ABP_VARS})


if __name__ == "__main__":
    unittest.main()
