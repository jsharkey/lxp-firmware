"""6000XP DSP 0x15: how many calls the connect and reconnect waits (HR 23, HR 24) take. Routine 3f0872 run alone; its words set by hand.
    python3 exp_wait15.py"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/tools"]
n = "lux1423_CCAA-xxxx15_260519"
os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (os.environ["LXP_WORK"], n, n, n)
from dsp_emu import DspSim
d = DspSim(); d.snapshot()
def wait(code, hr23, hr24, state, want, lost=False, top=1500):
    """state: working state now (low byte of 9ae0), want: state it wants (high byte); 4 and 0x10 are on-grid states"""
    d.restore(); d.w(0x9B00, code); d.w(0x9B0A, hr23, hr24); d.w(0x9AE0, want << 8 | state); d.w(0x9AC5, 0); d.w(0x9680, 0); d.w(0x9683, 0); d.w(0x9A5A, 0)
    if lost:                                                    # one call while on grid, as a grid loss follows it
        d.w(0x9AE0, 0x404); d.call(0x3F0872); d.w(0x9AE0, want << 8 | state); d.w(0x9A5A, 0x20)
    for i in range(1, top):
        d.call(0x3F0872)
        if d.r(0x9AC5) & 0x40: return i
    return None
for code in (3, 4, 1):
    print("HR 0 b0-4 =", code, "calls until connecting is allowed, HR 23 / 24 = 5 / 12:", wait(code, 5, 12, 0x20, 4), "| 10 / 12:", wait(code, 10, 12, 0x20, 4),
          "| after a grid loss 5 / 12:", wait(code, 5, 12, 0x20, 4, True), "| 5 / 20:", wait(code, 5, 20, 0x20, 4, True), "| not wanting to connect:", wait(code, 5, 12, 0x20, 0x20, top=700), flush=True)
d.close()
