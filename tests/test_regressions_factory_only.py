#!/usr/bin/env python3
"""Bugs that one factory version brought and a later one repaired, each shown on the versions around it (docs/changelog, docs/84, docs/87).

    make test-regressions                   # every bug on its good and its bad versions
    make test-regressions ARM=07 DSP=09     # one firmware, which must have none of them

One 12000XP with two EG4 batteries, all processors running their own code. Needs the vendor's files in ../lxp-factory (LXP_FACTORY_DIR) and
Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
from bench_runner import Suite, expect                                                  # noqa: E402

suite = Suite(globals(), [], "12000XP regressions", "the versions in brackets")


def on(arm, dsp):
    return bench.BENCHES["classic"].but(arm=arm, dsp=dsp)


NEWEST = on("07", "09")


def boosts(k, amps):
    """The DC bus sags while the sensor says that the battery gives `amps`: does the battery converter still push for more?"""
    d = k.master.dsp
    d.bus, d.current = 350, amps
    k.run(1000)
    pushes = d.boost
    d.bus, d.current = 400, 0
    k.run(1000)
    assert pushes in (0, 1), pushes                                                     # settled at either end, as the current doesn't react
    return bool(pushes)


@suite.regression(good=[on("04", "04"), on("04", "06"), NEWEST], bad=[on("04", "05")])
def test_discharge_limit_holds_on_grid(k):
    """DSP 05 works out the cap on the discharge current for its fast loop on grid, then throws it away. Only the DSP changes here."""
    u = k.master
    for limit in 30, 60:                                                                # A, HR 102
        assert u.write(102, limit)
        # The batteries' own limit starts low and rises by about 9 A a second.
        assert k.until(lambda: u.read(4, 82)[0] / 10 > limit + 10, 30000, 200) is not None, u.read(4, 82)
        k.run(1500)
        assert u.mode == "on grid" and boosts(k, limit - 3), "no discharge at %d A, under the limit of %d A" % (limit - 3, limit)
        expect(not boosts(k, limit + 3), "still pushes for more at %d A, with a limit of %d A" % (limit + 3, limit))


def generator_starts(k, name, bit):
    """In an outage, with a function on that shares the generator's port (HR 179), the battery runs low. Does the generator get its start signal?"""
    u = k.master
    version = u.read(3, 10)[0] & 0xFF
    if version < 7:
        raise Skip("DSP %02X doesn't act on the App's request with this grid standard" % version)

    def charge(percent):
        for p in u.stack.packs:
            p.board.set(soc=percent)
        assert k.until(lambda: u.read(4, 5)[0] & 0xFF == percent, 16000, 100) is not None, u.read(4, 5)

    def starts():                               # App 05 and 06 close the contact 1 to 2 s after their request (IR 94 bit 13), 07 with it
        return k.until(lambda: u.arm.sim.get_output("PA12"), 8000, 100) is not None

    # By charge level (HR 120 bit 7), from under 50 % to 90 %.
    assert u.write(120, u.read(3, 120)[0] | 0x80) and u.write(197, 90) and u.write(196, 50)
    others = u.read(3, 179)[0] & ~0x2800
    assert u.write(179, others | bit)
    u.dsp.grid = 0
    charge(60)
    assert u.mode == "off grid" and not starts(), "it starts at 60 %"
    charge(40)
    started = starts()
    assert k.until(lambda: u.read(4, 94)[0] >> 13 & 1 == started, 2000, 100) is not None, "the App's request says otherwise: %#x" % u.read(4, 94)[0]
    assert u.write(179, others)
    assert starts(), "no generator start at 40 %% with %s off either" % name
    expect(started, "no generator start at 40 %% while %s is on" % name)


# App 06 doesn't ask for generator charging while Smart Load or AC couple is on; 05 and 07 do. Only the App changes here. It may have been meant,
# as all three use one port, but 07 took it back.
GENERATOR = dict(good=[on("05", "08"), on("07", "08"), NEWEST], bad=[on("06", "08")])


@suite.regression(**GENERATOR)
def test_generator_starts_with_smart_load_on(k):
    generator_starts(k, "Smart Load", 1 << 13)


@suite.regression(**GENERATOR)
def test_generator_starts_with_ac_couple_on(k):
    generator_starts(k, "AC couple", 1 << 11)


if __name__ == "__main__":
    suite.main()
