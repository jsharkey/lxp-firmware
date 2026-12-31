#!/usr/bin/env python3
"""Power through the 6000XP: load, battery, grid and two strings of panels, with the App, the DSP and the PV controller running their own firmware.

    make test-6000xp-power

The power stage around them is a model of ours (docs/100): what flows is decided by the firmware's switches, but coils, capacitors and losses are guesses.
So the tests compare the firmware's readings with the model's own numbers, and check limits the owner sets. Lead-acid battery, 52 V, AC First all day.
Skips without the images in ../lxp-factory.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp6k_link as D                                                                  # noqa: E402
import pv_sim as P                                                                      # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "6000XP: power", os.path.basename(D.KNOWN_DSP)
on_grid = scenario(D.on_grid, cls=D.Link6k)
W028 = 1 << 28                                                                          # overload: IR 63 bit 12


def near(a, b, by):
    return abs(a - b) <= by


def faults(k):
    e0, e1, w0, w1 = k.read(4, 60, 4)
    return e1 << 16 | e0, w1 << 16 | w0


def sun(k):
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    k.pv.pv1, k.pv.pv2 = 350, 300
    assert k.until(lambda: min(k.pv.watts) > 1500, 30000, 100) is not None, (k.mode, k.pv.watts, faults(k))


def ac_charge(k, amps):
    """Charging from the grid at any time of the day: by time (HR 120), window 1 from 00:00 to 23:59, up to `amps` (HR 168)."""
    for reg, v in (168, amps), (120, 2), (68, 0), (69, 23 | 59 << 8), (21, 0x281):
        assert k.write(reg, v), reg


@scenario(lambda: D.Link6k(), cls=D.Link6k)
def test_the_bus_is_charged_from_the_battery_before_the_grid_is_connected(k):
    """From 0 V, by the firmware's own soft start: first the lower bus, to seven times the battery, then the main bus, then the relays."""
    d = k.dsp
    assert d.bus < 1 and d.low < 1, (d.bus, d.low)
    for reg, v in (0, 0x99C0), (21, 0x201), (90, 240), (91, 60), (152, 0), (153, 23 | 59 << 8):
        assert k.write(reg, v), reg
    top = 0
    while not d.bypass:
        assert k.ms < 30000, (k.mode, d.bus, faults(k))
        k.run(20)
        top = max(top, d.bus)
    assert near(d.low, 7 * d.battery, 5) and d.bus > 370 and top < 465, (d.low, d.bus, top)
    assert k.until(lambda: k.mode == "on grid", 10000, 50) is not None and faults(k) == (0, 0), (k.mode, faults(k))
    return k.ms


@on_grid
def test_load_on_grid_is_read(k):
    """AC First: the grid feeds the load. IR 27 is the import, IR 170 the load; the battery has no part in it."""
    for watts in 500, 3000:
        k.dsp.load = watts
        k.run(4000)
        load, grid = k.read(4, 170)[0], k.read(4, 27)[0]
        assert near(load, watts, 60) and near(grid, watts, 100) and abs(k.dsp.watts) < 60, (watts, load, grid, k.dsp.watts)
    assert faults(k) == (0, 0), faults(k)


@on_grid
def test_sun_charges_the_battery(k):
    """What the strings give goes into the battery, less the losses. IR 7 and 8 have the strings, IR 10 the battery."""
    sun(k)
    k.run(12000)
    strings, battery = sum(k.pv.watts), -k.dsp.watts
    ir = k.read(4, 7, 4)
    assert near(ir[0] + ir[1], strings, 300) and near(ir[3], battery, 300), (ir, strings, battery)
    assert 0.9 < battery / strings < 1 and strings > 4500 and faults(k) == (0, 0), (strings, battery, faults(k))
    return round(strings), round(battery)


@on_grid
def test_load_in_an_outage_comes_from_the_battery(k):
    """2 kW: IR 24 (output) and IR 11 (discharge). The grid's return ends it."""
    k.dsp.load = 2000
    k.run(2000)
    k.dsp.grid = 0
    k.run(5000)
    eps, discharge = k.read(4, 24)[0], k.read(4, 11)[0]
    assert k.mode == "off grid" and near(eps, 2000, 60) and near(discharge, k.dsp.watts, 100), (k.mode, eps, discharge, k.dsp.watts)
    assert 2000 < k.dsp.watts < 2250, k.dsp.watts
    k.dsp.grid = 240
    assert k.until(lambda: k.mode == "on grid", 20000, 50) is not None, k.mode
    k.run(3000)
    assert abs(k.dsp.watts) < 60 and faults(k) == (0, 0), (k.dsp.watts, faults(k))


@on_grid
def test_sun_feeds_the_load_in_an_outage(k):
    """The strings feed 2 kW and charge the battery with the rest."""
    k.dsp.load = 2000
    sun(k)
    k.dsp.grid = 0
    k.run(8000)
    strings = sum(k.pv.watts)
    assert k.mode == "off grid, PV" and near(k.read(4, 24)[0], 2000, 60), (k.mode, k.read(4, 24))
    assert near(strings + k.dsp.watts, 2100, 250) and k.dsp.watts < -1500, (strings, k.dsp.watts)


@on_grid
def test_overload_in_an_outage_stops_the_output(k):
    """9 kW, half as much again as the unit's rating: W028, and the output goes off after some seconds."""
    k.dsp.grid = 0
    k.run(2000)
    k.dsp.load = 9000
    k.run(1500)
    assert k.dsp.switching, "it stops at once"
    took = k.until(lambda: not k.dsp.switching, 20000, 50)
    assert took is not None, (k.mode, faults(k))
    k.run(1000)
    assert faults(k)[1] & W028, (k.mode, faults(k))
    return took


@on_grid
def test_full_battery_takes_nothing(k):
    """At the charge voltage (HR 99, HR 144) the battery gets no more, and the PV controller holds the strings back."""
    k.dsp.battery = 57
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    k.pv.pv1, k.pv.pv2 = 350, 300
    k.run(20000)
    assert abs(k.dsp.watts) < 200 and sum(k.pv.watts) < 300 and faults(k) == (0, 0), (k.dsp.watts, k.pv.watts, faults(k))


@on_grid
def test_charge_from_the_grid_keeps_to_its_current(k):
    """HR 168: 20 A, then 60 A at the battery."""
    got = []
    for amps in 20, 60:
        ac_charge(k, amps)
        k.run(14000)
        got.append(-k.dsp.watts / k.dsp.battery)
        assert near(got[-1], amps, 0.06 * amps + 1) and near(k.read(4, 27)[0], -k.dsp.watts, 250), (amps, got, k.read(4, 27))
    assert faults(k) == (0, 0), faults(k)
    return [round(x, 1) for x in got]


if __name__ == "__main__":
    scenarios.main(__name__)
