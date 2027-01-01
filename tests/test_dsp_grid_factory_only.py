#!/usr/bin/env python3
"""When the factory 12000XP leaves the grid, and when it comes back: its ARM (ceaa-07xx) and DSP (CEAA-xx09) on a simulated grid.

    make test-dsp-grid

Each scenario starts on grid at 240 V, or off grid with @scenario(L.off_grid), in its own process, on a copy of one booted pair (tools/dsp_link.py: prebooted, forked).
The first run after a change to the tools or images boots it, about 20 seconds; after that only the scenarios take time.
To add one: a function that takes the link, changes link.dsp.grid / hz / battery or a holding register, and asserts, under @scenario().

Needs both proprietary images and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "12000XP on a simulated grid", os.path.basename(L.DSP_IMAGE)
SLOW_TRIP = range(195, 260)                     # ms from the change to open relays, for a limit that is passed but not by much


def leaves(k, limit):
    """ms until the bypass relays open, or None."""
    return k.until(lambda: not k.dsp.bypass, limit, 1)


def case(name, volts, hz, trips, boot=L.on_grid, setup=()):
    """Step the grid to volts and hz: the unit must leave it within SLOW_TRIP, or stay for 300 ms."""
    def f(k):
        for reg, v in setup:
            assert k.write(reg, v)
        if setup:
            k.run(2000)                                                                 # until the ARM has sent it: up to 1.5 s for HR 146
        d = k.dsp
        assert k.mode == "on grid" and d.bypass, k.mode
        d.grid, d.hz = volts, hz
        t = leaves(k, 300)
        assert (t in SLOW_TRIP) if trips else (t is None), "left the grid after %s ms, reading %s" % (t, k.reading())
    f.__name__ = "test_" + name
    globals()[f.__name__] = scenario(boot)(f)


#    name                             V     Hz    trips
case("90V_limit_holds_at_95V",        95,   60,   False)
case("90V_limit_trips_at_85V",        85,   60,   True)
case("280V_limit_holds_at_278V",      278,  60,   False)
case("280V_limit_trips_at_284V",      284,  60,   True)
case("55Hz_limit_holds_at_55_3Hz",    240,  55.3, False)
case("55Hz_limit_trips_at_54_7Hz",    240,  54.7, True)
case("65Hz_limit_holds_at_64_7Hz",    240,  64.7, False)
case("65Hz_limit_trips_at_65_3Hz",    240,  65.3, True)
# HR 146 = 1 (UPS input range) raises the low limit to 170 V
case("hr146_170V_limit_holds_at_175V", 175, 60,   False, setup=[(146, 1)])
case("hr146_170V_limit_trips_at_165V", 165, 60,   True, setup=[(146, 1)])
# HR 91 = 50 moves the window to 40-55 Hz
case("hr91_50Hz_holds_at_54_7Hz",     240,  54.7, False, L.on_grid_50)
case("hr91_50Hz_trips_at_55_3Hz",     240,  55.3, True, L.on_grid_50)


@scenario()
def test_measurements_reach_modbus(k):
    before = k.dsp.missed
    k.dsp.grid, k.dsp.hz, k.dsp.battery = 230.0, 59.5, 50.0
    k.run(3000)                                                                         # DSP version 8 takes 2.2 s for the battery
    r = k.reading()
    for name, want, tol in (("grid", 230, 1), ("l1", 115, 1), ("l2", 115, 1), ("output", 230, 2), ("battery", 50, 0.15), ("hz", 59.5, 0.02)):
        assert abs(r[name] - want) <= tol, (name, r)
    ir = k.read(4, 0, 16)
    assert abs(ir[4] - 500) <= 2 and abs(ir[12] - 2300) <= 10 and abs(ir[15] - 5950) <= 2, ir
    assert k.dsp.missed == before, k.dsp.missed


@scenario()
def test_outage_switches_to_battery(k):
    """0 V: the relays open within a cycle, and the inverter makes the output from the battery at HR 90's voltage."""
    d = k.dsp
    want = k.read(3, 90)[0]
    d.grid = 0
    t = leaves(k, 100)
    assert t is not None and t <= 17, t
    k.run(1500)
    r = k.reading()
    assert k.mode == "off grid" and not d.bypass, k.mode
    assert abs(r["output"] - want) < 5 and r["grid"] < 5, (want, r)


@scenario()
def test_short_dip_rides_through(k):
    """85 V is below the 90 V limit, but only for 100 ms."""
    k.dsp.grid = 85
    assert leaves(k, 100) is None
    k.dsp.grid = 240
    assert leaves(k, 300) is None


