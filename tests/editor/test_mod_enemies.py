"""Enemies of other mods (internal design notes): the stub mod's AltUI_Enemies read by Scan Mod Enemies."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "gen"))
import unreal
from edtest_lib import *
import modui as mu
M = "/Game/Mod/AltUI"


def main():
    mgr = cdo(M + "/BP_AltUIManager.BP_AltUIManager_C")
    mgr.call_method("Test Mod Enemies")
    keys = [str(k) for k in mgr.get_editor_property("ModEnemyKeys")]
    mine = [k for k in keys if k.startswith(mu.TEST_MOD + "|")]
    expect("mod enemies by Order, then name", mine, [mu.TEST_MOD + "|" + r for r in mu.TEST_ENEMY_ORDER])
    ok = {str(k): v for k, v in mgr.get_editor_property("ModEnemyOk").items()}
    expect("valid: a Zombie_Base; broken: no zombie, no class", [ok.get(mu.TEST_MOD + "|" + r) for r in mu.TEST_ENEMY_ORDER], mu.TEST_ENEMY_OK)
    names = {str(k): str(v) for k, v in mgr.get_editor_property("ModEnemyNames").items()}
    expect("an empty Caption shows the row name", names.get(mu.TEST_MOD + "|T_NoName"), "T_NoName")
    mgr.call_method("Test Mod Enemies")
    expect("a second call scans nothing again", len(mgr.get_editor_property("ModEnemyKeys")), len(keys))
    n = mgr.get_editor_property("TmpI")   # len(RAG_CLASSES), set by Test Mod Enemies
    for r in mu.TEST_ENEMY_ORDER:
        i = n + keys.index(mu.TEST_MOD + "|" + r)
        mgr.call_method("Test Enemy Class", (i,))
        expect("Enemy Class %s (%d)" % (r, i), mgr.get_editor_property("TmpBool"), mu.TEST_ENEMY_OK[mu.TEST_ENEMY_ORDER.index(r)])
        mgr.call_method("Test Rag Kind Name", (i,))
        expect("name of %s" % r, str(mgr.get_editor_property("TmpStr")), names.get(mu.TEST_MOD + "|" + r))
    mgr.call_method("Test Enemy Class", (n + len(keys),))
    expect("an index behind the mod enemies is no class", mgr.get_editor_property("TmpBool"), False)


run(main)
