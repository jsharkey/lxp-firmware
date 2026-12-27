#!/usr/bin/env python3
"""
Which exception a read count gets, on every ARM image, both framings (read-only RE tool).

    REGVER_DIR=... python3 read_codes.py        # needs readlab.py beside it; prints the counts that are refused, by start
"""

import readlab as L, collections
for n in L.names():
    l=L.Lab(n); out=[]
    for std in (False,True):
        for f,starts in ((4,(0,100)),(3,(0,200,5000))):
            for s in starts:
                r=[]
                for c in (0,1,40,41,110,111,127,128,150,151):
                    v=l.read(f,s,c,None,std); r.append('%d:%s'%(c,v if isinstance(v,str) else 'ok' if len(v)==c else 'len%d'%len(v)))
                out.append(('std' if std else 'dgl','%s%d'%('IR' if f==4 else 'HR',s),' '.join(x for x in r if not x.endswith(':ok'))))
    g=collections.OrderedDict()
    for a,b,c in out: g.setdefault(c,[]).append(a+' '+b)
    print(n[:18],'App %s'%getattr(l,'app',''),dict((k,', '.join(v)) for k,v in g.items()),flush=True)
