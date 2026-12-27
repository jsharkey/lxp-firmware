#!/usr/bin/env python3
"""Print decompiled functions of an image from the Ghidra text dumps: python3 fn.py 18kpv 0802ef4c [...]   (needs REGVER_DIR)"""
import glob, os, re, sys
P = {"18kpv": "lux0860", "18kpv2a": "lux1452", "12000xp": "loc_ceaa", "6000xp": "lux1311", "xr60": "eg40266"}
t = open(glob.glob(os.environ["REGVER_DIR"] + "/dec/" + P[sys.argv[1]] + "*.c")[0]).read()
for a in sys.argv[2:]:
    a = a.lower().zfill(8)
    m = re.search(r"// ===== \w+ @%s\n(.*?)(?=\n// ===== |\Z)" % a, t, re.S)
    print("//", a, "\n", re.sub(r"\n\s*\n", "\n", m.group(1)) if m else "none")
