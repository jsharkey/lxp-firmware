#!/usr/bin/env python3
"""Two or more 12000XPs in parallel: each one's ARM and DSP booted from reset (dsp_link.py), and the DSPs joined by the parallel cable.

    python3 tools/parallel_link.py [SECONDS]          # boot two, make them a parallel system, print the roles and the CAN traffic

The cable (docs/wiring/DSP-CAN-A-parallel.md) is CAN-A at 500 kbit/s and three wires that any unit pulls low and all read: a master is there, the
master's mains cycle, and "switch over now". All of it is modelled in dsp_link_native.c; every frame and every level comes from the DSPs' own code.
Images and Unicorn: as dsp_link.py. The units run in turn, one PWM period (52 us) each, on one clock.

    c = parallel_link.Cable(2)          # two units with power, not configured
    c.unit[1].write(112, 1)             # Modbus at the second unit's dongle port, while all units keep running
    c.cut(1)                            # pull its cable; c.cut(1, SYNC) breaks one wire
    c.frames                            # what was on the bus: (ms, unit, id, words)
    c = L.prebooted(on_grid, Cable, bms=2, limit=25000)     # on grid with a shared battery bank, from build/ if possible (dsp_link.py: prebooted)
    c.bank(50)                          # the bank's voltage, which both units measure

Each unit has its own output: they aren't tied together, and no current flows. So this tests who is master, what is said, and when the units switch,
not how they share a load.
"""
import collections
import ctypes
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp_link as L                                                                    # noqa: E402

_LOG = 4096
ROLES = {0: "none", 1: "master", 2: "slave"}                                            # IR 113 bits 0-1
HOST, SYNC, SWITCH, CAN = 1, 2, 4, 8          # the cable's wires
ALL = 15
CLOCK = 120000                                  # cycles per ms
Frame = collections.namedtuple("Frame", "ms unit id cls item to words")


class _Cable(ctypes.Structure):                 # cable_t in dsp_link_native.c
    _fields_ = ([("busy_until", ctypes.c_int64)] + [(n, ctypes.c_int32) for n in "sender sender_object frames".split()]
                + [("frame", L._Object), ("log_at", ctypes.c_int64 * _LOG), ("log_id", ctypes.c_uint32 * _LOG),
                   ("log_from", ctypes.c_int32 * _LOG), ("log_data", ctypes.c_uint8 * 8 * _LOG)])


def _native():
    lib = L._native()
    if lib.cable_size() != ctypes.sizeof(_Cable):
        raise RuntimeError("dsp_link_native.c and _Cable differ")
    return lib


class Unit(L.Link):
    """A Link whose DSP runs with the others on the cable."""
    cable = None

    def run(self, ms):
        self.cable.run(ms)

    def set(self, reg, value):
        if not self.write(reg, value):
            raise RuntimeError("HR %d = %#x was refused" % (reg, value))

    @property
    def faults(self):
        """The E0xx numbers it reports, from IR 60/61."""
        lo, hi = self.read(4, 60, 2)
        return {i for i in range(32) if (hi << 16 | lo) >> i & 1}

    @property
    def role(self):
        return ROLES.get(self.read(4, 113)[0] & 3)

    @property
    def count(self):
        """Units it knows of, itself included."""
        return self.read(4, 113)[0] >> 8


