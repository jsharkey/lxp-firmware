#!/usr/bin/env python3
"""18kPV App 0x2A + DSP 0x2B (single master unit) with a GridBOSS on the parallel CAN bus.   . env.sh; python3 gb18k.py [present|settings|power|silence]

The GridBOSS's frames are made here (sender role 4 in ID bits 16-19) in the format the DSP's own dispatcher (0x98860) reads; the settings go App filler ->
DSP parser, the values DSP telemetry builder (0x9d3de) -> App parser (0x08010bf8) -> App input-register serializer: all the images' own code.
Control: the same frames with HR 1 bit 3 (US rules) off, where the DSP doesn't look for a GridBOSS, must change nothing."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path[:0] = [FW + "/tools", FW + "/tools/dsplab"]
ARGV = sys.argv[1:]; sys.argv = sys.argv[:1]
import dsp_emu
SRC = open(FW + "/tools/dsp_emu.py").read().replace('os.path.join(os.path.dirname(os.path.abspath(__file__)), "ghidra")', repr(ME + "/emu"))
_ns = {"__name__": "dsp_emu_h", "__file__": FW + "/tools/dsp_emu.py"}; exec(compile(SRC, "dsp_emu_h", "exec"), _ns); dsp_emu.DspSim = _ns["DspSim"]; DspError = _ns["DspError"]
from rig18k import Rig
RXD, PRES, LOSS, TASK, WAIT = 0x98860, 0x994f2, 0x989a9, 0xa184e, 0xa184b
IRN = (0, 4, 5, 6, 12, 15, 16, 17, 18, 19, 24, 25, 26, 27, 60, 61, 62, 63, 77, 80, 113, 114, 121, 122, 123, 153, 170, 206, 207, 232)
class U:
    def __init__(s): s.r = Rig(2); s.d = s.r.d; s.app = s.r.r.app; s.bad = set(); s.d.hook(0xa1d6f); s.d.cmd("tap", 0xa0953, 0x10fda, 2, 0x12f08, 8)
    def load(s, regs, reset=True):
        """the App's own frames; the US bit (HR 1 bit 3) is put into block 0 by hand, as this bare App never sets it (it follows the unit's own data)"""
        if reset: s.d.restore()
        f = [bytearray(x) for x in s.r.frames(list(regs))]; f[0][8] = f[0][8] & ~9 | s.us << 3 | 1                  # bit 0: grid power from the CTs
        for b in f + f: s.d.w(0x12d40, *b); s.d.call(0x9c65d, al=4)
    def start(s, regs=(), us=True):
        s.us = us; s.regs = list(regs); s.load(s.regs)
        s.d.wl(0x11ed6, 0x12980); s.d.wl(0x11ed8, 0x12980); s.d.w(0x12ccb, 0x101); s.d.call(0x97ebe); s.load(s.regs, reset=False); s.go(60)
    def frame(s, frm, words, role=4, cls=2):
        s.d.w(0x12f28, *words); s.d.w(0x11f01, 0); s.d.w(0x11f02, 0); s.d.call(RXD, al=0x1001, ah=cls << 8 | frm << 4 | role, xar4=0x12f28)
    def go(s, n=1):
        for _ in range(n):
            s.d.w(0x7f09, 0x800 if s.d.r(0x12cc0) == 1 else 0x880)
            s.d.reg("ACC", 0x1d8); s.d.cmd("seg", TASK, WAIT, 200000); s.d.cmd("taps")
    def boss(s, relay=0x5400, w579=0, state=0, p=(100, 110, 120, 130), role=4):
        """one round of what a GridBOSS sends: class 2 frames 0, 1, 3, 4 and 6, class 4 frame 1, class 5 frame 1"""
        s.frame(0, (0, state << 8, w579, relay), role); s.frame(1, (0, 0, w579, relay), role); s.frame(3, p, role); s.frame(4, (0, 0, 0x300, 0x1234), role)
        s.frame(6, (50, 60, 70, 80), role); s.frame(1, (0x55, 200, 0, 0), role, 4); s.frame(1, (0, 0, 9000, 0), role, 5)
    def ir(s, meas=True, regs=()):
        if meas: s.d.call(0x8805d)
        m = s.app.sim; m.restore(s.app.bench.snap)
        for r in ((1, 1), *regs): s.app.try_(*r)
        for t in (0, 2, 3, 4, 5, 6, 7, 8, 9):
            s.d.w(0x12d80, *[0] * 64)
            try: s.d.call(0x9d3de, al=0, ah=t)
            except DspError: s.bad.add(t); continue
            m.wbytes(0x2000ed98, bytes(x & 255 for x in s.d.r(0x12d80, 64))); m.call(0x08010bf8, (0,))
        try: [m.call(0x08061a7c, ()) for _ in range(101 if t == 9 else 0)]                             # the App's own step from the telemetry words to IR 26, 27 (and 232); this App lacks the US bit, so it averages 100 samples
        except Exception as e: s.bad.add('copy %s' % e)
        keep = s.app.bench.snap; s.app.bench.snap = s.after = m.snapshot(); v = s.app.ir(0, 254); s.app.reset(); hr = {r: s.app.get(r) for r in (0, 1, 21, 90, 91, 110, 112, 113, 114, 179, 226)}; s.app.bench.snap = keep; return v, hr
    def ct(s, raw):
        """the unit's own CT, as the measurement routine reads it: phase 1, on grid"""
        d = s.d; d.w(0x11d01, 1); d.w(0x107e4, 4); d.w(0x11a56, 0); d.wl(0x12b84, 8192); d.w(0x11ec4, d.r(0x11ec4) & ~7 | 1)
        for a in range(0x11d52, 0x11d6a, 2): d.wl(a, raw & 0xFFFFFFFF)
    def st(s): return {k: hex(s.d.r(a)) for k, a in (("role", 0x12cc0), ("ec5", 0x11ec5), ("ec7", 0x11ec7), ("fbc", 0x11fbc), ("fbe", 0x11fbe), ("ee", 0x107ee), ("f0", 0x107f0), ("f3", 0x107f3), ("cc", 0x127cc), ("a58", 0x11a58), ("units", 0x11f07))}
