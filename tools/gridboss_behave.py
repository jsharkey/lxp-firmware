#!/usr/bin/env python3
"""Behaviour test for the GridBOSS App (IAAB): run it with seeded inputs and check the registers it serves.

The App runs once from reset under tools/arm_sim.py, and every case
starts from that snapshot. Inputs are the RAM words the sampler, the inverter link or a relay
condition would fill, or real frames; results are read through the App's own Modbus dispatcher, and
from the output pins. Function and RAM addresses are listed per version (App 0x13, 0x14, 0x16).

What this can't show: the analogue side (which terminal a sensor or an output pin goes to), what a
real inverter sends, and anything that needs the RTOS to schedule more than one task.

    tools/gridboss_behave.py [images or a directory] [--all] [--only NAME]

Prints ok or DIFF for each claim and exits 1 if any differs.
"""
import argparse
import glob
import hashlib
import math
import os
import struct
import sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
from arm_sim import ArmSim                                                          # noqa: E402
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ                                                 # noqa: E402
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0           # noqa: E402

DEFAULT_IMAGES = os.environ.get('GRIDBOSS_IMAGES', '.')

# md5 of the flat image -> App version
VERSIONS = {
    'd6759cc603b2635b8b1edfe0e2419fe4': '16',
    '3413cba8a673b4df30b6d77f6a831e36': '14',
    'e00863f520926cb2fe567966a1d627a3': '13',
}

# version: (functions, RAM, (dispatcher, reply buffer, factory defaults))
SYM = {
    '16': (dict(opened=0x080275A8, select=0x08027618, bits=0x080279C0, isr=0x0802802C, signal=0x0802D92C,
              pll=0x0802DF54, sample=0x0802E6DC, canset=0x080301BC, canrx=0x080303E8, cantimeout=0x08030896,
              gen=0x080335D4, accouple=0x08034A74, volt=0x08035268, freq=0x08035A68, reconnect=0x08036160,
              fg=0x080364B0, fgen=0x080366E0, rms=0x08036A60, ocp=0x080387A8, portbits=0x08038FB8,
              busbar=0x080396C4, task=0x08039FFC, loads=0x0801AA60, waitflag=0x0801D294),
         dict(src=0x2000B7AC, grid_lost=0x200000BE, gen_lost=0x200000BF, grid_volt_bad=0x2000B797,
              grid_freq_bad=0x2000B798, switching=0x2000B791, gen_bad=0x2000B799, no_grid=0x2000B78F,
              no_gen=0x2000B790, warm=0x2000B79D, link=0x2000B7B0, locked_grid=0x2000B789, locked_gen=0x2000B78A,
              upd_step=0x2000B7A3, test=0x2000B76B, manual=0x2000B77A, started=0x2000B77F, open_all=0x2000B7AE,
              phase=0x2000B5E4, ncyc=0x200000AE, is60_grid=0x200000A6, is60_gen=0x200000A8, known_grid=0x2000B67E,
              known_gen=0x2000B680, vavg=0x2000B6B8, vgrid=0x2000B6BA, vgen=0x2000B6BC, vups=0x2000B6BE,
              vg_l1=0x2000B6C0, vg_l2=0x2000B6C2, fgrid=0x2000B6FE, fgen=0x2000B700, samp_grid=0x2000B686,
              samp_gen=0x2000B688, adc=0x2000B0AC, sample_phase=0x2000B76E, i_grid=0x2000B6CC, i_nb=0x2000B6D0,
              i_gen=0x2000B6D4, i_ups=0x2000B6D8, i_p1=0x2000B6DC, pgrid1=0x2000B3D8, inv_i=0x2000B6F6,
              fault=0x2000B154, fault2=0x2000B14C, st577=0x2000B17C, st2=0x2000AE28, waits=0x2000B598,
              busbar=0x2000B308, ac_req=0x2000B524, sl_req=0x2000B520, set0=0x2000A3E8, setB=0x2000A4E8,
              flags=0x2000B59C, relbits=0x2000B5A0, reasons=0x2000B7C1, gen_ctl=0x2000B5A8, change=0x2000B795,
              timer=0x200000B4),
         (0x0800E5DC, 0x20009FB8, 0x0801C7C8)),
    '14': (dict(opened=0x08025DEC, select=0x08025E5C, bits=0x08026204, isr=0x08026870, signal=0x0802C184,
              pll=0x0802C7AC, sample=0x0802CF58, canset=0x0802EA38, canrx=0x0802EC58, cantimeout=0x0802F0D0,
              gen=0x080335D4, accouple=0x08034A74, volt=0x08035268, freq=0x08035A68, reconnect=0x08036160,
              fg=0x080364B0, fgen=0x080366E0, rms=0x08036A60, ocp=0x080387A8, portbits=0x08038FB8,
              busbar=0x080396C4, task=0x08039FFC, loads=0x08019678, waitflag=0x0800C950),
         dict(src=0x20008183, grid_lost=0x20000082, gen_lost=0x20000083, grid_volt_bad=0x2000816D,
              grid_freq_bad=0x2000816E, switching=0x20008167, gen_bad=0x2000816F, no_grid=0x20008165,
              no_gen=0x20008166, warm=0x20008173, link=0x20008187, locked_grid=0x2000815F, locked_gen=0x20008160,
              upd_step=0x20008179, test=0x20008141, manual=0x20008150, started=0x20008155, open_all=0x20008185,
              phase=0x20007FBA, ncyc=0x20000072, is60_grid=0x2000006A, is60_gen=0x2000006C, known_grid=0x20008052,
              known_gen=0x20008054, vavg=0x2000808C, vgrid=0x2000808E, vgen=0x20008090, vups=0x20008092,
              vg_l1=0x20008094, vg_l2=0x20008096, fgrid=0x200080D2, fgen=0x200080D4, samp_grid=0x2000805A,
              samp_gen=0x2000805C, adc=0x20007A8C, sample_phase=0x20008144, i_grid=0x200080A0, i_nb=0x200080A4,
              i_gen=0x200080A8, i_ups=0x200080AC, i_p1=0x200080B0, pgrid1=0x20007DB0, inv_i=0x200080CA,
              fault=0x20007B34, fault2=0x20007B2C, st577=0x20007B5C, st2=0x200078F0, waits=0x20007F70,
              busbar=0x20007CE0, ac_req=0x20007EFC, sl_req=0x20007EF8, set0=0x20006EB0, setB=0x20006FB0,
              flags=0x20007F74, relbits=0x20007F78, reasons=0x2000819A, gen_ctl=0x20007F80, change=0x2000816B,
              timer=0x20000078),
         (0x0800E840, 0x20006B80, 0x0801B3C8)),
    '13': (dict(opened=0x08025C74, select=0x08025CE4, bits=0x08025FB0, isr=0x080265AC, signal=0x0802BF18,
              pll=0x0802C514, sample=0x0802CCC8, canset=0x0802E7A8, canrx=0x0802E9C8, cantimeout=0x0802EE3C,
              gen=0x080335D4, accouple=0x080348EC, volt=0x080350C8, freq=0x08035894, fg=0x0803626A,
              fgen=0x0803649C, rms=0x08036814, ocp=0x0803848C, portbits=0x08038BF4, busbar=0x080390EC,
              task=0x08039D88, loads=0x08019558, waitflag=0x0800C950),
         dict(src=0x20008179, grid_lost=0x20000082, gen_lost=0x20000083, grid_volt_bad=0x20008163,
              grid_freq_bad=0x20008164, switching=0x2000815D, gen_bad=0x20008165, no_grid=0x2000815B,
              no_gen=0x2000815C, warm=0x20008169, link=0x2000817D, locked_grid=0x20008155, locked_gen=0x20008156,
              upd_step=0x2000816F, test=0x20008137, manual=0x20008146, started=0x2000814B, open_all=0x2000817B,
              phase=0x20007FAE, ncyc=0x20000072, is60_grid=0x2000006A, is60_gen=0x2000006C, known_grid=0x20008046,
              known_gen=0x20008048, vavg=0x20008080, vgrid=0x20008082, vgen=0x20008084, vups=0x20008086,
              vg_l1=0x20008088, vg_l2=0x2000808A, fgrid=0x200080C6, fgen=0x200080C8, samp_grid=0x2000804E,
              samp_gen=0x20008050, adc=0x20007A8C, sample_phase=0x2000813A, i_grid=0x20008094, i_nb=0x20008098,
              i_gen=0x2000809C, i_ups=0x200080A0, i_p1=0x200080A4, pgrid1=0x20007DA8, inv_i=0x200080BE,
              fault=0x20007B34, fault2=0x20007B2C, st577=0x20007B5C, st2=0x200078F0, waits=0x20007F68,
              busbar=0x20007CDC, ac_req=0x20007EF4, sl_req=0x20007EF0, set0=0x20006EB0, setB=0x20006FB0,
              flags=0x20007F6C, relbits=0x20007FFA, reasons=0x20008190, gen_ctl=0x20007F74, change=0x20008161,
              timer=0x20000078),
         (0x0800E840, 0x20006B80, 0x0801B254)),
}