class Cable:
    def __init__(self, n=2, power=True, bms=0, protocol=0, **images):
        self.state, self.frames = _Cable(), []
        self.unit = [Unit(power=power, bms=0 if i else bms, protocol=protocol, **images) for i in range(n)]
        for i, u in enumerate(self.unit):
            u.cable = self
            # Real units never start in step. The DSP makes its id from timer values while it boots, and two equal ids can't both join.
            u.dsp.cycles = 977 * i
            u.dsp.plugged = ALL
            for pin in ("PC13", "PD8"):         # output switch on, rapid shutdown not pressed
                u.arm.sim.set_input(pin, 1)

    def saved(self):
        return bytes(self.state), self.frames, [u.saved() for u in self.unit]

    @classmethod
    def restored(cls, saved):
        c, (state, c.frames, units) = cls(0), saved
        ctypes.memmove(ctypes.addressof(c.state), state, len(state))
        c.unit = [Unit.restored(u) for u in units]
        for u in c.unit:
            u.cable = c
        return c

    def cut(self, i, wires=ALL):
        """Disconnect unit i from some of the cable's wires."""
        self.unit[i].dsp.plugged &= ~wires

    def bank(self, volts):
        for u in self.unit:
            u.dsp.battery = volts

    def mend(self, i):
        self.unit[i].dsp.plugged = ALL

    def run(self, ms):
        lib, n = _native(), len(self.unit)
        states = (ctypes.POINTER(L._State) * n)(*(ctypes.pointer(u.dsp.state) for u in self.unit))
        engines = (ctypes.c_void_p * n)(*(u.dsp.uc._uch for u in self.unit))
        failed = ctypes.c_int()
        for steps in itertools.zip_longest(*(u.steps(ms) for u in self.unit)):          # zip() would drop the end of the last step of all but one
            if len(set(steps)) != 1:
                raise RuntimeError("the ARMs are out of step: %s ms" % (steps,))
            err = lib.cable_run(engines, states, n, ctypes.byref(self.state), steps[0], ctypes.byref(failed))
            if err:
                self.unit[failed.value].dsp._check(err)
            for u in self.unit:
                u.dsp._check(0)                 # collects what its serial port sent
            self._log()

    def skip(self, seconds):
        """Link.skip() for every unit."""
        for u in self.unit:
            u.skip(seconds)

    def _log(self):
        s = self.state
        for i in range(len(self.frames), s.frames):
            k = i % _LOG
            d = bytes(s.log_data[k])
            w = [d[j] | d[j + 1] << 8 for j in range(0, 8, 2)]
            self.frames.append(Frame(s.log_at[k] // CLOCK, s.log_from[k], s.log_id[k], w[0] >> 10 & 15, w[0] >> 5 & 31, w[0] & 31, w[1:]))

    @property
    def ms(self):
        return self.unit[0].dsp.ms

    def until(self, f, limit, step=10):
        """Run until f() is true. Returns the ms it took, or None after `limit`."""
        return self.unit[0].until(f, limit, step)

    def parallel(self, system=1, battery=0x99C0):
        """Set up every unit as an installer would: 60 Hz, a lead-acid battery, HR 112, output on, AC First all day.

        HR 91 goes first, and gets time to reach the DSP: a DSP that finds 60 Hz on its own sends back all of settings group 1 as it knows it, which can
        undo HR 110 bit 3 (Battery shared, the gate of the settings sync) just after HR 112 set it. docs/31 Q134."""
        for u in self.unit:
            u.set(91, 60)
        self.run(6000)                                                                  # it took 4.5 s
        for u in self.unit:
            for reg, v in ((0, battery), (112, system), (21, 0x201), (152, 0), (153, 23 | 59 << 8)):
                u.set(reg, v)
            if u is self.unit[0]:
                self.run(2000)                                                          # a head start, so that it becomes the master

    @property
    def master(self):
        return next(u for u in self.unit if u.role == "master")

    @property
    def slave(self):
        return next(u for u in self.unit if u.role == "slave")

    @property
    def joined(self):
        """One master, the rest slaves, and all agree on how many there are."""
        n = len(self.unit)
        return (sorted(u.role for u in self.unit) == ["master"] + ["slave"] * (n - 1)
                and all(u.count == n for u in self.unit))


def on_grid(bms=0, limit=30000, n=2, protocol=0, brand=1, **images):
    """`n` units, booted, joined and on grid. bms: with that many EG4 batteries on the first, set to that CAN protocol, and none on the others;
    brand: the lithium brand set on every unit. limit: ms to get on grid. The master can take up to 25 s, long after the slave;
    why isn't known. See Cable.bank for the voltage that both measure."""
    c = Cable(n, bms=bms, protocol=protocol, **images)
    c.run(300)
    c.parallel(battery=0x82C0 | brand << 10 if bms else 0x99C0)
    if c.until(lambda: c.joined, 10000) is None:
        raise RuntimeError("no parallel system after %d ms: %s" % (c.ms, [(u.role, u.count) for u in c.unit]))
    if c.unit[0].role != "master":
        raise RuntimeError("the first unit, which has the batteries, is not the master: %s" % [u.role for u in c.unit])
    if c.until(lambda: all(u.dsp.bypass and u.mode == "on grid" for u in c.unit), limit) is None:
        raise RuntimeError("not on grid after %d ms: %s" % (c.ms, [u.mode for u in c.unit]))
    if not all(u.read(3, 110)[0] & 8 for u in c.unit):
        raise RuntimeError("a DSP undid HR 110 bit 3 (Battery shared), see parallel()")
    c.run(1000)
    return c


def main(a):
    if L.available():
        sys.exit(L.available())
    c = Cable()
    c.run(300)
    c.parallel()
    took = c.until(lambda: c.joined, 10000)
    print("joined after %s ms" % took)
    c.run(int(float(a[0]) * 1000) if a else 3000)
    for i, u in enumerate(c.unit):
        print("unit %d: %s of %d, %s, faults %08x, IR 113 = %#06x, lost %d frames"
              % (i, u.role, u.count, u.mode, u.read(4, 60, 2)[0] | u.read(4, 61)[0] << 16, u.read(4, 113)[0], u.dsp.can_lost))
    print("%d frames; (unit, class, item): how many" % len(c.frames))
    for k, v in sorted(collections.Counter((f.unit, f.cls, f.item) for f in c.frames).items()):
        print("  %s: %d" % (k, v))


if __name__ == "__main__":
    main(sys.argv[1:])
