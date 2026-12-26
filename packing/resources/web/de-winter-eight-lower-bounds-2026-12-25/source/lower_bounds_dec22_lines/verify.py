"""Check the lower bounds in bounds.csv. Python 3.10 or later and a C++17 compiler with 128-bit integers.

python3 -B verify.py              all counts, first checker
python3 -B verify.py --n 53 89    only these counts
python3 -B verify.py --audit      files and exact weights only, no geometry
python3 -B verify.py --cross      also run the second, slower program
"""
import argparse, csv, hashlib, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = 10**9


def need(ok, message):
    if not ok:
        sys.exit('FAILED: ' + message)


def audit(row):
    """Read one witness and test the counting inequality with exact integers."""
    n = int(row['n'])
    data = (ROOT/'witnesses'/f'{n}.txt').read_text().split()
    v = list(map(int, data))
    m, g, side, T, h, k = v[:6]
    need(m == n and g == G and Q(side, G) == Q(row['side']), f'header of {n}')
    ys, ks, w = v[6:6+h], v[6+h:7+h+k], v[7+h+k:]
    a, b = (h+1)//2, (k+1)//2
    need(len(w) == a*b and min(w) >= 0, f'table of {n}')
    need(all(p < q for p, q in zip(ys, ys[1:])) and all(p < q for p, q in zip(ks, ks[1:])), f'order in {n}')
    need(0 <= ys[0] and ks[0] == 0 and ks[-1] == side, f'range in {n}')
    need(all(p+q == side for p, q in zip(ys, ys[::-1])) and all(p+q == side for p, q in zip(ks, ks[::-1])), f'symmetry in {n}')
    cost = 0
    for i in range(h):
        r = min(i, h-1-i)
        for j in range(k):
            cost += 2 * -(-w[r*b + min(j, k-1-j)] * (ks[j+1]-ks[j]) // G)
    need(0 < cost < n*T, f'weight of {n}')
    need(Q(side, G) > Q(row['previous']), f'no gain at {n}')
    return cost, T


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--n', nargs='+', type=int)
    p.add_argument('--audit', action='store_true')
    p.add_argument('--cross', action='store_true')
    p.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
    p.add_argument('--cxx', default='g++')
    p.add_argument('--portable', action='store_true', help='compile without -march=native')
    o = p.parse_args()
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, 'digest of ' + name)
    rows = [r for r in csv.DictReader((ROOT/'bounds.csv').open()) if not o.n or int(r['n']) in o.n]
    need(rows and (not o.n or len(rows) == len(set(o.n))), 'unknown count')
    for r in rows:
        cost, T = audit(r)
        print(f"s({r['n']}) >= {r['side']}  was {r['previous']}  weight {cost/G:.6f} < {r['n']} x {T/G:.6f}", flush=True)
    if o.audit:
        print('AUDIT ONLY', len(rows), 'counts. The geometry was not checked.')
        return
    start = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        for name in ['check'] + ['cross']*o.cross:
            exe = Path(tmp)/name
            flags = [] if o.portable or os.name == 'nt' else ['-march=native']
            subprocess.run([o.cxx, '-O3', '-std=c++17', '-pthread', '-Wno-psabi', *flags, str(ROOT/'src'/(name+'.cpp')), '-o', str(exe)], check=True)

            def run(*args):
                q = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True)
                return q.returncode, q.stdout.strip().splitlines()
            for r in rows:
                n, side = int(r['n']), Q(r['side'])*G
                file, head = ROOT/'witnesses'/f'{n}.txt', f'PASS n {n} side {side}/{G} '
                if name == 'check':
                    code, out = run(file, o.jobs)
                    need(code == 0 and len(out) == 1 and out[0].startswith(head), f'{name} {n}: {out}')
                else:
                    parts = 32
                    with ThreadPoolExecutor(o.jobs) as pool:
                        for i, (code, out) in enumerate(pool.map(lambda i: run(file, i, parts), range(parts))):
                            need(code == 0 and len(out) == 1 and out[0].startswith(head+f'part {i}/{parts} '), f'{name} {n} part {i}: {out}')
                print(f'{name}: {n} passed, {time.time()-start:.0f} s', flush=True)
    print('COMPLETE', len(rows), 'counts')


if __name__ == '__main__':
    main()
