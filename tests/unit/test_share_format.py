"""Share JSON format (internal design notes): the Python side of the contract."""
import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import share_format as sf


class Format(unittest.TestCase):
    def test_snapshot_schema_is_the_struct(self):
        import gen_manager_ui as ui
        self.assertEqual([n for n, _ in sf.SNAP_SCHEMA], ui.SNAP_FIELDS)

    def test_types_known(self):
        for sch in (sf.SNAP_SCHEMA, sf.MUT_SCHEMA, sf.OUTFIT_SCHEMA, sf.FACE_SCHEMA, sf.BODYP_SCHEMA, sf.MODP_SCHEMA, sf.APP_SCHEMA, sf.JPOSE_SCHEMA, sf.PARTNER_SCHEMA):
            for n, t in sch: self.assertIn(t, sf.VALUE_TYPES, n)

    def test_encoder_is_json(self):
        doc = {"altui": sf.FORMAT, "version": sf.VERSION, "entries": [sf.sample_look(i) for i in range(3)], "mods": {"M1": 'Mod "One"'}}
        self.assertEqual(json.loads(sf.encode(doc)), doc)

    def test_escapes(self):
        s = 'a"b\\c\nd\te'
        self.assertEqual(json.loads(sf.encode({"s": s})), {"s": s})
        self.assertEqual(sf.esc('a"b'), '"a\\"b"')
        self.assertEqual(json.loads(sf.encode({"s": "\x01x"})), {"s": "x"})   # other control characters dropped

    def test_size_of_fifty_looks(self):
        doc = {"altui": sf.FORMAT, "version": sf.VERSION, "entries": [sf.sample_look(i) for i in range(50)], "mods": {}}
        n = len(sf.encode(doc)); self.assertGreater(n, 100000); self.assertLess(n, 400000)


    def test_part2_schemas_are_struct_members(self):
        import json as j
        sts = {a["path"].rsplit("/", 1)[1]: [m["name"] for m in a.get("members", a.get("fields", []))]
               for a in j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "30_manager.json")))["assets"] if "members" in a or "fields" in a}
        for st, sch in (("S_Face", sf.FACE_SCHEMA), ("S_BodyPreset", sf.BODYP_SCHEMA), ("S_ModPreset", sf.MODP_SCHEMA)):
            self.assertTrue(set(n for n, _ in sch) <= set(sts[st]), st)
        self.assertEqual(sts["S_ShareAppearance"], ["Name"] + [n for n, _ in sf.APP_SCHEMA])


