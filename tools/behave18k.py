#!/usr/bin/env python3
"""
What the 18kPV does with settings that no screen shows: reruns the claims of docs/76 on the factory images.

    REGVER_DIR=... DSP_1C=... DSP_2B=... python3 tools/behave18k.py

DSP_1C and DSP_2B are Ghidra projects of DSP 0x1C and 0x2B, as DSP_PROJECT for tools/dsp_emu.py (also needs its
GHIDRA_HOME and C28X_SCRIPTS). REGVER_DIR is laid out as for tools/regs18k2a.py. Everything proprietary stays outside
the repo. Prints ok or DIFF for each claim and exits 1 if any differs. About a minute.
"""
import os
import struct
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO + "/tools")
os.chdir(REPO)
from dsp_emu import DspSim
def dsp(which):
    os.environ['DSP_PROJECT']=os.environ['DSP_'+which]
    d=DspSim(); d.snapshot(); return d
class R1:
    """App 0x1B + DSP 0x1C"""
    RX,PARSE,LO,HI=0x11940,0x966c1,0x10000,0x12000
    def __init__(s,want_dsp=True):
        from settings18k import Arm
        s.a=Arm(); s.d=dsp('1C') if want_dsp else None
    def hr(s,r): return s.a.hr(r)
    def frames(s,regs): s.a.load(regs); return s.a.blocks()
    def load(s,regs,reset=True):
        f=s.frames(regs)
        if reset: s.d.restore()
        for b in f+f: s.d.w(s.RX,*b); s.d.call(s.PARSE,al=4)
    def ram(s):
        m={}
        for b in range(s.LO,s.HI,0x200):
            for i,v in enumerate(s.d.r(b,0x200)): m[b+i]=v
        return m
    def diff(s,A,B):
        sk=set(range(s.RX,s.RX+64)); A,B=(s.load(A),s.ram())[1],(s.load(B),s.ram())[1]
        return {hex(k):(hex(A[k]),hex(B[k])) for k in A if A[k]!=B[k] and k not in sk}
class R2(R1):
    """App 0x2A + DSP 0x2B"""
    RX,PARSE,LO,HI=0x12d40,0x9c65d,0x10000,0x13000
    FILL,BUF,BID=0x08012724,0x2000e9b8,0x2000f56d
    def __init__(s,want_dsp=True):
        import regs18k2a
        s.app=regs18k2a.App(); s.d=dsp('2B') if want_dsp else None
    def hr(s,r): s.app.reset(); return s.app.get(r)
    def frames(s,regs):
        s.app.reset(); s.app.put(*regs); m=s.app.sim; out=[]
        m.restore(s.app.bench.snap)
        for i in range(9):
            m.wbytes(s.BUF,b'\0'*64); m.wbytes(s.BID,bytes([i])); m.call(s.FILL,(4,)); out.append(bytes(m.rbytes(s.BUF,64)))
        return out

import regs18k2a as g
from settings18k import DISCHG, FLAGS, SOC, VBAT
bad = 0
def ck(name, got, want):
    global bad
    ok = got == want; bad += not ok
    print('ok  ' if ok else 'DIFF', name, '' if ok else f'\n       got  {got}\n       want {want}', flush=True)
fl = lambda v: struct.unpack('<I', struct.pack('<f', float(v)))[0]
r = R1(); d = r.d; a = r.a; s = a.s
F = lambda x: struct.unpack('<f', struct.pack('<I', d.rl(x) & 0xffffffff))[0]
B = {x: r.hr(x) for x in (0, 1, 21, 110, 179)}
def L(reg, bit, on, *extra): r.load([(reg, B[reg] & ~(1 << bit) | on << bit), *extra])

# ---- HR 21 bits, DSP 0x1C
res = []
for on in (1, 0):
    L(21, 1, on, (1, 8), (0, B[0] & ~31), (124, 6400), (115, 6030), (136, 50), (97, 0))
    d.w(0x10428, 4); d.wl(0x10b60, 120000); d.w(0x10be9, 0)
    for x in (0x11740, 0x1173e): d.wl(x, 120000)
    for hz in [6000] * 3 + [6060] * 120: d.call(0x8a4b7, al=hz)
    res.append(round(F(0x10974)))
