#!/usr/bin/env python3
"""Two EG4 batteries (BATT_IN280-Z03T13) joined by RS485, the first on the CAN bus of the factory 12000XP: pack count, sums, rapid shutdown.

    make test-bms-packs

The batteries alone need only their image (tools/bms_sim.py: Stack). The rest starts on grid with both batteries, each scenario in its own
process on a copy of a booted set (tools/dsp_link.py: on_grid_packs, on_grid_packs_lux), and needs what `make test-bms-link` needs. Skips what
is missing.

"Shut down" here means that a battery orders its own measuring board to shut down. We have no firmware for that board, so the tests can't show
that it cuts the current.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip, run_tests                                              # noqa: E402
import bms_sim as B                                                                     # noqa: E402
import dsp_link as L                                                                    # noqa: E402

POLL_COUNTER = 0x2000DA26                       # the ARM's 100 ms passes since its last 0x405
RSD = 0x300, bytes([1, 0, 0, 0, 0, 0, 0, 0])    # inverter to battery
BROADCAST = bytes.fromhex("ff06ffff55aa231f")   # first battery to the others
_scenarios, _results = {}, {}


def scenario(*boots):
    """Runs the test from each of these booted sets."""
    def wrap(f):
        for b in boots:
            _scenarios.setdefault(b, {})[f.__name__] = f

        def test():
            if L.available() or B.available():
                raise Skip(L.available() or B.available())
            if not _results:
                for b in _scenarios:
                    for n, r in L.forked(L.prebooted(b), _scenarios[b]).items():
                        _results[n, b.__name__] = r
            for b in boots:
                err = _results[f.__name__, b.__name__][2]
                assert err is None, (b.__name__, err)
        test.__name__ = f.__name__
        return test
    return wrap


EG4 = scenario(L.on_grid_packs)                 # battery as delivered, inverter brand 1
EG4_AND_LUX = scenario(L.on_grid_packs, L.on_grid_packs_lux)


# ---- the batteries alone

def stack(ms, addresses=(1, 2), **kw):
    if B.available():
        raise Skip(B.available())
    s = B.Stack(addresses, **kw)
    s.run(ms)
    return s


def last(b):
    return {i: d for _, i, d in b.sent}


def test_dip_switches_set_the_address():
    """Only address 1 talks to the inverter. It finds a pack at any other address."""
    s = stack(8500, (1, 5))
    assert [p.read(0x1FFF8067) for p in s.packs] == [1, 5]
    assert last(s.packs[0])[0x359][4] == 2, last(s.packs[0])
    assert {a for _, a, _ in s.heard} == {1, 5} and {d[0] for _, a, d in s.heard if a == 5} == {5}
    assert not s.packs[1].sent, s.packs[1].sent


def test_no_master_no_can():
    s = stack(3000, (2, 3))
    assert not s.heard and not any(p.sent for p in s.packs)


def test_shutdown_needs_the_exact_message():
    s = stack(2500, (1,))
    for data in (bytes(8), b"\2" + bytes(7), b"\1" + bytes(6) + b"\1"):
        s.packs[0].send(0x300, data)
        s.run(200)
        assert not s.shut_down, data
    s.packs[0].send(*RSD)
    s.run(200)
    assert s.shut_down == [1]


def test_growatt_protocol_ignores_the_shutdown():
    """Control: with "P02-GRW" chosen on the panel the same message does nothing."""
    s = stack(2500, (1,), protocol=1)
    assert s.packs[0].sent
    s.packs[0].send(*RSD)
    s.run(1500)
    assert not s.shut_down


# ---- on the inverter

@EG4_AND_LUX
def test_two_packs_reach_modbus(k):
    a, b = k.stack.packs
    a.board.set(amps=7, soc=50)
    b.board.set(amps=5, soc=60)
    k.until(lambda: k.read(4, 98) == [120], 12000, 200)                                 # a search round makes the master slow to ask
    v = k.read(4, 95, 4)
    assert v == [3, 2, 560, 120], v                                                     # permits, packs, Ah, 0.1 A
    k.arm.sim.uc.mem_write(POLL_COUNTER, (595).to_bytes(2, "little"))
    assert k.until(lambda: any(i == 0x405 for _, i, _ in k.inverter), 4000, 10) is not None
    k.run(3000)
    v = k.read(4, 5000, 60)
    one, two = v[2:29], v[32:59]
    assert (one[7], two[7]) == (70, 50) and (one[8] & 255, two[8] & 255) == (50, 60), v
    names = [b"".join(x.to_bytes(2, "little") for x in p[17:25]).split(b"\0")[0] for p in (one, two)]
    assert names == [b"Battery_ID_01", b"Battery_ID_02"], (names, v)
    assert (one[0], two[0], one[24], two[24]) == (0xC002, 0xC002, 0, 1 << 8), v          # packs, and which one this is


@EG4
def test_cable_between_packs_unplugged(k):
    assert k.read(4, 96, 2) == [2, 560]
    k.stack.cable = False
    gone = k.until(lambda: k.read(4, 96, 2) == [1, 280], 20000, 200)                     # three missed answers
    k.stack.cable = True
    back = k.until(lambda: k.read(4, 96, 2) == [2, 560], 24000, 200)                     # it looks for lost packs every 19 s
    assert gone is not None and back is not None, (gone, back)
    return gone, back


def rsd_sent(k):
    return any((i, d) == RSD for _, i, d in k.inverter)


def press(k, pressed=True):
    k.arm.sim.set_input("PD8", 0 if pressed else 1)


def just_after_a_frame(k):
    """The ARM sends one frame to the battery every 1.2 s, so this is the longest wait for the next."""
    n = len(k.inverter)
    assert k.until(lambda: len(k.inverter) > n, 2000, 2) is not None


def shuts_down(k):
    just_after_a_frame(k)
    k.stack.heard.clear()
    press(k)
    sent = k.until(lambda: rsd_sent(k), 1500, 2)
    assert sent is not None, k.inverter[-3:]
    assert k.read(4, 62)[0] == 1 << 6 and k.dsp.mode == "standby", (k.read(4, 62), k.dsp.mode)
    acted = k.until(lambda: k.stack.shut_down == [1, 2], 100, 2)
    assert acted is not None, k.stack.shut_down
    k.run(10)
    assert any(a == 1 and d == BROADCAST for _, a, d in k.stack.heard), k.stack.heard
    assert not any(a == 2 for _, a, d in k.stack.heard if d == BROADCAST)
    return sent, acted


@EG4_AND_LUX
def test_rsd_on_grid_shuts_both_packs_down(k):
    return shuts_down(k)


@EG4_AND_LUX
def test_rsd_off_grid_shuts_both_packs_down(k):
    k.dsp.grid = 0
    assert k.until(lambda: k.dsp.mode == "off grid", 2000) is not None, k.dsp.mode
    k.run(500)
    return shuts_down(k)


@EG4
def test_rsd_without_the_cable_misses_the_second_pack(k):
    """Control: the second battery hears of it only over RS485."""
    k.stack.cable = False
    press(k)
    assert k.until(lambda: rsd_sent(k), 1500, 2) is not None
    k.run(1500)
    assert k.stack.shut_down == [1], k.stack.shut_down


@EG4
def test_batteries_stay_in_shutdown_after_release(k):
    """The inverter comes back, but the first battery goes on broadcasting, and neither gives its board the order a second time."""
    shuts_down(k)
    press(k, False)
    k.run(3000)
    assert k.dsp.mode == "on grid" and k.read(4, 62) == [0], (k.dsp.mode, k.read(4, 62))
    press(k)
    k.run(3000)
    assert k.dsp.mode == "standby" and sum(i == 0x300 for _, i, _ in k.inverter) > 1
    assert [p.board.asked.count(B.SHUTDOWN) for p in k.stack.packs] == [1, 1]
    assert k.stack.heard[-1][1] == 1 and k.stack.heard[-1][2] in BROADCAST * 2, k.stack.heard[-1]


def quiet(k, ms=2600):
    """Two chances to send, and the batteries go on."""
    k.run(ms)
    assert not rsd_sent(k) and not k.stack.shut_down, (k.inverter[-3:], k.stack.shut_down)


@EG4_AND_LUX
def test_not_pressed_or_turned_off_sends_nothing(k):
    quiet(k)
    k.write(179, k.read(3, 179)[0] | 1 << 14)
    k.run(1500)
    press(k)
    quiet(k)
    assert k.read(4, 62) == [0] and k.dsp.mode == "on grid", (k.read(4, 62), k.dsp.mode)


@EG4
def test_short_press_never_reaches_the_batteries(k):
    """The inverter shuts down, but by the time of its next frame to the battery the button is up again and the message is dropped."""
    just_after_a_frame(k)
    press(k)
    k.run(400)
    assert k.dsp.mode == "standby", k.dsp.mode
    press(k, False)
    quiet(k)


def with_brand(k, brand):
    k.write(0, 0x82C0 | brand << 10)
    k.run(2500)
    assert k.read(3, 0) == [0x82C0 | brand << 10] and k.read(4, 96) == [2] and k.dsp.mode == "on grid", (k.read(3, 0), k.read(4, 96), k.dsp.mode)


@EG4
def test_rsd_with_brand_0(k):
    with_brand(k, 0)
    return shuts_down(k)


@EG4
def test_rsd_with_brand_19(k):
    with_brand(k, 19)
    return shuts_down(k)


@EG4
def test_brand_10_shuts_down_without_telling_the_batteries(k):
    """It reads the battery's frames as the others do, but never sends 0x300."""
    with_brand(k, 10)
    press(k)
    quiet(k)
    assert k.dsp.mode == "standby" and k.read(4, 62)[0] == 1 << 6


if __name__ == "__main__":
    rc = run_tests("two EG4 batteries and rapid shutdown", os.path.basename(B.BMS_IMAGE), globals())
    for (n, b), (s, got, _) in sorted(_results.items(), key=lambda x: -x[1][0]):
        print("  %5.1f s  %s %s %s" % (s, n, b, got or ""))
    sys.exit(rc)