class AnimatedPose(unittest.TestCase):
    """Kind "pose" with the fields of animated poses (2026-12-11): written and read back; a text from AltUI 3.2 (no new fields) reads as a still pose."""
    PARTNER = {"Kind": "Zombie_01", "Meshes": ["/Game/Z/SK_Z.SK_Z"], "Props": [("/Game/P/Teddy", "hand_l", [1.0, 2.0, 3.0, 0.0, 90.0, 0.0, 1.0, 1.0, 1.0])],
               "Bones": ["pelvis", "head"], "Rot": [[1.0, 2.0, 3.0]] * 4, "RootRots": [[0.0, 5.0, 0.0]] * 2, "RootHeights": [80.0, 81.5],
               "Offset": [[10.0, 0.0, 0.0, 0.0, 180.0, 0.0, 1.0, 1.0, 1.0]] * 2}

    def anim(self):
        return {"Bones": ["pelvis", "head"], "Rot": [[0.0, 10.0 * f, 0.0] for f in range(2) for _ in range(2)], "RootRot": [0.0, 0.0, 0.0], "RootHeight": 90.0,
                "GazeSide": 0.0, "GazeUp": 0.0, "HasGaze": False, "Frames": 2, "Rate": 30.0, "Loop": True, "RootRots": [[1.25, 0.0, 0.0], [2.5, 0.0, 0.0]],
                "RootHeights": [90.0, 91.0], "RootShift": [[0.0, 1.0, 0.0], [0.0, 2.0, 0.0]], "Props": [("/Game/P/Cup", "hand_r", [0.5, 0.0, 0.0, 0.0, 0.0, 45.0, 1.0, 1.0, 0.5])],
                "Partner": dict(self.PARTNER)}

    def test_schema_is_the_struct(self):
        sts = {a["path"].rsplit("/", 1)[1]: [m["name"] for m in a.get("members", a.get("fields", []))]
               for a in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "30_manager.json")))["assets"] if "members" in a or "fields" in a}
        self.assertEqual([f for f, _ in sf.JPOSE_SCHEMA], [m for m in sts["S_JodiPose"] if m != "Name"])
        self.assertEqual([f for f, _ in sf.PARTNER_SCHEMA], sts["S_PosePartner"])

    def test_round_trip(self):
        v = self.anim(); data = json.loads(sf.encode(sf.write_schema(sf.JPOSE_SCHEMA, v)))
        self.assertEqual(data["Frames"], 2); self.assertIsInstance(data["Frames"], int)
        self.assertEqual(data["Props"], [["/Game/P/Cup", "hand_r", [0.5, 0.0, 0.0, 0.0, 0.0, 45.0, 1.0, 1.0, 0.5]]])
        self.assertEqual(data["Partner"]["Kind"], "Zombie_01"); self.assertEqual(data["Partner"]["Offset"][0][4], 180.0)
        self.assertEqual(sf.read_schema(sf.JPOSE_SCHEMA, data), v)

    def test_rounding(self):
        data = json.loads(sf.encode(sf.write_schema(sf.JPOSE_SCHEMA, dict(self.anim(), RootShift=[[0.123, 4.5678, -1.0]] * 2,
                                                                         Props=[("m", "b", [0.001, 0, 0, 0, 0, 0, 0.12345, 1, 1])]))))
        self.assertEqual(data["RootShift"][0], [0.12, 4.57, -1.0]); self.assertEqual(data["Props"][0][2][0], 0.0); self.assertEqual(data["Props"][0][2][6], 0.123)

    def test_no_partner_is_an_empty_object(self):
        data = json.loads(sf.encode(sf.write_schema(sf.JPOSE_SCHEMA, dict(self.anim(), Partner={}))))
        self.assertEqual(data["Partner"], {}); self.assertEqual(sf.read_schema(sf.JPOSE_SCHEMA, data)["Partner"], {})

    def test_partner_without_kind_reads_empty(self):
        self.assertEqual(sf.read_schema(sf.PARTNER_SCHEMA, {"Bones": ["a"]})["Kind"], "")

    def test_old_text_reads_as_a_still_pose(self):
        old = {"Bones": ["pelvis"], "Rot": [[1.0, 2.0, 3.0]], "RootRot": [0.0, 0.0, 0.0], "RootHeight": 90.0, "GazeSide": 0.5, "GazeUp": 0.0, "HasGaze": True}
        v = sf.read_schema(sf.JPOSE_SCHEMA, json.loads(sf.encode(old)))
        self.assertEqual((v["Frames"], v["Rate"], v["Loop"], v["RootRots"], v["RootHeights"], v["RootShift"], v["Props"], v["Partner"]), (0, 0.0, False, [], [], [], [], {}))
        self.assertEqual((v["Bones"], v["Rot"], v["GazeSide"], v["HasGaze"]), (["pelvis"], [[1.0, 2.0, 3.0]], 0.5, True))

    def test_a_minute_is_one_bulk_part(self):
        """62 bones x 1800 frames: the rotation list lies between two strings and is far longer than BULK_MIN - read as one token."""
        v = dict(self.anim(), Bones=["b%d" % i for i in range(62)], Rot=[[1.5, -2.25, 3.0]] * (62 * 1800), Frames=1800, Partner={})
        text = sf.encode(sf.write_schema(sf.JPOSE_SCHEMA, v)); seg = text.split('"Rot"')[1].split('"')[0]
        self.assertGreater(len(seg), sf.BULK_MIN); self.assertTrue(seg.startswith(":[[")); self.assertEqual(seg.strip(":,[]0123456789.-"), "")


if __name__ == "__main__":
    unittest.main()
