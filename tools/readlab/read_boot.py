#!/usr/bin/env python3
"""
What the input registers answer after a start, before any frame has come from the DSP, the battery or another CPU (read-only RE tool, factory ARM images).

    REGVER_DIR=... python3 read_boot.py [PART ...]            # needs refs/NAME.txt

Boots the image with a config flash whose records are valid and all zero, lets its own tasks run with every port silent, and reads all IRs right after the start,
after 1 s, and after 10 s. Lists what isn't 0. Everything else reads 0 until a frame comes. Control: HR 9 must give the version from the first read on.
"""
import sys

import readlab as L
import read_map as M
import read_stale as R
import tasklab as T

for n in L.names(*sys.argv[1:]):
    lab = T.boot(n)
    t = T.Tasks(lab)
    seen, ram = [], lab.ram
    for at, ms in ((0, 0), (1, 1000), (10, 9000)):
        lab.uc.mem_write(L.RAM, ram)
        t.run(ms)
        ram = lab.after()
        seen.append(R.irs(lab, ram))
        ok = lab.read(3, 9, 1, ram)[0] >> 8 == lab.ver
        print("%s %s after %d s, control %s, %d IRs read; not 0: %s" % (n[:18], lab.model, at, ok, len(seen[-1]),
                                                                       ", ".join("%d=%d" % x for x in seen[-1].items() if x[1])), flush=True)
