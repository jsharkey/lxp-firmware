#!/usr/bin/env python3
"""12000XP: how fast HR 227 (SOC limit) stops and frees lithium charging (IR 95 bit 0), and the gate that 0x06 added. Tasks of the image, CAN battery at 57 %.
xp_hr227.py"""
import bat
import vlab as V
import sys
for p in sys.argv[1:] or V.XP["ceaa"]:
    w = bat.Bat(p)
    gate = w.at(0x2000DEA0, "lux1375")
    s0 = w.snap()
    for g in (1, 0):
        w.back(s0)
        w.brand(1)

        def step(n, want):
            """ms until IR 95 bit 0 is want, at most n steps of 20 ms"""
            for k in range(n):
                if w.ir(95) & 1 == want:
                    return k * 20
                if k % 50 == 0:
                    w.send(bat.STD)
                if gate:
                    w.w(gate, w.r(gate) & ~4 | g << 2)
                w.run(20)
            return "never in %d s" % (n // 50)
        a = step(300, 1)
        step(100, 2)
        ok = w.write(227, 50)
        b = step(500, 0)
        ok2 = w.write(227, 101)
        c = step(500, 1)
        print(w.tag(), "gate bit %d (%s):" % (g, gate and hex(gate)), "first on after", a, "| HR 227 = 50", ok, "-> off after", b, "ms | 101", ok2, "-> on after", c, "ms", flush=True)
