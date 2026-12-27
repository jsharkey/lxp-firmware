"""Where every 18kPV setting of models/ and newer/ lands in the DSP: two values written over Modbus in the factory App, its frames parsed by
the DSP, and the frame bytes and DSP words that differ.
    python3 exp_land18k.py 1 > land1.txt     # App 0x1B + DSP 0x1C;   2: App 0x2A + DSP 0x2B
Prints: register, the two values, frame block:byte => the DSP words that differ (none: the setting doesn't reach the DSP)."""
import os, re, sys, yaml
from rig18k import *
def pick(rng, cur):
    m = re.search(r"(\d+)\s*-\s*(\d+)", str(rng))
    if m: lo, hi = int(m[1]), int(m[2])
    else:
        v = [int(x) for x in re.findall(r"\d+", str(rng))]
        if not v: return []
        return [x for x in v if x != cur][:3]
    return [x for x in dict.fromkeys((cur + 1, cur - 1, cur + 10, cur - 10, (lo + hi) // 2, lo, hi)) if lo <= x <= hi and x != cur]
if __name__ == "__main__":
    which = int(sys.argv[1]); r = Rig(which)
    D = FW + "/docs/wiring/ARM-UART5-dongle/data/"
    regs = {}
    for f in ("models/18kpv.yaml", "newer/18kpv.yaml"):
        for k, v in (yaml.safe_load(open(D + f)).get("HR") or {}).items():
            if isinstance(v, dict): regs[str(k)] = v
    f0 = r.load([], gen=True); base = r.ram(); skip = set(range(r.r.RX, r.r.RX + 64))
    only = set(sys.argv[2:])
    for k, v in regs.items():
        m = re.fullmatch(r"(\d+)(?: b(\d+)(?:-(\d+))?)?", k)
        if not m or int(m[1]) > 500 or (only and m[1] not in only): continue
        n = int(m[1]); rng = (v.get("range") or {}).get("write", "0-65535")
        try: r.frames([]); cur = r.hr(n)
        except Exception as e: print("HR", k, "| not read:", str(e)[:40]); continue
        tries = [cur ^ 1 << b for b in range(int(m[2]), int(m[3] or m[2]) + 1)][:4] if m[2] else pick(rng, cur)[:4]
        out = []; fd = []; used = None
        for t in tries:
            try: f = r.frames([(n, t)], True)
            except Exception as e: continue
            used = t; fd = ["%d:%x" % (i, j) for i, (p, q) in enumerate(zip(f0, f)) for j, (x, y) in enumerate(zip(p, q)) if x != y]
            if not fd: continue
            r.load([(n, t)], gen=True); now = r.ram(); out = [(a, base[a], now[a]) for a in base if a not in skip and base[a] != now[a]]
            if out: break
        print("HR %s (%s) | %s -> %s |" % (k, v.get("field"), cur, used), " ".join(fd[:6]) + (" => " if fd else "") + " ".join("%x:%x>%x" % x for x in out[:12]) or ("none" if used is not None else "no value accepted"), flush=True)
    r.d.close()
