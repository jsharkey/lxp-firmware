#!/usr/bin/env python3
"""The factory XR 60 ARM (App 07) and DSP (09), both booted from reset and joined over their serial link (tools/dspxr_link.py).

    make test-xr60-link

What it shares with the other models is in test_benches_factory_only.py, benches "xr60" and "xr60-lead-acid". Needs both proprietary images and
Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
import dsp18k_link                                                                      # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import dspxr_link as D                                                                  # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "XR 60: ARM + DSP link", os.path.basename(D.KNOWN_ARM)
on_grid = scenario(bench.BENCHES["xr60-lead-acid"])
with_battery = scenario(bench.BENCHES["xr60"])
W016, W020, W026 = 1 << 16, 1 << 20, 1 << 26


def faults(k):
    e0, e1, w0, w1 = k.read(4, 60, 4)
    return e1 << 16 | e0, w1 << 16 | w0


def near(got, want, percent):
    return abs(got - want) <= want * percent / 100


def needs_images():
    if L.available(*D.LinkXr.IMAGES):
        raise Skip(L.available(*D.LinkXr.IMAGES))


def test_dsp_boots_and_sends_telemetry():
    """The DSP alone, with nothing on its serial input: frames of 40 bytes, 0x44 first, the block's number 0 to 7 in byte 8."""
    needs_images()
    d = D.DspXr()
    d.run(3000)
    sent = bytes(b for _, b in d.tx)
    blocks = {sent[i + 8] for i in range(len(sent) - 39) if sent[i] == 0x44 and dsp18k_link.crc(sent[i:i + 38]) == sent[i + 38:i + 40][::-1]}
    assert blocks == set(range(8)), blocks


def test_dsp_version_reaches_modbus_only_over_the_link():
    needs_images()
    got = []
    for wire in True, False:
        k = D.LinkXr(to_arm=wire)
        k.run(3000)
        got.append(k.read(3, 10)[0] & 0xFF)
    assert got == [0x09, 0], got


@on_grid
def test_charges_with_the_power_set(k):
    """HR 66 = 2 kW from the grid, on top of the house load."""
    assert k.write(66, 20)
    k.run(12000)
    (charge, discharge), (rectifier, _), (export, taken) = k.read(4, 10, 2), k.read(4, 17, 2), k.read(4, 26, 2)
    assert k.read(4, 0)[0] == 0x20 and discharge == export == 0, (k.read(4, 0), discharge, export)
    assert near(rectifier, 2000, 5) and near(taken, 2500, 5) and near(charge, -k.dsp.watts, 3), (rectifier, taken, charge, k.dsp.watts)
    assert faults(k) == (0, 0), faults(k)
    return rectifier, charge


@on_grid
def test_self_use_covers_the_house(k):
    """AC charge off: the DSP tests its two relays, then the battery gives what the clamps on the grid line ask for."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8480)
    k.dsp.load = 2000
    assert k.until(lambda: k.dsp.watts > 1900, 60000, 100) is not None, (k.mode, k.dsp.watts)
    k.run(6000)
    export, taken = k.read(4, 26, 2)
    out, battery = k.read(4, 16)[0], k.read(4, 11)[0]
    assert k.read(4, 0)[0] == 0x10 and export < 80 and taken < 80, (k.read(4, 0), export, taken)
    assert near(out, 2000, 6) and near(battery, k.dsp.watts, 8), (out, battery, k.dsp.watts)
    assert faults(k) == (0, 0), faults(k)
    return out, battery, round(k.dsp.watts)


@on_grid
def test_outage_leaves_a_short_gap(k):
    d = k.dsp
    d.grid = 0
    opened = k.until(lambda: not d.bypass, 200, 1)
    started = k.until(lambda: d.switching, 200, 1)
    assert opened is not None and started is not None and opened + started < 60, (opened, started)
    return opened, started


@on_grid
def test_off_grid_output_and_load(k):
    """120 V on each leg at 60 Hz, and the load's power on both sides of the inverter."""
    k.dsp.grid, k.dsp.load = 0, 1000
    assert k.until(lambda: k.mode == "off grid", 3000, 20) is not None, k.mode
    k.run(4000)
    got = {}
    for watts in 1000, 4000, 8000:
        k.dsp.load = watts
        k.run(5000)
        r = k.reading()
        assert near(r["l1"], 120, 2) and near(r["l2"], 120, 2), r
        out, battery = k.read(4, 24)[0], k.read(4, 11)[0]
        assert near(out, watts, 4) and near(battery, k.dsp.watts, 6) and battery > out, (watts, out, battery, k.dsp.watts)
        got[watts] = out, battery
    assert faults(k) == (0, W016), faults(k)                                            # no grid
    return got


def sun(k, amps, volts=400):
    """Three equal strings: `volts` open, `amps` shorted."""
    d = k.dsp
    d.sun1 = d.sun2 = d.sun3 = amps
    d.pv1 = d.pv2 = d.pv3 = volts


