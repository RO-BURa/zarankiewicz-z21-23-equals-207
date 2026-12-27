"""Exact check that no pair of degree sequences survives (main case: all 23 columns have degree >= 8).

Input facts: the table of upper bounds in ubounds.py, and the marked-line exclusions
  row of degree 9: load <= 75;  row of degree 10: load <= 81;  any 11 columns of a row: load <= 86   (load = sum of (column degree - 1))
  column of degree 8: load <= 74; degree 9: <= 81; degree 10: <= 87; any 11 rows of a column: load <= 93 (load = sum of (row degree - 1))
  plus the banned marked-line types listed in BANS, each used only with the degree profiles for which it was searched.
Floating point is used only to propose multipliers and branchings; every exclusion is checked with integers.
"""
import json, sys, time, numpy as np
from functools import lru_cache
from itertools import combinations
from math import comb
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, vstack
from ubounds import ub
W,M,N=208,21,23
def partitions(total, parts, maxpart):
    def rec(t,k,m,cur):
        if t==0: yield tuple(cur); return
        if k==0 or m==0 or t>k*m: return
        for a in range(min(m,t),0,-1): yield from rec(t-a,k-1,a,cur+[a])
    yield from rec(total,parts,maxpart,[])
def seqs(n,other,total):
    """non-increasing degree sequences of n lines (length `other`), all >=8, passing the deletion bounds"""
    for p in partitions(total-8*n,n,other-8):
        d=[8+x for x in p]+[8]*(n-len(p)); s=0; ok=True
        for k,x in enumerate(reversed(d),1):
            s+=x
            if total-s>ub(n-k,other): ok=False; break
        if ok and d[0]+d[1]<=other+(6 if n==M else 7): yield tuple(d)   # common positions: <=6 for rows, <=7 for columns
def counts(d): return tuple(sorted((x,d.count(x)) for x in set(d)))
RB={9:75,10:81}; CB={8:74,9:81,10:87}
def line_ok(d,degs,B,B11):
    """degs: sorted non-increasing degrees of the crossing lines on a line of degree d"""
    if d in B: return sum(degs)-d<=B[d]
    # two columns can share seven rows only if all seven have degree 8; such marks were not searched for d>=11
    # (for d=8,9,10 the load bounds then hold anyway, see README), so no bound is claimed for them
    if d>=11 and B11==93 and degs.count(8)>=7: return True
    if d>=11: return sum(degs[:11])-11<=B11
    return True
def types(d,cnt,side):
    """all ways a line of degree d can meet the crossing lines, as count vectors aligned with cnt"""
    out=[]; B,B11=(RB,86) if side=='r' else (CB,93); base=(M,N) if side=='r' else (N,M)
    degs=[x for x,_ in cnt]
    def rec(i,left,cur):
        if i<0:
            if left: return
            t=tuple(reversed(cur)); seq=[x for x,k in zip(reversed(degs),reversed(t)) for _ in range(k)]
            if not line_ok(d,seq,B,B11): return
            # delete the line together with its j shortest crossing lines
            s=0; low=[x for x,k in zip(degs,t) for _ in range(k)]
            for j,x in enumerate(low,1):
                s+=x
                if W-d-s+j>ub(base[0]-1,base[1]-j): return
            out.append(t); return
        for k in range(min(left,cnt[i][1]),-1,-1): rec(i-1,left-k,cur+[k])
    rec(len(cnt)-1,d,[]); return out
@lru_cache(None)
def best(d,cnt,side):
    """largest crossing degree sum over the allowed types (None if there is no type)"""
    T=types(d,cnt,side); return max((sum(x*k for (x,_),k in zip(cnt,t)) for t in T),default=None)
def quick(r,c):
    """sum over rows of crossing degrees = sum c^2, and transposed"""
    s=0
    for d,k in r:
        b=best(d,c,'r')
        if b is None: return False
        s+=k*b
    if s<sum(k*x*x for x,k in c): return False
    s=0
    for e,k in c:
        b=best(e,r,'c')
        if b is None: return False
        s+=k*b
    return s>=sum(k*x*x for x,k in r)