# HR this unit serves from the settings block it shares with the inverters, and nothing here acts on
INHERITED = [r for a, b in (
    (16, 16), (22, 23), (25, 28), (54, 67), (74, 75), (82, 83), (90, 109), (112, 119), (121, 122),
    (124, 131), (134, 136), (144, 144), (158, 160), (169, 169), (176, 176), (180, 193), (201, 202),
    (204, 204), (206, 208), (213, 223), (319, 319)) for r in range(a, b + 1)]


class GridBoss:
    """One booted App. Names are the entries of SYM; 'name+2' is an offset."""

    def __init__(self, ver, path):
        self.v = ver
        self.F, self.S, (self.disp, self.reply, dflt) = SYM[ver]
        self.sim = ArmSim(path)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except RuntimeError:
            pass                                    # it stops in the scheduler, which is enough
        self.sim.call(dflt)                         # factory defaults
        self.off = 1 if ver == '13' else 0          # App 0x13 serves IR 555+ one register later
        # a healthy unit: US rules, 240 V, both sources good, no waits, link fresh
        self.w('set0+2', 8)
        self.run('loads', 0, 1, 0)
        self.w('started', 1)
        for n in ('grid_lost', 'gen_lost', 'no_grid', 'no_gen', 'switching', 'gen_bad',
                  'grid_volt_bad', 'grid_freq_bad'):
            self.w(n, 0)
        for n in ('waits', 'st577', 'st2'):
            self.w(n, 0, 2)
        self.w('flags', 4, 2)
        if ver == '13':                             # its over-current check first wants volts on the legs
            for a in (0x2000808C, 0x2000808E, 0x20008090, 0x20008092):
                self.w(a, 1200, 2)
        self.base = self.sim.snapshot()

    def reset(self, snap=None):
        self.sim.restore(snap or self.base)

    def _a(self, n):
        if isinstance(n, int):
            return n
        n, _, o = n.partition('+')
        return self.S[n] + int(o or 0)

    def w(self, n, val, size=1):
        self.sim.wbytes(self._a(n), (val & ((1 << 8 * size) - 1)).to_bytes(size, 'little'))

    def r(self, n, size=1):
        return int.from_bytes(self.sim.rbytes(self._a(n), size), 'little')

    def run(self, fn, *args, n=1):
        for _ in range(n):
            out = self.sim.call(self.F[fn], args)
        return out

    def frame(self, func, reg, val=1):
        """One Modbus request through the App's own dispatcher."""
        self.sim.wbytes(self.reply, b'\xee' * 0x140)
        q = bytes([0, func]) + bytes(10) + struct.pack('<HH', reg, val) + bytes(2)
        self.sim.wbytes(0x2000E000, q)
        self.sim.call(self.disp, (0x2000E000, len(q), 0), count=600_000)
        r = self.sim.rbytes(self.reply, 0x140)
        return None if r[1] & 0x80 else struct.unpack_from('<H', r, 15)[0]

    def ir(self, reg):
        return self.frame(4, reg + (self.off if reg >= 555 else 0))

    def hr(self, reg):
        return self.frame(3, reg)

    def wr(self, reg, val):
        return self.frame(6, reg, val) is not None

    def can(self, handler, ident, data):
        self.sim.wbytes(0x2000E100, bytes(data) + bytes(8 - len(data)))
        self.run(handler, ident, 0x2000E100)

    def task(self, n):
        """n passes (10 ms each) of the measuring task: its wait call returns at once."""
        uc, left = self.sim.uc, [n]

        def hook(uc, addr, size, ud):
            if left[0] < 0:
                uc.emu_stop()
                return
            left[0] -= 1
            uc.reg_write(UC_ARM_REG_R0, 1)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)
        h = uc.hook_add(UC_HOOK_CODE, hook, None, self.F['waitflag'], self.F['waitflag'])
        self.sim.call(self.F['task'], count=40_000_000)
        uc.hook_del(h)

    def words(self):
        """Rebuild IR 578/579/584: two functions gather the bits, the next sample copies them out."""
        self.run('bits')
        self.run('portbits')
        self.run('isr')

    def pins(self):
        return ''.join(str(self.sim.get_output(p)) for p in PINS)