@scenario()
def test_battery_first_leaves_a_good_grid(k):
    """Ending AC First (HR 153 = 0) moves the load to the battery while the grid is fine."""
    assert k.write(153, 0)
    assert leaves(k, 4000) is not None
    k.run(1000)
    assert k.mode == "off grid" and abs(k.reading()["grid"] - 240) < 2, (k.mode, k.reading())


@scenario()
def test_grid_return(k):
    """After a 0.5 s outage the DSP checks the grid, syncs to it and closes the relays within a second."""
    d = k.dsp
    d.grid = 0
    k.run(500)
    assert d.switching and not d.bypass
    d.grid = 240
    t = k.until(lambda: k.mode == "on grid" and d.bypass, 2000, 10)
    assert t and 300 < t < 1000, t


@scenario(L.off_grid)
def test_grid_return_after_3s(k):
    """The same after a longer outage."""
    d = k.dsp
    assert k.mode == "off grid", k.mode
    d.grid = 240
    t = k.until(lambda: k.mode == "on grid" and d.bypass, 2000, 10)
    assert t and 300 < t < 1000, t


def comes_back(name, boot, trip, volts, hz, back):
    """Off grid by an outage (trip None) or by tripping on (V, Hz): is a grid of volts and hz taken?"""
    def f(k):
        d = k.dsp
        if trip:
            d.grid, d.hz = trip
            assert leaves(k, 300) is not None
            k.run(600)
        assert k.mode == "off grid", k.mode
        d.grid, d.hz = volts, hz
        t = k.until(lambda: d.bypass, 1200, 5)
        assert (t is not None) == back, "back on grid after %s ms, reading %s" % (t, k.reading())
    f.__name__ = "test_" + name
    globals()[f.__name__] = scenario(boot)(f)


# after an outage the trip limits decide; after a voltage trip a tighter 100-270 V
comes_back("outage_then_88V_stays_off",  L.off_grid, None,      88,  60, False)
comes_back("outage_then_95V_returns",    L.off_grid, None,      95,  60, True)
comes_back("outage_then_275V_returns",   L.off_grid, None,      275, 60, True)
comes_back("low_trip_then_95V_stays_off", L.on_grid, (85, 60),  95,  60, False)
comes_back("low_trip_then_105V_returns", L.on_grid,  (85, 60),  105, 60, True)
comes_back("high_trip_then_275V_stays_off", L.on_grid, (284, 60), 275, 60, False)
comes_back("high_trip_then_265V_returns", L.on_grid, (284, 60), 265, 60, True)


@scenario()
def test_300V_trips_at_once(k):
    """Far over the limit, the quarter-cycle waveform check acts within a cycle instead of after 0.2 s."""
    k.dsp.grid = 300
    t = leaves(k, 100)
    assert t is not None and t <= 17, t


@scenario()
def test_factory_quirk_50_to_60Hz_lowers_the_voltage_limit(k):
    """Changing the nominal frequency clears the waveform check's ring at once, but its length (24 samples at 50 Hz, 20 at 60 Hz) only at
    the next zero crossing.  Late enough in a cycle, samples 20-23 are filled by then and stay in the sum: it trips at 258 V, not
    287 V, until a trip clears it.  The bit is set straight in the DSP to choose the moment."""
    if L.DSP_IMAGE != L.KNOWN_DSP:
        raise Skip("looks into the memory of " + os.path.basename(L.KNOWN_DSP))
    d = k.dsp
    mode, length, ring, phase = 0xADC3, 0xAEB8, 0xB024, 0xAE91
    d.w(mode, d.r(mode) & ~8)
    d.run(300)
    assert d.r(length) == 24
    while d.r(phase) != 106:
        d.passes_(1)
    d.w(mode, d.r(mode) | 8)
    k.run(300)
    assert d.r(length) == 20 and all(d.r(ring, 24)[20:]) and d.bypass
    d.grid = 258
    t = leaves(k, 100)
    assert t is not None, "holds 258 V"
    d.grid = 240
    assert k.until(lambda: d.bypass, 7000, 5) is not None
    k.run(300)
    d.grid = 258
    assert leaves(k, 400) is None, "still trips at 258 V after the first trip"


@scenario()
def test_factory_quirk_no_lead_acid_charging_above_58_4V(k):
    """HR 99 (charge voltage) takes up to 59.0 V, but the DSP forbids charging from 58.4 V on, whatever the target (docs/31 Q141).
    Read from IR 14: bit 6 battery voltage high, bit 12 charging allowed."""
    assert k.write(99, 590)
    for volts, allowed in ((58.2, True), (58.6, False), (58.2, True)):
        k.dsp.battery = volts
        k.run(6000)
        ir4, status = k.read(4, 4)[0], k.read(4, 14)[0]
        assert abs(ir4 - volts * 10) <= 1, ir4
        assert (bool(status >> 12 & 1), bool(status >> 6 & 1)) == (allowed, not allowed), "%.1f V: IR 14 = %#06x" % (volts, status)


