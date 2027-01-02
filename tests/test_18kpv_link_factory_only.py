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
import pv_headroom                                                                       # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "18kPV: ARM + DSP link", os.path.basename(D.KNOWN_ARM)
on_grid = scenario(D.on_grid, cls=D.Link18k)
W007, W009, W016, W020, W026, E017 = 1 << 7, 1 << 9, 1 << 16, 1 << 20, 1 << 26, 1 << 17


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
def test_charges_with_the_power_set(k):
    """HR 66 = 2 kW from the grid, on top of the house load. The bus stays at 400 V and Modbus agrees with what the battery takes."""
    assert k.write(66, 20)
    k.run(12000)
    (charge, discharge), (rectifier, _), (export, taken) = k.read(4, 10, 2), k.read(4, 17, 2), k.read(4, 26, 2)
    assert k.read(4, 0)[0] == 0x20 and discharge == export == 0, (k.read(4, 0), discharge, export)
    assert near(rectifier, 2000, 3) and near(taken, 2500, 4) and near(charge, -k.dsp.watts, 3), (rectifier, taken, charge, k.dsp.watts)
    assert 385 < k.dsp.bus < 415 and faults(k) == (0, 0), (k.dsp.bus, faults(k))
    return charge


@on_grid
def test_self_use_covers_the_house(k):
    """AC charge off: the battery gives what the clamps on the grid line ask for, and nothing goes in or out there."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8480)
    got = {}
    for load in 500, 2000:
        k.dsp.load = load
        assert k.until(lambda: k.dsp.watts > load * 0.95, 60000, 100) is not None, (load, k.dsp.watts)
        k.run(6000)
        export, taken = k.read(4, 26, 2)
        watts = []                                      # it swings by 20 W, around 487 at 500: the DSP leaves about 30 W to the grid
        for _ in range(50):
            k.run(100)
            watts.append(k.dsp.watts)
        mean = sum(watts) / len(watts)
        assert export < 60 and taken < 60 and abs(mean - load / 0.97) < 50, (load, export, taken, mean)
        got[load] = round(mean)
    return got


@on_grid
def test_buses_as_on_a_real_unit(k):
    """The two DC buses (IR 38 and 39) as a real FAAB-1B1C reports them: 399.8 V and 6.05 times the battery in standby, 394.6 to 395.1 V while the battery
    gives 0.7 to 3.5 kW. The bus isn't fitted to that, it is what the DSP does. The lower bus is, so it only shows that the model does what it should."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8480)
    k.dsp.load = 20
    k.run(30000)
    bus, lower = k.read(4, 38, 2)
    assert k.read(4, 0)[0] == 0 and 3985 < bus < 4010 and near(lower, 60.5 * k.dsp.battery, 1), (k.read(4, 0), bus, lower)
    k.dsp.load = 3000
    assert k.until(lambda: k.dsp.watts > 2950, 60000, 100) is not None, k.dsp.watts
    k.run(6000)
    loaded, sagged = k.read(4, 38, 2)
    assert 3930 < loaded < 3965 and near(sagged, 59.8 * k.dsp.battery, 1), (loaded, sagged)
    return bus, lower, loaded, sagged


def feed_in(k, **more):
    """Forced discharge and export on, AC charge off, and wait until 900 W come out. HR 103, the export limit, is 0 and stays so until export is on."""
    switches = k.read(3, 21)[0] & ~0x80 | 0x8400
    for reg, v in {21: switches, 103: 100, 82: 80, 83: 20, 84: 0, 85: 23 | 59 << 8}.items():
        assert k.write(reg, v), reg
    assert k.until(lambda: k.dsp.watts > 900, 40000, 100) is not None, (k.mode, k.read(4, 6), k.read(4, 21, 2))


@on_grid
def test_discharges_to_the_grid(k):
    """First the DSP tests its residual current sensor, then its two relays one by one. Then the power rises by about 140 W a second, up to HR 82."""
    d, seen = k.dsp, set()
    assert k.write(21, k.read(3, 21)[0] & ~0x80)
    assert k.until(lambda: not d.switching, 5000, 20) is not None
    for reg, v in {21: k.read(3, 21)[0] | 0x8400, 103: 100, 82: 80, 83: 20, 84: 0, 85: 23 | 59 << 8}.items():
        assert k.write(reg, v), reg
    while d.watts < 900:
        k.run(100)
        seen.add((d.r(0x7F11) >> 10 & 1, d.r(0x7F10) & 1))                              # GPIO90 and 64
        assert d.ms < 200000, (k.mode, k.read(4, 6), k.read(4, 21, 2))
    assert seen == {(0, 0), (1, 0), (0, 1), (1, 1)}, seen
    assert k.write(82, 20) and k.write(103, 100)
    k.run(14000)
    (charge, discharge), (out, _) = k.read(4, 10, 2), k.read(4, 16, 2)
    assert k.read(4, 0)[0] == 0x10 and charge == 0 and near(discharge, d.watts, 3), (k.read(4, 0), charge, discharge, d.watts)
    assert near(discharge, 2000, 4) and near(out, discharge * 0.97, 4), (discharge, out)     # HR 82 is what the battery gives
    assert faults(k) == (0, 0), faults(k)
    return discharge


