#!/usr/bin/env python3
"""Bugs that one factory version brought and a later one repaired, each shown on the versions around it (docs/changelog, docs/84, docs/87).

    make test-regressions                   # every bug on its good and its bad versions
    make test-regressions ARM=07 DSP=09     # one firmware, which must have none of them
    make test-regressions BENCH=18kpv ARM=2A DSP=2B

One 12000XP with two EG4 batteries, or one 18kPV with a lead-acid battery, all processors running their own code. Needs the vendor's files in ../lxp-factory (LXP_FACTORY_DIR) and
Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
from bench_runner import Suite, expect                                                  # noqa: E402

suite = Suite(globals(), [], "12000XP and 18kPV regressions", "the versions in brackets")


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


# ---- 18kPV. The pairs are ones that were released together, or differ from one in a single chip and may be mixed (docs/87).

def kpv(arm, dsp):
    return bench.BENCHES["18kpv"].but(batteries=0, arm=arm, dsp=dsp)


NEWEST_KPV = kpv("2A", "2B")


@suite.regression(good=[NEWEST_KPV, kpv("27", "2B")], bad=[kpv("27", "28"), kpv("1B", "1C")])
def test_one_bad_grid_leg_disconnects(k):
    """DSP 1B to 28 have a check of each 120 V leg, but a reversed condition keeps it off: with a loose neutral, 160 V on one leg and 80 V on the
    other, the unit stays on the grid. Only the DSP changes between 27/28 and 27/2B."""
    over, seconds = k.read(3, 30)[0] / 10, k.read(3, 32)[0] / 100                       # US defaults: 264 V, 13 s. A leg: half of that, and 10 V more
    k.dsp.lean = 5
    k.run(2000)
    assert k.dsp.bypass and k.mode == "on grid", k.mode
    k.dsp.lean = 40
    assert 120 + 40 > over / 2 + 10, over
    k.run(1000)
    assert [round(v / 10) for v in k.read(4, 140, 2)] == [160, 80] and abs(k.read(4, 12)[0] - 2400) < 12, (k.read(4, 140, 2), k.read(4, 12))
    left = k.until(lambda: not k.dsp.bypass, round(seconds * 1000) + 4000, 20)
    expect(left is not None, "still on the grid after %.0f s with legs of 160 and 80 V" % (seconds + 5))
    assert abs(left + 1000 - seconds * 1000) < 500, left
    return left + 1000


@suite.regression(good=[kpv("1B", "1C"), kpv("27", "2B")], bad=[kpv("23", "23"), kpv("27", "28")])
def test_one_weak_string_does_not_stop_the_other(k):
    """DSP 2B's changelog: PV stays off while another input is in the 25 V under the start voltage (HR 22), so a shaded string stops a good one."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)
    start = k.read(3, 22)[0] / 10
    k.dsp.load = 2000
    k.dsp.sun1, k.dsp.pv1 = 8, 320
    k.dsp.sun2, k.dsp.pv2 = 0.3, start - 10
    k.run(15000)
    assert [round(v / 10) for v in k.read(4, 1, 2)][1] == start - 10, k.read(4, 1, 2)
    took = k.until(lambda: k.read(4, 7)[0] > 500, 30000, 500)
    expect(took is not None, "no PV from a string of 320 V next to one of %d V" % (start - 10))
    return took


@suite.regression(good=[kpv("1B", "1C"), kpv("1F", "1F")], bad=[kpv("20", "20"), NEWEST_KPV])
def test_long_strings_after_an_update(k):
    """App and DSP 20 lower the bus limit of E019 from 595 to 550 V (HR 260). Strings of 570 V, fine before, stop the unit after the update.
    It is meant as protection. HR 260 = 595, set before, prevents it (tried with 20/20 and 2A/2B). Set after the fault it didn't clear it within 30 s."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)                                      # nothing takes the PV at first, so the bus follows it
    k.dsp.sun1, k.dsp.pv1 = 0.5, 570
    k.dsp.load = 2000
    k.run(12000)
    fault = k.read(4, 60)[0] | k.read(4, 61)[0] << 16
    expect(not fault & 1 << 19, "E019 with 570 V of PV")
    return k.read(4, 38)[0]


@suite.regression(good=[kpv("21", "22"), NEWEST_KPV], bad=[kpv("23", "23"), kpv("27", "27")])
def test_main_breaker_limit_survives_a_restart(k):
    """App 23 to 27 set HR 252, the rating of the main breaker, to 5000 A at every start, so the limit is gone after a power cut."""
    assert k.write(252, 175) and k.write(202, 451)                                      # and another setting next to it, which stays
    k.run(3000)
    assert k.read(3, 252) == [175], k.read(3, 252)
    k = k.restarted()
    k.run(2000)
    assert k.read(3, 202) == [451], k.read(3, 202)
    amps = k.read(3, 252)[0]
    expect(amps == 175, "HR 252 is %d A after a restart, not 175" % amps)


@suite.regression(good=[kpv("1B", "1C"), kpv("21", "21"), NEWEST_KPV], bad=[kpv("1E", "1E"), kpv("20", "21")])
def test_forced_discharge_stops_at_its_voltage(k):
    """App 1E to 20 cut the stop voltage HR 202 short, so a forced discharge set by voltage goes on below it. Only the App changes between 20/21 and
    21/21. The bad ones do stop by charge level. Stopped means that at most the house load of 200 W is left."""
    d, by_voltage = k.dsp, k.read(3, 179)[0] | 0x600                                    # bits 9 and 10: charge and discharge by voltage
    d.load = 200
    for reg, v in {202: 400, 179: by_voltage, 82: 15, 83: 20, 84: 0, 85: 23 | 59 << 8, 21: k.read(3, 21)[0] & ~0x80 | 0x8400, 103: 100}.items():
        assert k.write(reg, v), reg                                                     # HR 21: forced discharge and export on, AC charge off
    assert k.read(4, 5)[0] & 0xFF in range(22, 90), k.read(4, 5)
    assert k.until(lambda: d.watts > 1000, 40000, 100) is not None, "no discharge from 52 V down to 40 V: %s" % k.read(4, 6)
    assert k.write(202, 540)
    k.run(8000)
    went_on = d.watts
    assert k.write(179, by_voltage & ~0x600) and k.write(83, 90)
    assert k.until(lambda: d.watts < 400, 8000, 100) is not None, "it doesn't stop at a charge level either: %d W" % d.watts
    expect(went_on < 400, "%d W from the battery at 52 V, with a stop at 54 V" % went_on)
    return round(went_on)


@suite.regression(good=[kpv("1B", "1C"), kpv("1F", "1E"), NEWEST_KPV], bad=[kpv("1E", "1E")])
def test_fan_fault_warns(k):
    """App 1E counts bad fan checks to 3000 in 8 bits, so W009 never comes. The quick way to a bad check: a fan that signals turning while it should
    be off. A fan that stands still at full speed goes through the same counter, after 120 s more. Only the App changes between 1E/1E and 1F/1E."""
    assert k.read(4, 60, 4) == [0] * 4 and k.read(4, 185)[0] & 0xFF == 0, (k.read(4, 60, 4), k.read(4, 185))
    k.arm.sim.set_input("PD13", 0)
    took = k.until(lambda: k.read(4, 62)[0] & 1 << 9, 70000, 500)                       # App 1B: 5 s, 1F: 60 s
    expect(took is not None, "no W009 in 70 s")
    return took


if __name__ == "__main__":
    suite.main()
