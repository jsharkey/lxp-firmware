"""One queue for all tests of the linked emulators: a pool of processes, the slowest first, whichever file they are in.

    SUITE = "title for the report", "image it is about"

    @scenario()                             # from L.on_grid
    @scenario(L.off_grid)
    @scenario(P.on_grid, cls=P.Cable)       # cls: what it returns
    @scenario(Bench(batteries=1))           # tools/bench.py. For tests that run on many benches: bench_runner.py
    def test_something(k): ...              # may return something worth printing

    if __name__ == "__main__":
        scenarios.main(__name__)

Each scenario gets its own forked copy of a booted link (tools/dsp_link.py: prebooted), so none can disturb another. Tests without @scenario
run in a process of their own too. main() with several modules, as run_linked.py does, keeps every core busy until the last one.
Each result is on stderr as soon as it is there, the full report at the end on stdout. A test that takes longer than TEST_LIMIT seconds (900) is
stopped and has failed.
JOBS=n sets the number of processes. Words on the command line select tests: those with any of them in "file.test". build/test_times.json
remembers how long each took, which only decides the order.
"""
import ctypes
import dataclasses
import json
import os
import pickle
import select
import signal
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import bms_sim                                                                          # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import pv_sim                                                                           # noqa: E402
from arm_sim_runner import Skip, run_tests                                              # noqa: E402

TIMES = os.path.join(HERE, "..", "build", "test_times.json")


@dataclasses.dataclass(frozen=True)
class Boot:
    """A function that boots a link, with the interface of bench.Bench."""
    make: object
    cls: type
    batteries = 0

    def on_grid(self):
        return L.prebooted(self.make, self.cls)

    @property
    def reference(self):
        return getattr(self.cls, "IMAGES", L.Link.IMAGES)

    def __str__(self):
        return self.make.__name__


def scenario(boot=L.on_grid, cls=L.Link):
    def wrap(f):
        f.boot = boot if hasattr(boot, "on_grid") else Boot(boot, cls)
        return f
    return wrap


def disabled(why):
    """Goes above @scenario: the test is listed as skipped, with this reason."""
    def wrap(f):
        f.skip = "disabled: " + why
        return f
    return wrap


def missing(boot):
    """Why this can't be booted here, or None."""
    files = {**dict(zip(("gridboss",) if len(boot.reference) == 1 else ("arm", "dsp", "gridboss"), boot.reference)), **getattr(boot, "images", {})}
    pv = files.pop("pv", "stand-in")
    return L.available(*files.values()) or (pv_sim.available(pv) if pv != "stand-in" else None) or (bms_sim.available() if boot.batteries else None)


def _child(f):
    """Run f() in a forked process. Returns (pid, pipe with the pickled (seconds, kind, result or message))."""
    r, w = os.pipe()
    sys.stdout.flush()
    parent, pid = os.getpid(), os.fork()
    if pid:
        os.close(w)
        return pid, r
    os.close(r)
    if sys.platform == "linux":                # don't outlive a runner that is stopped
        ctypes.CDLL(None).prctl(1, signal.SIGKILL)
        if os.getppid() != parent:
            os._exit(1)
    t = time.time()
    os.environ["JOBS"] = "1"                    # for L.forked() inside a test
    try:
        got = "pass", f()
    except (Skip, L.UnknownImage) as e:
        got = "skip", str(e)
    except AssertionError as e:
        got = "fail", str(e) or traceback.format_exc()
    except BaseException as e:                                                          # noqa: BLE001 -- reported
        got = "error", "%s: %s\n%s" % (type(e).__name__, e, traceback.format_exc())
    try:
        data = pickle.dumps((time.time() - t, *got))
    except Exception as e:                                                              # noqa: BLE001
        data = pickle.dumps((time.time() - t, "error", "its result can't be passed on: %s" % e))
    with os.fdopen(w, "wb") as h:
        h.write(data)
    os._exit(0)


