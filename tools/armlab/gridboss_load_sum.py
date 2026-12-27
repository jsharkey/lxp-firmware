#!/usr/bin/env python3
"""GridBOSS App 0x16: the load total that it sends to the inverters over CAN, with powers put in the RAM words of IR 28-29 (non-backup),
32-33 (backup) and 34-41 (smart ports).  Shows whether the unit adds the smart ports to the backup reading or takes them as part of it.
Usage: . env.sh; python3 gridboss_load_sum.py"""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.argv = sys.argv[:1]
import gridboss_behave as G
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_LR
g = G.GridBoss('16', os.environ["REGVER_DIR"] + "/img/eg40195_IAAB-16xx_20250925_APP_preENC.bin")
NB, UPS, P1, P2, P3, P4, SEND = 0x2000B3E0, 0x2000B3F0, 0x2000B3F8, 0x2000B400, 0x2000B408, 0x2000B410, 0x08023728
got = []
def send(uc, a, n, u):
    got.append(bytes(uc.mem_read(uc.reg_read(UC_ARM_REG_R1), 48)))
    uc.reg_write(UC_ARM_REG_R0, 0); uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
g.sim.uc.hook_add(UC_HOOK_CODE, send, begin=SEND, end=SEND)
def case(name, mode, **v):
    g.reset(); assert g.wr(20, mode) is not False
    for a in (NB, UPS, P1, P2, P3, P4):
        for leg in (0, 4): g.w(a + leg, 0, 4)
    for k, x in v.items():
        for leg in (0, 4): g.w(globals()[k] + leg, x, 4)
    out = []
    for f in (0x0802F540, 0x0802FBD2):
        got.clear(); g.sim.call(f)
        out.append(" ".join("%d" % w for w in struct.unpack("<4H", got[-1][11:19])) if got else "no frame")
    print("%-52s HR 20 %#04x | frame words, 10 W 0802f540: %-22s 0802fbd2: %s" % (name, g.hr(20), *out))
case("nothing", 0x55)
case("backup 1000 W a leg", 0x55, UPS=1000)
case("backup 1000 W, port 1 smart load 500 W", 0x55, UPS=1000, P1=500)
case("backup 1000 W, non-backup 300 W, port 1 500 W", 0x55, UPS=1000, NB=300, P1=500)
case("backup 1000 W, all four ports 500 W", 0x55, UPS=1000, P1=500, P2=500, P3=500, P4=500)
case("backup 1000 W, port 1 AC couple -500 W", 0x56, UPS=1000, P1=-500)
case("control: port 1 off (mode 0) with 500 W in its word", 0x54, UPS=1000, P1=500)
