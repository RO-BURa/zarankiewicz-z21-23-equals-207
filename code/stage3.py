"""Certify every surviving pair of degree sequences, using banned marked-line types only where they were searched."""
import json,time,sys
from itertools import combinations
from profiles import *
def tup(x): return tuple(tuple(a) for a in x)
def g(*a): return {tuple(int(v) for v in s.split()) for s in a}
# type (degrees 8..12) -> degree multisets (8..12) of the missing lines that were searched
BANS={('c',9,(0,0,9,0,0)):g("1 1 9 1 0","0 4 6 2 0","0 4 7 0 1","1 2 7 2 0","0 5 4 3 0","0 5 5 1 1","1 3 5 3 0","1 3 6 1 1","2 1 6 3 0","0 6 2 4 0","0 6 3 2 1","0 6 4 0 2","1 4 3 4 0","0 7 0 5 0"),
('c',9,(0,1,7,1,0)):g("0 3 8 1 0","0 4 7 0 1","0 5 5 1 1","0 6 2 4 0","1 1 9 1 0","1 2 7 2 0","1 2 8 0 1","2 0 8 2 0"),
('c',9,(0,2,5,2,0)):g("0 3 8 1 0","0 4 6 2 0","0 5 4 3 0","1 1 9 1 0","1 2 7 2 0"),
('r',10,(0,9,1,0,0)):g("2 9 2 0 0","3 7 3 0 0","4 5 4 0 0","5 3 5 0 0","3 8 1 1 0","4 6 2 1 0"),
('r',10,(1,8,0,1,0)):g("2 9 2 0 0","3 7 3 0 0","2 10 0 1 0")}
RANGE={'c':11,'r':12}   # largest degree of the parallel lines allowed in the search
def allowed(r,c):
    out=[]
    for (s,d,t),goals in BANS.items():
        cross,own=(r,c) if s=='c' else (c,r)
        if d not in dict(own): continue
        v=[dict(cross).get(x,0) for x in range(8,13)]
        if max(x for x,_ in cross)>12: continue
        m=tuple(a-b for a,b in zip(v,t))
        if min(m)<0 or m not in goals or own[-1][0]>RANGE[s]: continue
        out.append((s,d,tuple((x,k) for x,k in zip(range(8,13),t) if k)))
    return out
COST={9:0,10:0}
def work(a):
    r,c=a; al=allowed(r,c); 
    subs=[s for q in range(len(al)+1) for s in combinations(al,q)] 
    subs=sorted(subs,key=lambda s:(len(s),str(s))); n=0
    full=check((r,c,frozenset(al)))
    if not full[0]: return a,None,full[1]
    for s in subs:
        ok,k=check((r,c,frozenset(s)))
        if ok: return a,s,k
if __name__=='__main__':
    t0=time.time(); P=[(tup(r),tup(c)) for r,c in json.load(open('../run/pairs.json'))]
    lo,hi=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,len(P)); out=[]
    with ProcessPoolExecutor(4) as ex:
        for a,s,k in ex.map(work,P[lo:hi]):
            out.append((a,s,k)); 
            if s is None or s: print(a, 'FAILED' if s is None else [x[0]+str(x[2]) for x in s],'nodes',k,flush=True)
    print(len(out),'pairs; certified without bans',sum(s==() for _,s,_ in out),'with bans',sum(bool(s) for _,s,_ in out),'failed',sum(s is None for _,s,_ in out),'max nodes',max(k for *_,k in out),round(time.time()-t0),'s')
