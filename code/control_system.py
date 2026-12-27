"""Positive control for the integer systems: the type counts of real matrices must satisfy every constraint."""
import os, sys, numpy as np, profiles as P
from control import read, R
P.line_ok=lambda *a: True
def test(M,name):
    P.M,P.N=len(M),len(M[0]); P.W=sum(map(sum,M))
    rd=[sum(a) for a in M]; cd=[sum(a) for a in zip(*M)]; r,c=P.counts(rd),P.counts(cd)
    # types() uses the deletion table: it must accept every real line as well
    A,b,hi=P.system(r,c); rt=[(i,t) for i,(d,_) in enumerate(r) for t in P.types(d,c,'r')]; ct=[(i,t) for i,(e,_) in enumerate(c) for t in P.types(e,r,'c')]
    ix={('r',)+a:k for k,a in enumerate(rt)}; ix.update({('c',)+a:len(rt)+k for k,a in enumerate(ct)}); x=np.zeros(len(ix),dtype=np.int64)
    for a,d in zip(M,rd): x[ix['r',[y for y,_ in r].index(d),tuple(sum(1 for v,e in zip(a,cd) if v and e==y) for y,_ in c)]]+=1
    for a,e in zip(zip(*M),cd): x[ix['c',[y for y,_ in c].index(e),tuple(sum(1 for v,d in zip(a,rd) if v and d==y) for y,_ in r)]]+=1
    print(name,P.W,P.M,'x',P.N,'constraints',len(b),'violated',int((A@x>np.array(b)).sum()),flush=True)
sq=sorted(read(R+'z23-k33/witness-225.txt'),key=sum,reverse=True)
test(sq[:21],'225 minus two rows'); test([list(a) for a in zip(*sorted(map(list,zip(*sq)),key=sum,reverse=True)[:21])][:21] and sq[:22],'225 minus one row')
for f in ('z21x22-k33/witness-201.txt','z21-k33/witness-193.txt','z20x21-k33/witness-185.txt','z18x19-k33/witness-156.txt','z23x24-k33/witness-230.txt'): test(read(R+f),f)
