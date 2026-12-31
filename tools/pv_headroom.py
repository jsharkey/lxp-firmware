#!/usr/bin/env python3
"""How much more PV power an 18kPV could take: the equations of docs/94-18kpv-mppt-and-pv-headroom.md, in pure Python with no imports from this repo.

    python3 tools/pv_headroom.py          # checks them against a separate single-diode panel model

Volts and watts, not register counts.  A string's curve is taken as I = Isc * (1 - exp((V - Voc) / k)).
"""
import math

BUS_HELD = 403.0        # IR 38, V: the bus regulator holds the PV back at 405 V, and lets it run at 400 V or 395 V


def held(bus, volts, watts, peak_volts=None):
    """True: PV is held back.  False: it runs at its peak.  None: can't be told from these registers.
    `bus` is IR 38, `volts` IR 1-3 and `watts` IR 7-9.  `peak_volts` is what the strings had when they were last known to be free."""
    on = [v for v, w in zip(volts, watts) if w > 100]
    if not on:
        return None                                     # standby, night: the open strings can lift the bus on their own
    if bus < BUS_HELD:
        return False
    if max(on) < 390 or bus - max(on) > 3:
        return True                                     # the bus stands above every string, so the regulator put it there
    if peak_volts is None:
        return None                                     # strings that peak near or above 400 V carry the bus with them
    return max(on) > peak_volts + 8


def shape(v_peak, v_open):
    """(r, s) of a string: r = Vpeak / Voc and s = k / Voc.  Both hardly change with the sun."""
    r = v_peak / v_open
    lo, hi = 1e-3, 1.0
    for _ in range(80):
        s = (lo + hi) / 2
        lo, hi = (s, hi) if (1 - r) / s > math.log(1 + r / s) else (lo, s)
    return r, s


def open_volts(a, b, r, s):
    """Voc from two held points (V, W) under the same sun, or None."""
    (v1, p1), (v2, p2) = a, b
    if min(v1, v2, p1, p2) <= 0 or abs(v1 - v2) < 2:
        return None
    ratio = (p1 / v1) / (p2 / v2)

    def off(o):
        return (1 - math.exp((v1 - o) / (s * o))) / (1 - math.exp((v2 - o) / (s * o))) - ratio
    lo, hi = max(v1, v2) + 0.1, max(v1, v2) * 1.4
    if off(lo) * off(hi) > 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if off(lo) * off(mid) <= 0 else (mid, hi)
    return lo


def peak_watts(v, w, v_open, r, s):
    """The peak of the curve through one point (v, w), or None if v is too near v_open to tell."""
    if v <= r * v_open:
        return w                                        # already at the peak, or below it
    left = 1 - math.exp((v - v_open) / (s * v_open))
    if left < 0.1:
        return None
    return w * (r * v_open / v) * (1 - math.exp((r - 1) / s)) / left


def panel(sun, cell_c):
    """The separate check model: a 60-cell string with series and shunt resistance.  Returns I(V), Voc, (Wpeak, Vpeak)."""
    isc = 12.3 * sun * (1 + 0.0005 * (cell_c - 25))
    vt = 1.05 * 0.025693 * (273.15 + cell_c) / 298.15 * 594
    voc = 425 * (1 - 0.0027 * (cell_c - 25))
    shunt = 900 / sun
    i0 = (12.3 * (1 + 0.0005 * (cell_c - 25)) - voc / 900) / (math.exp(voc / vt) - 1)

    def amps(v):
        lo, hi = 0.0, isc * 1.1
        for _ in range(50):
            i = (lo + hi) / 2
            x = v + 1.3 * i
            lo, hi = (i, hi) if isc - i0 * (math.exp(x / vt) - 1) - x / shunt > i else (lo, i)
        return lo
    top = max(v for v in range(200, 500) if amps(v) > 1e-6)
    return amps, top, max((v / 4 * amps(v / 4), v / 4) for v in range(800, 4 * top))


def check():
    _, voc, (_, vm) = panel(1.0, 50)
    r, s = shape(vm, voc)                               # learned once, at full sun and 50 C
    worst = {}
    for sun, cell in (1.0, 50), (1.0, 30), (0.6, 45), (0.6, 35), (0.3, 30):
        amps, _, (top, vm) = panel(sun, cell)
        for used in 0.9, 0.6, 0.3:
            v = next(vm + i / 10 for i in range(2000) if (vm + i / 10) * amps(vm + i / 10) <= used * top)
            a, b = (round(v, 1), round(v * amps(v))), (round(v + 4, 1), round((v + 4) * amps(v + 4)))
            o = open_volts(a, b, r, s)
            got = peak_watts(*a, o, r, s) / top
            worst.setdefault(used, []).append(got)
            print("sun %3.0f %%  %d C  used %2.0f %%  at %.1f V: %4.0f W estimated, %4.0f W true  (%.2f)" % (sun * 100, cell, used * 100, v, got * top, top, got))
    assert all(0.95 < g < 1.10 for g in worst[0.9]) and all(0.90 < g < 1.15 for g in worst[0.6]) and all(0.80 < g < 1.20 for g in worst[0.3]), worst
    assert held(404.7, (384.5, 380.5, 384.5), (4198, 4146, 4163)) and held(399.8, (346, 346, 344), (4105, 4051, 4083)) is False
    assert held(425, (425, 425, 425), (0, 0, 0)) is None and held(422.8, (422.8,) * 3, (349,) * 3, 357)


if __name__ == "__main__":
    check()
