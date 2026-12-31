#!/usr/bin/env python3
"""What is on the simulated bench. A test run chooses it, a test says what it needs. How and why, and what is planned: docs/87.

    make test-benches                           # every named bench below
    make test-benches BENCH=parallel            # one, or several with commas
    make test-benches BATTERIES=3               # the classic one with three batteries; or BENCH=parallel BATTERIES=3

    make test-benches BENCH=18kpv               # an 18kPV with two batteries
    make test-benches BENCH=6000xp              # a 6000XP with two batteries; 6000xp-lead-acid without

    make test-benches ARM=06 DSP=08             # the classic one with these firmware versions, or paths to image files

    make test-benches BENCH=18kpv ARM=2A DSP=2B # App and DSP have to fit, see docs/87

    make test-benches BENCH=xr60                # an XR 60 with its battery; xr60-lead-acid without what the battery says
    make test-gridboss GRIDBOSS=14              # a GridBOSS with an 18kPV and its batteries, and a GridBOSS alone, with this GridBOSS firmware

    b = bench.BENCHES["classic"].but(protocol="lux")
    k = b.on_grid()                             # booted, from build/ if possible

on_grid() returns a dsp_link.Link, or a parallel_link.Cable with several inverters. Both have unit (the list of inverters), master, ms, run() and
until(). The batteries are on unit[0]. With a GridBOSS it returns a gridboss_link.Site or, without an inverter, a gridboss_link.GridBoss: there the
grid, the generator and the loads are inputs of k.gridboss, so tests for "every inverter" don't fit, and chosen() leaves these benches out.
"""
import dataclasses
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bms_sim                                                                          # noqa: E402
import dsp18k_link                                                                      # noqa: E402
import dsp6k_link                                                                       # noqa: E402
import dsp_link                                                                         # noqa: E402
import dspxr_link                                                                       # noqa: E402
import gridboss_link                                                                    # noqa: E402
import parallel_link                                                                    # noqa: E402

# name: the protocol chosen on the battery's panel, the inverter's lithium brand (HR 0 bits 10-14)
PROTOCOLS = {"eg4": (bms_sim.EG4, 1), "lux": (bms_sim.LUX, 6)}

# name: where on_grid() is, and the class it returns
MODELS = {"12000xp": (dsp_link, dsp_link.Link), "18kpv": (dsp18k_link, dsp18k_link.Link18k), "6000xp": (dsp6k_link, dsp6k_link.Link6k),
          "xr60": (dspxr_link, dspxr_link.LinkXr)}
GRIDBOSS = "gridboss"                           # the model of a bench without an inverter

PCS = os.path.join(os.environ.get("LXP_FACTORY_DIR", os.path.join(dsp_link.ROOT, "..", "lxp-factory")), "firmware_archive", "PCS")
PRIVATE = os.path.join(PCS, "..", "..", "12000xp")              # the pair that EG4 gave out: ARM 07, DSP 04 and 09
FILES = {"12000xp": {"arm": "CEAA/*_ceaa-%sxx_*.hex", "dsp": "CEAA/*_CEAA-xx%s_*.hex"},
         "18kpv": {"arm": "FAAB/*_FAAB-%sxx_*.hex", "dsp": "FAAB/*_fAAB-xx%s_*.hex"},        # fAAB: for the DSP chip that dsp18k_link.py has
         "6000xp": {"arm": "CCAA/*_ccaa-xx%sxx_*.hex", "dsp": "CCAA/*_CCAA-xxxx%s_*.hex", "pv": "CBAA/*_CBAA-%sxxxx*.hex"},
         "xr60": {"arm": "FCAA/*_FCAA-%sxx_*.hex", "dsp": "FCAA/*_FCAA-xx%s_*.hex"},
         GRIDBOSS: {"gridboss": "IAAB/*_IAAB-%sxx*.hex"}}


