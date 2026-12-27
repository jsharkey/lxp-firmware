"""12000XP / 6000XP rig: the factory App stores a holding register and builds its settings frames, and a DSP image parses them.

    from rig_xp import Xp
    r = Xp("12k", dsp="CEAA-xx09_vE_260113")      # DSP image name under $LXP_WORK/proj; needs LXP_WORK
    r.load([(254, 50)])                            # Modbus writes in the App, frames into the DSP's parser
Every DSP image needs its parser's address and receive buffer in DSPS below."""
import glob, os, sys
FW = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [FW + "/tools", FW + "/tests"]
import statusxp
from dsp_emu import DspSim, DspError
SCRATCH = 0x2000F000
FILL = {"12k": 0x08026830, "6k": 0x08020A50}
OFF = 0x14


class Xp:
    def __init__(self, model, dsp=None, parse=None, rx=None, fmt=None):
        self.fmt = fmt                                     # settings format number (block 0, byte 10), when the App's isn't the DSP's
        self.m, self.a, self.parse, self.rx = model, statusxp.Arm(model), parse, rx
        ram = os.path.join(os.environ["LXP_WORK"], "ram_%s.bin" % model)
        if not os.path.exists(ram):                       # settings as a full boot with the RTOS leaves them (about 20 s)
            import parity6k
            full, _ = parity6k.boot(model, rtos=True)
            full.run(6_000_000)
            open(ram, "wb").write(bytes(full.uc.mem_read(0x20000000, 0xE000)))
        self.a.sim.uc.mem_write(0x20000000, open(ram, "rb").read())
        self.a.snap = self.a.sim.snapshot()
        if dsp:
            os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (os.environ["LXP_WORK"], dsp, dsp, dsp)
            self.d = DspSim()
            self.d.snapshot()

    def hr(self, n):
        return self.a.sim.call(self.a.c["hr"], (n,)) & 0xFFFF

    def write(self, regs):
        self.a.sim.restore(self.a.snap)
        for reg, v in regs:
            if not self.a.write(reg, v):
                raise ValueError("HR %d = %d refused" % (reg, v))

    def blocks(self, rounds=8):
        """Settings blocks 0-8, and block 9 (one item per frame) `rounds` times."""
        s, out = self.a.sim, []
        for t in list(range(9)) + [9] * rounds:
            s.uc.mem_write(SCRATCH, bytes(0x60))
            s.call(FILL[self.m], (SCRATCH, OFF, t))
            out.append((t, bytes(s.uc.mem_read(SCRATCH + OFF, 0x30))))
        return out

    def load(self, regs=(), restore=True):
        self.write(regs)
        f = self.blocks()
        if restore:
            self.d.restore()
        for t, b in f:
            self.d.w(self.rx, *[0] * 64)
            b = bytearray(b)
            if t == 0 and self.fmt is not None:
                b[10] = self.fmt
            self.d.w(self.rx + OFF, t, *b[1:0x2c])
            self.d.call(self.parse, al=OFF, limit=60000)
        return f

    def ram(self, lo, hi):
        out = []
        for a in range(lo, hi, 0x400):
            out += self.d.r(a, min(0x400, hi - a))
        return {lo + i: v for i, v in enumerate(out)}
