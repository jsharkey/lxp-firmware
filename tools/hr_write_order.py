#!/usr/bin/env python3
"""Cross-register write rules of the factory dongle HR write path (read-only RE tool).

Drives each factory image's own func-06 write handler in the emulator, the way the
dongle would, to find which holding registers must be written before which:

  scan [LO HI]    for every HR 0-255 (or LO..HI-1, to split the scan over processes): write a ladder of values (fresh boot snapshot
                  each time) and record (a) the settings RAM the write handler READS
                  that belongs to another register (a candidate "S bounds R") and
                  (b) every OTHER register whose read-back changes (a side-effect:
                  "writing R overwrites S"). Prints one line per register with any.
  seq PRE R LO HI apply the writes PRE ("reg=val,reg=val", in order; "-" = none),
                  then list the values of R in LO..HI the handler accepts.
  bits PRE R      with PRE applied, toggle each bit of R from its current value:
                  which bit changes are refused.
  bitfx R         toggle each bit of R alone and list the registers that change.
  order CHAIN TGT apply targets TGT ("reg=val,...") to one coupled-limit group in the order
                  write-order.md gives: CHAIN lists the group low end first, tiers split by
                  "/" and members of a tier by "+" (e.g. 125/105+164). Members that rise are
                  written top tier first, then those that fall bottom tier first. Prints each
                  write's verdict, then the same targets in register-number order.

Images (all from reference/, see reference/README.md):
  --model 12k  ceaa-07xx_vE_260214.bin       handler sub_0801f438(0, req, resp) -> setter sub_0801f596
  --model 18k  FAAB-1Bxx_20240528_App.bin    handler sub_0801c704(frame, 0), factory defaults loaded
  --model 6k   ccaa-xx12xx_comm_250806.bin   handler sub_08036524(0, req, resp), settings from a full boot
  --model xr  FCAA-07xx_M3_App_20260713.bin  dispatcher sub_080555f4(req, len, 0), factory defaults loaded
Read-back uses each image's own HR getter / bank serializer (tools/reg_ram_trace.py).

Usage:
  python3 tools/hr_write_order.py --model 12k scan
  python3 tools/hr_write_order.py --model 12k seq 105=50,164=30 125 0 120
  python3 tools/hr_write_order.py --model 18k seq 37=1000,33=1500 29 0 7000
  python3 tools/hr_write_order.py --model 12k bits 0=39617 226
  python3 tools/hr_write_order.py --model 18k bitfx 110
  python3 tools/hr_write_order.py --model 12k order 125/105+164 125=30,105=50,164=40
  PRE=0=39360 python3 tools/hr_write_order.py --model 12k scan   # scan from a lead-acid base

Limits: a read the handler makes only on a branch the ladder never takes is missed,
so scan again from other base states (PRE=...). The read-back is taken right after the
handler returns; tools/hr_write_timing.py checks the running firmware afterwards. Results are the
emulated factory code, not a unit. Findings: docs/wiring/ARM-UART5-dongle/write-order.md.
"""
import argparse, collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = {"12k": "ceaa-07xx_vE_260214.bin", "18k": "FAAB-1Bxx_20240528_App.bin",
          "6k": "ccaa-xx12xx_comm_250806.bin", "xr": "FCAA-07xx_M3_App_20260713.bin"}
NREG = 256
# settings RAM every write reads for its reply or prologue, not a cross-register rule:
# the serial number (HR 2-6) echoed into the reply; on the 18kPV, HR 0/1/19 (and HR 205
# once HR 1 bit 3 is set) read by the prologue of every write.
NOISE = {"12k": {2, 3, 4, 5, 6}, "6k": {2, 3, 4, 5, 6}, "18k": {0, 1, 19, 205}, "xr": {0, 1, 2, 3, 4, 5, 6, 19, 91}}
LADDER = [0, 1, 2, 3, 4, 5, 10, 15, 20, 50, 90, 99, 100, 101, 120, 121, 150, 200, 255, 256,
          400, 480, 500, 540, 560, 600, 1000, 1500, 0x7fff, 0x8000, 0xffff]