def firmware(chip, version, model="12000xp"):
    """The vendor's file for chip "arm", "dsp" or "gridboss", or "pv" for the 6000XP's PV controller, and a version such as "06". If there is none, a path that says what is missing. Of several builds
    for the 18kPV and the 6000XP the newest, without the LUMA ones, which are for one utility."""
    name = os.path.join(PCS, FILES[GRIDBOSS if chip == GRIDBOSS else model][chip] % version)
    if model == "18kpv":
        found = [f for f in glob.glob(name) if "LUMA" not in f and "unpacked" not in f]
        found.sort(key=lambda f: re.findall(r"_(20\d{6})", f)[-1:], reverse=True)
    elif model == "6000xp" or chip == GRIDBOSS:
        found = sorted(glob.glob(name), reverse=True)                                   # lux..., then eg4..., which has only older builds of the same
    elif model == "xr60":
        found = sorted(glob.glob(name))
    else:
        found = sorted(glob.glob(name) + glob.glob(os.path.join(PRIVATE, chip + "-firmware", os.path.basename(name)[2:])))
    return os.path.normpath((found or [name])[0])


def after_1c(path):
    """An 18kPV file's side of the step from 1C to 1E, or None if its name doesn't tell. App and DSP must be on the same: across it the DSP's
    values moved, and with an older App the DSP takes a main breaker of 50 A (docs/changelog/18kpv.md)."""
    version = re.search(r"AAB[-_](?:xx([0-9A-F]{2})|([0-9A-F]{2})xx)_", os.path.basename(path))
    return version and int(version[1] or version[2], 16) >= 0x1E


def settings_6000xp(chip, path):
    """Which App a 6000XP's DSP waits for (0x10, 0x12 or 0x14 and newer), or which the App is; None if the file's name doesn't tell. From DSP 12
    on it stays in standby until it has a group of settings that older Apps don't send (docs/changelog/6000xp.md)."""
    version = re.search(r"-xx([0-9A-F]{2})xx" if chip == "arm" else r"-xxxx([0-9A-F]{2})", os.path.basename(path))
    if not version:
        return None
    n = int(version[1], 16)
    return n if chip == "arm" else 0x14 if n >= 0x14 else 0x12 if n == 0x12 else 0


NEWEST = "16"                                   # the GridBOSS version of gridboss_link.KNOWN