PINS = ('PE11', 'PE13', 'PE8', 'PE7', 'PE15', 'PE14')       # grid, generator, ports 1-4
results = []


def eq(ver, name, got, want):
    ok = got == want
    results.append(ok)
    print('%-4s 0x%s  %s%s' % ('ok' if ok else 'DIFF', ver, name, '' if ok else '\n       got  %r\n       want %r' % (got, want)))


# ---------------------------------------------------------------- source, signal, clock

def check_source(g):
    def sel(**k):
        g.reset()
        g.w('gen_ctl+1', 0)
        for a, b in k.items():
            g.w('gen_ctl+1' if a == 'stop' else a, b)
        g.run('select')
        g.words()
        return g.ir(126), g.ir(572), g.ir(578) & 3
    one, two = (1, 1, 1), (2, 2, 2)
    eq(g.v, 'IR 126/572/578 b0-1: 1 = grid, 2 = generator, for each way the grid can fail',
       [sel(), sel(grid_lost=1), sel(grid_volt_bad=1), sel(grid_freq_bad=1)], [one, two, two, two])
    eq(g.v, 'IR 126 stays 1 without a usable generator, or when only the generator is lost',
       [sel(grid_lost=1, gen_bad=1), sel(grid_lost=1, gen_lost=1), sel(grid_lost=1, stop=0x10), sel(gen_lost=1)],
       [one] * 4)


def check_signal(g):
    def wave(v, k):
        g.w('samp_grid', round(v * 14.142 * math.sin(2 * math.pi * k / 320)), 2)
        g.run('signal')
    g.reset()
    for k in range(4600):
        wave(240, k)
    good, out = g.sim.snapshot(), []
    out.append(g.ir(568))
    for v in (0, 70, 100):
        g.reset(good)
        for k in range(320):
            wave(v, 4600 + k)
        out.append(g.ir(568))
    eq(g.v, 'IR 568 (no grid voltage): 0 at 240 and 100 V, 1 within a cycle at 0 and 70 V', out, [0, 1, 1, 0])
    out = []
    for v in (240, 60):
        g.reset()
        g.w('grid_lost', 1)
        k = 0
        while g.r('grid_lost') and k < 5000:
            wave(v, k)
            k += 1
        out.append(k)
    eq(g.v, 'IR 568 clears after 4105 samples (12.8 cycles) at 240 V, not at 60 V', out, [4105, 5000])


