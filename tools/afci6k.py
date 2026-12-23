#!/usr/bin/env python3
"""6000XP (ccaa-xx12xx) AFCI path, run on the factory image with a fake AFCI board on UART4.

Plays the board of tests/arm_sim_uart4.py against the booted App of tools/seg6k.py, and prints what
IR 140-152 are served from, the warning word (IR 62) and the LCD's code field at each step: PV arc
off, arcs above HR 180, arcs gone, AFCIAlarmClr written, PV arc off again.

Needs reference/ccaa-xx12xx_comm_250806.bin (tools/hex2bin.py). About a minute.
Usage: python3 tools/afci6k.py
Evidence for docs/wiring/ARM-UART5-dongle/topics/arc-fault.md (6000XP).
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
os.environ.setdefault("LXP_FACTORY_IMAGE", os.path.join(ROOT, "reference", "ccaa-xx12xx_comm_250806.bin"))
import seg6k                                                     # noqa: E402
from arm_sim_uart4 import AfciBoard                              # noqa: E402

FUNCEN2, HR180, MASK = 0x200063cf, 0x2000642c, 0x200063de        # HR 179 word, threshold, HR 602
BLOCK, LATCH, WARN = 0x20007004, 0x200074ab, 0x2000710c          # IR 140-, IR 144, warning word
PV_ARC, CLEAR = 1 << 12, 1 << 2


def main():
    h = seg6k.Seg6k().boot()
    uc = h.sim.uc
    rd = lambda a, n: int.from_bytes(uc.mem_read(a, n), "little")
    words = lambda off: [rd(BLOCK + off + 2 * i, 2) for i in range(4)]

    def set_bits(on, off=0):
        uc.mem_write(FUNCEN2, ((rd(FUNCEN2, 4) & ~off) | on).to_bytes(4, "little"))

    def show(step, lcd=False):
        codes = lcd_codes() if lcd else "-"
        print("%-28s IR140-143=%s IR144=0x%02x IR145-148=%s IR149-152=%s warn=0x%x LCD code=%s polls=%d"
              % (step, words(0), rd(LATCH, 1), words(0x0a), words(0x18), rd(WARN, 4), codes,
                 len(board.requests)), flush=True)

    def lcd_codes(pages=14):                                     # on a snapshot: the board sees none of it
        snap, seen, seed = h.snapshot(), set(), h.seed
        h.seed = {seg6k.FAULT_WORD: (4, 0)}                      # the emulated boot's fault bit 0 hides warnings
        for _ in range(pages):
            h.step()
            seen.add(h.frame()[0]["code"].strip())
        h.seed = seed
        h.restore(snap)
        return sorted(seen)

    board = AfciBoard(h.sim)
    board.set_block(0, [1001, 1002, 1003, 1004])
    board.set_block(5, [151, 150, 151, 151])
    board.set_block(12, [2001, 2002, 2003, 2004])
    print("HR 180 =", rd(HR180, 2), " channel mask (HR 602) =", rd(MASK, 1))
    set_bits(0, PV_ARC); board.pump(4_000_000); show("PV arc off")
    set_bits(PV_ARC)
    board.pump_until(lambda: len(board.requests) >= 3, 60_000_000, step=1_000_000)
    print("requests (func, start, count):", board.requests[:3])
    board.pump(4_000_000); show("arcs 151,150,151,151", lcd=True)
    board.set_block(5, [0] * 4); board.pump(8_000_000); show("arcs gone")
    set_bits(CLEAR); board.pump(3_000_000); show("AFCIAlarmClr", lcd=True)
    print("HR 179 after the clear = 0x%x" % (rd(FUNCEN2, 4) & 0xffff))
    set_bits(0, PV_ARC); board.pump(4_000_000); show("PV arc off again")


if __name__ == "__main__":
    main()
