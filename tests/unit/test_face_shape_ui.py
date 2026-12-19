"""Face shape, manager side: Apply Body loads the chip's Face_Morphs (version, lid rows) after the bone scales and before
the face, Apply Face ends with Apply Face Shape, which sets every AUIFace morph (bRemoveZeroWeight: 0 = off the list) and
the lid bone variables of ABP_BodyScale; Face Shape Supported tells the UI whether the sliders work."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
import face_shape as fsh
from test_face_core import fn_graph, nodes, in_exec, load

P_ABP = "/Game/Mod/AltUI/ABP_BodyScale"


def exec_order(g):
    """Node ids in the order they first appear in the exec chains (enough for a straight chain like Apply Body's)."""
    out = []
    for chain in g.get("exec", []):
        for s in chain:
            i = s.split(":")[0]
            if i not in out: out.append(i)
    return out


def find_keys(g):
    """Keys of every Map_Find (a MakeLiteralName literal resolved to its value)."""
    lit = {n["id"]: n["in"].get("Value") for n in g["nodes"] if n.get("function") == "MakeLiteralName"}
    keys = [n["in"].get("Key") for n in g["nodes"] if n.get("function") == "Map_Find"]
    return {lit.get(k[1:].split(".")[0], k) if isinstance(k, str) and k.startswith("@") else k for k in keys}


def manager_vars():
    for a in load("30_manager.json"):
        if a.get("path", "").endswith("/BP_AltUIManager"):
            return {v["name"]: v for v in a["variables"]}


class FaceShapeUI(unittest.TestCase):
    def test_apply_body_loads_face_morphs(self):
        g = fn_graph("Apply Body"); order = exec_order(g)
        idx = lambda fn: order.index(next(n["id"] for n in g["nodes"] if n.get("kind") == "call_self" and n.get("function") == fn))
        self.assertLess(idx("Apply Body Scales"), idx("Load Face Morphs"))
        self.assertLess(idx("Load Face Morphs"), idx("Apply Face"))

    def test_load_face_morphs(self):
        g = fn_graph("Load Face Morphs")
        lr = nodes(g, kind="call_self", function="Load Face Morphs Rows"); self.assertEqual(len(lr), 1); self.assertIn("CurrentBody", json.dumps(g))
        self.assertTrue([n for n in nodes(g, kind="set", var="FaceLidRows") if n["in"].get("FaceLidRows") == "@%s.rows" % lr[0]["id"]])
        self.assertFalse(nodes(g, kind="get_row")); self.assertFalse(nodes(g, function="LoadAsset_Blocking"))   # one table loader (the helper)
        sets = nodes(g, kind="set", var="FaceShapeVersion")
        self.assertIn("0", [n["in"].get("FaceShapeVersion") for n in sets])   # reset first
        self.assertTrue(any(str(n["in"].get("FaceShapeVersion", "")).startswith("@") for n in sets))
        self.assertIn("Default", find_keys(g))
        self.assertTrue(nodes(g, kind="set", var="FaceShapeOk"))

    def test_load_face_morphs_rows(self):
        """The table loader of a chip by name: pure towards the manager's face shape state, the rows as its output."""
        g = fn_graph("Load Face Morphs Rows"); js = json.dumps(g)
        self.assertIn('"/Face_Morphs.Face_Morphs"', js); self.assertIn('"/Game/Mod/"', js)
        self.assertTrue(nodes(g, function="Map_Clear")); self.assertTrue(nodes(g, function="Map_Add"))
        self.assertTrue(nodes(g, kind="get_row")); self.assertTrue(nodes(g, function="GetDataTableRowNames"))
        cb = [n for n in g["nodes"] if n.get("function") == "EqualEqual_NameName" and n["in"].get("B") == "None" and n["in"].get("A") == "@entry.name"]
        self.assertTrue(cb)
        for c in nodes(g, kind="cast"): self.assertEqual(c.get("miss"), "ignore")
        for v in ("FaceLidRows", "FaceShapeVersion", "FaceShapeOk", "CurrentBody"): self.assertNotIn(v, js)
        self.assertTrue(any(l[1] == "return.rows" for l in g["links"]))
        self.assertEqual(len([n for n in g["nodes"] if n.get("kind") == "return_new"]), 0)
        sig = next(f for a in load("30_manager.json") for f in a.get("functions", []) if f["name"] == "Load Face Morphs Rows")
        self.assertEqual([p["name"] for p in sig["inputs"]], ["name"]); self.assertEqual([p["name"] for p in sig["outputs"]], ["rows"])

    def test_apply_face_ends_with_face_shape(self):
        g = fn_graph("Apply Face"); afs = nodes(g, kind="call_self", function="Apply Face Shape")
        self.assertEqual(len(afs), 1); self.assertEqual(exec_order(g)[-1], afs[0]["id"])

    def test_apply_face_shape_on(self):
        g = fn_graph("Apply Face Shape On")
        sm = [n for n in g["nodes"] if n.get("function") == "SetMorphTarget"]
        names = [n["in"]["MorphTargetName"] for n in sm]
        for m in fsh.MORPHS: self.assertEqual(names.count(m), 1, m)
        for n in sm: self.assertEqual(n["in"]["bRemoveZeroWeight"], "true"); self.assertTrue(in_exec(g, n["id"]))
        sets = {n["var"] for n in g["nodes"] if n.get("kind") == "set" and n.get("class") == P_ABP}
        self.assertEqual(sets, {v[0] for v in fsh.LID_VARS})
        self.assertTrue(any(c.get("class") == P_ABP and c.get("miss") == "ignore" for c in nodes(g, kind="cast")))
        self.assertTrue(nodes(g, function="MakeRotator")); self.assertTrue(nodes(g, function="MakeVector"))
        # every lid entry reads its rows (both directions) from the rows parameter
        keys = find_keys(g)
        for e in fsh.LID_ENTRIES: self.assertIn(e[3], keys); self.assertIn(e[4], keys)

    def test_apply_face_shape_wraps_on(self):
        g = fn_graph("Apply Face Shape")
        on = nodes(g, kind="call_self", function="Apply Face Shape On"); self.assertTrue(on)
        self.assertFalse([n for n in g["nodes"] if n.get("function") == "SetMorphTarget"])   # one graph, no double
        js = json.dumps(g)
        for v in ("FaceValues", "FaceLidRows", "FaceShapeOk", "Wearer"): self.assertIn(v, js)

    def test_body_scale_watch_reapplies_face(self):
        g = fn_graph("Body Scale Watch"); order = exec_order(g)
        called = {n["id"]: n["function"] for n in nodes(g, kind="call_self")}
        seq = [called[i] for i in order if i in called]
        self.assertIn("Apply Face Shape", seq); self.assertIn("Apply Eyes Closed", seq)
        self.assertLess(seq.index("Apply Body Scales"), seq.index("Apply Face Shape"))

    def test_face_shape_supported(self):
        """Per slider (face shape v2): ok = ScaleActive and FaceShapeVersion >= since (the row's constant from face_shape.ENTRIES)."""
        g = fn_graph("Face Shape Supported"); js = json.dumps(g)
        self.assertIn("ScaleActive", js); self.assertIn("Tip_ConvertedOnly", js)
        self.assertIn("return.ok", js); self.assertIn("return.tip", js)
        ge = [n for n in g["nodes"] if n.get("function") == "GreaterEqual_IntInt"]; self.assertEqual(len(ge), 1)
        self.assertEqual(ge[0]["in"]["B"], "@entry.since"); self.assertIn(ge[0]["in"]["A"].split(".")[0][1:], [n["id"] for n in nodes(g, kind="get", var="FaceShapeVersion")])
        an = [n for n in g["nodes"] if n.get("function") == "BooleanAND"]; self.assertEqual(len(an), 1)
        self.assertIn("@%s.ReturnValue" % ge[0]["id"], an[0]["in"].values())
        self.assertTrue(any(l == ["%s.ReturnValue" % an[0]["id"], "return.ok"] for l in g["links"]))
        sig = next(f for a in load("30_manager.json") for f in a.get("functions", []) if f["name"] == "Face Shape Supported")
        self.assertEqual([(p["name"], p["type"]) for p in sig["inputs"]], [("since", "int")])

    def test_gates_at_min_since(self):
        """The whole-block gates (FaceShapeOk, the follower's) only ask for any face shape (version >= MIN_SINCE); the rows
        of newer sliders are gated per row in Apply Face Shape On."""
        for name in ("Load Face Morphs", "Apply Face Shape"):
            ge = [n for n in fn_graph(name)["nodes"] if n.get("function") == "GreaterEqual_IntInt"]
            self.assertEqual([n["in"]["B"] for n in ge], [str(fsh.MIN_SINCE)], name)
        g = follower_fn("Apply Look Face")[1]["graph"]
        self.assertEqual([n["in"]["B"] for n in g["nodes"] if n.get("function") == "GreaterEqual_IntInt"], [str(fsh.MIN_SINCE)])

    def test_apply_face_shape_on_gates_per_slider(self):
        """Each morph's weight (and each lid weight) counts only while the chip's version (row Default of `rows`) >= its since."""
        g = fn_graph("Apply Face Shape On"); by = {n["id"]: n for n in g["nodes"]}
        ref = lambda v: by[v[1:].split(".")[0]]
        dflt = [n for n in g["nodes"] if n.get("function") == "Map_Find" and n["in"].get("TargetMap") == "@entry.rows"
                and n["in"].get("Key", "").startswith("@") and ref(n["in"]["Key"])["in"].get("Value") == "Default"]
        self.assertEqual(len(dflt), 1)
        ges = {n["in"]["B"]: n["id"] for n in g["nodes"] if n.get("function") == "GreaterEqual_IntInt"}
        self.assertEqual(sorted(ges), sorted(str(x) for x in fsh.SINCES))
        since = {m: e[6] for e in fsh.ENTRIES for m in (e[3], e[4])}
        for n in g["nodes"]:
            if n.get("function") != "SetMorphTarget": continue
            sel = ref(n["in"]["Value"]); self.assertEqual(sel["function"], "SelectFloat")
            an = ref(sel["in"]["bPickA"]); self.assertEqual(an["function"], "BooleanAND")
            self.assertIn("@%s.ReturnValue" % ges[str(since[n["in"]["MorphTargetName"]])], an["in"].values(), n["in"]["MorphTargetName"])
        lidw = [n for n in g["nodes"] if n.get("function") == "SelectFloat" and n["id"].startswith("l")]
        self.assertEqual(len(lidw), 2 * len(fsh.LID_ENTRIES))
        for n in lidw: self.assertEqual(ref(n["in"]["bPickA"])["function"], "BooleanAND")

    def test_apply_face_shape_on_range(self):
        """Range ±1.25 (face shape v2): every weight Apply Face Shape On takes from `values` (Jodi's FaceValues, a look's, a saved face,
        a preset, a share import, a follower's LookFaceValues - they all come through here) is clamped to 0..face_shape.RANGE before
        the gate: an imported 1.2 stays 1.2, 1.4 becomes 1.25 (morphs and lid weights alike)."""
        import bp_eval
        self.assertEqual(fsh.RANGE, 1.25)
        g = fn_graph("Apply Face Shape On"); by = {n["id"]: n for n in g["nodes"]}
        ref = lambda v: by[v[1:].split(".")[0]]
        sels = [ref(n["in"]["Value"]) for n in g["nodes"] if n.get("function") == "SetMorphTarget"]
        sels += [n for n in g["nodes"] if n.get("function") == "SelectFloat" and n["id"].startswith("l")]
        self.assertEqual(len(sels), len(fsh.MORPHS) + 2 * len(fsh.LID_ENTRIES))
        for sel in sels:
            cl = ref(sel["in"]["A"]); self.assertEqual(cl["function"], "FClamp", sel["id"])
            self.assertEqual((float(cl["in"]["Min"]), float(cl["in"]["Max"])), (0.0, fsh.RANGE))
            mf = ref(cl["in"]["Value"]); self.assertEqual(mf["function"], "Map_Find"); self.assertEqual(mf["in"]["TargetMap"], "@entry.values")
            self.assertTrue(cl["in"]["Value"].endswith(".Value"))
        cl = ref(sels[0]["in"]["A"])
        for v, want in ((1.2, 1.2), (1.4, 1.25), (1.25, 1.25), (0.3, 0.3), (-0.2, 0.0)):
            mini = {"nodes": [dict(cl, **{"in": dict(cl["in"], Value=repr(v))})], "exec": []}
            self.assertAlmostEqual(bp_eval.Run(mini, {}).pin("@%s.ReturnValue" % cl["id"]), want)

    def test_rows_right_range(self):
        """Face shape rows get Range = face_shape.RANGE (set on the widget before Set State) and show their value clamped to
        ±RANGE; the other face rows keep the widget's default 1.0."""
        g = fn_graph("Rebuild Face Right"); by = {n["id"]: n for n in g["nodes"]}; order = exec_order(g)
        ref = lambda v: by[v[1:].split(".")[0]]
        inits = [n for n in g["nodes"] if n.get("function") == "Init" and n.get("class", "").endswith("/W_FaceRow")]
        shape = {n["in"]["self"] for n in inits if n["in"]["key"].startswith("FS_")}
        rs = [n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "Range"]
        self.assertTrue(all(n.get("class", "").endswith("/W_FaceRow") for n in rs))
        self.assertEqual(sorted(n["in"]["self"] for n in rs), sorted(shape))
        for n in rs: self.assertEqual(float(n["in"]["Range"]), fsh.RANGE)
        ss = {n["in"]["self"]: n for n in g["nodes"] if n.get("function") == "Set State"}
        for n in rs:
            self.assertLess(order.index(n["id"]), order.index(ss[n["in"]["self"]]["id"]))
            cl = ref(ss[n["in"]["self"]]["in"]["value"]); self.assertEqual(cl["function"], "FClamp")
            self.assertEqual((float(cl["in"]["Min"]), float(cl["in"]["Max"])), (-fsh.RANGE, fsh.RANGE))
            self.assertEqual(ref(cl["in"]["Value"])["function"], "Subtract_FloatFloat")

    def test_apply_face_shape_on_lid_close(self):
        """Eyes_Shape (face shape v2): per side FsClose = sum over the lid entries of gated weight x row LidClose (degrees, + closes),
        then FaceLidClose = RotatorFromAxisAndAngle(rag_detail.LID_AXIS of the lid, FsClose) - the blink's closing axis."""
        import rag_detail as rd
        g = fn_graph("Apply Face Shape On"); by = {n["id"]: n for n in g["nodes"]}
        ref = lambda v: by[v[1:].split(".")[0]]
        for s in "LR":
            ras = [n for n in g["nodes"] if n.get("function") == "RotatorFromAxisAndAngle" and n["in"]["Axis"] == rd.vec_lit(rd.LID_AXIS["Eye_" + s])]
            self.assertEqual(len(ras), 1, s); ra = ras[0]
            self.assertEqual(ref(ra["in"]["Angle"]).get("var"), "FsClose" + s)
            st = [n for n in g["nodes"] if n.get("kind") == "set" and n.get("class") == P_ABP and n["var"] == "FaceLidClose" + s]
            self.assertEqual(len(st), 1); self.assertEqual(st[0]["in"]["FaceLidClose" + s], "@%s.ReturnValue" % ra["id"]); self.assertTrue(in_exec(g, st[0]["id"]))
            # reset to 0, then one sum step per lid row (both directions of each lid entry), weight = the gated SelectFloat
            zero = [n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "FsClose" + s and n["in"].get("FsClose" + s) == "0.0"]
            self.assertEqual(len(zero), 1); self.assertTrue(in_exec(g, zero[0]["id"]))
            mul = [n for n in g["nodes"] if n.get("function") == "Multiply_FloatFloat" and str(n["in"].get("A", "")).endswith(".LidClose" + s)]
            self.assertEqual(len(mul), 2 * len(fsh.LID_ENTRIES))
            for m in mul: self.assertEqual(ref(m["in"]["B"])["function"], "SelectFloat")
            sums = [n for n in g["nodes"] if n.get("kind") == "set" and n.get("var") == "FsClose" + s and n is not zero[0]]
            self.assertEqual(len(sums), 2 * len(fsh.LID_ENTRIES))
            for n in sums: self.assertTrue(in_exec(g, n["id"]))
        v = manager_vars(); self.assertEqual(v["FsCloseL"]["type"], "float"); self.assertEqual(v["FsCloseR"]["type"], "float")

    def test_vars_and_no_strstr(self):
        v = manager_vars()
        self.assertEqual(v["FaceShapeVersion"]["type"], "int"); self.assertEqual(v["FaceShapeOk"]["type"], "bool")
        self.assertEqual(v["FaceLidRows"].get("container"), "map"); self.assertTrue(v["FaceLidRows"]["value_type"].endswith("/S_FaceMorph"))
        for name in ("Load Face Morphs", "Apply Face Shape", "Apply Face Shape On", "Face Shape Supported"):
            self.assertNotIn("StrStr\"", json.dumps([n.get("function") for n in fn_graph(name)["nodes"]]).replace("Concat_StrStr\"", ""), name)
            rets = [n for n in fn_graph(name)["nodes"] if n.get("kind") == "return"]; self.assertLessEqual(len(rets), 1, name)


def map_keys(g, function):
    """Keys (literal names resolved) of every call to `function` (Map_Add / Map_Remove / Map_Contains / Map_Find)."""
    lit = {n["id"]: n["in"].get("Value") for n in g["nodes"] if n.get("function") == "MakeLiteralName"}
    out = []
    for n in g["nodes"]:
        if n.get("function") != function: continue
        k = n["in"].get("Key")
        out.append(lit.get(k[1:].split(".")[0], k) if isinstance(k, str) and k.startswith("@") else k)
    return out


def call_order(g, fn_name, cls_fn=None):
    """Exec order of the nodes calling `fn_name` (call or call_self)."""
    order = exec_order(g); ids = {n["id"] for n in g["nodes"] if n.get("function") == fn_name}
    return [i for i in order if i in ids]


class FaceShapeBlock(unittest.TestCase):
    """Task 12: the face shape block of the Face tab (left groups, right rows, reset links, greyed rows, texts)."""

    def test_groups_left(self):
        g = fn_graph("Rebuild Face Groups")
        heads = [n for n in g["nodes"] if n.get("function") == "Init" and n.get("class", "").endswith("/W_GroupHeader")]
        self.assertEqual(len(heads), 1); self.assertIn("Lbl_FaceShapeHead", json.dumps(g))
        inits = [n for n in g["nodes"] if n.get("function") == "Init" and n.get("class", "").endswith("/W_SlotTab")]
        slots = [n["in"]["slot"] for n in inits]
        import face as fc
        exp = fc.GROUPS + [fsh.group(a) for a in fsh.AREAS] + [fc.SAVED]
        self.assertEqual(slots, exp)   # the expression groups, the face shape areas, the saved faces last
        for n in inits:
            if n["in"]["slot"].startswith("FS_"): self.assertEqual(n["in"]["indent"], "true")
        for a in fsh.AREAS: self.assertIn("Cat_FS_" + a, json.dumps(g))
        # the heading comes after the last expression group and before the first area (exec order)
        order = exec_order(g); pos = {n["id"]: order.index(n["id"]) for n in inits + heads if n["id"] in order}
        by_slot = {n["in"]["slot"]: pos[n["id"]] for n in inits}
        self.assertLess(by_slot[fc.GROUPS[-1]], pos[heads[0]["id"]]); self.assertLess(pos[heads[0]["id"]], by_slot[fsh.group(fsh.AREAS[0])])
        # counts: both morph keys of every entry looked up
        keys = map_keys(g, "Map_Contains")
        for e in fsh.ENTRIES: self.assertIn(e[3], keys); self.assertIn(e[4], keys)

    def test_rows_right(self):
        g = fn_graph("Rebuild Face Right"); js = json.dumps(g)
        inits = [n for n in g["nodes"] if n.get("function") == "Init" and n.get("class", "").endswith("/W_FaceRow")]
        shape = {n["in"]["key"]: n for n in inits if n["in"]["key"].startswith("FS_")}
        self.assertEqual(sorted(shape), sorted(e[0] for e in fsh.ENTRIES))
        for n in shape.values(): self.assertEqual(n["in"]["bipolar"], "true")
        for e in fsh.ENTRIES: self.assertIn('"Face_%s"' % e[0], js)
        for f in ("Mark Shape", "Mark Converted Only", "Set Support Tip"):
            self.assertEqual(len([n for n in g["nodes"] if n.get("function") == f and n.get("class", "").endswith("/W_FaceRow")]) >= len(fsh.ENTRIES), True, f)
        fss = nodes(g, kind="call_self", function="Face Shape Supported"); self.assertEqual(len(fss), len(fsh.SINCES))   # one per since
        fsince = {n["id"]: int(n["in"]["since"]) for n in fss}
        tips = [n for n in g["nodes"] if n.get("function") == "Set Support Tip" and n["in"]["tip"][1:].split(".")[0] in fsince]   # not the survivor head rows' own tip
        self.assertEqual(len(tips), len(fsh.ENTRIES))
        sup = [n for n in g["nodes"] if n.get("function") == "Set Supported" and n["in"].get("enabled", "")[1:].split(".")[0] in fsince]
        self.assertEqual(len(sup), len(fsh.ENTRIES))
        # each row: Mark Shape(since), tip and ok from the Face Shape Supported of the same since
        key_of = {n["in"]["self"]: n["in"]["key"] for n in shape.values()}; since = {e[0]: e[6] for e in fsh.ENTRIES}
        ms = {n["in"]["self"]: n for n in g["nodes"] if n.get("function") == "Mark Shape"}
        for n in sup:
            k = key_of[n["in"]["self"]]
            self.assertEqual(fsince[n["in"]["enabled"][1:].split(".")[0]], since[k], k); self.assertEqual(ms[n["in"]["self"]]["in"]["since"], str(since[k]), k)
        for n in tips: self.assertEqual(fsince[n["in"]["tip"][1:].split(".")[0]], since[key_of[n["in"]["self"]]])
        # v1 chip: 30 rows usable, 10 grey; v2 chip: 40; standard body (no chip, ScaleActive false): all grey
        def usable(version, scale):
            return len([n for n in sup if scale and version >= fsince[n["in"]["enabled"][1:].split(".")[0]]])
        self.assertEqual((usable(1, True), usable(2, True), usable(0, False), usable(2, False), usable(0, True)), (30, 40, 0, 0, 0))
        order = exec_order(g); sup_of = {n["in"]["self"]: n for n in sup}
        for t in tips:   # tip first, paired by the row widget
            self.assertLess(order.index(t["id"]), order.index(sup_of[t["in"]["self"]]["id"]), t["id"])
        for a in ("FaceShapeResetArea", "FaceShapeResetAll", "Btn_FaceShapeResetArea", "Btn_FaceShapeResetAll", "Lbl_FaceShapeHint"): self.assertIn('"%s"' % a, js)
        keys = map_keys(g, "Map_Find")
        for e in fsh.ENTRIES: self.assertIn(e[3], keys); self.assertIn(e[4], keys)

    def test_shape_links_only_for_shape_groups(self):
        """Fix all / all to the game / the morph note sit on the expression branch, the reset links on the face shape branch."""
        g = fn_graph("Rebuild Face Right")
        def act_id(action):
            return next(n["id"] for n in g["nodes"] if n.get("function") == "Init" and n["in"].get("action") == action)
        def chain_with(i):
            return next(c for c in g["exec"] if any(s.split(":")[0] == i for s in c))
        exp = chain_with(act_id("FaceAllFixed")); shp = chain_with(act_id("FaceShapeResetArea"))
        self.assertNotEqual(exp, shp)
        self.assertEqual(exp[0], "bfs:else"); self.assertEqual(shp[0], "bs:else"); self.assertEqual(shp[1], "bfs")
        self.assertIn(act_id("FaceAllGame"), [s.split(":")[0] for s in exp]); self.assertIn(act_id("FaceShapeResetAll"), [s.split(":")[0] for s in shp])

    def test_row_changed_shape(self):
        g = fn_graph("Face Row Changed")
        adds, rems = map_keys(g, "Map_Add"), map_keys(g, "Map_Remove")
        for e in fsh.ENTRIES:
            self.assertEqual(adds.count(e[3]), 1); self.assertEqual(adds.count(e[4]), 1)
            self.assertEqual(rems.count(e[3]), 1); self.assertEqual(rems.count(e[4]), 1)
        afs = nodes(g, kind="call_self", function="Apply Face Shape"); self.assertEqual(len(afs), 1)
        self.assertTrue(any(c[0] == afs[0]["id"] and c[1] == "sd" for c in g["exec"]))   # then FaceDirty
        self.assertEqual(len([n for n in g["nodes"] if n.get("function") == "FMax"]), 2)
        # the shape adds go to Apply Face Shape, not to the whole Apply Face
        add_ids = {n["id"] for n in g["nodes"] if n.get("function") == "Map_Add" and str(n["in"].get("Key", "")).startswith("@s")}
        for c in g["exec"]:
            for a, b in zip(c, c[1:]):
                if a.split(":")[0] in add_ids and not b.split(":")[0] in add_ids: self.assertEqual(b, afs[0]["id"])

    def test_all_fixed_all_game_leave_shape(self):
        for name in ("Face All Fixed", "Face All Game"):
            g = fn_graph(name); keys = set(map_keys(g, "Map_Add") + map_keys(g, "Map_Remove") + map_keys(g, "Map_Contains"))
            self.assertFalse(keys & set(fsh.MORPHS), name); self.assertFalse(nodes(g, function="Map_Clear"), name)
        import face as fc
        self.assertEqual(sorted(map_keys(fn_graph("Face All Game"), "Map_Remove")), sorted(fc.KEYS))

    def test_shape_reset(self):
        g = fn_graph("Face Shape Reset")
        self.assertEqual(sorted(map_keys(g, "Map_Remove")), sorted(fsh.MORPHS))
        for f in ("Apply Face Shape", "Save Settings", "Rebuild Face Page"): self.assertTrue(nodes(g, kind="call_self", function=f), f)
        for a in fsh.AREAS: self.assertTrue([n for n in g["nodes"] if n.get("function") == "EqualEqual_NameName" and n["in"].get("B") == a], a)
        self.assertTrue([n for n in g["nodes"] if n.get("function") == "EqualEqual_NameName" and n["in"].get("B") == "None"])
        oma = fn_graph("On Menu Action")
        calls = nodes(oma, kind="call_self", function="Face Shape Reset"); self.assertEqual(len(calls), 2)
        self.assertIn("None", [n["in"]["area"] for n in calls])
        acts = [n["in"].get("B") for n in oma["nodes"] if n.get("function") == "EqualEqual_NameName"]
        self.assertIn("FaceShapeResetArea", acts); self.assertIn("FaceShapeResetAll", acts)

    def test_body_support_shape_rows(self):
        g = fn_graph("Apply Body Support")
        fss = nodes(g, kind="call_self", function="Face Shape Supported"); self.assertEqual(len(fss), 1)
        gsi = [n for n in nodes(g, kind="get", var="Since") if n.get("class", "").endswith("/W_FaceRow")]; self.assertEqual(len(gsi), 1)
        self.assertEqual(fss[0]["in"]["since"], "@%s.Since" % gsi[0]["id"]); self.assertIn(["fe.Array Element", gsi[0]["id"] + ".self"], g["links"])
        self.assertTrue([n for n in nodes(g, kind="set", var="FaceShapeShownVersion")])
        self.assertTrue([n for n in g["nodes"] if n.get("function") == "Set Supported" and n["in"].get("enabled") == "@%s.ok" % fss[0]["id"]])
        self.assertTrue([n for n in g["nodes"] if n.get("function") == "Set Support Tip" and n["in"].get("tip") == "@%s.tip" % fss[0]["id"]])
        self.assertTrue([n for n in g["nodes"] if n.get("function") == "StartsWith" and n["in"].get("InPrefix") == fsh.GROUP_PREFIX])
        # exec: face rows loop -> shape branch -> tip -> supported; the else branch keeps the eye-lid Set Supported(ScaleActive)
        fst = next(n["id"] for n in g["nodes"] if n.get("function") == "Set Support Tip" and n["in"]["tip"] == "@%s.tip" % fss[0]["id"])
        fsu = next(n["id"] for n in g["nodes"] if n.get("function") == "Set Supported" and n["in"].get("enabled") == "@%s.ok" % fss[0]["id"])
        ss = [n for n in g["nodes"] if n.get("function") == "Set Supported" and n["id"] != fsu and n["id"] != "shu"]; self.assertEqual(len(ss), 1)   # shu: the survivor head rows (own branch)
        sa = [n["id"] for n in nodes(g, kind="get", var="ScaleActive")]
        self.assertIn(ss[0]["in"]["enabled"].split(".")[0][1:], sa)
        self.assertIn(["fe", "bfs", fst, fsu], g["exec"]); self.assertIn(["bsv:else", ss[0]["id"]], g["exec"]); self.assertIn(["bfs:else", "bsv", "shk", "shu"], g["exec"])   # not a shape row: the survivor head rows, else the eye-lid rows
        self.assertTrue(nodes(g, kind="set", var="FaceShapeShown"))

    def test_check_body_support_compares_face_shape(self):
        """A change of FaceShapeOk alone (converted chip with / without Face_Morphs) also redraws the greyed rows."""
        g = fn_graph("Check Body Support"); js = json.dumps(g)
        for v in ("ScaleActive", "BodySupportShown", "FaceShapeOk", "FaceShapeShown", "FaceShapeVersion", "FaceShapeShownVersion"): self.assertIn('"%s"' % v, js)
        ne = [n for n in g["nodes"] if n.get("function") == "NotEqual_BoolBool"]; self.assertEqual(len(ne), 2)
        nei = [n for n in g["nodes"] if n.get("function") == "NotEqual_IntInt"]; self.assertEqual(len(nei), 1)   # v1 -> v2 chip: same FaceShapeOk, other rows
        orn = [n for n in g["nodes"] if n.get("function") == "BooleanOR"]; self.assertEqual(len(orn), 3)   # + the shown body (survivor head rows)
        ins = {v.split(".")[0][1:] for n in orn for v in (n["in"]["A"], n["in"]["B"])}
        self.assertTrue({n["id"] for n in ne + nei} <= ins)
        br = nodes(g, kind="branch"); self.assertEqual(len(br), 1); self.assertTrue(nodes(g, kind="call_self", function="Apply Body Support"))
        self.assertEqual(manager_vars()["FaceShapeShown"]["type"], "bool"); self.assertEqual(manager_vars()["FaceShapeShownVersion"]["type"], "int")

    def test_apply_body_checks_after_face_morphs(self):
        """Apply Body Scales checks the support with the old chip's FaceShapeOk; Apply Body checks again after Load Face Morphs."""
        g = fn_graph("Apply Body"); order = exec_order(g)
        ids = lambda fn: [order.index(n["id"]) for n in nodes(g, kind="call_self", function=fn) if n["id"] in order]
        lfm = ids("Load Face Morphs"); self.assertEqual(len(lfm), 1)
        self.assertTrue(any(i > lfm[0] for i in ids("Check Body Support")))

    def test_reconvert_tip(self):
        self.assertIn("Tip_FaceReconvert", json.dumps(fn_graph("Face Shape Supported")))

    def test_strings(self):
        import strings
        keys = ["Lbl_FaceShapeHead", "Btn_FaceShapeResetArea", "Btn_FaceShapeResetAll", "Lbl_FaceShapeHint", "Tip_FaceReconvert"]
        keys += ["Cat_FS_" + a for a in fsh.AREAS] + ["Face_" + e[0] for e in fsh.ENTRIES]
        for k in keys:
            v = strings.STRINGS[k]; self.assertEqual(len(v), 11, k)
            for t in v: self.assertTrue(t.strip(), k)


def follower_fn(name, files=("29b_follower.json", "50_manager_ui.json")):
    """A function of BP_AltUIFollower: its head in 29b, Apply Look Face's body in the manager UI file (augment)."""
    out = []
    for f in files:
        for a in load(f):
            if a.get("path", "").endswith("/BP_AltUIFollower"):
                out += [e for e in a.get("functions", []) if e["name"] == name]
    return out


def ragdoll_fn(name):
    return next(e for a in load("28_ragdoll.json") if a.get("path", "").endswith("/BP_AltUIRagdoll") for e in a.get("functions", []) if e["name"] == name)


class FaceShapeCarried(unittest.TestCase):
    """Task 13: followers, ragdoll copies, looks, saved faces and share JSON carry the face shape."""
    def test_look_morph_capture_unfiltered(self):
        """The look capture (Jodi -> FolMorphN/V) takes every morph of her mesh: AUIFace_* come along (no prefix filter)."""
        g = next(e["graph"] for a in load("50_manager_ui.json") for e in a.get("functions", [])
                 if e.get("graph") and any(n.get("function") == "K2_GetAllMorphTargetNames" for n in e["graph"]["nodes"])
                 and any(n.get("var") == "FolMorphN" for n in e["graph"]["nodes"]))
        js = json.dumps(g)
        self.assertNotIn("AUIFace", js); self.assertNotIn(fsh.GROUP_PREFIX, js)
        mn = nodes(g, function="K2_GetAllMorphTargetNames")[0]["id"]
        fe = next(n for n in nodes(g, kind="foreach") if n["in"]["Array"] == "@%s.ReturnValue" % mn)
        adds = [n for n in nodes(g, function="Array_Add") if n["in"]["TargetArray"].endswith(".FolMorphN")]
        self.assertTrue(adds)
        for n in adds: self.assertIn([fe["id"], n["id"]], [ch[:2] for ch in g["exec"]])   # straight off the loop body (no branch in between)
        self.assertFalse([n for n in g["nodes"] if n.get("function") in ("StartsWith", "Contains", "StrStr", "FindSubstring")
                          and "Morph" in json.dumps(n["in"])])

    def test_follower_apply_look_calls_face(self):
        heads = follower_fn("Apply Look Face"); self.assertEqual(len(heads), 2)   # head (29b) + body (50, augment)
        self.assertFalse(heads[0].get("graph")); self.assertTrue(heads[1].get("graph"))
        al = follower_fn("Apply Look", files=("29b_follower.json",))[0]["graph"]
        alf = nodes(al, kind="call_self", function="Apply Look Face"); self.assertEqual(len(alf), 1)
        smv = next(n for n in al["nodes"] if n.get("function") == "SetMorphTarget" and "Array Element" in n["in"]["MorphTargetName"])
        loop = smv["in"]["MorphTargetName"][1:].split(".")[0]
        self.assertIn([loop + ":Completed", alf[0]["id"]], [ch[:2] for ch in al["exec"]])   # after the morph loop

    def test_follower_face_graph(self):
        g = follower_fn("Apply Look Face")[1]["graph"]
        on = [n for n in g["nodes"] if n.get("function") == "Apply Face Shape On"]; self.assertEqual(len(on), 1); on = on[0]
        self.assertTrue(in_exec(g, on["id"])); self.assertTrue(on["class"].endswith("/BP_AltUIManager"))
        me = nodes(g, kind="self")[0]["id"]; self.assertEqual(on["in"]["char"], "@%s.self" % me)
        lr = [n for n in g["nodes"] if n.get("function") == "Load Face Morphs Rows"]; self.assertEqual(len(lr), 1)
        self.assertEqual(on["in"]["rows"], "@%s.rows" % lr[0]["id"]); self.assertTrue(in_exec(g, lr[0]["id"]))
        bm = [n for n in g["nodes"] if n.get("function") == "Body Of Mesh Path"]; self.assertEqual(lr[0]["in"]["name"], "@%s.body" % bm[0]["id"])
        # values: a map built from LookMorphN / LookMorphV
        self.assertTrue(on["in"]["values"].endswith(".LookFaceValues"))
        add = nodes(g, function="Map_Add")[0]; self.assertTrue(add["in"]["TargetMap"].endswith(".LookFaceValues"))
        fe = nodes(g, kind="foreach")[0]; self.assertTrue(fe["in"]["Array"].endswith(".LookMorphN"))
        self.assertEqual(add["in"]["Key"], "@%s.Array Element" % fe["id"])
        mv = nodes(g, function="Array_Get"); self.assertTrue(any(n["in"]["TargetArray"].endswith(".LookMorphV") and add["in"]["Value"] == "@%s.Item" % n["id"] for n in mv))
        self.assertTrue(nodes(g, function="Map_Clear"))
        for c in nodes(g, kind="cast"): self.assertEqual(c.get("miss"), "ignore")
        fvars = {v["name"]: v for a in load("29b_follower.json") if a.get("path", "").endswith("/BP_AltUIFollower") for v in a["variables"]}
        self.assertEqual((fvars["LookFaceValues"].get("container"), fvars["LookFaceValues"].get("value_type")), ("map", "float"))

    def test_ragdoll_does_not_copy_lids(self):
        # The copy's pose comes from SnapshotPose of Jodi's mesh, which already contains the lid offsets of her post-process ABP;
        # copying the lid variables as well would apply them twice (and again with every re-snapshot).
        cf = ragdoll_fn("Copy From")["graph"]
        self.assertFalse(nodes(cf, function="Copy Face Lids"))
        lids = {v[0] for v in fsh.LID_VARS}
        self.assertFalse([n for n in cf["nodes"] if n.get("kind") == "set" and n.get("var") in lids])
        self.assertFalse([n for n in cf["nodes"] if n.get("function") == "Copy Face Lids"])

    def test_share_writers_unfiltered(self):
        """Sh W Face (S_Face.Values) and the look writer (S_Snapshot.Face) write every key of the map."""
        import share_bp as sb, share_format as sf
        for sname, field in (("Face", "Values"), ("Snap", "Face")):
            g = sb.f_sh_w_schema(sname)["graph"]
            p = "f%d_" % [f for f, _ in sb.SCHEMAS[sname][1]].index(field)
            ks = nodes(g, id=p + "ks")[0]; self.assertEqual(ks["function"], "Map_Keys"); self.assertEqual(ks["in"]["TargetMap"], "@bv." + field)
            fe = nodes(g, id=p + "fe")[0]; self.assertEqual(fe["in"]["Array"], "@%sks.Keys" % p)
            mine = [n for n in g["nodes"] if n["id"].startswith(p)]
            self.assertFalse([n for n in mine if n.get("function") in ("StartsWith", "Contains", "FindSubstring", "EqualEqual_NameName", "EqualEqual_StriStri")])
            self.assertEqual([n["id"] for n in mine if n.get("kind") == "branch"], [p + "b"])   # only the comma branch
        doc = {"altui": sf.FORMAT, "version": sf.VERSION, "entries": [
            {"kind": "face", "name": "Shape", "data": {"Values": {"AUIFace_Nose_Width_Pos": 0.4, "Smile": 0.5}, "FaceAdd": False}},
            dict(sf.sample_look(0), data=dict(sf.sample_look(0)["data"], Face={"AUIFace_Nose_Width_Pos": 0.4}))], "mods": {}}
        out = sf.encode(doc); self.assertIn('"AUIFace_Nose_Width_Pos":0.4', out.replace(" ", ""))
        back = json.loads(out)
        self.assertEqual(back["entries"][0]["data"]["Values"]["AUIFace_Nose_Width_Pos"], 0.4)
        self.assertEqual(back["entries"][1]["data"]["Face"]["AUIFace_Nose_Width_Pos"], 0.4)


if __name__ == "__main__":
    unittest.main()
