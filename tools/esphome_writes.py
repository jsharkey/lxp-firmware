#!/usr/bin/env python3
"""
Runs the settings of lxp-esphome against the factory firmware: does each one do to the inverter what its name, unit and
range say?

    ESPHOME=... python3 tools/esphome_writes.py [--esphome ../lxp-esphome] [--all] [TARGET...]

For every published number, select, switch and time of a model:
  1. ESPHome resolves the YAML, and the entity's own C++ snippets are compiled here, not retyped.
  2. The snippet is given each value (both ends of the range and some between; every option; on and off). What it asks
     write_holding or write_holding_bits for goes to the factory image as a real func 0x06 request, in the emulator.
  3. The register is read back through the image's own code, and the entity's reading snippet has to show the same value.
  4. Every other register and bit has to stay as it was, or be listed as a known side effect.
  5. The first value outside the range is sent too, past the snippet, to see whether the range is the firmware's.

Prints one line for each finding. A line that EXPECTED or SIDE_EFFECTS explains is counted, and shown with --all; any other FAIL or ALSO makes
the exit status 1. Targets: 12000xp 6000xp 18kpv 18kpv-2a 18kpv-2a-world xr60 gridboss; the ones without an image are
skipped. The 18kPV runs as US hardware (HR 1 bit 3), and as the other kind in -world. All of it takes about a minute.

Images: reference/ (see reference/README.md) for four of them, REGVER_DIR (as for tools/regs18k2a.py) for the 18kpv-2a ones, and
GRIDBOSS_IMAGES (as for tools/gridboss_behave.py) for gridboss. ESPHOME is the esphome command. Needs g++.

What it can't show: anything after the ARM has stored the value, so not what the DSP or the relays do with it.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO + "/tools")
TARGETS = {"12000xp": "12000xp", "6000xp": "6000xp", "18kpv": "18kpv", "18kpv-2a": "18kpv", "18kpv-2a-world": "18kpv", "xr60": "xr60", "gridboss": "gridboss"}
KINDS = ("number", "select", "switch", "datetime")

# What the firmware does by design, or what we chose. Checked by hand.
# (start of the target, entity, what a FAIL starts with): why
TIED = "HR 179 bits 9 and 10 are one choice from App 0x20: the firmware copies it to both"
SHAVING = "needs an on-grid cut-off SOC (HR 105) below it, and we offer that from 10"
AC_STOP = "it must be above the AC charge start SOC (HR 160), which we offer from 5: a restart turns 0 into 5"
EXPECTED = {
    ("18kpv", "ACChgSOCLimit", "1, 2 refused"): AC_STOP,
    ("xr60", "ACChgSOCLimit", "1, 2 refused"): AC_STOP,
    ("12000xp", "PVArcEn", "on: shows 0"): "every write to HR 179 turns it off, and only the screen turns it on (topics/arc-fault.md)",
    ("18kpv-2a", "ACChgOperatingMode", "Voltage: other bits of HR 179"): TIED,
    ("18kpv-2a", "DischgOperatingMode", "Voltage: other bits of HR 179"): TIED,
    ("xr60", "PeakShavingStartSOC1", "1, 2 refused"): SHAVING,
    ("xr60", "PeakShavingStartSOC2", "0, 1 refused"): SHAVING,
    ("gridboss", "ACCoupleStartSOC_2", "99, 100 refused"): "has to be 5 below the end SOC, which stops at 100",
}
# (start of the target, entity): the other registers that it may change, and why
PROTECTION = set(range(23, 60)) | {0, 16, 21, 62, 63, 90, 96, 97, 115, 124, 134, 135, 136, 179, 181, 182, 183, 231} | set(range(185, 194))
SIDE_EFFECTS = {
    ("", "GridRegulation"): (PROTECTION, "loads the grid rule's limits"),
    ("", "GridType"): (PROTECTION, "loads the limits for that voltage"),
    ("", "EPSFreqSet"): (PROTECTION, "loads the limits for that frequency"),
    ("", "FunctionEn1_ubMicroGridEn"): ({27, 28, 42, 43, 46, 47, 50, 51, 103}, "widens the frequency limits for a generator, and ends export"),
    ("", "FuncEn_FeedInGridEn"): ({103}, "off sets the export limit to 0"),
    ("", "FunctionEn1_ubFastZeroExport"): ({21, 103}, "on ends export"),
    ("", "MaxBackFlowCeiling"): ({103}, "lowers the export limit to the new maximum"),
    ("", "EPSVoltageSet"): ({231}, "HR 231 is a copy"),
    ("", "ACCoupleEn"): ({110}, "HR 110 bit 9 follows it"),
    ("", "QuickChargeEnable"): ({234}, "on sets the time to 60 minutes, off to 0"),
    ("", "BatteryType"): ({99, 120, 147, 204}, "loads the defaults for that type"),
    ("", "BatteryCapacity"): ({204}, "HR 204 is a copy"),
    ("6000xp", "LithiumType"): ({133}, "type 31 has 16 cells, the others 15"),
    ("", "SetSystemType"): ({110, 176, 177}, "in parallel the battery is shared, and the limits are the whole system's"),
    ("12000xp", "GridCTConnection"): ({119}, "on sets the CT offset to 0"),
}


def explain(target, level, eid, text):
    if level == "ALSO":
        regs = {int(r) for r in re.findall(r"HR (\d+) from", text)}
        return next((why for (t, e), (known, why) in SIDE_EFFECTS.items() if target.startswith(t) and e == eid and regs <= known), None)
    return next((why for (t, e, start), why in EXPECTED.items() if target.startswith(t) and e == eid and text.startswith(start)), None)


# --- the factory side: read() a register, write() one from the snapshot, keep() the result

class Image:
    def reset(self):
        self.sim.restore(self.snap)

    def bank(self):
        self.reset()
        out = self._bank()
        self.reset()
        return out

    def keep(self):
        old = {(b, s): d for b, s, d in self.snap["mem"]}
        self.snap = self.sim.snapshot()             # share the memory that didn't change: there are hundreds of these
        self.snap["mem"] = [(b, s, old[b, s] if old.get((b, s)) == d else d) for b, s, d in self.snap["mem"]]


class Dumped(Image):
    """12000XP, 6000XP and 18kPV App 0x1B, XR 60: as tools/hr_write_order.py boots them"""
    def __init__(self, model):
        import hr_write_order as H
        H.NREG = {"xr": 360, "18k": 260}.get(model, 260)
        self.m = H.Model(model)
        self.sim, self.snap = self.m.sim, self.m.snap
        self.reset()
        if model == "12k":                          # the model's limits for HR 176 and 177, which a full boot fills in
            self.sim.wbytes(0x2000d0f0, (240).to_bytes(2, "little") + (15000).to_bytes(2, "little"))
            self.keep()
        if model == "xr":                           # an 18 kW unit
            from xr60_dsp import arm
            self.m.xr = arm()
            self.sim, self.snap = self.m.xr.sim, self.m.xr.snap
            self.m.sim, self.m.snap = self.sim, self.snap
        if model == "18k":
            self.write(1, 8)
            self.keep()

    def _bank(self):
        return dict(enumerate(self.m.read_all()))

    def write(self, reg, val):
        self.m.snap = self.snap
        return self.m.write(reg, val, keep=False)[0] is None      # the exception code


class App2A(Image):
    def __init__(self, us):
        import regs18k2a
        a = regs18k2a.App()
        self.b, self.sim, self.snap = a.bench, a.sim, a.clean
        self.reset()
        self.sim.wbytes(0x2000dbf8, b"\xc0")        # HR 0 bits 5-7 = 6, the 12 kW model. A write can't change them
        for at, watts in ((0x2000f274, 120000), (0x2000f278, 120000), (0x2000f318, 12000), (0x2000f5d3, 120)):     # its rated power
            self.sim.wbytes(at, watts.to_bytes(4 if watts > 65535 else 2, "little"))
        self.keep()
        if us:
            self.write(1, 8)
            self.keep()

    def _bank(self):
        return dict(enumerate(self.b.bank()))

    def write(self, reg, val):
        self.b.snap = self.snap
        return self.b.write(reg, val)


class GridBoss(Image):
    def __init__(self):
        import glob
        import gridboss_behave as G
        hits = glob.glob(os.path.join(G.DEFAULT_IMAGES, "IAAB-16*.bin"))
        if not hits:
            raise FileNotFoundError("GRIDBOSS_IMAGES")
        self.g = G.GridBoss("16", hits[0])
        self.sim, self.snap = self.g.sim, self.g.base
        self.regs = set()
        self.write(20, 1 | 2 << 2)                  # the ports as lxp-esphome's tools/entities.py sets them
        self.keep()

    def _bank(self):
        return {r: self.g.hr(r) for r in sorted(self.regs)}

    def write(self, reg, val):
        self.reset()
        return self.g.wr(reg, val)


def boot(target):
    if target.startswith("18kpv-2a"):
        return App2A(us=target == "18kpv-2a")
    if target == "gridboss":
        return GridBoss()
    return Dumped({"12000xp": "12k", "6000xp": "6k", "18kpv": "18k", "xr60": "xr"}[target])


# --- the ESPHome side: the snippets of one model in a small program

HEAD = r"""
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>
#define ESP_LOGW(...) ((void) 0)
#define ESP_LOGD(...) ((void) 0)
#define ESP_LOGI(...) ((void) 0)
#define id(x) x
using std::optional;
struct ESPTime { uint8_t second, minute, hour; };
namespace esphome {
template<typename T> struct FixedVector { std::vector<T> v; void init(size_t) {} void push_back(T t) { v.push_back(t); } };
namespace select { struct Select {
  struct Traits { std::vector<const char *> o; std::vector<const char *> &get_options() { return o; }
                  void set_options(FixedVector<const char *> &f) { o = f.v; } } traits;
  int addr = 0;
  size_t size() const { return traits.o.size(); }
  const char *option_at(size_t i) const { return traits.o[i]; }
  bool has_index(size_t i) const { return i < size(); }
  void set_has_state(bool) {}
  template<typename T> void publish_state(T) {}
  int write_address() const { return addr; }
}; } }
struct Ent { float state = NAN; int addr = 0;
  struct Traits { float lo = NAN, hi = NAN; float get_min_value() const { return lo; } float get_max_value() const { return hi; }
                  void set_min_value(float v) { lo = v; } void set_max_value(float v) { hi = v; } } traits;
  void publish_state(float x) { state = x; } int write_address() const { return addr; } };
