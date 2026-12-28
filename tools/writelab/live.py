#!/usr/bin/env python3
"""The whole App running with its RTOS, tasks and config flash, for what happens after a write: saving, restart, sanitizer.

    python3 live.py MODEL        boot twice from blank flash and print what the registers read, as a self-check

Live(model, flash=None) boots; .flash() is what survives a power cut (the SPI config flash and the two pages of the
MCU's own flash that mirror it), to give to the next Live.
"""
import struct
import sys
import time

import wrcore
from wrcore import CLOCK, Dev, crc, image

VT = {"12k": 0x08005000, "6k": 0x08005000, "18k": 0x0800C800, "2a": 0x08010000, "xr": 0x0800C800, "gb": 0x0800C800}
RT = ("_exc_depth", "_thread_on_psp", "_msp", "_systick_due", "_pendsv_set")


class Live(Dev):
    def __init__(self, model, flash=None, warm=6_000_000, tick=4000, template=None):
        from arm_sim import ArmSim, SpiNorFlash
        from factory_hmi import CAN_BASE, CAN_END, FLASH_SR, FactoryHmi
        from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
        self.model, self.regs = model, wrcore.served(model)
        t = template or Dev(model, regs=self.regs)          # only for the addresses of the request handlers
        for k in ("fn", "flag", "req", "resp", "reply"):
            if hasattr(t, k):
                setattr(self, k, getattr(t, k))
        self.tick = tick
        s = self.sim = ArmSim(image(model))
        if flash is None:
            s.attach_config_flash() if model in ("12k", "6k") else s.attach_spi_flash()
        else:
            dev = SpiNorFlash()
            dev.mem[:] = flash[0]
            s.attach_spi_flash(flash=dev)
            s.uc.mem_write(0x0807F000, flash[1])
        for k in ("PA8", "PA11", "PC8", "PC9"):
            s.set_input(k, 1)
        s.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._can_ready, begin=CAN_BASE, end=CAN_END)
        s.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._flash_ready, begin=FLASH_SR, end=FLASH_SR + 3)
        s.enable_rtos(interval=tick)
        s.enable_systick(interval=tick)
        vt = VT[model]
        s.w32(0xE000ED08, vt)
        self.ticks = 0
        st = s.r32(vt + 0x3C) & ~1
        s.uc.hook_add(UC_HOOK_CODE, self._tick, begin=st, end=st)
        self.err = None
        try:
            s.run_reset(max_insn=2_000_000, vector_base=vt)
        except Exception as e:                              # noqa: BLE001 - a boot runs to a budget
            self.err = str(e)
        self.run(warm)

    def _tick(self, *_):
        self.ticks += 1

    def run(self, n):
        try:
            self.sim.run(n)
        except Exception as e:                              # noqa: BLE001
            self.err = str(e)
        return self

    def flash(self):
        return bytes(self.sim.spi_flash.mem), bytes(self.sim.uc.mem_read(0x0807F000, 0x1000))

    # requests between two instructions of the running firmware, as tools/hr_write_timing.py does it
    def _atomic(self, fn, keepram):
        s = self.sim
        ctx, rt, irq = s.uc.context_save(), {a: getattr(s, a) for a in RT}, list(s._pending_irqs)
        ram = s.rbytes(*self.RAM)
        s._exc_depth = 1
        pend = False
        try:
            r = fn()
            pend = s._pendsv_set
        finally:
            if keepram:
                s.wbytes(self.RAM[0], ram)
            else:
                s.wbytes(0x2000F000, ram[0xF000:])          # the stack of the call
                s.wbytes(self.req, ram[self.req - 0x20000000:][:0x140])
            s.uc.context_restore(ctx)
            for a, v in rt.items():
                setattr(s, a, v)
            s._pending_irqs = irq
            if pend and not keepram:
                s._pendsv_set = True
        return r

    def bank(self):
        return self._atomic(lambda: Dev.bank(self), True)

    def w(self, reg, val):
        return self._atomic(lambda: Dev.w(self, reg, val), False)

    def w16(self, reg, vals, n=None):
        return self._atomic(lambda: Dev.w16(self, reg, vals, n), False)


def main():
    for m in sys.argv[1:]:
        t = time.time()
        d = Dev(m)
        a = Live(m, template=d)
        b0 = a.bank()
        t1 = time.time()
        a.run(20_000_000)
        b1 = a.bank()
        print(m, "boot %.0f s, 20M more %.0f s," % (t1 - t, time.time() - t1), a.ticks, "ticks, err", a.err, "flash written", sum(x != 0xFF for x in a.flash()[0]))
        print("   changed while running:", {r: (b0[r], b1[r]) for r in b0 if b0[r] != b1[r]})
        d.go()
        c = d.bank()
        print("   differs from the quick boot with defaults (live, quick):", {r: (b1[r], c[r]) for r in c if b1[r] != c[r]})
        w = a.w(*((105, 30) if m == "gb" else (64, 50))), a.w(15, 151)
        a.run(20_000_000)
        e = Live(m, flash=a.flash(), template=d)
        b2 = e.bank()
        print("   control writes", w, "-> after a restart", b2[105 if m == "gb" else 64], b2[15], "| other changes over the restart:",
              {r: (b1[r], b2[r]) for r in b1 if b1[r] != b2[r]}, "%.0f s" % (time.time() - t))


if __name__ == "__main__":
    main()
