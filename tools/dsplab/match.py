"""match.py REFIMG ADDR TARGET...: the functions of other images most like a given one (decompiled text, names removed)"""
import sys,re,glob
from collections import Counter
import os; D=[os.environ['LXP_WORK']+'/dspdump/']
def load(n):
    f=[x for d in D for x in glob.glob(d+'*.c') if n in x][0]
    return {p[4:12]:p for p in open(f).read().split('// ===== ')[1:]}
def bag(p):
    p=re.sub(r'[a-zA-Z_]*DAT_\w+','D',p);p=re.sub(r'FUN_\w+','F',p);p=re.sub(r'LAB_\w+','L',p);p=re.sub(r'\b[a-z]+Stack\w*|\b[a-z]+Var\d+|param_\d','v',p)
    t=re.findall(r'\w+|[^\s\w]+',p); return Counter(zip(t,t[1:],t[2:]))
def sim(a,b):
    n=sum((a&b).values()); return 2*n/(sum(a.values())+sum(b.values()) or 1)
if __name__=='__main__':
    ref=bag(load(sys.argv[1])[sys.argv[2].zfill(8)])
    for t in sys.argv[3:]:
        r=sorted(((sim(ref,bag(p)),a) for a,p in load(t).items() if abs(len(p))>0),reverse=True)[:3]
        print(t,' '.join('%s:%.2f'%(a[-5:],s) for s,a in r))
