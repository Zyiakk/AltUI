"""gazemeasure: degrees the gaze morphs Face_Eye2Left/Right/Up/Down turn a body's eyes, stored in Body_Scale (S_BodyScale).

Synthetic: the sphere head of meshfixture with two eyeballs (r 1.2 cm, 3.2 cm to each side), lids that the morphs move but not
rigidly, a stray strip they only shift, skin they do not move, and the head's own skin around the eyes moved as well - only the
eyeballs may count. Real bodies (skipped when absent): the JodiHD chip from the mod store and the game's own body from
$EXTRACTED, against BenenG47's measurement of both (look-at sources, 2026-12-12)."""
import math, os, sys, tempfile, shutil, unittest
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, "..", "..", "scripts"), H]
import cfg, meshfixture, realmods
from uasset_pkg import Package
import morphwrite as mw
import skelmesh_read as sr
import gazemeasure as gm
import bodyscale_groups as bg

# per morph: (left eye, right eye) degrees; the averages are the JodiHD numbers
ANGLES = {"Face_Eye2Left": (36.5, 33.8), "Face_Eye2Right": (35.0, 37.9), "Face_Eye2Up": (25.1, 24.9), "Face_Eye2Down": (24.7, 24.9)}
MEAN = {"GazeLeftDeg": 35.15, "GazeRightDeg": 36.45, "GazeUpDeg": 25.0, "GazeDownDeg": 24.8}
AXIS = {"Face_Eye2Left": (0.0, 0.0, 1.0), "Face_Eye2Right": (0.0, 0.0, -1.0), "Face_Eye2Up": (1.0, 0.0, 0.0), "Face_Eye2Down": (-1.0, 0.0, 0.0)}


def rotate(p, c, axis, deg):
    """p turned about the axis through c (Rodrigues)."""
    a = math.radians(deg); k = axis; v = [p[i] - c[i] for i in range(3)]
    cr = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
    dot = sum(k[i] * v[i] for i in range(3))
    return tuple(c[i] + v[i] * math.cos(a) + cr[i] * math.sin(a) + k[i] * dot * (1 - math.cos(a)) for i in range(3))


def half_sphere(c, r, front, rings=8, segments=16):
    """One half (front: y >= c.y) of a UV sphere as its own piece - an eyeball cut at a UV seam."""
    pos, idx = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for s in range(segments + 1):
            ph = math.pi * s / segments + (0.0 if front else math.pi)
            pos.append((c[0] + r * math.sin(th) * math.cos(ph), c[1] + r * math.sin(th) * math.sin(ph), c[2] + r * math.cos(th)))
    row = segments + 1
    for i in range(rings):
        for s in range(segments):
            a, b, cc, d = i * row + s, i * row + s + 1, (i + 1) * row + s, (i + 1) * row + s + 1
            idx += [a, b, d, a, d, cc]
    return pos, idx


def strip(points):
    """A strip of triangles along the points (two rows: as given and 0.1 cm lower)."""
    pos = list(points) + [(p[0], p[1], p[2] - 0.1) for p in points]
    n = len(points); idx = []
    for i in range(n - 1):
        idx += [i, i + 1, n + i + 1, i, n + i + 1, n + i]
    return pos, idx


