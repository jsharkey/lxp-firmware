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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import parallel_link as P                                                               # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "Two 12000XPs in parallel", os.path.basename(L.DSP_IMAGE)


two = scenario(P.on_grid, cls=P.Cable)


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
    return [(u.role, u.count, u.mode, sorted(u.faults)) for u in c.unit]


@two
def test_one_master_one_slave(c):
    c.run(1000)
    assert c.joined and all(u.mode == "on grid" and not u.faults for u in c.unit), state(c)
    assert [c.master.read(4, 113), c.slave.read(4, 113)] == [[0x205], [0x206]]          # role, single phase, 2 units
    assert not any(u.dsp.can_lost for u in c.unit)


@two
def test_a_setting_follows_from_master_to_slave(c):
    t = follows(c, c.master, c.slave, 105, 25)
    assert t, "HR 105 stayed at %s" % c.slave.read(3, 105)


@two
def test_a_setting_follows_from_slave_to_master(c):
    t = follows(c, c.slave, c.master, 105, 25)
    assert t, "HR 105 stayed at %s" % c.master.read(3, 105)


@two
def test_both_leave_the_grid_when_the_slave_loses_it(c):
    roles, left = [u.role for u in c.unit], {}
    c.unit[roles.index("slave")].dsp.grid = 0

    def both():
        for role, u in zip(roles, c.unit):
            if not u.dsp.bypass:
                left.setdefault(role, c.ms)
        return len(left) == 2
    t = c.until(both, 300, 1)
    assert t and t < 30, "after %s ms: %s" % (t, state(c))
    assert abs(left["master"] - left["slave"]) <= 3, left
    c.run(1000)
    assert [u.mode for u in c.unit] == ["off grid"] * 2 and not any(u.faults for u in c.unit), state(c)
    apart, peak = 0, 0
    for _ in range(50):
        c.run(1)
        a, b = (u.dsp.out1 for u in c.unit)
        apart, peak = max(apart, abs(a - b)), max(peak, abs(a))
    print("legs apart %.0f V of %.0f V" % (apart, peak))
    assert peak > 150 and apart < 40, "the slave doesn't follow the master's sync signal: %.0f of %.0f V apart" % (apart, peak)


@two
def test_short_steps_lose_nothing(c):
    """Of the harness: however finely a scenario steps, each ARM gets all that its DSP sent."""
    for _ in range(100):
        c.run(2)
        assert [u.seen for u in c.unit] == [len(u.dsp.tx) for u in c.unit]


# ---- controls: without the cable, or one wire of it

@two
def test_without_can_no_setting_follows_and_the_slave_reports_E008(c):
    master, slave = c.master, c.slave
    c.cut(c.unit.index(slave), P.CAN)
    assert follows(c, master, slave, 105, 25) is None
    assert c.until(lambda: 8 in slave.faults, 8000, 200), state(c)


@two
def test_without_sync_the_slave_reports_E028(c):
    slave = c.slave
    c.cut(c.unit.index(slave), P.SYNC)
    assert c.until(lambda: 28 in slave.faults, 3000, 100), state(c)


@two
def test_without_the_switch_wire_the_slave_reports_E029(c):
    slave = c.slave
    c.cut(c.unit.index(slave), P.SWITCH)
    c.run(1000)
    assert not slave.faults, state(c)                                                   # not missed until it is used
    c.master.dsp.grid = 0
    assert c.until(lambda: 29 in slave.faults, 3000, 100), state(c)


@two
def test_cable_pulled_makes_two_masters_and_replugged_one(c):
    slave = c.slave
    c.cut(c.unit.index(slave))
    t = c.until(lambda: slave.role == "master", 2000)
    assert t and t < 2000, state(c)                                                     # it takes over in 0.1 s, IR 113 follows
    # docs/31 Q135: both run on as masters, and neither reports anything. After some boots the new master leaves the grid for a second first.
    c.run(4000)
    assert [(u.role, u.count, u.mode, u.faults) for u in c.unit] == [("master", 1, "on grid", set())] * 2, state(c)
    c.mend(c.unit.index(slave))
    assert c.until(lambda: c.joined, 5000), state(c)


def test_factory_quirk_finding_60Hz_undoes_battery_shared():
    """docs/31 Q134. The control is the same with a 50 Hz grid, which is the default, so the DSP has nothing to correct."""
    if L.available():
        raise Skip(L.available())
    if L.DSP_IMAGE != L.KNOWN_DSP:
        raise Skip("a quirk of the known build; not seen with ARM 0x06 and DSP 0x08")
    lone = P.Cable(1)
    lone.run(300)

    def shared(hz):
        def f(c):
            u = c.unit[0]
            u.dsp.hz = hz
            u.set(0, 0x99C0)
            c.run(2000)                                 # so that the DSP finds the 60 Hz soon after HR 112; 1750 to 2250 ms do
            u.set(112, 1)
            before = u.read(3, 110)[0]
            c.run(4500)
            return before >> 3 & 1, u.read(3, 110)[0] >> 3 & 1, u.read(3, 91)[0]
        return f
    got = L.forked(lone, {"60": shared(60.0), "50": shared(50.0)})
    assert not any(e for _, _, e in got.values()), got
    assert got["50"][1] == (1, 1, 50) and got["60"][1] == (1, 0, 60), got


if __name__ == "__main__":
    scenarios.main(__name__)
