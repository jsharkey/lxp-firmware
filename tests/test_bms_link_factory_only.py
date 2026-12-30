#!/usr/bin/env python3
"""An EG4 battery's own firmware (BATT_IN280-Z03T13) on the CAN bus of the factory 12000XP, whose ARM and DSP run too.

    make test-bms-link

The battery alone needs only its image (tools/bms_sim.py). The rest starts on grid with a lithium battery, each scenario in its own process
on a copy of one booted set (tools/bench.py), always with one battery, and also needs the two inverter images and Unicorn with the C28x core
(tools/dsp_unicorn/README.md). Skips what is missing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bms_sim as B                                                                     # noqa: E402
import dsp_link as L                                                                    # noqa: E402
from bench import Bench                                                                 # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import disabled, scenario                                                # noqa: E402

SUITE = "EG4 battery on the 12000XP's CAN bus", os.path.basename(B.BMS_IMAGE)
CELLS = [3330 + i for i in range(16)]           # mV, 53.40 V together


def reg(k, *numbers):
    """Input registers, each read over Modbus."""
    lo = min(numbers)
    v = k.read(4, lo, max(numbers) - lo + 1)
    return [v[n - lo] for n in numbers]


def last(b):
    return {i: d for _, i, d in b.sent}


# ---- the battery alone

def alone(ms, setup=None):
    if B.available():
        raise Skip(B.available())
    b = B.Bms()
    if setup:
        setup(b)
    b.run(ms)
    return b


def test_battery_sends_what_its_board_measures():
    """0x351 limits, 0x355 SOC / SOH / cells, 0x356 V / A / C, 0x35C permits, 0x35E name, and the usual second between two sets."""
    b = alone(4500, lambda b: b.board.set(cells=CELLS, amps=-12.3, soc=55, soh=98, temps=(24, 25, 26, 27)))
    f = last(b)
    assert b.resets == 1, b.resets
    assert b.bitrate == 500000, b.bitrate
    want = {0x351: "30027805d007c201", 0x355: "37006200110d020d", 0x356: "dc1485ff0e01f000", 0x359: "0000000001180100", 0x35C: "c0004d0000000000",
            0x35E: "4547342d4c4c0000"}
    assert {i: d.hex() for i, d in f.items()} == want, {hex(i): d.hex() for i, d in f.items()}
    t = [ms for ms, i, _ in b.sent if i == 0x355]
    assert all(980 <= y - x <= 1050 for x, y in zip(t, t[1:])), t


def test_battery_answers_one_poll_with_one_set():
    b = alone(3000)
    b.sent.clear()
    b.send(0x405, bytes(8))
    b.run(3000)
    got = [i for _, i, _ in b.sent if 0x400 <= i < 0x500]
    assert got == [0x400 | n << 5 for n in range(7)], [hex(i) for i in got]


def test_battery_without_a_listener_sends_nothing():
    """Control for the bus: nobody acknowledges, so no frame counts as sent."""
    b = alone(3000, lambda b: setattr(b.state, "connected", 0))
    assert not b.sent, b.sent
    b.state.connected = 1
    b.run(1500)
    assert b.sent


def test_saved_battery_goes_on_the_same():
    b = alone(2500)
    c = B.Bms()
    c.load(b.save())
    b.run(1500)
    c.run(1500)
    assert c.sent == b.sent and c.state.insns == b.state.insns


# ---- on the inverter's CAN bus

@scenario(Bench(batteries=1))
def test_same_bit_rate_and_keep_alive(k):
    assert k.arm.can.bitrate == k.bms.bitrate == 500000
    assert {i for _, i, _ in k.inverter} == {0x305} and {d for *_, d in k.inverter} == {bytes(8)}, k.inverter
    assert k.arm.can.lost == 0


@scenario(Bench(batteries=1))
def test_readings_reach_modbus(k):
    k.bms.board.set(cells=CELLS, amps=-12.3, soc=42, soh=97, temps=(-5, 25, 26, 27), cycles=123)
    first = reg(k, 81, 82)
    k.run(5000)
    k.until(lambda: reg(k, 5)[0] & 255 == 42, 30000, 200)
    soh = 97 if L.ARM_IMAGE == L.KNOWN_ARM else 0                                       # ARM 0x06 leaves it out
    v = reg(k, 4, 5, 83, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 106)
    assert v == [534, soh << 8 | 42, 560, 3, 1, 280, -123 & 0xFFFF, 0, 0, 3345, 3330, 270, -50 & 0xFFFF, 123], v
    now = reg(k, 81, 82)
    assert all(x < y <= limit for x, y, limit in zip(first, now, (1400, 2000))), (first, now)      # they rise slowly to the battery's limits


@scenario(Bench(batteries=1))
def test_dsp_and_battery_agree_on_the_voltage(k):
    k.dsp.battery = 50.4
    k.run(3000)
    assert reg(k, 4) == [504], reg(k, 4)


@scenario(Bench(batteries=1))
def test_board_faults_take_the_permits_away(k):
    """Bits of the board's protection word: 1 stops charging, 3 discharging, 7 both. IR 87 high byte is 0x35C as sent."""
    for bit, permits, fault in ((1, 0x40, 0), (3, 0x80, 0), (7, 0x00, 8)):
        k.bms.board.set(protection=1 << bit)
        k.run(3000)
        a, b = reg(k, 87, 99)
        assert (a >> 8, b) == (permits, fault), (bit, hex(a), b)
        assert k.mode == "on grid"


