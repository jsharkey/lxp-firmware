"""18kPV DSP 0x2B, HR 261: how many passes of the 500 ms task one step takes. One pass per run: the event wait is made to stop at its second call.
    python3 exp_18k_hr261.py
Counters: 11a23 is the connect delay (HR 23 x 2), 12973 the minute counter, 1297a the steps of HR 261, 12b1d the mode (3 = reduced limit runs, 5 = over)."""
from rig18k import *
r = Rig(2); d = r.d
WAIT, TASK = 0xa1cfe, 0xa1923
def one():
    """Runs the task from its start to its loop head again: the jump back lands on a1925, where the run stops."""
    d.w(0x11a23, 5000); before = d.r(0x11a23)
    try: d.call(TASK, limit=130)
    except DspError: pass
    return before - d.r(0x11a23)
import itertools
for hr in (1, 2, 5):
    f = r.load([(261, hr)]); d.restore()
    for _ in range(2):
        for b in f: d.w(r.r.RX, *b); d.call(r.r.PARSE, al=4)
    d.hook(WAIT); d.w(0x12b1d, 3); d.w(0x107e4, 0x10); d.w(0x127ca, 0x10); d.w(0x12973, 0); d.w(0x1297a, 0)
    n = 0
    while d.r(0x12b1d) == 3 and n < 1500: n += one()
    print("HR 261 = %d: parser word %d, mode %d after %d passes" % (hr, d.r(0x12ac0), d.r(0x12b1d), n), flush=True)
d.close()
