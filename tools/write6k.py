#!/usr/bin/env python3
"""6000XP (ccaa-xx12xx) holding-register write profile: which func-06 values the
factory Modbus code accepts, and what then reads back.

The dongle-side dispatcher sub_080283fc sends func 03/04 to sub_0803604c and func
06/16 to sub_08036524 (args: 0, request frame, response buffer). A request is the
dongle frame: address, func, SN[10], then register and value (little-endian, at
+12 and +14). A refused write answers func | 0x80 with the exception code at +14
(3 = illegal value). Each write starts from the same booted snapshot, so writes
don't accumulate. The read-back is the HR getter sub_0803468c, as in
tools/reg_ram_trace.py.

For every register the tool writes a fixed ladder of values, then binary-searches
the accepted range's edges (one contiguous range), or the per-byte limits when
the low and high bytes are checked apart (hour/minute words).

Usage:
  python3 tools/write6k.py 99 105            # HR 99..105, markdown table
  python3 tools/write6k.py 0 256 --csv --jobs=4   # every HR, CSV, 4 processes
  python3 tools/write6k.py 101 --value=125   # one write, with its stores
  python3 tools/write6k.py 105 --after=125=5 # profile HR 105 after HR 125 = 5 was written
  python3 tools/write6k.py 0 --field=8:2     # HR 0 bits 8-9 alone, the other bits at their boot value
  python3 tools/write6k.py 0 256 --18kpv     # the same on the 18kPV image (FAAB-1Bxx, write handler
                                             # sub_0801c704, booted as tools/trace18k.py does)
  python3 tools/write6k.py 0 366 --xr60      # the same on the XR 60 image (FCAA-07xx, dispatcher
                                             # sub_080555f4, factory defaults loaded)
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("LXP_FACTORY_IMAGE", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                         "..", "reference", "ccaa-xx12xx_comm_250806.bin"))
import reg_ram_trace as R
from unicorn import UC_HOOK_MEM_WRITE

WRITE_HANDLER = 0x08036524
SCAN = 0x1000                    # values below this are each written; above it the accepted
                                 # intervals' edges are binary-searched between ladder points
RAM_COPY = 0xe000                # RAM below the scratch frames (SIXK_REQ = 0x2000e000) and the stack
LADDER = [0, 1, 10, 50, 100, 101, 120, 121, 255, 256, 1000, 0x0017, 0x0018, 0x0101, 0x0201, 0x1701,
          0x3b17, 0x3c00, 0x7fff, 0x8000, 0xffff]


class Writer:
    def __init__(self):
        # Settings RAM as the full boot leaves it (tools/seg6k.py: the App with its RTOS, ~6 M
        # instructions), copied into a short reset run whose CPU state allows direct calls. A short
        # run alone leaves the limits HR 176/177 are checked against (0x20006b42/0x20006b44, copied
        # in late at 0x08014070) at 0, so only 0 would be accepted.
        from seg6k import Seg6k
        full = Seg6k().boot().sim
        ram = bytes(full.uc.mem_read(0x20000000, RAM_COPY))
        self.sim = R.boot()
        self.sim.uc.mem_write(0x20000000, ram)
        self.snap = self.sim.snapshot()

    def read(self, reg):
        return self.sim.call(R.GETTER["hr"], (reg,)) & 0xFFFF

    def write(self, reg, val, stores=False):
        s = self.sim
        s.restore(self.snap)
        s.uc.mem_write(R.SIXK_FLAG, bytes([s.uc.mem_read(R.SIXK_FLAG, 1)[0] & 0xFE]))
        req = bytearray(0x40)
        req[0], req[1] = 1, 6
        struct.pack_into("<HH", req, 12, reg, val)
        s.uc.mem_write(R.SIXK_REQ, bytes(req))
        s.uc.mem_write(R.SIXK_RESP, b"\xee" * 0x40)
        W = {}
        def on_w(uc, acc, addr, size, value, ud):
            if 0x20000000 <= addr < 0x2000e000:
                W[addr] = (size, value & ((1 << (8 * size)) - 1))
        h = s.uc.hook_add(UC_HOOK_MEM_WRITE, on_w) if stores else None
        try:
            s.call(WRITE_HANDLER, (0, R.SIXK_REQ, R.SIXK_RESP))
            err = None
        except Exception as e:                       # noqa: BLE001 - a crash is a result too
            err = str(e)[:80]
        finally:
            if h is not None:
                s.uc.hook_del(h)
        r = bytes(s.uc.mem_read(R.SIXK_RESP, 0x10))
        exc = r[14] if r[1] & 0x80 else None
        out = {"value": val, "exception": exc, "error": err,
               "readback": None if exc is not None or err else self.read(reg)}
        if stores:
            out["stores"] = W
        return out

    def ok(self, reg, val):
        r = self.write(reg, val)
        return r["exception"] is None and r["error"] is None

    def _edge(self, reg, good, bad, make=lambda v: v):
        while abs(bad - good) > 1:
            mid = (good + bad) // 2
            if self.ok(reg, make(mid)):
                good = mid
            else:
                bad = mid
        return good

    def profile(self, reg):
        s = self.sim
        s.restore(self.snap)
        boot = self.read(reg)
        vals = LADDER + ([boot] if boot not in LADDER else [])
        res = [self.write(reg, v) for v in vals]
        acc = sorted(r["value"] for r in res if r["exception"] is None and r["error"] is None)
        out = {"reg": reg, "boot": boot, "ladder": res, "range": None, "bytes": None, "values": None,
               "transform": sorted({(r["value"], r["readback"]) for r in res
                                    if r["readback"] is not None and r["readback"] != r["value"]})}
        if not acc:
            v = [x for x in range(256) if self.ok(reg, x)]
            out["values"] = v or None
            return out
        iv = ranges([v for v in range(SCAN) if self.ok(reg, v)])      # every value below SCAN, one by one
        pts = sorted({v for v in vals if v >= SCAN} | {SCAN, 0xffff})    # above it, edges binary-searched
        oks = [self.ok(reg, v) for v in pts]
        start = None
        for k, (v, good) in enumerate(zip(pts, oks)):
            if good and start is None:
                start = v if k == 0 else self._edge(reg, v, pts[k - 1])
            if start is not None and (not good or k == len(pts) - 1):
                end = v if good else self._edge(reg, pts[k - 1], v)
                if iv and start == iv[-1][1] + 1:
                    iv[-1] = (iv[-1][0], end)
                else:
                    iv.append((start, end))
                start = None
        out["range"] = iv
        if len(iv) == 1 and iv[0][1] - iv[0][0] < 0x200:
            return out
        a0 = acc[0]                                      # low and high byte checked apart (hour/minute, day/hour)?
        lo_ok = ranges([v for v in range(0x100) if self.ok(reg, (a0 & 0xff00) | v)])
        hi_ok = ranges([v for v in range(0x100) if self.ok(reg, (v << 8) | (a0 & 0xff))])
        if len(lo_ok) == 1 and len(hi_ok) == 1:
            (l0, l1), (h0, h1) = lo_ok[0], hi_ok[0]
            pred = lambda v: l0 <= (v & 0xff) <= l1 and h0 <= (v >> 8) <= h1
            probe = vals + [l1 | h1 << 8, l0 | h0 << 8, (l1 + 1) & 0xff | h0 << 8, l0 | ((h1 + 1) & 0xff) << 8]
            if h1 > h0 and (l0, l1) != (0, 0xff) and all(self.ok(reg, v) == pred(v) for v in probe):
                out["range"], out["bytes"] = None, ((l0, l1), (h0, h1))
                return out
        width = sum(b - a + 1 for a, b in iv)
        flips = [b for b in range(16) if self.ok(reg, boot ^ (1 << b))]
        if len(flips) >= 12 and width < 0xff00:          # a packed word of flags? single bits and pairs
            inside = lambda v: any(a <= v <= b for a, b in iv)
            pair_ok = {(i, j): self.ok(reg, boot ^ (1 << i) ^ (1 << j)) for i in flips for j in flips if i < j}
            if any(good != inside(boot ^ (1 << i) ^ (1 << j)) for (i, j), good in pair_ok.items()):
                out["bits"] = [b for b in range(16) if b not in flips]   # the intervals don't explain it
                out["pairs"] = [ij for ij, good in pair_ok.items() if not good]
        return out


class Writer18k(Writer):
    """The same profile on the 18kPV image (FAAB-1Bxx, `--18kpv`): func-06 frames go to its write
    handler sub_0801c704 from tools/trace18k.py's booted state (model code 6 = 12.0 kW, then the
    firmware's own settings sanitizer), with the factory defaults loaded (an HR 11 = 2 write;
    `--no-defaults` keeps the blank store). A refused write sets the exception flag 0x20009a7d; the
    read-back is the HR bank serializer sub_0803ab14 run after the write."""

    def __init__(self):
        import trace18k as T
        T.IMG = os.environ.get("LXP_18KPV_IMAGE") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                   "..", "reference", "FAAB-1Bxx_20240528_App.bin")
        self.T, self.t = T, T.Tracer(defaults="--no-defaults" not in sys.argv)
        self.sim = self.t.sim
        self.snap = self.t.snap

    def read(self, reg):
        T, s = self.T, self.sim
        s.call(T.SERIALIZER["hr"], (0, T.BANK, 0))
        b = s.rbytes(T.BANK + 2 * reg, 2)
        return b[0] | b[1] << 8

    def write(self, reg, val, stores=False):
        T, s = self.T, self.sim
        s.restore(self.snap)
        fr = 0x20000200
        s.wbytes(fr, bytes([1, 6]) + b"0123456789" + struct.pack("<HH", reg, val) + b"\0\0")
        W = {}
        def on_w(uc, acc, addr, size, value, ud):
            W[addr] = (size, value & ((1 << (8 * size)) - 1))
        h = s.uc.hook_add(UC_HOOK_MEM_WRITE, on_w)
        try:
            s.call(T.MB_WRITE, (fr, 0))
            err = None
        except Exception as e:                       # noqa: BLE001 - a crash is a result too
            err = str(e)[:80]
        finally:
            s.uc.hook_del(h)
        exc = 3 if W.get(T.EXC_FLAG, (1, 0))[1] == 1 else None
        out = {"value": val, "exception": exc, "error": err,
               "readback": None if exc is not None or err else self.read(reg)}
        if stores:
            out["stores"] = {a: v for a, v in W.items() if T.SETTINGS[0] <= a < T.SETTINGS[1]}
        return out


class WriterXR(Writer):
    """The same profile on the XR 60 image (FCAA-07xx, `--xr60`; docs/58). Frames go to the dongle
    dispatcher sub_080555f4(req, len, 0) with the broadcast address 0 and a real CRC; the reply is
    built at 0x2000b1e0. The factory defaults are loaded first (an HR 11 = 2 write; `--no-defaults`
    keeps the blank store). The read-back is the HR
    bank serializer sub_0800f760."""
    DISPATCH, REPLY, REQ = 0x080555f4, 0x2000b1e0, 0x2000f000
    HR_SER, IR_SER, BANK = 0x0800f760, 0x0800d004, 0x200094d8

    def __init__(self):
        from arm_sim import ArmSim
        img = os.environ.get("LXP_XR60_IMAGE") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                               "..", "reference", "FCAA-07xx_M3_App_20260713.bin")
        self.sim = ArmSim(img)
        try:
            self.sim.run_reset(max_insn=3_000_000)
        except Exception:                            # noqa: BLE001 - the reset run ends by its own limit
            pass
        self.snap = self.sim.snapshot()
        for reg, val in [] if "--no-defaults" in sys.argv else [(11, 2)]:
            r = self.write(reg, val)
            if r["exception"] is not None or r["error"]:
                raise RuntimeError("factory defaults were refused: %s" % r)
            self.snap = self.sim.snapshot()

    @staticmethod
    def crc(d):
        c = 0xffff
        for b in d:
            c ^= b
            for _ in range(8):
                c = c >> 1 ^ 0xa001 if c & 1 else c >> 1
        return c

    def bank(self, space="hr"):
        self.sim.call(self.HR_SER if space == "hr" else self.IR_SER, (0, self.BANK, 0))
        return struct.unpack("<500H", self.sim.rbytes(self.BANK, 1000))

    def read(self, reg):
        return self.bank()[reg]

    def write(self, reg, val, stores=False):
        s = self.sim
        s.restore(self.snap)
        fr = b"\0\x06" + b"\0" * 10 + struct.pack("<HH", reg, val)
        fr += struct.pack("<H", self.crc(fr))
        s.uc.mem_write(self.REQ, fr + b"\0" * 8)
        s.uc.mem_write(self.REPLY, b"\xee" * 0x20)
        W = {}
        def on_w(uc, acc, addr, size, value, ud):
            if 0x20000000 <= addr < 0x2000e800:
                W[addr] = (size, value & ((1 << (8 * size)) - 1))
        h = s.uc.hook_add(UC_HOOK_MEM_WRITE, on_w) if stores else None
        try:
            s.call(self.DISPATCH, (self.REQ, len(fr), 0))
            err = None
        except Exception as e:                       # noqa: BLE001 - a crash is a result too
            err = str(e)[:80]
        finally:
            if h is not None:
                s.uc.hook_del(h)
        r = s.rbytes(self.REPLY, 0x12)
        exc = r[14] if r[1] == 0x86 else None
        if err is None and r[1] not in (6, 0x86):
            err = "no reply"
        out = {"value": val, "exception": exc, "error": err,
               "readback": None if exc is not None or err else self.read(reg)}
        if stores:
            out["stores"] = W
        return out


def ranges(vals):
    iv = []
    for v in vals:
        if iv and v == iv[-1][1] + 1:
            iv[-1] = (iv[-1][0], v)
        else:
            iv.append((v, v))
    return iv


def fmt_ranges(iv):
    """Accepted intervals as text: merged, signed where they wrap, bit 15 noted where it's ignored."""
    m = []
    for a, b in sorted(iv):
        if m and a <= m[-1][1] + 1:
            m[-1] = (m[-1][0], max(b, m[-1][1]))
        else:
            m.append((a, b))
    if m == [(0, 0xffff)]:
        return "any word"
    lo = [(a, b) for a, b in m if b < 0x8000]
    hi = [(a, b) for a, b in m if a >= 0x8000]
    if lo and hi and [(a + 0x8000, b + 0x8000) for a, b in lo] == hi:
        return fmt_ranges(lo) + " (bit 15 is not checked: 0x8000 + those is accepted too)"
    if len(m) == 2 and m[0][0] == 0 and m[1][1] == 0xffff and m[1][0] >= 0x8000:
        return "%d..%d signed" % (m[1][0] - 0x10000, m[0][1])
    if len(m) == 1 and m[0][1] == 0xffff:
        return "%d..65535" % m[0][0]
    txt = ["%d..%d" % (a, b) if a != b else str(a) for a, b in m]
    return ", ".join(txt) if len(txt) <= 8 else "%s, … (%d intervals up to %d)" % (", ".join(txt[:6]), len(txt), m[-1][1])


