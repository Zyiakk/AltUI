"""R17 (BPGen dry run 1, 2026-12-11: "function not found KismetMathLibrary::EqualEqual_StrStr"): every engine function the generated
graphs call is declared in that class's UE 4.27 header (or a parent's). Reads the installed engine headers; skipped without them."""
import os, re
import flight_funcs  # noqa: F401  (first)
from flight_funcs import pytest
import test_flight_lint as _lint
gen = _lint.gen

WIN_SRC = "C:\\Program Files\\Epic Games\\UE_4.27\\Engine\\Source\\Runtime"    # the prefix of the paths in his index (a Windows machine)
SRC = os.environ.get("ALTUI_UE_SRC", WIN_SRC)        # the engine's Source/Runtime folder (UE 4.27); the test is skipped without it
DECL = re.compile(rb"\bclass\s+(?:\w+_API\s+)?([UA]\w+)\s*(?:final\s*)?:\s*public\s+([UA]\w+)")
_INDEX = {}


CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flight_engine_index.json")   # his scan of the headers: class -> [(header, parent)]


def index():
    if _INDEX: return _INDEX
    import json
    if os.path.isfile(CACHE):                      # the headers never change: scanned once (~50 s), then read
        pre = WIN_SRC.replace("\\", "/")           # his paths are Windows paths: re-rooted to this machine's engine folder
        _INDEX.update({k: [(os.path.normpath(SRC + p.replace("\\", "/")[len(pre):]) if SRC != WIN_SRC else p, parent) for p, parent in v]
                       for k, v in json.load(open(CACHE)).items()}); return _INDEX
    for root, _, fns in os.walk(SRC):
        for fn in fns:
            if not fn.endswith(".h"): continue
            p = os.path.join(root, fn)
            try: b = open(p, "rb").read()
            except OSError: continue
            for m in DECL.finditer(b):
                _INDEX.setdefault(m.group(1).decode()[1:], []).append((p, m.group(2).decode()[1:]))
    return _INDEX


def declared(cls, fn, depth=0):
    ix = index()
    for p, parent in ix.get(cls, []):
        if re.search(rb"\b" + re.escape(fn.encode()) + rb"\s*\(", open(p, "rb").read()): return True
        if depth < 12 and parent != cls and declared(parent, fn, depth + 1): return True
    return False


def calls():
    for a in gen.build():
        if a.get("type") != "blueprint": continue
        gs = [f["graph"] for f in a.get("functions", [])] + ([a["event_graph"]] if a.get("event_graph") else [])
        for g in gs:
            for n in g["nodes"]:
                if n["kind"] == "call" and str(n.get("class", "")).startswith("/Script/"):
                    yield a["path"], n["id"], n["class"].split(".")[-1], n["function"]


def test_every_engine_call_is_declared_in_its_class():
    if not os.path.isdir(SRC): pytest.skip("UE 4.27 headers not installed (set ALTUI_UE_SRC to the engine's Source/Runtime folder)")     # his skipif
    seen, bad = set(), []
    for bp, nid, cls, fn in calls():
        if (cls, fn) in seen: continue
        seen.add((cls, fn))
        if cls not in index(): bad.append((bp, nid, cls, fn, "class header not found")); continue
        if not declared(cls, fn): bad.append((bp, nid, cls, fn))
    assert not bad, bad


import sys  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
