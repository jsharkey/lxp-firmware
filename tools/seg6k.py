#!/usr/bin/env python3
"""
seg6k — run the 6000XP's *factory* front panel (a segment LCD) in the emulator and
read what it shows, area by area, so a dongle register can be traced to an LCD field.

    register RAM  ->  factory LCD task (sub_0800f9fc) area drawers  ->  panel shadow
        ->  bit-banged HT1621-class writes on GPIOB  ->  tools/seglcd.py  ->  digits + icons

Everything drawn is the factory image's own code (ccaa-xx12xx_comm_250806, App at
0x08005000) running under tools/arm_sim.py with the RTOS engine and SysTick. The panel
contents are rebuilt from the GPIO pins only (seglcd.Ht1621); this tool then decodes them
with the firmware's own digit-position table (0x08028684: 29 positions x 7 segments, a..g
as (shadow byte, mask)) and its 7-segment font (the character switch in sub_0800fc9a).

Areas are the 6000XP manual v1.7.3 LCD figure's (printed p.37): the 29 digit positions
split into the figure's digit groups, in the order of the position table:

    general 0-7 (8 digits, area 1)   pv 8-10 (area 2)        battery 11-13 (area 3)
    grid 14-16 (area 8)              code 17-18 (area 4)     ups 19-21 (area 5)
    output 22-25 (4 digits, area 6)  load 26-28 (area 7)

The digit counts match the figure (8, 3, 3, 3, 2, 3, 4, 3). Which group is which area is
shown by what the firmware draws there (`trace` output), not assumed.

Two harness inputs replace hardware the emulator lacks, and every result depends on them:

  * **page tick.** Each area cycles through its pages (manual p.37-38: "every 3 seconds")
    when the LCD task's tick counter 0x2000746d moves (sub_0800f9b2 counts it on event
    bits 3/4 of the task's wait word 0x2000734a). Nothing in the harness raises that event,
    so `step()` increments 0x2000746d once per page, then runs the firmware.
  * **seeded RAM.** A register is traced by holding a probe in the RAM that
    tools/reg_ram_trace.py says serves it: the value is rewritten just before every
    firmware read of that RAM (some of it is recomputed, e.g. power words).

Usage:
  python3 tools/seg6k.py show [pages]          # decode the boot screen, page by page
  python3 tools/seg6k.py settings [--jobs=N]
        # enter the settings menu with the keys, walk every reachable setting, seed each
        # candidate holding register (SETTING_CANDIDATES) and report which views follow it
  python3 tools/seg6k.py settings --auto [--lead-acid] [--only=07,08] [--jobs=N]
        # unlock every setting (IR 22 nibble = 2), and per view record which HR RAM the
        # panel reads, seed each byte, and report what the panel then shows
  python3 tools/seg6k.py info [pages]
        # the home screen's area-1 information pages (Up), each with its phases
  python3 tools/seg6k.py icons units
        # call the area/unit drawer (sub_0800582e) for every area, unit and index and
        # print the icon bits it lights, below and from 10000
  python3 tools/seg6k.py icons [--jobs=N]
        # flip each bit of every register-served byte the home screen reads and report
        # the icon bits that turn on or off, per page
  python3 tools/seg6k.py codes [--jobs=N]
        # seed each bit of the fault and warning words and read the 2-digit code field
  python3 tools/seg6k.py capacity [--jobs=N]
        # lead-acid boot: set HR 0 bits 10-14 to each index 0-31, open setting 03 and read
        # its capacity views; index 31 (custom) is repeated with HR 147's RAM seeded
  python3 tools/seg6k.py accouple
        # HR 179 b11 on/off and battery voltages around the start limit, off-grid: the
        # firmware's own controller decides "engaged"; prints IR 77 and the grid area's pages
  python3 tools/seg6k.py trace ir 0 256 [--jobs=N]
        # per register: seed it (three probes), cycle the pages, report every area whose
        # digits follow the seed, with the page, the digits and the transform
Needs reference/ccaa-xx12xx_comm_250806.bin (tools/hex2bin.py from the private .hex) and
`pip install unicorn capstone`. Read-only; touches no hardware.
"""
import os, sys, json, struct, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arm_sim import ArmSim
from seglcd import attach_seglcd
from factory_hmi import FactoryHmi, CAN_BASE, CAN_END, FLASH_SR
from unicorn import UC_HOOK_MEM_READ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.environ.get("LXP_FACTORY_IMAGE") or os.path.join(ROOT, "reference/ccaa-xx12xx_comm_250806.bin")
APP = 0x08005000                 # the App's vector table (a bootloader sits below it)
SHADOW, NBYTES = 0x20006f48, 39  # the firmware's panel shadow (cross-check only)
TICK_CTR = 0x2000746d            # LCD page tick (see module doc)
POS_TAB, NPOS = 0x08028684, 29
LEVEL_BYTE = 0x20005a60          # IR 22 low nibble, unpacked from a received frame (0x080202f6);
                                 # the settings walk skips 26-29, 31, 32 below 2 (0x0800b002)
HR0_RAM = 0x200063b7             # HR 0; bits 8-9 battery type (1 = lead-acid shows 07/08, 0x08008360)
VARIANT_FLAG = 0x200071a8        # bit 16: one-chip board variant (forced set by sub_08010150)