ck('HR 21 b1: power is cut at 60.6 Hz (12.0 to 9.0 kW) only while on', res, [90000, 120000])
res = []
for on in (1, 0):
    L(21, 3, on, (1, B[1] | 8)); d.w(0x10428, 4); row = []
    for v in (2400, 1199, 2400, 2641):
        d.call(0x88af9, al=v); row.append(d.r(0x10be9, 1)[0] & 0xc00)
    res.append(row)
ck('HR 21 b3: ride-through flag below 120.0 V and above 264.0 V, only while on', (res[0][1] == 0x400, res[0][3] == 0x400, res[1]), (True, True, [0] * 4))
def neutral(on, lim, v):
    L(21, 5, on, (242, lim)); d.w(0x10a40, 1200)
    for n in range(1, 201):
        d.call(0x8c8e7, al=v)
        if d.r(0x10433, 1)[0] & 0x80: return True
    return False
ck('HR 21 b5 + HR 242: neutral fault above HR 242 x 0.1 V, only while on',
   [neutral(1, 300, 299), neutral(1, 300, 301), neutral(1, 400, 399), neutral(1, 400, 401), neutral(0, 300, 401)], [False, True, False, True, False])
res = []
for on in (1, 0): L(21, 12, on); d.w(0x11542, 2); d.call(0x8e24f); res.append(d.r(0x11542, 1)[0])
ck('HR 21 b12: insulation test runs only while on (off: marked done)', (res[0] != res[1], bool(res[1] & 4)), (True, True))
def trip(bit, fn, flag, setup, **kw):
    out = []
    for on in (1, 0):
        L(21, bit, on)
        for k, v in setup.items(): d.w(k, v)
        hit = False
        for n in range(400):
            d.call(fn, **kw)
            if d.r(0x10435, 1)[0] & flag: hit = True; break
        out.append(hit)
    return out
ck('HR 21 b13: residual-current warning only while on', trip(13, 0x8c0d8, 0x20, {0x10428: 4, 0x10bc8: 400, 0x108d6: 3000}), [True, False])
ck('HR 21 b14: DC-injection warning only while on', trip(14, 0x8c26b, 0x40, {0x10428: 4, 0x10b93: 50, 0x10a1f: 50, 0x10a20: 100, 0x10a21: 20, 0x10a22: 20, 0x108d7: 3000}, al=200), [True, False])

# ---- HR 21 b2, ARM 0x1B
def drms(on, rule=2, us=0, passes=60):
    a.load([(0, B[0] & ~31 | rule), (1, B[1] & ~8 | us << 3), (110, B[110] & ~4), (21, B[21] & ~4 | on << 2)])
    a.b(0x2000006c, 77); a.b(0x2000006d, 77); a.b(0x200097e8, 0); a.b(0x200097e9, 0)
    for _ in range(passes): s.call(0x08010e04, ())
    return a.b(0x200097e8), a.b(0x200097e9), a.b(0x2000006c), a.b(0x2000006d)
res = [drms(1), drms(1, passes=40), drms(0), drms(1, rule=0), drms(1, us=1)]
print('     b2 raw', res)
ck('HR 21 b2: demand response acts only while on, grid rule 2/3, not US, after ~50 passes', [x[0] & 1 for x in res], [1, 0, 0, 0, 0])

# ---- HR 179 b4, b5, HR 183
def vw(on, v, v183=500, hz=6000):
    L(179, 4, on, (1, B[1] | 8), (183, v183), (181, 2544), (182, 2640), (184, 20)); d.w(0x10a53, hz); d.w(0x10428, 4)
    for x in (0x11740, 0x1173e): d.wl(x, 12000)
    d.wl(0x10b2c, fl(12000)); d.wl(0x1097e, 0); d.call(0x8a8e7, al=v)
    return round(F(0x1097c)), F(0x10982)
