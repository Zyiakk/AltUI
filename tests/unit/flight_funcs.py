"""unittest adapter for BenenG47's Jodi's Flight tests (written for pytest). His conftest.py ran the suite with v0.03's defaults
(flight_model.R3) and kept Ben's values in BEN4 / V04; JF_DEFAULTS=ben runs everything with Ben's. `pytest` (approx, mark.parametrize,
skip) stands in for the pytest module, `approx` / `parametrize` / `raises` also by name; fixtures tmp_path and monkeypatch are provided."""
import contextlib
import inspect
import itertools
import os
import shutil
import sys
import tempfile
import types
import unittest

H = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(H, "..", "..", "assets", "gen")
for _p in (GEN, H):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import flight_model as _M  # noqa: E402
if not hasattr(_M, "BEN4"):
    # Round 4: DEFAULTS are Ben's own values; the tests of rounds 1-3 were written for v0.03's defaults (flight_model.R3), round 4's
    # tests take Ben's values explicitly (M.BEN4).
    _M.BEN4 = dict(_M.DEFAULTS)
    # round 5: round 4's tests keep the values they were written for (v0.04's defaults; the new lean off)
    _M.V04 = dict(_M.DEFAULTS, **{'HipFull': 15.0, 'HipBankFull': 30.0, 'TorsoTurn': 0.0, 'LegApart': 10.0, 'FoldHip': -0.25, 'LandDepth': 25.0, 'LandArms': 45.0, 'Flutter': 0.0, 'FastArmOut': 4.0, 'FastLegUp': 0.3, 'FastArmFwd': 1.0, 'BackSwing': 1.0, 'SideSwing': 1.0, 'FwdLegUp': 1.0, 'BrakeSwing': 0.4, 'CamLevel': 0.0,
      'HipBrake': 10.0, 'DiveAim': 0.6, 'SeatLegs': 26.0, 'RiseChest': 20.0, 'TapTime': 0.3, 'QuietLand': 150.0, 'FastHold': 0.0, 'FastArmBack': 38.0})
    if os.environ.get("JF_DEFAULTS") != "ben":
        _M.DEFAULTS.clear()
        _M.DEFAULTS.update(_M.R3)

import flight_sim as _SF  # noqa: E402
BEN = dict(_SF.BEN)


class approx:
    """pytest.approx for numbers and sequences of numbers: default rel 1e-6 (abs 1e-12); abs alone = absolute only."""
    def __init__(self, expected, rel=None, abs=None):
        self.e, self.rel, self.abs = expected, rel, abs

    def _tol(self, e):
        if self.rel is None and self.abs is None: return max(1e-6 * abs(e), 1e-12)
        return max(self.rel * abs(e) if self.rel is not None else 0.0, self.abs if self.abs is not None else 0.0)

    def _one(self, x, e):
        return x is not None and abs(float(x) - float(e)) <= self._tol(float(e))

    def __eq__(self, other):
        if isinstance(self.e, dict):
            return set(other) == set(self.e) and all(self._one(other[k], v) for k, v in self.e.items())
        if isinstance(self.e, (list, tuple)):
            o = list(other)
            return len(o) == len(self.e) and all(self._one(x, e) for x, e in zip(o, self.e))
        return self._one(other, self.e)

    def __ne__(self, other): return not self.__eq__(other)
    def __repr__(self): return "approx(%r, rel=%r, abs=%r)" % (self.e, self.rel, self.abs)


def parametrize(names, values):
    """pytest.mark.parametrize: stacked ones give every combination."""
    keys = [n.strip() for n in names.split(",")]

    def deco(f):
        f._params = [(keys, [v if len(keys) > 1 else (v,) for v in values])] + list(getattr(f, "_params", []))
        return f
    return deco


@contextlib.contextmanager
def raises(exc):
    try:
        yield
    except exc:
        return
    raise AssertionError("DID NOT RAISE %r" % (exc,))


def skip(msg=""):
    raise unittest.SkipTest(msg)


pytest = types.SimpleNamespace(approx=approx, skip=skip, raises=raises, mark=types.SimpleNamespace(parametrize=parametrize))


class _Monkeypatch:
    def __init__(self): self._undo = []

    def setattr(self, obj, name, value):
        self._undo.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)

    def undo(self):
        for obj, name, old in reversed(self._undo):
            setattr(obj, name, old)
        self._undo = []


def _cases(f):
    ps = getattr(f, "_params", [])
    if not ps:
        return [({}, "")]
    out = []
    for combo in itertools.product(*[vals for _, vals in ps]):
        kw = {}
        for (keys, _), vals in zip(ps, combo):
            kw.update(zip(keys, vals))
        out.append((kw, "[%s]" % "-".join(str(v) for v in kw.values())))
    return out


def _run(f, kw):
    fixtures = [n for n in inspect.signature(f).parameters if n not in kw]
    tmp = mp = None
    try:
        if "tmp_path" in fixtures:
            tmp = tempfile.mkdtemp(prefix="jf_"); kw = dict(kw, tmp_path=tmp)
        if "monkeypatch" in fixtures:
            mp = _Monkeypatch(); kw = dict(kw, monkeypatch=mp)
        f(**kw)
    finally:
        if mp: mp.undo()
        if tmp: shutil.rmtree(tmp, ignore_errors=True)


def load_functions(module, enabled=True):
    """Returns a load_tests hook: every test_* function of `module` becomes a FunctionTestCase (one per parametrize case)."""
    def load_tests(loader, tests, pattern):
        suite = unittest.TestSuite()
        if not enabled:
            return suite
        for name in sorted(n for n in dir(module) if n.startswith("test_") and callable(getattr(module, n))):
            f = getattr(module, name)
            if getattr(f, "__module__", module.__name__) != module.__name__:
                continue           # imported from another test module: runs there
            for kw, tag in _cases(f):
                suite.addTest(unittest.FunctionTestCase(lambda f=f, kw=kw: _run(f, kw), description=module.__name__ + "." + name + tag))
        return suite
    return load_tests