struct Say { const char *what; template<typename... A> void execute(A... a) { std::cout << what; ((std::cout << ' ' << (long) a), ...); std::cout << ';'; } };
static Say write_holding{"H"}, write_holding_bits{"B"}, refuse_too_old{"OLD"}, refused_refresh{"REFUSED"}, relist{"RELIST"};
template<typename T> std::string show(const optional<T> &v) {
  if (!v) return "none";
  std::ostringstream o; o.precision(9); o << *v; return o.str(); }
static std::string show(const optional<ESPTime> &v) {
  if (!v) return "none"; char b[8]; snprintf(b, 8, "%02d:%02d", v->hour, v->minute); return b; }
"""


def cstr(s):
    return json.dumps(s, ensure_ascii=False)


class Config:
    """The settings of one model, as a running program."""

    def __init__(self, config, esphome, tmp):
        self.items = [(k, e) for k in KINDS for e in config.get(k) or [] if not e.get("internal")]
        every = {e["id"]: e for v in config.values() if isinstance(v, list) for e in v if isinstance(e, dict) and "id" in e}
        self.copies = {i: e for i, e in every.items() if re.fullmatch(r"hr\d+_internal", str(i))}
        body, used = [], set()

        def code(text):
            used.update(re.findall(r"\bid\((\w+)\)", text))
            return text
        w, r, r2 = [], [], []
        for n, (kind, e) in enumerate(self.items):
            sel = kind == "select"
            opts = "".join("item->traits.o.push_back(%s);" % cstr(o) for o in (e.get("optionsmap") or {}))
            body.append("static %s it%d;" % ("esphome::select::Select" if sel else "Ent", n))
            put = e.get("write_lambda")
            if put is None:
                acts = e["set_action"]["then"]
                assert len(acts) == 1 and "lambda" in acts[0], e["id"]
                body.append("static void w%d(%s x) {\n%s\n}" % (n, "ESPTime" if kind == "datetime" else "std::string", code(acts[0]["lambda"])))
            else:
                t = {"number": "float", "switch": "bool"}.get(kind, "std::string")
                body.append("static optional<%s> w%d(%s x, int64_t value, decltype(it%d) *item) {\n%s\n}" %
                            ("int64_t" if sel else t, n, t, n, code(put)))
            out = {"number": "float", "switch": "bool", "select": "std::string", "datetime": "ESPTime"}[kind]
            got = {"number": "float", "switch": "bool", "select": "int64_t", "datetime": "int"}[kind]
            if e.get("lambda"):
                body.append("static optional<%s> r%d(%s x, decltype(it%d) *item) {\n%s\n}" % (out, n, got, n, code(e["lambda"])))
            elif sel:
                body.append("static optional<%s> r%d(%s x, void *) { switch (x) {%s} return {}; }" % (
                    out, n, got, "".join("case %d: return std::string(%s);" % (v, cstr(o)) for o, v in e["optionsmap"].items())))
            else:
                body.append("static optional<%s> r%d(%s x, void *) { return x; }" % (out, n, got))
            w.append("case %d: %s break;" % (n, {
                "number": "w%d(std::stof(a), 0, &it%d);", "switch": "w%d(a == \"1\", 0, &it%d);",
                "select": "w%d(a, b, &it%d);", "datetime": "w%d(ESPTime{0, (uint8_t) (b % 60), (uint8_t) (b / 60)});"}[kind].replace(
                    "%d", str(n)) if put is not None or kind == "datetime" else "w%d(a);" % n))
            r.append("case %d: std::cout << show(r%d(%s, &it%d)); break;" % (n, n, {"number": "std::stof(a)", "switch": "a == \"1\""}.get(kind, "(int64_t) b"), n))
            if kind == "number":
                opts = "item->traits.lo = %r; item->traits.hi = %r;" % (float(e["min_value"]), float(e["max_value"]))
                r2.append('case %d: std::cout << it%d.traits.lo << " " << it%d.traits.hi; break;' % (n, n, n))
            body.append("static void i%d() { auto *item = &it%d; item->addr = %d; %s }" % (n, n, e.get("address", 0), opts))
        own = {"write_holding", "write_holding_bits", "refuse_too_old", "refused_refresh", "relist"}
        lost = used - own - set(self.copies)
        assert not lost, "snippets use ids that this doesn't know: %s" % sorted(lost)
        heads = "".join('#include "%s"\n' % f for f in ("select_list.h", "number_range.h") if os.path.exists(os.path.join(esphome, "common", f)))
        src = HEAD + heads + "".join("static Ent %s;\n" % i for i in sorted(used - own)) + "\n".join(body) + """
