#!/usr/bin/env python3
"""Build the workbench that the register tools need: every factory image as a flat file, with its Ghidra dumps.

    python3 tools/workbench.py images                 # flat images of every version in data/versions/, about 10 s
    python3 tools/workbench.py ghidra [PART ...]      # import, analyze and dump the images whose name has one of these parts
    python3 tools/workbench.py status                 # what is there
    python3 tools/workbench.py env                    # the exports the other tools want

It reads ../lxp-factory (LXP_FACTORY) and writes to $LXP_WORK (default ../work, outside every repo: all of it is proprietary):

    rv/img/NAME.bin rv/refs/NAME.txt rv/dec/NAME.c    REGVER_DIR, for tools/regver.py, regs18k2a.py and others
    gb/NAME.bin                                       GRIDBOSS_IMAGES
    dsp/NAME.bin, dspdump/NAME.refs.txt, NAME.c       the DSP images and their dumps
    proj/NAME/NAME.gpr                                one Ghidra project per image, so runs in parallel don't lock each other

and the reference images into reference/ (gitignored). Ghidra (GHIDRA_HOME, docs/56 "Ghidra setup used") is needed only for `ghidra`.
JOBS=n sets how many imports run at once (default 3; each takes 2 to 3 GB).
"""
import concurrent.futures
import glob
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
FACTORY = os.environ.get("LXP_FACTORY", os.path.join(ROOT, "..", "lxp-factory"))
WORK = os.path.abspath(os.environ.get("LXP_WORK", os.path.join(ROOT, "..", "work")))
RV = os.path.join(WORK, "rv")
# data/versions name: the file, where the archive has it under another name
REFERENCE = {"ceaa-07xx_vE_260214": "loc_ceaa-07xx", "ccaa-xx12xx_comm_250806": "lux1311_", "FAAB-1Bxx_20240528_App": "lux0860_",
             "FCAA-07xx_M3_App_20260713": "eg40266_"}


def plain(path):
    """A file name as versions/ writes it."""
    return re.sub(r"[^\w.-]+", "_", re.sub(r"(_ENC)?(\.unpacked)?\.hex$", "", os.path.basename(path)))


def names():
    """[(model, cpu, version, name)] of every image, once: the 18kPV's Apps are listed under two names."""
    import yaml
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "docs/wiring/ARM-UART5-dongle/data/versions/*.yaml"))):
        with open(path, encoding="utf-8") as h:
            data = yaml.safe_load(h)
        for cpu, images in data["images"].items():
            every = [i["name"] for i in images]
            out += [(data["model"], cpu, i["version"], i["name"]) for i in images
                    if not any(o != i["name"] and o.endswith("_" + i["name"]) for o in every)]
    return out


def sources():
    found = {}
    for path in sorted(glob.glob(os.path.join(FACTORY, "**", "*.hex"), recursive=True), key=lambda p: ("firmware_archive" not in p, p)):
        found.setdefault(plain(path), path)
    return found


def source_of(name, found):
    if name in found:
        return found[name]
    short = re.sub(r"^loc_", "", name)
    hits = [p for n, p in found.items() if n == short or n.lower() == short.lower()]
    if not hits:  # "CCAA-xx0A" is CCAA-xxxx0A_...
        m = re.fullmatch(r"CCAA-xx(\w\w)", short)
        hits = [p for n, p in found.items() if m and re.search(rf"CCAA-xxxx{m[1]}_", n)]
    return hits[0] if hits else None


def paths(cpu, name):
    if cpu == "arm":
        return os.path.join(RV, "img", name + ".bin"), os.path.join(RV, "refs", name + ".txt"), os.path.join(RV, "dec", name + ".c")
    return os.path.join(WORK, "dsp", name + ".bin"), os.path.join(WORK, "dspdump", name + ".refs.txt"), os.path.join(WORK, "dspdump", name + ".c")


def app_base(img):
    """Where the App's vector table is: the highest place that looks like one (a bootloader's may come first)."""
    with open(img, "rb") as h:
        b = h.read()
    hits = []
    for at in range(0, len(b) - 0x100, 0x400):
        v = struct.unpack_from("<16I", b, at)
        if 0x20000000 < v[0] <= 0x20040000 and all(x & 1 and 0x08000000 < x < 0x08000000 + len(b) for x in (*v[1:7], v[11], v[14], v[15])):
            hits.append(0x08000000 + at)
    return hits[-1]


def dsp_base(model):
    return 0x3E8000 if model == "6000XP" else 0x80000


def byte_addressed(path):
    """Whether a DSP hex file counts bytes. Only CEAA-xx09's layout doesn't, and it alone starts at record 0x0008 (tools/dsp_hex2bin.py)."""
    with open(path) as h:
        return next(line for line in h if line.startswith(":02000004"))[9:13] != "0008"