# sub_0800fc9a's character -> segment pattern (a = bit 0 ... g = bit 6), inverted.
# Several characters share a pattern (O/0, S/5, I/l/1, B/8, ...); the decoder gives one.
FONT = {0x3f: "0", 0x06: "1", 0x5b: "2", 0x4f: "3", 0x66: "4", 0x6d: "5", 0x7d: "6", 0x07: "7",
        0x7f: "8", 0x6f: "9", 0x77: "A", 0x7c: "b", 0x39: "C", 0x5e: "d", 0x79: "E", 0x71: "F",
        0x3d: "G", 0x76: "H", 0x38: "L", 0x37: "N", 0x73: "P", 0x57: "R", 0x31: "T", 0x3e: "U",
        0x1c: "u", 0x54: "n", 0x5c: "o", 0x58: "c", 0x5f: "a", 0x74: "h", 0x67: "q", 0x50: "r",
        0x78: "t", 0x62: "v", 0x6e: "y", 0x40: "-"}
AREAS = [("general", 0, 8), ("pv", 8, 11), ("battery", 11, 14), ("grid", 14, 17),
         ("code", 17, 19), ("ups", 19, 22), ("output", 22, 26), ("load", 26, 29)]
# SysTick every TICK instructions (1 ms of device time). The LCD task redraws every
# 500 ms, so a page step must run > 500 ticks: STEP instructions.
TICK = int(os.environ.get("SEG6K_TICK", "1000"))
STEP = 700 * TICK
KEYS = ["PC8", "PC9", "PB7", "PC13", "PA8", "PA11"]


def _image():
    return open(IMG, "rb").read()


def positions(data=None, variant=1):
    """Digit positions as lists of 7 (byte, mask), a..g, as sub_0800fc9a computes them
    (the one-chip variant moves positions >= 17 up one byte; a byte landing on 17 shifts
    its mask left one)."""
    d = data or _image()
    off = POS_TAB - 0x08000000
    out = []
    for p in range(NPOS):
        e = d[off + 14 * p: off + 14 * p + 14]
        segs = []
        for i in range(7):
            b, m = e[i], e[7 + i]
            if variant and p >= 0x11:
                b += 1
                if b == 0x11:
                    m <<= 1
            segs.append((b, m))
        out.append(segs)
    return out


POS = positions()
DIGIT_BITS = {s for p in POS for s in p}


def _dp_bit(q):
    """The decimal point drawn before digit q: the one bit of q's e/f/g nibble that its
    segments leave free (shown by seeding: PV `(3,1)`/`(5,1)`, grid `(32,1)`). Inference
    from the table layout, confirmed per area by seeded values (see `trace`)."""
    b = POS[q][4][0]
    used = POS[q][4][1] | POS[q][5][1] | POS[q][6][1]
    nib = 0x0F if used <= 0x0F else 0xF0
    free = nib & ~used
    return (b, free) if free and free & (free - 1) == 0 else None


DP = {q: _dp_bit(q) for q in range(NPOS)}


def decode(buf):
    """Panel bytes -> ({area: text}, sorted other lit bits as (byte, mask)). An area's text
    has its decimal points (DP) put in; the DP bits are then left out of the icon list."""
    chars = []
    for p in POS:
        v = sum(1 << i for i, (b, m) in enumerate(p) if buf[b] & m)
        chars.append(" " if not v else FONT.get(v, "?"))
    areas, used = {}, set()
    for n, a, b in AREAS:
        t = ""
        for q in range(a, b):
            d = DP.get(q)
            if q > a and n not in ("general", "code", "output") and d and buf[d[0]] & d[1]:
                t += "."; used.add(d)
            t += chars[q]
        areas[n] = t
    icons = sorted((i, 1 << k) for i in range(len(buf)) for k in range(8)
                   if buf[i] >> k & 1 and (i, 1 << k) not in DIGIT_BITS and (i, 1 << k) not in used)
    return areas, icons


