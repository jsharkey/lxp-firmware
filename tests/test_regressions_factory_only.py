#!/usr/bin/env python3
"""Bugs that one factory version brought, most of them repaired in a later one, each shown on the versions around it (docs/changelog, docs/84, docs/87).

    make test-regressions                   # every bug on its good and its bad versions
    make test-regressions ARM=07 DSP=09     # one firmware, which should have none of them (2A/2B has a few)
    make test-regressions BENCH=18kpv ARM=2A DSP=2B
    make test-regressions BENCH=6000xp ARM=15 DSP=15
    make test-regressions BENCH=gridboss GRIDBOSS=16        # with an 18kPV; BENCH=gridboss-alone: those that need no inverter
    make test-regressions BENCH=xr60 ARM=08 DSP=0B

One 12000XP with two EG4 batteries, or one 18kPV, 6000XP or XR 60 with a lead-acid battery unless the bug is about batteries, or a GridBOSS, all
processors running their own code; only the XR 60's battery is a stand-in (dspxr_link.py). Needs the vendor's files in ../lxp-factory (LXP_FACTORY_DIR) and
Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
from bench_runner import Suite, expect                                                  # noqa: E402

suite = Suite(globals(), [], "12000XP, 18kPV, 6000XP, XR 60 and GridBOSS regressions", "the versions in brackets")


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
    u = u.restarted()                           # with the batteries awake, or App 07 starts the generator at power-on for 2 minutes (docs/31, Q149)
    for pin in ("PC13", "PD8"):
        u.arm.sim.set_input(pin, 1)
    assert u.until(lambda: u.dsp.bypass and u.mode == "on grid", 14000, 20) is not None, u.mode

    def charge(percent):
        for p in u.stack.packs:
            p.board.set(soc=percent)
        assert u.until(lambda: u.read(4, 5)[0] & 0xFF == percent, 16000, 100) is not None, u.read(4, 5)

    def starts():                               # App 05 and 06 close the contact 1 to 2 s after their request (IR 94 bit 13), 07 with it
        return u.until(lambda: u.arm.sim.get_output("PA12"), 8000, 100) is not None

    # By charge level (HR 120 bit 7), from under 50 % to 90 %.
    assert u.write(120, u.read(3, 120)[0] | 0x80) and u.write(197, 90) and u.write(196, 50)
    others = u.read(3, 179)[0] & ~0x2800
    assert u.write(179, others | bit)
    u.dsp.grid = 0
    charge(60)
    assert u.mode == "off grid" and not starts(), "it starts at 60 %"
    charge(40)
    started = starts()
    assert u.until(lambda: u.read(4, 94)[0] >> 13 & 1 == started, 2000, 100) is not None, "the App's request says otherwise: %#x" % u.read(4, 94)[0]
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


@suite.regression(good=[kpv("1B", "1C"), kpv("1E", "1E")], bad=[NEWEST_KPV])
def test_leakage_protection_survives_a_leak_that_ends(k):
    """A leak stops the unit, which then tests its sensor again. If the leak ends during that test, the test fails. The old versions stay stopped;
    2B feeds in again and ignores the next leak until a restart (docs/31, Q56). Between 1E and 2B nothing was run."""
    def leak(n):
        k.dsp.state.add[2][9] = n

    def stops():
        return k.until(lambda: not k.dsp.switching, 8000, 5) is not None

    for reg, v in {21: k.read(3, 21)[0] & ~0x80 | 0xA400, 103: 150, 82: 20, 83: 20, 84: 0, 85: 23 | 59 << 8}.items():
        assert k.write(reg, v), reg
    assert k.until(lambda: k.dsp.watts > 1800, 120000, 200) is not None, (k.mode, k.read(4, 6))
    k.run(56000)                                                                        # not looked at for 3000 mains cycles after the start
    leak(800)
    assert stops(), "the first leak doesn't stop it"
    k.run(2000)
    leak(0)
    if k.until(lambda: k.dsp.switching and k.dsp.watts > 300, 60000, 100) is None:
        return "stays stopped"
    k.run(56000)
    leak(800)
    expect(stops(), "feeds in again, and a second leak doesn't stop it")


@suite.regression(good=[kpv("1B", "1C")], bad=[NEWEST_KPV])
def test_a_low_hr_37_keeps_a_208_v_grid(k):
    """DSP 2B checks each leg against half of HR 37 less 10 V, which wraps below 0 on 208 and 220 V services (docs/31, Q155). Versions between weren't run."""
    assert k.write(205, 1)
    k.dsp.grid = 208
    k.run(4000)
    assert k.write(23, 5) and k.write(24, 5)
    k.run(3000)
    k = k.restarted()
    k.dsp.grid = 208
    assert k.until(lambda: k.dsp.bypass and k.mode == "on grid", 90000, 50) is not None, k.mode
    k.run(7000)
    assert k.dsp.bypass and k.write(37, 0)
    left = k.until(lambda: not k.dsp.bypass, 15000, 20)
    expect(left is None, "leaves a good 208 V grid %s ms after HR 37 = 0" % left)


