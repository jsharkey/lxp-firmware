#!/usr/bin/env python3
"""
Per-pack battery bank (IR 5000-5126): how each factory image fills, pages and numbers it.

For each model this feeds synthetic per-pack CAN frames (0x400 | subtype<<5 | pack)
through the image's own parser, then reads the bank through the image's own Modbus
handlers, and checks what a client needs to know to follow more than 4 packs:

  number    the slot's register 26 (IR 5026/5056/5086/5116) high byte = pack index
  rotate    a 120-register read at 5000 shows the next 4 packs each time
  start     whether a read starting past 5000 turns the page too
  shared    whether the standard-Modbus and dongle framings share one page index
  reach     which of 32 packs are ever visible
  overrun   (18kPV, XR 60) whether paging runs off the end of the pack table

Usage:
  python3 tools/perpack_probe.py [12000xp|6000xp|18kpv|xr60 ...]     (default: all, in parallel)

Images: $LXP_FACTORY_DIR (default ../lxp-factory), the vendor .hex files. Nothing is written
to the repo. Findings: docs/wiring/ARM-UART5-dongle/topics/battery-packs.md.

What this doesn't show: what the words mean (tools/perpack_fields.py), or a real battery on a bus.
"""
import os, struct, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
FACTORY = os.environ.get("LXP_FACTORY_DIR", os.path.join(ROOT, "..", "lxp-factory"))

IMAGES = {
    "12000xp": "12000xp/arm-firmware/ceaa-07xx_vE_260214_Br7k5_2.hex",
    "6000xp": "6000xp/ccaa-xx12xx_comm_250806.hex",
    "18kpv": "18kpv/FAAB-1Bxx_20240528_App.hex",
    "xr60": None,                          # reference/ image, through write6k.WriterXR
}
REQ, OUT = 0x2000F000, 0x2000F200         # scratch for a request and (XP) its reply
FIELD_V, FIELD_NUM = 8, 26


def payload(pack, sub):
    """Subtype 2 word 0 (pack voltage) = 5000 + pack; everything else 0, the tail byte of
    subtype 6 included, so a pack number in register 26 can only come from the firmware."""
    return struct.pack("<H", 5000 + pack) + bytes(6) if sub == 2 else bytes(8)


class XP:
    """12000XP / 6000XP: one FC03/04 handler for both framings, picked by a mode flag."""
    ADDR = {"12000xp": dict(handler=0x0801EF68, mode=0x2000DB6D),
            "6000xp": dict(handler=0x0803604C, mode=0x200074B6)}

    def __init__(self, model, path, packs, data=payload, subs=(2, 6)):
        from arm_sim import ArmSim
        from arm_sim_can import CanBattery
        self.a = self.ADDR[model]
        self.sim = s = ArmSim.from_hex(path)
        for pin in ("PA8", "PA11", "PC8", "PC9"):
            s.set_input(pin, 1)
        bat = CanBattery(s)
        s.attach_config_flash()
        s.enable_rtos(20000)
        try:
            s.run_reset(max_insn=4_000_000)
        except Exception:
            pass                           # far enough for the CAN ISR and its task
        for p in range(packs):
            if p % 8 == 0:                 # keep the BMS link from timing out
                bat.send_soc_soh(77, 96)
                bat.send_alarms(0, 0, pack_count=packs)
            for sub in subs:
                bat.send(0x400 | sub << 5 | p, data(p, sub))
        for _ in range(12):
            s.run(1_000_000)
            if not bat._rx:
                break
        s.run(1_000_000)
        s._tick_interval, s._tick_mark = 10 ** 12, 10 ** 15    # no RTOS exceptions in call()
        s._systick_due = s._pendsv_set = False
        s._pending_irqs.clear()

    def read(self, start, count, std=True):
        s = self.sim
        s.uc.mem_write(self.a["mode"], bytes([s.rbytes(self.a["mode"], 1)[0] & 0xFE | std]))
        if std:
            s.wbytes(REQ, struct.pack(">BBHH", 1, 4, start, count))
        else:
            s.wbytes(REQ, bytes([1, 4]) + bytes(10) + struct.pack("<HH", start, count))
        s.wbytes(OUT, bytes(280))
        s.call(self.a["handler"], (0, REQ, OUT))
        return reply(s.rbytes(OUT, 280), count, std)


class KPV:
    """18kPV: separate standard and dongle FC04 handlers; the parser takes a queued frame."""
    PARSER, QUEUE, QIDX = 0x0802E564, 0x200042F8, 0x20009A4F
    TABLE = 0x20005298
    STD, DONGLE, TX = 0x0801C448, 0x0801C5A8, 0x200075B8

    def __init__(self, model, path, packs, data=payload, subs=(2, 6)):
        from arm_sim import ArmSim
        self.sim = s = ArmSim.from_hex(path)
        try:
            s.run_reset(max_insn=1_000_000)
        except Exception:
            pass
        slot = self.QUEUE + 0x14 * s.rbytes(self.QIDX, 1)[0]
        for _ in range(3):                 # the bank is committed when pack 0 comes round again
            for p in range(packs):
                for sub in subs:
                    s.w32(slot, 0x400 | sub << 5 | p)
                    s.wbytes(slot + 0x0B, data(p, sub))
                    s.call(self.PARSER)

    def read(self, start, count, std=True):
        s = self.sim
        s.wbytes(self.TX, bytes(280))
        if std:
            s.wbytes(REQ, struct.pack(">BBHH", 1, 4, start, count))
        else:
            s.wbytes(REQ, bytes([1, 4]) + bytes(10) + struct.pack("<HH", start, count))
        s.call(self.STD if std else self.DONGLE, (REQ,))
        return reply(s.rbytes(self.TX, 280), count, std)


