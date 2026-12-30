#!/usr/bin/env python3
"""
The change log pages, docs/changelog/<model>.md, from data/changelog/<model>/*.yaml (docs/82).

    python3 tools/changelog_docs.py            write the pages
    python3 tools/changelog_docs.py --check    are they current, and is the data sound? Exit code 1 if not

One file per step, <cpu>-<from>-<to>.yaml, a list of entries with the fields of FIELDS below. A build of the same version has a suffix, as in
arm-21-21b.yaml. jumps.yaml, if there, lists what to expect when versions are skipped, mixed or taken back: when, what, who, proof, evidence.
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs/wiring/ARM-UART5-dongle/data/changelog")
OUT = os.path.join(ROOT, "docs/changelog")
MODELS = {"12000xp": "12000XP", "6000xp": "6000XP", "18kpv": "18kPV", "xr60": "XR 60", "gridboss": "GridBOSS"}
FIELDS = {"at": True, "cpu": True, "area": True, "what": True, "before": True, "who": True, "registers": False, "builds": False, "notes": True,
          "proof": True, "confidence": False, "evidence": True, "open": False}
VALUES = {"cpu": ("arm", "dsp"), "proof": ("emulated", "static", "inferred"), "notes": ("announced", "partly", "silent", "none"),
          "confidence": ("high", "medium", "low"),
          "area": ("battery", "pv", "grid", "generator", "off-grid", "parallel", "protection", "screen", "modbus", "update", "other")}
NOTES = {"announced": "", "partly": "**partly announced**", "silent": "**silent**", "none": ""}
JUMP = ("when", "what", "who", "proof", "evidence")


def problems(path, entries):
    name = re.fullmatch(r"(arm|dsp)-([0-9A-F]{2}\w*)-([0-9A-F]{2})(\w*)\.yaml", os.path.basename(path))
    if not name:
        return ["the file name isn't <cpu>-<from>-<to>.yaml"]
    out = []
    for n, e in enumerate(entries, 1):
        out += ["entry %d: no %s" % (n, f) for f, must in FIELDS.items() if must and e.get(f) in (None, "")]
        out += ["entry %d: unknown field %s" % (n, f) for f in e if f not in FIELDS]
        out += ["entry %d: %s can't be %r" % (n, f, e[f]) for f, ok in VALUES.items() if e.get(f) and e[f] not in ok]
        if e.get("at") != int(name[3], 16) or e.get("cpu") != name[1]:
            out.append("entry %d: at and cpu don't fit the file name" % n)
        if re.search(r"\b(FUN|DAT|LAB)_[0-9a-f]{6,}|\b[iup]+Var\d|undefined[124]\b", str(e)):
            out.append("entry %d: looks like decompiled code" % n)
    return out


def line(text):
    return re.sub(r"\s+", " ", str(text)).strip().replace("|", "\\|")


def page(model, steps, jumps):
    title = MODELS[model]
    count = [e for _, es in steps for e in es]
    silent = sum(e["notes"] == "silent" for e in count)
    out = ["# %s firmware: what changed" % title, "",
           "<!-- Written by tools/changelog_docs.py from docs/wiring/ARM-UART5-dongle/data/changelog/%s/. Don't edit this page. -->" % model, "",
           "Each version listed here was compared function by function with the one before it (how: [docs/82](../82-firmware-lineage-and-changelog-plan.md)). "
           "%d changes, newest first. " % len(count) + ("There are no vendor's notes for this model to compare with." if count and all(e["notes"] == "none" for e in count) else
           "**Silent** means that the vendor's notes don't mention it (%d of them)." % silent), "",
           "The App is the ARM firmware with the menus, Modbus and battery protocols. The DSP controls the power. Their version numbers are separate, in hexadecimal. "
           "*Emulated*: the factory code was run. *Static*: it was read. *Inferred*: a conclusion. Nothing here was tried on a real inverter.", ""]
    if jumps:
        out += ["## Skipping, mixing and going back", "", "| when | what happens | who | proof |", "|---|---|---|---|"]
        out += ["| %s | %s | %s | %s |" % tuple(line(j[f]) for f in JUMP[:4]) for j in jumps] + [""]
    for cpu, name in (("arm", "App"), ("dsp", "DSP")):
        mine = [(p, es) for p, es in steps if p.startswith(cpu)]
        for p, es in reversed(mine):
            _, a, b = p[:-5].split("-")
            out += ["## %s %s (from %s)" % (name, b, a), ""]
            for e in es or []:
                tail = [", ".join(map(str, e.get("registers") or [])), NOTES[e["notes"]], e["proof"] + ("" if e.get("confidence", "high") == "high" else ", %s confidence" % e["confidence"])]
                out.append("- **%s:** %s *Before:* %s *Who:* %s (%s)" % (e["area"].capitalize() if e["area"] != "pv" else "PV", line(e["what"]), line(e["before"]), line(e["who"]), "; ".join(t for t in tail if t)))
                if e.get("builds"):
                    out.append("  *Only in:* " + ", ".join("`%s`" % x for x in e["builds"]))
                if e.get("open"):
                    out.append("  *Open:* " + line(e["open"]))
            out += [] if es else ["No change that anyone could notice."]
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(check):
    bad, pages, index = [], {}, []
    for model in MODELS:
        steps, jumps = [], []
        for path in sorted(glob.glob(os.path.join(DATA, model, "*.yaml"))):
            with open(path, encoding="utf-8") as h:
                data = yaml.safe_load(h) or []
            rel = os.path.relpath(path, ROOT)
            if path.endswith("jumps.yaml"):
                jumps = data
                bad += ["%s: jump %d: no %s" % (rel, n, f) for n, j in enumerate(data, 1) for f in JUMP if not j.get(f)]
                continue
            found = problems(path, data)
            bad += ["%s: %s" % (rel, p) for p in found]
            if not found:
                steps.append((os.path.basename(path), data))
        if steps:
            pages[model + ".md"] = page(model, steps, jumps)
            every = [e for _, es in steps for e in es]
            index.append("| [%s](%s.md) | %d | %d | %s |" % (MODELS[model], model, len(steps), len(every),
                         "no vendor's notes" if all(e["notes"] == "none" for e in every) else sum(e["notes"] == "silent" for e in every)))
    pages["README.md"] = "\n".join(["# Firmware change logs", "", "<!-- Written by tools/changelog_docs.py. -->", "",
                                    "What each firmware version changed, read from the factory images, with the changes that the vendor never mentioned.", "",
                                    "| model | steps | changes | silent |", "|---|---|---|---|", *index, ""])
    if bad:
        print("\n".join(bad))
        return 1
    os.makedirs(OUT, exist_ok=True)
    stale = 0
    for name, text in pages.items():
        path = os.path.join(OUT, name)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != text:
            stale += 1
            if check:
                print("%s is out of date: run make dongle-docs" % os.path.relpath(path, ROOT))
            else:
                with open(path, "w", encoding="utf-8") as h:
                    h.write(text)
    print("%d change log pages, %d %s" % (len(pages), stale, "out of date" if check else "written"))
    return bool(check and stale)


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
