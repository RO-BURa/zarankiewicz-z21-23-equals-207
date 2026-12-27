"""Differential test heavy vs borders on random small projections (k lines of one degree, or two degrees)."""
import random, subprocess, sys
from itertools import combinations
random.seed(int(sys.argv[1])); from collections import Counter
C=Counter()
for it in range(int(sys.argv[2])):
    n=random.randint(11,15); p=random.randint(7,10); d=random.randint(5,7); k=random.randint(3,9)
    bl=[]
    for _ in range(n):
        for t in range(200):
            b=0
            for j in random.sample(range(p),min(p,random.randint(3,5))): b|=1<<j
            if all((b&x).bit_count()<=2 for x in bl): break
        else: b=0
        bl.append(b)
    line=' '.join(map(str,bl))+'\n'
    ld=[sum(b>>j&1 for b in bl) for j in range(p)]
    w=sum(ld)+p+k*d   # inside: every marked line also has the marked position
    a=subprocess.run(['bin/borders','inside',str(p),str(n),str(k),str(d),str(d),str(w),'--gain'],input=line,capture_output=True,text=True,timeout=60)
    g=['0']*(d-8 if d>8 else 0)
    # heavy counts goal degrees from 8, so shift via env variable
    b=subprocess.run(['bin/heavyd',str(p),str(n),'0',str(n+9),str(d),' '.join(['0']*d+[str(k)])],input=line,capture_output=True,text=True,timeout=60)
    assert a.returncode==0==b.returncode,(a.stderr,b.stderr)
    x='completion' in a.stdout; y='open 1' in b.stdout; C[x,y]+=1
    if x!=y: print('MISMATCH',line,k,d,x,y)
print(C)
