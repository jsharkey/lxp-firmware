#!/usr/bin/env python3
"""6000XP battery routines, run alone with the same settings and measurements on each App (HR writes and IR reads through the image's own code).
    xp6_batt.py cutoff | detect | own | empty | taper | flag | ramp
cutoff: SOC cut-off and release around HR 125 (0A-10)        detect: HR 100 cut-off with no battery detected (10, 12, 14)
own: IR 4, 5, 95, 97 for brand codes 1, 19, 30, 31 (10, 12)  empty: own SOC estimate of brand 30 near empty (12, 14, 15)
taper: IR 81 against the battery voltage                     flag: IR 581 bit 7 with and without a battery
ramp: lead-acid and brand changes (10, 12)
"""
import sys
import vlab as V
R12 = dict(volt=0x20006A80, det=0x20007340, summ=0x200070D0, ppos=0x20006B54, pneg=0x20006B58, soc=0x200074FA)
F12 = dict(batt=0x0801B390, ramp=0x080194F4, flag=0x0801B2E0, soc=0x08018EF6)
CC = dict(zip(("0A", "0B", "0B6", "0C", "0D", "10", "12", "14", "15", "15b"), V.XP["ccaa"]))


class W(V.World):
    def __init__(self, tag):
        super().__init__(CC[tag])
        self.a = {k: self.at(x, "lux1311") for k, x in R12.items()}
        self.f = {k: self.at(x, "lux1311") for k, x in F12.items()}
        self.name2 = "6000xp " + tag

    def batt(self, kind, brand):
        v = self.hr(0)
        assert self.write(0, v & ~0x7F00 | kind << 8 | brand << 10)
        return self

    def env(self, volts, det=1, dis=0, chg=0):
        """battery volts, battery detected (b1 of the DSP's flag word), discharge and charge power"""
        self.w(self.a["volt"], round(volts * 100), 2)
        if self.a["det"]:
            self.w(self.a["det"], self.r(self.a["det"]) & ~2 | det << 1)
        self.w(self.a["ppos"], dis, 4)
        self.w(self.a["pneg"], chg, 4)

    def passes(self, n, *fns, **e):
        for _ in range(n):
            self.env(**e)
            for f in fns:
                self.call(self.f[f])


def cutoff():
    # HR 125 = 20, HR 179 bit 9 = 1: cut-off by SOC. The flag is read in RAM, no register shows it
    fn6, fl6 = 0x080156FC, 0x200072BC
    for t in ("0A", "0B", "0B6", "0C", "0D", "10"):
        w = W(t)
        fn, flag = w.at(fn6, "lux0775"), w.at(fl6, "lux0775")
        s = w.r(w.at(0x20006268, "lux0775") + 0x31)
        cfg = w.at(0x20006268, "lux0775") + 0x31
        w.w(cfg, s & ~0x30 | 0x10)
        w.w(w.at(0x20006EF4, "lux0775") + 0x13, 1)
        soc = w.at(0x20006EF4, "lux0775")
        out = []
        for lim in (20, 8):
            w.write(125, lim)
            w.env(52)
            w.w(flag, 0)
            down = up = None
            for x in list(range(30, 0, -1)):
                w.w(soc, x)
                w.call(fn)
                if w.r(flag) and down is None:
                    down = x
            for x in range(1, 31):
                w.w(soc, x)
                w.call(fn)
                if not w.r(flag) and up is None:
                    up = x
            out.append("HR 125 = %d: cuts at %s %%, frees at %s %%" % (w.hr(125), down, up))
        print(w.name2, "; ".join(out), flush=True)


def detect():
    for t in ("10", "12", "14"):
        w = W(t)
        fn = w.at(0x0801A46C, "lux1311") if t != "10" else 0x08017F10
        flag = w.at(0x20007508, "lux1311") if t != "10" else 0x20007481
        cfg = w.at(0x200063AC, "lux1311") + 0x33
        w.w(cfg, w.r(cfg) & ~0x30)
        w.write(100, 460)
        out = []
        for det in (1, 0):
            for v in (52, 40, 0):
                w.w(flag, 0)
                w.env(v, det=det)
                w.call(fn)
                out.append("detected %d, %d V: %d" % (det, v, w.r(flag)))
        print(w.name2, "HR 100 =", w.hr(100), "cut-off flag:", "; ".join(out), flush=True)