class Model:
    def __init__(self, model):
        self.model = model
        os.environ["LXP_FACTORY_IMAGE"] = os.path.join(HERE, "..", "reference", IMAGES[model])
        sys.path.insert(0, HERE)
        from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
        self._hooks = (UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE)
        if model == "xr":
            from write6k import WriterXR
            self.xr = WriterXR()
            self.sim = self.xr.sim
            self.hi = 0x2000e800
            self.sim.restore(self.xr.snap)
        elif model == "18k":
            import trace18k as T
            self.T = T
            self.tr = T.Tracer(defaults=True)            # factory defaults, model code 6, sanitizer
            self.sim = self.tr.sim
            self.hi = 0x2000f000
        else:
            import reg_ram_trace as R
            self.R = R
            self.sim = R.boot()
            if model == "12k":
                self.H, self.FLAG, self.REQ, self.RESP = 0x0801f438, 0x2000db6d, 0x2000e800, 0x2000ec00
                self.hi = 0x2000e800
            else:
                from seg6k import Seg6k                    # limits HR 176/177 need the full boot
                ram = bytes(Seg6k().boot().sim.uc.mem_read(0x20000000, 0xe000))
                self.sim.uc.mem_write(0x20000000, ram)
                self.H, self.FLAG, self.REQ, self.RESP = 0x08036524, R.SIXK_FLAG, R.SIXK_REQ, R.SIXK_RESP
                self.hi = 0x2000e000
        self.snap = self.sim.snapshot()

    def reset(self):
        self.sim.restore(self.snap)

    def rebase(self, spec):
        """Apply writes 'reg=val,...' on top of the snapshot and make that the new base."""
        self.reset()
        out = [(r, v, self.write(r, v, keep=True)[0]) for r, v in parse(spec)]
        self.snap = self.sim.snapshot()
        return out

    def read_all(self):
        if self.model == "xr":
            return list(self.xr.bank()[:NREG])
        if self.model == "18k":
            T = self.T
            self.sim.call(T.SERIALIZER["hr"], (0, T.BANK, 0))
            b = self.sim.rbytes(T.BANK, 2 * NREG)
            return [b[2 * i] | b[2 * i + 1] << 8 for i in range(NREG)]
        out = []
        for r in range(NREG):
            try:
                out.append(self.sim.call(self.R.GETTER["hr"], (r,)) & 0xFFFF)
            except Exception:                          # noqa: BLE001
                out.append(None)
        return out

    def reg_ram(self):
        """register -> the settings RAM bytes its getter / serializer reads."""
        self.reset()
        if self.model == "18k":
            src, _ = self.tr.bank("hr")
            m = {r: sorted({a + k for a, s in src.get(r, []) for k in range(s)}) for r in range(NREG)}
        elif self.model == "xr":                       # reads up to a store into the bank belong to that register
            m, pend, B = collections.defaultdict(set), [], self.xr.BANK
            def on(u, acc, ad, sz, v, x):
                if acc == 16 and 0x20000000 <= ad < self.hi and not B <= ad < B + 1000:
                    pend.append((ad, sz))
                elif acc == 17 and B <= ad < B + 2 * NREG:
                    m[(ad - B) // 2] |= {a + k for a, s in pend for k in range(s)}
                    if (ad - B) % 2 or sz > 1:
                        pend.clear()
            h = self.sim.uc.hook_add(self._hooks[0] | self._hooks[1], on)
            self.xr.bank()
            self.sim.uc.hook_del(h)
        else:
            m = {}
            for r in range(NREG):
                self.reset()
                try:
                    reads = self.R.trace(self.sim, "hr", r)[1]
                except Exception:                      # noqa: BLE001
                    reads = []
                m[r] = sorted({a + k for a, s in reads for k in range(s)})
        self.reset()
        return m

    def write(self, reg, val, keep=False, reads=False):
        """One func-06 write. Returns (exception code or None, [(addr, size)] RAM reads)."""
        s = self.sim
        if not keep:
            self.reset()
        if self.model == "18k":
            T, fr = self.T, 0x20000200
            s.wbytes(fr, bytes([1, 6]) + b"0123456789" + struct.pack("<HH", reg, val) + b"\0\0")
            s.wbytes(T.EXC_FLAG, b"\0")
            fn, args = T.MB_WRITE, (fr, 0)
        elif self.model == "xr":
            X = self.xr
            fr = b"\0\x06" + b"\0" * 10 + struct.pack("<HH", reg, val)
            fr += struct.pack("<H", X.crc(fr))
            s.uc.mem_write(X.REQ, fr + b"\0" * 8)
            s.uc.mem_write(X.REPLY, b"\xee" * 0x20)
            fn, args = X.DISPATCH, (X.REQ, len(fr), 0)
        else:
            s.uc.mem_write(self.FLAG, bytes([s.uc.mem_read(self.FLAG, 1)[0] & 0xFE]))   # dongle framing
            req = bytearray(0x40)
            req[0], req[1], req[2:12] = 1, 6, b"0123456789"
            struct.pack_into("<HH", req, 12, reg, val)
            s.uc.mem_write(self.REQ, bytes(req))
            s.uc.mem_write(self.RESP, b"\xee" * 0x40)
            fn, args = self.H, (0, self.REQ, self.RESP)
        rd = []
        h = (s.uc.hook_add(self._hooks[0], lambda u, a, ad, sz, v, x:
                           rd.append((ad, sz)) if 0x20000000 <= ad < self.hi else None)
             if reads else None)
        crash = False
        try:
            s.call(fn, args)
        except Exception:                              # noqa: BLE001 - a crash is a result too
            crash = True
        finally:
            if h is not None:
                s.uc.hook_del(h)
        if crash:
            return "crash", rd
        if self.model == "18k":
            return (3 if s.rbytes(self.T.EXC_FLAG, 1)[0] == 1 else None), rd
        if self.model == "xr":
            r = s.rbytes(self.xr.REPLY, 0x12)
            return (r[14] if r[1] == 0x86 else None if r[1] == 6 else "no reply"), rd
        r = s.rbytes(self.RESP, 0x10)
        return (r[14] if r[1] & 0x80 else None), rd


def parse(spec):
    if not spec or spec == "-":
        return []
    return [tuple(int(x, 0) for x in kv.split("=")) for kv in spec.split(",")]


def runs(vals):
    out = []
    for v in vals:
        if out and v == out[-1][1] + 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return ",".join(f"{a}-{b}" if a != b else str(a) for a, b in out) or "none"


def cmd_scan(m, lo=0, hi=NREG):
    ram = m.reg_ram()
    owner = collections.defaultdict(set)
    for r, bs in ram.items():
        for b in bs:
            owner[b].add(r)
    base = m.read_all()
    noise = NOISE[m.model]
    for R in range(lo, hi):
        cur = base[R] or 0
        vals = sorted(set(LADDER + [cur, (cur + 1) & 0xFFFF, (cur - 1) & 0xFFFF]
                          + [1 << k for k in range(16)] + [cur ^ (1 << k) for k in range(16)]))
        nacc, deps, fx = 0, set(), collections.defaultdict(set)
        own = set(ram.get(R, []))
        for v in vals:
            exc, rd = m.write(R, v, reads=True)
            after = m.read_all()
            nacc += exc is None
            for a, s in rd:
                for b in range(a, a + s):
                    if b not in own:
                        deps |= owner.get(b, set())
            for S in range(NREG):
                if S != R and after[S] != base[S]:
                    fx[S].add((v, after[S]))
        deps -= noise | {R}
        if deps or fx:
            f = ", ".join(f"HR{S} (e.g. w={sorted(x)[0][0]} -> {sorted(x)[0][1]})" for S, x in sorted(fx.items()))
            print(f"HR{R:3d} boot={cur:<5d} accepted {nacc}/{len(vals)}"
                  + (f"  reads HR {sorted(deps)}" if deps else "") + (f"  changes {f}" if f else ""))


def cmd_seq(m, pre, R, lo, hi):
    m.reset()
    rej = [f"HR{r}={v}: exc {e}" for r, v in parse(pre) for e in [m.write(r, v, keep=True)[0]] if e is not None]
    snap = m.sim.snapshot()
    ok = []
    for v in range(lo, hi + 1):
        m.sim.restore(snap)
        if m.write(R, v, keep=True)[0] is None:
            ok.append(v)
    print(f"[{pre}] HR{R} accepts {runs(ok)}" + (f"   (pre-write refused: {rej})" if rej else ""))


def cmd_bits(m, pre, R):
    m.reset()
    for r, v in parse(pre):
        m.write(r, v, keep=True)
    snap = m.sim.snapshot()
    cur = m.read_all()[R]
    res = []
    for k in range(16):
        m.sim.restore(snap)
        res.append("." if m.write(R, cur ^ (1 << k), keep=True)[0] is None else "x")
    print(f"[{pre}] HR{R} = 0x{cur:04x}; toggling bit 15..0: {''.join(reversed(res))}  (x = refused)")


def cmd_bitfx(m, R):
    m.reset()
    base = m.read_all()
    cur = base[R]
    print(f"HR{R} = 0x{cur:04x}")
    for k in range(16):
        m.reset()
        if m.write(R, cur ^ (1 << k), keep=True)[0] is not None:
            continue
        after = m.read_all()
        ch = [f"HR{S} {base[S]}->{after[S]}" for S in range(NREG) if S != R and after[S] != base[S]]
        if ch:
            print(f"  bit {k:2d} {'cleared' if cur >> k & 1 else 'set'}: " + ", ".join(ch))


def cmd_order(m, chain, tgt, pre=""):
    tiers = [[int(x) for x in t.split("+")] for t in chain.split("/")]
    tgt = dict(parse(tgt))
    m.reset()
    for r, v in parse(pre):
        m.write(r, v, keep=True)
    snap = m.sim.snapshot()
    cur = m.read_all()
    up = [r for t in reversed(tiers) for r in t if r in tgt and tgt[r] > cur[r]]
    down = [r for t in tiers for r in t if r in tgt and tgt[r] < cur[r]]
    for label, seq in (("rule", up + down), ("register order", sorted(r for r in tgt if tgt[r] != cur[r]))):
        m.sim.restore(snap)
        steps = [f"HR{r} {cur[r]}->{tgt[r]}: " + ("ok" if m.write(r, tgt[r], keep=True)[0] is None else "REFUSED")
                 for r in seq]
        print(f"{label:>14}: " + "; ".join(steps))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=sorted(IMAGES), default="12k")
    ap.add_argument("cmd", choices=["scan", "seq", "bits", "bitfx", "order"])
    ap.add_argument("args", nargs="*")
    a = ap.parse_args()
    m = Model(a.model)
    if os.environ.get("PRE"):
        print("base:", m.rebase(os.environ["PRE"]))
    if a.cmd == "scan":
        cmd_scan(m, *map(int, a.args))
    elif a.cmd == "seq":
        cmd_seq(m, a.args[0], int(a.args[1]), int(a.args[2]), int(a.args[3]))
    elif a.cmd == "bits":
        cmd_bits(m, a.args[0], int(a.args[1]))
    elif a.cmd == "bitfx":
        cmd_bitfx(m, int(a.args[0]))
    else:
        cmd_order(m, a.args[0], a.args[1])


if __name__ == "__main__":
    main()
