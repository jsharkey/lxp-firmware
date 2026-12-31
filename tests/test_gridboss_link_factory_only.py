#!/usr/bin/env python3
"""The factory GridBOSS, alone on a grid, and as a site: with an 18kPV on its busbar and two EG4 batteries (tools/gridboss_link.py, docs/98).

    make test-gridboss
    make test-gridboss GRIDBOSS=14                  # with this GridBOSS firmware
    make test-gridboss BATTERIES=1 BENCH=gridboss   # the site only

A GridBOSS isn't an inverter: it has the grid, the generator and all loads on its own terminals, and no battery. So nothing of
test_benches_factory_only.py fits, and its tests are here. All processors run their own code: the GridBOSS's ARM, the inverter's ARM and DSP, and
the batteries' ARMs. Needs the vendor's files in ../lxp-factory and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import bench                                                                            # noqa: E402
from bench_runner import Suite                                                          # noqa: E402

ASKED, CHANGES = bench._names(), bench.changes()
SITE = [bench.BENCHES["gridboss"].but(**CHANGES)] if not ASKED or "gridboss" in ASKED else []
ALONE = [bench.BENCHES["gridboss-alone"].but(gridboss=CHANGES.get("gridboss", bench.NEWEST))] if not ASKED or "gridboss-alone" in ASKED else []
suite = Suite(globals(), SITE + ALONE, "GridBOSS, alone and with an 18kPV and its batteries")
W000 = 1 << 0
SECOND = 1000


def near(got, want, within):
    return all(abs(g - w) <= within for g, w in zip(got, want, strict=True))


def faults(k):
    """The GridBOSS's own fault and warning words, IR 122-125."""
    return k.gridboss.read(4, 122, 4)


def alone(f):
    return suite.scenario(inverters=0, benches=ALONE)(f)


def site(**needs):
    return suite.scenario(benches=SITE, **needs)


# ---- alone

@alone
def test_reports_its_firmware_version(k):
    version = re.search(r"IAAB-([0-9A-F]{2})xx", os.path.basename(k.path))[1]
    assert "%02X" % (k.read(3, 9)[0] >> 8) == version, k.read(3, 9)


@alone
def test_measures_every_terminal(k):
    """Different power on each leg of every terminal, so that a wrong leg, sign or terminal shows. The grid carries the sum."""
    k.grid, k.backup, k.nonbackup = (121, 118), (1200, 2400), (3000, 600)
    ports = [(600, 1200), (1800, 960), (2400, 720), (480, 3000)]
    assert k.write(20, 0x55) and k.write(229, 0xFF)                                     # all four are smart loads, on whenever there is a grid
    for i, watts in enumerate(ports):
        k.smart(i + 1, watts)
    assert k.until(lambda: all(k.closed["port%d" % i] for i in (1, 2, 3, 4)), 5000, 20) is not None, k.closed
    k.run(2000)
    assert near(k.read(4, 1, 9), [2390, 2390, 0, 1210, 1180, 1210, 1180, 0, 0], 4), k.read(4, 1, 9)
    share = 121 / 120, 118 / 120                                                        # the loads are resistors
    amps = [10 * w / 120 * share[leg] for pair in [k.b.backup] + ports for leg, w in enumerate(pair)]
    got = k.read(4, 10, 16)
    assert near(got[6:], amps, 3), (got[6:], amps)
    other = [10 * w / 120 * share[leg] for leg, w in enumerate(k.b.nonbackup)]
    total = [sum(amps[leg::2]) + other[leg] for leg in (0, 1)]
    assert near(got[:4], total + other, 6) and got[4:6] == [0, 0], (got[:6], total, other)
    watts = [w * share[leg] ** 2 for pair in ports for leg, w in enumerate(pair)]
    assert near(k.read(4, 34, 8), watts, 40), (k.read(4, 34, 8), watts)


@alone
def test_opens_when_the_grid_goes(k):
    k.moves()
    k.grid, start = 0, k.arm.end / k.arm.tick
    assert k.until(lambda: not k.closed["grid"], 200, 1) is not None
    (at, relay, on), = k.moves()
    assert (relay, on) == ("grid", False) and 5 < at - start < 40, (at - start, relay, on)
    k.run(1000)
    assert max(k.read(4, 1, 2)) < 50 and not any(k.closed.values()), (k.read(4, 1, 2), k.closed)
    return at - start


@alone
def test_follows_the_grids_frequency(k):
    k.hz = 59.8
    k.run(4000)
    assert abs(k.read(4, 128)[0] - 5980) < 6 and k.closed["grid"], k.read(4, 128, 3)


# ---- the site

@site()
def test_finds_its_inverter_and_shares_the_grid(k):
    """No fault on either side, W000 (no inverter) is off, and the grid gives what the loads and the battery charger take."""
    g, u = k.gridboss, k.inverter
    g.nonbackup, g.backup = 2000, 3000
    k.run(4000)
    fault, more, warn, _ = faults(k)
    assert (fault, more) == (0, 0) and not warn & W000 and u.mode == "on grid" and u.read(4, 60, 4) == [0] * 4, (faults(k), u.mode, u.read(4, 60, 4))
    assert u.dsp.watts < -300, u.dsp.watts                                              # it charges
    grid = sum(g.read(4, 26, 2))
    wants = 2000 + 3000 - u.dsp.watts
    assert abs(grid - wants) < 250, (grid, wants)                                       # the difference: its losses, and the charge still rises
    return grid