def system(r,c,bans=()):
    """integer system: list of (int row vector, rhs) meaning row.x<=rhs, with variable upper bounds; x>=0"""
    rt=[(i,t) for i,(d,_) in enumerate(r) for t in types(d,c,'r') if ('r',d,named(c,t)) not in bans]
    ct=[(i,t) for i,(e,_) in enumerate(c) for t in types(e,r,'c') if ('c',e,named(r,t)) not in bans]
    nr,nc=len(rt),len(ct)
    if len({i for i,_ in rt})<len(r) or len({i for i,_ in ct})<len(c): return None
    RT=np.array([t for _,t in rt],dtype=np.int64); CT=np.array([t for _,t in ct],dtype=np.int64)
    RI=np.array([i for i,_ in rt]); CI=np.array([i for i,_ in ct]); Zr=np.zeros(nr,dtype=np.int64); Zc=np.zeros(nc,dtype=np.int64)
    A=[];b=[]
    def le(u,v,z): A.append(np.concatenate([u,v])); b.append(int(z))
    def eq(u,v,z): le(u,v,z); le(-u,-v,-z)
    for i,(d,k) in enumerate(r): eq((RI==i)*1,Zc,k)
    for i,(e,k) in enumerate(c): eq(Zr,(CI==i)*1,k)
    for i in range(len(r)):
        for j in range(len(c)): eq((RI==i)*RT[:,j],-1*((CI==j)*CT[:,i]),0)
    C2=lambda v:v*(v-1)//2; C3=lambda v:v*(v-1)*(v-2)//6
    for T,cnt,side in ((RT,c,0),(CT,r,1)):
        q=len(cnt); S=[s for z in range(1,min(q,5)+1) for s in combinations(range(q),z)] if q<=6 else [s for z in (1,2) for s in combinations(range(q),z)]
        for s in S:
            k=T[:,list(s)].sum(1); m=sum(cnt[i][1] for i in s); f=(lambda v,z: le(v,Zc,z)) if side==0 else (lambda v,z: le(Zr,v,z))
            if m>=3: f(C3(k),2*comb(m,3))      # three crossing lines have at most two common positions
            if m>=2: f(C2(k),6*comb(m,2))      # two crossing lines have at most six common positions
            if m>=2:
                for s2 in S:
                    if not set(s)&set(s2): f(C2(k)*T[:,list(s2)].sum(1),2*comb(m,2)*sum(cnt[i][1] for i in s2))
    hi=[r[i][1] for i in RI]+[c[i][1] for i in CI]
    return np.array(A,dtype=np.int64),b,hi
def named(cnt,t): return tuple((x,k) for (x,_),k in zip(cnt,t) if k)
def farkas(A,b,lo,hi,y):
    """y>=0 integer: contradiction if min over the box of (yA)x exceeds y.b"""
    acc=[0]*A.shape[1]; rhs=0
    for i,m in enumerate(y):
        if m:
            rhs+=m*b[i]; row=A[i]
            for j in np.nonzero(row)[0]: acc[j]+=m*int(row[j])
    return sum(a*(lo[j] if a>0 else hi[j]) for j,a in enumerate(acc))>rhs
def certify(A,b,hi,lo=None,depth=0,stat=None):
    lo=lo or [0]*len(hi); stat['nodes']+=1
    if stat['nodes']>4000: return False
    sc=np.maximum(np.abs(A).max(1),1).astype(float); As=A/sc[:,None]; bs=np.array(b)/sc
    m,n=A.shape
    res=linprog(np.r_[np.zeros(n),1.0],A_ub=csr_matrix(np.c_[As,-np.ones(m)]),b_ub=bs,bounds=[(l,h) for l,h in zip(lo,hi)]+[(0,None)],method='highs')
    if res.status!=0: return False
    if res.fun>1e-9:
        y=-res.ineqlin.marginals/sc
        for S in (10**4,10**7,10**11):
            if farkas(A,b,lo,hi,[max(0,int(round(v*S/max(y.max(),1e-300)))) for v in y]): return True
        if res.fun>1e-6: return False
    x=res.x[:n]; fr=np.abs(x-np.round(x)); j=int(np.argmax(np.minimum(fr,.5)))
    if fr[j]<1e-6: stat['point']=x; return False
    v=int(np.floor(x[j])); h2=list(hi); h2[j]=v; l2=list(lo); l2[j]=v+1
    return certify(A,b,h2,lo,depth+1,stat) and certify(A,b,hi,l2,depth+1,stat)
def check(a):
    r,c,bans=a; s=system(r,c,bans)
    if s is None: return True,0
    st={'nodes':0}; return certify(*s,stat=st),st['nodes']
if __name__=='__main__':
    t0=time.time()
    R=sorted({counts(d) for d in seqs(M,N,W)}); C=sorted({counts(d) for d in seqs(N,M,W)}); print('row sequences',len(R),'column sequences',len(C),round(time.time()-t0),'s',flush=True)
    json.dump([R,C],open('../run/seqs.json','w'))
