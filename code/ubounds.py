"""Upper bounds U(m,n) for z(m,n;3,3), m,n<=23, from cited values closed under averaging deletion."""
from functools import lru_cache
CITED = {(13,14):98,(14,15):112,(15,16):123,(16,17):132,(16,18):137,(17,17):138,(17,18):143,(18,18):150,(18,19):156,(19,19):164,(18,20):163,(18,21):170,(18,22):177,(18,23):184,
 (19,20):171,(19,21):177,(19,22):185,(19,23):192,(20,20):180,(20,21):185,(20,22):193,(20,23):200,(21,21):193,(21,22):201,(21,23):208}
U = {}
for m in range(1,24):
    for n in range(m,24):
        b = m*n if m < 3 else 10**9
        if m >= 3:
            # Roman-type bound: sum over columns C(c,3) <= 2 C(m,3); columns convex
            def cap(a,k): # k lines of length a, max total with sum C(x,3)<=2*C(a,3)
                t, s, lev = 2*(a*(a-1)*(a-2)//6), 0, 0
                while lev < a:
                    cost = lev*(lev-1)//2
                    if cost*k <= t: s += k; t -= cost*k; lev += 1
                    else: s += t//cost; break
                return s
            b = min(cap(m,n), cap(n,m))
            for (x,y) in ((m-1,n),(m,n-1)):
                x1,y1 = min(x,y),max(x,y)
                if (x1,y1) in U:
                    # averaging: (deleted-dimension size k): (k-1) w <= k U
                    k = m if (x,y)==(m-1,n) else n
                    b = min(b, k*U[x1,y1]//(k-1))
        b = min(b, CITED.get((m,n), 10**9)); U[m,n] = b
for _ in range(3):
    for m in range(22,0,-1):
        for n in range(22,m-1,-1):
            U[m,n] = min(U[m,n], U[m,n+1], U[m+1,n] if m+1<=n else 10**9)
def ub(m,n):
    if m<=0 or n<=0: return 0
    return U[min(m,n),max(m,n)]
if __name__=='__main__':
    for m in (14,15,16,17,18,19,20,21): print(m,[ub(m,n) for n in range(8,24)])