@dataclasses.dataclass(frozen=True)
class Bench:
    model: str = "12000xp"                      # or "18kpv", "6000xp" or "xr60"
    inverters: int = 1                          # 2 or more: joined by the parallel cable
    batteries: int = 2                          # one bank for all inverters, own firmware, DIP switches 1, 2 ...; 0 = lead-acid, no BMS
                                                # the XR 60 has one, and what says its lines there is ours (dspxr_link.py)
    protocol: str = "eg4"
    brand: str = ""                             # what the inverter calls it, HR 0 bits 10-14. "" = what fits the protocol, or the XR 60's own
    arm: str = ""                               # the inverters' App and DSP: a version ("06"), looked up in ../lxp-factory, or a file.
    dsp: str = ""                               # "" = the reference image, or $ARM_IMAGE and $DSP_IMAGE. Versions that fit: docs/changelog
    pv: str = ""                                # the 6000XP's PV controller, in the same way; or "stand-in"
    gridboss: str = ""                          # a GridBOSS's version ("14") or file: the inverter hangs on it. "" = none

    def __post_init__(self):                    # our limits: a simulated second costs about 0.25 s for each inverter and 0.03 s for each battery
        if self.model == GRIDBOSS:
            if self.inverters or self.batteries or self.arm or self.dsp or self.pv or not self.gridboss:
                raise ValueError("a GridBOSS alone has GRIDBOSS= and no INVERTERS, BATTERIES, ARM, DSP or PV")
            return
        if self.gridboss and self.model != "18kpv":
            raise ValueError("GRIDBOSS: only with an 18kPV here, or alone. BENCH=gridboss or BENCH=gridboss-alone")
        if self.model not in MODELS:
            raise ValueError("model: %s, not %s" % (" or ".join(MODELS), self.model))
        if self.model != "12000xp" and self.inverters > 1:
            raise ValueError("INVERTERS: only the 12000XP can be in parallel here")
        if self.model == "xr60" and self.batteries > 1:
            raise ValueError("BATTERIES: an XR 60 has one, not %d" % self.batteries)
        if self.model == "18kpv":
            sides = [after_1c(self.images.get(chip, image)) for chip, image in zip(("arm", "dsp"), self.reference)]
            if None not in sides and sides[0] != sides[1]:
                raise ValueError("ARM and DSP: both up to 1C or both from 1E on, not %s with %s" % tuple(v or "the reference" for v in (self.arm, self.dsp)))
        if self.model == "6000xp":
            app, needs = (settings_6000xp(chip, self.images.get(chip, image)) for chip, image in zip(("arm", "dsp"), self.reference))
            if None not in (app, needs) and app < needs:
                raise ValueError("ARM and DSP: this DSP needs App %02X or newer, not %02X" % (needs, app))
        if self.pv and self.model != "6000xp":
            raise ValueError("PV: only the 6000XP has a processor of its own for it here")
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
        name = next((n for n, b in BENCHES.items() if bool(b.gridboss) == bool(self.gridboss) and b == self.but(arm="", dsp="", pv="", gridboss=b.gridboss)), None)
        what = "%d x %s" % (self.batteries, self.protocol) if self.batteries else "lead-acid"
        what += ", brand %s" % self.brand if self.brand else ""
        other = ["%s %s" % (chip, os.path.basename(v)) for chip, v in (("App", self.arm), ("DSP", self.dsp), ("PV", self.pv), ("GridBOSS", self.gridboss)) if v and not (chip == "GridBOSS" and v == NEWEST)]
        return ", ".join([name or "%d %s%s, %s" % (self.inverters, "inverter" if self.model == "12000xp" else self.model, "s" * (self.inverters > 1), what)] + other)

    @property
    def reference(self):
        """The ARM and DSP images it runs without `arm` and `dsp`."""
        if self.model == GRIDBOSS:
            return gridboss_link.GridBoss.IMAGES
        return gridboss_link.Site.IMAGES if self.gridboss else MODELS[self.model][1].IMAGES

    @property
    def images(self):
        """{"arm": file, "dsp": file, "pv": file, "gridboss": file}, without those that are the reference."""
        chips = ("arm", self.arm), ("dsp", self.dsp), ("pv", self.pv), (GRIDBOSS, "" if self.gridboss == NEWEST else self.gridboss)
        return {chip: v if os.path.exists(v) or v == "stand-in" else firmware(chip, v, self.model) for chip, v in chips if v}

    @property
    def bms(self):
        """What on_grid() has to know of the batteries."""
        protocol, brand = PROTOCOLS[self.protocol]
        if self.model == "xr60":
            brand = dspxr_link.BRAND
        return dict(bms=self.batteries, protocol=protocol, brand=int(self.brand or brand))

    def on_grid(self):
        options = self.images
        if self.batteries:
            options.update(self.bms)
        if self.model == GRIDBOSS:
            return dsp_link.prebooted(gridboss_link.alone, gridboss_link.GridBoss, **options)
        if self.gridboss:
            return dsp_link.prebooted(gridboss_link.on_grid, gridboss_link.Site, **{"bms": 0, **options})
        if self.inverters == 1:
            module, cls = MODELS[self.model]
            return dsp_link.prebooted(module.on_grid, cls, **options)
        return dsp_link.prebooted(parallel_link.on_grid, parallel_link.Cable, n=self.inverters, limit=30000, **options)


BENCHES = {"classic": Bench(), "lead-acid": Bench(batteries=0), "parallel": Bench(inverters=2), "18kpv": Bench(model="18kpv"),
           "6000xp": Bench(model="6000xp"), "6000xp-lead-acid": Bench(model="6000xp", batteries=0),
           "xr60": Bench(model="xr60", batteries=1), "xr60-lead-acid": Bench(model="xr60", batteries=0),
           "gridboss": Bench(model="18kpv", gridboss=NEWEST), "gridboss-alone": Bench(model=GRIDBOSS, inverters=0, batteries=0, gridboss=NEWEST)}


def _names():
    names = [n for n in os.environ.get("BENCH", "").split(",") if n]
    for n in names:
        if n not in BENCHES:
            raise ValueError("no bench %s; there are %s" % (n, ", ".join(BENCHES)))
    return names


def changes():
    """The fields set in the environment, by their names in capitals: MODEL, BATTERIES, INVERTERS, PROTOCOL, BRAND, ARM, DSP, GRIDBOSS."""
    return {f.name: type(f.default)(v) for f in dataclasses.fields(Bench) if (v := os.environ.get(f.name.upper()))}


def chosen():
    """The benches for a test that runs on many: $BENCH, all of them, or with only a field set the classic one with that change."""
    names = _names() or (["classic"] if changes() else [n for n, b in BENCHES.items() if not b.gridboss])
    if any(BENCHES[n].gridboss for n in names):
        raise ValueError("a bench with a GridBOSS has its own tests: make test-gridboss")
    return [BENCHES[n].but(**changes()) for n in names]
