# assets/gen/vehicles.py
"""Vehicles of other mods for followers (internal design notes): a mod lists its vehicles in
/Game/Mod/<Pak>/AltUI_Vehicles (row struct S_AltUIModVehicle, modui.py); the vehicle class implements BPI_AltUIVehicle. A follower
gets an own instance when Jodi gets into a vehicle (or on a quick-menu command), boards it and follows her; the vehicle flies or
drives itself, AltUI only calls the interface. The graphs (gen_manager_ui.py, "Vehicles") compute what this module computes."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *

BPI = M + "/BPI_AltUIVehicle"
FN_SUMMON, FN_FOLLOW, FN_DISEMBARK = "AltUI Vehicle Summon", "AltUI Vehicle Follow", "AltUI Vehicle Disembark"
FN_BOARD, FN_DISMISS, FN_STATE = "AltUI Vehicle Board", "AltUI Vehicle Dismiss", "AltUI Vehicle State"
FN_FIGHT = "AltUI Vehicle Fight"   # 2026-12-15 (DeadSk8 play test): the follower would fight now (true) / no more (false); optional for a vehicle
ST_ARRIVING, ST_FOLLOWING, ST_LANDING, ST_PARKED, ST_GONE = 0, 1, 2, 3, 4
SPACING_DEFAULT = 15.0     # m, also for Spacing <= 0
BOARD_RANGE = 20000.0      # cm: a parked vehicle this near is boarded again instead of a new one
SUMMON_TIMEOUT = 30.0      # s: still arriving after this long -> dismissed, the follower walks
FLOW_TICK = 0.5            # s: Veh Flow, only while vehicles exist or Jodi sits in one
FIGHT_RANGE = 1200.0      # cm: the game's own reach for a follower's enemy search (Npc_Controller.Search Zombie -> Trace Zombie Target)
FIGHT_CALM = 3.0          # s without a threat before a fight counts as over (AltUI Vehicle Fight(false), boarding again)
CHOICE_LIKE_JODI, CHOICE_NONE = "", "-"   # S_Follower.VehicleChoice; else "<pak>|<row>"
QUICK = ["vehcall", "vehout", "vehallcall", "vehallout"]   # quick menu ids (gen_manager_ui QUICK_FIXED)


def spacing_cm(values):
    """Formation distance: the largest Spacing (m) of the vehicles involved, <= 0 counts as the default; in cm."""
    return max([v if v > 0 else SPACING_DEFAULT for v in values] or [SPACING_DEFAULT]) * 100.0


def wedge_offset(i, a):
    """Place i (0..) in the target's frame (x ahead, y right, z up; cm): a wedge behind it, right and left in turn."""
    k = i // 2 + 1; side = 1.0 if i % 2 == 0 else -1.0
    return (-k * a, side * k * a, 0.0)


def resolve_choice(choice, jodi_key, last_key, valid_keys, command):
    """Which vehicle row a follower takes, or None. choice: VehicleChoice; jodi_key: Jodi's vehicle now ("" on foot); last_key:
    the one she last used in this level; command: a quick-menu command (also for "None", and on foot her last one)."""
    if choice == CHOICE_NONE and not command: return None
    if choice not in (CHOICE_LIKE_JODI, CHOICE_NONE) and choice in valid_keys: return choice
    key = jodi_key or (last_key if command else "")
    return key if key in valid_keys else None


def threat(trace_hit, target_valid, target_alive, target_lying, target_dist):
    """Would the follower fight (Veh Fight)? The game's search finds an enemy in sight within FIGHT_RANGE (Trace Zombie Target), or her
    target (Zombie in front of me) still stands, alive, within FIGHT_RANGE."""
    return bool(trace_hit or (target_valid and target_alive and not target_lying and target_dist <= FIGHT_RANGE))


def fight_step(fighting, last, now, threat_now):
    """One Veh Flow tick of a follower with a vehicle: (fighting, last threat time, message) with message True / False for AltUI
    Vehicle Fight or None. A threat starts a fight (once) and keeps it; FIGHT_CALM s without one ends it."""
    if threat_now: return True, now, (None if fighting else True)
    if fighting and now - last > FIGHT_CALM: return False, last, False
    return fighting, last, None


def interface_asset():
    """BPI_AltUIVehicle: the vehicle class implements it; AltUI calls it on instances it spawned."""
    return blueprint(BPI, blueprint_type="interface", functions=[
        fn(FN_SUMMON, [param("Pilot", "object:/Script/Engine.Character")], [param("Accepted", "bool")]),
        fn(FN_FOLLOW, [param("Target", "object:/Script/Engine.Actor"), param("Offset", "struct:/Script/CoreUObject.Vector")]),
        fn(FN_DISEMBARK), fn(FN_BOARD), fn(FN_DISMISS), fn(FN_FIGHT, [param("Fight", "bool")]),
        fn(FN_STATE, outputs=[param("State", "int")])])