ck('HR 179 b4: volt-watt line 100 % at HR 181 to HR 184 % at HR 182, only while on',
   [vw(1, 2544)[0], vw(1, 2592)[0], vw(1, 2640)[0], vw(0, 2640)[0]], [12000, 7200, 2400, 12000])
ck('HR 183: time constant is HR/5 calls, same at 50 and 60 Hz', [round(1 / vw(1, 2592, v, h)[1] - 1) for v in (500, 10000) for h in (5000, 6000)], [100, 100, 2000, 2000])
res = []
for on in (0, 1):
    L(179, 5, on, (31, 16)); d.w(0x10a53, 6000); d.w(0x10be7, 1); d.call(0x88af9, al=1200); d.call(0x8916a, al=6000)
    res.append([d.rl(x) for x in (*range(0x10922, 0x1092c, 2), *range(0x1093c, 0x10948, 2))])
print('     179b5 raw', res)
ck('HR 179 b5: trip times ten times longer when on', (3 in res[0], 36 in res[1] or 96 in res[1], res[0] != res[1]), (True, True, True))
res = []
for v in (300, 5000):
    r.load([(1, B[1] | 8), (186, v)]); d.w(0x10a53, 6000); d.w(0x10428, 4); d.wl(0x1094e, fl(2400)); d.call(0x89da4, al=2430)
    res.append(round((30 / (F(0x1094e) - 2400) - 1) / 60 / (v / 5), 1))
ck('HR 186: time constant is HR/5 seconds', res, [1.0, 1.0])

# ---- Q(P) curve: HR 187, 189-191 act, 188 and 192 do not
def qp(load, **o):
    v = {54: 30, 121: 10, 187: 40, 188: 44, 189: 20, 190: 50, 191: 80, 192: 100}; v.update({int(k[1:]): x for k, x in o.items()})
    r.load([(1, B[1] | 8), *v.items()]); d.w(0x10428, 4); d.wl(0x11740, 12000); d.wl(0x11742, 12000); d.call(0x89f4e, al=load); return d.rl(0x10956)
P = (10, 30, 60, 75, 90, 100)
b0 = [qp(p) for p in P]; print('     Q(P) base', b0)
ck('Q(P): HR 188 and HR 192 change nothing', [[qp(p, **o) for p in P] == b0 for o in (dict(r188=5), dict(r192=85))], [True, True])
ck('Q(P): HR 187, 189, 190, 191 do', [[qp(p, **o) for p in P] == b0 for o in (dict(r187=70), dict(r189=40), dict(r190=65), dict(r191=95))], [False] * 4)
for R, lab in ((r, 'App 1B + DSP 1C'),):
    A = lambda *x: set(R.diff([], list(x)))
    ck(f'{lab}: HR 16, 64, 192, 120 b0, 4-7 reach no DSP variable', [A((16, 1)), A((64, 50)), A((192, 80)), A((120, r.hr(120) ^ 0xf1))], [set()] * 4)

# ---- HR 179 b3: window logic in the ARM, power result in the DSP
def pv(b10, b3, soc=50, t=720):
    r.a.load([(179, B[179] & ~0x408 | b3 << 3), (21, B[21] & ~0x400 | b10 << 10), (82, 60), (83, 20), (84, 8), (85, 20)])
    a.b(FLAGS, 0); a.b(FLAGS + 1, 0); a.b(SOC, soc); a.h(VBAT, 520); a.clock(t); a.run(DISCHG, 2)
    f = a.b(FLAGS + 1) & 0x60 | a.b(FLAGS) & 0x60; fr = a.blocks(); d.restore()
    for b in fr + fr: d.w(r.RX, *b); d.call(r.PARSE, al=4)
    return d.r(0x11544, 1)[0] & 0x3000
