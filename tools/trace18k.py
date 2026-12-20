#!/usr/bin/env python3
"""
18kPV register trace, all three hops in one run (read-only RE tool).

For each dongle register in a range on the 18kPV image (FAAB-1Bxx_20240528_App)
this runs the steps docs/49 §3 describes by hand and prints one draft row:

  hop 1  register -> RAM    the IR/HR bank serializer (as tools/reg_ram_trace.py)
  hop 2  RAM -> VP          every DWIN shadow filler (as tools/dwin_vp_trace.py);
                            a VP is a candidate when it reads the same RAM
  proof  same-RAM check     seed that RAM with distinct bytes, re-run serializer +
                            filler, and compare the register's bytes with the VP's
  follow (fallback)         when no VP passes the proof (or with --follow): seed each
                            read alone with a few values and list VPs that move with
                            the register, with the reg→VP pairs and a transform guess
                            (flags, digit splits, offsets, split words, gated or
                            filler-computed copies). A "follows" VP is a lead to
                            confirm, not a proof by itself.
  hop 3  VP -> LCD field    the DWIN display config (14_*.bin: page, xy, format,
                            unit) and touch config (13_*.bin: entry, digits)
  writes (HR, --writes)     emulated func-06 writes of a value ladder: accepted or
                            exception, the RAM stored, the highest accepted value
  labels (--crops DIR)      crops the page background next to each field into one
                            contact sheet per run, so the labels can be read at a
                            glance (the labels are baked into the page images)

The label read (hop 3's last step) and the rating stay a human call; see
docs/wiring/ARM-UART5-dongle/provenance.md.

Usage:
  python3 tools/trace18k.py ir 7 10
  python3 tools/trace18k.py hr 64 90 --writes --crops /tmp/x
  python3 tools/trace18k.py hr 64 90 --json
Inputs: reference/FAAB-1Bxx_20240528_App.bin, and the LCD files of the private
store (LXP_LCD_DIR, default ../lxp-factory/18kpv/LCD_HMI, V18 18KPV build).
Crops are derived from the proprietary page images: write them to a scratch
directory, never into this repo.

Model: the cold emulator never reaches the firmware's settings sanitizer, so the
rated-power limits (HR 66/74/82 caps) would read 0. The tracer sets the model code
(top 3 bits of HR 0 / settings byte 0x200088ec; --model N, default 6 = 12.0 kW,
the only code matching the 18kPV's 12000 W rated output) and then runs the
firmware's own sanitizer sub_08017d54, which derives rated power and caps from it
and clamps the other settings as at boot. --no-model skips both.
"""
import argparse, glob, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from arm_sim import ArmSim
import dgus

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/FAAB-1Bxx_20240528_App.bin")
LCD = os.environ.get("LXP_LCD_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                 "../../lxp-factory/18kpv/LCD_HMI"))
LCD_BUILD = "LCD1_SC1_V18_18KPV"
IMG_BUILD = "LCD1_SC1_V10_18KPV"

SERIALIZER = {"ir": 0x0803c170, "hr": 0x0803ab14}
BANK = 0x20005d58
MB_WRITE = 0x0801c704           # func 06/0x10 handler
EXC_FLAG = 0x20009a7d           # 1 -> exception reply
DIRTY = 0x20009a1c              # config-dirty flag (bit 0)
SETTINGS = (0x200088ec, 0x20008b00)
# filler -> shadow blocks (vp0, shadow base, bytes); docs/49 §1
FILLERS = {
    0x08033d4c: [(0x5000, 0x20007028, 0xE0), (0x5070, 0x20007108, 0x46), (0x50A6, 0x20007174, 0x0E)],
    0x08035600: [(0x5100, 0x200079ec, 0xF6)],
    0x08037400: [(0x5100, 0x200079ec, 0xF6)],
    0x08036618: [(0x5300, 0x20008e50, 0xCA)],
    0x08036688: [(0x5365, 0x20008f1c, 0xCA)],
}
SANITIZE = 0x08017d54           # settings sanitizer: derives rated power / caps from the model code
RATED = (0x200098bc, 0x20009b42, 0x20009b43)   # u32 rated (W x10), rated 0.1 kW, AC-charge cap 0.1 kW
MODEL_CODE = 6                  # 18kPV: 12.0 kW
LADDER = [0, 1, 10, 50, 100, 101, 120, 121, 255, 256, 1000, 0x0017, 0x0018, 0x3b17, 0x3c00, 0x7fff, 0xffff]
RAM_LO, RAM_HI = 0x20000000, 0x2000f000


class Tracer:
    def __init__(self, model=MODEL_CODE, defaults=False):
        self.sim = ArmSim(IMG)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except Exception:
            pass
        self.model, self.rated, self.defaults = model, None, defaults
        if defaults:                    # factory defaults, as a dongle write of HR 11 = bit 1 (AlltoDefault)
            self._mb_write(11, 2)
        self.base = 0                   # IR 5000-5126 (per-pack bank): the serializer runs with start 5000
        if model is not None:
            b = self.sim.rbytes(SETTINGS[0], 1)[0]
            self.sim.uc.mem_write(SETTINGS[0], bytes([(b & 0x1f) | (model << 5)]))
            self.sim.call(SANITIZE, ())
            self.rated = (int.from_bytes(self.sim.rbytes(RATED[0], 4), "little"),
                          self.sim.rbytes(RATED[1], 1)[0], self.sim.rbytes(RATED[2], 1)[0])
        self.snap = self.sim.snapshot()

    def _mb_write(self, reg, val):
        fr = 0x20000200
        self.sim.wbytes(fr, bytes([1, 6]) + b"0123456789" + bytes([reg & 0xff, reg >> 8, val & 0xff, val >> 8]) + b"\0\0")
        self.sim.call(MB_WRITE, (fr, 0))

    # -- generic run with read attribution -------------------------------------------
    def _run(self, fn, args, sink_of, seed=()):
        """Run fn; attribute RAM reads to the next write into a sink. sink_of(addr) -> key or None."""
        s = self.sim
        s.restore(self.snap)
        for a, sz, v in seed:
            s.uc.mem_write(a, (v & ((1 << (8 * sz)) - 1)).to_bytes(sz, "little"))
        pend, src = [], {}
        def on_read(uc, acc, addr, size, value, ud):
            if RAM_LO <= addr < RAM_HI and sink_of(addr) is None:
                pend.append((addr, size))
        def on_write(uc, acc, addr, size, value, ud):
            for k in range(size):
                key = sink_of(addr + k)
                if key is not None:
                    src.setdefault(key, []).extend(pend)
            if sink_of(addr) is not None:
                pend.clear()
        h1 = s.uc.hook_add(UC_HOOK_MEM_READ, on_read)
        h2 = s.uc.hook_add(UC_HOOK_MEM_WRITE, on_write)
        try:
            s.call(fn, args)
        finally:
            s.uc.hook_del(h1); s.uc.hook_del(h2)
        return {k: _uniq(v) for k, v in src.items()}

    # -- hop 1 -----------------------------------------------------------------------
    def bank(self, space, seed=()):
        sink = lambda a: (a - BANK) // 2 if BANK <= a < BANK + 0x200 else None
        src = self._run(SERIALIZER[space], (self.base if space == "ir" else 0, BANK, 0), sink, seed)
        b = self.sim.rbytes(BANK, 0x200)
        return src, [b[2 * i] | b[2 * i + 1] << 8 for i in range(0x100)]

    # -- hop 2 -----------------------------------------------------------------------
    def filler(self, fn, seed=()):
        blocks = FILLERS[fn]
        def sink(a):                       # key = (vp, 'hi'|'lo')
            for vp0, base, n in blocks:
                if base <= a < base + n:
                    return (vp0 + (a - base) // 2, "hi" if (a - base) % 2 == 0 else "lo")
            return None
        src = self._run(fn, (), sink, seed)
        vals = {}
        for vp0, base, n in blocks:
            b = self.sim.rbytes(base, n)
            for k in range(n // 2):
                vals[vp0 + k] = (b[2 * k], b[2 * k + 1])       # (hi, lo)
        return src, vals

    def vp_index(self):
        """RAM byte -> [(filler, vp, half)] over every filler."""
        idx = {}
        for fn in FILLERS:
            try:
                src, _ = self.filler(fn)
            except Exception:
                continue
            for (vp, half), reads in src.items():
                for a, sz in reads:
                    for k in range(sz):
                        idx.setdefault(a + k, []).append((fn, vp, half))
        return idx

    # -- proof: same RAM ---------------------------------------------------------------
    def same_ram(self, space, reg, reads, fn, vp):
        """Seed the register's RAM with distinct bytes; map register bytes onto VP bytes."""
        seed, k = [], 0
        for a, sz in reads:
            v = 0
            for j in range(sz):
                v |= (0x31 + 0x11 * ((k + j) % 12)) << (8 * j)
            seed.append((a, sz, v)); k += sz
        _, regs0 = self.bank(space)
        _, vals0 = self.filler(fn)
        _, regs = self.bank(space, seed)
        r, r0 = regs[reg], regs0[reg]
        _, vals = self.filler(fn, seed)
        hi, lo = vals[vp]
        # only bytes the seed changed count, so a neighbour that happens to be 0 can't fake a match
        rb = {n: b for n, b, b0 in (("lo", r & 0xff, r0 & 0xff), ("hi", r >> 8, r0 >> 8)) if b != b0}
        vb = {n: b for n, b, b0 in (("hi", hi, vals0[vp][0]), ("lo", lo, vals0[vp][1])) if b != b0}
        m = {}
        for vn, b in vb.items():
            for rn, c in rb.items():
                if b == c:
                    m[vn] = rn
        if len(rb) == 2 and m == {"hi": "hi", "lo": "lo"}:
            half, how = "word", "= reg"
        elif len(rb) == 2 and m == {"hi": "lo", "lo": "hi"}:
            half, how = "word", "= reg byte-swapped"
        elif len(m) == 1 and len(rb) == 1:
            (vn, rn), = m.items()
            half, how = vn, f"= reg.{rn}" if rn == "lo" and r >> 8 == 0 else f"= reg.{rn} byte"
        else:
            half, how = None, None
        if half is None and len(rb) == 2 and len(vb) == 2 and (hi << 8 | lo) == r:
            half, how = "word", "= reg"
        w = hi << 8 | lo
        if half is None and vb and r != r0 and w and r:      # scaled copy (e.g. 0.1 °C on the LCD, 1 °C served)
            for k in (10, 100):
                if abs(w - r * k) < k:
                    half, how = "word", f"= reg × {k}"
                elif abs(r - w * k) < k:
                    half, how = "word", f"= reg ÷ {k}"
        return r, w, half, how

    # -- fallback: VPs that follow the register through a transform ----------------
    FOLLOW_VALS = {1: (7, 50, 60, 200), 2: (123, 2376, 4999, 0x3a5c), 4: (123, 2376, 4999, 0x3a5c)}

    def follow(self, space, reg, reads, skip=()):
        """VPs that change with the register although no byte equals it.

        same_ram() only proves byte copies. A VP can also carry the register
        through a transform: a flag (VP 5113 = byte == 60), a digit split (÷10 /
        %10 into two bytes), an offset (year + 2000), one register spread over
        two VPs, or a value the filler computes from a gated copy. Also, seeding
        every read at once can set a gate byte the register also reads (home grid
        V/Hz VPs, blanked when 0x20009b25 != 0). So this seeds **one read at a
        time** with a few values, leaving the others at their boot value, re-runs
        the serializer and every filler, and keeps each VP whose value moves when
        the register does. Returns [(fn, vp, read, [(ram, reg, vp_word), ...]), ...]."""
        out = []
        for ad, sz in reads:
            samples = []
            for v in self.FOLLOW_VALS.get(sz, self.FOLLOW_VALS[2]):
                seed = [(ad, sz, v)]
                r = self.bank(space, seed)[1][reg]
                vals = {}
                for fn in FILLERS:
                    try:
                        _, vv = self.filler(fn, seed)
                    except Exception:
                        continue
                    for vp, (hi, lo) in vv.items():
                        vals[(fn, vp)] = hi << 8 | lo
                samples.append((v, r, vals))
            if len({r for _, r, _ in samples}) < 2:
                continue                                   # this read doesn't feed the register
            for key in samples[0][2]:
                if key[1] in skip:
                    continue
                ws = [vals.get(key) for _, _, vals in samples]
                if None in ws or len(set(ws)) < 2:
                    continue
                if any(o[1] == key[1] for o in out):
                    continue                               # shared shadow (two fillers): report once
                out.append((key[0], key[1], (ad, sz), [(v, r, vals[key]) for v, r, vals in samples]))
        return out

    @staticmethod
    def guess(pairs):
        """Name the simplest transform that fits every (ram, reg, vp) sample, else None.
        Tried against the register first, then against the seeded RAM value."""
        def first(cands, idx):
            for name, f in cands:
                try:
                    if all(f(p[idx]) == p[2] for p in pairs):
                        return name
                except ZeroDivisionError:
                    pass
            return None
        reg = [("= reg.lo", lambda r: r & 0xff), ("= reg.hi", lambda r: r >> 8),
               ("= reg.lo in hi byte", lambda r: (r & 0xff) << 8), ("= reg.hi in hi byte", lambda r: r & 0xff00)]
        for k in (10, 100):
            reg += [(f"= reg ÷ {k}", lambda r, k=k: r // k), (f"= reg × {k}", lambda r, k=k: r * k),
                    (f"= reg ÷ {k} in hi, % {k} in lo", lambda r, k=k: ((r // k) & 0xff) << 8 | (r % k))]
        g = first(reg, 1)
        if g:
            return g
        m = pairs[0][2] - pairs[0][0]
        ram = [("= RAM", lambda v: v), (f"= RAM {'+' if m >= 0 else '-'} {abs(m)}", lambda v: v + m)]
        for k in (10, 100):
            ram += [(f"= RAM ÷ {k}", lambda v, k=k: v // k), (f"= RAM × {k}", lambda v, k=k: v * k)]
        g = first(ram, 0)
        if g:
            return g
        if all(p[2] & 0xff == p[0] for p in pairs):
            return "low byte = RAM (high byte from elsewhere)"
        if all(p[2] >> 8 == p[0] for p in pairs):
            return "high byte = RAM (low byte from elsewhere)"
        hits = [p[0] for p in pairs if p[2]]
        if len({p[2] for p in pairs}) == 2 and len(hits) == 1:
            return f"flag: nonzero only when RAM = {hits[0]}"
        return None

    # -- writes ----------------------------------------------------------------------
    def write(self, reg, val):
        s = self.sim
        s.restore(self.snap)
        fr = 0x20000200
        s.wbytes(fr, bytes([1, 6]) + b"0123456789" + bytes([reg & 0xff, reg >> 8, val & 0xff, val >> 8]) + b"\0\0")
        W = {}
        def on_w(uc, acc, addr, size, value, ud):
            if SETTINGS[0] <= addr < SETTINGS[1] or addr in (EXC_FLAG, DIRTY) or 0x20000070 <= addr < 0x20000080:
                W[addr] = value
        h = s.uc.hook_add(UC_HOOK_MEM_WRITE, on_w)
        try:
            s.call(MB_WRITE, (fr, 0))
        finally:
            s.uc.hook_del(h)
        exc = W.pop(EXC_FLAG, 0) == 1
        dirty = W.pop(DIRTY, None)
        rb = None
        if not exc:                             # serialize the bank as the write left it (bank() would
            s.call(SERIALIZER["hr"], (0, BANK, 0))   # restore the snapshot first and read the old value)
            b = s.rbytes(BANK + 2 * reg, 2)
            rb = b[0] | b[1] << 8
        return {"value": val, "exception": exc, "dirty": dirty is not None,
                "stores": {f"0x{a:08x}": v for a, v in sorted(W.items())},
                "readback": rb}

    def _edge(self, reg, good, bad, make=lambda v: v):
        """Boundary between an accepted value and a refused one (binary search)."""
        while abs(bad - good) > 1:
            mid = (good + bad) // 2
            if self.write(reg, make(mid))["exception"]:
                bad = mid
            else:
                good = mid
        return good

    def write_profile(self, reg):
        boot = self.bank("hr")[1][reg]          # the current value is usually valid: an anchor for the edge search
        res = [self.write(reg, v) for v in LADDER + ([boot] if boot not in LADDER else [])]
        ok = sorted(r["value"] for r in res if not r["exception"])
        out = {"ladder": res, "range": None, "bytes": None, "values": None}
        if not ok:                              # small enums the ladder steps over (e.g. HR 205 = 3/4)
            vals = [v for v in range(256) if not self.write(reg, v)["exception"]]
            out["values"] = vals or None
            return out
        a, b = ok[0], ok[-1]
        if all(r["exception"] == (not a <= r["value"] <= b) for r in res):   # one contiguous range
            lo = a if a == 0 else self._edge(reg, a, 0) if self.write(reg, 0)["exception"] else 0
            hi = b if b == 0xffff else self._edge(reg, b, 0xffff) if self.write(reg, 0xffff)["exception"] else 0xffff
            out["range"] = (lo, hi)
        elif not self.write(reg, 0)["exception"]:                           # per-byte limits (hour/minute)
            lob = self._edge(reg, 0, 0x100) if self.write(reg, 0xff)["exception"] else 0xff
            hib = self._edge(reg, 0, 0x100, lambda v: v << 8) if self.write(reg, 0xff00)["exception"] else 0xff
            out["bytes"] = (lob, hib)
        return out


def _uniq(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


# -- hop 3 ---------------------------------------------------------------------------------
def lcd_files():
    def one(pat):
        g = sorted(glob.glob(os.path.join(LCD, pat)))
        return g[0] if g else None
    return (one(f"14_{LCD_BUILD}_*.bin"), one(f"13_{LCD_BUILD}_*.bin"), one(f"32_{IMG_BUILD}_*.icl*"))


def lcd_index():
    f14, f13, _ = lcd_files()
    disp, touch = {}, {}
    if f14:
        for v in dgus.parse_vars(open(f14, "rb").read()):
            words = 1                              # a multi-word variable also covers the VPs after its own
            if v["type"] == "data" and v["dtype"] in ("s32", "u32"):
                words = 2
            elif v["type"] == "data" and v["dtype"] == "s64":
                words = 4
            elif v["type"] in ("hex", "text"):
                words = max(1, (v["nbytes"] + 1) // 2)
            for k in range(words):
                w = dict(v, word=k, words=words) if words > 1 else v
                disp.setdefault(v["vp"] + k, []).append(w)
    if f13:
        for t in dgus.parse_touch(open(f13, "rb").read()):
            if "vp" in t:
                touch.setdefault(t["vp"], []).append(t)
    return disp, touch


def lcd_desc(vp, half, disp, touch):
    out = []
    for v in disp.get(vp, []):
        if v["type"] == "data":
            if half == "hi" and v["dtype"] == "u8lo" or half == "lo" and v["dtype"] == "u8hi":
                continue
            part = f" (word {v['word']} of {v['words']}, from VP {v['vp']:04X})" if v.get("words", 1) > 1 else ""
            out.append({"page": v["page"], "kind": "show", "xy": (v["x"], v["y"]),
                        "fmt": f"{v['dtype']} {v['int_digits']}.{v['dec_digits']} {v['unit']}".strip() + part})
        else:
            f = {"biticon": lambda: f"bit 0x{v['mask']:04x}",
                 "icon": lambda: f"value {v['vrange'][0]}..{v['vrange'][1]} -> icon {v['icons'][0]}..{v['icons'][1]}",
                 "hex": lambda: f"{v['nbytes']} bytes sep {v['sep']!r}",
                 "text": lambda: f"{v['nbytes']} chars"}.get(v["type"], lambda: "")()
            if v.get("words", 1) > 1 and v["type"] != "data":
                f += f" (word {v['word']} of {v['words']}, from VP {v['vp']:04X})"
            out.append({"page": v["page"], "kind": v["type"], "xy": (v["x"], v["y"]), "fmt": f})
    for t in touch.get(vp, []):
        if t["kind"] == "entry" and t["sel"] in ("hi", "lo") and half in ("hi", "lo") and t["sel"] != half:
            continue
        f = f"{t['sel']} {t['int_digits']}.{t['dec_digits']}" if t["kind"] == "entry" else \
            (f"mode {t['mode']:#04x}" if t["kind"] == "key" else "")
        out.append({"page": t["page"], "kind": "edit:" + t["kind"], "xy": t["rect"][:2], "fmt": f})
    return out


class Crops:
    W, H = 640, 56

    def __init__(self, outdir):
        from PIL import Image
        self.Image = Image
        self.outdir = outdir
        os.makedirs(outdir, exist_ok=True)
        _, _, icl = lcd_files()
        self.data = open(icl, "rb").read() if icl else None
        self.offs = dgus.icl_offsets(self.data) if self.data else []
        self.pages, self.tiles = {}, []

    def page(self, n):
        if n not in self.pages:
            self.pages[n] = dgus.icl_image(self.data, self.offs, n) if self.data else None
        return self.pages[n]

    def add(self, caption, page, xy, right=False):
        img = self.page(page)
        if img is None:
            return
        x, y = xy
        if right:
            box = (max(0, x - 30), max(0, y - 8), min(img.width, x + 250), min(img.height, y + 36))
        else:
            box = (max(0, x - 440), max(0, y - 14), min(img.width, x + 200), min(img.height, y + 42))
        from PIL import ImageDraw
        t = img.crop(box)
        ImageDraw.Draw(t).rectangle((x - box[0] - 2, y - box[1] - 2, x - box[0] + 40, y - box[1] + 22),
                                    outline="red", width=2)   # where the field sits (e.g. which half of "a/b")
        self.tiles.append((caption, t))

    def save(self, name):
        from PIL import ImageDraw
        if not self.tiles:
            return None
        sheet = self.Image.new("RGB", (self.W + 260, self.H * len(self.tiles)), "white")
        d = ImageDraw.Draw(sheet)
        for i, (cap, t) in enumerate(self.tiles):
            sheet.paste(t, (260, i * self.H))
            d.text((4, i * self.H + 20), cap, fill="black")
        p = os.path.join(self.outdir, name)
        sheet.save(p)
        return p


def main():
    ap = argparse.ArgumentParser(description="18kPV three-hop register trace")
    ap.add_argument("space", choices=["ir", "hr"])
    ap.add_argument("lo", type=lambda s: int(s, 0))
    ap.add_argument("hi", type=lambda s: int(s, 0), nargs="?")
    ap.add_argument("--writes", action="store_true", help="probe func-06 writes (HR only)")
    ap.add_argument("--model", type=int, default=MODEL_CODE, help="model code 0-7 (default 6 = 12.0 kW)")
    ap.add_argument("--defaults", action="store_true",
                    help="load the factory defaults (HR 11 bit 1) before tracing, so cross-checked limits see real neighbours")
    ap.add_argument("--no-model", action="store_true", help="skip model code + sanitizer (cold limits)")
    ap.add_argument("--crops", metavar="DIR", help="write a label contact sheet (scratch dir only)")
    ap.add_argument("--follow", action="store_true",
                    help="also look for transformed VPs on rows that already have a same-RAM VP "
                         "(by default only rows with none are probed)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    hi = a.hi if a.hi is not None else a.lo + 1

    T = Tracer(model=None if a.no_model else a.model, defaults=a.defaults)
    if a.space == "ir" and a.lo >= 5000:
        if not (5000 <= a.lo and hi <= 5127):
            sys.exit("IR per-pack range is 5000-5126")
        T.base = 5000
    elif hi > 500 and a.space == "ir":
        sys.exit("IR 500-4999 and 5127+ are refused by the factory (exception); IR 186-499 always read 0")
    src, boot_regs = T.bank(a.space)
    vidx = T.vp_index()
    disp, touch = lcd_index()
    crops = Crops(a.crops) if a.crops else None
    rows = []
    for reg in range(a.lo, hi):
        idx = reg - T.base
        reads = src.get(idx, [])
        cands = []
        for ad, sz in reads:
            for k in range(sz):
                for c in vidx.get(ad + k, []):
                    if c not in cands:
                        cands.append(c)
        vps, done = [], set()
        for fn, vp, _ in cands:
            if (fn, vp) in done or any(v["vp"] == vp for v in vps):
                continue
            done.add((fn, vp))
            r, w, half, how = T.same_ram(a.space, idx, reads, fn, vp)
            if half is None:
                continue                           # read for gating only, value not carried
            lcd = lcd_desc(vp, half, disp, touch)
            vps.append({"vp": vp, "half": half, "filler": f"0x{fn:08x}", "probe_reg": r,
                        "probe_vp": w, "match": how, "lcd": lcd})
            if crops:                              # one tile per page: the leftmost field on it
                first = {}
                for l in lcd:
                    if l["kind"] == "biticon":         # one tile per bit; its label is to the right
                        crops.add(f"{a.space.upper()}{reg} VP{vp:04X} p{l['page']} {l['fmt']}",
                                  l["page"], l["xy"], right=True)
                    elif l["page"] not in first or l["xy"][0] < first[l["page"]]["xy"][0]:
                        first[l["page"]] = l
                for pg, l in sorted(first.items()):
                    crops.add(f"{a.space.upper()}{reg} VP{vp:04X} p{pg}", pg, l["xy"])
        follows = []
        if reads and (a.follow or not vps):
            for fn, vp, rd, pairs in T.follow(a.space, idx, reads, skip={v["vp"] for v in vps}):
                follows.append({"vp": vp, "filler": f"0x{fn:08x}", "read": f"0x{rd[0]:08x}/{rd[1]}",
                                "pairs": pairs, "guess": T.guess(pairs),
                                "lcd": lcd_desc(vp, "word", disp, touch)})
        row = {"reg": reg, "space": a.space, "boot": boot_regs[idx] if idx < len(boot_regs) else 0,
               "ram": [f"0x{ad:08x}/{sz}" for ad, sz in reads], "vps": vps, "follows": follows}
        if a.writes and a.space == "hr":
            row["writes"] = T.write_profile(reg)
        rows.append(row)

    if a.json:
        print(json.dumps({"image": os.path.basename(IMG), "model": T.model, "rated": T.rated, "defaults": T.defaults, "rows": rows}, indent=1))
    else:
        print(f"# {a.space.upper()} {a.lo}-{hi - 1}  image={os.path.basename(IMG)}"
              f"  model={T.model} rated={'%.1f kW' % (T.rated[1] / 10) if T.rated else 'not derived'}{' settings=factory defaults' if T.defaults else ''}")
        hdr = "| reg | boot | RAM (hop 1) | VP (hop 2, same-RAM proof) | LCD (hop 3) |"
        if a.writes:
            hdr += " writes |"
        print(hdr); print("|" + "---|" * (hdr.count("|") - 1))
        for r in rows:
            ram = " ".join(r["ram"]) or "— (constant)"
            vp = "<br>".join(f"{v['vp']:04X}" + ("" if v["half"] == "word" else "." + v["half"]) +
                             f" {v['match']}" for v in r["vps"]) or "—"
            lcd = "<br>".join(f"p{l['page']} {l['kind']} {l['fmt']} @{l['xy'][0]},{l['xy'][1]}"
                              for v in r["vps"] for l in v["lcd"]) or "—"
            fol = []
            for f in r["follows"]:
                pr = ", ".join(f"{v}/{x}→{y}" for v, x, y in f["pairs"])
                fol.append(f"{f['vp']:04X} follows {f['read']} ({f['guess'] or 'transform'}; RAM/reg→VP {pr})")
                lcd += "".join(f"<br>p{l['page']} {l['kind']} {l['fmt']} @{l['xy'][0]},{l['xy'][1]} (via {f['vp']:04X})"
                               for l in f["lcd"])
            if fol:
                vp = (vp + "<br>" if vp != "—" else "") + "<br>".join(fol)
                lcd = lcd[len("—<br>"):] if lcd.startswith("—<br>") else lcd
            line = f"| {r['space'].upper()} {r['reg']} | {r['boot']} | {ram} | {vp} | {lcd} |"
            if a.writes and "writes" in r:
                wp = r["writes"]
                acc = [x for x in wp["ladder"] if not x["exception"]]
                if not acc and wp.get("values"):
                    s = "only " + ",".join(str(v) for v in wp["values"])
                elif not acc:
                    s = "refused (0-255 and the ladder)"
                elif wp["range"]:
                    s = "%d..%d" % wp["range"]
                elif wp["bytes"]:
                    s = "lo ≤ %d, hi ≤ %d" % wp["bytes"]
                else:
                    s = "accepts " + ",".join("0x%x" % x["value"] for x in acc)
                if acc and all(not x["stores"] for x in acc):
                    s += " (nothing stored)"
                line += f" {s} |"
            print(line)
    if crops:
        p = crops.save(f"{a.space}{a.lo}_{hi - 1}.png")
        if p:
            print(f"\nlabel sheet: {p}", file=sys.stderr)


if __name__ == "__main__":
    main()
