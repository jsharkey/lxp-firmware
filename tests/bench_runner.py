"""Scenarios on simulated benches (tools/bench.py): each runs in its own process, on its own copy of a booted bench.

    suite = Suite(globals(), bench.chosen())

    @suite.scenario(batteries=1)                # skips on a bench with fewer; also inverters=2, or lead_acid=True for that
                                                # alone. benches=[...] runs it on those and no others
    def test_something(k): ...                  # k: what Bench.on_grid() returns

    sys.exit(suite.main("title"))

Every bench gets its own line, "test_something [parallel]". A scenario may return something worth printing.
"""
import os
import time

from arm_sim_runner import Skip, run_tests
import bms_sim
import dsp_link


class Suite:
    def __init__(self, namespace, benches):
        self.namespace, self.benches, self.todo, self.results = namespace, list(dict.fromkeys(benches)), {}, {}

    def scenario(self, inverters=1, batteries=0, lead_acid=False, benches=None):
        def add(f):
            for b in benches or self.benches:
                why = ("needs INVERTERS=%d or more" % inverters if b.inverters < inverters else
                       "needs BATTERIES=%d or more" % batteries if b.batteries < batteries else
                       "needs a lead-acid battery" if lead_acid and b.batteries else None)
                self._test(f, b, why)                                                   # it returns nothing: only the tests per bench are left
        return add

    def _test(self, f, b, why):
        name = "%s [%s]" % (f.__name__, b)

        def test():
            if why:
                raise Skip(why)
            why_not = dsp_link.available() or b.batteries and bms_sim.available()
            if why_not:
                raise Skip(why_not)
            if not self.results:
                self._run()
            _, _, err = self.results[name]
            assert err is None, err
        test.__name__ = name
        self.namespace[name] = test
        if not why:
            self.todo[name] = f, b

    def _run(self):
        t = time.time()
        benches = {b for _, b in self.todo.values() if not (b.batteries and bms_sim.available())}
        for b, (_, _, err) in dsp_link.forked(None, {b: lambda _, b=b: b.on_grid() and None for b in benches}).items():
            if err:
                raise RuntimeError("%s: %s" % (b, err))
        booted = {b: b.on_grid() for b in benches}
        print("  booted or loaded in %.0f s" % (time.time() - t))
        slow_first = sorted(self.todo.items(), key=lambda x: -x[1][1].inverters)
        self.results = dsp_link.forked(None, {n: lambda _, f=f, b=b: f(booted[b]) for n, (f, b) in slow_first if b in booted})

    def main(self, title):
        rc = run_tests(title, os.path.basename(dsp_link.ARM_IMAGE), self.namespace)
        for n, (s, got, _) in sorted(self.results.items(), key=lambda x: -x[1][0]):
            print("  %5.1f s  %s %s" % (s, n, "" if got is None else got))
        return rc
