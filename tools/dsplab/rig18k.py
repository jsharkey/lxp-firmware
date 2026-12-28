"""18kPV rig: factory App 0x1B with DSP 0x1C (`Rig(1)`) or App 0x2A with DSP 0x2B (`Rig(2)`), on the classes of tools/behave18k.py.
    r = Rig(2); r.load([(177, 80)], gen=True); r.d.call(...)
load() writes the registers over Modbus and gives the App's frames to the DSP's parser; gen: the App sees the generator as AC input, which it
needs to send HR 177 at all. Other DSP images of the same address map can be named with DSP_1C / DSP_2B."""
import os, struct, sys
FW = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W = os.environ["LXP_WORK"]
sys.path[:0] = [FW + "/tools"]
for k, n in (("DSP_1C", "lux0952_FAAB-xx1C_Para075_20240619"), ("DSP_2B", "lux1453_FAAB-xx2B_Para075_20260928")):
    os.environ.setdefault(k, "%s/proj/%s/%s/%s.bin" % (W, n, n, n))
src = open(FW + "/tools/behave18k.py").read().split("import regs18k2a as g")[0].replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", repr(FW))
exec(src)
from dsp_emu import DspError
GEN = {1: 0x20009B25, 2: 0x2000F5B0}
class Rig:
    def __init__(s, which, dsp=True):
        s.n, s.r = which, (R1, R2)[which - 1](dsp); s.d = s.r.d; s.pokes = {}
        if which == 2:
            m = s.r.app.sim; s.r.app.reset(); m.wbytes(0x2000F43A, bytes([0x2B, 0])); s.r.app.bench.snap = m.snapshot()
    def hr(s, n): return s.r.hr(n)
    def frames(s, regs, gen=False):
        try:
            if s.n == 1:
                a = s.r.a; a.load(regs); a.b(GEN[1], int(gen)); return [bytes(x) for x in a.blocks()]
            app = s.r.app; m = app.sim; app.reset(); app.put(*regs); m.restore(app.bench.snap); out = []
            m.wbytes(GEN[2], bytes([int(gen)]))
            for i in range(9):
                m.wbytes(s.r.BUF, b"\0" * 64); m.wbytes(s.r.BID, bytes([i])); m.call(s.r.FILL, (4,)); out.append(bytes(m.rbytes(s.r.BUF, 64)))
            return out
        except SystemExit as e: raise ValueError(str(e))
    def load(s, regs=(), gen=False, reset=True):
        f = s.frames(list(regs), gen)
        if reset: s.d.restore()
        for b in f + f: s.d.w(s.r.RX, *b); s.d.call(s.r.PARSE, al=4)
        return f
    def ram(s): return s.r.ram()
def f32(v): return struct.unpack("<f", struct.pack("<I", v & 0xFFFFFFFF))[0]
fl = lambda v: struct.unpack("<I", struct.pack("<f", float(v)))[0]