def own():
    for t in ("0D", "10", "12", "14"):
        w = W(t)
        for kind, brand in ((2, 1), (2, 30), (2, 31), (1, 0)):
            w.batt(kind, brand)
            w.passes(1500, "batt", volts=52.0)
            print(w.name2, "type", kind, "brand", brand, "52.0 V, no BMS: IR 4, 5, 80, 83, 95, 97 =", w.ir(4, 5, 80, 83, 95, 97), flush=True)


def empty():
    for t in ("12", "14", "15"):
        out = []
        w = W(t).batt(2, 30)
        w.passes(400, "batt", volts=50.0)
        s = w.snap()
        for v in (46.50, 46.02, 46.01, 46.00, 45.50, 45.02, 45.01, 45.00, 44.50):
            w.back(s)
            w.passes(400, "batt", volts=v, dis=500)
            out.append("%.2f V: %d" % (v, w.ir(5) & 255))
        print(w.name2, "brand 30, from", "50.0 V, 400 passes discharging; IR 5 low byte at", "; ".join(out), flush=True)


def taper():
    for t in ("10", "12", "14", "15"):
        for kind, brand in ((2, 1), (2, 30), (1, 0)):
            w = W(t).batt(kind, brand)
            out = []
            sm = w.a["summ"]
            for f in ("batt", "ramp"):
                w.passes(300, f, volts=52.0)
            lim = 560
            for v in (52.0, 53.9, 54.1, 54.5, 54.9, 55.1, 55.5, 55.9, 56.0, 56.5):
                # the summary that the battery routine leaves: SOC, charge voltage limit, charge and discharge current limits
                for a, x, n in ((0, 60, 1), (4, lim, 2), (8, 1000, 2), (10, 1000, 2)):
                    w.w(sm + a, x, n)
                w.w(sm + 2, round(v * 10), 2)
                w.w(sm + 0x13, w.r(sm + 0x13) | 1)
                w.w(w.at(0x2000745D, "lux1311"), 1)
                w.passes(600, "ramp", volts=v)
                out.append("%.1f: %s" % (v, w.r(sm + 12, 2)))
            print(w.name2, "type", kind, "brand", brand, "limit 56.0 V, 100.0 A; target current by voltage:", "; ".join(out), flush=True)


def ramp():
    for t in ("10", "12", "14"):
        w = W(t)
        sm = w.a["summ"]

        def go(volts, det, lim, n=600):
            for a, x, k in ((0, 60, 1), (4, 560, 2), (8, lim, 2), (10, lim, 2), (2, round(volts * 10), 2)):
                w.w(sm + a, x, k)
            w.w(sm + 0x13, w.r(sm + 0x13) | 1)
            w.w(w.at(0x2000745D, "lux1311"), 1)
            w.passes(n, "ramp", volts=volts, det=det)
            return w.r(sm + 12, 2)
        out = []
        s0 = w.snap()
        w.batt(2, 1)
        w.passes(300, "batt", volts=52.0)
        out.append("brand 1, limit 1000 at 55.5 V: %d, IR 81 = %d, 82 = %d" % (go(55.5, 1, 1000), *w.ir(81, 82)))
        out.append("same with BMS limit 800: %d" % go(55.5, 1, 800))
        w.batt(2, 2)
        w.passes(300, "batt", volts=52.0)
        out.append("brand changed to 2, limit 800: %d" % go(55.5, 1, 800))
        w.back(s0)
        w.batt(1, 0)
        w.passes(300, "batt", volts=52.0)
        out.append("lead-acid at 52 V, battery detected: %d" % go(52, 1, 1000))
        out.append("not detected, limit 500: %d" % go(52, 0, 500))
        print(w.name2, "; ".join(out), flush=True)


def flag():
    for t in ("10", "12", "14", "15"):
        w = W(t)
        out = []
        w.write(227, 60)
        for det, soc in ((1, 40), (1, 70), (1, 40), (0, 40), (0, 70)):
            n = None
            w.w(w.a["summ"], soc)
            was = w.ir(581) >> 7 & 1
            for k in range(300):
                w.env(52, det=det)
                w.call(w.f["flag"])
                now = w.ir(581) >> 7 & 1
                if now != was:
                    n = k + 1
                    break
            out.append("battery %d, SOC %d: %s" % (det, soc, "%d -> %d after %d" % (was, now, n) if n else "stays %d for 300" % was))
        print(w.name2, "HR 227 = 60; IR 581 bit 7:", "; ".join(out), flush=True)


globals()[sys.argv[1]]()
