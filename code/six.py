import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B='bin/'
def six(a):
    p,b,t,lo,hi=a; fam=subprocess.run([B+'fam56',str(p),str(max(1,t-4*b)),'1'],capture_output=True,check=True).stdout
    o=subprocess.run([B+'ten_points',str(hi),str(b),str(t),str(lo),str(p)],input=fam,capture_output=True)
    assert o.returncode==0,(a,o.returncode,o.stderr)
    f=f'cat/six_p{p}_b{b}_t{t}.txt'; open(f,'wb').write(o.stdout); return a,fam.count(b'\n'),o.stdout.count(b'\n')
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(six,[(9,22,82,7,22),(9,20,76,7,20),(10,20,82,7,20),(11,20,87,7,20),(9,22,81,7,22),(10,20,81,7,20),(8,22,75,7,22),(10,22,88,7,22),(11,22,94,7,22)]): print(r,flush=True)