@on_grid
def test_export_limit(k):
    """HR 103 = 2 kW, seen by the clamps on the grid line, with a house load that comes on top."""
    k.dsp.load = 1000
    feed_in(k)
    assert k.write(103, 20)
    k.run(18000)
    out, taken = k.read(4, 26, 2)
    last, battery = k.dsp.watts, k.read(4, 11)[0]
    assert near(out, 2000, 4) and taken == 0 and near(last * 0.97, 3000, 4) and near(battery, last, 5), (out, taken, battery, last)
    k.run(3000)
    assert near(k.dsp.watts, last, 2), (last, k.dsp.watts)
    return out


def leak(k, coil):
    """A residual current far over the limit, once the DSP looks for one: 3000 mains cycles after the start. True if the inverter stops."""
    k.dsp.coil = coil
    assert k.write(21, k.read(3, 21)[0] | 0x2000)                                       # bit 13: watch for residual current
    feed_in(k)
    module = k.read(4, 6)[0] & 1                                                        # W024
    k.run(52000)
    assert k.dsp.switching and faults(k) == (0, 0), faults(k)
    k.dsp.state.add[2][9] = 800                                                         # ADC B1 in the third set of inputs: about 310 of the DSP's units
    return module, k.until(lambda: not k.dsp.switching, 5000, 20) is not None


@on_grid
def test_residual_current_stops_it(k):
    assert leak(k, 1) == (0, True)


@on_grid
def test_a_broken_residual_current_sensor_is_only_a_bit(k):
    """Quirk Q56, as the factory does it: after a failed self-test the unit connects all the same and no longer stops for residual current."""
    assert leak(k, 0) == (1, False)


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


def sun(k, amps, volts=425):
    """Three equal strings: `volts` open, `amps` shorted. Their curve has its peak at 0.84 of the open voltage."""
    d = k.dsp
    d.sun1 = d.sun2 = d.sun3 = amps
    d.pv1 = d.pv2 = d.pv3 = volts


