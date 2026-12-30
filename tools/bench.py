#!/usr/bin/env python3
"""What is on the simulated bench. A test run chooses it, a test says what it needs. How and why, and what is planned: docs/87.

    make test-benches                           # every named bench below
    make test-benches BENCH=parallel            # one, or several with commas
    make test-benches BATTERIES=3               # the classic one with three batteries; or BENCH=parallel BATTERIES=3

    b = bench.BENCHES["classic"].but(protocol="lux")
    k = b.on_grid()                             # booted, from build/ if possible

on_grid() returns a dsp_link.Link, or a parallel_link.Cable with several inverters. Both have unit (the list of inverters), master, ms, run() and
until(). The batteries are on unit[0].
"""
import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bms_sim                                                                          # noqa: E402
import dsp_link                                                                         # noqa: E402
import parallel_link                                                                    # noqa: E402

# name: the protocol chosen on the battery's panel, the inverter's lithium brand (HR 0 bits 10-14)
PROTOCOLS = {"eg4": (bms_sim.EG4, 1), "lux": (bms_sim.LUX, 6)}


@dataclasses.dataclass(frozen=True)
class Bench:
    inverters: int = 1                          # 2 or more: joined by the parallel cable
    batteries: int = 2                          # one bank for all inverters, own firmware, DIP switches 1, 2 ...; 0 = lead-acid, no BMS
    protocol: str = "eg4"

    def __post_init__(self):                    # our limits: a simulated second costs about 0.75 s for each inverter and 0.5 s for each battery
        if not 1 <= self.inverters <= 4:
            raise ValueError("inverters: 1 to 4, not %s" % self.inverters)
        if not 0 <= self.batteries <= 16:
            raise ValueError("batteries: 0 to 16, not %s" % self.batteries)
        if self.protocol not in PROTOCOLS:
            raise ValueError("protocol: %s, not %s" % (" or ".join(PROTOCOLS), self.protocol))

    @classmethod
    def from_env(cls):
        """The one bench for this run: $BENCH or the classic one, with the changes from changes()."""
        names = _names() or ["classic"]
        if len(names) > 1:
            raise ValueError("one BENCH here, not %s" % ", ".join(names))
        return BENCHES[names[0]].but(**changes())

    def but(self, **fields):
        return dataclasses.replace(self, **fields)

    def __str__(self):
        name = next((n for n, b in BENCHES.items() if b == self), None)
        what = "%d x %s" % (self.batteries, self.protocol) if self.batteries else "lead-acid"
        return name or "%d inverter%s, %s" % (self.inverters, "s" * (self.inverters > 1), what)

    def on_grid(self):
        options = {}
        if self.batteries:
            protocol, brand = PROTOCOLS[self.protocol]
            options = dict(bms=self.batteries, protocol=protocol, brand=brand)
        if self.inverters == 1:
            return dsp_link.prebooted(**options)
        return dsp_link.prebooted(parallel_link.on_grid, parallel_link.Cable, n=self.inverters, limit=30000, **options)


BENCHES = {"classic": Bench(), "lead-acid": Bench(batteries=0), "parallel": Bench(inverters=2)}


def _names():
    names = [n for n in os.environ.get("BENCH", "").split(",") if n]
    for n in names:
        if n not in BENCHES:
            raise ValueError("no bench %s; there are %s" % (n, ", ".join(BENCHES)))
    return names


def changes():
    """The fields set in the environment, by their names in capitals: BATTERIES, INVERTERS, PROTOCOL."""
    return {f.name: type(f.default)(v) for f in dataclasses.fields(Bench) if (v := os.environ.get(f.name.upper()))}


def chosen():
    """The benches for a test that runs on many: $BENCH, all of them, or with only a field set the classic one with that change."""
    names = _names() or (["classic"] if changes() else list(BENCHES))
    return [BENCHES[n].but(**changes()) for n in names]