@scenario(Bench(batteries=1))
def test_pack_registers_after_a_poll(k):
    """The inverter polls with 0x405 every 600 passes of 100 ms. Without the skip it came after 61 s."""
    k.bms.board.set(cells=CELLS, amps=-12.3)
    k.run(3000)
    assert reg(k, 5008) == [0]
    k.skip(60)
    assert k.until(lambda: any(i == 0x405 for _, i, _ in k.inverter), 4000, 10) is not None
    k.run(2500)
    v = k.read(4, 5000, 27)
    assert v[:18] == [0, 0, 0xC001, 280, 560, 1400, 2000, 450, 5340, -123 & 0xFFFF, 98 << 8 | 55, 77, 270, 240, 3345, 3330, 0x0104, 0x0110], v
    assert b"".join(x.to_bytes(2, "little") for x in v[19:27]).rstrip(b"\0") == b"Battery_ID_01", v


def outage(k):
    k.dsp.grid = 0
    assert k.until(lambda: k.mode == "off grid", 2000, 20) is not None, k.mode
    k.run(1000)
    assert k.mode == "off grid" and k.reading()["output"] > 200, k.reading()


@scenario(Bench(batteries=1))
def test_off_grid_output_follows_the_discharge_permit(k):
    """The DSP hears of 0x35C bit 6 from the ARM and turns the output off, and on again by itself when the battery allows it."""
    outage(k)
    k.bms.board.set(protection=1 << 3)
    assert k.until(lambda: k.bms.sent[-1][1] == 0x35C and not k.bms.sent[-1][2][0] & 0x40, 4000, 2) is not None
    off = k.until(lambda: not k.dsp.feeding, 3000, 2)
    assert off is not None
    k.run(500)
    assert not k.dsp.feeding and abs(k.dsp.out1) + abs(k.dsp.out2) < 5 and k.mode == "standby", k.mode
    k.bms.board.set(protection=0)
    assert k.until(lambda: k.bms.sent[-1][1] == 0x35C and k.bms.sent[-1][2][0] & 0x40, 4000, 2) is not None
    on = k.until(lambda: k.dsp.feeding, 5000, 2)
    k.run(500)
    assert on is not None and k.mode == "off grid", (on, k.mode)
    return off, on


def unplugged(k, before, after, skip=50):
    """`before` and `after` are the modes: up to 57 s and from 65 s of silence. Returns the ms from the unplugging to W000."""
    k.run(1000)
    k.can, start = False, k.dsp.ms
    k.run(6000)
    k.skip(skip)
    k.run((50 - skip) * 1000)
    soc = reg(k, 5)
    assert reg(k, 62)[0] & 1 == 0 and reg(k, 95) == [3] and k.mode == before, (reg(k, 62), reg(k, 95), k.mode)
    assert k.until(lambda: reg(k, 62)[0] & 1, 8000, 20) is not None
    ms = k.dsp.ms - start + 1000 * skip
    assert 59000 < ms < 61500, ms                                                       # the last frame came up to 1 s before
    k.run(2000)
    assert reg(k, 95) == [0] and k.mode == after, (reg(k, 95), k.mode)
    assert reg(k, 5) == soc                                                             # the last value stays
    k.can = True
    assert k.until(lambda: reg(k, 62)[0] & 1 == 0 and k.mode == before, 8000, 200) is not None, (reg(k, 62), k.mode)
    return ms


@disabled("battery cable pulls, for now")
@scenario(Bench(batteries=1))
def test_unplugged_battery_on_grid(k):
    return unplugged(k, "on grid", "on grid")


@disabled("battery cable pulls, for now")
@scenario(Bench(batteries=1))
def test_unplugged_battery_off_grid_turns_the_output_off(k):
    outage(k)
    return unplugged(k, "off grid", "standby")


@disabled("battery cable pulls, for now")
@scenario(Bench(batteries=1))
def test_unplugged_battery_off_grid_without_skipping(k):
    """The control for Link.skip(): the same minute, really waited for."""
    outage(k)
    return unplugged(k, "off grid", "standby", skip=0)


if __name__ == "__main__":
    scenarios.main(__name__)
