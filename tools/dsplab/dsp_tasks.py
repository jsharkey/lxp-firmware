"""Task table of a DSP image: which kernel task has which period, and which task runs a routine (static, from the Ghidra text dump).

    python3 dsp_tasks.py IMAGE                 task table (period in ticks), and who posts events to the tasks
    python3 dsp_tasks.py IMAGE ADDR...         the tasks that reach a routine, with the call path
IMAGE is part of a name under $LXP_WORK/dspdump. One tick is 1 ms: the start code sets CPU timer 2 to 1000 us at 120 MHz in every image."""
import collections, glob, os, re, sys
def lines(image):
    f = glob.glob(os.environ["LXP_WORK"] + "/dspdump/*%s*.refs.txt" % image)[0]
    return [(int(p[0], 16), p[1], p[2], p[3] if len(p) > 3 else "") for p in (l.rstrip("\n").split("\t") for l in open(f)) if len(p) > 2]
def num(s, pat):
    m = re.search(pat, s); return int(m.group(1), 16) if m else None
class Tasks:
    def __init__(self, image):
        self.L = L = lines(image); self.idx = {a: i for i, (a, *_x) in enumerate(L)}
        by = collections.defaultdict(list)
        for i, (a, fn, op, ref) in enumerate(L):
            if op.startswith("MOVL XAR4,#0x") and num(op, r"#0x(\w+)") >= 0x80000: by[fn].append(i)
        best = max(((self.creates(ix), fn) for fn, ix in by.items()), key=lambda x: len(x[0]))
        self.tasks = best[0]; self.creator = best[1]
        self.callee = collections.defaultdict(list)
        self.starts = sorted({a for a, fn, op, ref in L if fn != "-" and fn.endswith("%x" % a)} | {num(o, r"LCR 0x(\w+)") for _, _, o, _ in L if o.startswith("LCR 0x")} | {t[0] for t in self.tasks})
    def creates(self, ix):
        out = []
        for i in ix:
            ent = num(self.L[i][2], r"#0x(\w+)"); seen = False
            for a, fn, op, ref in self.L[i:i + 11]:
                seen |= op.startswith("LCR")
                m = re.match(r"MOVB? @\w+,#0x(\w+)", op)
                if seen and m and "WRITE" in ref: out.append((ent, int(m.group(1), 16), int(re.search(r"->(\w+):WRITE", ref).group(1), 16) - 2)); break
        return out
    def body(self, a):
        """Instructions from a to the next function start."""
        import bisect
        k = bisect.bisect_right(self.starts, a); end = self.starts[k] if k < len(self.starts) else 1 << 30
        i = self.idx.get(a)
        while i is not None and i < len(self.L) and self.L[i][0] < end: yield self.L[i]; i += 1
    def calls(self, a):
        if a not in self.callee: self.callee[a] = [num(o, r"LCR 0x(\w+)") for _, _, o, _ in self.body(a) if o.startswith("LCR 0x")] if a in self.idx else []
        return self.callee[a]
    def path(self, target, depth=5):
        out = []
        for ent, per, tcb in self.tasks:
            seen, q = {ent}, [(ent, [ent])]
            while q:
                a, p = q.pop(0)
                if a == target: out.append((ent, per, p)); break
                if len(p) <= depth:
                    for c in self.calls(a):
                        if c not in seen: seen.add(c); q.append((c, p + [c]))
        return out
if __name__ == "__main__":
    t = Tasks(sys.argv[1])
    if len(sys.argv) == 2:
        for i, (ent, per, tcb) in enumerate(sorted(t.tasks, key=lambda x: x[2])): print("task %d entry %x every %d ticks, control block %x" % (i, ent, per, tcb))
    for a in sys.argv[2:]:
        print(a, "; ".join("task %x every %d ms: %s" % (e, p, " > ".join("%x" % x for x in path)) for e, p, path in t.path(int(a, 16))) or "not reached from a task by direct calls")
