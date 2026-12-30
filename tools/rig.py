#!/usr/bin/env python3
"""What is on the simulated bench: a test run chooses it, a test says what it needs. Plan and open questions: docs/87.

    make test-bms-packs                         # 2 batteries
    make test-bms-packs BATTERIES=3             # or BATTERIES=3 python3 tests/...

    r = rig.Rig.from_env()                      # the run's choice, or the defaults
    r.but(protocol="lux").on_grid()             # a booted dsp_link.Link, kept in build/ for next time
"""
import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bms_sim                                                                          # noqa: E402
import dsp_link                                                                         # noqa: E402

# name: the protocol chosen on the battery's panel, the inverter's lithium brand (HR 0 bits 10-14)
PROTOCOLS = {"eg4": (bms_sim.EG4, 1), "lux": (bms_sim.LUX, 6)}


@dataclasses.dataclass(frozen=True)
class Rig:
    batteries: int = 2                          # with their own firmware, DIP switches 1, 2 ...; 0 = lead-acid, no BMS
    protocol: str = "eg4"

    def __post_init__(self):
        if not 0 <= self.batteries <= 16:       # our limit: each costs about 0.5 s per simulated second
            raise ValueError("batteries: 0 to 16, not %s" % self.batteries)
        if self.protocol not in PROTOCOLS:
            raise ValueError("protocol: %s, not %s" % (" or ".join(PROTOCOLS), self.protocol))

    @classmethod
    def from_env(cls):
        """A field's value is in the environment variable of its name in capitals. Unset or empty: the default."""
        return cls(**{f.name: type(f.default)(v) for f in dataclasses.fields(cls) if (v := os.environ.get(f.name.upper()))})

    def but(self, **changes):
        return dataclasses.replace(self, **changes)

    def __str__(self):
        return "%d batteries, %s" % (self.batteries, self.protocol) if self.batteries else "lead-acid battery"

    def on_grid(self):
        if not self.batteries:
            return dsp_link.prebooted()
        protocol, brand = PROTOCOLS[self.protocol]
        return dsp_link.prebooted(bms=self.batteries, protocol=protocol, brand=brand)