def summary(p):
    acc = [x for x in p["ladder"] if x["exception"] is None and x["error"] is None]
    if p["values"]:
        s = "only " + ",".join(map(str, p["values"]))
    elif not acc:
        s = "refused (0-255 and the ladder)"
    elif p.get("bits") is not None:
        s = "packed flags: from the boot value 0x%04x, %s" % (p["boot"],
             "every single-bit change is accepted" if not p["bits"] else
             "a change of bit %s alone is refused, every other bit is accepted" % ", ".join(map(str, p["bits"])))
        if p["pairs"]:
            s += "; refused together: " + ", ".join("bits %d+%d" % ij for ij in p["pairs"])
    elif p["range"]:
        s = fmt_ranges(p["range"])
    elif p["bytes"]:
        (l0, l1), (h0, h1) = p["bytes"]
        s = "low byte %d..%d, high byte %d..%d, checked apart" % (l0, l1, h0, h1)
    else:
        s = "accepts " + ",".join(str(x["value"]) for x in acc)
    codes = sorted({x["exception"] for x in p["ladder"] if x["exception"] is not None})
    if codes:
        s += " (else exception %s)" % "/".join(map(str, codes))
    if any(x["error"] for x in p["ladder"]):
        s += " (some writes stop the emulation)"
    stored = [x["readback"] for x in acc if x["readback"] is not None]
    if len(acc) > 1 and stored and all(v == p["boot"] for v in stored):
        s += "; nothing is stored: every accepted write reads back %d" % p["boot"]
    elif p["transform"]:
        s += "; reads back " + ", ".join("%d→%d" % t for t in p["transform"][:4])
    return s


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
    lo = int(args[0]) if args else 0
    hi = int(args[1]) if len(args) > 1 else lo + 1
    after = [tuple(int(x, 0) for x in kv.split("=")) for kv in filter(None, opts.get("after", "").split(","))]
    if "value" in opts:
        w = _writer(after)
        r = w.write(lo, int(opts["value"], 0), stores=True)
        print("HR %d = %s: exception %s, error %s, reads back %s" % (lo, opts["value"], r["exception"], r["error"], r["readback"]))
        for a, (sz, v) in sorted(r["stores"].items()):
            print("  store 0x%08x (%d) = 0x%x" % (a, sz, v))
        return
    if "field" in opts:                              # one bit field, the rest of the word at its boot value
        w = _writer(after)
        f0, n = (int(x) for x in opts["field"].split(":"))
        w.sim.restore(w.snap)
        boot, m = w.read(lo), ((1 << n) - 1) << f0
        ok = [v for v in range(1 << n) if w.ok(lo, (boot & ~m) | (v << f0))]
        print("HR %d bits %d-%d (boot word 0x%04x): accepted %s" % (lo, f0, f0 + n - 1, boot, fmt_ranges(ranges(ok))))
        return
    csv = "csv" in opts
    print("reg,boot,writes" if csv else "| reg | boot | writes |\n|---|---|---|")
    jobs = int(opts.get("jobs", "1"))
    from multiprocessing import Pool
    with Pool(jobs, initializer=_init, initargs=(after,)) as pool:
        for reg, boot, s in pool.imap(_profile_one, range(lo, hi)):
            print('HR %d,%d,"%s"' % (reg, boot, s) if csv else "| HR %d | %d | %s |" % (reg, boot, s), flush=True)


def _writer(after):
    w = Writer18k() if "--18kpv" in sys.argv else WriterXR() if "--xr60" in sys.argv else Writer()
    for r, v in after:
        res = w.write(r, v)
        if res["exception"] is not None or res["error"]:
            raise ValueError("--after HR %d = %d was refused (%s)" % (r, v, res["exception"] or res["error"]))
        w.snap = w.sim.snapshot()                    # later writes start from this state
    return w


_W = None


def _init(after):
    global _W
    _W = _writer(after)


def _profile_one(reg):
    p = _W.profile(reg)
    return reg, p["boot"], summary(p)


if __name__ == "__main__":
    main()
