#!/usr/bin/env python3
"""What must hold on every bench, whatever is on it: factory 12000XPs, an 18kPV, a 6000XP or an XR 60 with their batteries, all processors running (tools/bench.py).

    make test-benches                   # every bench in bench.BENCHES
    make test-benches BENCH=18kpv
    make test-benches BENCH=parallel
    make test-benches BATTERIES=5

Write a scenario here for "every inverter" and "every battery". One about a single set-up belongs in its own file. The first run boots the
benches, about 90 seconds. Needs the proprietary images and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import bench                                                                            # noqa: E402
from arm_sim_runner import Skip                                                         # noqa: E402
from bench_runner import Suite                                                          # noqa: E402

suite = Suite(globals(), bench.chosen(), "every bench: " + ", ".join(map(str, bench.chosen())))
W006 = 1 << 6


def modes(k):
    return [u.mode for u in k.unit]


def every(k, mode):
    return modes(k) == [mode] * len(k.unit)


def faults(k):
    return [u.read(4, 60, 2) for u in k.unit]


def fed(k):
    """The output of each inverter has a source, the grid or its own bridge."""
    return [u.dsp.feeding for u in k.unit]


def fine(k, mode):
    n = len(k.unit)
    assert every(k, mode) and faults(k) == [[0, 0]] * n and fed(k) == [True] * n, (modes(k), faults(k), fed(k))
    volts = [u.read(4, 20)[0] / 10 for u in k.unit]
    assert all(v > 200 for v in volts), volts


def grid(k, volts):
    for u in k.unit:
        u.dsp.grid = volts


@suite.scenario()
def test_reports_its_firmware_versions(k):
    """HR 9 high byte is the App's, HR 10 low byte the DSP's, which it only knows from the DSP itself. The files' names say the same."""
    for u in k.unit:
        names = [re.search(p, os.path.basename(f)) for p, f in zip((r"-(?:xx)?([0-9A-Fa-f]{2})xx", r"-(?:xx){1,2}([0-9A-Fa-f]{2})_"), u.images)]
        if not all(names):
            raise Skip("the images' names don't tell their versions")
        got = u.read(3, 9, 2)
        assert ["%02X" % (got[0] >> 8), "%02X" % (got[1] & 0xFF)] == [n[1].upper() for n in names], [hex(x) for x in got]


@suite.scenario()
def test_on_grid_without_faults(k):
    k.run(2000)
    fine(k, "on grid")


@suite.scenario()
def test_battery_voltage_reaches_every_inverter(k):
    volts = 50.5 * k.master.CELLS / 16
    k.bank(volts)
    k.run(4000)
    v = [u.read(4, 4)[0] for u in k.unit]
    more = 5 if k.master.MODEL == "xr60" and k.master.stack else 0                      # dspxr_link.VOLTS_MORE
    assert all(abs(x - 10 * volts - more) <= 1 for x in v), v


@suite.scenario()
def test_outage_and_return(k):
    grid(k, 0)
    assert k.until(lambda: every(k, "off grid"), 2000, 20) is not None, modes(k)
    k.run(1500)
    fine(k, "off grid")
    grid(k, 240)
    back = k.until(lambda: every(k, "on grid"), 20000, 20)
    assert back is not None, (modes(k), faults(k))
    k.run(500)
    fine(k, "on grid")
    return back


def rsd(k, pressed_on):
    """Every inverter and every battery stops, whichever inverter the button is on. Released, the inverters come back."""
    stack = k.unit[0].stack
    pressed_on.press()
    off = k.until(lambda: not any(fed(k)), pressed_on.HOLD, 5)
    assert off is not None, modes(k)
    k.run(1500)                                                                         # the message to the batteries may take 1.4 s
    assert every(k, "standby") and not any(fed(k)), (modes(k), fed(k))
    warnings = [u.read(4, 62)[0] for u in k.unit]
    assert all(w & W006 for w in warnings), warnings
    if stack:
        assert stack.shut_down == [p.address for p in stack.packs], stack.shut_down
    pressed_on.press(False)
    assert k.until(lambda: every(k, "on grid"), pressed_on.RETURN, 20) is not None, modes(k)
    return off


@suite.scenario()
def test_rsd_stops_everything(k):
    return rsd(k, k.master)


@suite.scenario(inverters=2)
def test_rsd_on_a_slave_stops_everything(k):
    return rsd(k, k.slave)


@suite.scenario()
def test_rsd_off_grid_stops_everything(k):
    grid(k, 0)
    assert k.until(lambda: every(k, "off grid"), 2000, 20) is not None, modes(k)
    k.run(500)
    k.master.press()
    off = k.until(lambda: not any(fed(k)), k.master.HOLD, 5)
    assert off is not None, modes(k)
    k.run(1500)
    assert every(k, "standby") and not any(fed(k)), (modes(k), fed(k))
    stack = k.unit[0].stack
    assert not stack or stack.shut_down == [p.address for p in stack.packs], stack.shut_down
    return off


@suite.scenario(batteries=1)
def test_charge_state_reaches_every_inverter(k):
    for p in k.unit[0].stack.packs:
        p.board.set(soc=71)
    t = k.until(lambda: all(u.read(4, 5)[0] & 0xFF == 71 for u in k.unit), 16000, 100)
    assert t is not None, [u.read(4, 5) for u in k.unit]
    capacity = [u.read(4, 97)[0] for u in k.unit]
    assert capacity == [280 * len(k.unit[0].stack.packs)] * len(k.unit), capacity


@suite.scenario(lead_acid=True)
def test_low_lead_acid_battery_warns_and_stops_the_output(k):
    """Off grid, 0.5 V under the cut-off of HR 100 (40 V): warning IR 63 bit 10, then no output. Back at 52 V it restarts by itself. The 18kPV and the XR 60
    take 100 s for each (docs/89); the XR 60 has twice the voltage, and 75 V in HR 100."""
    slow, high = k.master.MODEL in ("18kpv", "xr60"), k.master.CELLS / 16
    grid(k, 0)
    k.run(2000)
    fine(k, "off grid")
    volts, low = 52 * high, k.master.read(3, 100)[0] / 10 - 0.5
    while volts > low:                                                                  # at once would be a short circuit for the 18kPV
        volts = max(volts - 0.3 * high, low)
        k.bank(volts)
        k.run(100)
    if slow:
        k.skip(95)
    assert k.until(lambda: all(u.read(4, 63)[0] & 1 << 10 for u in k.unit), 10000, 100) is not None, [u.read(4, 63) for u in k.unit]
    assert k.until(lambda: not any(fed(k)), 15000, 50) is not None, modes(k)
    k.bank(52 * high)
    if slow:
        k.run(1000)
        k.skip(95)
    assert k.until(lambda: every(k, "off grid"), 30000, 50) is not None, modes(k)


if __name__ == "__main__":
    suite.main()