class Seg6k:
    def __init__(self, tick=None, verbose=False):
        tick = tick or TICK
        sim = ArmSim.from_image(IMG)
        sim.attach_config_flash(cs_pin="PA4", spi_base=0x40013000)
        sim.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._can_ready, begin=CAN_BASE, end=CAN_END)
        sim.uc.hook_add(UC_HOOK_MEM_READ, FactoryHmi._flash_ready, begin=FLASH_SR, end=FLASH_SR + 3)
        self.lcd = attach_seglcd(sim)
        for k in KEYS:
            sim.set_input(k, 1)
        sim.enable_rtos(interval=tick)
        sim.enable_systick(interval=tick)
        sim.w32(0xE000ED08, APP)             # the bootloader would set VTOR; start the App directly
        self.sim = sim
        self.seed = {}                       # addr -> (size, value), held while running (_pin)
        self._hooks, self._pinned = [], {}
        self.verbose = verbose

    def _pin(self):
        """Hold every seeded value: rewrite it just before any firmware read of it, so
        RAM the firmware recomputes (e.g. power from V x I) still shows the seed."""
        if self._pinned == self.seed:
            return
        for hd in self._hooks:
            self.sim.uc.hook_del(hd)
        self._hooks = []
        for a, (sz, v) in self.seed.items():
            data = (v & ((1 << 8 * sz) - 1)).to_bytes(sz, "little")
            def h(uc, acc, addr, size, value, ud, a=a, data=data):
                uc.mem_write(a, data)
            self._hooks.append(self.sim.uc.hook_add(UC_HOOK_MEM_READ, h, begin=a, end=a + sz - 1))
        self._pinned = dict(self.seed)

    def _run(self, n):
        for a, (sz, v) in self.seed.items():
            self.sim.uc.mem_write(a, (v & ((1 << 8 * sz) - 1)).to_bytes(sz, "little"))
        self._pin()
        try:
            self.sim.run(n)
        except Exception:
            pass

    def boot(self, warm=6_000_000, level=None, battery=None):
        """level: hold the IR 22 low nibble (LEVEL_BYTE) at this value; >= 2 shows settings
        26-29, 31 and 32. battery: 'leadacid' holds HR 0 bits 8-9 at 1, which shows 07/08."""
        try:
            self.sim.run_reset(max_insn=2_000_000, vector_base=APP)
        except Exception:
            pass
        self._run(warm)
        u = self.sim.uc
        if level is not None:
            self.seed[LEVEL_BYTE] = (1, (u.mem_read(LEVEL_BYTE, 1)[0] & 0xF0) | level)
        if battery == "leadacid":
            v = int.from_bytes(u.mem_read(HR0_RAM, 2), "little")
            self.seed[HR0_RAM] = (2, (v & ~0x300) | 0x100)
        if self.seed:
            self._run(200 * TICK)
        return self

    _RTOS = ("_exc_depth", "_thread_on_psp", "_msp", "_systick_due", "_pendsv_set")

    def snapshot(self):
        s = self.sim
        return (s.snapshot(), {a: getattr(s, a) for a in self._RTOS}, list(s._pending_irqs),
                [r[:] for r in self.lcd.ram], dict(self.lcd.cs), self.lcd.wr, self.lcd.data)

    def restore(self, snap):
        st, rt, irqs, ram, cs, wr, data = snap
        self.sim.restore(st)
        for a, v in rt.items():
            setattr(self.sim, a, v)
        self.sim._pending_irqs = list(irqs)
        self.lcd.ram = [r[:] for r in ram]
        self.lcd.cs, self.lcd.wr, self.lcd.data = dict(cs), wr, data
        self.lcd.chip, self.lcd.bits = None, []
        return self

    def panel(self):
        return bytes(self.lcd.byte(0, i) for i in range(NBYTES))

    def frame(self):
        return decode(self.panel())

    def settle(self, chunk=None, n=2):
        chunk = chunk or STEP
        for _ in range(n):
            self._run(chunk)
        return self.frame()

    def step(self):
        """Advance every area one page (see module doc), then let the LCD task redraw."""
        u = self.sim.uc
        u.mem_write(TICK_CTR, bytes([(u.mem_read(TICK_CTR, 1)[0] + 1) & 0xFF]))
        return self.settle(STEP, 1)

    def cycle(self, pages=10):
        out = [self.settle()]
        for _ in range(pages - 1):
            out.append(self.step())
        return out

    def check_shadow(self):
        """The pin-rebuilt panel equals the firmware's own shadow (a model self-check)."""
        return self.panel() == bytes(self.sim.uc.mem_read(SHADOW, NBYTES))


# ---- register tracing ------------------------------------------------------------
# Probes per RAM width: small enough to fit 3-4 digit fields at the usual scales, and
# different in every digit, so a shown value can be told from a neighbour's.
PROBES = {1: (37, 86), 2: (456, 5678, 271), 4: (456, 5678, 87654)}


def _reg_ram(space, lo, hi):
    """RAM reads per register, from tools/reg_ram_trace.py --csv on this image."""
    env = dict(os.environ, LXP_FACTORY_IMAGE=IMG)
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools/reg_ram_trace.py"),
                          space, str(lo), str(hi), "--csv"], env=env, capture_output=True,
                         text=True, check=True).stdout.splitlines()
    rows = {}
    for line in out[1:]:
        f = line.split(",")
        reads = [(int(a, 16), int(s)) for a, s in (x.split("/") for x in f[3].split())] if f[3] else []
        rows[int(f[1])] = reads
    return rows


def _shown(digits):
    s = digits.strip()
    return s if s and "?" not in s else None


SCALES = (1, 0.1, 0.01, 0.001, 0.0001, 0.00001)


def _transform(p, shown):
    """The scale s (probe x s, truncated or rounded to the shown decimals) the text shows."""
    try:
        x = float(shown)
    except ValueError:
        return None
    dec = len(shown.split(".")[1]) if "." in shown else 0
    q = 10 ** dec
    for sc in SCALES:
        v = p * sc
        if int(v * q + 1e-9) == round(x * q) or round(v * q) == round(x * q):
            return sc
    return None


def trace_one(h, base_snap, base_frames, reads, pages):
    """Seed the register's RAM with each probe and report areas whose digits follow it."""
    hits = {}
    width = max(sz for _a, sz in reads)
    probes = PROBES[width]
    for p in probes:
        h.restore(base_snap)
        h.seed = {}
        for a, sz in reads:
            h.seed[a] = (sz, p)
        frames = h.cycle(pages)
        for pg, ((ar, ic), (ar0, ic0)) in enumerate(zip(frames, base_frames)):
            for name, *_ in AREAS:
                if ar[name] != ar0[name]:
                    k = _transform(p, _shown(ar[name]) or "")
                    if k is None and len(reads) > 1:        # split byte fields: try each byte alone
                        k = _transform(p & 0xFF, _shown(ar[name]) or "")
                    hits.setdefault((name, pg), []).append((p, ar[name], k, tuple(sorted(set(ic) ^ set(ic0)))))
        h.seed = {}
    out = []
    for (name, pg), hs in sorted(hits.items()):
        ks = [x[2] for x in hs if x[2] is not None]
        top = max(set(ks), key=ks.count) if ks else None
        follows = ks.count(top) >= 2               # two probes agree (a third may auto-range)
        ks = [top] if follows else ks
        out.append(dict(area=name, page=pg, shown=[x[1] for x in hs], scale=ks[0] if follows else None,
                        follows=follows, icons=sorted({i for x in hs for i in x[3]})))
    return out


