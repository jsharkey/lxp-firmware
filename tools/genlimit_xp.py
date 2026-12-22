#!/usr/bin/env python3
"""12000XP / 6000XP: does the ARM compare generator power with HR 177 GenRatePower?

The 18kPV ARM does (tools/genlimit18k.py). This looks for an XP counterpart. It boots a
factory image under its RTOS, sets HR 177, and keeps the DSP telemetry bank showing a
generator on the AC input (the bits IR 77 bit 0 is built from) at the given power. It then
prints every instruction that reads HR 177's RAM or the parallel-sync copy of it, every
instruction that reads the generator power (IR 27's RAM), and the fault / warning words
(IR 60-63) each time they change. Run it with --power below and above --limit and compare.

Read-only; needs unicorn and the images in reference/ (tools/hex2bin.py).

Usage:  python3 tools/genlimit_xp.py 12k|6k [--limit W] [--power W] [--mode 0x10]
                                            [--seconds S] [--interval N]
--interval is the instructions run per 1 ms tick: fewer = more virtual time per second of
run time, but too few starves the tasks.
"""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PC
import parity6k

M = {  # HR 177, sync copy, IR 27 (u32 0.1 W), IR 77, IR 60/61, IR 62/63; then the telemetry
       # bank, its grid/generator power (s32 0.1 W) and AC-source word, and frame counters
    "12k": dict(hr=0x2000c905, copy=0x2000d35a, p=0x2000d118, ac=0x2000d0e6, f=0x2000d17c, w=0x2000d180,
                bank=0x2000ce5c, grid=0x7c, src=0xbc, fresh=0x2000da3c),
    "6k": dict(hr=0x20006455, copy=0x20006da6, p=0x20006b68, ac=0x20006b3a, f=0x20006bcc, w=0x20006bd0,
               bank=0x20006a78, grid=0x6c, src=0x9c, fresh=0x20007340),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", choices=M)
    ap.add_argument("--limit", type=int, default=1000)
    ap.add_argument("--power", type=int, default=5000)
    ap.add_argument("--mode", type=lambda v: int(v, 0), default=0x10, help="inverter state byte (IR 0)")
    ap.add_argument("--seconds", type=float, default=2)
    ap.add_argument("--interval", type=int, default=20000)
    a = ap.parse_args()
    m = M[a.model]
    sim, _ = parity6k.boot(a.model, rtos=True)      # enables the RTOS hooks
    sim._tick_interval = a.interval
    uc = sim.uc
    wr = lambda ad, v, n: uc.mem_write(ad, v.to_bytes(n, "little"))
    rd = lambda ad, n: int.from_bytes(uc.mem_read(ad, n), "little")
    wr(m["hr"], a.limit, 2)
    # flash-programming busy flag, which nothing models (as tests/test_arm_sim_factory_only.py)
    uc.hook_add(UC_HOOK_MEM_READ, lambda u, t, ad, sz, v, x: wr(0x4002200c, 0x20, 4),
                begin=0x4002200c, end=0x4002200f)
    calls = collections.Counter()

    def feed(u, ad, sz, name):
        calls[name] += 1
        b = m["bank"]
        wr(b, a.mode, 1)
        wr(b + m["grid"], a.power * 10, 4)
        wr(b + m["src"], rd(b + m["src"], 4) & ~(3 << 29) | 2 << 29, 4)    # 2 = generator
        wr(m["fresh"], 0x00540016, 4)

    for name in ("classify", "power"):
        ad = parity6k.CFG[a.model]["fn"][name]
        uc.hook_add(UC_HOOK_CODE, feed, name, begin=ad, end=ad)

    def watch(ad, n):
        c = collections.Counter()

        def cb(u, t, at, sz, v, x):
            if at + sz > ad:
                c[u.reg_read(UC_ARM_REG_PC)] += 1
        uc.hook_add(UC_HOOK_MEM_READ, cb, begin=ad - 3, end=ad + n - 1)     # - 3: wider loads
        return c

    seen = [("HR 177", watch(m["hr"], 2)), ("sync copy", watch(m["copy"], 2)), ("IR 27", watch(m["p"], 4))]
    words = []
    for t in range(0, int(a.seconds * 1000), 100):
        sim.run(100 * a.interval)
        cur = "%08x/%08x" % (rd(m["f"], 4), rd(m["w"], 4))
        if not words or words[-1][1] != cur:
            words.append((t / 1000, cur))
    print(f"{a.model}: HR 177 = {rd(m['hr'], 2)} W, state 0x{a.mode:02x}, {a.seconds:g} s; "
          f"IR 27 = {rd(m['p'], 4) // 10} W, IR 77 = 0x{rd(m['ac'], 2):02x}, "
          + ", ".join(f"{k} ran {n}x" for k, n in calls.items()))
    for what, c in seen:
        print(f"  {what} read at:", ", ".join(f"0x{p:08x} x{n}" for p, n in sorted(c.items())) or "nowhere")
    print("  fault/warning words:", ", ".join(f"{w} from {t:g} s" for t, w in words))


if __name__ == "__main__":
    main()
