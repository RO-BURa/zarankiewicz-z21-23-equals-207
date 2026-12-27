"""Positive controls: every marked line of known K33-free matrices must be reported open by heavy and by borders."""
import subprocess, sys, random
from itertools import combinations
import os; R=os.environ.get('ZDAVIES','../zarankiewicz-numbers')+'/'
def read(f): 
    return [[int(x) for x in l.replace(' ','')] for l in open(f).read().split('\n') if l.strip() and set(l.replace(' ','').strip())<={'0','1'}]
sq=read(R+'z23-k33/witness-225.txt'); assert len(sq)==23 and sum(map(sum,sq))==225
rows=sorted(sq,key=sum,reverse=True); random.seed(5)
def call(cmd,line,t):
    try: r=subprocess.run(cmd,input=line,capture_output=True,text=True,timeout=t); return r.stdout if r.returncode==0 else 'ERR '+r.stderr
    except subprocess.TimeoutExpired: return 'TIMEOUT'
def one(a):
    side,line,p,N,deg,od,g,w=a; out={}
    for H in (9,10):
        o=call(['bin/heavy',str(p),str(N),str(min(od)),str(max(od)),str(H),' '.join(map(str,g))],line,4); out[side,p,'heavy',H]='open' if 'open 1' in o else 'T' if o=='TIMEOUT' else 'POOL' if o.startswith('ERR') else 'EXCLUDED'
    o=call(['bin/borders','inside',str(p),str(N),str(len(deg)),str(min(deg)),str(max(deg)),str(w),'--gain'],line,4); out[side,p,'borders']='open' if 'completion' in o else 'T' if o=='TIMEOUT' else 'POOL' if o.startswith('ERR') else 'EXCLUDED'
    return out
def jobs(M):
    w=sum(map(sum,M))
    for side,A in (('row',M),('col',[list(x) for x in zip(*M)])):
        for i,a in enumerate(A):
            pts=[j for j,v in enumerate(a) if v]; oth=[j for j,v in enumerate(a) if not v]; N=len(A)-1
            masks=[sum(1<<k for k,j in enumerate(pts) if b[j]) for t,b in enumerate(A) if t!=i]
            deg=[sum(A[t][j] for t in range(len(A))) for j in oth]; od=[sum(b) for b in A]
            if min(deg)<8: continue
            yield side,' '.join(map(str,masks))+'\n',len(pts),N,deg,od,[deg.count(d) for d in range(8,15)],w
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    from collections import Counter
    wit={'225 minus two rows (207, 21x23)':rows[:21]}
    for f in sys.argv[1:]:
        try: wit[f]=read(R+f)
        except Exception as e: print(f,e)
    for name,M in wit.items():
        c=Counter()
        with ThreadPoolExecutor(2) as ex:
            for o in ex.map(one,jobs(M)):
                for k,v in o.items(): c[k+(v,)]+=1
        print(name); print('   ',sorted(c.items(),key=str),flush=True)
