"""2026-12-24 (spec 2026-12-24-objekt-licht-design): light on placed objects - rules, actor, manager, widgets, texts."""
import json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
import proplight as pl


class Rules(unittest.TestCase):
    def test_numbers_from_spec(self):
        self.assertEqual(pl.MAX_LM, 5000.0); self.assertEqual(pl.BRIGHT_DEFAULT, 0.3)
        self.assertEqual((pl.RANGE_MIN, pl.RANGE_MAX, pl.RANGE_DEFAULT), (100.0, 3000.0, 800.0))
        self.assertEqual((pl.CONE_MIN, pl.CONE_MAX, pl.CONE_DEFAULT), (10.0, 80.0, 45.0))
        self.assertEqual(pl.INNER, 0.8); self.assertEqual(pl.START_Z, 0.8)

    def test_color_is_ffd9a8_linear(self):
        # sRGB FF D9 A8 -> linear 1.0, 0.693, 0.392
        self.assertEqual(pl.COLOR_DEFAULT, "(R=1.0,G=0.693,B=0.392,A=1.0)")

    def test_lumens_linear(self):
        self.assertEqual(pl.lumens(0.0), 0.0); self.assertEqual(pl.lumens(1.0), 5000.0); self.assertAlmostEqual(pl.lumens(0.3), 1500.0)

    def test_start_offset_80_percent_height(self):
        # bounds centre (10, -4, 50), half sizes (20, 20, 50): bottom 0, top 100 -> z 80
        self.assertEqual(pl.start_offset((10.0, -4.0, 50.0), (20.0, 20.0, 50.0)), (10.0, -4.0, 80.0))

    def test_empty_struct(self):
        self.assertTrue(pl.is_empty(0.0)); self.assertTrue(pl.is_empty(-1.0)); self.assertFalse(pl.is_empty(100.0))

    def test_slider_mapping_round_trip(self):
        self.assertEqual(pl.slider_to(0.0, 100.0, 3000.0), 100.0); self.assertEqual(pl.slider_to(1.0, 100.0, 3000.0), 3000.0)
        self.assertAlmostEqual(pl.to_slider(pl.slider_to(0.25, 10.0, 80.0), 10.0, 80.0), 0.25)


A = os.path.join(H, "..", "..", "assets")
PROP = "/Game/Mod/AltUI/BP_AltUIProp"


def prop_assets(): return json.load(open(os.path.join(A, "28c_prop.json")))["assets"]
def prop(): return next(a for a in prop_assets() if a["path"] == PROP)
def pfn(name): return next(f for f in prop()["functions"] if f["name"] == name)["graph"]
def pfns(g): return [n.get("function") for n in g["nodes"]]
def struct_members(path): return [m["name"] for m in next(a for a in prop_assets() if a["path"] == path)["members"]]


class Actor(unittest.TestCase):
    def test_struct(self):
        self.assertEqual(struct_members(pl.S_PROPLIGHT), ["On", "Spot", "Color", "Brightness", "Range", "Cone", "Offset", "HasOffset", "Shadows"])

    def test_light_is_last_member_of_saved_structs(self):
        self.assertEqual(struct_members("/Game/Mod/AltUI/S_PropObj")[-1], "Light")
        self.assertEqual(struct_members("/Game/Mod/AltUI/S_PropPlace")[-1], "Light")

    def test_components_hang_on_the_mesh(self):
        c = {x["name"]: x for x in prop()["components"]}
        self.assertEqual(c["PLight"]["class"], "/Script/Engine.PointLightComponent"); self.assertEqual(c["SLight"]["class"], "/Script/Engine.SpotLightComponent")
        self.assertEqual(c["PLight"]["parent"], "SMesh"); self.assertEqual(c["SLight"]["parent"], "SMesh")

    def test_lights_start_hidden(self):
        c = {x["name"]: x for x in prop()["components"]}
        for n in ("PLight", "SLight"):
            self.assertEqual(c[n]["properties"]["bVisible"], "false", n)   # ImportText, as the other component properties

    def test_light_variable_and_functions(self):
        self.assertIn("Light", {v["name"] for v in prop()["variables"]})
        self.assertTrue({"Light Offset", "Apply Prop Light", "Reset Light", "Take Light"} <= {f["name"] for f in prop()["functions"]})

    def test_apply_sets_everything(self):
        f = set(pfns(pfn("Apply Prop Light")))
        self.assertTrue({"SetVisibility", "SetLightColor", "SetIntensityUnits", "SetIntensity", "SetAttenuationRadius", "SetOuterConeAngle", "SetInnerConeAngle",
                         "K2_SetRelativeLocation", "K2_SetRelativeRotation", "SetCastShadows", "SetCastShadow", "K2_AttachToComponent", "SetMobility"} <= f, f)

    def test_apply_mobility_before_attach(self):
        g = pfn("Apply Prop Light")
        chain = next(ch for ch in g["exec"] if "entry" in ch)
        for k in ("plight", "slight"):
            self.assertLess(chain.index(k + "mo"), chain.index(k + "at"), k)

    def test_shadows_opposite_on_light_and_mesh(self):
        g = pfn("Apply Prop Light"); ids = {n["id"]: n for n in g["nodes"]}
        self.assertIn("Not_PreBool", pfns(g))   # mesh CastShadow = not (On and Shadows)
        self.assertIn("mshadow", ids); self.assertEqual(ids["mshadow"]["function"], "SetCastShadow")

    def test_spot_points_down_without_rotator_literal(self):
        g = pfn("Apply Prop Light"); self.assertIn("MakeRotator", pfns(g))

    def test_take_light_resets_empty(self):
        self.assertIn("Reset Light", [n.get("function") for n in pfn("Take Light")["nodes"]])