@site(batteries=2)
def test_backup_rides_through_an_outage_on_the_batteries(k):
    """The GridBOSS opens, the inverter carries the backup side through the busbar, and both batteries stay reported. Back on grid after HR 24."""
    g, u = k.gridboss, k.inverter
    g.backup, g.nonbackup = 5000, 2000
    k.run(2000)
    g.moves()
    g.grid, start, live = 0, k.ms, []
    while k.ms - start < 300:
        k.run(1)
        live.append(abs(g.busbar))                                                    # its peak is 339 V
    dark = max(len(run) for run in "".join("x" if v < 100 else " " for v in live).split(" "))       # ms; a crossing of the wave takes under 2
    assert 3 < dark < 40 and max(live[-20:]) > 300, (dark, [round(v) for v in live[:80]])
    k.run(4000)
    volts, amps = g.read(4, 1, 9), g.read(4, 10, 8)
    assert u.mode == "off grid" and near(volts[:2] + volts[5:7], [0, 2400, 1200, 1200], 25), (u.mode, volts)
    assert near(amps, [0, 0, 0, 0, 0, 0, 208, 208], 5), amps                            # the non-backup side is dark
    assert 5000 < u.dsp.watts < 5800 and faults(k)[:2] == [0, 0] and u.read(4, 60, 2) == [0, 0], (u.dsp.watts, faults(k), u.read(4, 60, 2))
    assert u.read(4, 97)[0] == 280 * len(k.stack.packs), u.read(4, 97)

    # The relay may only close when both waves match: within 20 degrees here, which is 118 V at most. It is 15.6 with App 16 (docs/98, open points).
    g.grid, apart, start, wire = 240, None, k.ms, None
    while not g.closed["grid"]:
        assert k.ms - start < 20000, "not back on the grid"
        apart = abs(g.busbar - 240 * math.sqrt(2) * math.sin(2 * math.pi * g.b.src[0].phase))
        k.run(1)
        if wire is None and any(r.low for r in g.b.ring[:g.b.ring_n]):
            wire = k.ms
    waited = k.ms - start
    assert wire and 5 < k.ms - wire < 20, "the relay (10 ms) didn't follow the inverter's switch-over wire"
    assert apart < 118, "closed with %.0f V across the contacts" % apart
    assert k.until(lambda: u.mode == "on grid", 15000, 50) is not None, (u.mode, u.read(4, 60, 4))
    k.run(3000)
    assert u.dsp.watts < 100 and faults(k)[:2] == [0, 0] and u.read(4, 60, 2) == [0, 0], (u.dsp.watts, faults(k))
    return "dark %d ms, back after %d ms, %.0f V across the contacts" % (dark, waited, apart)


@site()
def test_pulled_cable_stops_the_inverter_until_it_is_back(k):
    """Without the parallel cable: W000 on the GridBOSS, which keeps the loads on the grid, and a fault on the inverter. Both go by themselves."""
    g, u = k.gridboss, k.inverter
    k.cable = False
    assert k.until(lambda: faults(k)[2] & W000, 5000, 100) is not None and k.until(lambda: u.mode == "fault", 5000, 100) is not None, (faults(k), u.mode)
    k.run(2000)
    assert g.closed["grid"] and not u.dsp.switching and near(g.read(4, 5, 3), [1200] * 3, 10), (g.closed, g.read(4, 5, 3))
    k.cable = True
    assert k.until(lambda: not faults(k)[2] & W000, 5000, 100) is not None, faults(k)
    assert k.until(lambda: u.mode == "on grid", 20 * SECOND, 100) is not None, (u.mode, u.read(4, 60, 4))
    assert u.read(4, 60, 2) == [0, 0] and faults(k)[:2] == [0, 0], (u.read(4, 60, 4), faults(k))


@site(batteries=1)
def test_smart_load_follows_the_batteries_charge(k):
    """HR 2101 bit 1: port 1 goes by the charge that the batteries report to the inverter, and that one to the GridBOSS. On at 90 %, off at 60 %."""
    g = k.gridboss

    def charge(percent):
        for p in k.stack.packs:
            p.board.set(soc=percent)
        return k.until(lambda: g.closed["port1"] == (percent > 90), 20 * SECOND, 100)
    assert g.write(20, 1) and g.write(2101, 2) and g.write(229, 1) and g.read(3, 230) == [90 | 60 << 8], g.read(3, 230)
    g.smart(1, 1200)
    k.run(3000)
    assert not g.closed["port1"], "on at 55 %"
    assert charge(95) is not None, "off at 95 %"
    k.run(1000)
    assert near(g.read(4, 18, 8), [50, 50] + [0] * 6, 2), g.read(4, 18, 8)
    assert charge(50) is not None, "on at 50 %"


if __name__ == "__main__":
    suite.main()