def _worker(args):
    space, regs, rows, pages = args
    h = Seg6k().boot()
    base_snap = h.snapshot()
    base = h.cycle(pages)
    res = {}
    for r in regs:
        if rows.get(r):
            res[r] = trace_one(h, base_snap, base, rows[r], pages)
    return res


# ---- settings menu ---------------------------------------------------------------
# Front-panel keys (found by pressing each in the emulator): PA11 = Enter (held ~3 s
# enters the settings menu, the code field shows the setting number), PA8 = Up,
# PC9 = Down, PC8 = Return. Same four pins as the 12000XP's keypad.
K_ENTER, K_UP, K_DOWN, K_RETURN = "PA11", "PA8", "PC9", "PC8"
HOLD_SETTINGS = 3500 * TICK // 1000 * 1000      # > 3 s of device time


def press(h, key, hold=None, after=None):
    h.sim.set_input(key, 0)
    h._run(hold or 300 * TICK)
    h.sim.set_input(key, 1)
    h._run(after or 600 * TICK)


def look(h, n=4):
    """Union of the area texts over n samples (the selected field flashes)."""
    seen = {}
    for _ in range(n):
        h._run(250 * TICK)
        ar, _ic = h.frame()
        for a, v in ar.items():
            if v.strip():
                seen.setdefault(a, set()).add(v)
    return {a: sorted(v) for a, v in seen.items()}


def enter_settings(h):
    press(h, K_ENTER, hold=HOLD_SETTINGS)
    return h


def setting_codes(h, max_steps=45):
    """Walk Up from setting 01 until it wraps: [(presses, code shown)]."""
    out, snap = [], h.snapshot()
    for i in range(max_steps):
        code = look(h, 2).get("code", ["??"])[0]
        if out and code == out[0][1]:
            break
        out.append((i, code))
        press(h, K_UP)
    h.restore(snap)
    return out


def hr_bit_ram(reg, bit):
    """RAM (addr, bit) that HR reg bit `bit` is served from (the HR getter, toggling each
    RAM bit it reads; tools/reg_ram_trace.py)."""
    os.environ["LXP_FACTORY_IMAGE"] = IMG
    import reg_ram_trace as rrt
    sim = rrt.boot()
    _v0, reads, _v1, _e = rrt.trace(sim, "hr", reg)
    for a, sz in reads:
        orig = bytes(sim.uc.mem_read(a, sz))
        x0 = int.from_bytes(orig, "little")
        for b in range(8 * sz):
            vals = []
            for v in (x0 & ~(1 << b), x0 | (1 << b)):
                sim.uc.mem_write(a, v.to_bytes(sz, "little"))
                vals.append(sim.call(rrt.GETTER["hr"], (reg,)) & 0xFFFF)
            sim.uc.mem_write(a, orig)
            if vals[0] ^ vals[1] == 1 << bit:
                return a, sz, b
    return None


DEPTH = int(os.environ.get("SEG6K_DEPTH", "2"))   # Enter presses after selecting a setting


def _settings_worker(args):
    presses, code, cands, rows = args
    h = Seg6k().boot()
    enter_settings(h)
    for _ in range(presses):
        press(h, K_UP)
    snap = h.snapshot()

    def views():
        v = [look(h)]
        for _ in range(DEPTH):
            press(h, K_ENTER)
            v.append(look(h))
        return v
    h.restore(snap)
    base = views()
    out = []
    for reg, bit in cands:
        if bit is None:
            reads = rows.get(reg) or []
            if not reads:
                continue
            width = max(sz for _a, sz in reads)
            probes = (1, 2, 37, 86) if width == 1 else PROBES[width]
            seeds = [{a: (sz, p) for a, sz in reads} for p in probes]
        else:
            loc = hr_bit_ram(reg, bit)
            if not loc:
                continue
            a, sz, b = loc
            h.restore(snap)
            x0 = int.from_bytes(h.sim.uc.mem_read(a, sz), "little")
            probes = ("bit=0", "bit=1")
            seeds = [{a: (sz, x0 & ~(1 << b))}, {a: (sz, x0 | (1 << b))}]
        got = []
        for sd in seeds:
            h.restore(snap)
            h.seed = dict(sd)
            got.append(views())
            h.seed = {}
        for vi in range(DEPTH + 1):
            for area in sorted({a for g in got for a in g[vi]} | set(base[vi])):
                texts = [tuple(g[vi].get(area, [])) for g in got]
                if len(set(texts)) > 1:
                    shown = ["/".join(t).strip() for t in texts]
                    sc = None
                    if bit is None:
                        ks = [_transform(p, max((x.split()[-1] for x in t if x.split()), key=len, default=""))
                              for p, t in zip(probes, texts)]
                        ks = [k for k in ks if k is not None]
                        sc = max(set(ks), key=ks.count) if ks and ks.count(max(set(ks), key=ks.count)) >= 2 else None
                    out.append(dict(code=code, reg=reg, bit=bit, view=vi, area=area,
                                    probes=list(map(str, probes)), shown=shown, scale=sc))
    return out