@on_grid
def test_pv_finds_the_most_power(k):
    """The DSP's own search ends at the peak of each string's curve, also after a cloud, and IR 1-3 and 7-9 say so."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)
    got = []
    sun(k, 6)
    for amps, wait in (6, 60000), (4, 12000):
        k.dsp.sun1 = k.dsp.sun2 = k.dsp.sun3 = amps
        k.run(wait)
        volts, watts = k.read(4, 1, 3), k.read(4, 7, 3)
        assert all(near(p, 337 * amps, 4) and 3400 < v < 3750 for v, p in zip(volts, watts)), (amps, volts, watts)
        got.append(watts)
    (charge, _), (out, _), (export, taken) = k.read(4, 10, 2), k.read(4, 16, 2), k.read(4, 26, 2)
    assert near(out, 500, 8) and export < 60 and taken < 60 and near(charge + out, sum(watts) * 0.97, 3), (charge, out, export, taken, watts)
    assert faults(k) == (0, 0), faults(k)
    return got


@on_grid
def test_pv_bus_as_on_a_real_unit(k):
    """Charge first leaves the house to the grid, and the bus (IR 38) stands at 394.8 V, as on a real unit in the morning. With more sun than the battery
    takes it goes to 404.7 V, as there at full output. Neither is fitted."""
    for reg, v in {76: 0, 77: 23 | 59 << 8, 75: 100, 21: k.read(3, 21)[0] & ~0x8080 | 0x800}.items():
        assert k.write(reg, v), reg
    sun(k, 6)
    k.run(35000)
    first, (out, _), (_, taken) = k.read(4, 38)[0], k.read(4, 16, 2), k.read(4, 26, 2)
    assert 3935 < first < 3960 and out == 0 and near(taken, 500, 10), (first, out, taken)
    assert k.write(21, k.read(3, 21)[0] & ~0x800)
    sun(k, 10)
    k.run(50000)
    more = k.read(4, 38)[0]
    assert 4035 < more < 4060 and max(k.read(4, 7, 3)) < 3200, (more, k.read(4, 7, 3))
    return first, more


@on_grid
def test_pv_headroom_from_the_registers(k):
    """docs/94: the bus says that the PV is held back, and two held points on each string's curve say how much more there is.
    The strings here can give 3370 W each (measured in test_pv_finds_the_most_power's way), and the shape numbers are those of the bench's own curve."""
    for reg, v in {66: 0, 101: 0, 21: k.read(3, 21)[0] & ~0x8080}.items():             # no charging and no export: the house is all there is
        assert k.write(reg, v), reg
    sun(k, 10)
    k.run(22000)
    points = []
    k.dsp.grid = 0
    for load, wait in (1000, 20000), (5000, 5000):
        k.dsp.load = load
        k.run(wait)
        volts, watts, bus = [v / 10 for v in k.read(4, 1, 3)], k.read(4, 7, 3), k.read(4, 38)[0] / 10
        assert pv_headroom.held(bus, volts, watts, pv_headroom.level(0x1C), 357), (load, bus, volts, watts)
        points.append(list(zip(volts, watts)))
    r, s = pv_headroom.shape(356.4, 425)
    got = []
    for light, heavy in zip(*points):
        voc = pv_headroom.open_volts(heavy, light, r, s)
        assert voc and near(voc, 425, 2), (voc, light, heavy)
        got.append(round(pv_headroom.peak_watts(*heavy, voc, r, s)))
    assert all(near(w, 3370, 5) for w in got), (got, points)
    return got, points


@on_grid
def test_pv_and_battery_share_the_load_off_grid(k):
    assert k.write(21, k.read(3, 21)[0] & ~0x8080)
    sun(k, 6)
    k.run(20000)
    k.dsp.grid, k.dsp.load = 0, 1000
    k.run(20000)
    assert k.mode == "off grid" and k.dsp.watts < -3500, (k.mode, k.dsp.watts)
    k.dsp.load = 8000
    k.run(8000)
    pv, (charge, discharge), load = sum(k.read(4, 7, 3)), k.read(4, 10, 2), k.read(4, 24)[0]
    assert charge == 0 and near(load, 8000, 2) and near(pv + discharge, 8000 / 0.97, 3), (pv, charge, discharge, load)
    sun(k, 0)
    k.dsp.load = 6000
    k.run(6000)
    assert k.mode == "off grid" and near(k.read(4, 24)[0], 6000, 2) and faults(k) == (0, W016), (k.mode, k.read(4, 24), faults(k))
    return pv, discharge


@on_grid
def test_pv_insulation_is_tested_first(k):
    """GPIO93 and 92 tie one side of the PV to earth, then the other. Under 500 in the DSP's unit, five times in a row, is W020, and the PV stays off."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)                             # bit 12: the test is on
    k.dsp.insulation = 300
    sun(k, 6)
    took = k.until(lambda: faults(k)[1] & W020, 40000, 200)
    assert took is not None and sum(k.read(4, 7, 3)) == 0, (faults(k), k.read(4, 7, 3))
    return took


@on_grid
def test_pv_with_just_enough_insulation(k):
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)
    k.dsp.insulation = 700
    sun(k, 6)
    took = k.until(lambda: sum(k.read(4, 7, 3)) > 3000, 40000, 200)
    assert took is not None and faults(k) == (0, 0), (faults(k), k.read(4, 7, 3))
    return took


def sunny(k, insulation, volts=420):
    d = k.dsp
    d.insulation = insulation
    d.pv1 = d.pv2 = volts
    d.sun1 = d.sun2 = 8


def insulation_looked_at(k, ms):
    """Whether GPIO92 or 93 tied the PV to earth at any moment of the next `ms`."""
    return k.until(lambda: k.dsp.r(0x7F11) >> 12 & 3, ms, 100) is not None


