"""unittest adapter for BenenG47's look-at tests (written for pytest): plain test_* functions, optionally under the old
defaults OLD of v0.1/v0.2 (his conftest.py did that for every module but test_v03, test_lint); `approx` and `parametrize` stand in
for pytest.approx and pytest.mark.parametrize (no pytest here)."""
import contextlib
import itertools
import unittest

# The defaults until v0.2. The v0.1 / v0.2 tests were written for these gentler values; since v0.3 the defaults are Ben's.
OLD = {"Cone": 60.0, "ConeMargin": 8.0, "MinDist": 30.0, "MaxDist": 800.0, "HeadShare": 55.0, "SpineShare": 0.0, "HeadYawMax": 60.0,
       "HeadUpMax": 30.0, "HeadDownMax": 35.0, "EyeSideMax": 15.0, "EyeUpMax": 10.0, "EyeDownMax": 14.0, "EyeSpeed": 14.0,
       "NoticeDelay": 0.4, "FadeTime": 0.6, "SaccadeSize": 1.5, "SaccadeMin": 0.8, "SaccadeMax": 2.5, "GlanceMax": 20.0, "GlanceFor": 0.9,
       "GlanceSize": 15.0, "SmileAmount": 30.0, "TiltDeg": 6.0, "TiltAfter": 3.0, "ShyDown": 15.0, "HeadFromPanel": 1.0,
       "HeadFromFreeCam": 1.0, "HeadFromPhoto": 1.0, "HeadFromRagCam": 1.0, "HeadFromCloseup": 1.0}


@contextlib.contextmanager
def old_defaults(*dicts):
    saved = [dict(d) for d in dicts]
    for d in dicts:
        d.update({k: v for k, v in OLD.items() if k in d})
    try:
        yield
    finally:
        for d, s in zip(dicts, saved):
            d.clear()
            d.update(s)


@contextlib.contextmanager
def old_run_values(values):
    """His conftest's Run wrapper: every lookat_bp_eval.Run starts with `values` (OLD) under the test's own values."""
    import lookat_bp_eval
    init = lookat_bp_eval.Run.__init__
    lookat_bp_eval.Run.__init__ = lambda self, bp, world, vals=None: init(self, bp, world, dict(values, **(vals or {})))
    try:
        yield
    finally:
        lookat_bp_eval.Run.__init__ = init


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


def load_functions(module, dicts=None, run_values=None, plain=()):
    """Returns a load_tests hook: every test_* function of `module` becomes a FunctionTestCase (one per parametrize case); with
    `dicts` (a function returning the DEFAULTS-like dicts) each runs under OLD, with `run_values` (a dict) every lookat_bp_eval.Run
    starts with it under the test's values. Tests named in `plain` run with neither (his test_v03 ones)."""
    def load_tests(loader, tests, pattern):
        suite = unittest.TestSuite()
        for name in sorted(n for n in dir(module) if n.startswith("test_") and callable(getattr(module, n))):
            f = getattr(module, name)
            old = name not in plain
            for kw, tag in _cases(f):
                def run(f=f, kw=kw, old=old):
                    with old_defaults(*dicts()) if dicts and old else contextlib.nullcontext():
                        with old_run_values(run_values) if run_values and old else contextlib.nullcontext():
                            f(**kw)
                suite.addTest(unittest.FunctionTestCase(run, description=module.__name__ + "." + name + tag))
        return suite
    return load_tests
