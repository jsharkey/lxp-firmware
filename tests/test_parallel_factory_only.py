#!/usr/bin/env python3
"""Two factory 12000XPs in parallel: both ARMs (ceaa-07xx) and DSPs (CEAA-xx09) from reset, joined by a simulated parallel cable.

    make test-parallel

One pair is booted and configured over Modbus, about 15 seconds, and kept in build/; then each scenario runs on its own copy, in its own process.
The smoke test is the first three: they find each other, a setting follows, and they leave the grid together. The rest are its controls: each wire
of the cable, cut alone, must be missed by the DSPs in its own way. To add one: a function that takes the Cable, under @scenario.

Needs both proprietary images and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip, run_tests                                              # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import parallel_link as P                                                               # noqa: E402

_scenarios, _results = {}, {}


def scenario(f):
    _scenarios[f.__name__] = f

    def test():
        if not _results:
            if L.available():
                raise Skip(L.available())
            t = time.time()
            cable = L.prebooted(P.on_grid_two, P.Cable)
            print("  booted or loaded in %.0f s" % (time.time() - t))
            _results.update(L.forked(cable, _scenarios))
        _, _, err = _results[f.__name__]
        assert err is None, err
    test.__name__ = f.__name__
    return test


def follows(c, a, b, reg, value, limit=4000):
    """Write `reg` on unit a. The ms until unit b has it, or None."""
    assert b.read(3, reg) != [value]
    start = c.ms
    a.set(reg, value)
    while c.ms - start < limit:
        c.run(100)
        if b.read(3, reg) == [value]:
            return c.ms - start
    return None


def state(c):
    return [(u.role, u.number, u.count, u.dsp.mode, sorted(u.faults)) for u in c.unit]


@scenario
def test_one_master_one_slave(c):
    start, at = [u.dsp.r(0xAE9F) for u in c.unit], c.ms                                 # edges on the sync wire
    c.run(1000)
    edges, cycles = [u.dsp.r(0xAE9F) - n for u, n in zip(c.unit, start)], (c.ms - at) * 60 / 1000
    assert all(abs(n - cycles) <= 1 for n in edges), (edges, cycles)
    assert c.joined and all(u.dsp.mode == "on grid" and not u.faults for u in c.unit), state(c)
    assert [c.master.read(4, 113), c.slave.read(4, 113)] == [[0x205], [0x206]]          # role, single phase, 2 units
    assert c.master.dsp.r(0xB401) != c.slave.dsp.r(0xB401)                              # their ids
    assert c.slave.dsp.r(0xADC9) == 3, "the slave doesn't follow the master's sync signal"
    assert not any(u.dsp.can_lost for u in c.unit)


@scenario
def test_a_setting_follows_from_master_to_slave(c):
    t = follows(c, c.master, c.slave, 105, 25)
    assert t, "HR 105 stayed at %s" % c.slave.read(3, 105)


@scenario
def test_a_setting_follows_from_slave_to_master(c):
    t = follows(c, c.slave, c.master, 105, 25)
    assert t, "HR 105 stayed at %s" % c.master.read(3, 105)


@scenario
def test_both_leave_the_grid_when_the_slave_loses_it(c):
    c.slave.dsp.grid = 0
    left = {}

    def both():
        for u in c.unit:
            if not u.dsp.bypass:
                left.setdefault(u.role, c.ms)
        return len(left) == 2
    t = c.until(both, 300, 1)
    assert t and t < 30, "after %s ms: %s" % (t, state(c))
    assert abs(left["master"] - left["slave"]) <= 3, left
    c.run(100)
    assert [u.dsp.mode for u in c.unit] == ["off grid"] * 2 and not any(u.faults for u in c.unit), state(c)


@scenario
def test_short_steps_lose_nothing(c):
    """Of the harness: however finely a scenario steps, each ARM gets all that its DSP sent."""
    for _ in range(100):
        c.run(2)
        assert [u.seen for u in c.unit] == [len(u.dsp.tx) for u in c.unit]


# ---- controls: without the cable, or one wire of it

@scenario
def test_without_can_no_setting_follows_and_the_slave_reports_E008(c):
    master, slave = c.master, c.slave
    c.cut(c.unit.index(slave), P.CAN)
    assert follows(c, master, slave, 105, 25) is None
    assert c.until(lambda: 8 in slave.faults, 8000, 200), state(c)


@scenario
def test_without_sync_the_slave_reports_E028(c):
    slave = c.slave
    c.cut(c.unit.index(slave), P.SYNC)
    assert c.until(lambda: 28 in slave.faults, 3000, 100), state(c)


@scenario
def test_without_the_switch_wire_the_slave_reports_E029(c):
    slave = c.slave
    c.cut(c.unit.index(slave), P.SWITCH)
    c.run(1000)
    assert not slave.faults, state(c)                                                   # not missed until it is used
    c.master.dsp.grid = 0
    assert c.until(lambda: 29 in slave.faults, 3000, 100), state(c)


@scenario
def test_cable_pulled_makes_two_masters_and_replugged_one(c):
    slave = c.slave
    c.cut(c.unit.index(slave))
    t = c.until(lambda: slave.role == "master", 1000)
    assert t and t < 300, state(c)
    c.run(1000)
    # docs/31 Q135: both run on as masters, and neither reports anything.
    assert [(u.role, u.count, u.dsp.mode, u.faults) for u in c.unit] == [("master", 1, "on grid", set())] * 2, state(c)
    c.mend(c.unit.index(slave))
    assert c.until(lambda: c.joined, 5000), state(c)


def test_factory_quirk_finding_60Hz_undoes_battery_shared():
    """docs/31 Q134. The control is the same with a 50 Hz grid, which is the default, so the DSP has nothing to correct."""
    if L.available():
        raise Skip(L.available())
    lone = P.Cable(1)
    lone.run(300)

    def shared(hz):
        def f(c):
            u = c.unit[0]
            u.dsp.hz = hz
            u.set(0, 0x99C0)
            u.set(112, 1)
            before = u.read(3, 110)[0]
            c.run(4500)
            return before >> 3 & 1, u.read(3, 110)[0] >> 3 & 1, u.read(3, 91)[0]
        return f
    got = L.forked(lone, {"60": shared(60.0), "50": shared(50.0)})
    assert not any(e for _, _, e in got.values()), got
    assert got["50"][1] == (1, 1, 50) and got["60"][1] == (1, 0, 60), got


if __name__ == "__main__":
    sys.exit(run_tests("Two 12000XPs in parallel", os.path.basename(L.DSP_IMAGE), globals()))