def _run(tests):
    """tests: {key: function}. Returns {key: (seconds, kind, result or message)}."""
    try:
        with open(TIMES) as h:
            times = json.load(h)
    except (OSError, ValueError):
        times = {}
    jobs = int(os.environ.get("JOBS") or os.cpu_count() or 1)
    todo = sorted(tests, key=lambda k: -times.get(k, 1e9))
    boot = {k: getattr(f, "boot", None) for k, f in tests.items()}
    unmade, ready = list(dict.fromkeys(b for k in todo if (b := boot[k]))), {None}
    links, running, out, failed = {}, {}, {}, {}
    limit, total = float(os.environ.get("TEST_LIMIT") or 900), len(todo)

    def done(key, took, kind, got):
        out[key] = took, kind, got
        why = "" if kind == "pass" else ": " + str(got).strip().split("\n")[0][:200]
        print("  [%d/%d] %s %s, %.1f s%s" % (len(out), total, kind.upper(), key, took, why), file=sys.stderr, flush=True)

    while todo or running:
        while len(running) < jobs:
            if unmade:                          # first, each made or found in build/ by a process of its own
                b = unmade.pop(0)
                pid, r = _child(lambda: b.on_grid() and None)
                running[r] = pid, b, time.time()
                continue
            key = next((k for k in todo if boot[k] in ready), None)
            if key is None:
                break
            todo.remove(key)
            f, b = tests[key], boot[key]
            if b in failed:
                done(key, 0, "error", "%s: %s" % (b, failed[b]))
                continue
            if b and b not in links:
                links[b] = b.on_grid()
            pid, r = _child((lambda: f(links[b])) if b else f)
            running[r] = pid, key, time.time()
            if b not in map(boot.get, todo):
                links.pop(b, None)
        for pid, _, began in running.values():
            if time.time() - began > limit:
                os.kill(pid, signal.SIGKILL)    # its pipe closes
        for r in select.select(list(running), [], [], 5)[0] if running else ():
            pid, key, began = running.pop(r)
            with os.fdopen(r, "rb") as h:
                data = h.read()
            os.waitpid(pid, 0)
            took, kind, got = pickle.loads(data) if data else (
                time.time() - began, "error", "stopped after %.0f s (TEST_LIMIT)" % limit if time.time() - began > limit else "the process died")
            if key in tests:
                done(key, took, kind, got)
                times[key] = round(took, 2)
            else:
                ready.add(key)
                if kind != "pass":
                    failed[key] = got
    os.makedirs(os.path.dirname(TIMES), exist_ok=True)
    with open(TIMES + ".%d" % os.getpid(), "w") as h:
        json.dump(times, h, indent=0, sort_keys=True)
    os.replace(h.name, TIMES)
    return out


def main(*modules):
    """Run the tests of these modules (by name, already imported), report them file by file, and exit."""
    start, words, tests, suites = time.time(), sys.argv[1:], {}, []
    for m in modules:
        space = vars(sys.modules[m])
        file = os.path.splitext(os.path.basename(space["__file__"]))[0].replace("test_", "", 1).replace("_factory_only", "")
        found = {n: ("%s.%s" % (file, n), f) for n, f in sorted(space.items()) if n.startswith("test_") and callable(f)}
        found = {n: (k, f) for n, (k, f) in found.items() if not words or any(w in k for w in words)}
        if found:
            suites.append((space["SUITE"], {n: k for n, (k, _) in found.items()}))
            tests.update(found.values())
    if not tests:
        sys.exit("no test has %s in its name" % " or ".join(words))
    skip = {k: why for k, f in tests.items() if (why := getattr(f, "skip", None) or hasattr(f, "boot") and missing(f.boot))}
    out, rc = _run({k: f for k, f in tests.items() if k not in skip}), 0

    def report(name, key):
        def test():
            if key in skip:
                raise Skip(skip[key])
            _, kind, got = out[key]
            if kind == "skip":
                raise Skip(got)
            assert kind == "pass", got
        test.__name__ = name
        return test
    for suite, names in suites:
        rc |= run_tests(*suite, {n: report(n, k) for n, k in names.items()})
    slow = sorted(out.items(), key=lambda x: -x[1][0])
    for k, (took, kind, got) in slow if len(modules) == 1 or words else slow[:10]:
        print("  %5.1f s  %s %s" % (took, k, got if kind == "pass" and got is not None else ""))
    print("  %d run, %.0f s of work in %.0f s" % (len(out), sum(x[0] for x in out.values()), time.time() - start))
    sys.exit(rc)