# The 6000XP manual's settings (v1.7.3, pp.39-52) and the holding registers the Modbus PDF
# names for each: the hypothesis `settings` tests. (reg, None) = the whole value; (reg, b) = bit b.
SETTING_CANDIDATES = {
    "01": [(12, None), (13, None), (14, None)],
    "02": [(20, None)],
    "03": [(147, None), (0, 10), (0, 11), (0, 12), (0, 13), (0, 14)],
    "04": [(90, None), (91, None), (90, 0), (91, 0)],
    "05": [(110, 7)],
    "06": [(101, None), (168, None), (198, None)],
    "07": [(99, None)],
    "08": [(144, None)],
    "09": [(102, None)],
    "10": [(120, 4), (120, 5)],
    "11": [(100, None), (125, None)],
    "12": [(105, None), (169, None)],
    "13": [(146, None), (146, 0)],
    "14": [(21, 7), (120, 1), (120, 2), (120, 3), (158, None), (159, None), (160, None), (161, None),
           (68, None), (69, None), (70, None), (71, None), (72, None), (73, None)],
    "15": [(152, None), (153, None), (154, None), (155, None), (156, None), (157, None)],
    "17": [(179, 3)],
    "18": [(177, None)],
    "19": [(110, 0)],
    "20": [(110, 14), (110, 15)],
    "21": [(110, 3), (112, None), (113, None)],
    "24": [(178, None)],
    "25": [(120, 7), (194, None), (195, None), (196, None), (197, None)],
    "26": [(226, 4)],
    "27": [(21, 12)],
    "28": [(179, 14)],
    "29": [(179, 12)],
    "30": [(179, 8)],
    "31": [(179, 13), (179, 15), (213, None), (214, None), (215, None), (216, None), (217, None)],
    "32": [(179, 11), (220, None), (221, None), (222, None), (223, None)],
}


def settings_main(jobs):
    rows = _reg_ram("hr", 0, 256)
    h = enter_settings(Seg6k().boot())
    codes = setting_codes(h)
    print("# reachable settings (Up presses -> code):", " ".join("%d:%s" % c for c in codes), file=sys.stderr)
    only = os.environ.get("SEG6K_ONLY")
    work = [(i, c, SETTING_CANDIDATES.get(c, []), rows) for i, c in codes
            if SETTING_CANDIDATES.get(c) and (not only or c in only.split(","))]
    from multiprocessing import Pool
    with Pool(jobs) as pool:
        parts = pool.map(_settings_worker, work)
    print("setting,reg,bit,view,area,probes,shown,scale")
    for part in parts:
        for x in part:
            print("%s,%d,%s,%d,%s,%s,%s,%s" % (x["code"], x["reg"], "" if x["bit"] is None else x["bit"],
                                               x["view"], x["area"], "/".join(x["probes"]),
                                               " | ".join(x["shown"]), x["scale"] or ""))
    unreach = sorted(set(SETTING_CANDIDATES) - {c for _i, c in codes})
    print("# not reachable by Up in this boot state:", " ".join(unreach), file=sys.stderr)


# ---- automatic settings trace ---------------------------------------------------------
# For each view (Enter depth) of each reachable setting: record the served HR RAM bytes the
# panel code (0x08005800-0x08010200) reads while entering and showing it, then seed each byte
# (two probes, plus every single-bit flip for packed registers) and report what changes.
LCD_CODE = (0x08005800, 0x08010200)
PACKED_HR = {0, 1, 21, 110, 112, 113, 120, 146, 178, 179, 226}
NOISE = {0x20007378, 0x20007379}  # HR 170: a non-zero byte lights every segment (panel test)
_HR110 = {"05", "14", "19", "20", "21", "27"}
GENERIC = {0x200063b7: {"03"}, 0x200063b8: {"03"}, 0x200063b9: set(), 0x200063ba: set(),
           0x200063c6: set(), 0x200063bf: _HR110, 0x200063c0: _HR110, 0x200063c1: _HR110,
           0x200063c2: _HR110}  # read by every view: seeded only in the settings that own them


def _hr_bytes():
    b2r = {}
    for reg, reads in _reg_ram("hr", 0, 256).items():
        for a, sz in reads:
            for k in range(sz):
                b2r.setdefault(a + k, []).append(reg)
    return b2r