def images():
    found, missing = sources(), []
    for d in (*(os.path.join(RV, x) for x in ("img", "refs", "dec", "work")), *(os.path.join(WORK, x) for x in ("dsp", "dspdump", "proj", "gb"))):
        os.makedirs(d, exist_ok=True)
    for model, cpu, _, name in names():
        src, out = source_of(name, found), paths(cpu, name)[0]
        if not src:
            missing.append(name)
            continue
        if not os.path.exists(out):
            if cpu == "arm":
                cmd = ["hex2bin.py", src, out]
            else:
                cmd = ["dsp_hex2bin.py", src, out, *(["--byte-addressed"] if byte_addressed(src) else []), "--base", hex(dsp_base(model))]
            subprocess.run([sys.executable, os.path.join(HERE, cmd[0]), *cmd[1:]], check=True, stdout=subprocess.DEVNULL)
        for link in [os.path.join(WORK, "gb", name + ".bin")] * (model == "GridBOSS") + [
                os.path.join(ROOT, "reference", ref + ".bin") for ref, part in REFERENCE.items() if cpu == "arm" and name.startswith(part)]:
            if not os.path.lexists(link):
                os.symlink(out, link)
    status()
    if missing:
        sys.exit("no file found for: " + ", ".join(missing))


def dump(model, cpu, name):
    img, refs, dec = paths(cpu, name)
    if os.path.exists(refs) and os.path.exists(dec):
        return f"{name}: already there"
    proj, log = os.path.join(WORK, "proj", name), os.path.join(WORK, "proj", name + ".log")
    os.makedirs(proj, exist_ok=True)
    home = os.environ["GHIDRA_HOME"]
    env = {**os.environ, "REF_OUT": refs + ".tmp", "DEC_OUT": dec + ".tmp", "MAXMEM": "3G"}
    if cpu == "arm":
        how = ["-processor", "ARM:LE:32:Cortex", "-cspec", "default", "-loader", "BinaryLoader", "-loader-baseAddr", "0x08000000",
               "-scriptPath", os.path.join(HERE, "ghidra"), "-preScript", "SeedCortexM.java", hex(app_base(img))]
    else:
        scripts = os.environ["C28X_SCRIPTS"]
        how = ["-processor", "TMS320C28x:LE:32:default", "-loader", "BinaryLoader", "-loader-baseAddr", hex(dsp_base(model)),
               "-scriptPath", scripts + ";" + os.path.join(HERE, "ghidra"),
               "-preScript", *{"6000XP": ["SetupF2803x.java"], "12000XP": ["SetupF28003x.java"]}.get(model, ["SetupF28377D.java", "CPU1"]), "-preScript", "SeedFunctions.java"]
    with open(log, "w") as h:
        subprocess.run([os.path.join(home, "support", "analyzeHeadless"), proj, name, "-import", img, *how, "-overwrite", "-max-cpu", "2",
                        "-postScript", "FillGaps.java", "-postScript", "DumpRefs.java", "-postScript", "DecAll.java"], env=env, stdout=h, stderr=subprocess.STDOUT)
    with open(log, errors="replace") as h:          # a run that was stopped leaves cut-off files
        whole = "Save succeeded" in h.read()
    for part in (refs, dec):
        if not whole or not os.path.exists(part + ".tmp"):
            return f"{name}: FAILED, see {log}"
        os.replace(part + ".tmp", part)
    return f"{name}: done"


def ghidra(parts):
    todo = [(m, c, n) for m, c, _, n in names() if not parts or any(p in n for p in parts)]
    if parts:
        todo.sort(key=lambda t: min(i for i, p in enumerate(parts) if p in t[2]))
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
        for line in pool.map(lambda t: dump(*t), todo):
            print(line, flush=True)


def status():
    have = {}
    for model, cpu, _, name in names():
        row = have.setdefault((model, cpu), [0, 0, 0])
        row[0] += 1
        row[1] += os.path.exists(paths(cpu, name)[0])
        row[2] += all(map(os.path.exists, paths(cpu, name)[1:]))
    for (model, cpu), (n, img, dumps) in have.items():
        print(f"{model:9s} {cpu}: {n} images, {img} converted, {dumps} dumped")


def env():
    print(f"export LXP_WORK={WORK} REGVER_DIR={RV} GRIDBOSS_IMAGES={WORK}/gb")
    print("export GHIDRA_HOME=... C28X_SCRIPTS=<the C28x module>/ghidra_scripts")
    print(f"export DSP_PROJECT={WORK}/proj/NAME/NAME/NAME.bin   # one of: " + ", ".join(sorted(
        os.path.basename(p)[:-4] for p in glob.glob(os.path.join(WORK, "proj", "*.log")) if "xx" in p)))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in ("images", "ghidra", "status", "env"):
        sys.exit(__doc__)
    ghidra(sys.argv[2:]) if what == "ghidra" else globals()[what]()
