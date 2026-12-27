#!/usr/bin/env python3
"""
More 18kPV status words: reruns the claims of docs/76 about IR 6, 13, 69, 71-75, 105, 139, 148, 174 and 1004-1026.

    REGVER_DIR=... DSP_1C=... DSP_2B=... python3 tools/words18k.py [arm1b|arm2a|dsp1c|dsp2b]

The variables are those of tools/behave18k.py. Prints ok or DIFF for each claim and exits 1 if any differs.
"""
import os, re, struct, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO + "/tools")
os.chdir(REPO)
bad = 0
def ck(what, got, want):
    global bad
    ok = got == want; bad += not ok
    print("ok  " if ok else "DIFF", what, "" if ok else f"got {got} want {want}", flush=True)

def arm1b():
    import status18k as S
    a = S.App(REPO + "/reference/FAAB-1Bxx_20240528_App.bin")
    a.w(0x20009b2a, 0x2c); a.w(0x20009b2b, 0); a.call(S.IR6BITS); base = a.ir(6)
    got = []
    for b in range(4):
        a.w(0x20009b2b, 1 << b); a.call(S.IR6BITS); got.append(a.ir(6) ^ base)
    ck("1B IR 6 high byte = run trace byte", base >> 8, 0x2c)
    ck("1B IR 6 bits 2-4 = DSP trip bits 0-2, bit 3 has no effect", got, [4, 8, 16, 0])
    # IR 139
    def q(state, p, i=1000):
        a.zero(); rec = state == 0x20
        d = struct.pack(">HHII", 2400, i, 0 if rec else p, p if rec else 0)
        a.frame(state=state, rec=2, data=d); a.frame(state=state, rec=2, data=d)
        src = {4: 0x20009860, 0x20: 0x2000986c}.get(state, 0x20009870)
        a.w(src, int(p * (.94 if rec else 1.06)), 4); a.call(0x08011850)
        return a.ir(18, 139)
    ck("1B IR 139 = sqrt(S^2-P^2) in var, S = IR 12 x IR 18, states 04/10/14/20", [q(s, 18000) for s in (4, 0x10, 0x14, 0x20)], [[1000, 1587]] * 4)
    ck("1B IR 139 = 0 when P >= S, and off-grid", [q(0x10, 24000)[1], q(0x10, 25000)[1], q(0x40, 18000)[1]], [0, 0, 0])
    # IR 69, 174
    a.zero(); o = []
    for _ in range(6): a.call(0x0800e0e4); o.append(a.ir(69))
    ck("1B IR 69 counts every second call", o, [1, 1, 2, 2, 3, 3])
    d = open(REPO + "/reference/FAAB-1Bxx_20240528_App.bin", "rb").read()
    ck("1B 0.1 kWh limit 7,200,001 in 0.1 W per call: a call is 0.5 s", struct.unpack_from("<I", d, 0xee70)[0], 7200001)
    def sync(flag):
        a.zero(); a.w(0x2000980c, flag); o = []
        for _ in range(12): a.call(0x08026e44); o.append(a.ir(174))
        return o
    ck("1B IR 174 +1 on the 8th pass after settings changed outside", sync(2), [0] * 7 + [1] * 5)
    ck("1B IR 174 control: no request, or the other request", [sync(0), sync(4)], [[0] * 12] * 2)
    for reg, ad, n in ((68, 0x20009824, 2), (76, 0x20009828, 2)):
        a.zero(); a.w(ad, 0x2003, n); ck(f"1B IR {reg} = {ad:#x}", a.ir(reg), 0x2003)
    # IR 71-75, both grid self-test regions and a control
    LIM = {0x20008916: 2112, 0x20008912: 2640, 0x2000892e: 5850, 0x2000892a: 6120, 0x2000891e: 1200, 0x2000891a: 2880, 0x20008936: 5650, 0x20008932: 6200}
    def selftest(region):
        a.zero(); a.w(0x200088ec, region); a.w(0x20009b1c, 1); a.w(0x20009aff, 4); a.w(0x200099ee, 2400, 2); a.w(0x20009a02, 6000, 2)
        for x, y in LIM.items(): a.w(x, y, 2); a.w(x + 2, 16, 2)
        out, last = [], None
        for i in range(13000):
            a.call(0x080125d8)
            a.w(0x20009a2c, a.r(0x20009a2c, 2) + 20 if a.r(0x20009b1f) else 0, 2)
            cur = (a.r(0x20009b1d), a.r(0x20009b1e), a.r(0x20009b1c))
            if cur != last: out.append((cur, a.ir(71, 72, 73, 74, 75))); last = cur
            if a.r(0x20009aff) == 0: a.w(0x20009aff, 4)
            elif a.r(0x20009b1e) in (3, 4) and a.r(0x20009b1d) < 8: a.w(0x20009aff, 0)
            if i > 50 and not a.r(0x20009b1c): break
        return out
    r = selftest(8)
    ck("1B IR 71 = start | status << 4 | step << 8", all(v[0] == c[2] | c[1] << 4 | c[0] << 8 for c, v in r), True)
    ck("1B IR 72 starts at V1L V1H F1L F1H V2L V2H F2L F2H", [v[1] for c, v in r if c[1] == 1], [2112, 2640, 5850, 6120, 1200, 2880, 5650, 6200])
    ck("1B step results: 3 after voltage, 4 after frequency", [c[1] for c, v in r if c[1] in (3, 4)], [3, 3, 4, 4, 3, 3, 4, 4])
    ck("1B IR 73/74/75 at each trip (0.01 s, grid value, ms)", [v[2:] for c, v in r if c[1] in (3, 4)], [[16, x, 160] for x in (2400, 2400, 6000, 6000, 2400, 2400, 6000, 6000)])
    ck("1B ends with status 5 and start 0", (r[-1][0][1], r[-1][0][2]), (5, 0))
    ck("1B control: region 0 never leaves step 0", {c[:2] for c, v in selftest(0)}, {(0, 0)})

