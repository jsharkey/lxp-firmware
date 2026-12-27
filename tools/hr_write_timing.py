#!/usr/bin/env python3
"""When do the effects of a dongle HR write show up? (read-only RE tool)

hr_write_order.py calls each factory image's func-06 write handler in a bare
emulator, so it sees only what the handler does before it replies. This tool asks
the follow-up question: does anything change LATER, once the firmware's own tasks
run? It boots each image with its RTOS and SysTick running, injects one write
between two instructions, reads every HR 0-255 straight away, then lets the
firmware run and reads them again after 5, 20, 100, 400, 1500 and 4000 SysTicks
(and 8000 on the 18kPV). Any change against the immediate read-back that a
no-write control run doesn't also show is a deferred effect. It also logs the
first config-flash page program after the write: how long until the value is
persisted.

Each injected call (write or read) runs atomically: the CPU context, the RTOS
engine state and the stack / frame RAM are saved around it and restored after, so
the running firmware doesn't see the call happen. Only the settings it changes are
kept.

  --model 12k  ceaa-07xx_vE_260214.bin     factory_hmi.FactoryHmi boot, SysTick 1 ms
  --model 6k   ccaa-xx12xx_comm_250806.bin seg6k.Seg6k boot,           SysTick 1 ms
  --model 18k  FAAB-1Bxx_20240528_App.bin  App-only boot plus factory defaults (HR 11 = 2),
                                           SysTick 1 ms; run 4500 ticks first (see below)

A SysTick is 1 ms on every image: SYST_RVR + 1 is 120,000, 48,000 and 72,000, for 120, 48 and 72 MHz. The emulator runs
fewer instructions per tick than the real chip, so tick counts are faithful for
tick-scheduled work but not for code that busy-loops.

18kPV note: this harness's pre-made config flash isn't in the 18kPV's format.
About 3300 ticks after boot the firmware erases and rewrites that flash, and while
doing so reloads a few settings (e.g. HR 160, 233, 234) from defaults, with or
without a write. That's an artifact of the blank flash, not a write effect. The
tool waits 4500 ticks first, so tests start from flash the firmware formatted
itself.

Usage:
  python3 tools/hr_write_timing.py --model 12k
  python3 tools/hr_write_timing.py --model 18k 105=30 179=2048
Takes minutes per model (the 12000XP boot alone is ~20 s).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

IMAGES = {"12k": "reference/ceaa-07xx_vE_260214.bin",
          "18k": "reference/FAAB-1Bxx_20240528_App.bin",
          "6k": "reference/ccaa-xx12xx_comm_250806.bin"}
# Default tests: every side-effect source in write-order.md that the running state
# accepts, plus plain writes.
TESTS = {
    "12k": "112=1 226=4 110=1024 179=1 21=0 105=30 64=50 160=50",
    "6k": "112=1 226=4 110=1024 179=1 21=0 105=30 64=50 160=50",
    "18k": "1=8 179=2048 110=1026 21=32768 233=1 241=1 105=30 64=50 160=50 0=1",
}
RT = ("_exc_depth", "_thread_on_psp", "_msp", "_systick_due", "_pendsv_set")
SCRATCH = (0x2000e000, 0x20010000)       # stack top and request / response frames
NOISE = (12, 13, 14)                     # the clock registers tick on their own


class Live:
    def __init__(self, model):
        os.chdir(ROOT)
        self.model, img = model, IMAGES[model]
        os.environ["LXP_FACTORY_IMAGE"] = img
        from unicorn import UC_HOOK_CODE
        if model == "12k":
            from factory_hmi import FactoryHmi, TICK
            h = FactoryHmi(firmware=img, verbose=False)
            h.boot(cache=False)
            self.sim, self.tick, vt = h.sim, TICK, 0x08005000
        elif model == "6k":
            from seg6k import Seg6k, TICK, APP
            self.sim, self.tick, vt = Seg6k().boot().sim, TICK, APP
        else:
            from arm_sim import ArmSim
            from factory_hmi import FactoryHmi, CAN_BASE, CAN_END, FLASH_SR, TICK
            from unicorn import UC_HOOK_MEM_READ
            s = ArmSim.from_image(img)
            s.attach_config_flash(cs_pin="PA4", spi_base=0x40013000)
            s.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._can_ready, begin=CAN_BASE, end=CAN_END)
            s.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._flash_ready, begin=FLASH_SR, end=FLASH_SR + 3)
            s.enable_rtos(interval=TICK)
            s.enable_systick(interval=TICK)
            vt = 0x0800C800
            s.w32(0xE000ED08, vt)
            for fn in (lambda: s.run_reset(max_insn=2_000_000, vector_base=vt), lambda: s.run(6_000_000)):
                try:
                    fn()
                except Exception:                    # noqa: BLE001 -- boot runs to a budget
                    pass
            self.sim, self.tick = s, TICK
        self.ms = (self.sim.r32(0xE000E014) + 1) / 72e3
        self.ticks = 0
        st = self.sim.r32(vt + 0x3C) & ~1
        self.sim.uc.hook_add(UC_HOOK_CODE, self._on_tick, begin=st, end=st)
        if model == "18k":
            import trace18k as T
            self.T = T
            self.write(11, 2)                        # factory defaults, as Tracer(defaults=True)
            self.run_ticks(4500)
        else:
            import reg_ram_trace as R
            self.R = R
        self.progs = []
        dev = self.sim.spi_flash
        orig = dev.xfer

        def xfer(m):
            r = orig(m)
            if len(dev.cmd) == 4 and dev.cmd[0] == 0x02:      # PAGE PROGRAM
                self.progs.append(self.ticks)
            return r
        dev.xfer = xfer

    def _on_tick(self, *_):
        self.ticks += 1

    def atomic(self, fn):
        s = self.sim
        ctx = s.uc.context_save()
        rt = {a: getattr(s, a) for a in RT}
        irq = list(s._pending_irqs)
        mem = bytes(s.uc.mem_read(SCRATCH[0], SCRATCH[1] - SCRATCH[0]))
        keep18 = ([(a, bytes(s.uc.mem_read(a, n))) for a, n in ((0x20000200, 0x20), (0x20005d58, 0x200))]
                  if self.model == "18k" else [])
        s._exc_depth = 1                 # the RTOS engine must not stop the call for a pending tick
        pend = False
        try:
            r = fn()
            pend = s._pendsv_set
            return r
        finally:
            s.uc.mem_write(SCRATCH[0], mem)
            for a, b in keep18:
                s.uc.mem_write(a, b)
            s.uc.context_restore(ctx)
            for a, v in rt.items():
                setattr(s, a, v)
            s._pending_irqs = irq
            if pend:                     # keep a context switch the call asked for
                s._pendsv_set = True

    def read_all(self):
        s = self.sim

        def go():
            if self.model == "18k":
                s.call(self.T.SERIALIZER["hr"], (0, self.T.BANK, 0))
                b = s.rbytes(self.T.BANK, 0x200)
                return [b[2 * i] | b[2 * i + 1] << 8 for i in range(256)]
            out = []
            for r in range(256):
                try:
                    out.append(s.call(self.R.GETTER["hr"], (r,)) & 0xFFFF)
                except Exception:                    # noqa: BLE001
                    out.append(None)
            return out
        return self.atomic(go)

    def write(self, reg, val):
        """One func-06 write; returns the exception code, or None if accepted."""
        s = self.sim

        def go():
            if self.model == "18k":
                fr = 0x20000200
                s.wbytes(fr, bytes([1, 6]) + b"0123456789" + struct.pack("<HH", reg, val) + b"\0\0")
                s.wbytes(self.T.EXC_FLAG, b"\0")
                s.call(self.T.MB_WRITE, (fr, 0))
                return 3 if s.rbytes(self.T.EXC_FLAG, 1)[0] == 1 else None
            handler, flag = (0x0801f438, 0x2000db6d) if self.model == "12k" else (0x08036524, self.R.SIXK_FLAG)
            req, resp = 0x2000e800, 0x2000ec00
            s.uc.mem_write(flag, bytes([s.uc.mem_read(flag, 1)[0] & 0xFE]))   # dongle (SN) framing
            f = bytearray(0x40)
            f[0], f[1], f[2:12] = 1, 6, b"0123456789"
            struct.pack_into("<HH", f, 12, reg, val)
            s.uc.mem_write(req, bytes(f))
            s.call(handler, (0, req, resp))
            r = s.rbytes(resp, 0x10)
            return r[14] if r[1] & 0x80 else None
        return self.atomic(go)

    def run_ticks(self, n):
        t0, budget = self.ticks, 0
        while self.ticks - t0 < n and budget < n * self.tick * 4:
            try:
                self.sim.run(self.tick * 2)
            except Exception as e:                   # noqa: BLE001
                print("run stopped:", str(e)[:80])
                break
            budget += self.tick * 2
        return self.ticks - t0

    def snapshot(self):
        s = self.sim
        return (s.snapshot(), {a: getattr(s, a) for a in RT}, list(s._pending_irqs),
                self.ticks, bytes(s.spi_flash.mem))

    def restore(self, sn):
        st, rt, irq, t, fl = sn
        self.sim.restore(st)
        for a, v in rt.items():
            setattr(self.sim, a, v)
        self.sim._pending_irqs = list(irq)
        self.ticks = t
        self.sim.spi_flash.mem[:] = fl


def trial(L, base, w, steps):
    L.restore(base)
    L.progs.clear()
    t0 = L.ticks
    r0 = L.read_all()
    exc = L.write(*w) if w else None
    r1 = L.read_all()
    sync = {r: (r0[r], r1[r]) for r in range(256) if r0[r] != r1[r]}
    later, prev, done = [], r1, 0
    for st in steps:
        L.run_ticks(st - done)
        done = st
        r = L.read_all()
        d = {x: (prev[x], r[x]) for x in range(256) if prev[x] != r[x] and x not in NOISE}
        if d:
            later.append((L.ticks - t0, d))
        prev = r
    return exc, sync, later, (L.progs[0] - t0 if L.progs else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=sorted(IMAGES), required=True)
    ap.add_argument("writes", nargs="*", help="reg=val tests (default: the side-effect sources)")
    a = ap.parse_args()
    tests = [tuple(int(x, 0) for x in t.split("=")) for t in (a.writes or TESTS[a.model].split())]
    steps = [5, 20, 100, 400, 1500, 4000] + ([8000] if a.model == "18k" else [])
    L = Live(a.model)
    base = L.snapshot()
    print(f"{a.model}: SysTick {L.ms:.3f} ms; reads at +{steps} ticks; clock HR {NOISE} ignored")
    for w in [None] + tests:
        exc, sync, later, fl = trial(L, base, w, steps)
        name = "control (no write)" if w is None else f"HR {w[0]} = {w[1]}"
        verdict = "" if w is None else (f"refused (exception {exc})" if exc else "accepted")
        flash = "no flash program" if fl is None else f"first flash program +{fl} ticks ({fl * L.ms:.0f} ms)"
        print(f"{name}: {verdict} at once {sync or '{}'}; {flash}")
        for t, d in later:
            print(f"    LATER +{t} ticks ({t * L.ms:.0f} ms): {d}")
        if not later:
            print("    nothing else changed")


if __name__ == "__main__":
    main()