@on_grid
def test_factory_quirk_pv_joins_a_running_inverter_without_the_insulation_test(k):
    """Quirk Q151. The control is test_pv_insulation_is_tested_first: the same bad insulation, met in standby, keeps the PV off."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)
    k.dsp.load = 2000
    assert k.until(lambda: k.dsp.watts > 1800, 90000, 200) is not None, (k.mode, k.read(4, 6))
    sunny(k, 100)
    assert not insulation_looked_at(k, 60000)
    power = sum(k.read(4, 7, 3))
    assert power > 2000 and faults(k) == (0, 0), (power, faults(k))
    return power


@on_grid
def test_factory_quirk_no_battery_power_by_day_after_an_insulation_warning(k):
    """Quirk Q152: W020 is there, the sun shines, and the house gets nothing from a good battery. Once it is dark it does."""
    assert k.write(21, k.read(3, 21)[0] & ~0x8080 | 0x1000)
    assert k.until(lambda: k.mode == "standby", 20000, 50) is not None, k.mode
    sunny(k, 100)
    k.dsp.load = 2000
    assert k.until(lambda: faults(k)[1] & W020, 60000, 200) is not None, faults(k)
    assert k.until(lambda: k.dsp.watts > 200, 60000, 100) is None, k.dsp.watts
    k.dsp.pv1 = k.dsp.pv2 = k.dsp.sun1 = k.dsp.sun2 = 0
    assert k.until(lambda: k.dsp.watts > 1800, 90000, 200) is not None, (k.mode, k.dsp.watts, faults(k))


def dc_in_leg(k, leg):
    """A DC reading over W022's limit in one leg's current while feeding in. True if the inverter stops."""
    assert k.write(21, k.read(3, 21)[0] | 0x4000)                                       # bit 14: watch for DC
    feed_in(k)
    k.run(55000)                                                                        # not looked at for 3000 mains cycles after the start
    assert k.dsp.switching and faults(k) == (0, 0), faults(k)
    window, channel = {1: (1, 1), 2: (2, 29)}[leg]
    k.dsp.state.add[window][channel] = 400
    return k.until(lambda: not k.dsp.switching, 8000, 10) is not None


@on_grid
def test_dc_in_leg_1_stops_it(k):
    assert dc_in_leg(k, 1)


@on_grid
def test_factory_quirk_dc_in_leg_2_is_not_looked_at(k):
    """Quirk Q153."""
    assert not dc_in_leg(k, 2)


def battery_helps(k, start):
    """HR 116 = `start`, the import that starts discharge, and a house of 2000 W. Does the battery feed it?"""
    assert k.write(21, k.read(3, 21)[0] & ~0x8480) and k.write(116, start) and k.read(3, 116)[0] == start
    k.dsp.load = 2000
    return k.until(lambda: k.dsp.watts > 500, 45000, 100) is not None


@on_grid
def test_battery_waits_for_the_import_of_hr_116(k):
    assert not battery_helps(k, 3276)


@on_grid
def test_factory_quirk_hr_116_over_3276_w_wraps(k):
    """Quirk Q154."""
    assert battery_helps(k, 3277)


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


def discharge_again(k, skip):
    """A forced discharge stopped by its voltage, HR 202, which then goes back down at once. Returns the ms until power flows again, skipped ones included."""
    assert k.write(202, 440) and k.write(179, k.read(3, 179)[0] | 0x600)                # by voltage
    k.dsp.load = 0
    feed_in(k)
    assert k.write(202, 540)
    assert k.until(lambda: k.dsp.watts < 100, 8000, 20) is not None, k.dsp.watts
    start = k.ms
    assert k.write(202, 440)
    if skip:
        k.skip(skip)
    assert k.until(lambda: k.dsp.watts > 900, 345000 - skip * 1000, 100) is not None, (k.mode, k.read(4, 6))
    took = k.ms - start + skip * 1000
    assert 300000 < took < 340000, took                                                 # and then it has to connect, 20 to 26 s
    return took


@on_grid
def test_factory_quirk_forced_discharge_waits_300_s_after_a_stop(k):
    return discharge_again(k, 290)


@on_grid
def test_forced_discharge_waits_300_s_without_skipping(k):
    """The control for Link18k.skip()."""
    return discharge_again(k, 0)


@on_grid
def test_factory_quirk_ac_charge_waits_300_s_after_a_stop(k):
    """The same after an AC charge that HR 67, its stop SOC, ended."""
    assert k.dsp.watts < -100 and k.write(67, 20)
    assert k.until(lambda: k.dsp.watts > -50, 8000, 20) is not None, k.dsp.watts
    start = k.ms
    assert k.write(67, 100)
    k.run(20000)
    assert k.dsp.watts > -50, k.dsp.watts                                               # HR 23 alone is 5 s
    k.skip(270)
    assert k.until(lambda: k.dsp.watts < -500, 60000, 100) is not None, (k.dsp.watts, k.read(4, 6))
    took = k.ms - start + 270000
    assert 300000 < took < 330000, took
    return took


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