def arm2a():
    import regs18k2a as R
    a = R.App(); s = a.sim; clean = a.bench.snap
    def W(ad, v, n=2): s.wbytes(ad, (v & (1 << 8 * n) - 1).to_bytes(n, "little"))
    def with_(ad, v, reg):
        s.restore(clean); W(ad, v, 1); return a.ir(0, 256)[reg]
    ck("2A IR 6 high byte = run trace", with_(0x2000f5b5, 0x2c, 6) >> 8, 0x2c)
    ck("2A IR 148 = relay reason | grid reason << 8", (with_(0x2000f5b7, 4, 148) & 0xff, with_(0x2000f5b8, 11, 148) >> 8), (4, 11))
    ck("2A IR 105 bit 5: DSP value 1, 2 set it, 0, 3 don't", [with_(0x2000f590, v, 105) >> 5 & 1 for v in range(4)], [0, 1, 1, 0])
    s.restore(clean); a.put((263, 1)); a.at(0)
    W(0x2000f586, 0, 1); W(0x2000dbf9, s.rbytes(0x2000dbf9, 1)[0] & 0xfc | 2, 1); W(0x2000c9da, 3, 1)
    for k, v in {0x2000dc50: 2640, 0x2000dc52: 2110, 0x2000dc54: 6050, 0x2000dc56: 5930, 0x2000dd80: 550, 0x2000dc0e: 1400, 0x2000f40e: 531, 0x2000f41e: 2407,
                 0x2000f422: 1201, 0x2000f424: 1206, 0x2000f42e: 1202, 0x2000f430: 1205, 0x2000f42c: 2408, 0x2000f432: 6001, 0x2000f412: 2001, 0x2000f414: 2102,
                 0x2000f416: 2203, 0x2000f418: 3801, 0x2000f468: 0x1234}.items(): W(k, v)
    for k, v in {0x2000f58b: 77, 0x2000f5b5: 0x2c, 0x2000f589: 0x12, 0x2000f587: 0x34, 0x2000f5bc: 0x51, 0x2000f5bd: 0x52, 0x2000f5be: 0x53, 0x2000f5bf: 0x54,
                 0x2000f5c0: 0x55, 0x2000f5c1: 0x56, 0x2000f5b7: 4, 0x2000f5b8: 11}.items(): W(k, v, 1)
    for k, v in {0x2000eec4: 0, 0x2000eec8: 0, 0x2000f1c0: 1000, 0x2000f1c4: 2000, 0x2000f1c8: 3000, 0x2000f1cc: 4000, 0x2000f1d0: 5000, 0x2000f1d4: 7000,
                 0x2000f1d8: 8000, 0x2000f188: 9000, 0x2000f18c: 10000}.items(): W(k, v, 4)
    for _ in range(600):
        st = s.rbytes(0x2000c0ad, 1)[0]
        if st >= 7: break
        W(0x2000f586, {4: 8, 5: 0x20, 6: 0x10}.get(st, 0), 1); s.call(R.SELF_TEST, ())
    snap = s.snapshot(); pg = {}
    for p in range(1, 7):
        a.bench.snap = snap; a.put((263, p)); pg[p] = a.ir(1000, 27)
    def f(p, *regs): return [pg[p][r - 1000] for r in regs]
    ck("2A self-test steps 1-3 pass, 4-6 time out with IR 1003 = 4 (power not reached)", [f(p, 1002, 1003) for p in pg], [[2, 0]] * 3 + [[3, 4]] * 3)
    ck("2A step 1: 1008 battery V, 1009 SOC", f(1, 1008, 1009), [531, 77])
    ck("2A step 2: 1009 Hz, 1010-1015 voltages, 1016 power, 1017 grid reason", f(2, *range(1009, 1018)), [6001, 1201, 1206, 2407, 1202, 1205, 2408, 8, 11])
    ck("2A step 3: 1008 bus V, 1009-1011 PV V", f(3, *range(1008, 1012)), [3801, 2001, 2102, 2203])
    lim = [0x3412, 0x5453, 0x5251, 0x5655, 0x1234, 0x0b04, 0x2c]
    ck("2A steps 4-6: 1004-1010 = IR 145 swapped, 142, 143, 144, 146, 148, run trace", [f(p, *range(1004, 1011)) for p in (4, 5, 6)], [lim] * 3)
    ck("2A step 4: 1011-1013 PV V, 1014-1016 PV and 1017 battery in 0.1 kW", f(4, *range(1011, 1018)), [2001, 2102, 2203, 1, 2, 3, 4])
    ck("2A steps 5, 6: 1011-1013 in 0.1 kW", (f(5, 1011, 1012, 1013), f(6, 1011, 1012, 1013)), ([10, 4, 8], [5, 9, 7]))