def check_freq_known(g):
    def known(f):
        g.reset()
        g.w('fgrid', f, 2)
        g.w('fgen', f, 2)
        g.w('warm', 1)
        g.run('fg', n=11)
        g.run('fgen', n=11)
        return [g.ir(r) for r in (570, 574, 591, 571, 575, 592)]
    n50, n60, no = [1, 0, 384] * 2, [1, 1, 320] * 2, [0, 1, 320] * 2
    eq(g.v, 'IR 570/571, 574/575, 591/592: known and 50 Hz for 46.01-53.99, 60 Hz for 56.01-63.99, else unknown',
       [known(f) for f in (4600, 4601, 5399, 5400, 5600, 5601, 6000, 6399, 6400)],
       [no, n50, n50, no, no, n60, n60, n60, no])


def check_lock(g):
    def lock(which, freq, secs):
        g.reset()
        src = 1 if which == 'grid' else 2
        per = 320 if freq > 55 else 384
        for n, v, s in (('known_' + which, 1, 2), ('is60_' + which, int(per == 320), 2), ('ncyc', per, 2),
                        ('src', src, 1), ('open_all', 0, 1), ('warm', 1, 1), ('grid_lost', src - 1, 1),
                        ('change', 0, 1), ('relbits', 0, 1), ('gen_ctl+1', 0, 1)):
            g.w(n, v, s)
        t = 0.0
        early = None
        while t < secs:
            g.w('phase', (g.r('phase', 2) + 1) % per, 2)
            t += g.r('timer', 2) / 120e6
            g.w('samp_' + which, int(3394 * math.sin(2 * math.pi * freq * t + 1)), 2)
            g.run('pll')
            if early is None and t > 1:
                early = g.ir(567)
        g.words()
        w = g.ir(578)
        return early, g.ir(567), w >> 4 & 1, w >> 5 & 1, round(120e6 / (g.ir(590) * g.ir(593)), 1)
    eq(g.v, 'IR 567 goes to 1 when locked to the grid; IR 578 b4/b5; frequency = 120 MHz / (IR 590 x IR 593)',
       lock('grid', 59.5, 4.3), (0, 1, 1, 1, 59.5))
    eq(g.v, 'IR 567 stays 0 when locked to the generator, IR 578 b4 = 1',
       lock('gen', 60, 4.3), (0, 0, 1, 1, 60.0))


# ---------------------------------------------------------------- relays

def check_relays(g):
    cyc = lambda n=2: g.run('isr', n=320 * n)

    def state():
        g.words()
        w, p = g.ir(578), g.ir(579)
        cmd = '%d%d' % (w >> 10 & 1, w >> 11 & 1) + ''.join(str(p >> k & 1) for k in range(4))
        return cmd, g.pins(), g.ir(584) == p, [g.ir(r) for r in range(500, 506)], ['%x' % g.ir(r) for r in range(514, 520)]
    g.reset()
    cyc()
    eq(g.v, 'nothing closes while the clock is not locked', state(), ('000000', '000000', True, [0] * 6, ['0'] * 6))
    for n, v, s in (('locked_grid', 1, 1), ('vups', 0, 2), ('change', 0, 1), ('relbits', 0, 1)):
        g.w(n, v, s)
    cyc()
    eq(g.v, 'locked: grid relay closes, IR 504 +1, IR 578 b10 = pin PE11; the unused relay keeps reason 0x0204',
       state(), ('100000', '100000', True, [0, 0, 0, 0, 1, 0], ['0', '0', '0', '0', '0', '204']))
    closed = g.sim.snapshot()

    def grid(*seeds):
        g.reset(closed)
        for s in seeds:
            g.w(*s)
        cyc()
        s = state()
        return s[0][0], s[4][4]
    eq(g.v, 'IR 518 grid relay reasons: 1 no source, 3/4 inverter, 5 shutdown, 7/8 over-current, 11 manual, 12 test',
       [grid(('grid_volt_bad', 1)), grid(('grid_lost', 1), ('gen_lost', 1)), grid(('link', 1), ('st577', 1, 2)),
        grid(('link', 1), ('st577', 4, 2)), grid(('st2', 0x400, 2)), grid(('fault+4', 0x40)), grid(('fault+4', 0x80)),
        grid(('fault2+4', 0x40)), grid(('manual', 1)), grid(('test', 2))],
       [('0', x) for x in ('104', '104', '304', '404', '504', '704', '804', '701', 'b03', 'c03')])
    eq(g.v, 'generator and backup over-current do not open the grid relay',
       [grid(('fault+5', 1)), grid(('fault+5', 2))], [('1', '0')] * 2)

    def ports(mode, req, *seeds):
        g.reset(closed)
        g.w('setB+178', mode)
        g.w('sl_req' if mode == 0x55 else 'ac_req', req)
        cyc()
        first = state()
        for s in seeds:
            g.w(*s)
        cyc()
        s = state()
        same = len(set(s[4][:4])) == 1
        return first[0][2:], s[0][2:], s[1][2:], s[3][:4] == [1] * 4, s[4][0] if same else s[4][:4]
    sl = lambda *s: ports(0x55, 15, *s)
    ac = lambda *s: ports(0xAA, 0xF0, *s)
    opened = lambda code: ('1111', '0000', '0000', True, code)
    eq(g.v, 'IR 514-517 smart load reasons: 13 not wanted, 5 port unused, 10 fault or update, 11 manual, 12 test',
       [sl(('sl_req', 0)), sl(('setB+178', 0)), sl(('upd_step', 1)), sl(('fault+5', 0x3C)), sl(('fault2+5', 0x3C)),
        sl(('manual', 1)), sl(('test', 1))], [opened(x) for x in ('d04', '506', 'a02', 'a02', 'a01', 'b03', 'c03')])
    dead = (('grid_lost', 1), ('gen_lost', 1))
    eq(g.v, 'IR 514-517 AC couple reasons: 14 not wanted, 16 no source, 9 inverter refuses',
       [ac(('ac_req', 0)), ac(*dead), ac(*dead, ('ac_req', 0xFF), ('st577', 0x14, 2))],
       [opened(x) for x in ('e04', '1005', '904')])
    eq(g.v, 'AC couple stays closed off-grid while the inverters allow it',
       ac(*dead, ('ac_req', 0xFF), ('st577', 4, 2)), ('1111', '1111', '1111', True, '0'))