@suite.regression(good=[kpv("1B", "1C")], bad=[NEWEST_KPV])
def test_three_shorted_strings_are_a_fault(k):
    """DSP 2B gives PV up after 26 cycles when all three inputs are low, and stops counting to E024's 100 (docs/31, Q158)."""
    d = k.dsp
    assert k.write(21, k.read(3, 21)[0] & ~0x80)
    d.load = 1500
    d.pv1 = d.pv2 = d.pv3 = 400
    d.sun1 = d.sun2 = d.sun3 = 5
    assert k.until(lambda: sum(k.read(4, 7, 3)) > 1000, 90000, 500) is not None, k.read(4, 7, 3)
    d.pv1 = d.pv2 = d.pv3 = 20
    d.sun1 = d.sun2 = d.sun3 = 0.1
    for window in range(4):
        for channel in 11, 27, 5:                                                       # the three PV currents, 6 A
            d.state.add[window][channel] = 530
    took = k.until(lambda: k.read(4, 61)[0] & 1 << 8, 15000, 20)
    expect(took is not None, "no E024 in 15 s")
    return took


# ---- 6000XP. App and DSP: bench.py refuses the pairs that don't start.

def xp6(arm, dsp, batteries=0):
    return bench.BENCHES["6000xp"].but(batteries=batteries, arm=arm, dsp=dsp)


NEWEST_6K = xp6("15", "15")


@suite.regression(good=[xp6("0C", "0C"), xp6("0D", "0E"), NEWEST_6K], bad=[xp6("0C", "0D")])
def test_neutral_bond_closes_off_grid(k):
    """DSP 0D never closes the relay that bonds neutral to earth off grid (HR 226 bit 4), while IR 532 bit 6 says that it is closed. Only the DSP
    changes between 0C/0C and 0C/0D. The relay is GPIO12 of the DSP."""
    d = k.dsp

    def bonded():
        return bool(d.r(0x6FC0) & 0x1000)

    assert k.read(4, 22)[0] & 15 >= 2, "a board without the relay: %s" % k.read(4, 22)
    others = k.read(3, 226)[0] & ~0x10
    for wanted in 0, 0x10:
        assert k.write(226, others | wanted)
        k.run(2500)
        assert k.mode == "on grid" and not bonded(), "bonded on grid, where the utility does that"
        d.grid = 0
        k.run(4000)
        assert k.mode == "off grid" and d.switching, k.mode
        if not wanted:
            assert not bonded(), "bonded although it is switched off"
            d.grid = 240
            assert k.until(lambda: k.mode == "on grid", 10000, 20) is not None, k.mode
    expect(bonded(), "the neutral isn't bonded off grid, and IR 532 bit 6 is %d" % (k.read(4, 532)[0] >> 6 & 1))
    d.grid = 240
    assert k.until(lambda: d.bypass, 5000, 2) is not None and not bonded(), "still bonded with the grid's neutral connected"


