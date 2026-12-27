"""Exact check of the case with one column of degree 7.  A = the 21x22 matrix left after deleting it; A has 201 ones.
Row classes are (degree in A, on) where on=1 for the seven rows that meet the deleted column."""
import sys, time
from profiles import *
MIN8=int(sys.argv[1]) if len(sys.argv)>1 else 3      # number of eight-columns of A (cited: at least 3)
EXC=int(sys.argv[2]) if len(sys.argv)>2 else 0       # 1: also use the cited bound 2t+H<=21
def rowseqs():
    out=set()
    for p in partitions(12,21,13):
        d=[9+x for x in p]+[9]*(21-len(p))
        if d[0]+d[1]>28: continue
        cnt=counts(d)
        def rec(i,left,cur):
            if i==len(cnt):
                if left==0: out.add(tuple(sorted(cur)))
                return
            x,k=cnt[i]
            for a in range(min(k,left)+1): rec(i+1,left-a,cur+[((x,o),v) for o,v in ((0,k-a),(1,a)) if v])
        rec(0,7,[])
    return sorted(out)
def colseqs():
    out=[]
    for p in partitions(25,22,13):
        d=[8+x for x in p]+[8]*(22-len(p)); s=0; ok=d[0]+d[1]<=27 and d.count(8)>=MIN8
        for k,x in enumerate(reversed(d),1):
            s+=x; ok=ok and 201-s<=ub(21,22-k) and 208-7-s<=ub(21,22-k)
        if ok: out.append(counts(d))
    return out
def rtypes(cl,cnt):
    d,on=cl; out=[]; degs=[x for x,_ in cnt]
    def rec(i,left,cur):
        if i<0:
            if left: return
            t=tuple(reversed(cur)); low=[x for x,k in zip(degs,t) for _ in range(k)]
            if not line_ok(d,low[::-1],RB,86): return
            s=0
            for j,x in enumerate(low,1):
                s+=x
                if 201-d-s+j>ub(20,22-j): return
            if EXC:
                hi=sum(x>8 for x in low)
                if 2*hi+sum(x-9 for x in low if x>8)>21: return
            out.append(t); return
        for k in range(min(left,cnt[i][1]),-1,-1): rec(i-1,left-k,cur+[k])
    rec(len(cnt)-1,d,[]); return out
def ctypes(e,rc):
    full=[q[0]+q[1] for q,_ in rc]; order=sorted(range(len(rc)),key=lambda i:full[i]); out=[]
    def rec(z,left,cur):
        if z==len(rc):
            if left: return
            t=[0]*len(rc)
            for i,k in zip(order,cur): t[i]=k
            low=[full[i] for i,k in zip(order,cur) for _ in range(k)]
            if not line_ok(e,low[::-1],CB,93): return
            s=0
            for j,x in enumerate(low,1):
                s+=x
                if 208-e-s+j>ub(21-j,22): return
            if sum(k for (q,_),k in zip(rc,t) if q[1])>6: return
            out.append(tuple(t)); return
        for k in range(min(left,rc[order[z]][1]),-1,-1): rec(z+1,left-k,cur+[k])
    rec(0,e,[]); return out
_b={}
def bestr(cl,c):
    if (cl,c) not in _b: _b[cl,c]=max((sum(x*k for (x,_),k in zip(c,t)) for t in rtypes(cl,c)),default=None)
    return _b[cl,c]
def bestc(e,rc):
    if (e,rc) not in _b: _b[e,rc]=max((sum((q[0]+q[1])*k for (q,_),k in zip(rc,t)) for t in ctypes(e,rc)),default=None)
    return _b[e,rc]
def system7(r,c):
    rt=[(i,t) for i,(q,_) in enumerate(r) for t in rtypes(q,c)]; ct=[(i,t) for i,(e,_) in enumerate(c) for t in ctypes(e,r)]
    if len({i for i,_ in rt})<len(r) or len({i for i,_ in ct})<len(c): return None
    nr,nc=len(rt),len(ct); RT=np.array([t for _,t in rt]); CT=np.array([t for _,t in ct]); RI=np.array([i for i,_ in rt]); CI=np.array([i for i,_ in ct])
    Zr=np.zeros(nr,dtype=np.int64); Zc=np.zeros(nc,dtype=np.int64); A=[];b=[]
    def le(u,v,z): A.append(np.concatenate([u,v])); b.append(int(z))
    def eq(u,v,z): le(u,v,z); le(-u,-v,-z)
    for i,(_,k) in enumerate(r): eq((RI==i)*1,Zc,k)
    for i,(_,k) in enumerate(c): eq(Zr,(CI==i)*1,k)
    for i in range(len(r)):
        for j in range(len(c)): eq((RI==i)*RT[:,j],-1*((CI==j)*CT[:,i]),0)
    C2=lambda v:v*(v-1)//2; C3=lambda v:v*(v-1)*(v-2)//6
    for T,cnt,side in ((RT,c,0),(CT,r,1)):
        q=len(cnt); S=[s for z in range(1,min(q,3)+1) for s in combinations(range(q),z)]+([tuple(range(q))] if q>3 else [])
        for s in S:
            k=T[:,list(s)].sum(1); m=sum(cnt[i][1] for i in s); f=(lambda v,z: le(v,Zc,z)) if side==0 else (lambda v,z: le(Zr,v,z))
            if m>=3: f(C3(k),2*comb(m,3))
            if m>=2: f(C2(k),6*comb(m,2))
    k=CT[:,[i for i,(q,_) in enumerate(r) if q[1]]].sum(1); le(Zr,C3(k),35)   # three rows on the 7-column share one more column at most
    return np.array(A,dtype=np.int64),b,[r[i][1] for i in RI]+[c[i][1] for i in CI]
def job(c):
    out=[]; need=sum(k*x*x for x,k in c)
    for r in RS:
        s=0
        for q,k in r:
            v=bestr(q,c)
            if v is None: s=-1; break
            s+=k*v
        if s<need: continue
        s=0
        for e,k in c:
            v=bestc(e,r)
            if v is None: s=-1; break
            s+=k*v
        if s<sum(k*q[0]*(q[0]+q[1]) for q,k in r): continue
        z=system7(r,c); st={'nodes':0}
        out.append((r,z is None or certify(*z,stat=st),st['nodes']))
    return c,out
RS=rowseqs()
if __name__=='__main__':
    t0=time.time(); CS=colseqs(); print('row class sequences',len(RS),'column sequences',len(CS),flush=True); n=bad=0; mx=0
    with ProcessPoolExecutor(4) as ex:
        for c,o in ex.map(job,CS,chunksize=2):
            for r,ok,k in o:
                n+=1; mx=max(mx,k)
                if not ok: bad+=1; print('NOT CERTIFIED',r,c,k,flush=True)
    print('min eights',MIN8,'excess bound',EXC,'pairs checked',n,'not certified',bad,'max nodes',mx,round(time.time()-t0),'s')