ck('HR 179 b3 (1B->1C): raises 2 DSP flags in the window, b12 only above the stop SOC, nothing outside; not without it',
   [hex(pv(*x)) for x in ((0, 1), (0, 1, 10), (0, 1, 50, 1300), (0, 0), (1, 0))], ['0x3000', '0x2000', '0x0', '0x0', '0x0'])
def go(st, flag, x, dis, exp, pvw, chg=0):
    d.restore(); d.wl(0x11512, chg); d.wl(0x11514, dis); d.wl(0x10b9e, exp); d.wl(0x11518, pvw); d.w(0x10428, st)
    for q in (0x1173e, 0x11742, 0x11746, 0x11740): d.wl(q, 12000)
    d.w(0x11544, flag); d.w(0x11543, x)
    for q in (0x10b38, 0x114fc, 0x11506): d.wl(q, fl(1))
    for _ in range(400): d.call(0x8aaef)
    return round(F(0x114fc) / 100) * 100
ck('HR 179 b3 (DSP 0x8aaef): battery discharge moves so that export equals PV', [go(0x14, 0x3000, 2, 3000, e, 4000) for e in (1500, 4000, 6000)], [5500, 3000, 1000])
ck('  forced discharge without it: full battery power', [go(0x14, 0, 2, 3000, e, 4000) for e in (1500, 6000)], [12000, 12000])

# ---- HR 110 b7: generator test run (ARM 0x080130dc)
def gen(b7, running=1, n=60002):
    a.load([(0, B[0] & ~0x300 | 0x200), (110, B[110] & ~0x80 | b7 << 7)])
    a.b(0x2000006b, 2); a.b(0x200098c8, 2); a.b(0x200098d4, 0); a.b(0x200098d5, 4 * running); a.b(SOC, 95); a.h(VBAT, 540); a.b(0x20009b26, 0)
    log = []; last = None
    for i in range(n):
        s.call(0x080130dc, ()); now = (a.b(0x20009b26),)
        if now[0] != last: log.append((i + 1, now[0])); last = now[0]
    return log, a.b(0x2000899e) >> 7
ck('HR 110 b7: asks for the generator although the battery is full, for 60000 passes, then clears itself; not while off',
   (gen(1), gen(0, n=100)), (([(1, 1), (60001, 0)], 0), ([(1, 0)], 0)))

# ---- HR 241
def h241(v): a.load([(241, v)]); return a.hr(110) >> 10 & 1
ck('App 1B: HR 241 = 1 sets HR 110 b10, 0 clears it', [h241(1), h241(0)], [1, 0])

# ==== App 0x2A + DSP 0x2B
r2 = R2(); A2 = r2.app; m = A2.sim; d2 = r2.d
def h2(v): A2.reset(); A2.put((241, v)); return A2.get(110) >> 10 & 1
ck('App 2A: same', [h2(1), h2(0)], [1, 0])
def pv2(b10, b3, hour, soc=80):
    A2.reset(); A2.put((21, A2.get(21) & ~0x400 | b10 << 10), (179, A2.get(179) & ~0x608 | b3 << 3), (83, 20), *[(84 + i, t) for i, t in enumerate(g.TIMES)])
    A2.at(hour); m.wbytes(g.SOC, bytes([soc]))
    for _ in range(3): m.call(g.DISCHARGE, ())
    out = []
    for i in range(9):
        m.wbytes(r2.BUF, b'\0' * 64); m.wbytes(r2.BID, bytes([i])); m.call(r2.FILL, (4,)); out.append(bytes(m.rbytes(r2.BUF, 64)))
    d2.restore()
    for b in out + out: d2.w(r2.RX, *b); d2.call(r2.PARSE, al=4)
    return hex(d2.r(0x127cc, 1)[0] & 0x3000)
ck('HR 179 b3 (2A->2B): same flags', [pv2(0, 1, 1), pv2(0, 1, 1, 10), pv2(0, 1, 2), pv2(1, 0, 1)], ['0x3000', '0x2000', '0x0', '0x0'])
D = lambda *x: set(r2.diff([], list(x)))
b120 = r2.hr(120)
ck('App 2A + DSP 2B: same', [D((16, 1)), D((64, 50)), D((192, 80)), D((120, b120 ^ 0xf1))], [set()] * 4)
ck('  control: HR 187 does reach it', bool(D((187, 7))), True)

