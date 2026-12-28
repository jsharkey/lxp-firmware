"""18kPV: generator limit and boost (HR 177, HR 179 bit 8), the lowest values that the DSP's parser takes (HR 206, HR 237), the CT number of
HR 110 bits 5-6 and 12-13. App 0x1B with DSP 0x1C (1) or App 0x2A with DSP 0x2B (2).
    python3 exp_18k_gen.py 1|2
Routine run alone, sensors set by hand. Addresses are DSP 0x1C's; wmap.py carries them over. HR 206 is patched into the frame byte, as the App
works that byte out from the time of day and other settings."""
import sys
from rig18k import *
from wmap import Map
W = int(sys.argv[1]); r = Rig(W); d = r.d
m = Map("lux0952", "lux1453") if W == 2 else None
if m: [m.fn(a) for a in (0x8aaef, 0x8a8e7, 0x8a4b7, 0x8bb14)]; m.fn(0x8aaef)
def w(a):
    if not m: return a
    if 0x11730 <= a < 0x11760: return a + 0x144a          # the block of rated powers; HR 177 is at 11752 on 1C and 12b9c on 2B
    return m.word(a)
A = m.fn if m else (lambda a: a)
print("routine %x" % A(0x8aaef), "similarity", m.f[0x8aaef][0] if m else 1)
b179 = r.hr(179)
def out(state, imp, h177, boost, gen=1):
    r.load([(179, b179 & ~0x100 | boost << 8), (177, h177)], gen=bool(gen))
    d.w(w(0x10428), state); d.w(w(0x11543), 0x2000 if gen else 0); d.w(w(0x10be9), 0x20); d.w(w(0x11115), 1)
    for x in (0x11738, 0x1173e, 0x11740, 0x11742, 0x11746): d.wl(w(x), 120000)
    d.wl(w(0x10baa), 120000)
    for _ in range(53): d.call(A(0x8aaef), al=imp * 10 & 0xffff, ah=(imp * 10 >> 16) & 0xffff)
    return [round(f32(d.rl(w(x))) / 10) for x in (0x10b4c, 0x114fc)]
def tryw(f, *a):
    try: return f(*a)
    except Exception as e: return repr(e)[:80]
for st in (0x20, 0xC):
    for boost in (0, 1):
        for imp in (3000, -3000, -6000): print("state %x, HR 179 b8 = %d, generator W %d | two limits in W at HR 177 = 4 / 8 kW:" % (st, boost, imp), tryw(out, st, imp, 40, boost), tryw(out, st, imp, 80, boost), flush=True)
    print("control, no generator: at 4 / 8 kW:", tryw(out, st, -3000, 40, 1, 0), tryw(out, st, -3000, 80, 1, 0), flush=True)
# ---- parser: which DSP words follow a frame byte, and how
def follow(block, byte, vals):
    base = {}
    f = r.load([]); res = {}
    for v in vals:
        d.restore()
        for b in f:
            x = bytearray(b)
            if b[0] == f[block][0] and b is f[block]: x[byte] = v
            d.w(r.r.RX, *x); d.call(r.r.PARSE, al=4)
        res[v] = r.ram()
    k0 = res[vals[0]]
    ks = [k for k in (k0 if isinstance(k0, dict) else range(len(k0))) if len({res[v][k] for v in vals}) > 1]
    return {("%x" % k): [res[v][k] for v in vals] for k in ks}
for name, bl, by, vals in (("HR 206 byte (0.1 kW)", 3, 0x1b, (0, 1, 10, 19, 20, 21, 50, 255)), ("HR 237 byte", 3, 0x20, (0, 1, 3, 4, 5, 60)), ("the byte before it", 3, 0x1a, (0, 1, 19, 20, 21, 50))):
    x = tryw(follow, bl, by, vals); print(name, vals, "->", x if not isinstance(x, dict) else {k: v for k, v in list(x.items())[:12]}, flush=True)
b110 = r.hr(110)
def ct(n): r.load([(110, b110 & ~0x3060 | (n & 3) << 5 | n >> 2 << 12)]); return r.ram()
b = {n: ct(n) for n in range(8)}; ks = [k for k in (b[0] if isinstance(b[0], dict) else range(len(b[0]))) if len({b[n][k] for n in b}) > 1]
print("HR 110 CT number 0-7 -> words:", {("%x" % k): ["%x" % b[n][k] for n in b] for k in ks})
d.close()