def check_takeover(g):
    g.reset()
    for n, v in (('vups', 0), ('change', 0), ('relbits', 0), ('gen_ctl+1', 0), ('warm', 1), ('locked_grid', 1)):
        g.w(n, v)
    g.run('isr', n=640)
    first = g.pins()
    g.w('grid_volt_bad', 1)
    g.run('isr', n=640)
    open_both = g.pins(), '%x' % g.ir(518)
    g.w('locked_grid', 0)
    g.w('locked_gen', 1)
    g.run('isr', n=640)
    g.words()
    eq(g.v, 'grid out of limits with a good generator: grid relay opens (0x0204), then the generator relay closes',
       (first, open_both, g.pins(), g.ir(578) >> 10 & 3, g.ir(504), g.ir(505), g.ir(126)),
       ('100000', ('000000', '204'), '010000', 2, 1, 1, 2))
    g.w('fault+5', 1)
    g.run('isr', n=640)
    eq(g.v, 'IR 519 = 0x0604: generator over-current opens the generator relay', (g.pins(), '%x' % g.ir(519)), ('000000', '604'))


def check_manual(g):
    out = []
    for reg in (4501, 4502, 4503, 4504, 4505, 4506):
        g.reset()
        refused = not g.wr(reg, 1)
        g.wr(4500, 1)
        g.wr(reg, 1)
        g.run('isr', n=700)
        out.append((refused, g.pins(), [g.hr(r) for r in range(4501, 4507)].index(1), g.ir((504, 505, 500, 501, 502, 503)[reg - 4501])))
    eq(g.v, 'HR 4501-4506 need HR 4500, drive the same six pins, and count one closing',
       out, [(True, ''.join('1' if k == n else '0' for k in range(6)), n, 1) for n in range(6)])
    out = []
    for reg in (4508, 4509):
        g.reset()
        g.wr(4500, 1)
        g.wr(reg, 1)
        g.run('gen')
        g.words()
        out.append((g.sim.get_output('PE1'), g.sim.get_output('PD6'), g.hr(4508), g.hr(4509)))
    eq(g.v, 'HR 4508 = PE1, HR 4509 = PD6', out, [(1, 0, 1, 0), (0, 1, 0, 1)])
    out = []
    for v in (1, 2):
        g.reset()
        g.wr(18, 1)
        g.wr(170, v)
        g.run('isr', n=700)
        g.run('gen')
        out.append((g.pins(), g.sim.get_output('PE1'), g.sim.get_output('PD6')))
    eq(g.v, 'factory test (HR 18 = 1): HR 170 bit 0 = grid relay and PE1, bit 1 = generator relay and PD6',
       out, [('100000', 1, 0), ('010000', 0, 1)])


def check_overcurrent(g):
    rows = (('i_grid', 2200, 510, 0x40), ('i_nb', 2200, 512, 0x80), ('i_gen', 1375, 511, 0x100), ('i_ups', 2200, 513, 0x200),
            ('i_p1', 1375, 506, 0x400), ('i_p1+4', 800, 507, 0x800), ('i_p1+8', 660, 508, 0x1000), ('i_p1+12', 660, 509, 0x2000))
    out = []
    for n, lim, reg, bit in rows:
        g.reset()
        for a in ('vg_l1', 'vg_l2'):
            g.w(a, 1200, 2)
        g.w(n, lim + 1, 2)
        g.run('ocp', n=18749)
        a = g.r('fault+4', 2)
        g.run('ocp')
        out.append((a, g.r('fault+4', 2), [r for r in range(506, 514) if g.ir(r) == 1]))
    eq(g.v, 'IR 506-513 trip counters: 137.5/80/66/66 A ports, 220 A grid, 137.5 A generator, 220 A others',
       out, [(0, bit, [reg]) for _, _, reg, bit in rows])
    g.reset()
    for a in ('vg_l1', 'vg_l2'):
        g.w(a, 1200, 2)
    g.w('i_grid', 2200, 2)
    g.run('ocp', n=19000)
    a = g.ir(510)
    g.w('i_grid', 3000, 2)
    g.run('ocp', n=18750)
    b = g.ir(510)
    g.w('i_grid', 0, 2)
    g.run('ocp', n=3750)
    c = g.r('fault+4', 2), g.ir(510)
    eq(g.v, 'exactly at the limit nothing trips; the count stays when the fault clears', (a, b, c), (0, 1, (0, 1)))


