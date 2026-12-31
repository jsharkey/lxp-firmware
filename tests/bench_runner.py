"""Scenarios on simulated benches (tools/bench.py): each runs in its own process, on its own copy of a booted bench.

    suite = Suite(globals(), bench.chosen(), "title")

    @suite.scenario(batteries=1)                # skips on a bench with fewer; also inverters=2, or lead_acid=True for that
                                                # alone. benches=[...] runs it on those and no others
    def test_something(k): ...                  # k: what Bench.on_grid() returns

    if __name__ == "__main__":
        suite.main()

Every bench gets its own line, "test_something [parallel]". A scenario may return something worth printing. scenarios.py runs them.

A bug that one firmware version brought and a later one repaired (tests/test_regressions_factory_only.py):

    @suite.regression(good=[OLD, REPAIRED], bad=[BROKEN])
    def test_something(k):
        assert ...                              # the set-up, and controls that hold with the bug too
        expect(right, "what went wrong")        # what the bug breaks

On a good bench everything must hold. On a bad one expect() must fail, and nothing before it: a broken set-up doesn't count as the bug.
With ARM= or DSP= set, it runs on that firmware instead, as a good one, if it is for that model (BENCH=18kpv).
"""
import os

import bench
import scenarios


class Regressed(AssertionError):
    """The bug that a regression test is about."""


def expect(right, what):
    if not right:
        raise Regressed(what)


def _caught(f):
    def test(k):
        try:
            f(k)
        except Regressed as e:
            return "caught: %s" % e
        raise AssertionError("this firmware has the bug, but the test didn't see it")
    return test


class Suite:
    def __init__(self, namespace, benches, title, image=None):
        self.namespace, self.benches = namespace, list(dict.fromkeys(benches))
        namespace["SUITE"] = title, image or ", ".join(dict.fromkeys(os.path.basename(b.images.get("arm", b.reference[0])) for b in self.benches))

    def scenario(self, inverters=1, batteries=0, lead_acid=False, benches=None):
        def add(f):
            for b in benches or self.benches:
                def test(k):
                    return f(k)
                test.boot = b
                test.skip = ("needs INVERTERS=%d or more" % inverters if b.inverters < inverters else
                             "needs BATTERIES=%d or more" % batteries if b.batteries < batteries else
                             "needs a lead-acid battery" if lead_acid and b.batteries else None)
                self.namespace["%s [%s]" % (f.__name__, b)] = test                      # it returns nothing: only the tests per bench are left
        return add

    def regression(self, good, bad):
        def add(f):
            if bench.changes().keys() & {"arm", "dsp", "pv", "gridboss"}:
                asked = bench.Bench.from_env()
                if (asked.model, not asked.gridboss) != (good[0].model, not good[0].gridboss):      # nothing to do with the firmware asked for
                    return
                return self.scenario(inverters=0, benches=[good[0].but(arm="", dsp="", pv="", gridboss=asked.gridboss).but(**bench.changes())])(f)
            self.scenario(inverters=0, benches=good)(f)                                         # they say exactly what they need
            for b in bad:
                self.namespace["%s [%s: has the bug]" % (f.__name__, b)] = test = _caught(f)
                test.boot = b
        return add

    def main(self):
        scenarios.main(self.namespace["__name__"])