def diff(a, b): return {k: (a[0][k], b[0][k]) for k in range(len(a[0])) if a[0][k] != b[0][k]}, {k: (hex(a[1][k]), hex(b[1][k])) for k in a[1] if a[1][k] != b[1][k]}
def present(u):
    for name, us, role in (("control: HR 1 b3 off", False, 4), ("GridBOSS", True, 4)):
        u.start(us=us); u.d.w(0x107e4, 4); a = u.ir(); s0 = u.st()
        for _ in range(4): u.boss(role=role); u.go(2)
        b = u.ir(); print(name, "| before", s0, "\n   after", u.st(), "\n   IR, HR changed:", diff(a, b), flush=True)
def settings(u):
    """which App settings still reach the DSP's working copy while a GridBOSS is there: HR 179 b3-15 port enables, HR 226 b10"""
    for boss in (0, 1):
        for reg, val in ((179, 1 << 8), (179, 1 << 11), (179, 1 << 13), (179, 1 << 9), (110, 1 << 10), (177, 77), (198, 33)):
            u.start([(reg, u.r.hr(reg) & ~val if reg in (179, 226, 110) else u.r.hr(reg))])
            if boss:
                for _ in range(4): u.boss(relay=0); u.go(2)
            ram0 = u.d.r(0x127c0, 0x40) + u.d.r(0x12b00, 0x100); u.load([(reg, u.r.hr(reg) | val if reg in (179, 226, 110) else val)], reset=False)
            if boss: u.boss(relay=0)
            u.go(1); ram1 = u.d.r(0x127c0, 0x40) + u.d.r(0x12b00, 0x100)
            print("GridBOSS %d HR %d <- %#x: DSP words changed %s" % (boss, reg, val, {hex((0x127c0 + i) if i < 0x40 else 0x12b00 + i - 0x40): (hex(x), hex(y)) for i, (x, y) in enumerate(zip(ram0, ram1)) if x != y}), u.st()["ec7"], flush=True)
def power(u):
    """own CT 1598 W of import, GridBOSS says 50 + 60 (frame 6) and 100, 110, 120, 130 (frame 3): which registers follow the GridBOSS?
    ports: HR 179 bit 11 (AC couple) or 13 (smart load) on; relay word bits 13 / 14 = the GridBOSS runs such a port"""
    ct = u.ct
    for bits in (0, 1 << 11, 1 << 13):
        base = [(179, u.r.hr(179) & ~0x2800 | bits)]
        for us, relay, ack in ((0, 0x4400, 0), (1, 0x0400, 0), (1, 0x2400, 0), (1, 0x4400, 0)):
            u.start(base, us=us)
            for _ in range(4): ct(1 << 20); u.boss(relay=relay, state=ack); u.load(base, reset=False); u.go(2)
            u.boss(relay=relay, state=ack); ct(1 << 20); v, h = u.ir(); s_ = u.app.sim; s_.restore(u.after)
            print("HR 179 %#06x, US bit %d, relay word %#06x, frame 0 state %d: DSP enables %s" % (bits, us, relay, ack, u.st()["cc"]), {k: v[k] for k in (0, 26, 27, 77, 113, 114, 123, 153, 170, 232)}, "HR 226 %#x HR 110 %#x" % (h[226], h[110]), "App's import/export words", [int.from_bytes(s_.rbytes(a, 4), "little") for a in (0x2000f1d8, 0x2000f1d4)], "own CT", u.d.rl(0x11a00), "raw 0.1 W: AC couple/generator %d, grid 11a16 %d" % tuple((lambda x: x - (1 << 32) if x >> 31 else x)(u.d.rl(a)) for a in (0x11a14, 0x11a16)), flush=True)
def silence(u):
    """the GridBOSS's frames stop; en = its enable word in the DSP's settings (HR 226 bit 10), put in by hand"""
    def look(en):
        u.load(u.regs, reset=False); u.d.w(0x12b06, u.d.r(0x12b06) & ~0x400 | en << 10); u.ct(1 << 20); v, h = u.ir()
        return {k: v[k] for k in (62, 63, 77, 113, 123, 170)}, "HR 226 b10 %d" % (h[226] >> 10 & 1), {k: x for k, x in u.st().items() if k in ("ec7", "fbc", "f3", "ee")}
    for en in (0, 1):
        u.start(); u.d.w(0x12b06, u.d.r(0x12b06) & ~0x400 | en << 10); u.ct(1 << 20); print("enabled %d, no GridBOSS yet:" % en, look(en))
        for _ in range(4): u.boss(); u.go(2)
        u.boss(); print("   with frames", look(en)); k = 0
        for n in (40, 6, 1, 1, 1, 1, 1, 1, 8, 40, 100, 1100, 60):
            u.go(n); k += n; print("%4d passes without a frame" % k, look(en), flush=True)
if __name__ == "__main__":
    u = U()
    for x in ARGV or ["present"]: print("=====", x); globals()[x](u); print("telemetry tags that did not run:", u.bad)
    u.d.close()