class XR60:
    """XR 60: the parser takes a queued frame, as on the 18kPV; one dispatcher for the dongle framing."""
    PARSER, QUEUE, QIDX = 0x080344DC, 0x20007054, 0x2000EA82
    TABLE = 0x20007FF4

    def __init__(self, model, path, packs, data=payload, subs=(2, 6)):
        from write6k import WriterXR
        self.w = w = WriterXR()
        self.sim = s = w.sim
        s.restore(w.snap)
        s.wbytes(self.QIDX, b"\0")
        for _ in range(3):
            for p in range(packs):
                for sub in subs:
                    s.w32(self.QUEUE, 0x400 | sub << 5 | p)
                    s.wbytes(self.QUEUE + 0x0B, data(p, sub))
                    s.call(self.PARSER)

    def read(self, start, count, std=False):
        w, s = self.w, self.sim                    # dongle framing only
        f = bytes([0, 4]) + bytes(10) + struct.pack("<HH", start, count)
        f += struct.pack("<H", w.crc(f))
        s.wbytes(w.REPLY, bytes(280))
        s.wbytes(w.REQ, f)
        s.call(w.DISPATCH, (w.REQ, len(f), 0))
        return reply(s.rbytes(w.REPLY, 280), count, False)


def reply(b, count, std):
    if std:
        assert b[2] == 2 * count, "standard reply header %s" % b[:4].hex()
        return struct.unpack(">%dH" % count, b[3:3 + 2 * count])
    assert b[14] == 2 * count, "dongle reply header %s" % b[:16].hex()
    return struct.unpack("<%dH" % count, b[15:15 + 2 * count])


def packs_in(regs):
    """[(pack by voltage, pack by register 26)] for the filled slots of a read at 5000."""
    return [(regs[30 * k + FIELD_V] - 5000, regs[30 * k + FIELD_NUM] >> 8)
            for k in range(4) if regs[30 * k + FIELD_V]]


def probe(model):
    path = os.path.join(FACTORY, IMAGES[model] or "")
    make = lambda n: {"18kpv": KPV, "xr60": XR60}.get(model, XP)(model, path, n)
    ok = True

    def show(what, val, good=True):
        nonlocal ok
        ok &= good
        print("%-8s %-8s %s%s" % (model, what, val, "" if good else "   <-- UNEXPECTED"))

    m = make(8)
    seq = [packs_in(m.read(5000, 120)) for _ in range(6)]
    show("number", "register 26 high byte = pack index in every slot",
         all(v == n for pg in seq for v, n in pg) and any(n >= 4 for pg in seq for _, n in pg))
    show("rotate", " ".join("%s" % [v for v, _ in pg] for pg in seq))
    snap = [m.read(5008, 1)[0] - 5000 for _ in range(6)]
    show("start", "slot 1 over six reads at 5008: %s -> %s" %
         (snap, "turns the page" if len(set(snap)) > 1 else "page stays"))
    m = make(8)
    alt = [[v for v, _ in packs_in(m.read(5000, 120, std=(i % 2 == 0)))] for i in range(4)]
    show("shared", "%s: %s" % ("dongle framing only" if model == "xr60" else "standard/dongle alternating",
                               " ".join(map(str, alt))))
    m = make(28)
    seen = {v for _ in range(16) for v, _ in packs_in(m.read(5000, 120))}
    show("reach", "28 packs fed: %d visible" % len(seen), seen == set(range(28)))
    m = make(32)
    seen = {v for _ in range(16) for v, _ in packs_in(m.read(5000, 120))}
    show("reach", "32 packs fed: %d visible (%d-%d)" % (len(seen), min(seen), max(seen)))
    if model in ("18kpv", "xr60"):
        table = {"18kpv": KPV, "xr60": XR60}[model].TABLE
        for n in (25, 26, 28):             # RAM after the 32-pack table, across one lap
            m = make(n)
            m.sim.wbytes(table + 32 * 0x36, b"\xAA" * (4 * 0x36))
            for _ in range(12):
                m.read(5000, 120)
            left = m.sim.rbytes(table + 32 * 0x36, 4 * 0x36).count(0xAA)
            show("overrun", "%d packs: %d of %d bytes past the table cleared" %
                 (n, 4 * 0x36 - left, 4 * 0x36))
    return ok


def main():
    want = sys.argv[1:] or list(IMAGES)
    if len(want) == 1:
        sys.exit(0 if probe(want[0]) else 1)
    runs = [subprocess.Popen([sys.executable, __file__, w]) for w in want]
    sys.exit(max(r.wait() for r in runs))


if __name__ == "__main__":
    main()
