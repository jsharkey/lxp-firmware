#!/usr/bin/env python3
"""XP: how long lithium charging (IR 95 bit 0) stays off after HR 227 or the battery stopped it. Frames and the image's tasks bring it off, then the battery
collector runs alone, one call a pass (the tasks call it every 20 ms: shown by the count over 2 s).   xp_chg_hold.py PART ..."""
import sys
import bat
for p in sys.argv[1:]:
    w = bat.Bat(p)
    x12 = w.info[0] == "12000xp"
    gate = w.at(0x2000DEA0, "lux1375") if x12 else None
    det = w.at(0x20007340, "lux1311") if not x12 else None
    lim = w.at(0x0801EFD8, "lux1375") if x12 else w.at(0x0801B2E0, "lux1311")
    coll = w.at(0x080359DC, "loc_ceaa") if x12 else w.at(0x0801B390, "lux1311")
    w.brand(1)
    hits = [0]
    w.uc.hook_add(bat.V.UC_HOOK_CODE, lambda *_: hits.__setitem__(0, hits[0] + 1), begin=coll, end=coll)
    w.uc.ctl_flush_tb()

    def sec(n, frames, want):
        for k in range(n):
            w.send(frames)
            for g, b in ((gate, 4), (det, 2)):
                if g:
                    w.w(g, w.r(g) | b)
            w.run(1000)
            if w.ir(95) & 1 == want:
                return k + 1
    s0 = w.snap()
    for why in ("HR 227", "battery"):
        w.back(s0)
        off = [(c, bytes((0x40, *d[1:])) if c == 0x35C else d) for c, d in bat.STD]
        a = sec(6, bat.STD, 1)
        if why == "HR 227":
            ok = w.write(227, 50)
        b = sec(6, bat.STD if why == "HR 227" else off, 0)
        if b is None:
            print(w.tag(), why, "on after", a, "s; not stopped in 6 s, HR 227 write", ok, flush=True)
            continue
        w.write(227, 101)
        hits[0] = 0
        c = sec(2, bat.STD, 1)
        per, n = hits[0] / 2, hits[0]
        while not w.ir(95) & 1 and n < 40000:
            for _ in range(50):
                if lim and p != "lux1181":       # 0x10 has the check inside the collector's caller
                    w.call(lim)
                w.call(coll)
            n += 50
        print(w.tag(), why, "on after", a, "s; off after", b, "s; cause removed: on again after %d passes, %.0f a second" % (n, per), flush=True)
