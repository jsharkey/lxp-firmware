#!/usr/bin/env python3
"""Two factory 12000XPs in parallel on one battery bank: two EG4 batteries with their own firmware, wired to the first inverter only.

    make test-shared-battery

Six processors run together: two ARMs (ceaa-07xx), two DSPs (CEAA-xx09) and two batteries (BATT_IN280-Z03T13), joined by the parallel cable, the
CAN cable of the first inverter and the batteries' own RS485. The slave has no battery cable, so everything it shows about the battery came
over the parallel cable. The set is booted once, in about 90 seconds, and kept in build/ (tools/bench.py: parallel); then each
scenario runs on its own copy. No current flows, so this tests what each unit is told and does, not how they share a load.

Needs what `make test-parallel` and `make test-bms-packs` need; skips without it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from bench import BENCHES                                                               # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import parallel_link as P                                                               # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import disabled, scenario                                                # noqa: E402

SUITE = "Two 12000XPs on one battery bank", os.path.basename(L.DSP_IMAGE)
CHARGE, DISCHARGE = 1, 2                        # permits in IR 95


shared = scenario(BENCHES["parallel"])


def boards(c, **what):
    """The same on both batteries."""
    for p in c.master.stack.packs:
        p.board.set(**what)


def soc(u):
    return u.read(4, 5)[0] & 0xFF


def permits(u):
    return u.read(4, 95)[0]


@shared
def test_the_slave_shows_the_masters_battery(c):
    m, s = c.master, c.slave
    assert m.bms and not s.bms, "the batteries are on the wrong unit"
    assert (soc(m), soc(s), permits(m), permits(s)) == (55, 55, 3, 3)
    boards(c, soc=70)
    c.bank(50.5)
    assert c.until(lambda: soc(s) == 70, 40000, 100), (soc(m), soc(s))                 # ARM 0x06 walks there in steps of 1
    c.run(1500)
    assert soc(m) == 70 and all(abs(u.read(4, 4)[0] - 505) <= 1 for u in c.unit)
    # Ah of both batteries. How many there are is only known where the cable is.
    assert [u.read(4, 96, 2) for u in (m, s)] == [[2, 560], [0, 560]], [u.read(4, 96, 2) for u in (m, s)]


@shared
def test_no_discharge_permit_stops_both_on_battery(c):
    """Both inverters run from the bank. When it forbids discharging, the slave must stop as well, and both start again by themselves."""
    for u in c.unit:
        u.dsp.grid = 0
    c.run(1200)
    assert [u.mode for u in c.unit] == ["off grid"] * 2
    boards(c, protection=1 << 2)
    roles, at = [u.role for u in c.unit], {}

    def both():
        for role, u in zip(roles, c.unit):
            if not u.dsp.feeding:
                at.setdefault(role, c.ms)
        return len(at) == 2
    assert c.until(both, 15000, 10), at
    assert 0 <= at["slave"] - at["master"] < 1000, at
    c.run(1000)
    assert [permits(u) for u in c.unit] == [CHARGE] * 2 and all(abs(u.dsp.out1) + abs(u.dsp.out2) < 1 for u in c.unit)
    assert not any(u.faults for u in c.unit)
    boards(c, protection=0)
    assert c.until(lambda: all(u.mode == "off grid" for u in c.unit), 8000, 50), [u.mode for u in c.unit]


@shared
def test_no_charge_permit_reaches_the_slave(c):
    boards(c, protection=1)                     # 2 to 5 s to the master, 1 s more to the slave
    assert c.until(lambda: permits(c.slave) == DISCHARGE, 9000, 100), [permits(u) for u in c.unit]
    assert permits(c.master) == DISCHARGE and all(u.mode == "on grid" for u in c.unit)


@shared
def test_losing_the_second_battery_reaches_the_slave(c):
    """The cable between the batteries is unplugged: the bank is one battery smaller for both inverters."""
    c.master.stack.cable = False
    assert c.until(lambda: c.slave.read(4, 97) == [280], 20000, 200), [u.read(4, 96, 2) for u in c.unit]
    assert c.master.read(4, 96, 2) == [1, 280]


@shared
def test_without_the_parallel_cable_the_slave_keeps_old_readings(c):
    """Only E008 tells: SOC and permits stay as they were, whatever the battery does."""
    s = c.slave
    c.cut(c.unit.index(s), P.CAN)
    c.run(300)
    boards(c, soc=33, protection=1 << 2)
    assert c.until(lambda: soc(c.master) == 33 and permits(c.master) == CHARGE, 40000, 100)
    assert c.until(lambda: 8 in s.faults, 9000, 200), s.faults
    assert (soc(s), permits(s), s.faults) == (55, 3, {8}), (soc(s), permits(s), s.faults)


@shared
def test_sharing_switched_off_stops_the_updates(c):
    """HR 110 bit 3 = 0 on the slave goes to the master too. From then on the slave no longer follows the battery."""
    s = c.slave
    s.set(110, s.read(3, 110)[0] & ~8)
    assert c.until(lambda: not c.master.read(3, 110)[0] & 8, 4000, 100), "stays on in the master"
    boards(c, soc=33)
    assert c.until(lambda: soc(c.master) == 33, 40000, 100)
    c.run(2500)
    assert soc(s) == 55, soc(s)


@disabled("battery cable pulls, for now")
@shared
def test_the_masters_battery_cable_unplugged_stops_both(c):
    """Off grid. The master notices after a minute, and the slave goes on alone for up to 3 s. Both show 0 % and 0 Ah, where a lone inverter
    keeps the last charge level (test_bms_link). Plugged in again, both come back. Waited for without a skip: 61.0 s, 63.8 s, the same."""
    m, s = c.master, c.slave
    for u in c.unit:
        u.dsp.grid = 0
    c.run(1500)
    m.can, start = False, c.ms
    c.run(4000)
    c.skip(50)
    c.run(1000)
    assert [u.mode for u in (m, s)] == ["off grid"] * 2 and soc(s) == soc(m) > 0, [(u.mode, soc(u)) for u in (m, s)]
    first = c.until(lambda: m.mode == "standby", 9000)
    assert first is not None and 59500 < c.ms - start + 50000 < 63000, c.ms - start
    then = c.until(lambda: s.mode == "standby", 4000)
    assert then, then                                                                   # not at the same time
    c.run(500)
    assert [(u.read(4, 62)[0] & 1, soc(u), u.read(4, 97)) for u in (m, s)] == [(1, 0, [0])] * 2, [u.read(4, 62) for u in (m, s)]
    m.can = True
    assert c.until(lambda: all(u.mode == "off grid" for u in c.unit), 12000, 50) is not None, [u.mode for u in (m, s)]
    return then


if __name__ == "__main__":
    scenarios.main(__name__)
