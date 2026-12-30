"""Check the lower bounds in bounds.csv. Python 3.10 or later and a C++17 compiler with 128-bit integers.

python3 -B verify.py                 everything
python3 -B verify.py --n 459 809     only the weight patterns behind these counts
python3 -B verify.py --audit         files, totals and repeating patterns only, no geometry
"""
import argparse, csv, hashlib, math, os, subprocess, sys, tempfile, time
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = 10**9               # lengths, T and line densities are in units of 1/G
D = 2**24               # cell densities are in units of 1/D


def need(ok, message):
    if not ok:
        sys.exit('FAILED: ' + message)


def rows():
    return list(csv.DictReader((ROOT/'bounds.csv').open()))


def read(lines):
    """One witness: side N, threshold T, knots K, line heights Y, cell densities A, line densities B, depth c."""
    g, N, T, k, h = map(int, lines[0].split())
    K, Y = list(map(int, lines[1].split())), list(map(int, lines[2].split()))
    a, b = (k+1)//2, (h+1)//2
    assert g == G and T > 0 and len(K) == k+1 and len(Y) == h and len(lines) == 3+a+b
    assert K[0] == 0 and K[-1] == N and all(p < q for p, q in zip(K, K[1:])) and all(p+q == N for p, q in zip(K, K[::-1]))
    assert Y[0] >= 0 and all(p < q for p, q in zip(Y, Y[1:])) and all(p+q == N for p, q in zip(Y, Y[::-1]))
    cells = [list(map(int, x.split())) for x in lines[3:3+a]]
    lin = [list(map(int, x.split())) for x in lines[3+a:]]
    assert all(len(r) == a-i for i, r in enumerate(cells)) and all(len(r) == a for r in lin) and min(map(min, cells+lin)) >= 0
    fold = [min(i, k-1-i) for i in range(k)]
    A = [[cells[min(p, q)][abs(p-q)] for q in fold] for p in fold]
    B = [[lin[min(i, h-1-i)][q] for q in fold] for i in range(h)]
    c = (N-G-math.isqrt(2*G*G)-1)//(2*G)*G          # the largest whole number with N >= 2c + 1 + sqrt(2)
    return dict(N=N, T=T, K=K, Y=Y, A=A, B=B, c=c)


def repeats(w):
    """The pattern repeats with period 1 between c and N - c. The symmetry in x and y covers the other coordinate."""
    N, K, Y, A, B, c = (w[x] for x in ('N', 'K', 'Y', 'A', 'B', 'c'))
    knot = {x: i for i, x in enumerate(K)}
    assert c >= G and N >= 2*c+G and (N-2*c-G)**2 >= 2*G*G
    assert c in knot and N-c in knot and c+G in knot and N-c-G in knot
    inside = [x for x in K if c <= x <= N-c]
    assert all(x+G in knot for x in inside if x+G <= N-c) and all(x-G in knot for x in inside if x-G >= c)
    a, b = knot[c], knot[N-c-G]
    d = knot[c+G]-a
    assert all(r[j] == r[j+d] for r in A+B for j in range(a, b))
    line = {y: B[i] for i, y in enumerate(Y) if any(B[i])}
    for y in line:
        if c <= y <= N-c:
            assert y+G > N-c or line.get(y+G) == line[y]
            assert y-G < c or line.get(y-G) == line[y]


def weight(w, x0, x1, y0, y1):
    """Weight with x in [x0, x1) and y in [y0, y1), in units of 1/(D G^2)"""
    K, Y, A, B = (w[x] for x in ('K', 'Y', 'A', 'B'))
    X = [max(0, min(q, x1)-max(p, x0)) for p, q in zip(K, K[1:])]
    Z = [max(0, min(q, y1)-max(p, y0)) for p, q in zip(K, K[1:])]
    s = sum(z*sum(a*x for a, x in zip(r, X)) for z, r in zip(Z, A) if z)
    for y, r in zip(Y, B):
        if y0 <= y < y1:
            s += D*sum(b*x for b, x in zip(r, X))
        if x0 <= y < x1:
            s += D*sum(b*z for b, z in zip(r, Z))
    return s


def totals(w):
    """C0, S and Q of PROOF.md, Section 2, as multiples of T"""
    N, c, u = w['N'], w['c'], D*G*w['T']
    return (Q(weight(w, 0, N+1, 0, N+1), u), Q(weight(w, c, c+G, 0, N+1), u), Q(weight(w, c, c+G, c, c+G), u))


def audit(name, group):
    w = read((ROOT/'witnesses'/f'{name}.txt').read_text().splitlines())
    need(Q(w['N'], G) == Q(name), 'side of ' + name)
    if any(int(r['m']) for r in group):             # longer boards need a pattern that repeats
        try:
            repeats(w)
        except AssertionError:
            need(False, 'the pattern does not repeat in ' + name)
    C, S, P = totals(w)
    for r in group:
        n, m = int(r['n']), int(r['m'])
        need(m >= 0 and Q(r['side']) == Q(name)+m, f'side for {n}')
        need(C+2*m*S+m*m*P < n, f'weight for {n}')
        need(Q(r['side']) > Q(r['previous']), f'no gain at {n}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--n', nargs='+', type=int)
    p.add_argument('--audit', action='store_true')
    p.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
    p.add_argument('--cxx', default='g++')
    p.add_argument('--portable', action='store_true', help='compile without -march=native')
    o = p.parse_args()
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, 'digest of ' + name)
    table = [r for r in rows() if not o.n or int(r['n']) in o.n]
    need(table and (not o.n or len(table) == len(set(o.n))), 'unknown count')
    groups = {}
    for r in table:
        groups.setdefault(r['witness'], []).append(r)
    for name in groups:
        audit(name, groups[name])
    print(f'{len(groups)} weight patterns are light enough for {len(table)} counts, and repeat where longer boards need it', flush=True)
    if o.audit:
        print('AUDIT ONLY. The geometry was not checked.')
        return
    start = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/'check'
        flags = [] if o.portable or os.name == 'nt' else ['-march=native']
        subprocess.run([o.cxx, '-O3', '-std=c++17', '-pthread', '-Wno-psabi', *flags, str(ROOT/'src/check.cpp'), '-o', str(exe)], check=True)
        for i, name in enumerate(groups, 1):
            q = subprocess.run([str(exe), str(ROOT/'witnesses'/f'{name}.txt'), str(o.jobs)], capture_output=True, text=True)
            out = q.stdout.strip().splitlines()
            need(q.returncode == 0 and len(out) == 1 and out[0].startswith(f'PASS side {Q(name)*G}/{G} '), f'{name}: {out}')
            print(f'{i}/{len(groups)} board {name} passed, {time.time()-start:.0f} s, counts', *(r['n'] for r in groups[name]), flush=True)
    print('COMPLETE', len(table), 'counts')


if __name__ == '__main__':
    main()
