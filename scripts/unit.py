#!/usr/bin/env python3
"""The unit tests in parallel (2026-12-15): ./scripts/unit.py [-j N] [pattern ...]

1. Every generator runs once (assets/gen/gen_*.py, as build.sh does), so assets/*.json is what the code makes now.
2. Every test file runs in a process of its own, as `python3 -m unittest discover -s tests/unit -p <file>` did, with
   ALTUI_GEN_NOWRITE=1: a test importing a generator writes nothing (bpdsl.write), so no process reads a half-written file of
   another - the reason the suite had to run one file after the other (102 false errors on 2026-12-15).
3. The slow files are split into shards (SHARDS): shard i of k runs every k-th test of the file, in discovery order.

Longest first, N at a time (default: the CPU count, at most 10). Logs in build/unit/<file>[.<i>].log; the summary names every failing
job with its first failures. Exit code 1 when anything failed. Patterns (fnmatch on the file name, e.g. 'test_cposes*') limit the run;
--no-gen skips step 1."""
import argparse, fnmatch, glob, json, os, subprocess, sys, time, unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TESTS = os.path.join(ROOT, "tests", "unit")
LOGS = os.path.join(ROOT, "build", "unit")
# file -> shards; the weights (serial seconds, 2026-12-15) order the queue so the long jobs start first
SHARDS = {"test_flight_gen.py": 12, "test_bodypak_face.py": 4, "test_flight_model.py": 4, "test_bodypak.py": 3, "test_bodyskins.py": 3,
          "test_cposes.py": 3}
WEIGHT = {"test_flight_gen.py": 1800, "test_bodypak_face.py": 600, "test_flight_model.py": 190, "test_bodypak.py": 130,
          "test_bodyskins.py": 125, "test_cposes.py": 80, "test_face_shape_ui.py": 26}


def worker(fname, i, k):
    """One job: the file's tests (shard i of k), the result as one JSON line on stdout; the test output to stderr (the log)."""
    sys.path[:] = [ROOT] + [x for x in sys.path if os.path.abspath(x or ".") != os.path.dirname(os.path.abspath(__file__))]   # as `python3 -m unittest` from ROOT
    loader = unittest.TestLoader(); suite = loader.discover(TESTS, pattern=fname)
    flat = []
    def walk(s):
        for t in s:
            if isinstance(t, unittest.TestSuite): walk(t)
            else: flat.append(t)
    walk(suite)
    mine = unittest.TestSuite(flat[i::k])
    t0 = time.time(); r = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(mine)
    bad = [(t.id(), tb) for t, tb in r.failures + r.errors] + [(t.id(), "unexpected success") for t in r.unexpectedSuccesses]
    print(json.dumps({"ran": r.testsRun, "bad": bad, "skipped": len(r.skipped), "secs": round(time.time() - t0, 1)}))


def generate():
    t0 = time.time(); env = dict(os.environ); env.pop("ALTUI_GEN_NOWRITE", None)
    for g in sorted(glob.glob(os.path.join(ROOT, "assets", "gen", "gen_*.py"))):
        r = subprocess.run([sys.executable, g], cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode: sys.exit("GEN FAILED %s\n%s" % (os.path.basename(g), r.stderr[-3000:]))
    print("gen: %.0f s" % (time.time() - t0), flush=True)


def run_job(job):
    fname, i, k = job; tag = fname + ("" if k == 1 else ".%d" % i)
    env = dict(os.environ, ALTUI_GEN_NOWRITE="1"); t0 = time.time()
    with open(os.path.join(LOGS, tag + ".log"), "w") as log:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--worker", fname, str(i), str(k)], cwd=ROOT, env=env,
                           stdout=subprocess.PIPE, stderr=log, text=True)
    try: res = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): res = {"ran": 0, "bad": [(tag, "worker died, exit %d - see build/unit/%s.log" % (p.returncode, tag))], "skipped": 0}
    res["tag"] = tag; res["wall"] = time.time() - t0; return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-j", type=int, default=min(os.cpu_count() or 4, 10)); ap.add_argument("--no-gen", action="store_true")
    ap.add_argument("--worker", nargs=3); ap.add_argument("patterns", nargs="*")
    a = ap.parse_args()
    if a.worker: return worker(a.worker[0], int(a.worker[1]), int(a.worker[2]))
    t0 = time.time()
    if not a.no_gen: generate()
    files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(TESTS, "test_*.py")))
    if a.patterns: files = [f for f in files if any(fnmatch.fnmatch(f, p) for p in a.patterns)]
    jobs = [(f, i, SHARDS.get(f, 1)) for f in files for i in range(SHARDS.get(f, 1))]
    jobs.sort(key=lambda j: -WEIGHT.get(j[0], 5) / j[2])
    os.makedirs(LOGS, exist_ok=True)
    for old in glob.glob(os.path.join(LOGS, "*.log")): os.remove(old)
    done = []
    with ThreadPoolExecutor(a.j) as ex:
        for res in ex.map(run_job, jobs): done.append(res)
    bad = [r for r in done if r["bad"]]; ran = sum(r["ran"] for r in done)
    slow = sorted(done, key=lambda r: -r["wall"])[:5]
    print("slowest jobs: " + ", ".join("%s %.0f s" % (r["tag"], r["wall"]) for r in slow))
    for r in bad:
        print("FAILED %s (%d of %d):" % (r["tag"], len(r["bad"]), r["ran"]))
        for tid, tb in r["bad"][:5]: print("  %s\n    %s" % (tid, tb.strip().splitlines()[-1] if tb.strip() else ""))
    print("%s: %d files, %d jobs, %d tests, %.0f s" % ("FAILED" if bad else "OK", len(files), len(jobs), ran, time.time() - t0))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
