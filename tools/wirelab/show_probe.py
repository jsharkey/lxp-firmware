#!/usr/bin/env python3
"""Print a modbus_probe.py result file in short form: python3 show_probe.py MODEL [test ...]

D = the dongle's framing, P = standard Modbus, then address, function, register and count or value; SN = the test serial."""
import json
import os
import sys
d = json.load(open(os.path.join(os.environ.get("REGVER_DIR", "."), "wirelab", sys.argv[1] + ".json")))
for k in d:
  if sys.argv[2:] and k not in sys.argv[2:]: continue
  print('##',k)
  for a,b,c in d[k]:
    try:
      f=bytes.fromhex(a)
      if len(f) in(18,) and f[2:12]!=b'': a='D%d f%d r%d %d'%(f[0],f[1],f[12]|f[13]<<8,f[14]|f[15]<<8)+('' if f[2:12]==b'1234567890' else ' sn')
      elif len(f)==8: a='P%d f%d r%d %d'%(f[0],f[1],f[2]<<8|f[3],f[4]<<8|f[5])
    except ValueError: pass
    b=b.replace('31323334353637383930','SN')
    print('  ',a[:90],'->',(b[:70]+'..%d'%(len(b)//2) if len(b)>74 else b) or '-',c)
