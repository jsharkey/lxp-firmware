#!/usr/bin/env python3
"""6000XP: external CT ratio (HR 110 b5-6), direction (HR 179 b0) and external CT on (HR 226 b2), from the Modbus write in App 0x12 through its settings frames into
the parser of DSP 0x0D and 0x0E, then the setup routine and the CT lines of the sampling interrupt
alone with one fixed ADC reading.    dsp_ct.py xxxx0D|xxxx0E"""
import sys
import dlab
from rig_xp import Xp
C = {"xxxx0D": dict(parse=0x3EDF37, setup=0x3F0CDF, isr=0x3E95FC, at=0x3E9BBC), "xxxx0E": dict(parse=0x3EE4CA, setup=0x3F1426, isr=0x3E95CF, at=0x3E9B13)}
v = sys.argv[1]
c = C[v]
r = Xp("6k", dsp=dlab.full(v), parse=c["parse"], rx=0x99C0, fmt=3)
d = r.d
b110, b179, b226 = r.hr(110) & ~0x60, r.hr(179) & ~1, r.hr(226) & ~4
print("==", v)


def ct(ext, ratio, rev, adc=0x900):
    r.load([(110, b110 | ratio << 5), (179, b179 | rev), (226, b226 | ext << 2)])
    d.w(0x9B14, 1)
    d.call(c["setup"])
    d.w(0x9559, 0x800, )
    d.w(0x9563, 0x800)
    d.w(0x9556, adc, adc)
    d.w(0x9560, adc, adc)
    d.reg("DP", 0x255)
    try:
        d.call(c["at"], limit=40)          # only the lines of the sampling interrupt that scale the two CT readings
    except Exception as e:
        assert "no return" in str(e), e
    x = d.r(0x9558), d.r(0x9562)
    return [a - 65536 if a & 0x8000 else a for a in x]


for ext in (1, 0):
    for ratio in range(3):
        for rev in (0, 1):
            print("  external CT %d, ratio code %d, reversed %d: CT currents %s" % (ext, ratio, rev, ct(ext, ratio, rev)), flush=True)
print("  other reading (control):", ct(1, 0, 0, 0x880))
d.close()
