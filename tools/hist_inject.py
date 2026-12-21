#!/usr/bin/env python3
"""Inject synthetic fault/warning events into a factory ARM image and watch
IR 60-63 and the event history (IR 400-519, IR 1000-1119) over Modbus.

Run from the repo root (needs the private images converted under reference/,
see reference/README.md):

    python3 tools/hist_inject.py 6000xp     # ccaa-xx12xx_comm_250806.bin
    python3 tools/hist_inject.py 12000xp    # ceaa-07xx_vE_260214.bin
    python3 tools/hist_inject.py 18kpv      # FAAB-1Bxx_20240528_App.bin

The 18kPV has no Modbus history (IR 400+ and 1000+ aren't served); its mode
checks that, then drives the 18kPV's own LCD-only record writer directly.

Each step writes the source words the model's fault/warning builder
combines, lets the builder run 3 passes, then reads the registers through
the emulated dongle UART (tests/arm_sim_modbus.py ModbusDsp).  The script
asserts the behaviour documented in
docs/wiring/ARM-UART5-dongle/IR400_1119-event-history.md and exits non-zero
if any check fails.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests')]
from arm_sim import ArmSim                     # noqa: E402
from arm_sim_modbus import ModbusDsp           # noqa: E402
from unicorn import UC_HOOK_CODE               # noqa: E402

# Per model: builder (rebuilds IR 60-63 each task-loop pass), history gate
# (bit 7 arms the writers), RTC copy (sec, min, hour, day, month, year),
# source words: DSP record fault/warning, a second fault source (6000XP only),
# ARM-own fault/warning, an ARM-own fault bit that reaches IR 60/61, and the
# lowest warning bit taken from the DSP record (lower ones come from ARM code).
def run_18kpv():
    """18kPV FAAB-1Bxx: no getter or ModbusDsp harness, so call the firmware's own
    func-04 handler, HR bank serializer and fault record writer directly."""
    os.environ['LXP_FACTORY_IMAGE'] = os.path.join(ROOT, 'reference', 'FAAB-1Bxx_20240528_App.bin')
    import reg_ram_trace
    sim = reg_ram_trace.boot()
    BUF, FRAME, REPLY, OUT = 0x20005d58, 0x20004000, 0x200075b8, 0x200075c7
    IR_HANDLER, HR_BANK, WRITER = 0x0801c5a8, 0x0803ab14, 0x080211f8
    TBL, RTC, PREV, DIRTY = 0x200086ec, 0x20009684, 0x20009704, 0x20009a1c
    fails = []

    def check(name, ok):
        print(('ok   ' if ok else 'FAIL ') + name)
        if not ok:
            fails.append(name)

    def ir(start, count):
        f = bytearray(32)
        f[0xc:0x10] = bytes([start & 0xff, start >> 8, count & 0xff, count >> 8])
        sim.wbytes(FRAME, bytes(f)); sim.wbytes(REPLY, bytes(0x120))
        sim.call(IR_HANDLER, (FRAME,))
        hdr = sim.rbytes(REPLY, 0x10)
        if hdr[1] & 0x80:
            return 'exc%d' % hdr[0xe]
        b = sim.rbytes(OUT, 2 * count)
        return [b[2 * i] | b[2 * i + 1] << 8 for i in range(count)]

    # Modbus: what IR 186+ return.
    check('IR 400-405 read 0', ir(400, 6) == [0] * 6)
    check('a read ending past IR 500 gets exception 3', ir(495, 6) == 'exc3')
    check('IR 1000-1005 get exception 3', ir(1000, 6) == 'exc3')
    sim.wbytes(0x20008998, (0xBEEF).to_bytes(2, 'little'))      # HR 186's RAM
    check('IR 186 is 0 before any holding-register read', ir(186, 1) == [0])
    sim.call(HR_BANK, (0, BUF, 0))                                # what a func-03 read runs first
    check('after a holding-register read, IR 186 echoes HR 186', ir(186, 1) == [0xBEEF])
    ir(0, 2)
    check('an IR 0-185 read leaves the echo in place', ir(186, 1) == [0xBEEF])

    # LCD record writer.
    sim.wbytes(TBL, bytes(0xca)); sim.wbytes(PREV, bytes(4))

    def ev(word, sec=0):
        sim.wbytes(RTC, bytes([sec, 30, 12, 20, 12, 26]))
        sim.wbytes(DIRTY, bytes(2))
        sim.call(WRITER, (word,))
        b = sim.rbytes(TBL, 0xca)
        e = [b[10 * i:10 * i + 10] for i in range(20)]
        d = sim.rbytes(DIRTY, 2)
        return [x for x in e if any(x)], b[0xc8] | b[0xc9] << 8, (d[0] | d[1] << 8) & 0x400

    e, n, dirty = ev(1 << 5, 17)
    check('rising bit 5 writes record 0: code 5, active 1', len(e) == 1 and e[0][0] == 5 and e[0][1] == 1)
    check('record time bytes = year, month, day, hour, minute, second', e[0][2:8] == bytes([26, 12, 20, 12, 30, 17]))
    check('counter 1 and save flag (bit 10) set', n == 1 and dirty)
    e, n, dirty = ev(1 << 5)
    check('bit still on: nothing new, no save', len(e) == 1 and not dirty)
    e, n, dirty = ev(0)
    check('falling bit 5 clears the active flag (an end marker) and saves', e[0][1] == 0 and len(e) == 1 and dirty)
    ev(1 << 5); e, n, _ = ev((1 << 5) | (1 << 9))
    check('bit 9 rising while 5 stays on: record 1 (bit 5) shows active 0, '
          'because the active byte does not move with the shift', [x[0] for x in e[:2]] == [9, 5] and e[1][1] == 0)
    ev(0); ev(0); e, _, _ = ev((1 << 5) | (1 << 9) | (1 << 12))
    check('5+9+12 together: logged 12, 9, 5 newest first', [x[0] for x in e[:3]] == [12, 9, 5])
    ev(0); e, _, _ = ev(1 << 31)
    check('bit 31 is logged', e[0][0] == 31)
    ev(0)
    for k in range(22):
        ev(1 << (k % 20 + 1)); ev(0)
    e, n, _ = ev(0)
    check('depth 20, newest first', len(e) == 20 and e[0][0] == 21 % 20 + 1)
    check('counter keeps counting past 20', n > 20)
    print('FAILED: ' + ', '.join(fails) if fails else 'all checks passed')
    sys.exit(1 if fails else 0)


MODELS = {
    '6000xp': dict(img='ccaa-xx12xx_comm_250806.bin', builder=0x08013674, gate=0x200071a8,
                   rtc=0x20007168, a_fault=0x20006e0c + 0x30, a_warn=0x20006e0c + 0x34,
                   b_fault=0x20006a78 + 0xb0, c_fault=0x20007108, c_bit=25, warn_lo=9),
    '12000xp': dict(img='ceaa-07xx_vE_260214.bin', builder=0x0801a678, gate=0x2000d890,
                    rtc=0x2000d850, a_fault=0x2000ce5c + 0xd0, a_warn=0x2000ce5c + 0xd4,
                    b_fault=None, c_fault=0x2000d808, c_bit=17, warn_lo=10),
}
if len(sys.argv) == 2 and sys.argv[1] == '18kpv':
    run_18kpv()
if len(sys.argv) != 2 or sys.argv[1] not in MODELS:
    sys.exit('usage: hist_inject.py ' + '|'.join(MODELS) + '|18kpv')
M = MODELS[sys.argv[1]]
IMG = os.path.join(ROOT, 'reference', M['img'])
BUILDER, GATE, RTC = M['builder'], M['gate'], M['rtc']

sim = ArmSim(IMG)
mb = ModbusDsp(sim)
passes = [0]
sim.uc.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: passes.__setitem__(0, passes[0] + 1),
                begin=BUILDER, end=BUILDER + 1)
r32 = lambda a: int.from_bytes(sim.rbytes(a, 4), 'little')
w32 = lambda a, v: sim.wbytes(a, v.to_bytes(4, 'little'))
fails = []


def settle(k=3):
    t = passes[0] + k
    while passes[0] < t:
        mb.probe_read(4, 0, 1)


def rd(fc, start, count):
    r = mb.probe_read(fc, start, count)
    assert r[0] == 'ok', r
    return r[1]


def entries(base):
    w = rd(4, base, 120)
    return [tuple(w[i:i + 6]) for i in range(0, 120, 6) if any(w[i:i + 6])]


def words():
    w = rd(4, 60, 4)
    return w[1] << 16 | w[0], w[3] << 16 | w[2]


def check(name, ok):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok:
        fails.append(name)


def clock(sec, minute=30, hour=12, day=20, month=12, year=26):
    sim.wbytes(RTC, bytes([sec, minute, hour, day, month, year]))


def codes(base):
    return [e[3] for e in entries(base)]


# Boot until the writers are armed.
for _ in range(200):
    if r32(GATE) & 0x80:
        break
    settle(5)
print(f'history armed after {passes[0]} builder passes')
fault0 = len(entries(400))
warn0 = codes(1000)
print(f'boot: fault log {fault0} entries, warning log codes {warn0}, words {words()}')

# 1. A fault bit is shown live and logged once, on its rising edge.
clock(17)
w32(M['a_fault'], 1 << 5); settle()
f, _ = words()
check('fault bit 5 appears in IR 60/61 while its source is set', f & (1 << 5))
e = entries(400)
check('one fault entry logged on the rising edge', len(e) == fault0 + 1 and e[0][3] == 5)
check('entry time words equal HR 12-14 at that moment', e[0][:3] == tuple(rd(3, 12, 3)))
check('entry time = 2026-12-20 12:30:17 (HR 12 lo=year hi=month, 13 lo=day hi=hour, 14 lo=min hi=sec)',
      e[0][:3] == (12 << 8 | 26, 12 << 8 | 20, 17 << 8 | 30))
check('entry words 4 and 5 are 0', e[0][4:] == (0, 0))
settle()
check('still on: no second entry', len(entries(400)) == fault0 + 1)

# 2. Clearing the source clears the word at once and logs nothing.
w32(M['a_fault'], 0); settle()
check('fault word clears with its source (no latch)', not words()[0] & (1 << 5))
check('clearing logs no end-of-event entry', len(entries(400)) == fault0 + 1)

# 3. Re-asserting logs again.
w32(M['a_fault'], 1 << 5); settle(); w32(M['a_fault'], 0); settle()
check('re-asserted bit 5 logs a new entry', codes(400)[:2] == [5, 5])

# 4. Simultaneous bits: one entry each, low bit first, so the highest is newest.
w32(M['a_fault'], (1 << 5) | (1 << 9) | (1 << 12)); settle(); w32(M['a_fault'], 0); settle()
check('bits 5+9+12 together log 12, 9, 5 (newest first)', codes(400)[:3] == [12, 9, 5])

# 5. Bit 31 shows in IR 61 but is never logged; bit 0 of source A is masked.
n = len(entries(400))
w32(M['a_fault'], 1 << 31); settle()
check('fault bit 31 is in IR 61', words()[0] & (1 << 31))
check('fault bit 31 is not logged', len(entries(400)) == n)
w32(M['a_fault'], 1); settle()
check('source A bit 0 is masked out of the fault word', not words()[0] & 1)
w32(M['a_fault'], 0); settle()

# 6. Other sources feed the same word and the same log.
if M['b_fault']:
    w32(M['b_fault'], 1 << 3); settle(); w32(M['b_fault'], 0); settle()
    check('source B fault bit 3 is logged', codes(400)[0] == 3)
cb = M['c_bit']
w32(M['c_fault'], 1 << cb); settle()
check(f'ARM-own fault bit {cb} reaches IR 60/61', words()[0] & (1 << cb))
w32(M['c_fault'], 0); settle()
check(f'ARM-own fault bit {cb} is logged', codes(400)[0] == cb)

# 7. Warnings behave the same, in their own log.
lo = M['warn_lo']
w32(M['a_warn'], 1 << (lo - 1)); settle()
check(f'DSP warning bit {lo - 1} is masked (bits below {lo} come from ARM code)',
      not words()[1] & (1 << (lo - 1)))
w32(M['a_warn'], 1 << 12); settle()
check('warning bit 12 appears in IR 62/63', words()[1] & (1 << 12))
check('warning bit 12 is logged in IR 1000+', codes(1000)[0] == 12)
w32(M['a_warn'], 0); settle()
check('warning word clears with its source', not words()[1] & (1 << 12))

# 8. Depth: 20 entries, oldest dropped.
for k in range(22):
    clock(k % 60)
    w32(M['a_fault'], 1 << (k % 20 + 1)); settle(); w32(M['a_fault'], 0); settle()
c = codes(400)
check('fault log holds exactly 20 entries after 22 more events', len(c) == 20)
check('newest first: entry 0 is the last event', c[0] == (21 % 20 + 1) and c[1] == (20 % 20 + 1))

print(f'\nIR 0 during the run: {rd(4, 0, 1)[0]:#04x}')
print('FAILED: ' + ', '.join(fails) if fails else 'all checks passed')
sys.exit(1 if fails else 0)