def synthetic(drop=None, eye_scale=None):
    """(package, eyeball centres) of the sphere head with eyes, lids, a shifted strip and still skin; gaze morphs on LOD 0.
    eye_scale {eye: s}: that eyeball is s times the size its morph deltas were made for (a body mod that reshaped the eye
    under the game's morphs) - the morph no longer turns it as one body, the more so the further s is from 1."""
    plain = sr.read_mesh(Package.from_bytes(*meshfixture.sphere_head()))
    comp = sr.bone_component_transforms(plain)
    bones = {b: comp[plain.bones.index(b)][1] for b in ("Eye_L", "Eye_R")}
    centres = {e: (3.2 if bones[e][0] > 0 else -3.2, bones[e][1] + 0.3, bones[e][2]) for e in bones}
    parts, roles = [], []                                     # roles: (kind, eye) per part, in order
    for e, c in centres.items():
        for front in (True, False):
            parts.append(half_sphere(c, 1.2, front)); roles.append(("eye", e))
        lid = [(c[0] + 1.4 * math.sin(a), c[1] + 1.4 * math.cos(a), c[2] + 0.6) for a in [x * 0.2 - 1.0 for x in range(11)]]
        parts.append(strip(lid)); roles.append(("lid", e))
        parts.append(strip([(c[0] + 0.3 * k, c[1] + 1.8, c[2] + 1.6) for k in range(4)])); roles.append(("shift", e))
        parts.append(strip([(c[0] + 0.3 * k, c[1] + 1.0, c[2] - 1.8) for k in range(5)])); roles.append(("still", e))
    pkg = Package.from_bytes(*meshfixture.sphere_head(extra=parts))
    mesh = sr.read_mesh(pkg); pos = mesh.lods[0].positions
    base = len(pos) - sum(len(p) for p, _ in parts)
    specs = []
    for m, (al, ar) in ANGLES.items():
        if m == drop:
            continue
        deltas = {}
        # the head's own skin around the eyes moves too (as on JodiHD)
        for v in range(base):
            if min(math.dist(pos[v], c) for c in centres.values()) < 3.0:
                deltas[v] = (0.0, 0.0, 0.05)
        o = base
        for (p, _), (kind, e) in zip(parts, roles):
            c = centres[e]; ang = al if e == "Eye_L" else ar
            for k, q in enumerate(p):
                if kind == "eye":
                    f = (eye_scale or {}).get(e, 1.0); q0 = tuple(c[i] + (q[i] - c[i]) / f for i in range(3))
                    r = rotate(q0, c, AXIS[m], ang); deltas[o + k] = tuple(r[i] - q0[i] for i in range(3))
                elif kind == "lid":                                   # pulled along, more the higher it sits: not rigid
                    deltas[o + k] = (0.0, 0.0, 0.2 * (q[0] - c[0]) ** 2)
                elif kind == "shift":                                 # rigid, but only shifted
                    deltas[o + k] = (0.0, 0.0, 0.15)
            o += len(p)
        ml = mw.MorphLod([(v, d, (0.0, 0.0, 0.0)) for v, d in sorted(deltas.items())], len(pos), [0])
        specs.append((m, [ml]))
    mw.add_morphs(pkg, specs)
    return Package.from_bytes(*pkg.write()), centres


class Synthetic(unittest.TestCase):
    def test_angles_of_both_eyes_averaged(self):
        pkg, _ = synthetic()
        angles, detail = gm.measure_why(pkg)
        self.assertIsNotNone(angles, detail)
        self.assertEqual(sorted(angles), sorted(bg.GAZE_MEMBERS))
        for k, v in MEAN.items():
            self.assertAlmostEqual(angles[k], v, delta=0.05, msg=k)
        # each eye on its own, from both halves of its eyeball (2 x 9 x 17 vertices), the rest left out
        for e, i in (("Eye_L", 0), ("Eye_R", 1)):
            self.assertEqual(detail["vertices"][e], 2 * 9 * 17)
            for (key, m) in gm.MORPHS:
                self.assertAlmostEqual(detail["eyes"][e][key], ANGLES[m][i], delta=0.05, msg=(e, m))
        self.assertEqual(gm.measure(pkg), angles)

    def test_one_eye_turning_unevenly_left_out(self):
        """An eyeball 40 % smaller than its morph was made for does not turn as one body: the other eye alone gives the angles."""
        angles, detail = gm.measure_why(synthetic(eye_scale={"Eye_L": 0.6})[0])
        self.assertIsNotNone(angles, detail)
        self.assertEqual(sorted(detail["eyes"]), ["Eye_R"]); self.assertIn("Eye_R only", detail["note"])
        for key, m in gm.MORPHS:
            self.assertAlmostEqual(angles[key], ANGLES[m][1], delta=0.05, msg=key)
        self.assertTrue(gm.line(angles, detail["note"]).endswith("(Eye_R only, Eye_L does not turn as one body)"))

    def test_slightly_reshaped_eyes_still_measured(self):
        """Eyeballs 6 % smaller than their morphs were made for (as on Dv1) still count: the same shift turns a smaller eye
        further, and that is what the player sees (about 2 degrees more here)."""
        angles, detail = gm.measure_why(synthetic(eye_scale={"Eye_L": 0.94, "Eye_R": 0.94})[0])
        self.assertIsNotNone(angles, detail); self.assertNotIn("note", detail)
        for k, v in MEAN.items():
            self.assertGreater(angles[k], v + 1.0, k); self.assertLess(angles[k], v + 3.0, k)

    def test_missing_morph(self):
        pkg, _ = synthetic(drop="Face_Eye2Up")
        self.assertEqual(gm.measure_why(pkg), (None, "missing morph Face_Eye2Up"))
        self.assertIsNone(gm.measure(pkg))

    def test_no_eyeballs(self):
        """Morphs present but nothing turns rigidly near the eyes (the sphere head alone) -> no measurement."""
        pkg = Package.from_bytes(*meshfixture.sphere_head()); n = len(sr.read_mesh(pkg).lods[0].positions)
        mw.add_morphs(pkg, [(m, [mw.MorphLod([(0, (0.0, 0.0, 0.1), (0.0, 0.0, 0.0))], n, [0])]) for _, m in gm.MORPHS])
        angles, why = gm.measure_why(Package.from_bytes(*pkg.write()))
        self.assertIsNone(angles); self.assertTrue(why.startswith("no eyeball vertices"), why)

    def test_rotation_fit(self):
        pts = [(math.cos(k), math.sin(2 * k), 0.3 * k) for k in range(30)]
        for deg in (0.5, 24.8, 90.0, 179.0):
            q = [rotate(p, (1.0, 2.0, 3.0), (0.6, 0.0, 0.8), deg) for p in pts]
            ang, dev = gm.rotation(pts, q)
            self.assertAlmostEqual(ang, deg, places=6); self.assertLess(dev, 1e-9)

    def test_console_line(self):
        self.assertEqual(gm.line({"GazeLeftDeg": 35.15, "GazeRightDeg": 36.45, "GazeUpDeg": 25.0, "GazeDownDeg": 24.8}),
                         "gaze angles: L 35.15 R 36.45 U 25.00 D 24.80")
        self.assertEqual(gm.line(None, "missing morph Face_Eye2Up"), "gaze angles: skipped (missing morph Face_Eye2Up)")