from test_fol_tab import mgr_graph


def mfns(name): return [n.get("function") for n in mgr_graph(name)["nodes"]]


class Saving(unittest.TestCase):
    def test_spawn_resets(self):
        self.assertIn("Reset Light", mfns("Obj Spawn"))

    def test_copy_takes_light(self):
        self.assertIn("Take Light", mfns("Obj Sel Copy"))

    def test_save_writes_light(self):
        for f, st in (("Save Obj Scene", "/Game/Mod/AltUI/S_PropObj"), ("Save Obj Place", "/Game/Mod/AltUI/S_PropPlace")):
            mk = [n for n in mgr_graph(f)["nodes"] if n.get("kind") == "make" and n.get("struct") == st]
            self.assertTrue(mk and all("Light" in n["in"] for n in mk), f)

    def test_load_takes_light(self):
        self.assertIn("Take Light", mfns("Load Obj Scene")); self.assertIn("Take Light", mfns("Apply Obj Place"))


def gw_json():
    for f in sorted(os.listdir(A)):
        if f.endswith(".json") and '"/Game/Mod/AltUI/W_AltUI"' in open(os.path.join(A, f)).read(): return f


def panel_fns(): return {f["name"]: f for f in next(a for a in json.load(open(os.path.join(A, gw_json())))["assets"] if a["path"].endswith("/W_AltUI"))["functions"]}


class Widgets(unittest.TestCase):
    def test_offset_fields_follow_the_others(self):
        import gen_widgets as gw
        self.assertEqual(gw.OBJ_FIELDS[7:], ["ObjFLightX", "ObjFLightY", "ObjFLightZ"])

    def test_panel_functions(self):
        f = panel_fns()
        for n in ("Set Obj Light", "Get Obj Light", "Clear Obj Light Links", "Add Obj Light Link", "Clear Obj Light Head", "Add Obj Light Head"): self.assertIn(n, f)
        self.assertEqual([p["name"] for p in f["Get Obj Light"]["outputs"]], ["on", "shadows", "bright", "range", "cone", "bright typed", "bright entry", "range typed", "range entry", "cone typed", "cone entry"])
        self.assertIn("Set Obj Light Texts", f)

    def test_tree_has_rows(self):
        s = open(os.path.join(A, gw_json())).read()
        for wn in ("ObjLightBox", "ObjLightDetail", "OptObjLightOn", "OptObjLightShadows", "SldObjLightBright", "SldObjLightRange", "SldObjLightCone", "ValObjLightBright", "RowObjLightCone", "ObjFLightZ", "ObjLightSwatch"):
            self.assertIn('"%s"' % wn, s, wn)

    def test_sliders_take_the_rest_of_the_row(self):
        # ui-test-253 4 (2026-12-25): a fixed 420 slider pushed the number fields out of the "Selected" block
        def find(o, name):
            if isinstance(o, dict):
                if o.get("name") == name and "class" in o: return o
                o = list(o.values())
            if isinstance(o, list):
                for x in o:
                    r = find(x, name)
                    if r: return r
        tree = json.load(open(os.path.join(A, gw_json())))
        for k in ("ObjLightBright", "ObjLightRange", "ObjLightCone"):
            sb = find(tree, "Sld%sBox" % k)
            self.assertEqual(sb["slot"].get("Size"), "(SizeRule=Fill,Value=1)", k); self.assertNotIn("bOverride_WidthOverride", sb.get("props", {}), k)

    def test_greyed_when_off(self):
        g = panel_fns()["Set Obj Light"]["graph"]
        self.assertIn("SetIsEnabled", [n.get("function") for n in g["nodes"]])