from unicorn.arm_const import UC_ARM_REG_SP
def page(dspver, role, *regs):
    A2.reset(); f = A2.get(226); m.wbytes(0x2000f43a, bytes([dspver, 0])); m.wbytes(0x2000dd45, bytes([role])); A2.bench.snap = m.snapshot()
    A2.put(*(x if x[0] != 226 else (226, f | x[1]) for x in regs)); got = A2.get(226) >> 10 & 1
    m.restore(A2.bench.snap); m.call(0x08054a14, ())
    return got, m.rbytes(0x2000cbf8 + 0x20, 1)[0] >> 5 & 1, m.rbytes(0x2000cbf8 + 0xe, 2).hex()
ck('HR 226 b10 (2A): sets the screen\'s "Grid Boss" switch (VP 5110 b13); taken only with DSP 0x1D+ and role single/master',
   [page(0x1d, 0, (226, 0x400))[:2], page(0x1d, 4, (226, 0x400))[:2], page(0x1c, 0, (226, 0x400))[:2], page(0x1d, 2, (226, 0x400))[:2]], [(1, 1), (1, 1), (0, 0), (0, 0)])
b2 = r2.hr(110) & ~0x3060
ck('HR 110 b5-6 and b12-13 (2A): one screen value, CT ratio (VP 5107)', [page(0x1d, 0, (110, b2 | x))[2] for x in (0, 0x20, 0x40, 0x60, 0x1000, 0x3000)], ['0000', '0001', '0002', '0003', '0004', '000c'])
# ---- HR 236: end of the absorption stage, lead-acid only
def tail(k, *x): r2.load([(0, b20 & ~0x7f00 | 0x100), (204, 560), (236, k), *x]); return d2.rl(0x127a4)
b20 = r2.hr(0)
ck('HR 236 (2B): threshold = HR 236 % x capacity x HR 99, in 0.1 W; at 2000 Ah it follows HR 204 itself', [tail(1), tail(5), tail(1, (204, 2000)), tail(5, (204, 2000)), tail(1, (99, 570), (204, 2000))], [3025, 15125, 11000, 55000, 11400])
def absorb(p, k=5, volt=550, kind=1):
    tail(k, (0, b20 & ~0x7f00 | kind << 8), (204, 560)); d2.w(0x127ca, 0); d2.w(0x12689, 0); d2.wl(0x1279a, p); d2.wl(0x12786, fl(30000)); d2.w(0x1548, 550); d2.w(0x127af, volt)
    for n in range(1, 6000):
        d2.call(0x9199a)
        if d2.r(0x127ca, 1)[0] & 0x3000 == 0x1000: return n
ck('HR 236 (2B): stage ends after 5001 passes with power below it, at the charge voltage, lead-acid only',
   [absorb(14000), absorb(15200), absorb(3000, 1), absorb(3100, 1), absorb(14000, volt=540), absorb(14000, kind=2)], [5001, None, 5001, None, None, None])
def tail1(k): r.load([(0, B[0] & ~0x7f00 | 0x100), (204, 560), (236, k)]); return d.rl(0x1151c)
ck('HR 236 (1C): same threshold', [tail1(1), tail1(5)], [3025, 15125])
r2.load([(0, b20 & ~0x7f00 | 0x100), (204, 560), (144, 530)])
ck('  the two voltages it switches between are HR 99 and HR 144', d2.r(0x12b6e, 2), [550, 530])
def refused(reg, v):
    try: a.load([(reg, v)]); return False
    except RuntimeError: return True
ck('Refused on 1B: HR 104, 132, 224; HR 16 taken', [refused(x, 1) for x in (104, 132, 224, 16)], [True] * 3 + [False])
print('FAILED' if bad else 'all ok', bad)
sys.exit(bool(bad))