int main() {
  %s
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line); std::string op, a; long n, b = 0; in >> op >> n; in >> b; in.get(); std::getline(in, a);
    if (op == "S") { switch (n) { %s } }
    if (op == "W") switch (n) { %s }
    if (op == "R") switch (n) { %s }
    if (op == "L") switch (n) { %s }
    std::cout << std::endl;
  }
}
""" % ("".join("i%d();" % n for n in range(len(self.items))),
            "".join("case %d: %s.state = a.empty() ? NAN : std::stof(a); break;" % (n, i) for n, i in enumerate(sorted(used - own))),
            "\n".join(w), "\n".join(r), "\n".join(r2))
        self.states = sorted(used - own)
        for part in ("select", "number"):
            inc = os.path.join(tmp, "esphome", "components", part)
            os.makedirs(inc, exist_ok=True)
            open(os.path.join(inc, part + ".h"), "w").close()
        with open(os.path.join(tmp, "a.cpp"), "w") as f:
            f.write(src)
        subprocess.run(["g++", "-std=gnu++20", "-O0", "-w", "-I" + tmp, "-I" + os.path.join(esphome, "common"), "-o", os.path.join(tmp, "a"),
                        os.path.join(tmp, "a.cpp")], check=True)
        self.p = subprocess.Popen([os.path.join(tmp, "a")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def ask(self, op, n, b=0, a=""):
        self.p.stdin.write("%s %d %d %s\n" % (op, n, b, a))
        self.p.stdin.flush()
        out = self.p.stdout.readline().rstrip("\n")
        return out.replace("RELIST;", "") if op == "R" else out     # a list or a range that changed

    def seed(self, bank):
        for n, i in enumerate(self.states):
            e = self.copies[i]
            v = bank.get(e["address"])
            self.ask("S", n, 0, "" if v is None else str(v))

    def limits(self, n, bank):
        """the range of a number on this inverter: reading it may narrow the one in the YAML"""
        self.seed(bank)
        if bank.get(self.items[n][1].get("address")) is not None:
            self.read(n, bank)
        return [float(x) for x in self.ask("L", n).split()]

    def write(self, n, b, a):
        """[(register, mask, word)], or why nothing was written"""
        out = []
        for part in filter(None, self.ask("W", n, b, a).split(";")):
            what, *v = part.split()
            v = [int(x) for x in v]
            if what == "H":
                out.append((v[0], 0xFFFF, v[1] & 0xFFFF))
            elif what == "B":
                out.append((v[0], v[1], v[2] & v[1]))
            elif what != "RELIST":
                return what
        return out or "nothing"

    def read(self, n, bank):
        """what the entity shows"""
        kind, e = self.items[n]
        if "address" not in e:
            return self.ask("R", n)
        v = bank[e["address"]]
        if kind == "switch":
            return self.ask("R", n, 0, str(int(v & e.get("bitmask", 0xFFFF) != 0)))
        if kind == "select":
            got = self.ask("R", n, v)               # a lambda that returns {} leaves it to the optionsmap
            return next((o for o, k in e["optionsmap"].items() if k == v), got) if got == "none" else got
        if e["value_type"].startswith("S_") and v > 0x7FFF:
            v -= 0x10000
        mask = e.get("bitmask", 0xFFFFFFFF)
        if mask != 0xFFFFFFFF:
            v = (v & mask) >> (mask & -mask).bit_length() - 1
        return self.ask("R", n, 0, "%.9g" % (v / e.get("multiply", 1)))


def values(kind, e, config, n, bank):
    """[(what a person picks, integer argument, text argument, what it should show)]"""
    if kind == "number":
        (lo, hi), st = config.limits(n, bank), e["step"]
        steps = round((hi - lo) / st)
        for k in sorted({0, 1, steps // 4, steps // 2, 3 * steps // 4, steps - 1, steps} & set(range(steps + 1))):
            v = round(lo + k * st, 6)
            yield v, 0, "%.9g" % v, v
    elif kind == "switch":
        for v in (1, 0, 1):
            yield ("on" if v else "off"), 0, str(v), str(v)
    elif kind == "select":
        config.read(n, bank)                    # makes the list that this inverter has
        for o, v in (e.get("optionsmap") or {o: i for i, o in enumerate(e["options"])}).items():
            yield o, v, o, o
    else:
        for t in (0, 1, 59, 60, 754, 1380, 1439):
            yield "%02d:%02d" % divmod(t, 60), t, "", "%02d:%02d" % divmod(t, 60)


def shows(kind, got, want):
    if kind == "number":
        return got not in ("none", "nan") and abs(float(got) - want) < 1e-3
    return got == str(want)


STATES = {}     # what was set, in order -> (the image after it, its registers)


def after(img, c, snap, todo):
    """the image with these set, as far as it takes them"""
    key = tuple(x[0] for x in todo)
    if key not in STATES:
        img.snap = after(img, c, snap, todo[:-1])[0] if todo else snap
        if todo:
            apply(img, c, STATES[key[:-1]][1], *todo[-1][1:])
        STATES[key] = img.snap, img.bank()
    return STATES[key]


def apply(img, c, now, n, b, a):
    """set one entity and keep it, if the firmware takes it"""
    c.seed(now)
    do = c.write(n, b, a)
    if isinstance(do, str):
        return False
    for reg, mask, word in do:
        if now.get(reg) is None or not img.write(reg, now[reg] & ~mask & 0xFFFF | word):
            return False
        img.keep()
    return True


def unlock(img, c, start, snap, n, r):
    """What has to be set first for a refused value: one other setting, or all with the same unit at one end, or both."""
    _, b, a = r[:3]
    unit = c.items[n][1].get("unit_of_measurement")

    def taken(todo):
        img.snap, now = after(img, c, snap, todo)
        if not apply(img, c, now, n, b, a):
            return False
        now = img.bank()
        c.seed(now)
        return shows(c.items[n][0], c.read(n, now), r[5])
    ones, picks, ends = [], [], {"lowest": [], "highest": []}
    for m, (kind, e) in enumerate(c.items):
        if m == n:
            continue
        if kind == "number" and e.get("unit_of_measurement") == unit:
            for end, v in zip(("lowest", "highest"), c.limits(m, start)):
                x = ("%s = %g" % (e["id"], v), m, 0, "%.9g" % v)
                ones.append(x)
                ends[end].append(x)
        elif kind in ("select", "switch"):
            picks += [("%s = %s" % (e["id"], x[0]), m, x[1], x[2]) for x in list(values(kind, e, c, m, start))[:9]]
    names = sorted(picks, key=lambda x: STATES.get("hits", {}).get(x[0], 0), reverse=True)
    for x in ones + names:
        if taken([x]):
            STATES.setdefault("hits", {}).setdefault(x[0], 1)
            return x[0]
    for first in [[]] + [[x] for x in picks if x[0].startswith(("BatteryType", "GridType", "EPSFreqSet"))]:
        for todo in ends.values():
            if taken(first + todo + todo[::-1]):
                for x in todo[:]:                   # drop what isn't needed
                    rest = [y for y in todo if y is not x]
                    if taken(first + rest + rest[::-1]):
                        todo = rest
                return " and ".join(x[0] for x in first + todo)
    return None


def check(target, config, esphome, part, parts, known):
    """one part of the entities, so that several processes can share a model"""
    out = []
    try:
        img = boot(target)
    except (FileNotFoundError, SystemExit) as e:
        return None, ["no image: %s" % e]
    with tempfile.TemporaryDirectory() as tmp:
        c = Config(config, esphome, tmp)
        if target == "gridboss":
            img.regs = {e["address"] for e in c.copies.values()} | {e["address"] for _, e in c.items if "address" in e}
        start, snap = img.bank(), img.snap
        tried = 0
        for n, (kind, e) in enumerate(c.items):
            if n % parts != part:
                continue

            def say(level, text):
                out.append((level, e["id"], text))
            first = regs = None
            done, skipped, refused, silent = 0, [], [], []
            for name, b, a, want in values(kind, e, c, n, start):
                img.snap = snap
                c.seed(start)
                do = c.write(n, b, a)
                if isinstance(do, str):
                    skipped.append((name, do))
                    if do == "nothing":
                        silent.append((name, b, a, 0, 0, want))
                    continue
                tried += 1
                done += 1
                now = start
                for reg, mask, word in do:
                    if reg not in now or now[reg] is None:
                        say("FAIL", "HR %d isn't served" % reg)
                        break
                    val = now[reg] & ~mask & 0xFFFF | word
                    if not img.write(reg, val):
                        refused.append((name, b, a, reg, val, want))
                        break
                    img.keep()
                    regs = {r for r, _, _ in do}
                    now = img.bank()
                    kept = now[reg] ^ val
                    if kept & ~mask & 0xFFFF:
                        say("FAIL", "%s: other bits of HR %d changed, 0x%04x became 0x%04x" % (name, reg, val, now[reg]))
                    c.seed(now)
                    got = c.read(n, now)
                    if not shows(kind, got, want):
                        say("FAIL", "%s: shows %s afterwards (HR %d = %d, reads %d)" % (name, got, reg, val, now[reg]))
                    more = {r: (start[r], now[r]) for r in now if r in known and r not in regs and now[r] != start[r]}
                    if more:
                        say("ALSO", "%s: changes %s" % (name, ", ".join("HR %d from %s to %s" % (r, *v) for r, v in more.items())))
                    first = reg
            if not done and not refused and silent:         # the snippet itself waits for another setting
                refused, skipped = silent, []
            if refused:
                for r in {refused[0][0]: refused[0], refused[-1][0]: refused[-1]}.values():
                    why = unlock(img, c, start, snap, n, r)
                    names = ", ".join(x[0] if isinstance(x[0], str) else "%g" % x[0] for x in refused)
                    say("LINK" if why else "FAIL", "%s refused%s" % (names, ", %s taken after %s" % (r[0], why) if why else " (HR %d = %d)" % r[3:5]))
            if skipped and not done:
                say("OLD" if all(w == "OLD" for _, w in skipped) else "FAIL", "never written: %s" % sorted({w for _, w in skipped}))
            elif skipped:
                say("SKIP", ", ".join("%s (%s)" % s for s in skipped))
            if kind == "number" and first is not None and e.get("bitmask", 0xFFFFFFFF) == 0xFFFFFFFF:
                k = e.get("multiply", 1)
                lo, hi = c.limits(n, start)
                for side, v in (("below", round(lo * k) - 1), ("above", round(hi * k) + 1)):
                    if not (0 <= v <= 0xFFFF if not e["value_type"].startswith("S_") else -0x8000 <= v <= 0x7FFF):
                        continue
                    img.snap = snap
                    if img.write(first, v & 0xFFFF):
                        img.keep()
                        if img.bank()[first] == v & 0xFFFF:
                            say("WIDER", "the firmware takes %g too, %s the range" % (v / k, side))
        c.p.stdin.close()
        c.p.wait()
    img.snap = snap
    return (tried, len(c.items), start.get(9)), out


def served(model):
    """the holding registers in the data for a model. Some images answer the others with whatever is in the buffer."""
    import yaml
    from dongle_data import parse_key
    out = set()
    for d in ("models", "newer"):
        path = os.path.join(REPO, "docs/wiring/ARM-UART5-dongle/data", d, model + ".yaml")
        if os.path.exists(path):
            with open(path) as f:
                for key in yaml.safe_load(f)["HR"]:
                    if key != "fields":
                        out.update(parse_key(key)[0])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", help="default: all")
    ap.add_argument("--esphome", default=os.path.join(REPO, "..", "lxp-esphome"))
    ap.add_argument("--all", action="store_true", help="show the expected findings too")
    a = ap.parse_args()
    root = os.path.abspath(a.esphome)
    sys.path.insert(0, root + "/tools")
    import entities as E
    want = a.targets or list(TARGETS)
    models = sorted({TARGETS[t] for t in want})
    configs = dict(zip(models, E.resolve_all([(E.ROOT, m, {"settings_read_only": "false"}) for m in models])))
    known = {m: served(m) for m in models}
    bad, parts = 0, 4
    with ProcessPoolExecutor(os.cpu_count(), max_tasks_per_child=1) as pool:     # the boot code keeps one image per process
        jobs = [(t, [pool.submit(check, t, configs[TARGETS[t]], root, i, parts, known[TARGETS[t]]) for i in range(parts)]) for t in want]
        for t, shares in jobs:
            done = [s.result() for s in shares]
            found = [f for _, fs in done for f in fs]
            head = done[0][0] and (sum(h[0] for h, _ in done), *done[0][0][1:])
            if head is None:
                print("== %s: skipped, %s" % (t, found[0]))
                continue
            print("== %s, HR 9 = 0x%04x: %d writes to %d settings" % (t, head[2] or 0, head[0], head[1]))
            seen = 0
            for level, eid, text in found:
                why = explain(t, level, eid, text)
                fail = level in ("FAIL", "ALSO") and not why
                seen += bool(why)
                bad += fail
                if fail or a.all:
                    print("%-5s %s: %s%s" % ("ok" if why else level, eid, text, "  [%s]" % why if why else ""))
            n = {l: sum(f[0] == l for f in found) for l in ("OLD", "SKIP", "WIDER")}
            print("   %d expected findings; %d settings that this firmware is too old for, %d with options left out, %d limits tighter than the firmware's"
                  % (seen, n["OLD"], n["SKIP"], n["WIDER"]), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