def warns_of_frequency(k):
    """W018, IR 63 bit 2."""
    return bool(k.read(4, 63)[0] & 4)


@scenario()
def test_frequency_warning_when_a_good_grid_drifts(k):
    """The control for the next test: 60 Hz, then 50 Hz without a gap."""
    k.dsp.hz = 50
    assert k.until(lambda: warns_of_frequency(k), 5000, 100) is not None


@scenario(L.off_grid)
def test_factory_quirk_no_frequency_warning_for_a_source_wrong_from_the_start(k):
    """A 50 Hz grid that appears after an outage, with 60 Hz set, is refused, but W018 never comes (docs/31 Q143)."""
    k.dsp.grid, k.dsp.hz = 240, 50
    assert k.until(lambda: warns_of_frequency(k) or k.dsp.bypass, 8000, 100) is None
    r = k.reading()
    assert abs(r["grid"] - 240) < 2 and abs(r["hz"] - 50) < 0.1, r                       # it does measure it
    assert k.mode == "off grid", k.mode


# Rapid shutdown (RSD): the button opens the contact at the ARM's PD8, high = not pressed.  The ARM waits about 0.2 s, warns W006 and tells
# the DSP.  The model's DC bus is a fixed voltage, so that the unit also drains the bus isn't tested.
def press(k, down=True):
    k.arm.sim.set_input("PD8", 0 if down else 1)


def is_off(k):
    """Nothing reaches the output: relays open, bridge off, its output pins low, no voltage."""
    d = k.dsp
    return not d.feeding and not d.r(0x7F01) & 0x4E00 and not d.r(0x7F08) & 0x100 and abs(d.out1) + abs(d.out2) < 1


def rsd_disconnects(k):
    assert not is_off(k)
    press(k)
    t = k.until(lambda: is_off(k), 600, 2)
    assert t is not None, "still on after 600 ms: %s" % k.mode
    for _ in range(140):
        k.run(20)
        assert is_off(k), "on again with the button still pressed"
    assert k.mode == "standby", k.mode
    assert k.read(4, 62)[0] & 1 << 6, "no W006"
    # state standby, output 0 V: on battery IR 20 keeps the old voltage for about 2.5 s
    assert (k.read(4, 0)[0], k.read(4, 20)[0]) == (0, 0), (k.read(4, 0), k.read(4, 20))


@scenario()
def test_rsd_on_grid_disconnects(k):
    rsd_disconnects(k)
    press(k, False)
    assert k.until(lambda: k.mode == "on grid" and k.dsp.bypass, 4000, 10) is not None, "doesn't come back after release"
    assert not k.read(4, 62)[0] & 1 << 6, "W006 stays"


@scenario(L.off_grid)
def test_rsd_on_battery_disconnects(k):
    assert k.mode == "off grid", k.mode
    rsd_disconnects(k)


@scenario()
def test_rsd_holds_when_the_grid_returns(k):
    press(k)
    k.run(800)
    k.dsp.grid = 0
    k.run(500)
    assert is_off(k)
    k.dsp.grid = 240
    assert k.until(lambda: not is_off(k), 3000, 5) is None, "reconnected with the button still pressed"


@scenario()
def test_rsd_ignores_a_100ms_press(k):
    press(k)
    k.run(100)
    press(k, False)
    assert k.until(lambda: not k.dsp.bypass, 1000, 2) is None
    assert k.mode == "on grid", k.mode


@scenario()
def test_rsd_disabled_by_hr179_bit_14(k):
    assert k.write(179, k.read(3, 179)[0] | 1 << 14)
    press(k)
    assert k.until(lambda: not k.dsp.bypass, 2500, 5) is None
    assert k.mode == "on grid", k.mode
    assert not k.read(4, 62)[0] & 1 << 6


# The serial link between ARM and DSP, cut in one direction: to_dsp or to_arm.  Each side misses the other in its own way.
def faults(k):
    lo, hi = k.read(4, 60, 2)
    return {i for i in range(32) if (hi << 16 | lo) >> i & 1}