class Manager(unittest.TestCase):
    def test_functions_exist(self):
        for n in ("Obj Set Light", "Obj Light Refresh", "Poll Obj Light", "Obj Light Fold", "Obj Light Point", "Obj Light Spot", "Obj Light Color", "Obj Light Offset Reset"):
            mgr_graph(n)

    def test_one_way_to_the_actor(self):
        self.assertIn("Apply Prop Light", mfns("Obj Put Light")); self.assertEqual(mfns("Obj Set Light").count("Obj Put Light"), 2)
        self.assertNotIn("Apply Prop Light", mfns("Obj Set Light"))
        for n in ("Poll Obj Light", "Obj Light Point", "Obj Light Spot", "Obj Light Offset Reset"): self.assertIn("Obj Set Light", mfns(n), n)

    def test_refresh_from_selected_block(self):
        self.assertIn("Obj Light Refresh", mfns("Obj Sel Refresh")); self.assertIn("Set Obj Light", mfns("Obj Light Refresh"))

    def test_poll_in_tick_on_objects_page(self):
        from test_play_zoom import load, walk
        tick = next(n for n in walk(load("50_manager_ui.json")) if isinstance(n.get("nodes"), list) and any(x.get("function") == "Poll Fly Options" for x in n["nodes"]))
        self.assertTrue(any(x.get("function") == "Poll Obj Light" for x in tick["nodes"]))

    def test_palette_mode(self):
        s = json.dumps(mgr_graph("Apply Preview")); self.assertIn(pl.COLOR_MODE, s)
        s2 = json.dumps(mgr_graph("Commit Color")); self.assertIn(pl.COLOR_MODE, s2)   # no "Save Slot Color" for a light colour

    def test_fields_commit_writes_offset(self):
        self.assertIn("Obj Set Light", mfns("Obj Fields Commit"))

    def test_state_text_names_the_light(self):
        self.assertIn("Obj_StateLight", json.dumps(mgr_graph("Obj Sel Refresh"))); self.assertIn("Obj_StateLight", json.dumps(mgr_graph("Rebuild Obj World")))

    def test_switching_on_an_old_light_fills_defaults(self):
        self.assertIn("LessEqual_FloatFloat", mfns("Poll Obj Light"))

    def test_slider_positions_clamped(self):
        # an old, empty light (Range 0) must not read as a moved slider every frame
        self.assertEqual(mfns("Obj Light Refresh").count("FClamp"), 3)

    def test_ten_fields(self):
        mk = [n for n in mgr_graph("Obj Sel Refresh")["nodes"] if n.get("kind") == "make_array" and n.get("type") == "string"]
        self.assertTrue(any(n.get("count") == 10 for n in mk))
        self.assertEqual(sum(1 for n in mgr_graph("Obj Fields Commit")["nodes"] if n.get("function") == "Conv_StringToFloat"), 10)

    def test_menu_actions(self):
        import gen_manager_ui as gm
        acts = {a: f for a, f, _ in gm.MENU_ACTIONS}
        for a, f in (("ObjLightFold", "Obj Light Fold"), ("ObjLightPoint", "Obj Light Point"), ("ObjLightSpot", "Obj Light Spot"), ("ObjLightColor", "Obj Light Color"), ("ObjLightOffReset", "Obj Light Offset Reset")):
            self.assertEqual(acts.get(a), f, a)


def exec_next(g):
    """node id -> ids its exec pins lead to (from the generated chains)."""
    nx = {}
    for ch in g["exec"]:
        for a, b in zip(ch, ch[1:]): nx.setdefault(a.split(":")[0], set()).add(b)
    return nx


def reach(g, start):
    nx = exec_next(g); seen = set(); todo = [start]
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); todo += list(nx.get(x, ()))
    return seen