def _auto_worker(args):
    variant, presses, code, b2r, depth = args
    from unicorn.arm_const import UC_ARM_REG_PC
    h = Seg6k().boot(level=2, battery=variant if variant == "leadacid" else None)
    h.seed[FAULT_WORD] = (4, 0)
    enter_settings(h)
    for _ in range(presses):
        press(h, K_UP)
    base_seed = dict(h.seed)
    lo, hi = min(b2r), max(b2r)
    snaps, base, reads = [], [], []
    for d in range(depth + 1):
        snaps.append(h.snapshot())
        r = set()

        def hk(uc, acc, addr, size, value, ud, r=r):
            if LCD_CODE[0] <= uc.reg_read(UC_ARM_REG_PC) < LCD_CODE[1]:
                r.update(a for a in range(addr, addr + size) if a in b2r and a not in NOISE)
        hd = h.sim.uc.hook_add(UC_HOOK_MEM_READ, hk, begin=lo, end=hi)
        if d:
            press(h, K_ENTER)
        base.append({k: v for k, v in look(h).items() if k != "code"})
        h.sim.uc.hook_del(hd)
        reads.append(sorted(r))
    out = []
    for d in range(depth + 1):
        for a in reads[d]:
            if a in GENERIC and code not in GENERIC[a]:
                continue
            h.restore(snaps[d])
            x0 = h.sim.uc.mem_read(a, 1)[0]
            vals = [37, 86] + ([x0 ^ (1 << b) for b in range(8)] if set(b2r[a]) & PACKED_HR else [])
            for val in vals:
                h.restore(snaps[d])
                h.seed = dict(base_seed)
                h.seed[a] = (1, val)
                try:
                    if d:
                        press(h, K_ENTER)
                    got = {k: v for k, v in look(h).items() if k != "code"}
                except Exception as e:            # a seed can drive the firmware off the map
                    got = {"error": [type(e).__name__]}
                for area in sorted(set(got) | set(base[d])):
                    if got.get(area) != base[d].get(area):
                        out.append((variant, code, d, a, b2r[a], x0, val, area,
                                    "/".join(base[d].get(area, [])), "/".join(got.get(area, []))))
            h.seed = dict(base_seed)
    return out


def settings_auto_main(jobs, variant, only=None, depth=4):
    b2r = _hr_bytes()
    h = enter_settings(Seg6k().boot(level=2, battery=variant if variant == "leadacid" else None))
    codes = [(i, c) for i, c in setting_codes(h) if not only or c in only]
    print("# %s: reachable settings: %s" % (variant, " ".join(c for _i, c in codes)), file=sys.stderr)
    from multiprocessing import Pool
    print("variant,setting,view,ram,hr,ram_before,seeded,area,shown_before,shown_after")
    with Pool(jobs) as pool:
        for part in pool.imap_unordered(_auto_worker, [(variant, i, c, b2r, depth) for i, c in codes]):
            for v, c, d, a, regs, x0, val, area, b, g in part:
                print("%s,%s,%d,0x%08x,%s,%d,%d,%s,%s,%s" % (v, c, d, a, "/".join(map(str, regs)), x0, val,
                                                            area, b.replace(",", ";"), g.replace(",", ";")),
                      flush=True)


# ---- home-screen information pages (manual area 1) -------------------------------------
# Up/Down on the home screen cycle area 1 through: firmware version (`SOFA` image family,
# `SOFB` HR 9 low/high in hex, `SOFC` HR 10 low), the model code (`CLAH` + HR 1 in hex),
# the serial number (`Sn-` + 5 characters of HR 2-6, then the other 5; 0x0800d948),
# parallel info (`SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count from bank B
# 0x20006b34-36, the bytes IR 113 is packed from at 0x08013440; 0x0800db92), the date
# and the time `hhmmss`.
def info_main(pages=8):
    h = Seg6k().boot()
    for n in range(pages):
        press(h, K_UP)
        seen = []
        for _ in range(8):
            h._run(500 * TICK)
            g = h.frame()[0]["general"]
            if g not in seen:
                seen.append(g)
        print("page %d: %s" % (n + 1, " / ".join(seen)))


# ---- the code field (manual LCD area 4) ------------------------------------------------
# sub_08006294 (screen modes 0-6) draws the fault word IR 60/61 (u32 0x20006bcc) when it is
# non-zero, else the warning word IR 62/63 (u32 0x20006bd0): the shown code is the bit
# number. sub_08005804(word, from) finds the next set bit, and the field steps to it every
# 7 redraws, so several set bits cycle. The emulated boot raises warning bit 6 (manual
# W06 `RSD Active`). A few seconds later it also raises fault bit 0, which takes the field
# over, so `codes` holds the fault word at 0 while it reads the warnings.
FAULT_WORD, WARN_WORD = 0x20006bcc, 0x20006bd0


def _codes_worker(args):
    word, bits = args
    h = Seg6k().boot()
    snap = h.snapshot()
    out = []
    for b in bits:
        h.restore(snap)
        h.seed = {word: (4, 1 << b)}
        if word == WARN_WORD:
            h.seed[FAULT_WORD] = (4, 0)
        shown = [h.settle(n=1)[0]["code"] for _ in range(8)]   # > 7 redraws: past the old code
        out.append((b, shown[-1], h.sim.uc.mem_read(0x2000746e, 1)[0]))
    return word, out


def codes_main(jobs):
    from multiprocessing import Pool
    work = [(w, list(range(i, 32, jobs))) for w in (FAULT_WORD, WARN_WORD) for i in range(jobs)]
    with Pool(jobs) as pool:
        parts = pool.map(_codes_worker, work)
    print("word,bit,code_shown,screen_mode")
    for w, out in sorted(parts):
        for b, c, m in sorted(out):
            print("%s,%d,%s,%d" % ("fault" if w == FAULT_WORD else "warning", b, c.strip(), m))


