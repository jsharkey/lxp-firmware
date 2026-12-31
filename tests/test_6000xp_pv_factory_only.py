#!/usr/bin/env python3
"""The 6000XP's PV controller (CBAA) running its own firmware: alone, and with the App and the DSP (tools/pv_sim.py, tools/dsp6k_link.py).

    make test-6000xp-pv

Two strings, 350 V and 300 V open and 12 A shorted, on a unit that is on grid with a lead-acid battery, which takes the power. The panels, the coils and
the DC bus are ours (docs/96, docs/100); when to start, how much to take and when to stop is the firmware's. Skips without the images in ../lxp-factory.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
import dsp6k_link as D                                                                  # noqa: E402
import pv_sim as P                                                                      # noqa: E402
import scenarios                                                                        # noqa: E402
from modbus_wire import crc                                                             # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "6000XP: ARM + DSP + PV controller", os.path.basename(P.PV_IMAGE or "")
VERSIONS = "16", "17", "18", "19", "1A", "1C", "1E"
on_grid = scenario(D.on_grid, cls=D.Link6k)
VOLTS = 350, 300
BEST = [0.855 * v * 12 * (1 - math.exp(-2.9)) for v in VOLTS]                           # W; the panel's curve is in pv_sim_native.c
E017, E024, E025, W013, W020 = 1 << 17, 1 << 24, 1 << 25, 1 << 13, 1 << 20


def faults(k):
    e0, e1, w0, w1 = k.read(4, 60, 4)
    return e1 << 16 | e0, w1 << 16 | w0


def sun(k):
    """The sun rises. Returns the ms until the strings deliver."""
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    k.pv.pv1, k.pv.pv2 = VOLTS
    took = k.until(lambda: min(k.pv.watts) > 300 and k.mode == "on grid, PV", 20000, 50)
    assert took is not None, (k.mode, k.pv.watts, faults(k))
    k.run(3000)
    return took


def test_every_version_boots_and_answers():
    """Alone, before anyone asks: 50-byte frames ten times a second, with a good CRC, the model CBAA and the version in the file's name."""
    if P.available():
        raise Skip(P.available())
    for version in VERSIONS:
        path = P.image(version)
        if not path:
            raise Skip("no CBAA-%s" % version)
        p = P.PvSim(path)
        said = b"".join(p.step(100) for _ in range(20))
        frames = [said[i:i + 50] for i in range(0, len(said) - 49, 50)]
        assert 15 <= len(frames) <= 20 and p.state.overruns == p.resets == 0, (version, len(frames))
        assert all(f[:4] == b"\x4d\x01\x00\x2c" and crc(f[:48]) == f[:47:-1] for f in frames), version
        names = {f[21:26] for f in frames if f[20] == 0}
        assert names == {b"CBAA" + bytes.fromhex(version)}, (version, names)


@on_grid
def test_version_and_strings_reach_modbus(k):
    """HR 9 low byte, and IR 1 to 3 within half a volt of the voltages at its inputs. Without sun it stays off."""
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    assert k.read(3, 9)[0] & 0xFF == 0x1C and k.mode == "on grid" and faults(k) == (0, 0), (k.read(3, 9), k.mode, faults(k))
    k.pv.pv1, k.pv.pv2 = 90, 75                                                         # too little to start: it wants 120 V
    k.run(8000)
    ir = k.read(4, 1, 3)
    assert all(abs(a - b) <= 50 for a, b in zip(ir, (900, 750, 10 * k.dsp.bus))) and k.mode == "on grid" and k.pv.watts == [0, 0], (ir, k.mode)


@on_grid
def test_strings_deliver_their_best(k):
    """Soft start, then the search for the best point: at least 85 % of what each string can give within half a minute, and never more. No fault. The DSP
    has its own idea of the power, and it is right too: IR 7 and 8."""
    took = sun(k)
    k.run(25000)
    share = []
    for _ in range(20):
        k.run(100)
        share.append([w / b for w, b in zip(k.pv.watts, BEST)])
    assert all(0.85 < x < 1.01 for y in share for x in y), (share[0], share[-1])
    ir = k.read(4, 7, 2)
    assert all(abs(a / b - 1) < 0.08 for a, b in zip(ir, k.pv.watts)), (ir, k.pv.watts)
    assert faults(k) == (0, 0) and k.dsp.bypass, (faults(k), k.dsp.bus)
    return took, [round(min(x) * 100) for x in zip(*share)]


@on_grid
def test_bus_voltage_limits_the_power(k):
    """The battery may only have 20 A (HR 101), 1 kW. The bus rises until the PV controller holds back: that is how it learns what is wanted."""
    assert k.write(101, 20)
    sun(k)
    k.run(8000)
    got = []
    for _ in range(30):
        k.run(50)
        got.append((k.dsp.bus, sum(k.pv.watts)))
        assert abs(got[-1][0] - k.pv.state.asked - 10) < 5, (got[-1], k.pv.state.asked)
    assert abs(sum(w for _, w in got) / len(got) - 1040) < 60 and abs(k.dsp.watts + 1040) < 40, (got, k.dsp.watts)
    assert abs(k.read(4, 3)[0] - 10 * k.dsp.bus) < 50 and faults(k) == (0, 0), (k.read(4, 3), k.dsp.bus)