class FixRound1(unittest.TestCase):
    """Review fixes 2026-12-25: state text after On / off, typeable numbers, light slider path, range with one decimal."""
    def test_on_change_refreshes_block_and_world(self):
        g = mgr_graph("Obj Set Light"); ids = {n["id"]: n for n in g["nodes"]}
        self.assertEqual(ids["don"]["function"], "NotEqual_BoolBool")
        self.assertEqual(ids["srf"]["function"], "Obj Sel Refresh"); self.assertEqual(ids["rww"]["function"], "Rebuild Obj World")
        self.assertIn("InWorld", json.dumps(g))
        on = reach(g, "p1"); self.assertIn("srf", on); self.assertIn("rww", on)
        # the On compare comes before either put (a pure read after it would see the new light)
        chain = next(ch for ch in g["exec"] if ch[0] == "entry"); self.assertLess(chain.index("bon"), chain.index("p1"))
        off = reach(g, "p2"); self.assertIn("rf", off); self.assertNotIn("srf", off)

    def test_value_fields_are_typeable(self):
        s = open(os.path.join(A, gw_json())).read()
        tree = next(a for a in json.load(open(os.path.join(A, gw_json())))["assets"] if a["path"].endswith("/W_AltUI"))
        found = {}
        def walk(n):
            if n.get("name", "").startswith("ValObjLight"): found[n["name"]] = n.get("class")
            for c in n.get("children") or []: walk(c)
        walk(tree["widget_tree"])
        for k in ("Bright", "Range", "Cone"):
            self.assertTrue("EditableText" in found.get("ValObjLight" + k, ""), (k, found))
            self.assertIn('"UnitObjLight%s"' % k, s)
        g = panel_fns()["Set Obj Light Texts"]["graph"]
        self.assertEqual([n.get("function") for n in g["nodes"]].count("HasKeyboardFocus"), 3)   # typing is not overwritten
        self.assertIn("Set Obj Light Texts", [n.get("function") for n in panel_fns()["Set Obj Light"]["graph"]["nodes"]])

    def test_typed_number_commits_through_obj_set_light(self):
        g = mgr_graph("Poll Obj Light"); f = mfns("Poll Obj Light")
        self.assertEqual(f.count("IsNumeric"), 3); self.assertEqual(f.count("FClamp"), 3)
        s = json.dumps(g)
        for k in ("bright", "range", "cone"): self.assertIn("gv.%s typed" % k, s); self.assertIn("gv.%s entry" % k, s)
        ids = {n["id"]: n for n in g["nodes"]}
        self.assertEqual(ids["tuBright"]["in"]["B"], "0.01"); self.assertEqual(ids["tuRange"]["in"]["B"], "100.0")   # % -> 0..1, m -> cm
        self.assertIn("set", reach(g, "bfu")); self.assertEqual(ids["set"]["function"], "Obj Set Light")

    def test_slider_moves_do_not_rebuild_links(self):
        g = mgr_graph("Poll Obj Light"); ids = {n["id"]: n for n in g["nodes"]}
        self.assertNotIn("set", reach(g, "bmv"))
        path = reach(g, "bmv"); fns = {ids[x].get("function") for x in path if x in ids}
        self.assertIn("Obj Put Light", fns); self.assertIn("Obj Light Texts", fns)
        self.assertNotIn("Obj Light Refresh", fns); self.assertNotIn("Obj Set Light", fns)
        for n in ("Obj Put Light", "Obj Light Texts"):
            self.assertFalse({"Obj Light Refresh", "Clear Obj Light Links", "Add Obj Light Link", "Set Obj Light"} & set(mfns(n)), n)
        self.assertNotIn("Set Obj Light", mfns("Obj Light Texts")); self.assertIn("Set Obj Light Texts", mfns("Obj Light Texts"))
        self.assertEqual(sum(1 for x in path if x in ids and ids[x].get("kind") == "set"), 3)   # Opt* = raw slider positions

    def test_enter_in_light_fields_is_no_fields_commit(self):
        import gen_widgets as gw
        self.assertFalse(set("ValObjLight" + k for k in gw.OBJ_LIGHT_NUMS) & set(gw.OBJ_FIELDS))

    def test_range_one_decimal(self):
        g = mgr_graph("Obj Light Texts")
        ft = [n for n in g["nodes"] if n.get("function") == "Conv_FloatToText"]
        self.assertEqual(len(ft), 1); self.assertEqual((ft[0]["in"]["MinimumFractionalDigits"], ft[0]["in"]["MaximumFractionalDigits"]), ("1", "1"))
        self.assertEqual([n.get("function") for n in g["nodes"]].count("Conv_IntToString"), 2)   # % and deg whole


KEYS = ("Obj_Light", "Obj_LightPoint", "Obj_LightSpot", "Obj_LightColor", "Obj_LightOffsetReset", "Obj_StateLight", "Tip_ObjLightShadows",
        "Lbl_ObjLightOn", "Lbl_ObjLightBright", "Lbl_ObjLightRange", "Lbl_ObjLightCone", "Lbl_ObjLightOffset", "Lbl_ObjLightShadows")


class Texts(unittest.TestCase):
    def test_all_languages(self):
        import gen_widgets   # merges the language files into STRINGS the way the build does
        from strings import STRINGS, LANGS
        for k in KEYS:
            row = STRINGS[k]; self.assertEqual(len(row), len(LANGS), k); self.assertTrue(all(c.strip() for c in row), k)

    def test_shadows_tooltip_wired(self):
        g = panel_fns()["Set Obj Light"]["graph"]
        self.assertIn("SetToolTipText", [n.get("function") for n in g["nodes"]])


if __name__ == "__main__":
    unittest.main()
