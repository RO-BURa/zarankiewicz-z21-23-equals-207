"""Driver: catalogue generation (parallel over five-block families) and border exclusion."""
import subprocess, sys, os, time
from concurrent.futures import ThreadPoolExecutor
B = os.environ.get('ZBIN', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'bin')) + '/'
def catalogue(points, blocks, total, lo, hi, jobs=4):
    need = total - 4*blocks
    fam = subprocess.run([B+'fam56', str(points), str(max(1, need))], capture_output=True, check=True).stdout.split(b'\n')[:-1]
    if need <= 0: fam.insert(0, b'')
    def w(f): return subprocess.run([B+'ten_points', str(hi), str(blocks), str(total), str(lo), str(points)],
                                    input=f+b'\n', capture_output=True, check=True).stdout.splitlines()
    out = set()
    with ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(w, fam): out.update(r)
    return sorted(out)
if __name__ == '__main__':
    p, b, t, lo, hi = map(int, sys.argv[1:6]); s = time.time()
    c = catalogue(p, b, t, lo, hi, int(sys.argv[7]) if len(sys.argv) > 7 else 4)
    open(sys.argv[6], 'wb').write(b''.join(x+b'\n' for x in c))
    print(p, b, t, lo, hi, len(c), f'{time.time()-s:.1f}s', flush=True)