@on_grid
def test_outage_with_sun(k):
    """The strings go on while the unit goes off grid. The App then asks for a bus about 20 V lower and the controller follows. Then the grid returns."""
    k.dsp.load = 3000
    sun(k)
    asked = k.pv.state.asked
    k.dsp.grid = 0
    assert k.until(lambda: not k.dsp.bypass, 100, 2) is not None
    low = []
    for _ in range(80):
        k.run(50)
        low.append(sum(k.pv.watts))
    assert k.mode == "off grid, PV" and faults(k) == (0, 0) and k.dsp.switching, (k.mode, faults(k))
    assert min(low) > 1000 and 15 < asked - k.pv.state.asked < 25, (min(low), asked, k.pv.state.asked, k.dsp.bus)
    k.dsp.grid = 240
    assert k.until(lambda: k.dsp.bypass and k.mode == "on grid, PV", 20000, 50) is not None, k.mode
    k.run(3000)
    assert sum(k.pv.watts) > 2500 and abs(k.pv.state.asked - asked) < 5, (k.pv.watts, k.pv.state.asked)
    return round(min(low))


@on_grid
def test_rapid_shutdown_stops_the_strings(k):
    """The button is on the App; the order to stop goes over its serial link to the PV controller. Released, everything comes back."""
    sun(k)
    k.press()
    took = k.until(lambda: max(k.pv.watts) < 1, k.HOLD, 2)
    assert took is not None, k.pv.watts
    k.run(3000)
    assert k.pv.watts == [0, 0] and not k.dsp.bypass and not k.dsp.switching, k.mode
    k.press(False)
    assert k.until(lambda: min(k.pv.watts) > 300, 40000, 100) is not None, (k.mode, faults(k))
    return took


@on_grid
def test_controller_stops_without_the_app(k):
    """Its cable is cut while it delivers. The App reports E017, and the controller stops on its own too."""
    sun(k)
    k.pv.plugged = False
    took = k.until(lambda: k.pv.watts == [0, 0], 12000, 20)
    assert took is not None and took > 3000, took
    assert k.until(lambda: faults(k)[0] == E017, 12000, 100) is not None, faults(k)
    k.pv.plugged = True
    assert k.until(lambda: min(k.pv.watts) > 300 and faults(k) == (0, 0), 40000, 100) is not None, (k.mode, faults(k))
    return took


@on_grid
def test_overheating_is_e025(k):
    """92 C at its first sensor: the strings stop, E025 and W013. Cool again, it goes on."""
    sun(k)
    k.pv.state.ntc[0] = 2000
    took = k.until(lambda: k.pv.watts == [0, 0], 5000, 20)
    assert took is not None and k.until(lambda: faults(k) == (E025, W013), 5000, 50) is not None, (took, faults(k))
    k.pv.state.ntc[0] = 3193
    assert k.until(lambda: min(k.pv.watts) > 300 and faults(k) == (0, 0), 40000, 100) is not None, (k.mode, faults(k))
    return took


@on_grid
def test_overcurrent_is_e024(k):
    """Its hardware says overcurrent in string 1 (PC13 low): the strings stop at once, E024 follows."""
    sun(k)
    k.pv.pin(P.GPIOC, 13, 0)
    took = k.until(lambda: k.pv.state.duty[0] == 0, 200, 2)
    assert took is not None and k.until(lambda: faults(k)[0] == E024, 8000, 50) is not None, (took, faults(k))
    return took


@on_grid
def test_insulation_check_before_the_start(k):
    """HR 21 bit 12. The DSP orders it in standby, the App passes it on, the PV controller measures: 60 kOhm stops the strings with W020."""
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    p = k.pv
    assert k.write(21, 0x1201)
    p.pv1, p.pv2 = VOLTS
    k.press()
    k.run(k.HOLD + 1000)
    p.state.insulation = 60
    k.press(False)
    assert k.until(lambda: p.out(P.GPIOB, 11), 40000, 50) is not None, "no test"          # the resistor on one side of the bus
    assert k.until(lambda: faults(k)[1] == W020, 60000, 200) is not None, faults(k)
    k.run(2000)
    assert max(p.watts) < 5 and k.read(4, 523)[0] >> 6 & 3 == 2, (p.watts, k.read(4, 523))


@on_grid
def test_good_insulation_starts(k):
    """The same with nothing wrong: the check passes (IR 523 bit 6), then the strings start."""
    if not isinstance(k.pv, P.PvSim):
        raise Skip(P.available())
    p = k.pv
    assert k.write(21, 0x1201)
    p.pv1, p.pv2 = VOLTS
    k.press()
    k.run(k.HOLD + 1000)
    k.press(False)
    assert k.until(lambda: p.out(P.GPIOB, 11), 40000, 50) is not None, "no test"
    assert k.until(lambda: min(p.watts) > 300, 40000, 100) is not None, (k.mode, faults(k))
    assert k.read(4, 523)[0] >> 6 & 3 == 1 and faults(k)[0] == 0, (k.read(4, 523), faults(k))


def _releases(arm, dsp, pv):
    """Versions from the same time, all three from the archive."""
    @scenario(bench.Bench(model="6000xp", batteries=0, arm=arm, dsp=dsp, pv=pv))
    def test(k):
        took = sun(k)
        assert faults(k) == (0, 0) and k.read(3, 9)[0] & 0xFF == int(pv, 16), (faults(k), k.read(3, 9))
        k.dsp.grid = 0
        k.run(3000)
        assert k.mode == "off grid, PV" and min(k.pv.watts) > 300, (k.mode, k.pv.watts)
        return took
    test.__doc__ = "%s / %s / %s: strings start on grid and go on in an outage." % (arm, dsp, pv)
    return test


test_releases_0A_16 = _releases("0A", "0A", "16")
test_releases_0C_18 = _releases("0C", "0E", "18")
test_releases_10_1A = _releases("10", "11", "1A")
test_releases_15_1E = _releases("15", "15", "1E")


if __name__ == "__main__":
    scenarios.main(__name__)