def check_peaks(g):
    g.reset()
    g.w('sample_phase', 0)
    amp = lambda rms: round(rms * 14.142 / 1.43335)

    def leg(l1, l2):
        for d in (l1, l2):
            for k in range(14):
                g.w('adc+%d' % (2 * k), 0x77F + (d if k == 1 else 0), 2)
            g.run('sample')
        return [g.ir(r) for r in range(560, 564)]
    out = [leg(amp(120), amp(120)), leg(amp(120), amp(100)), leg(amp(120), amp(120)), leg(amp(130), amp(118))]
    near = lambda a, b: all(abs(x - y) <= 3 for x, y in zip(a, b))
    want = ([1697, 0, 1697, 1697], [1697, 0, 1697, 1697], [1697, 0, 1697, 1697], [1697, 0, 1838, 1697])
    eq(g.v, 'IR 562/563 highest sample of each leg, IR 560/561 legs at the largest difference: 0.1 V, peak not RMS, held',
       [near(a, b) for a, b in zip(out, want)] if all(map(near, out, want)) else out, [True] * 4)


# ---------------------------------------------------------------- grid protection

def check_protection(g):
    def volt(v, l1=None, n=2200):
        g.reset()
        for a, x in (('vgrid', v), ('vg_l1', v // 2 if l1 is None else l1), ('vg_l2', v // 2)):
            g.w(a, x, 2)
        for k in range(1, n + 1):
            g.run('volt')
            if g.r('grid_volt_bad'):
                return k
    eq(g.v, 'HR 29-40 trip here: passes of 10 ms until W017 at each voltage',
       [volt(v) for v in (2400, 2120, 2111, 1199, 2639, 2641, 2881)], [None, None, 2101, 201, None, 1301, 17])
    eq(g.v, 'each leg also trips below half the limit - 10 V (95.6 V)', [volt(2400, 940), volt(2400, 960)], [2101, None])

    def freq(f):
        g.reset()
        g.w('fgrid', f, 2)
        for k in range(1, 100):
            g.run('freq')
            if g.r('grid_freq_bad'):
                return k
    eq(g.v, 'HR 46-53 trip here (W018)', [freq(f) for f in (6000, 5651, 5649, 6199, 6201)], [None, None, 17, None, 17])
    g.reset()
    g.wr(44, 50)
    g.wr(45, 60)
    base = g.base
    g.base = g.sim.snapshot()
    eq(g.v, 'HR 42/43 with HR 44/45 as written', [freq(5851), freq(5849), freq(6119), freq(6121)], [None, 51, None, 61])
    g.base = base

    def back(v, b15):
        g.reset()
        for a, x, s in (('set0+1', 0x80 * b15, 1), ('grid_volt_bad', 1, 1), ('fault+2', 2, 1), ('vgrid', v, 2),
                        ('vg_l1', v // 2, 2), ('vg_l2', v // 2, 2), ('vavg', 2400, 2)):
            g.w(a, x, s)
        for k in range(1, 201):
            g.run('volt')
            if not g.r('grid_volt_bad'):
                return k
    vs = (2100, 2120, 2220, 2530, 2545, 2645)
    eq(g.v, 'return after 101 passes inside the first limits; HR 0 bit 15 = 1 wants 10 V more margin',
       [[back(v, b) for v in vs] for b in (0, 1)], [[None, 101, 101, 101, 101, None], [None, None, 101, 101, None, None]])


def check_average(g):
    out = []
    for v in (2630, 2650):
        g.reset()
        g.wr(30, 2800)
        for a, x in (('vgrid', v), ('vg_l1', v // 2), ('vg_l2', v // 2)):
            g.w(a, x, 2)
        g.run('volt', n=301)
        a = g.ir(573)
        g.run('volt', n=19498)
        b = g.r('grid_volt_bad')
        g.run('volt', n=2)
        out.append((a, b, g.r('grid_volt_bad'), g.ir(573)))
    eq(g.v, 'IR 573 climbs from 0 for 198 s after a start; HR 41 (264.0 V) trips on that average',
       out, [(39, 0, 0, 2630), (40, 0, 1, 2650)])


def check_rules(g):
    regs = (29, 30, 33, 34, 37, 38, 42, 43, 46, 47, 50, 51)
    want = {
        (0, 0): (2112, 2640, 1200, 2880, 1200, 2880, 5850, 6120, 5650, 6200, 5650, 6200),
        (1, 0): (2112, 2640, 240, 2880, 240, 2880, 5700, 6300, 5000, 6500, 5000, 6500),
        (2, 0): (2112, 2640, 1200, 2880, 1080, 2980, 5850, 6120, 5650, 6200, 5600, 6400),
        (3, 0): (2112, 2640, 1440, 2880, 1080, 2880, 5920, 6050, 5750, 6150, 5750, 6150),
        (4, 0): (2112, 2640, 240, 2880, 240, 2880, 5700, 6300, 5000, 6500, 5000, 6500),
        (0, 1): (1830, 2288, 1040, 2496, 1040, 2496, 5850, 6120, 5650, 6200, 5650, 6200)}
    got = {}
    for rule, ty in want:
        g.reset()
        g.run('loads', rule, 1, ty)
        got[rule, ty] = tuple(g.hr(r) for r in regs)
    eq(g.v, 'the limits each grid rule and voltage type loads (HR 203 / HR 205)', got, want)
    g.reset()
    eq(g.v, 'HR 203 takes 0, 1, 2, 5, 6 and HR 205 takes 0, 1',
       ([v for v in range(9) if g.wr(203, v)], [v for v in range(4) if g.wr(205, v)]), ([0, 1, 2, 5, 6], [0, 1]))


def check_reconnect(g):
    g.reset()
    eq(g.v, 'HR 24 write is accepted and reads back', (g.wr(24, 60), g.hr(24)), (True, 60))
    if 'reconnect' in g.F:                          # App 0x13 has no reader of HR 24
        g.w('relbits', 2)
        k = 0
        while k < 7000 and not g.r('flags', 2) & 0x10:
            g.run('reconnect')
            k += 1
        eq(g.v, 'HR 24 = 60: 6000 passes of 10 ms before the relays may close', k, 6000)


# ---------------------------------------------------------------- busbar, inverter link, generator

def check_busbar(g):
    unit = 10 if g.v == '13' else 1                 # App 0x13 takes HR 321 in 0.1 A
    cases = (dict(i_grid=2000, pgrid1=24000), dict(i_grid=2000, pgrid1=-24000), dict(inv_i=20000), dict(inv_i=19100),
             dict(inv_i=20000, i_grid=1000, pgrid1=24000), dict(i_ups=2000))
    out = []
    for b in (0, 1):
        row = []
        for c in cases:
            g.reset()
            g.wr(321, 240 * unit)
            g.wr(2101, b)
            for a, x in c.items():
                g.w(a, x, 4 if a == 'pgrid1' else 2)
            g.run('busbar', n=1400 if b else 2800)
            g.words()
            row.append((g.ir(578) >> 8 & 1, g.r('fault+4') >> 5 & 1))
        out.append(row)
    n, y = (0, 0), (1, 1)
    eq(g.v, 'HR 2101 b0 = 1: IR 578 b8 and fault bit 5 on current fed toward the grid above 80% of HR 321, not on import',
       out[1], [n, y, y, n, n, n])
    # Bit 0 off: App 0x13 sums its own loads instead; later versions do nothing.
    eq(g.v, 'HR 2101 b0 = 0: only App 0x13 still trips, on its own loads', [x[0] for x in out[0]][1:],
       [0, 0, 0, 0, 1] if g.v == '13' else [0] * 5)
    if g.v != '13':
        g.reset()
        g.wr(321, 240)
        g.wr(2101, 1)
        g.w('inv_i', 20000, 2)
        seen = []
        for _ in range(2800):
            g.run('busbar')
            v = g.r('busbar', 2)
            if not seen or seen[-1] != v:
                seen.append(v)
        eq(g.v, 'IR 599: 0, then 4 (first limit), then 6 (second)', (seen, g.ir(599)), ([0, 4, 6], 6))
    g.reset()
    g.wr(2101, 1)
    a = g.hr(2101) & 1
    g.wr(2102, 1)
    b = g.hr(2101) & 1
    c = g.wr(2101, 1), g.hr(2101) & 1
    eq(g.v, 'HR 2102 b0 = 1 switches HR 2101 b0 off, and a write to it is acknowledged but dropped', (a, b, c), (1, 0, (True, 0)))


def check_link(g):
    g.reset()
    g.can('canrx', 0x00010000, [4])
    a = g.ir(577)
    k = 0
    while k < 1000 and not g.r('fault') & 1:
        g.run('cantimeout')
        k += 1
    eq(g.v, 'IR 577 is the inverters\' status word; after 801 passes without a frame it reads 2 and the W000 flag is set',
       (a, k, g.ir(577), g.r('fault') & 1), (4, 801, 2, 1))
    g.reset()
    g.can('canset', 0x00110000, [0x21, 0x43])
    eq(g.v, 'IR 586 is the second status word', g.ir(586), 0x4321)


def check_generator(g):
    def inverter(soc, perm=3):
        g.can('canrx', 0x00011000, [])
        g.w('link', 0)
        g.can('canset', 0x00111000, [0, 2])
        g.can('canset', 0x00411000, [perm, 0, 8, 2, soc])

    def out():
        g.words()
        return g.ir(578) >> 15, g.ir(585) >> 14, g.sim.get_output('PE1'), g.hr(4508)
    g.reset()
    ok = [g.wr(224, 1), g.wr(227, 30), g.wr(197, 80), g.wr(196, 20)]
    base = g.sim.snapshot()
    rows = []
    for soc, lost, perm in ((10, 0, 3), (90, 1, 3), (10, 1, 3), (90, 1, 1)):
        g.reset(base)
        inverter(soc, perm)
        g.w('open_all', lost)
        g.w('src', 1)
        g.w('upd_step', 0)
        g.run('gen', n=3)
        rows.append((g.ir(587),) + out())
    eq(g.v, 'IR 578 b15 = PE1 = HR 4508, IR 585 b14-15 = 2: start at low SOC or without discharge permission (IR 587 b1)',
       (ok, rows), ([True] * 4, [(3, 0, 0, 0, 0), (3, 0, 0, 0, 0), (3, 1, 2, 1, 1), (1, 1, 2, 1, 1)]))
    g.reset(base)
    inverter(10)
    g.w('open_all', 1)
    g.run('gen', n=3)
    inverter(100)
    k = 0
    while k < 3000 and (k < 3 or g.sim.get_output('PE1')):
        g.run('gen')
        k += 1
    eq(g.v, 'HR 227 = 30: 1501 passes of 20 ms from high SOC to generator off', k, 1501)
    rows = []
    for v in (0, 1):
        g.reset(base)
        g.wr(2102, v)
        g.w('open_all', 1)
        g.run('gen', n=3)
        rows.append(out()[2])
    eq(g.v, 'HR 2102 b0 = 1 starts the generator without data from an inverter', rows, [0, 1])
    rows = []
    for src in (2, 1):
        g.reset()
        g.wr(226, 30)
        for a, x, s in (('src', src, 1), ('open_all', 0, 1), ('grid_lost', src - 1, 1), ('vgen', 2400, 2), ('fgen', 6000, 2)):
            g.w(a, x, s)
        g.task(2900)
        a = g.ir(588)
        g.task(120)
        rows.append((a, g.ir(588)))
    eq(g.v, 'IR 588 warm-up done: 1 after 30 s with HR 226 = 30, only while the generator is the source', rows, [(0, 1), (0, 0)])


# ---------------------------------------------------------------- settings

def check_settings(g):
    g.reset()
    eq(g.v, 'HR 2003-2098 read the same as HR 224-319', [r for r in range(224, 320) if g.hr(r) != g.hr(r + 1779)], [])
    moved = []
    for r in (224, 226, 234, 246, 254, 266, 290, 318):
        g.reset()
        old = g.hr(r)
        for v in ((old ^ 1), 200, 500, 30, 60):
            if v != old and g.wr(r + 1779, v) and g.hr(r) == v:
                moved.append(r)
                break
    eq(g.v, 'a write to the second address changes the first', moved, [224, 226, 234, 246, 254, 266, 290, 318])
    out = []
    for v in (0, 1, 1 << 5, 1 << 15):
        g.reset()
        a = g.hr(320)
        ok = g.wr(0, v)
        out.append((a, ok, g.hr(320)))
    eq(g.v, 'every accepted HR 0 write asks for a restart (HR 320 = 1)', out, [(0, True, 1)] * 4)


def check_inherited(g):
    """Run most of the loops and every frame type and see which settings they read."""
    lo, hi = g.S['set0'], g.S['set0'] + 0x2CC                         # the block the settings are kept in
    seen = set()
    uc = g.sim.uc
    hook = uc.hook_add(UC_HOOK_MEM_READ, lambda uc, acc, a, size, val, ud: seen.update(range(a, a + size)), None, lo, hi)
    # which register shows a change of each byte of the block
    def read_all():
        out = {}
        for first in range(0, 320, 80):
            if g.frame(3, first, 80) is not None:
                out.update(zip(range(first, first + 80), struct.unpack_from('<80H', g.sim.rbytes(g.reply, 0x140), 15)))
        return out
    g.reset()
    plain = read_all()
    served = {}
    for a in range(lo, hi):
        old = g.r(a)
        g.w(a, old ^ 1)
        now = read_all()
        g.w(a, old)
        for r in INHERITED:
            if now.get(r) != plain.get(r):
                served[a] = r
    seen.clear()
    for case in range(6):
        g.reset()
        g.w('grid_lost', case & 1)
        g.w('setB+178', (0, 0x55, 0xAA, 0x55, 0xAA, 0x99)[case])
        g.wr(224, 1)
        g.wr(2101, case & 1)
        g.run('isr', n=400)
        for f in g.F:
            if f not in ('task', 'waitflag', 'loads', 'canset', 'canrx', 'accouple', 'opened'):
                g.run(f, n=2)
        for ident in range(16):
            for kind in (1, 2):
                for h in ('canrx', 'canset'):
                    g.can(h, ident << 20 | kind << 16 | 0x1000, range(1, 9))
        g.task(30)
    uc.hook_del(hook)
    found = set(served.values())
    eq(g.v, 'no loop or frame handler that ran reads any of the %d inherited settings found in the block, and it read others'
       % len(found), (len(found) > 80, len(seen) > 100, sorted({served[a] for a in seen if a in served})), (True, True, []))


CHECKS = [check_source, check_signal, check_freq_known, check_lock, check_relays, check_takeover, check_manual, check_overcurrent,
          check_peaks, check_protection, check_average, check_rules, check_reconnect, check_busbar, check_link,
          check_generator, check_settings, check_inherited]
SLOW = {check_lock, check_overcurrent, check_average, check_inherited}       # run on the newest image only, unless --all


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('images', nargs='*', help='flat App images (0x08000000), or a directory with IAAB-*.bin')
    ap.add_argument('--all', action='store_true', help='the slow checks on every image too')
    ap.add_argument('--only', help='run the checks whose name contains this text')
    a = ap.parse_args()
    paths = []
    for p in a.images or [DEFAULT_IMAGES]:
        paths += sorted(glob.glob(os.path.join(p, 'IAAB-*')), reverse=True) if os.path.isdir(p) else [p]
    seen = []
    for p in paths:
        ver = VERSIONS.get(hashlib.md5(open(p, 'rb').read()).hexdigest())
        if ver is None:
            print('skip  %s: not an image this tool has addresses for' % os.path.basename(p))
            continue
        g = GridBoss(ver, p)
        for c in CHECKS:
            if a.only and a.only not in c.__name__ or c in SLOW and ver != '16' and not a.all:
                continue
            c(g)
        seen.append(ver)
    bad = results.count(False)
    print('%d checks on App 0x%s, %d differ' % (len(results), ', 0x'.join(seen) or '--', bad))
    return 1 if bad or not results else 0


if __name__ == '__main__':
    sys.exit(main())
