#!/usr/bin/env python3
"""What is on the simulated bench. A test run chooses it, a test says what it needs. How and why, and what is planned: docs/87.

    make test-benches                           # every named bench below
    make test-benches BENCH=parallel            # one, or several with commas
    make test-benches BATTERIES=3               # the classic one with three batteries; or BENCH=parallel BATTERIES=3

    make test-benches BENCH=18kpv               # an 18kPV with two batteries

    make test-benches ARM=06 DSP=08             # the classic one with these firmware versions, or paths to image files

    b = bench.BENCHES["classic"].but(protocol="lux")
    k = b.on_grid()                             # booted, from build/ if possible

on_grid() returns a dsp_link.Link, or a parallel_link.Cable with several inverters. Both have unit (the list of inverters), master, ms, run() and
until(). The batteries are on unit[0].
"""
import dataclasses
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bms_sim                                                                          # noqa: E402
import dsp18k_link                                                                      # noqa: E402
import dsp_link                                                                         # noqa: E402
import parallel_link                                                                    # noqa: E402

# name: the protocol chosen on the battery's panel, the inverter's lithium brand (HR 0 bits 10-14)
PROTOCOLS = {"eg4": (bms_sim.EG4, 1), "lux": (bms_sim.LUX, 6)}

# name: where on_grid() is, and the class it returns
MODELS = {"12000xp": (dsp_link, dsp_link.Link), "18kpv": (dsp18k_link, dsp18k_link.Link18k)}

ARCHIVE = os.path.join(os.environ.get("LXP_FACTORY_DIR", os.path.join(dsp_link.ROOT, "..", "lxp-factory")), "firmware_archive", "PCS", "CEAA")
PRIVATE = os.path.join(ARCHIVE, "..", "..", "..", "12000xp")    # the pair that EG4 gave out: ARM 07, DSP 04 and 09


def firmware(chip, version):
    """The vendor's file for chip "arm" or "dsp" and a version such as "06". If there is none, a path that says what is missing."""
    name = {"arm": "ceaa-%sxx_*.hex", "dsp": "CEAA-xx%s_*.hex"}[chip] % version
    found = sorted(glob.glob(os.path.join(ARCHIVE, "*_" + name)) + glob.glob(os.path.join(PRIVATE, chip + "-firmware", name)))
    return os.path.normpath((found or [os.path.join(ARCHIVE, name)])[0])


@dataclasses.dataclass(frozen=True)
class Bench:
    model: str = "12000xp"                      # or "18kpv"
    inverters: int = 1                          # 2 or more: joined by the parallel cable
    batteries: int = 2                          # one bank for all inverters, own firmware, DIP switches 1, 2 ...; 0 = lead-acid, no BMS
    protocol: str = "eg4"
    arm: str = ""                               # the inverters' App and DSP: a version ("06"), looked up in ../lxp-factory, or a file.
    dsp: str = ""                               # "" = the reference image, or $ARM_IMAGE and $DSP_IMAGE. Versions that fit: docs/changelog

    def __post_init__(self):                    # our limits: a simulated second costs about 0.75 s for each inverter and 0.5 s for each battery
        if self.model not in MODELS:
            raise ValueError("model: %s, not %s" % (" or ".join(MODELS), self.model))
        if self.model != "12000xp" and self.inverters > 1:
            raise ValueError("INVERTERS: only the 12000XP can be in parallel here")
        if self.model != "12000xp" and not all(v == "" or os.path.exists(v) for v in (self.arm, self.dsp)):
            raise ValueError("ARM and DSP: versions are looked up for the 12000XP only. For the %s give files" % self.model)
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
        name = next((n for n, b in BENCHES.items() if b == self.but(arm="", dsp="")), None)
        what = "%d x %s" % (self.batteries, self.protocol) if self.batteries else "lead-acid"
        other = ["%s %s" % (chip, os.path.basename(v)) for chip, v in (("App", self.arm), ("DSP", self.dsp)) if v]
        return ", ".join([name or "%d %s%s, %s" % (self.inverters, "inverter" if self.model == "12000xp" else self.model, "s" * (self.inverters > 1), what)] + other)

    @property
    def reference(self):
        """The ARM and DSP images it runs without `arm` and `dsp`."""
        return MODELS[self.model][1].IMAGES

    @property
    def images(self):
        """{"arm": file, "dsp": file}, without those that are the reference."""
        return {chip: v if os.path.exists(v) else firmware(chip, v) for chip, v in (("arm", self.arm), ("dsp", self.dsp)) if v}

    def on_grid(self):
        options = self.images
        if self.batteries:
            protocol, brand = PROTOCOLS[self.protocol]
            options.update(bms=self.batteries, protocol=protocol, brand=brand)
        if self.inverters == 1:
            module, cls = MODELS[self.model]
            return dsp_link.prebooted(module.on_grid, cls, **options)
        return dsp_link.prebooted(parallel_link.on_grid, parallel_link.Cable, n=self.inverters, limit=30000, **options)


BENCHES = {"classic": Bench(), "lead-acid": Bench(batteries=0), "parallel": Bench(inverters=2), "18kpv": Bench(model="18kpv")}


def _names():
    names = [n for n in os.environ.get("BENCH", "").split(",") if n]
    for n in names:
        if n not in BENCHES:
            raise ValueError("no bench %s; there are %s" % (n, ", ".join(BENCHES)))
    return names


def changes():
    """The fields set in the environment, by their names in capitals: MODEL, BATTERIES, INVERTERS, PROTOCOL, ARM, DSP."""
    return {f.name: type(f.default)(v) for f in dataclasses.fields(Bench) if (v := os.environ.get(f.name.upper()))}


def chosen():
    """The benches for a test that runs on many: $BENCH, all of them, or with only a field set the classic one with that change."""
    names = _names() or (["classic"] if changes() else list(BENCHES))
    return [BENCHES[n].but(**changes()) for n in names]