def dsp1c():
    from dsp_emu import DspSim
    d = DspSim(); d.snapshot()
    def seed(raw=3300, hv=None):
        d.restore()
        for k, v in {0x11701: 1024, 0x1171b: 284, 0x1171c: 625, 0x1171e: 0x1a72, 0x1171f: 0x1a39, 0x10089: raw, 0x10084: 1900, 0x10085: 1900}.items(): d.w(k, v)
        if hv is not None: d.w(0x100c1, hv)
    r = {}
    for raw in (230, 235, 3300):
        seed(raw=raw); r[raw] = []
        for _ in range(7): d.call(0x82b75); r[raw].append(d.r(0x10347) & 0x2000)
    ck("1C low 2: battery reading below 284 counts (3.7 V) for 6 passes; 284 and a normal one don't set it", r, {230: [0] * 5 + [0x2000] * 2, 235: [0] * 7, 3300: [0] * 7})
    r = []
    for hv in (2000, 2538, 2539, 2700): seed(hv=hv); d.call(0x82b75); r.append((d.r(0x10347) & 0x4000, d.r(0x1013a) - d.r(0x1010c) > 228))
    ck("1C low 3: second bus reading over 228 counts (20.0 V) above the half-bus sum", all(bool(x) == y for x, y in r) and len({x for x, y in r}) == 2, True)
    r = []
    for f7, f8, f49 in ((0x2000, 0, 2), (0x4000, 0, 2), (0x6000, 0, 2), (0, 4, 2), (0, 0, 0)):
        d.w(0x10347, f7); d.w(0x10348, f8); d.w(0x11549, f49); d.w(0x11578, 0); d.call(0x902e9); r.append(d.r(0x11578))
    ck("1C codes from the flags", r, [2, 3, 2, 4, 1])
    r = []
    for dc in (3130, 3131, 3229, 3230): d.w(0x1013e, 530); d.w(0x1013d, dc); d.w(0x10348, 0); d.call(0x99aa0); r.append(d.r(0x10348) & 4)
    ck("1C low 4/high 2: bus not 6 x battery within 5.0 V", r, [4, 0, 0, 4])
    d.close()

def dsp2b():
    from dsp_emu import DspSim
    d = DspSim(); d.snapshot()
    def rel(al, ah, **k):
        d.restore()
        st = {0x11a58: 0x200 if not ah else 0x8210, 0x107fb: 0, 0x7f13: 0, 0x7f15: 0, 0x11dc9: 0x2000, 0x107f8: 0}
        st.update({int(x[1:], 16): v for x, v in k.items()})
        for x, v in st.items(): d.w(x, v)
        d.call(0x9fec7, al=al, ah=ah)
        return d.r(0x107fb), d.r(0x7f13), d.r(0x7f15)
    c = [rel(0, 0), rel(1, 0), rel(1, 1)]
    print("     (code, set, clear):", [tuple(map(hex, x)) for x in c])
    ck("2B grid wanted: grid relay (bit 7) closes, no code", (c[1][0], c[1][1] & 0x80, c[1][2] & 0x80), (0, 0x80, 0))
    ck("2B code 1: not wanted, grid relay open", (c[0][0], c[0][2] & 0x80), (1, 0x80))
    ck("2B code 5: generator chosen, GEN relay (bit 6) closes, grid relay opens", (c[2][0], c[2][1] & 0x40, c[2][2] & 0x80), (5, 0x40, 0x80))
    ck("2B codes 2, 3, 4", [rel(1, 0, x11a56=0x400)[0], rel(1, 0, x11a59=0x100)[0], rel(1, 0, x107f2=0x40)[0]], [2, 3, 4])
    d.close()

if len(sys.argv) > 1: globals()[sys.argv[1]](); sys.exit(bad > 0)
arm1b(); arm2a(); sys.stdout.flush()
for part, proj in (("dsp1c", "DSP_1C"), ("dsp2b", "DSP_2B")):      # one DSP project per process
    e = dict(os.environ)
    e["DSP_PROJECT"] = os.environ[proj]
    bad += subprocess.run([sys.executable, __file__, part], env=e).returncode != 0
print("DIFFs:", bad); sys.exit(bad > 0)
