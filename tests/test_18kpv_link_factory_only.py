#!/usr/bin/env python3
"""The factory 18kPV ARM (App 1B) and DSP (1C), both booted from reset and joined over their serial link (tools/dsp18k_link.py).

    make test-18kpv-link

What it shares with the 12000XP is in test_benches_factory_only.py, bench "18kpv". Needs both proprietary images and Unicorn with the C28x core
(tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp18k_link as D                                                                 # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "18kPV: ARM + DSP link", os.path.basename(D.KNOWN_ARM)
on_grid = scenario(D.on_grid, cls=D.Link18k)
W007, W009, W016, W026, E017 = 1 << 7, 1 << 9, 1 << 16, 1 << 26, 1 << 17


def faults(k):
    e0, e1, w0, w1 = k.read(4, 60, 4)
    return e1 << 16 | e0, w1 << 16 | w0


def near(got, want, percent):
    return abs(got - want) <= want * percent / 100


def off_grid(k, load):
    k.dsp.grid, k.dsp.load = 0, load
    assert k.until(lambda: k.mode == "off grid", 3000, 20) is not None, k.mode
    k.run(4000)


def test_dsp_boots_and_sends_telemetry():
    """The DSP alone, with nothing on its serial input: frames of 40 bytes, 0x44 first, the block's number 0 to 7 in byte 8."""
    if L.available(*D.Link18k.IMAGES):
        raise Skip(L.available(*D.Link18k.IMAGES))
    d = D.Dsp18k()
    d.run(3000)
    sent = bytes(b for _, b in d.tx)
    blocks = {sent[i + 8] for i in range(len(sent) - 39) if sent[i] == 0x44 and D.crc(sent[i:i + 38]) == sent[i + 38:i + 40][::-1]}
    assert blocks == set(range(8)), blocks


def test_dsp_version_reaches_modbus_only_over_the_link():
    if L.available(*D.Link18k.IMAGES):
        raise Skip(L.available(*D.Link18k.IMAGES))
    got = []
    for wire in True, False:
        k = D.Link18k(to_arm=wire)
        k.run(3000)
        got.append(k.read(3, 10)[0] & 0xFF)
    assert got == [0x1C, 0], got


@on_grid
def test_charges_from_the_grid(k):
    """AC charge all day: Modbus agrees with what the battery takes. The power rises by about 200 W a second."""
    assert k.until(lambda: k.dsp.watts < -3000, 25000, 200) is not None, k.dsp.watts
    charge, discharge = k.read(4, 10, 2)
    assert k.read(4, 0)[0] == 0x20 and discharge == 0 and charge > 2000, (k.read(4, 0), charge, discharge)
    assert near(charge, -k.dsp.watts, 10), (charge, k.dsp.watts)
    assert faults(k) == (0, 0), faults(k)
    return charge


@on_grid
def test_outage_leaves_a_short_gap(k):
    d = k.dsp
    d.grid = 0
    opened = k.until(lambda: not d.bypass, 200, 1)
    started = k.until(lambda: d.switching, 200, 1)
    assert opened is not None and started is not None, (opened, started)
    assert opened + started < 60, (opened, started)
    return opened, started


@on_grid
def test_off_grid_output_and_load(k):
    """120 V on each leg at 60 Hz, and the load's power on both sides of the inverter."""
    off_grid(k, 1000)
    got = {}
    for watts in 1000, 3000, 6000:
        k.dsp.load = watts
        k.run(5000)
        r = k.reading()
        assert near(r["l1"], 120, 2) and near(r["l2"], 120, 2), r
        out, battery = k.read(4, 24)[0], k.read(4, 11)[0]
        assert near(out, watts, 4) and near(battery, k.dsp.watts, 6) and battery > out, (watts, out, battery, k.dsp.watts)
        got[watts] = out, battery
    assert faults(k) == (0, W016), faults(k)                                            # no grid
    return got


@on_grid
def test_new_battery_type_needs_a_restart(k):
    """HR 0 is refused while the unit runs. After a change in standby (HR 21 bit 9 off) the App tells the DSP not to run. Off and on again, it does."""
    on = k.read(3, 21)[0]
    assert not k.write(0, 0x9DC0), "accepted while running"
    assert k.write(21, on & ~0x200) and k.until(lambda: k.mode == "standby", 5000, 50) is not None, k.mode
    assert k.write(0, 0x9DC0)
    k.run(2000)
    assert k.write(21, on) and k.write(23, 5) and k.write(24, 5)
    k.run(15000)
    assert k.mode == "standby", k.mode
    k = k.restarted()
    assert k.until(lambda: k.mode == "on grid", 25000, 50) is not None, k.mode


@on_grid
def test_a_fan_that_turns_while_it_should_be_off_warns(k):
    k.arm.sim.set_input("PD13", 0)
    assert k.until(lambda: faults(k) == (0, W009), 12000, 100) is not None, faults(k)
    k.arm.sim.set_input("PD13", 1)
    assert k.until(lambda: faults(k) == (0, 0), 20000, 100) is not None, faults(k)


def low_battery(k, skip):
    """Off grid with the battery down to 39.5 V. Returns the ms from the first count of the DSP to the warning, skipped ones included."""
    k.dsp.grid = 0
    k.run(2000)
    while k.dsp.battery > 39.5:
        k.dsp.battery -= 0.3
        k.run(100)
    start = k.ms
    if skip:
        k.skip(skip)
    assert k.until(lambda: faults(k)[1] & W026, 105000 - skip * 1000, 100) is not None, faults(k)
    took = k.ms - start + skip * 1000
    assert k.until(lambda: not k.dsp.switching, 2000, 20) is not None and 97000 < took < 102000, took
    return took


@on_grid
def test_low_battery_stops_after_100_s(k):
    """6000 mains cycles since DSP 18; before, 100."""
    return low_battery(k, 90)


@on_grid
def test_low_battery_without_skipping(k):
    """The control for Link18k.skip(): the same, really waited for."""
    return low_battery(k, 0)


@on_grid
def test_a_silent_display_warns(k):
    """After 1000 polls, about 50 s."""
    k.panel.answer = lambda data: b"" * len(list(data))
    took = k.until(lambda: faults(k) == (0, W007), 60000, 200)
    assert took is not None, faults(k)
    del k.panel.answer
    assert k.until(lambda: faults(k) == (0, 0), 5000, 100) is not None, faults(k)
    return took


@on_grid
def test_a_silent_safety_cpu_is_a_fault(k):
    k.dsp.peer = 0
    """E017 and a stopped inverter. The grid relay stays closed."""
    assert k.until(lambda: faults(k)[0] & E017, 5000, 100) is not None, faults(k)
    k.run(1000)
    assert k.mode == "fault" and k.dsp.bypass and not k.dsp.switching, (k.mode, k.dsp.bypass, k.dsp.switching)


if __name__ == "__main__":
    scenarios.main(__name__)
