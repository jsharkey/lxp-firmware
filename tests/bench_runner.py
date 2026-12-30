"""Scenarios on simulated benches (tools/bench.py): each runs in its own process, on its own copy of a booted bench.

    suite = Suite(globals(), bench.chosen(), "title")

    @suite.scenario(batteries=1)                # skips on a bench with fewer; also inverters=2, or lead_acid=True for that
                                                # alone. benches=[...] runs it on those and no others
    def test_something(k): ...                  # k: what Bench.on_grid() returns

    if __name__ == "__main__":
        suite.main()

Every bench gets its own line, "test_something [parallel]". A scenario may return something worth printing. scenarios.py runs them.
"""
import os

import dsp_link
import scenarios


class Suite:
    def __init__(self, namespace, benches, title):
        self.namespace, self.benches = namespace, list(dict.fromkeys(benches))
        namespace["SUITE"] = title, os.path.basename(dsp_link.ARM_IMAGE)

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

    def main(self):
        scenarios.main(self.namespace["__name__"])
