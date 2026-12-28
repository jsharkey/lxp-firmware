"""18kPV: how far under HR 206 the DSP acts (peak shaving), its lowest value, and the charge limit by HR 177 without boost.
    python3 exp_18k_shave.py 1|2       App 0x1B with DSP 0x1C, App 0x2A with DSP 0x2B
Routines 8c409 (starts discharging) and 8bb14 (charge limit) run alone, sensors set by hand. HR 206 is patched into its frame byte, block 3
byte 0x1B, because the App sends 0 there outside the peak-shaving window. Addresses are DSP 0x1C's."""
import sys
from rig18k import *
from wmap import Map
W = int(sys.argv[1]); r = Rig(W); d = r.d
m = Map("lux0952", "lux1453") if W == 2 else None
if m: [m.fn(a) for a in (0x8c409, 0x8bb14, 0x8be86, 0x8aaef, 0x8a8e7)]
A = m.fn if m else (lambda a: a)
HAND = {0x10b76: 0x119be, 0x10ba8: 0x11a16, 0x10b60: 0x119a8, 0x10b6a: 0x119b2, 0x10b62: 0x119aa, 0x10b64: 0x119ac, 0x10b6c: 0x119b4, 0x10b6e: 0x119b6,
        0x10be8: 0x11a57, 0x10be9: 0x11a58, 0x10bea: 0x11a59, 0x11543: 0x127cb, 0x10428: 0x107e4}   # DSP 0x2B, read off 8d1a1 beside 8c409
def w(a):
    if not m: return a
    if a in HAND: return HAND[a]
    return a + 0x144a if 0x11730 <= a < 0x11760 else m.word(a)
print("routines %x %x" % (A(0x8c409), A(0x8bb14)))
def frames(h206, regs=(), gen=False):
    f = r.load(regs, gen); d.restore()
    for _ in range(2):
        for i, b in enumerate(f):
            x = bytearray(b)
            if i == 3: x[0x1b] = h206
            d.w(r.r.RX, *x); d.call(r.r.PARSE, al=4)
CNT = []                                                       # counters; a fresh RAM has 0 there anyway
for a in (0x108e9, 0x108ea, 0x108e6, 0x108e7):
    try: CNT.append(w(a))
    except KeyError: pass
def starts(h206, imp, n=420):
    frames(h206); d.w(w(0x11543), d.r(w(0x11543)) | 0x2000); d.w(w(0x10428), 4); d.w(w(0x10be8), 0); d.w(w(0x10be9), 0); d.w(w(0x10bea), 0)
    for a in CNT: d.w(a, 0)
    for a in (0x10b60, 0x10b6a, 0x10b62, 0x10b64, 0x10b6c, 0x10b6e): d.wl(w(a), 0)
    for a in (0x10b76, 0x10ba8): d.wl(w(a), imp * 10)
    for _ in range(n): d.call(A(0x8c409))
    return d.r(w(0x10be8)) >> 4 & 1
for h in (1, 2, 5, 20, 50):
    lo, hi = 0, 6000                                           # W; starts(lo) = 0, starts(hi) = 1
    if starts(h, hi) != 1 or starts(h, lo) != 0: print("HR 206 = %d: no edge" % h, starts(h, hi), starts(h, lo)); continue
    while hi - lo > 5:
        x = (lo + hi) // 2
        lo, hi = (lo, x) if starts(h, x) else (x, hi)
    print("HR 206 = %.1f kW: discharging starts above a grid import of %d-%d W" % (h / 10, lo, hi), flush=True)
def charge(h177, gen, boost=0):
    b = r.hr(179); r.load([(179, b & ~0x100 | boost << 8), (177, h177)], gen=gen)
    d.w(w(0x10428), 0x20); d.w(w(0x10be9), 0x20 if gen else 0); before = r.ram(); d.call(A(0x8bb14)); return r.ram()
try:
    x, y = charge(40, True), charge(80, True); ks = [k for k in (x if isinstance(x, dict) else range(len(x))) if x[k] != y[k]]
    print("HR 177 = 4 / 8 kW without boost, RAM words that differ after the charge limit routine:", {"%x" % k: (x[k], y[k]) for k in ks})
    x, y = charge(40, False), charge(80, False); ks2 = [k for k in (x if isinstance(x, dict) else range(len(x))) if x[k] != y[k]]
    print("   control on the grid:", {"%x" % k: (x[k], y[k]) for k in ks2})
except Exception as e: print("charge:", repr(e)[:150])
d.close()
