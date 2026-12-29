#!/usr/bin/env python3
"""XR 60: is a battery polled and decoded over RS485 when no CAN frame comes? Every frame the image's own tasks hand to their send function is logged, and
with a Modbus battery's answer (16 words, CRC) queued on the port that asked, IR 5 and 80-107 are read.   xr_485.py eg40259|eg40266 BRAND ..."""
import collections
import struct
import sys
import vlab as V
from xr_bat import BatX, REGS

SEND, RECV = 0x08036536, 0x080364B6


def crc(b):
    c = 0xFFFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = c >> 1 ^ (0xA001 if c & 1 else 0)
    return struct.pack("<H", c)


w = BatX(sys.argv[1])
send, recv = w.at(SEND, "eg40259"), w.at(RECV, "eg40259")
sent, queue = collections.Counter(), collections.defaultdict(list)
answer = [False]


def on_send(uc, a, n, u):
    port, buf, k = (uc.reg_read(r) for r in (V.UC_ARM_REG_R0, V.UC_ARM_REG_R1, V.UC_ARM_REG_R2))
    b = bytes(uc.mem_read(buf, min(k, 32)))
    sent[(port, b[:8].hex() if k <= 32 else "%d bytes" % k)] += 1
    if answer[0] and b[:2] == b"\1\3":
        r = b"\1\3\x20" + struct.pack(">16H", *(100 + i for i in range(16)))
        queue[port] += r + crc(r)


def on_recv(uc, a, n, u):
    port, out = uc.reg_read(V.UC_ARM_REG_R0), uc.reg_read(V.UC_ARM_REG_R1)
    v = 1
    if queue[port]:
        uc.mem_write(out, bytes([queue[port].pop(0)]))
        v = 0
    uc.reg_write(V.UC_ARM_REG_R0, v)
    uc.reg_write(V.UC_ARM_REG_PC, uc.reg_read(V.UC_ARM_REG_LR))


w.uc.hook_add(V.UC_HOOK_CODE, on_send, begin=send, end=send)
w.uc.hook_add(V.UC_HOOK_CODE, on_recv, begin=recv, end=recv)
w.uc.ctl_flush_tb()
print("==", w.tag(), "send %08x receive %08x" % (send, recv), "stopped", w.t.dead)
s = w.snap()
for b in [int(x) for x in sys.argv[2:]]:
    for a in (False, True):
        w.back(s)
        w.brand(b)
        sent.clear()
        queue.clear()
        answer[0] = a
        w.run(1000)
        w.w({6: 0x2000DAFA, 7: 0x2000E904, 8: w.at(0x2000E904, "eg40266")}[w.ver], 595, 2)         # the CAN task's count of 100 ms rounds without a frame: it gives up at 601
        w.run(15000)
        v = w.ir(*REGS)
        print("  brand", b, "answering" if a else "silent", "sent in 16 s:", dict(sent), "| IR 5 =", v[0], "IR 80-107 =", v[5:], flush=True)