@scenario(L.off_grid)
def test_link_to_dsp_lost_on_battery(k):
    """The DSP stops the output within 0.6 s and reports E018.  About 9.5 s after the ARM is heard again it restarts by itself."""
    d = k.dsp
    k.to_dsp = False
    t = k.until(lambda: is_off(k), 1000, 5)
    assert t and 200 < t < 600, t
    k.run(500)
    assert k.mode == "fault" and faults(k) == {18}, (k.mode, faults(k))
    k.to_dsp = True
    k.run(5000)
    assert is_off(k) and faults(k) == {18}, "back too soon"
    t = k.until(lambda: k.mode == "off grid", 7000, 50)
    k.run(500)
    assert t and not is_off(k) and not faults(k), (t, k.mode, faults(k))


@scenario()
def test_link_to_dsp_lost_on_grid_keeps_the_relays_closed(k):
    """The same loss on grid: E018 and state 0x11 (fault), but the grid still feeds the output.  It recovers in the same time."""
    d = k.dsp
    k.to_dsp = False
    t = k.until(lambda: k.mode == "fault, on grid", 1000, 5)
    assert t and 200 < t < 1000, t                                                       # IR 0 is up to 0.5 s behind
    k.run(1000)
    assert d.bypass and abs(k.reading()["output"] - 240) < 2 and faults(k) == {18}, (k.mode, k.reading(), faults(k))
    k.to_dsp = True
    t = k.until(lambda: k.mode == "on grid", 12000, 50)
    k.run(500)
    assert t and t > 5000 and d.bypass and not faults(k), (t, k.mode, faults(k))


@scenario(L.off_grid)
def test_link_to_dsp_rides_through_150ms(k):
    k.to_dsp = False
    k.run(150)
    k.to_dsp = True
    assert k.until(lambda: not k.dsp.feeding, 1000, 5) is None


def garble(k, every):
    """Flip a bit in every so many bytes the ARM sends."""
    send, n = k.dsp.send, 0

    def bad(data):
        nonlocal n
        out = []
        for b in data:
            n += 1
            out.append(b ^ (n % every == 0))
        send(out)
    k.dsp.send = bad


@scenario(L.off_grid)
def test_garbled_frames_count_as_silence(k):
    """One bad bit in every 43 bytes, so in every 71-byte frame: the CRC refuses them all and the output stops as if nothing came."""
    garble(k, 43)
    t = k.until(lambda: is_off(k), 1500, 5)
    assert t and 200 < t < 700, t


@scenario(L.off_grid)
def test_some_garbled_frames_are_ridden_through(k):
    """The control: a bad bit in every 200 bytes spoils about one frame in three."""
    garble(k, 200)
    assert k.until(lambda: not k.dsp.feeding, 2500, 5) is None


@scenario(L.off_grid)
def test_link_to_arm_lost_on_battery(k):
    """The ARM waits 5 s, serving its last values all the while, then reports E000 and stops the DSP.  Both recover about 4 s after the link."""
    d = k.dsp
    k.to_arm = False
    k.run(4000)
    assert not is_off(k) and not faults(k), faults(k)
    before, d.battery = k.read(4, 4), 50
    k.run(300)
    assert k.read(4, 4) == before and abs(before[0] - 520) <= 2, (before, k.read(4, 4))
    t = k.until(lambda: is_off(k), 2000, 20)
    assert t is not None and faults(k) == {0}, (t, faults(k))
    k.to_arm = True
    t = k.until(lambda: k.dsp.feeding, 8000, 50)
    k.run(500)
    assert t and k.mode == "off grid" and not faults(k) and abs(k.read(4, 4)[0] - 500) <= 2, (t, k.mode, faults(k), k.read(4, 4))


def _returns(k, **how):
    k.dsp.grid = 0
    k.run(2500)
    return k.grid_returns(**how)


@scenario()
def test_output_turns_into_phase_before_the_grid_takes_over(k):
    """Wherever the grid is when it returns, the inverter first turns its output to it. Within 30 degrees the relays close."""
    got = L.forked(k, {str(a): lambda k, a=a: _returns(k, angle=a) for a in (0, 90, 180, 270)})
    assert not any(e for _, _, e in got.values()), got
    got = {a: (ms, round(phase)) for a, (_, (ms, phase), _) in got.items()}
    assert all(abs(phase) < 30 for _, phase in got.values()) and got["180"][0] > got["0"][0] + 300, got
    return got


@scenario()
def test_factory_quirk_without_the_arm_the_grid_takes_over_out_of_phase(k):
    """docs/31 Q148"""
    ms, phase = _returns(k, angle=180, hears=False)
    assert ms < 700 and abs(phase) > 150, (ms, phase)
    return ms, round(phase)


if __name__ == "__main__":
    scenarios.main(__name__)
