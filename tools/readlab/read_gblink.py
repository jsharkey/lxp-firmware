#!/usr/bin/env python3
"""
GridBOSS (IAAB-16): what IR 580-582 read when the inverter's CAN frames stop (read-only RE tool).

    REGVER_DIR=... python3 read_gblink.py

Marks the battery SOC, battery voltage and PV power in RAM, sets the link's status word to 4 and runs the image's own time-out routine 1200 times.
Control: IR 577 must go from 4 to 2 (at pass 801), as in tools/gridboss_behave.py.
"""
import readlab as L
import read_split as S
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_SP

n = L.names('eg40195')[0]
lab = L.Lab(n)
b = bytearray(lab.ram)


def put(a, v, k):
    b[a - L.RAM:a - L.RAM + k] = v.to_bytes(k, 'little')


put(0x2000b788, 77, 1)
put(0x2000b684, 532, 2)
put(0x2000b518, 4321, 4)
one=S.trace(lab,4); st=one[577]; print('IR577 source',[(hex(a),s) for _,a,s in st])
put(st[-1][1],4,st[-1][2])
ram=bytes(b)
show=lambda ram:{r:lab.read(4,r,1,ram)[0] for r in (577,580,581,582,122,123)}
print('start',show(ram))
uc=lab.uc
uc.mem_write(L.RAM,ram); prev=show(ram); k=0
uc.mem_write(L.RAM,ram)
STOP=0x08000100
for k in range(1,1201):
    uc.reg_write(UC_ARM_REG_SP,L.STACK)
    uc.reg_write(UC_ARM_REG_LR,STOP|1)
    uc.emu_start(0x08030896|1,STOP,count=200000)
    if k%100==0 or 798<=k<=803:
        cur=bytes(uc.mem_read(L.RAM,L.RAMSZ)); s=show(cur); uc.mem_write(L.RAM,cur)
        if s!=prev: print('pass',k,s); prev=s
print('end',prev)