# ---- icons (non-digit segments) ------------------------------------------------------
# decode() lists every lit bit that is not a digit or decimal-point segment as (byte, mask),
# written `byte.mask` (e.g. 4.80). The glass layout is not known, so an icon is named only
# by what lights it. Two tools:
#   * units: sub_0800582e(area, unit, index, value) draws a 3-digit area and its unit icons
#     (areas 1 pv, 2 ups, 3 grid, 4 load; unit 0 whole number, 1 x0.1, 2 /1000 with 2
#     decimals, 3 and 4 x0.1 with a label icon each, both switching to another icon and
#     /10000 from 10000 up; index 1/2 lights the PV1/PV2 icon). `icons units` calls it
#     directly and prints the bits per (area, unit, index), below and above 10000.
#   * sweep: every register-served RAM byte the home screen's LCD code reads (as `settings
#     --auto` finds them) gets each single-bit flip plus 0x00 and 0xff, and the icon set of
#     each of 8 pages is compared with the unseeded run (same page, so the time-animated
#     flow icons cancel out).
UNIT_DRAWER = 0x0800582e
UNIT_AREAS = {1: "pv", 2: "ups", 3: "grid", 4: "load"}


def _call_sim():
    """A short-boot sim for direct calls, holding the RAM of a full boot (tools/write6k.py)."""
    os.environ["LXP_FACTORY_IMAGE"] = IMG
    import reg_ram_trace as rrt
    ram = bytes(Seg6k().boot().sim.uc.mem_read(0x20000000, 0xe000))
    s = rrt.boot()
    s.uc.mem_write(0x20000000, ram)
    return s


def icons_units_main():
    s = _call_sim()
    snap = s.snapshot()
    print("area,unit,index,icons_below_10000,shown_50,icons_from_10000,shown_20000")
    for area, name in UNIT_AREAS.items():
        for unit in range(6):
            for idx in (0, 1, 2):
                row = []
                for val in (50, 20000):
                    s.restore(snap)
                    s.uc.mem_write(SHADOW, bytes(NBYTES))
                    s.call(UNIT_DRAWER, (area, unit, idx, val))
                    ar, ic = decode(bytes(s.uc.mem_read(SHADOW, NBYTES)))
                    row += [" ".join("%d.%02x" % x for x in ic), ar[name].strip()]
                print("%s,%d,%d,%s" % (name, unit, idx, ",".join(row)))


def _home_reads():
    """Register-served RAM bytes the LCD code reads over 10 home pages: {addr: (hr, ir)}."""
    hr, ir = {}, {}
    for space, d in (("hr", hr), ("ir", ir)):
        for reg, reads in _reg_ram(space, 0, 256).items():
            for a, sz in reads:
                for k in range(sz):
                    d.setdefault(a + k, []).append(reg)
    from unicorn.arm_const import UC_ARM_REG_PC
    allb = set(hr) | set(ir)
    seen = set()

    def hk(uc, acc, addr, size, value, ud):
        if LCD_CODE[0] <= uc.reg_read(UC_ARM_REG_PC) < LCD_CODE[1]:
            seen.update(a for a in range(addr, addr + size) if a in allb)
    h = Seg6k().boot()
    h.sim.uc.hook_add(UC_HOOK_MEM_READ, hk, begin=min(allb), end=max(allb))
    h.cycle(10)
    skip = NOISE | set(range(FAULT_WORD, FAULT_WORD + 4))      # fault word: held at 0 below
    return {a: (hr.get(a, []), ir.get(a, [])) for a in sorted(seen - skip)}


ICON_PAGES = 8


def _icon_init():
    global _IH, _ISNAP, _IBASE
    _IH = Seg6k().boot()
    _IH.seed[FAULT_WORD] = (4, 0)
    _IH._run(200 * TICK)
    _ISNAP = _IH.snapshot()
    _IBASE = [set(ic) for _a, ic in _IH.cycle(ICON_PAGES)]


def _icon_one(a):
    h = _IH
    h.restore(_ISNAP)
    x0 = h.sim.uc.mem_read(a, 1)[0]
    out = []
    for v in sorted({x0 ^ (1 << b) for b in range(8)} | {0, 0xFF} - {x0}):
        h.restore(_ISNAP)
        h.seed = {FAULT_WORD: (4, 0), a: (1, v)}
        try:
            frames = h.cycle(ICON_PAGES)
        except Exception as e:                    # a seed can drive the firmware off the map
            out.append((v, None, type(e).__name__, ""))
            continue
        for pg, (_ar, ic) in enumerate(frames):
            on, off = sorted(set(ic) - _IBASE[pg]), sorted(_IBASE[pg] - set(ic))
            if on or off:
                out.append((v, pg, " ".join("%d.%02x" % x for x in on), " ".join("%d.%02x" % x for x in off)))
    h.seed = {FAULT_WORD: (4, 0)}
    return a, x0, out


def icons_sweep_main(jobs):
    reads = _home_reads()
    from multiprocessing import Pool
    print("ram,hr,ir,ram_before,seeded,page,icons_on,icons_off")
    with Pool(jobs, _icon_init) as pool:
        for a, x0, out in pool.imap_unordered(_icon_one, list(reads)):
            hr, ir = reads[a]
            for v, pg, on, off in out:
                print("0x%08x,%s,%s,%d,%d,%s,%s,%s" % (a, "/".join(map(str, hr)), "/".join(map(str, ir)), x0, v,
                                                      "" if pg is None else pg, on, off), flush=True)


HR147_RAM = 0x2000641c             # HR 147 / HR 204: lead-acid capacity (Ah), u16


