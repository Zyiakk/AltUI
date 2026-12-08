"""Vehicles of other mods (internal design notes): the stub mod's AltUI_Vehicles read by Scan Mod Vehicles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import unreal
from edtest_lib import *
import modui as mu, vehicles as vh
M = "/Game/Mod/AltUI"


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Mod Vehicles")
    keys = [str(k) for k in mgr.get_editor_property("ModVehicleKeys")]
    mine = [k for k in keys if k.startswith(mu.TEST_MOD + "|")]
    expect("vehicles by Order, then name", mine, [mu.TEST_MOD + "|" + r for r in mu.TEST_VEHICLE_ORDER])
    ok = {str(k): v for k, v in mgr.get_editor_property("ModVehicleOk").items()}
    expect("valid: loads; broken: no class", [ok.get(mu.TEST_MOD + "|" + r) for r in mu.TEST_VEHICLE_ORDER], mu.TEST_VEHICLE_OK)
    sp = {str(k): v for k, v in mgr.get_editor_property("ModVehicleSpacing").items()}
    expect("spacing in cm, <= 0 -> 15 m", [sp.get(mu.TEST_MOD + "|" + r) for r in mu.TEST_VEHICLE_ORDER], mu.TEST_VEHICLE_SPACING)
    for r, want in zip(mu.TEST_VEHICLE_ORDER, mu.TEST_VEHICLE_OK):
        mgr.call_method("Test Veh Class", (mu.TEST_MOD + "|" + r,))
        expect("Veh Class " + r, mgr.get_editor_property("TmpBool"), want)
    # Veh Choice Key = vehicles.resolve_choice (the cases of tests/unit/test_vehicles.py Choice); valid = the stub's loading rows
    ship, car, gone = [mu.TEST_MOD + "|" + r for r in mu.TEST_VEHICLE_ORDER]
    valid = [k for k, o in zip((ship, car, gone), mu.TEST_VEHICLE_OK) if o]
    for choice, jodi, last, command in [("", ship, "", False), ("", "", ship, False), ("", "", ship, True), ("", "", "", True),
                                        (car, ship, "", False), (gone, ship, "", False), ("-", ship, "", False), ("-", ship, "", True),
                                        ("", gone, "", False), ("-", "", car, True), (car, "", "", False)]:
        mgr.call_method("Test Veh Choice Key", (choice, jodi or "None", last or "None", command))
        want = vh.resolve_choice(choice, jodi, last, valid, command)
        expect("Veh Choice Key %r jodi=%r last=%r command=%s" % (choice, jodi, last, command), str(mgr.get_editor_property("TmpStr")), want or "None")
    # The runtime decisions that need no world (the commandlet cannot spawn actors, edtest_lib.cdo: the stub vehicle is never
    # spawned here; boarding, Summon/Follow/Disembark on an instance and the one-tick-later look stay for the play test).
    # Jodi's mode changes while she hangs on nothing and her vehicle is set: out, her key cleared
    mgr.call_method("Test Veh Mode Out", (ship,))
    expect("mode change, attached to nothing -> Jodi out", str(mgr.get_editor_property("TmpStr")), "None")
    # Veh Flow: no follower vehicle, a formation due, Jodi's vehicle gone -> Jodi out, the formation once, the timer off
    mgr.call_method("Test Veh Flow Lost", (ship,))
    expect("flow: Jodi's vehicle gone -> out", str(mgr.get_editor_property("TmpStr")), "None")
    expect("flow: nothing left -> timer off", mgr.get_editor_property("TmpBool"), False)
    expect("flow: formation due is done once", mgr.get_editor_property("VehFormNeed"), False)
    # Veh Formation: target = Jodi's vehicle, A = the largest spacing of her row and the riders' rows (vehicles.spacing_cm)
    sp_of = dict(zip((ship, car, gone), mu.TEST_VEHICLE_SPACING))
    for jodi, fol in [(ship, car), (car, car), (car, ship), (car, gone)]:
        mgr.call_method("Test Veh Formation", (jodi, fol))
        expect("formation A jodi=%s rider=%s" % (jodi, fol), round(mgr.get_editor_property("VehA"), 1), max(sp_of[jodi], sp_of[fol]))
        expect("formation target = Jodi's vehicle (%s)" % jodi, mgr.get_editor_property("TmpBool"), True)


run(main)
