# lines through the mark: k projected lines pairwise meeting in <=1 marked point
import sys
def has(bl,k):
    if k==0: return True
    for i,a in enumerate(bl):
        if len(bl)-i<k: return False
        if has([b for b in bl[i+1:] if (a&b).bit_count()<=1],k-1): return True
    return False
f,k=sys.argv[1],int(sys.argv[2]); n=c=0
for l in open(f):
    n+=1; c+=has(list(map(int,l.split())),k)
print(f,n,'marks; with',k,'-clique:',c)