@on_grid
def test_pv_feeds_the_house(k):
    """Three strings, after the insulation test; the MPPT finds most of what they have (3 x 400 V x 6 A x about 0.8)."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)
    k.dsp.load = 4000
    sun(k, 6)
    assert k.until(lambda: sum(k.read(4, 7, 3)) > 4000, 60000, 500) is not None, (k.read(4, 7, 3), faults(k))
    got = k.read(4, 7, 3)
    assert min(got) > 1000 and faults(k) == (0, 0), (got, faults(k))
    return got


@on_grid
def test_pv_insulation_is_tested_first(k):
    """GPIO93 and 92 tie one side of the PV to earth, then the other. Under 500 in the DSP's unit, five times in a row, is W020, and the PV stays off."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)                             # bit 12: the test is on
    k.dsp.insulation = 300
    sun(k, 6)
    took = k.until(lambda: faults(k)[1] & W020, 60000, 200)
    assert took is not None and sum(k.read(4, 7, 3)) == 0, (faults(k), k.read(4, 7, 3))
    return took


@on_grid
def test_pv_with_just_enough_insulation(k):
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)
    k.dsp.insulation = 700
    sun(k, 6)
    took = k.until(lambda: sum(k.read(4, 7, 3)) > 1500, 60000, 200)
    assert took is not None and faults(k) == (0, 0), (faults(k), k.read(4, 7, 3))
    return took


def low_battery(k, skip):
    """Off grid with the battery just under HR 100. Returns the ms from there to the warning, skipped ones included."""
    k.dsp.grid = 0
    k.run(2000)
    low = k.read(3, 100)[0] / 10 - 0.5
    while k.dsp.battery > low:
        k.dsp.battery = max(k.dsp.battery - 0.6, low)
        k.run(100)
    start = k.ms
    if skip:
        k.skip(skip)
    assert k.until(lambda: faults(k)[1] & W026, 105000 - skip * 1000, 100) is not None, faults(k)
    took = k.ms - start + skip * 1000
    assert 97000 < took < 102000, took
    assert k.until(lambda: not k.dsp.switching, 2000, 20) is not None, k.mode
    return took


@on_grid
def test_low_battery_stops_after_100_s(k):
    return low_battery(k, 90)


@on_grid
def test_low_battery_without_skipping(k):
    """The same, to show that skip() is right."""
    return low_battery(k, 0)


@with_battery
def test_battery_values_reach_modbus(k):
    """What the battery sends on CAN: charge level and health, its limits, capacity, highest and lowest cell."""
    k.bms.board.set(soc=63)
    k.run(3000)
    soc = k.read(4, 5)[0]
    assert (soc & 0xFF, soc >> 8) == (63, 98), hex(soc)
    assert k.read(4, 81, 4) == [1400, 2000, 1120, 900], k.read(4, 81, 4)                # charge and discharge 0.1 A, charge to and stop at 0.1 V
    assert k.read(4, 97) == [280] and k.read(4, 101, 2) == [3250, 3250], (k.read(4, 97), k.read(4, 101, 2))


def pulled_cable(k, skip, want):
    """Returns the ms from the pulled cable to W000, skipped ones included. `want` is when it has to come, in s."""
    k.can, start = False, k.ms
    k.run(2000)
    skipped = round(k.skip_silence(skip) * 1000) if skip else 0
    assert skipped == skip * 1000, skipped
    assert k.until(lambda: faults(k)[1] & 1, 80000 - skipped, 20) is not None, faults(k)
    took = k.ms - start + skipped
    assert abs(took - want * 1000) < 500, took
    k.run(1000)
    assert k.read(4, 5)[0] & 0xFF == 0, k.read(4, 5)
    k.can = True
    assert k.until(lambda: faults(k)[1] & 1 == 0 and k.read(4, 5)[0] & 0xFF, 5000, 100) is not None, (faults(k), k.read(4, 5))
    return took


@with_battery
def test_pulled_battery_cable_warns(k):
    """Brand 3, the unit's own: after 60 s W000, and the charge level is 0. With brand 0 App 07 stays silent (test_regressions)."""
    return pulled_cable(k, 55, 60)


@with_battery
def test_pulled_battery_cable_without_skipping(k):
    """The control for LinkXr.skip_silence(): the same minute, really waited for."""
    return pulled_cable(k, 0, 60)


@scenario(bench.BENCHES["xr60"].but(arm="06", dsp="08", brand="0"))
def test_pulled_battery_cable_app_06(k):
    """App 06 goes on to look for the battery on RS-485 when the 60 s are over, and warns 10 s later."""
    return pulled_cable(k, 55, 70.3)


@scenario(bench.BENCHES["xr60"].but(arm="06", dsp="08", brand="0"))
def test_pulled_battery_cable_app_06_without_skipping(k):
    return pulled_cable(k, 0, 70.3)


@on_grid
def test_factory_quirk_a_silent_safety_cpu_goes_unnoticed(k):
    """The 18kPV stops with E017 in under 2 s. Here the DSP counts the silence in one word (0x11ebc) and compares another (0x11ebb), which nothing
    counts up: no fault, and it goes on with the last temperatures. DSP 08 and 0B neither."""
    before = k.read(4, 64, 3)
    k.dsp.peer, k.dsp.temp1, k.dsp.temp2, k.dsp.temp3 = 0, 70, 70, 70
    k.run(30000)
    assert faults(k) == (0, 0) and k.mode == "on grid" and k.dsp.switching, (faults(k), k.mode)
    assert k.read(4, 64, 3) == before, (before, k.read(4, 64, 3))
    k.dsp.peer = 200
    k.run(5000)
    assert max(k.read(4, 64, 3)) == 70, k.read(4, 64, 3)                                # the control: once it talks again, they arrive
    return before


if __name__ == "__main__":
    scenarios.main(__name__)
