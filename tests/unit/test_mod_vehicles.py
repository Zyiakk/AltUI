"""Vehicles of other mods for followers: AltUI_Vehicles on S_AltUIModVehicle, BPI_AltUIVehicle (internal design notes)."""
import unittest, os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen")); sys.path.insert(0, H)
from test_options_cats import graph, calls
import modui as mu, vehicles as vh

ASSETS = os.path.join(H, "..", "..", "assets")
def g(name): return graph("50_manager_ui.json", name)
def assets(f): return {a.get("path"): a for a in json.load(open(os.path.join(ASSETS, f)))["assets"]}
def nodes(gr, function): return [n for n in gr["nodes"] if n.get("function") == function]


class Contract(unittest.TestCase):
    def test_struct(self):
        s = assets("30_manager.json")[mu.VEHICLE_STRUCT]
        self.assertEqual([(m["name"], m["type"]) for m in s["members"]],
                         [("Vehicle", "softclass:/Script/Engine.Actor"), ("Caption", "text"), ("Icon", "softobject:/Script/Engine.Texture2D"),
                          ("Order", "int"), ("Spacing", "float")])

    def test_interface_in_the_manifest(self):
        self.assertIn(vh.BPI, assets("30_manager.json"))

    def test_stub_table(self):
        t = assets("30_manager.json")["/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.VEHICLES_TABLE)]
        self.assertEqual(t["row_struct"], mu.VEHICLE_STRUCT); self.assertEqual(set(t["rows"]), set(mu.TEST_VEHICLES))

    def test_file_index_before_weapon_tables(self):
        import gen_manager as gm
        self.assertLess(gm.MOD_FILES.index(mu.VEHICLES_TABLE), gm.MOD_FILES.index(gm.WEAPON_FILES[0]))

    def test_text_id_check(self):
        sys.path.insert(0, os.path.join(H, "..", "..", "scripts")); import mod_ui_check
        self.assertIn(mu.VEHICLES_TABLE, mod_ui_check.TABLES)


class Scan(unittest.TestCase):
    def test_once_per_level(self):
        js = json.dumps(g("Scan Mod Vehicles"))
        for v in ("ModVehiclesScanned", "ModFilesVehicles", "ModVehicleKeys", "ModVehicles", "ModVehicleNames", "ModVehicleIcon",
                  "ModVehicleSpacing", "ModVehicleOk", "/AltUI_Vehicles.AltUI_Vehicles"): self.assertIn(v, js, v)

    def test_order_then_name(self):
        s = g("Scan Mod Vehicles"); self.assertTrue(calls(s, "Mod Vehicle Pos")); self.assertTrue(calls(s, "Sort Key"))
        self.assertTrue(calls(s, "Veh Class"))

    def test_spacing_default(self):
        js = json.dumps(g("Scan Mod Vehicles")); self.assertIn('"%s"' % (vh.SPACING_DEFAULT * 100.0), js)

    def test_class(self):
        c = g("Veh Class"); self.assertEqual(len(nodes(c, "LoadClassAsset_Blocking")), 1)
        self.assertTrue([n for n in c["nodes"] if n.get("kind") == "class_cast" and n.get("class") == "/Script/Engine.Actor"])

    def test_rescan(self):
        self.assertTrue([n for n in g("Mod Rescan")["nodes"] if n.get("var") == "ModVehiclesScanned"])


def event_graph():
    for a in json.load(open(os.path.join(ASSETS, "50_manager_ui.json")))["assets"]:
        if a.get("event_graph") and any(f["name"] == "Veh Class" for f in a.get("functions", [])): return a["event_graph"]
    raise KeyError("event_graph")


class Bind(unittest.TestCase):
    def test_bound_once_per_level_at_fol_level_start(self):
        self.assertIn("Veh Bind", json.dumps(g("Fol Level Start")))   # custom event: started by name (timer)

    def test_fol_level_start_one_chain_through_the_new_nodes(self):
        gr = g("Fol Level Start")
        for ch in [c for c in gr["exec"] if "svb" in c]:
            self.assertLess(ch.index("svb"), ch.index("vbd")); self.assertLess(ch.index("vbd"), ch.index("aia"))
        self.assertTrue(any("svb" in c for c in gr["exec"]))
        self.assertEqual(len([c for c in gr["exec"] if "svb" in c]), 1)
        self.assertEqual(len([c for c in gr["exec"] if "vbd" in c]), 1); self.assertEqual(len([c for c in gr["exec"] if "aia" in c]), 1)
        self.assertEqual([c for c in gr["exec"] if "svb" in c], [c for c in gr["exec"] if "vbd" in c])
        for c in gr["exec"]:
            if "bwt" in c[:1] or c[:1] == ["bwt:else"]: self.assertNotIn("vbd", c)   # the table-wait retry chain

    def test_veh_bind_waits_for_a_valid_jodi(self):
        eg = event_graph(); ids = {n["id"]: n for n in eg["nodes"]}
        v = ids["vb_v"]; self.assertEqual(v["function"], "IsValid"); self.assertEqual(v["in"]["Object"], "@vb_pl.Player")
        ch = {tuple(c) for c in eg["exec"]}
        self.assertIn(("vb_vb", "vb_bind", "vb_s"), ch)           # valid: bind, then flag
        self.assertIn(("vb_vb:else", "vb_t"), ch)                 # invalid: re-arm, flag stays false
        t = ids["vb_t"]; self.assertEqual(t["in"]["FunctionName"], "Veh Bind"); self.assertEqual(t["in"]["Time"], "0.25"); self.assertEqual(t["in"]["bLooping"], "false")

    def test_event_graph_binds_to_jodi(self):
        eg = event_graph()
        b = [n for n in eg["nodes"] if n.get("kind") == "bind_event"]
        self.assertTrue(b); self.assertEqual(b[0]["delegate"], "MovementModeChangedDelegate"); self.assertEqual(b[0]["class"], "/Script/Engine.Character")
        self.assertTrue([n for n in eg["nodes"] if n.get("kind") == "custom_event" and n.get("name") == "Veh Bind"])

    def test_mode_changed_decides_by_attach_parent(self):
        m = g("Veh Mode Changed"); js = json.dumps(m)
        self.assertIn("GetAttachParentActor", js); self.assertTrue(calls(m, "Veh Key Of"))
        self.assertTrue(calls(m, "Veh Jodi In")); self.assertTrue(calls(m, "Veh Jodi Out"))
        self.assertNotIn("MOVE_None", js)

    def test_key_of_skips_follower_vehicles(self):
        k = json.dumps(g("Veh Key Of")); self.assertIn("ClassIsChildOf", k); self.assertIn("VehActors", k)


class Flow(unittest.TestCase):
    def test_board_one_spawns_checks_interface_and_summons(self):
        b = g("Veh Board One"); js = json.dumps(b)
        self.assertTrue([n for n in b["nodes"] if n.get("kind") == "spawn"])
        self.assertIn("DoesImplementInterface", js); self.assertIn(vh.FN_SUMMON, js); self.assertIn(vh.FN_BOARD, js)
        self.assertIn('"%s"' % vh.BOARD_RANGE, js); self.assertIn("FolPoseCtrl", js); self.assertIn("VehOnFoot", js)
        self.assertTrue(calls(b, "Veh Choice Key")); self.assertIn("UnPossess", js)   # fol_hold_ai, no Fol Order
        self.assertEqual([n["in"]["order"] for n in b["nodes"] if n.get("function") == "Fol Order"], ["NpcFollow"])   # only a command on a waiting one

    def test_board_one_spawn_collision_and_rejects(self):
        b = g("Veh Board One"); sp = [n for n in b["nodes"] if n.get("kind") == "spawn"][0]
        self.assertEqual(sp["in"]["CollisionHandlingOverride"], "AdjustIfPossibleButAlwaysSpawn")
        self.assertEqual(len(nodes(b, "K2_DestroyActor")), 2)   # no interface, summon refused
        self.assertIn("ModVehicleOk", json.dumps(b)); self.assertTrue(calls(b, "Veh Flow Ensure")); self.assertTrue(calls(b, "Veh Dismiss"))

    def test_choice_key_mirrors_resolve_choice(self):
        js = json.dumps(g("Veh Choice Key")); self.assertIn('"%s"' % vh.CHOICE_NONE, js)
        for v in ("VehicleChoice", "JodiVehicleKey", "VehLastKey", "ModVehicleOk"): self.assertIn(v, js)

    def test_in_out(self):
        i = g("Veh Jodi In"); self.assertTrue(calls(i, "Veh Board One")); self.assertTrue(calls(i, "Veh Formation")); self.assertIn("VehOnFoot", json.dumps(i))
        self.assertTrue(calls(i, "Veh Flow Ensure")); self.assertTrue(calls(i, "Scan Mod Vehicles"))
        o = json.dumps(g("Veh Jodi Out")); self.assertIn(vh.FN_DISEMBARK, o); self.assertIn("JodiVehicle", o); self.assertIn("JodiVehicleKey", o)

    def test_mode_changed_in_ensures_the_flow(self):
        self.assertTrue(calls(g("Veh Mode Changed"), "Veh Flow Ensure"))

    def test_formation_wedge(self):
        js = json.dumps(g("Veh Formation")); self.assertIn(vh.FN_FOLLOW, js); self.assertIn("ModVehicleSpacing", js); self.assertIn("MakeVector", js)
        self.assertIn("VehN", js); self.assertIn("Followers", js)

    def test_flow(self):
        f = g("Veh Flow"); js = json.dumps(f)
        self.assertIn(vh.FN_STATE, js); self.assertIn('"%s"' % vh.SUMMON_TIMEOUT, js); self.assertIn("K2_ClearTimer", js)
        self.assertTrue(calls(f, "Veh Dismiss")); self.assertTrue(calls(f, "Veh Formation")); self.assertTrue(calls(f, "Veh Jodi Out"))
        self.assertIn("VehFollowing", js); self.assertIn("VehFlowOn", js)
        e = json.dumps(g("Veh Flow Ensure")); self.assertIn("K2_SetTimer", e); self.assertIn('"%s"' % vh.FLOW_TICK, e)

    def test_dismiss(self):
        js = json.dumps(g("Veh Dismiss")); self.assertIn(vh.FN_DISMISS, js); self.assertIn("Possess", js)
        for v in ("VehActors", "VehKeys", "VehSince"): self.assertIn(v, js)

    def test_disembark(self):
        js = json.dumps(g("Veh Disembark")); self.assertIn(vh.FN_DISEMBARK, js); self.assertIn("Array_AddUnique", js); self.assertIn("VehOnFoot", js)


class Hooks(unittest.TestCase):
    def test_wait_and_despawn_dismiss(self):
        self.assertTrue(calls(g("Fol Order"), "Veh Dismiss")); self.assertTrue(calls(g("Fol Despawn"), "Veh Dismiss"))

    def test_record_field_last(self):
        import followers as fol
        s = [a for a in fol.structs() if a.get("path") == fol.S_FOL][0]
        self.assertIn("VehicleChoice", [m["name"] for m in s["members"]][-2:])   # appended (SlotSheer came after it)

    def test_fol_put_keeps_the_field(self):   # FOL_FIELDS: every fol_put (Fol Sync, 10 s) would empty it otherwise
        mk = [n for n in g("Fol Order")["nodes"] if n.get("kind") == "make"][0]
        self.assertIn("VehicleChoice", list(mk["in"])[-2:])

    def test_level_start_stops_the_flow(self):
        js = json.dumps(g("Fol Level Start"))
        for v in ("VehOnFoot", "VehFollowing", "VehFlowOn"): self.assertIn(v, js)


class Ui(unittest.TestCase):
    def test_no_chip_any_more(self):   # owner 2026-12-08: the choice moved into the gear menu
        import followers as fol; self.assertNotIn("Vehicle", [c for c, _ in fol.FOL_COLS])
        self.assertNotIn('"Vehicle"', json.dumps(g("Fol Chip"))); self.assertFalse(calls(g("Fol Chip"), "Veh Submenu"))
        self.assertNotIn("Fol_Vehicle", json.dumps(g("Rebuild Followers")))

    def test_gear_menu_entry(self):
        m = g("Fol Menu"); inits = [n for n in m["nodes"] if n.get("function") == "Init" and n["in"].get("action") == "FolVeh:Sub"]
        self.assertEqual(len(inits), 1); cap = node(m, inits[0]["in"]["caption"][1:].split(".")[0]); self.assertEqual(cap["in"]["key"], "Fol_Vehicle")
        # only for a follower that is active and not fallen: the row's chain hangs on a branch of Mode == Follower AND Active AND NOT Fallen
        ch = [c for c in m["exec"] if inits[0]["id"] in c][0]; br = node(m, ch[ch.index(inits[0]["id"]) - 3])
        self.assertEqual(br["kind"], "branch"); c2 = node(m, br["in"]["Condition"][1:].split(".")[0]); self.assertEqual(c2["function"], "BooleanAND")
        js = json.dumps([n for n in m["nodes"] if n["id"] in ("vif", "vl1", "vnf")])
        for x in ("Mode", "Active", "Fallen", '"%d"' % __import__("followers").MODE_FOLLOWER): self.assertIn(x, js)
        self.assertTrue([c for c in m["exec"] if c[0] == br["id"] + ":else"], "hidden otherwise, the menu goes on")

    def test_gear_entry_opens_submenu_and_keeps_the_menu(self):
        d = g("On Menu Action"); f = [n for n in d["nodes"] if n.get("function") == "EqualEqual_StrStr" and n["in"].get("B") == "FolVeh:Sub"]
        self.assertEqual(len(f), 1); self.assertTrue(calls(d, "Veh Submenu"))
        chain = [c for c in d["exec"] if "fvs_a" in c][0]; self.assertNotIn("cm", chain)   # before Close Menu, as Drw:Sub
        self.assertTrue([c for c in d["exec"] if c[0] == "bfvs:else" and "cm" not in c[:1]])

    def test_menu_rows(self):
        m = g("Veh Submenu"); js = json.dumps(m)
        for x in ("FolVeh:=", "FolVeh:-", "FolVeh:", "ModVehicleKeys", "ModVehicleOk", "ModVehicleNames", "SubMenu", "FolMenuIdx", "Fol_VehLikeJodi", "Fol_VehNone"): self.assertIn(x, js, x)
        self.assertTrue(calls(m, "Scan Mod Vehicles")); self.assertIn('"%s"' % __import__("gen_manager_ui").VEH_MARK, js)   # the choice marked as before
        self.assertNotIn("Menu_Cancel", js)   # a submenu: no cancel row (as Drawer ›)

    def test_menu_action_sets_choice(self):
        self.assertTrue(calls(g("Fol Menu Action"), "Veh Set Choice"))
        s = json.dumps(g("Veh Set Choice")); self.assertIn("VehicleChoice", s); self.assertIn("Save Fol Save", s)

    def test_quick(self):
        import gen_manager_ui as ui
        for q in vh.QUICK: self.assertIn(q, ui.QUICK_FIXED); self.assertIn(q, ui.QUICK_FIXED_TEXT); self.assertIn(q, ui.QUICK_FIXED_ICON)
        q = g("Veh Quick"); self.assertTrue(calls(q, "Veh Board One")); self.assertTrue(calls(q, "Veh Disembark"))

    def test_strings(self):
        from strings import STRINGS, LANGS; import strings_fr
        for k in ("Fol_Vehicle", "Fol_VehLikeJodi", "Fol_VehNone", "Quick_VehCall", "Quick_VehOut", "Quick_VehAllCall",
                  "Quick_VehAllOut", "Veh_Calls", "Veh_AllCall", "Veh_Out", "Veh_AllOut", "Veh_NoVehicle"):
            self.assertEqual(len(STRINGS[k]), len(LANGS), k); self.assertIn(k, strings_fr.FR)
        self.assertTrue(all(v.endswith(" ›") for v in STRINGS["Fol_Vehicle"]) and strings_fr.FR["Fol_Vehicle"].endswith(" ›"))   # a submenu, as "Drawer ›"


def node(gr, nid): return [n for n in gr["nodes"] if n["id"] == nid][0]
def chains_with(gr, nid): return [c for c in gr["exec"] if nid in c or nid + ":else" in c]


class ReviewFixes(unittest.TestCase):
    """Final review 2026-12-01 (.superpowers/sdd/final-fix-brief.md items 1-7)."""

    def test_mode_change_is_looked_at_one_tick_later(self):   # 1: vehicles set MOVE_None before attaching Jodi
        eg = event_graph(); ev = [c for c in eg["exec"] if c[0] == "vb_bind_ev"]
        self.assertEqual(len(ev), 1); ids = {n["id"]: n for n in eg["nodes"]}
        t = ids[ev[0][1]]; self.assertEqual(t["function"], "K2_SetTimer")
        self.assertEqual((t["in"]["FunctionName"], t["in"]["Time"], t["in"]["bLooping"]), ("Veh Mode Changed", "0.01", "false"))
        direct = [n["id"] for n in eg["nodes"] if n.get("kind") == "call_self" and n.get("function") == "Veh Mode Changed"]
        self.assertEqual(direct, ["tvmo_c"])   # only the editor test event calls it directly

    def test_board_one_automatic_only_when_following(self):   # 2
        import followers as fol
        b = g("Veh Board One"); js = json.dumps(b)
        cmp = [n for n in b["nodes"] if n.get("function") == "EqualEqual_NameName" and n["in"].get("B") == fol.ORDER_FOLLOW and n["in"]["A"].endswith(".Order")]
        self.assertEqual(len(cmp), 1); isfo = "@%s.ReturnValue" % cmp[0]["id"]
        gate = [n for n in b["nodes"] if n.get("function") == "BooleanOR" and set(n["in"].values()) == {isfo, "@entry.command"}]
        self.assertEqual(len(gate), 1, "order follow or a command")
        self.assertIn("@%s.ReturnValue" % gate[0]["id"], js)

    def test_board_one_command_on_a_waiting_follower_orders_follow(self):   # 2
        import followers as fol
        b = g("Veh Board One"); fo = [n for n in b["nodes"] if n.get("function") == "Fol Order"]
        self.assertEqual(len(fo), 1); self.assertEqual(fo[0]["in"]["order"], fol.ORDER_FOLLOW); self.assertEqual(fo[0]["in"]["index"], "@entry.index")
        ch = chains_with(b, fo[0]["id"]); self.assertEqual(len(ch), 1)
        br = node(b, ch[0][0]); self.assertEqual(br["kind"], "branch")
        cond = node(b, br["in"]["Condition"][1:].split(".")[0]); self.assertEqual(cond["function"], "BooleanAND")
        self.assertIn("@entry.command", cond["in"].values())
        self.assertLess(ch[0].index(fo[0]["id"]), ch[0].index("bm"))   # ordered before it boards

    def test_quick_counts_only_active_followers(self):   # 2
        q = g("Veh Quick"); cand = node(q, node(q, "bc")["in"]["Condition"][1:].split(".")[0])
        js = json.dumps([n for n in q["nodes"] if n.get("function") == "BooleanAND"]); self.assertIn("@b.Active", js)
        self.assertEqual(cand["function"], "BooleanAND")

    def test_gone_choice_stays_visible(self):   # 4 (was: the chip's tooltip named a broken choice; since 2026-12-08 a marked row)
        m = g("Veh Submenu"); bms = node(m, "bms"); c = node(m, bms["in"]["Condition"][1:].split(".")[0]); self.assertEqual(c["function"], "Not_PreBool")
        self.assertTrue([n for n in m["nodes"] if n.get("function") == "Map_Find" and "ModVehicleNames" in json.dumps(n["in"]) and "@chn." in json.dumps(n["in"])])
        self.assertTrue([e for e in m["exec"] if e[0] == "bms:else"])

    def test_formation_after_removal(self):   # 6
        for f in ("Veh Forget", "Veh Dismiss"):
            sets = [n for n in g(f)["nodes"] if n.get("kind") == "set" and n.get("var") == "VehFormNeed"]
            self.assertEqual([n["in"]["VehFormNeed"] for n in sets], ["true"], f)
        fl = g("Veh Flow"); first = [c for c in fl["exec"] if c[0] == "entry"][0][1]
        self.assertNotEqual(node(fl, first).get("var"), "VehFormNeed")   # not reset before the loop: removals outside the tick count
        fm = calls(fl, "Veh Formation")[0]; after = [c for c in fl["exec"] if fm in c][0]
        nxt = node(fl, after[after.index(fm) + 1]); self.assertEqual((nxt.get("var"), nxt["in"]["VehFormNeed"]), ("VehFormNeed", "false"))
        rel = [c for c in fl["exec"] if "rl" in c][0]
        self.assertTrue([i for i in rel if node(fl, i.split(":")[0]).get("var") == "VehFormNeed"])

    def test_parked_rider_boards_again_while_jodi_rides(self):   # 7
        fl = g("Veh Flow"); bo = [n for n in fl["nodes"] if n.get("function") == "Veh Board One"]
        self.assertEqual(len(bo), 1); self.assertEqual(bo[0]["in"]["command"], "false"); self.assertTrue(calls(fl, "Fol Index"))


class Fight(unittest.TestCase):
    """2026-12-15 (DeadSk8 play test): a riding follower never fought (her AI held), a parked one carrying her board neither (its montage
    makes the game skip the fight). AltUI decides with the game's own search and tells the vehicle (AltUI Vehicle Fight)."""
    def test_interface_has_fight(self):
        bpi = assets("30_manager.json")[vh.BPI]
        f = [f for f in bpi["functions"] if f["name"] == vh.FN_FIGHT]
        self.assertEqual(len(f), 1); self.assertEqual([(p["name"], p["type"]) for p in f[0]["inputs"]], [("Fight", "bool")])
        self.assertFalse(f[0].get("outputs"))   # an event: a vehicle without it (EvilHoney) is left alone

    def test_threat_model(self):
        self.assertTrue(vh.threat(True, False, False, False, 1e9))
        self.assertTrue(vh.threat(False, True, True, False, vh.FIGHT_RANGE))
        self.assertFalse(vh.threat(False, True, True, False, vh.FIGHT_RANGE + 1))   # a stale target far away (from before the ride)
        self.assertFalse(vh.threat(False, True, True, True, 10.0))                 # lying: the game lets go of it too
        self.assertFalse(vh.threat(False, True, False, False, 10.0))
        self.assertFalse(vh.threat(False, False, True, False, 10.0))

    def test_fight_step(self):
        st = (False, 0.0)
        f, l, m = vh.fight_step(*st, 1.0, True); self.assertEqual((f, l, m), (True, 1.0, True))
        f, l, m = vh.fight_step(f, l, 1.5, True); self.assertEqual(m, None)                    # once
        f, l, m = vh.fight_step(f, l, 1.5 + vh.FIGHT_CALM, False); self.assertEqual((f, m), (True, None))
        f, l, m = vh.fight_step(f, l, 1.6 + vh.FIGHT_CALM, False); self.assertEqual((f, m), (False, False))
        self.assertEqual(vh.fight_step(False, 0.0, 99.0, False), (False, 0.0, None))

    def test_graph_uses_the_games_search(self):
        f = g("Veh Fight"); js = json.dumps(f)
        tz = nodes(f, "Trace Zombie Target"); self.assertEqual(len(tz), 1); self.assertEqual(tz[0]["in"]["Distance"], str(vh.FIGHT_RANGE))
        for s in ("Zombie in front of me", "Is Ragdoll ?", '"%s"' % vh.FIGHT_CALM, "VehFightAt", "VehFighting"): self.assertIn(s, js, s)
        msgs = [n for n in f["nodes"] if n.get("kind") == "message" and n.get("function") == vh.FN_FIGHT]
        self.assertEqual(sorted(n["in"]["Fight"] for n in msgs), ["false", "true"])

    def test_target_read_only_when_valid(self):
        f = g("Veh Fight"); self.assertIn(["btv", "st1", "bth"], f["exec"]); self.assertIn(["btv:else", "bth"], f["exec"])

    def test_flow_asks_every_vehicle(self):
        fl = g("Veh Flow"); self.assertEqual(len(calls(fl, "Veh Fight")), 1)
        ch = [c for c in fl["exec"] if "vft" in c][0]; self.assertLess(ch.index("vft"), ch.index("b3"))   # before parked / boarding again

    def test_board_one_waits_for_the_fight(self):
        b = g("Veh Board One"); js = json.dumps(b)
        self.assertIn("VehFighting", js)
        self.assertIn(["bcm", "rof", "rfi", "ck"], b["exec"])   # a command ends the fight for AltUI

    def test_forget_and_level_start_clear(self):
        js = json.dumps(g("Veh Forget")); self.assertIn("VehFighting", js); self.assertIn("VehFightAt", js)

    def test_stub_has_trace(self):
        with open(os.path.join(ASSETS, "10_stubs.json")) as f: self.assertIn('"Trace Zombie Target"', f.read())


class BringRiding(unittest.TestCase):
    """Owner, 2026-12-16: "all followers: come to me" left a follower standing on her skateboard. Fol Here At now lets one on a vehicle that is
    not parked get out first (Veh Disembark) and keeps the place in FolBringAt; Veh Flow teleports her once the vehicle is parked."""
    def _ex(self, gr): return [list(c[i:i + 2]) for c in gr["exec"] for i in range(len(c) - 1)]

    def test_here_at_gets_her_out_first(self):
        gr = g("Fol Here At"); byid = {n["id"]: n for n in gr["nodes"]}; ex = self._ex(gr)
        self.assertEqual(len(nodes(gr, "Veh Disembark")), 1); self.assertEqual(byid["prk"]["in"]["B"], str(vh.ST_PARKED))
        self.assertEqual(byid["aba"]["in"]["TargetMap"], "@gba.FolBringAt")
        for pair in (["entry", "bhv"], ["bhv:else", "bok"], ["bvv:else", "bok"], ["bpk", "bok"], ["bpk:else", "vde"], ["vde", "aba"]): self.assertIn(pair, ex)
        self.assertFalse(any(c[0] == "aba" for c in ex))   # waiting: no teleport now

    def test_flow_teleports_her_when_parked(self):
        gr = g("Veh Flow"); ex = self._ex(gr)
        for pair in (["sf3", "bbr"], ["bbr", "rbr"], ["rbr", "fib"], ["fib", "hab"], ["hab", "bjr"], ["bbr:else", "bjr"]): self.assertIn(pair, ex)
        self.assertEqual(len(nodes(gr, "Fol Here At")), 1)

    def test_forget_drops_a_waiting_bring(self):
        gr = g("Veh Forget"); self.assertTrue(any(n.get("in", {}).get("TargetMap", "").endswith(".FolBringAt") for n in nodes(gr, "Map_Remove")))
