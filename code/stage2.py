import json,time
from profiles import *
def tup(x): return tuple(tuple(a) for a in x)
t0=time.time(); R,C=json.load(open('../run/seqs.json')); R=[tup(r) for r in R]; C=[tup(c) for c in C]
def rowtab(c): return {d:best(d,c,'r') for d in range(8,20)}
def coltab(r): return {e:best(e,r,'c') for e in range(8,20)}
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: BR=list(ex.map(rowtab,C,chunksize=8)); BC=list(ex.map(coltab,R,chunksize=32))
    print(round(time.time()-t0),'s tables',flush=True)
    P=[]
    for c,br in zip(C,BR):
        need=sum(k*x*x for x,k in c)
        for r,bc in zip(R,BC):
            s=0
            for d,k in r:
                if br[d] is None: s=-1; break
                s+=k*br[d]
            if s<need: continue
            s=0
            for e,k in c:
                if bc[e] is None: s=-1; break
                s+=k*bc[e]
            if s>=sum(k*x*x for x,k in r): P.append((r,c))
    print(len(P),'pairs left',round(time.time()-t0),'s'); json.dump(P,open('../run/pairs.json','w'))
    print('max row',max(r[-1][0] for r,_ in P),'max col',max(c[-1][0] for _,c in P))
