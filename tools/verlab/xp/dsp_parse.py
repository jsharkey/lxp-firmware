#!/usr/bin/env python3
"""6000XP: which RAM words of a DSP change with a setting: Modbus write in App 0x12, its settings frames, the parser of the DSP image.
    dsp_parse.py xx0C|xxxx0D|xxxx0E|xxxx11 REG:BIT ...      (settings format of the image, as its parser expects)"""
import sys
import dlab
from rig_xp import Xp
P = {"xx0A": (0x3ECC3A, 2), "xx0B": (0x3ECC3A, 2), "xx0C": (0x3ECC3A, 2), "xxxx0D": (0x3EDF37, 2), "xxxx0E": (0x3EE4CA, 3), "xxxx11": (0x3EE589, 5), "xxxx12": (0x3EE572, 8), "xxxx14": (0x3EE576, 8), "xxxx15": (0x3EE56D, 8)}


def rig(v, fmt=None):
    f = dlab.funcs(v)[P[v][0]]
    import re
    rx = int(re.search(r"&DAT_(\w+) \+ \(ulong\)param_1", f).group(1), 16)
    return Xp("6k", dsp=dlab.full(v), parse=P[v][0], rx=rx, fmt=fmt or P[v][1])


if __name__ == "__main__":
    v = sys.argv[1]
    r = rig(v)
    print("==", v, "receive buffer %x" % r.rx)
    skip = range(r.rx, r.rx + 0x80)
    for x in sys.argv[2:]:
        reg, bit = map(int, x.split(":"))
        old = r.hr(reg) & ~(0x2900 if reg == 179 else 0)        # Smart Load, AC couple and generator charging exclude each other
        ram = []
        for b in (0, 1):
            r.load([(reg, old & ~(1 << bit) | b << bit)])
            ram.append(r.ram(0x9600, 0x9E00))
        print("  HR %d b%d:" % (reg, bit), {"%x" % a: "%04x -> %04x" % (ram[0][a], ram[1][a]) for a in ram[0] if ram[0][a] != ram[1][a] and a not in skip}, flush=True)
    r.d.close()
