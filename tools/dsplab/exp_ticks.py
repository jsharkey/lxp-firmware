"""Runs a DSP image's own task set-up and then its 1 ms timer interrupt 1000 times, and counts how often each task's periodic event is posted.
    python3 exp_ticks.py lux1453_FAAB-xx2B_Para075_20260928 a1f03 a2021
Arguments: image, task set-up routine, timer interrupt routine."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/tools", os.path.dirname(os.path.abspath(__file__))]
from dsp_tasks import Tasks
n, setup, isr = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16)
os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (os.environ["LXP_WORK"], n, n, n)
from dsp_emu import DspSim, DspError
t = sorted(Tasks(n).tasks, key=lambda x: x[2]); d = DspSim()
try: d.call(setup)
except DspError as e: print("set-up:", e)
print("periods set by the image:", [d.r(x[2] + 2) for x in t])
sp = d.reg("SP"); posts = [0] * len(t)
for i in range(1000):
    d.reg("SP", sp)
    try: d.call(isr, limit=600)
    except DspError as e: err = str(e)
    for k, x in enumerate(t):
        if d.r(x[2] + 4) & 1: posts[k] += 1; d.w(x[2] + 4, 0)
print("events in 1000 ticks:", {"%x" % x[0]: p for x, p in zip(t, posts)}, "| end of each run:", locals().get("err", "returned"))
d.close()