class Table(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def row(self, gaze):
        import uasset_props
        from uasset_datatable import make_body_scale_table
        defaults = {v: [1.0, 1.1, 1.2] for v, _, _ in bg.GROUPS}
        ua, ux = make_body_scale_table("/Game/Mod/BodyAltUI_X", defaults, gaze).write() if gaze is not None else \
            make_body_scale_table("/Game/Mod/BodyAltUI_X", defaults).write()
        p = os.path.join(self.d, "Body_Scale.uasset")
        with open(p, "wb") as f: f.write(ua)
        with open(p[:-7] + ".uexp", "wb") as f: f.write(ux)
        return next(iter(uasset_props.dump(p).values()))["rows"]["Default"]

    def test_gaze_floats_in_row(self):
        row = self.row(MEAN)
        for i, n in enumerate(bg.GAZE_MEMBERS):
            self.assertAlmostEqual(row[bg.member_internal(len(bg.GROUPS) + i, n)], MEAN[n], places=4)
        self.assertEqual([round(row[bg.member_internal(0, "Breasts")][k], 3) for k in "xyz"], [1.0, 1.1, 1.2])

    def test_without_gaze_zero(self):
        row = self.row(None)
        for i, n in enumerate(bg.GAZE_MEMBERS):
            self.assertEqual(row[bg.member_internal(len(bg.GROUPS) + i, n)], 0.0)

    def test_struct_members_appended(self):
        m = bg.struct_members()
        self.assertEqual([(v, i) for v, i, _ in m[:len(bg.GROUPS)]], [(v, bg.member_internal(k, v)) for k, (v, _, _) in enumerate(bg.GROUPS)])
        self.assertEqual(m[0][1], bg.member_internal(0, "Breasts")); self.assertTrue(m[0][1].startswith("Breasts_2_"))
        self.assertEqual({k for _, _, k in m[:len(bg.GROUPS)]}, {"vector"})
        self.assertEqual([(v, k) for v, _, k in m[len(bg.GROUPS):]], [(n, "float") for n in bg.GAZE_MEMBERS])
        self.assertEqual(bg.GAZE_MEMBERS, ["GazeLeftDeg", "GazeRightDeg", "GazeUpDeg", "GazeDownDeg"])
        self.assertEqual(m[-1][1], bg.member_internal(len(bg.GROUPS) + 3, "GazeDownDeg"))


def game_body():
    ex = cfg.path("EXTRACTED")
    if not ex:
        return ""
    for rel in ("game/TheKillingAntidote/Content/Project/Character/Jodi/Body/Female.uasset",
                "characters/jodi_skin/src/TheKillingAntidote/Content/Project/Character/Jodi/Body/Female.uasset"):
        p = os.path.join(ex, rel)
        if os.path.exists(p) and os.path.exists(p[:-7] + ".uexp"):
            return p
    return ""


class RealBodies(unittest.TestCase):
    def check(self, pkg, want):
        angles, detail = gm.measure_why(pkg)
        self.assertIsNotNone(angles, detail)
        for k, v in zip(bg.GAZE_MEMBERS, want):
            self.assertAlmostEqual(angles[k], v, delta=0.2, msg=k)

    @unittest.skipUnless(realmods.have("BodyAltUI_JodiHD.pak"), "JodiHD chip not in the mod store")
    def test_jodihd(self):
        from pakio import open_pak
        with open_pak(realmods.find("BodyAltUI_JodiHD.pak")) as pk:
            k = next(k for k in pk.files if k.lower().endswith("female.uasset"))
            pkg = Package.from_bytes(pk.read(k), pk.read(k[:-7] + ".uexp"))
        self.check(pkg, (35.15, 36.45, 25.0, 24.8))

    @unittest.skipUnless(game_body(), "the game's Female mesh is not extracted ($EXTRACTED)")
    def test_game_body(self):
        p = game_body()
        with open(p, "rb") as a, open(p[:-7] + ".uexp", "rb") as x:
            pkg = Package.from_bytes(a.read(), x.read())
        self.check(pkg, (25.0, 25.0, 25.0, 24.8))


@unittest.skipUnless(realmods.have("Jodi_New_Pussy.pak"), "body pak not in the mod store")
class Convert(unittest.TestCase):
    """bodypak: the angles go into Body_Scale, the log and the console line."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def test_angles_in_table_and_log(self):
        import bodypak, uasset_props
        from pak11_extract import Pak
        out, log = bodypak.convert(realmods.find("Jodi_New_Pussy.pak"), name="BodyAltUI_Gaze", out_dir=self.d, face=False)
        for k, v in zip(bg.GAZE_MEMBERS, (35.15, 36.45, 25.0, 24.8)):
            self.assertAlmostEqual(log["gaze"][k], v, delta=0.2, msg=k)
        self.assertEqual(sorted(log["gaze_vertices"]), ["Eye_L", "Eye_R"])
        self.assertEqual(bodypak.gaze_line(log), gm.line(log["gaze"]))
        pk = Pak(out); p = os.path.join(self.d, "Body_Scale.uasset")
        with open(p, "wb") as f: f.write(pk.read("/Body_Scale.uasset"))
        with open(p[:-7] + ".uexp", "wb") as f: f.write(pk.read("/Body_Scale.uexp"))
        row = next(iter(uasset_props.dump(p).values()))["rows"]["Default"]
        for i, n in enumerate(bg.GAZE_MEMBERS):
            self.assertAlmostEqual(row[bg.member_internal(len(bg.GROUPS) + i, n)], log["gaze"][n], places=4)

    def test_keep_abp_skips(self):
        import bodypak
        _, log = bodypak.convert(realmods.find("Jodi_New_Pussy.pak"), name="BodyAltUI_GazeK", out_dir=self.d, keep_abp=True)
        self.assertEqual(log["gaze"], {"skipped": "--keep-abp"})
        self.assertEqual(bodypak.gaze_line(log), "gaze angles: skipped (--keep-abp)")


class AddFace(unittest.TestCase):
    """bodypak --add-face on a chip converted before the angles were measured: they are filled in, also when the face shape
    is already up to date; the chip's own bone scales and every other file stay."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.fields = os.path.join(self.d, "fields"); os.makedirs(self.fields)   # a slider list without field files: no face morphs to make
        with open(os.path.join(self.fields, "order.json"), "w") as f:
            f.write('{"version": 1, "areas": [{"area": "Nose", "kinds": [{"kind": "Length"}]}]}')

    def chip(self, gaze=None, face=True, table=True, drop=None):
        import bodypak
        from uasset_datatable import make_body_scale_table, make_face_morphs_table
        name = "BodyAltUI_X"; defaults = {v: [1.0, 1.0, 1.0] for v, _, _ in bg.GROUPS}; defaults["Thighs"] = [1.0, 1.1, 1.2]
        files = {"Female": synthetic(drop=drop)[0].write()}
        if table: files["Body_Scale"] = make_body_scale_table("/Game/Mod/" + name, defaults, gaze).write()
        if face: files["Face_Morphs"] = make_face_morphs_table("/Game/Mod/" + name, 0, {}).write()
        entries = [(n + e, ) + bodypak.plain_entry(b) for n, (a, x) in files.items() for e, b in ((".uasset", a), (".uexp", x))]
        entries.append(("Female.ubulk",) + bodypak.plain_entry(b"bulk data"))
        out = os.path.join(self.d, name + ".pak")
        bodypak.write_pak(out, bodypak.MOUNT_PREFIX + name + "/", [], entries, 1)
        return out

    def files(self, pak):
        from pakio import open_pak
        with open_pak(pak) as pk:
            return {k.lstrip("/"): pk.read(k) for k in pk.files}

    def row(self, pak):
        import uasset_props
        f = self.files(pak)
        return next(iter(uasset_props.dump_bytes(f["Body_Scale.uasset"], f["Body_Scale.uexp"]).values()))["rows"]["Default"]

    def assertRow(self, pak, want):
        row = self.row(pak)
        for i, n in enumerate(bg.GAZE_MEMBERS):
            self.assertAlmostEqual(row[bg.member_internal(len(bg.GROUPS) + i, n)], want[n], delta=0.05, msg=n)
        for i, (v, _, _) in enumerate(bg.GROUPS):
            self.assertEqual([round(row[bg.member_internal(i, v)][k], 3) for k in "xyz"], [1.0, 1.1, 1.2] if v == "Thighs" else [1.0, 1.0, 1.0], v)

    def test_filled_when_face_is_up_to_date(self):
        import bodypak
        p = self.chip(); before = self.files(p)
        rep = bodypak.add_face(p, face_dir=self.fields)
        self.assertEqual(rep["status"], "skipped"); self.assertTrue(rep["gaze_added"])
        self.assertEqual(bodypak.gaze_line(rep), "gaze angles: L 35.15 R 36.45 U 25.00 D 24.80")
        self.assertRow(p, MEAN)
        after = self.files(p)
        self.assertEqual(sorted(after), sorted(before))
        self.assertEqual([k for k in before if before[k] != after[k] and not k.startswith("Body_Scale.")], [])
        self.assertEqual([f for f in os.listdir(self.d) if f.endswith((".tmp", ".bak"))], [])   # a .bak is only ever the chip before its face morphs

    def test_filled_with_new_face_morphs(self):
        import bodypak
        p = self.chip(face=False)
        rep = bodypak.add_face(p, face_dir=self.fields)
        self.assertEqual(rep["status"], "ok", rep); self.assertTrue(rep["gaze_added"]); self.assertRow(p, MEAN)
        self.assertNotIn("Face_Morphs.uasset", self.files(p + ".bak"))

    def test_second_time_unchanged(self):
        import bodypak
        p = self.chip(); bodypak.add_face(p, face_dir=self.fields)
        with open(p, "rb") as f: first = f.read()
        rep = bodypak.add_face(p, face_dir=self.fields)
        self.assertFalse(rep["gaze_added"]); self.assertEqual(rep["gaze"], {"skipped": "already there"})
        with open(p, "rb") as f: self.assertEqual(f.read(), first)

    def test_angles_in_the_chip_kept(self):
        import bodypak
        own = {"GazeLeftDeg": 30.0, "GazeRightDeg": 31.0, "GazeUpDeg": 20.0, "GazeDownDeg": 21.0}
        p = self.chip(gaze=own)
        self.assertFalse(bodypak.add_face(p, face_dir=self.fields)["gaze_added"]); self.assertRow(p, own)

    def test_not_measurable_or_no_table_left_alone(self):
        import bodypak
        for kw, why in (({"drop": "Face_Eye2Up"}, "missing morph Face_Eye2Up"), ({"table": False}, "no Body_Scale table in the chip")):
            p = self.chip(**kw)
            with open(p, "rb") as f: first = f.read()
            rep = bodypak.add_face(p, face_dir=self.fields)
            self.assertEqual((rep["status"], rep["gaze"], rep["gaze_added"]), ("skipped", {"skipped": why}, False))
            with open(p, "rb") as f: self.assertEqual(f.read(), first)


if __name__ == "__main__":
    unittest.main()