@suite.regression(good=[xp6("10", "11"), xp6("14", "12"), NEWEST_6K], bad=[xp6("12", "12")])
def test_grid_power_limit_survives_a_restart(k):
    """App 12 puts HR 176 and 177, the most power from the grid and the generator, back to their maximum at every start with a 6000 or 6500 W
    rating. Only the App changes between 12/12 and 14/12. HR 176 counts in W up to App 10, then in 0.1 kW."""
    unit = 1 if k.read(3, 9)[0] >> 8 < 0x12 else 100
    assert k.read(3, 0)[0] >> 5 & 7 == 6, k.read(3, 0)                                  # rated for 6000 W
    assert k.write(176, 5000 // unit) and k.write(105, 17)                              # and another setting, which stays
    k.run(3000)
    assert k.read(3, 176) == [5000 // unit], k.read(3, 176)
    k = k.restarted()
    k.run(2500)
    assert k.read(3, 105) == [17], k.read(3, 105)
    watts = k.read(3, 176)[0] * unit
    expect(watts == 5000, "%d W from the grid after a restart, not 5000" % watts)


@suite.regression(good=[xp6("12", "12"), NEWEST_6K], bad=[xp6("0D", "0E"), xp6("10", "11")])
def test_charge_limit_by_voltage_is_kept(k):
    """App 0D and 10 take a write to HR 228, the voltage where charging stops, and keep its low 8 bits: 56.0 V becomes 4.8 V. After a restart it
    is at its default of 59.5 V."""
    assert k.write(227, 80) and k.write(228, 560)                                       # HR 227: the same by charge level, which works
    k.run(3000)
    now = k.read(3, 228)[0]
    k = k.restarted()
    k.run(2500)
    assert k.read(3, 227) == [80], k.read(3, 227)
    expect([now, k.read(3, 228)[0]] == [560, 560], "56.0 V was set; HR 228 is %.1f V, and %.1f V after a restart" % (now / 10, k.read(3, 228)[0] / 10))


@suite.regression(good=[xp6("0A", "0A", 2), xp6("0D", "0E", 2), xp6("15", "15", 2)], bad=[xp6("0B", "0B", 2), xp6("0C", "0C", 2)])
def test_battery_pack_permits_reach_modbus(k):
    """App 0B and 0C store two bytes of each battery's data in the wrong place: IR 5002 loses the high byte with the permits to charge and to
    discharge. The batteries' own firmware sends them, when the App asks, once a minute."""
    first = 5000, 5030
    assert k.until(lambda: all(k.read(4, at + 2)[0] for at in first), 75000, 1000) is not None, [k.read(4, at, 8) for at in first]
    assert [k.read(4, at + 3)[0] for at in first] == [280, 280], "the packs' capacity in Ah: %s" % [k.read(4, at, 8) for at in first]
    words = [k.read(4, at + 2)[0] for at in first]
    assert [w & 0xFF for w in words] == [2, 2], words                                   # the low byte is right in every version
    expect(all(w >> 14 == 3 for w in words), "permits %s of two batteries that allow both" % [w >> 14 for w in words])


def charges_from_the_grid(k, amps):
    """By time (HR 120), window 1 from 00:00 to 23:59, with up to `amps` (HR 168)."""
    for reg, v in (168, amps), (120, 2), (68, 0), (69, 23 | 59 << 8), (21, 0x281):
        assert k.write(reg, v), reg


@suite.regression(good=[xp6("12", "12"), xp6("14", "12"), NEWEST_6K], bad=[xp6("10", "11"), xp6("12", "11")])
def test_grid_power_limit_holds_while_charging(k):
    """App 10 takes HR 176, the most power from the grid, and DSP 11 has never heard of it: with a limit of 3 kW, 1.5 kW of load and a battery that
    may charge, the unit takes nearly 6 kW. Only the DSP changes between 12/11 and 12/12. HR 176 counts in W up to App 10, then in 0.1 kW."""
    unit = 1 if k.read(3, 9)[0] >> 8 < 0x12 else 100
    k.dsp.load = 1500
    assert k.write(176, 3000 // unit) and k.read(3, 176) == [3000 // unit], k.read(3, 176)
    charges_from_the_grid(k, 80)
    k.run(14000)
    watts = k.read(4, 27)[0]
    assert k.mode == "on grid" and watts > 2700, (k.mode, watts)                        # it does charge
    expect(watts < 3200, "%d W from the grid, with a limit of 3000" % watts)


@suite.regression(good=[xp6("0C", "0D"), xp6("0D", "0E"), NEWEST_6K], bad=[xp6("0C", "0C")])
def test_charging_builds_up_in_seconds(k):
    """DSP 0C lets the charge current grow so slowly that 80 A take most of a minute; from 0D it is some 10 s. Only the DSP changes between 0C/0C and
    0C/0D."""
    charges_from_the_grid(k, 80)
    k.run(16000)
    amps = -k.dsp.watts / k.dsp.battery
    assert amps > 10, amps
    expect(amps > 70, "%d A after 16 s, of 80" % amps)


# ---- XR 60. By date 06/08, 07/09 and 08/0B belong together; all nine mixes run.

def xr(arm, dsp, brand=None):
    """brand: a lithium battery of that brand (HR 0), else lead-acid."""
    return bench.BENCHES["xr60"].but(batteries=brand is not None, brand=brand or "", arm=arm, dsp=dsp)


NEWEST_XR = xr("08", "0B")


@suite.regression(good=[xr("06", "08", "0"), xr("07", "09", "3"), xr("08", "0B", "0")], bad=[xr("07", "09", "0")])
def test_a_lost_battery_warns(k):
    """App 07 doesn't notice when a battery of brand 0, 2, 6, 8 or 18 stops talking: no warning, and it goes on with the last charge level. With
    brand 3 it does."""
    soc = k.read(4, 5)[0] & 0xFF
    assert soc and k.read(4, 62)[0] == 0, (soc, k.read(4, 62))
    k.can = False
    took = k.until(lambda: k.read(4, 62)[0] & 1, 80000, 1000)
    k.run(1000)
    now = k.read(4, 5)[0] & 0xFF
    k.can = True
    k.run(3000)
    assert k.read(4, 5)[0] & 0xFF == soc and k.read(4, 62)[0] & 1 == 0, (k.read(4, 5), k.read(4, 62))
    expect(took is not None and now == 0, "80 s after the cable was pulled no warning, and a charge level of %d %%" % now)
    return took


@suite.regression(good=[xr("07", "09"), NEWEST_XR], bad=[xr("08", "09"), xr("08", "08")])
def test_forced_discharge_limit_only_when_forced(k):
    """App 08 always sends HR 82, the limit of the forced discharge, and DSP 08 and 09 hold every discharge to it: who updates only the App gets
    much less out of the battery. 1 kW is set here, the house wants 3, and forced discharge is off."""
    assert k.write(82, 10) and k.write(21, k.read(3, 21)[0] & ~0x8480)
    k.dsp.load = 3000
    assert k.until(lambda: k.dsp.watts > 900, 40000, 100) is not None, (k.mode, k.dsp.watts)
    k.run(9000)
    given = k.dsp.watts
    assert k.mode == "on grid" and k.read(4, 60, 4) == [0] * 4, (k.mode, k.read(4, 60, 4))
    expect(given > 2800, "%d W from the battery for a house that takes 3000" % given)
    return round(given)


@suite.regression(good=[xr("06", "08"), xr("07", "09")], bad=[xr("06", "09")])
def test_power_returns_after_a_high_grid_voltage(k):
    """DSP 09 and later hold the reduced power of Volt-Watt until the voltage is down at HR 323. App 06 has no such setting and sends 0 V, so
    with the US rule, HR 203 = 1, the power never comes back. Only the DSP changes between 06/08 and 06/09, only the App to 07/09."""
    normal = k.dsp.grid
    k.write(203, 1)                                                                     # the App restarts itself
    k.run(3000)
    k = k.restarted()
    k.run(3000)
    curve = {182: 2580, 184: 10}                                                        # 10 % from 258 V on, in place of 264 V and 20 %
    for reg, v in {21: k.read(3, 21)[0] & ~0x8480 | 0x200, 23: 5, 24: 5, **curve, 179: k.read(3, 179)[0] | 0x10}.items():
        assert k.write(reg, v), reg
    assert k.read(3, 203) == [1], k.read(3, 203)
    k.dsp.load = 3000
    assert k.until(lambda: k.dsp.watts > 2900, 60000, 100) is not None, (k.mode, k.dsp.watts)
    k.dsp.grid = 261
    k.run(6000)
    high = k.dsp.watts
    assert k.mode == "on grid" and high < 2700, (k.mode, high)                          # 1.8 kW, and what the DSP makes of it at that voltage
    k.dsp.grid = normal
    k.run(9000)
    assert k.mode == "on grid" and abs(k.read(4, 12)[0] / 10 - normal) < 2, (k.mode, k.read(4, 12))
    expect(k.dsp.watts > 2900, "still %d W of 3000 at %d V again" % (k.dsp.watts, normal))
    return round(high), round(k.dsp.watts)


@suite.regression(good=[NEWEST_XR, xr("07", "0B")], bad=[xr("07", "09"), xr("06", "08")])
def test_one_weak_string_does_not_stop_the_other_xr60(k):
    """The 18kPV's bug of the same name, repaired in DSP 0B here: PV stays off while another input is in the 25 V under the start voltage."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)
    start = k.read(3, 22)[0] / 10
    k.dsp.load = 2000
    k.dsp.sun1, k.dsp.pv1 = 8, 320
    k.dsp.sun2, k.dsp.pv2 = 0.3, start - 10
    k.run(15000)
    assert [round(v / 10) for v in k.read(4, 1, 2)][1] == start - 10, k.read(4, 1, 2)
    took = k.until(lambda: k.read(4, 7)[0] > 500, 45000, 500)
    e0, e1, w0, w1 = k.read(4, 60, 4)
    assert [e0, e1, w0 & ~0x80, w1] == [0] * 4, (e0, e1, w0, w1)                        # W007: App 06 misses the display that the XR 60 hasn't
    expect(took is not None, "no PV from a string of 320 V next to one of %d V" % (start - 10))
    return took


@suite.regression(good=[xr("07", "09"), NEWEST_XR], bad=[xr("06", "08")])
def test_end_of_ac_coupling_by_voltage_can_be_set(k):
    """App 06 comes with 118.0 V in both HR 222 and 223, the battery voltages where AC coupling starts and ends, and refuses an end below the
    start: a new end alone can't be set, and every battery is below that start. From App 07 on it starts at 75.0 V."""
    start = k.read(3, 222)[0]
    took = k.write(223, 1100)
    assert took == (k.read(3, 223) == [1100]), k.read(3, 223)
    assert k.write(222, 800) and k.write(223, 1090) and k.read(3, 222, 2) == [800, 1090], k.read(3, 222, 2)      # with a lower start every App takes it
    expect(took, "an end of 110.0 V was refused, with the factory's start of %.1f V" % (start / 10))


# ---- GridBOSS. First alone on a grid, then with an 18kPV and two EG4 batteries on its busbar (docs/99). App 11, 13, 14 and 16 are all we have.

def gridboss(*versions, name="gridboss-alone"):
    return [bench.BENCHES[name].but(gridboss=v) for v in versions]


def site(*versions):
    return gridboss(*versions, name="gridboss")


@suite.regression(good=gridboss("13", "14", "16"), bad=gridboss("11"))
def test_no_warning_for_a_generator_that_is_off(k):
    """App 11 shows W015, generator out of range, whenever the generator just isn't running."""
    k.run(2000)
    assert k.closed["grid"] and k.read(4, 3) == [0] and k.read(4, 122, 2) == [0, 0], (k.closed, k.read(4, 122, 2))
    warnings = k.read(4, 124)[0]
    expect(not warnings & 1 << 15, "W015 with the generator off, IR 124 = %#x" % warnings)


@suite.regression(good=gridboss("13", "14", "16"), bad=gridboss("11"))
def test_a_short_peak_does_not_cut_the_power(k):
    """280 A for two seconds, over the 220 A of the grid's and the backup side's limits. App 11 opens after three samples and stays open; from 13 on
    five minutes of it are needed."""
    amps = 280
    k.backup = 200 * 240
    k.run(2000)
    assert k.closed["grid"], "200 A are too much already"
    k.backup = amps * 240
    k.run(2000)
    k.backup = 1000
    k.run(3000)
    expect(k.closed["grid"], "off after a peak of %d A, IR 122 = %#x" % (amps, k.read(4, 122)[0]))
    assert k.read(4, 122, 2) == [0, 0] and abs(k.read(4, 6)[0] - 1200) < 10, (k.read(4, 122, 2), k.read(4, 6))


@suite.regression(good=gridboss("13", "14", "16"), bad=gridboss("11"))
def test_reads_past_the_last_input_register_are_refused(k):
    """App 11 answers them with what the last answer left in its buffer."""
    assert k.read(4, 1, 2) and k.read(4, 499) is not None
    for reg in 1000, 4000:
        first = k.read(4, reg, 4)
        k.read(4, 1, 9)
        expect(first is None and k.read(4, reg, 4) is None, "IR %d reads %s, then %s" % (reg, first, k.read(4, reg, 4)))


@suite.regression(good=gridboss("14", "16"), bad=gridboss("13"))
def test_ac_couple_is_asked_only_for_its_own_port(k):
    """HR 2102 bit 0 (no inverter data) with AC couple on port 1 alone. App 13 asks for all four ports."""
    state = 584 if k.read(3, 9)[0] >> 8 < 0x14 else 583                                 # one register lower from App 14 on
    assert k.write(20, 2) and k.write(229, 0x100) and k.write(2102, 1)
    assert k.until(lambda: k.closed["port1"], 5000, 50) is not None, k.closed
    k.run(1000)
    asked = k.read(4, state)[0] >> 4 & 15
    assert asked & 1, asked
    expect(asked == 1, "asked for the ports %s" % [i + 1 for i in range(4) if asked >> i & 1])


@suite.regression(good=gridboss("16"), bad=gridboss("14"))
def test_default_busbar_limit_acts(k):
    """HR 321 went from 0.1 A to 1 A with App 14, but the default stayed 8000. With 205 A from the inverter, over 80 % of 240 A, App 16 reports
    E005 after some 17 s."""
    assert k.write(2101, 1) and k.read(3, 2101) == [1]
    k.backup, k.inverter = 0, 205 * 240
    k.run(2000)
    assert all(abs(a - 2050) < 25 for a in k.read(4, 10, 2)) and not k.read(4, 122)[0], (k.read(4, 10, 2), k.read(4, 122))
    trips = k.until(lambda: k.read(4, 122)[0] & 1 << 5, 26000, 1000)
    expect(trips is not None, "205 A on the busbar for 28 s and no E005, HR 321 = %d" % k.read(3, 321)[0])
    return trips


def outage(k, wait):
    """Two seconds without the grid, on the batteries. Returns the ms from the grid's return until the GridBOSS closes, or None after wait + 9 s."""
    g = k.gridboss
    assert g.write(24, wait) and g.read(3, 24) == [wait]
    g.grid = 0
    k.run(2000)
    assert not g.closed["grid"] and k.inverter.mode == "off grid" and abs(g.read(4, 2)[0] - 2400) < 25, (g.closed, k.inverter.mode, g.read(4, 2))
    g.grid = 240
    return k.until(lambda: g.closed["grid"], (wait + 9) * 1000)


@suite.regression(good=site("14", "16"), bad=site("13"))
def test_waits_the_reconnect_time_after_an_outage(k):
    """HR 24 = 8 s on the GridBOSS, while the inverter's batteries keep the backup side alive. Before App 14 it does nothing."""
    back = outage(k, 8)
    assert back is not None, "never back"
    expect(back > 8000, "back on the grid after %.1f s with HR 24 = 8 s" % (back / 1000))
    return back


@suite.regression(good=site("14", "16"), bad=site("13"))
def test_the_inverter_knows_that_the_wait_is_over(k):
    """The inverter's own HR 24 is 60 s. From App 14 on the GridBOSS tells it when its wait is over, and an 18kPV with DSP 23 or later goes on grid
    soon after. With App 13 it starts its own wait then."""
    u = k.inverter
    assert u.write(24, 60) and u.read(3, 24) == [60]
    assert outage(k, 5) is not None
    after = k.until(lambda: u.mode == "on grid", 12000, 50)
    expect(after is not None, "the inverter is not on the grid 12 s after the GridBOSS")
    return after


@suite.regression(good=site("14", "16"), bad=site("13"))
def test_scheduled_smart_load_stays_on_with_a_low_battery(k):
    """Port 1 by time alone, 00:00 to 23:59, and the grid is there. Before App 14 a battery under the end value (HR 230, 60 %) switches it off."""
    g = k.gridboss

    def charge(percent):
        for p in k.stack.packs:
            p.board.set(soc=percent)
        assert k.until(lambda: k.inverter.read(4, 5)[0] & 0xFF == percent, 16000, 100) is not None, k.inverter.read(4, 5)
        k.run(2500)
    charge(95)
    assert g.write(20, 1) and g.write(271, 23 | 59 << 8) and g.write(229, 1)
    assert k.until(lambda: g.closed["port1"], 8000, 50) is not None, "off at 95 %"
    charge(15)
    assert g.closed["grid"], g.closed
    expect(g.closed["port1"], "off at 15 %")


if __name__ == "__main__":
    suite.main()