def _capacity_worker(args):
    """Setting 03 on a lead-acid boot: HR 0 bits 10-14 = idx (and HR 147 = cap if given).
    Returns the battery-area texts of the views after each Enter."""
    idx, cap = args
    h = Seg6k().boot(battery="leadacid")
    w = int.from_bytes(h.sim.uc.mem_read(HR0_RAM, 2), "little")
    h.seed[HR0_RAM] = (2, (w & ~(0x1f << 10)) | (idx << 10))
    if cap is not None:
        h.seed[HR147_RAM] = (2, cap)
    h._run(200 * TICK)
    enter_settings(h)
    for _ in range(2):                   # 01 -> 03
        press(h, K_UP)
    views = []
    for _ in range(3):
        press(h, K_ENTER)
        views.append(look(h, 3).get("battery"))
    return idx, cap, views


def capacity_main(jobs):
    from multiprocessing import Pool
    work = [(i, None) for i in range(32)] + [(31, c) for c in (87, 456, 1234)] + [(0, 234)]
    with Pool(jobs) as pool:
        for idx, cap, views in pool.map(_capacity_worker, work):
            print("idx %2d  HR147=%-5s  views=%s" % (idx, "-" if cap is None else cap, views))


def _accouple_worker(case):
    en, vbat, watts = case
    h = Seg6k().boot()
    u, s = h.sim.uc, 0x200063ac                       # settings block
    hr179 = int.from_bytes(u.mem_read(s + 0x23, 4), "little") & ~0x2800
    hr120 = int.from_bytes(u.mem_read(s + 0x33, 2), "little") & ~0x30       # Use Volt
    h.seed = {s + 0x23: (4, hr179 | en << 11), s + 0x33: (2, hr120),
              s + 0x4e: (2, 500), s + 0x50: (2, 540),  # HR 222/223: 50.0 / 54.0 V
              0x20006a78: (1, 0x40), 0x20006a80: (2, vbat), 0x20007340: (2, 0x16),
              0x20006bb0: (4, watts * 10)}             # IR 153's RAM
    h._run(3 * STEP)
    grid = [a["grid"].strip() for a, _ in h.cycle(20)]
    return (int.from_bytes(u.mem_read(0x20006b3a, 2), "little"),
            u.mem_read(0x200072cc, 1)[0] >> 6 & 1, grid, h.check_shadow())


def accouple_main():
    """IR 77 bit 2 end to end. Held: running state 0x40, battery voltage, the "tag 1 fresh"
    bits (no DSP here), the settings and the AC-couple power. Not held: the engaged flag."""
    from multiprocessing import Pool
    cases = [(0, 4900, 567), (1, 5300, 567), (1, 4900, 567), (1, 4900, 1234)]
    with Pool(2) as pool:
        for (en, v, w), (ir77, eng, grid, ok) in zip(cases, pool.map(_accouple_worker, cases, 1)):
            print("HR 179 b11=%d  %.1f V  %4d W: IR 77=0x%02x engaged=%d  grid area: %s  (pin model ok: %s)"
                  % (en, v / 100, w, ir77, eng, " ".join(grid), ok))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args and args[0] == "accouple":
        accouple_main()
        return
    if args and args[0] == "capacity":
        capacity_main(int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4")))
        return
    if args and args[0] == "info":
        info_main(int(args[1]) if len(args) > 1 else 8)
        return
    if args and args[0] == "settings" and "--auto" in sys.argv:
        jobs = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4"))
        only = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
        settings_auto_main(jobs, "leadacid" if "--lead-acid" in sys.argv else "lithium", only)
        return
    if args and args[0] == "icons":
        if len(args) > 1 and args[1] == "units":
            icons_units_main()
        else:
            icons_sweep_main(int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4")))
        return
    if args and args[0] == "codes":
        codes_main(int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4")))
        return
    if not args or args[0] == "show":
        pages = int(args[1]) if len(args) > 1 else 10
        h = Seg6k().boot()
        for i, (ar, ic) in enumerate(h.cycle(pages)):
            print("page %d  %s  icons=%s" % (i, " | ".join("%s:%r" % (n, ar[n]) for n, *_ in AREAS),
                                              " ".join("%d.%02x" % x for x in ic)))
        print("pin model == firmware shadow:", h.check_shadow())
        return
    if args[0] == "settings":
        jobs = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4"))
        settings_main(jobs)
        return
    if args[0] == "trace":
        space, lo, hi = args[1].lower(), int(args[2], 0), int(args[3], 0)
        jobs = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--jobs=")), "4"))
        pages = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--pages=")), "10"))
        rows = _reg_ram(space, lo, hi)
        regs = [r for r in range(lo, hi) if rows.get(r)]
        chunks = [regs[i::jobs] for i in range(jobs)]
        from multiprocessing import Pool
        with Pool(jobs) as pool:
            parts = pool.map(_worker, [(space, c, rows, pages) for c in chunks])
        res = {}
        for p in parts:
            res.update(p)
        if "--json" in sys.argv:
            print(json.dumps({str(k): v for k, v in sorted(res.items())}))
            return
        print("space,reg,ram,area,page,shown,scale,follows,icons_changed")
        for r in sorted(res):
            ram = " ".join("0x%08x/%d" % x for x in rows[r])
            if not res[r]:
                print("%s,%d,%s,,,,,," % (space.upper(), r, ram))
            for x in res[r]:
                print("%s,%d,%s,%s,%d,%s,%s,%s,%s" % (space.upper(), r, ram, x["area"], x["page"],
                                                      "/".join(s.strip() for s in x["shown"]),
                                                      x["scale"] or "", "yes" if x["follows"] else "no",
                                                      " ".join("%d.%02x" % tuple(i) for i in x["icons"])))


if __name__ == "__main__":
    main()
