"""Second implementation of the certificate rules, applied to a random sample of cuts.

Written independently of e1check.cpp: standard library only, exact Fractions.  Every cut
and split of a certificate is replayed on the pose polygons; a random sample of cuts is
justified from first principles, every leaf must be an empty tile, and the whole tree
must be consumed.  This is a spot check of e1check, not a replacement for it.

  core     the own mark is outside the 0.9999 core for every angle of the bin
  nearer   another mark is strictly nearer in the tile's maximum norm
  avoid    another occupied mark is strictly inside the tile for every angle of the bin
  overlap  p - w lies strictly inside the Minkowski sum (taken as the convex hull of all
           vertex sums) of two polygons verified to lie in every square of their bins

At projection leaves (G) the pose enclosure of every tile is recomputed here, in the
units printed by the patched checker, and returned for comparison with its output.
"""
import argparse
import contextlib
import gzip
import hashlib
import io
import random
import shutil
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path

from s27_build_obstruction import checked_certificate
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_verify_all import ATTAINED_CERTIFICATES, EXCLUSION_MANIFESTS, HERE, RECIPES


def unit(t):
    d = 1 + t*t
    return (1-t*t)/d, 2*t/d


def rot(v, k):
    x, y = v
    for _ in range(k % 4):
        x, y = -y, x
    return x, y


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def within_every_square(p, ea, eb, strict):
    """Is p within (strictly inside) the unit square at the origin for all angles in [a, b]?"""
    half, quarter = F(1, 2), F(1, 4)
    for k in range(4):
        u, v = rot(ea, k), rot(eb, k)
        if cross(u, p) >= 0 and cross(p, v) >= 0:      # |p| cos is largest inside the bin
            value, bound = dot(p, p), quarter
        else:
            value, bound = max(dot(u, p), dot(v, p)), half
        if value > bound or (strict and value == bound):
            return False
    return True


def hull(points):
    pts = sorted(set(points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and cross((out[-1][0]-out[-2][0], out[-1][1]-out[-2][1]),
                                         (p[0]-out[-2][0], p[1]-out[-2][1])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(reversed(pts))


class Shapes:
    def __init__(self, grid):
        self.grid = grid
        self.inner, self.sums = {}, {}

    def polygon(self, a):
        """A polygon inside every square of bin a: two arc ends, an arc midpoint and the
        corner where the end squares' sides cross, repeated in the four quadrants."""
        if a not in self.inner:
            ta, tb = self.grid[a], self.grid[a+1]
            ea, eb, em = unit(ta), unit(tb), unit((ta+tb)/2)
            next_a = rot(ea, 1)
            det = cross(eb, next_a)
            corner = ((next_a[1] - eb[1])/(2*det), (eb[0] - next_a[0])/(2*det))
            base = [(ea[0]/2, ea[1]/2), (em[0]/2, em[1]/2), (eb[0]/2, eb[1]/2), corner]
            pts = [rot(p, k) for k in range(4) for p in base]
            assert all(within_every_square(p, ea, eb, False) for p in pts)
            self.inner[a] = hull(pts)
        return self.inner[a]

    def sum_edges(self, a, b):
        """Half-planes (n, h) with n.z < h describing the open Minkowski sum."""
        if (a, b) not in self.sums:
            poly = hull([(p[0]+q[0], p[1]+q[1]) for p in self.polygon(a) for q in self.polygon(b)])
            edges = []
            for i, p in enumerate(poly):
                q = poly[(i+1) % len(poly)]
                n = (q[1]-p[1], p[0]-q[0])
                edges.append((n, dot(n, p)))
            self.sums[a, b] = edges
        return self.sums[a, b]


def clip(poly, a, b, c):
    """Closed part with a x + b y <= c, and the vertices of the closed part with >= c."""
    keep, removed = [], []
    values = [a*x + b*y - c for x, y in poly]
    n = len(poly)
    for k in range(n):
        p, fp = poly[k], values[k]
        if fp <= 0:
            keep.append(p)
        if fp >= 0:
            removed.append(p)
        q, fq = poly[(k+1) % n], values[(k+1) % n]
        if n > 1 and ((fp < 0 < fq) or (fq < 0 < fp)):
            t = fp/(fp-fq)
            z = (p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1]))
            keep.append(z)
            removed.append(z)
    out = []
    for v in keep:
        if not out or out[-1] != v:
            out.append(v)
    while len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out, removed


def enclosure(polys, units):
    """Outward bounds of x, y and min(sin, cos) over all live poses, in units of 1/100000."""
    from math import ceil, floor
    live = [a for a, poly in enumerate(polys) if poly]
    xs = [v[0] for a in live for v in polys[a]]
    ys = [v[1] for a in live for v in polys[a]]
    low = min(min(units[a][1], units[a+1][0]) for a in live)
    high = max(min(units[a+1][1], units[a][0]) for a in live)
    K = 100000
    return (floor(min(xs)*K), ceil(max(xs)*K), floor(min(ys)*K), ceil(max(ys)*K),
            floor(low*K), ceil(high*K))


def check(path, expected_vacancies, board, rho, marks, sample, seed, force=(),
          projections=None):
    rng = random.Random(seed)
    with open(path) as src:
        lines = [line.split() for line in src if line.strip()]
    pos = 0

    def take():
        nonlocal pos
        pos += 1
        return lines[pos-1]

    assert take() == ['L', f'{board.numerator}/{board.denominator}']
    assert take() == ['RHO', f'{rho.numerator}/{rho.denominator}']
    assert take() == ['MARKS', str(len(marks))]
    for x, y in marks:
        assert tuple(map(F, take())) == (x, y)
    tag, count = take()
    assert tag == 'GRID'
    grid = [F(int(p), int(q)) for p, q in (take() for _ in range(int(count)))]
    assert grid[0] == 0 and grid[-1] == 1 and all(u < v for u, v in zip(grid, grid[1:]))
    row = take()
    assert row[0] == 'TILES'
    tiles = list(map(int, row[2:]))
    row = take()
    assert row[0] == 'ASSIGNED'
    assigned = set(map(int, row[2:]))
    occupied = set(range(len(marks))) - set(expected_vacancies)
    assert len(tiles) == len(set(tiles))
    assert set(tiles) == assigned == occupied
    assert take() == ['PROOF']

    bins = len(grid)-1
    assert all(dot(unit(u), unit(v)) > 0 for u, v in zip(grid, grid[1:]))
    shapes = Shapes(grid)
    units = [unit(t) for t in grid]
    start = []
    for a in range(bins):
        low = min((units[a][0]+units[a][1])/2, (units[a+1][0]+units[a+1][1])/2)
        high = board-low
        start.append([(low, low), (high, low), (high, high), (low, high)] if low < high else [])
    state = [list(start) for _ in tiles]

    cut_lines = [i for i in range(pos, len(lines)) if lines[i][0] == 'C']
    chosen = set(rng.sample(cut_lines, min(sample, len(cut_lines)))) | set(force)
    tally = {'cuts': 0, 'sampled': 0, 'core': 0, 'nearer': 0, 'avoid': 0, 'overlap': 0,
             'splits': 0, 'leaves': 0}

    def justify(i, a, piece, reason, x, y):
        own = marks[tiles[i]]
        ea, eb = units[a], units[a+1]
        if reason == 0:
            tally['core'] += 1
            return all(dot(rot(e, x), (own[0]-w[0], own[1]-w[1])) > rho
                       for w in piece for e in (ea, eb))
        if reason == 1:
            assert x != tiles[i]
            tally['nearer'] += 1
            other = marks[x]
            for w in piece:
                for e in (ea, eb):
                    axis = rot(e, y)
                    mine = dot(axis, (own[0]-w[0], own[1]-w[1]))
                    d = (other[0]-w[0], other[1]-w[1])
                    if not (mine > abs(dot(axis, d)) and mine > abs(dot(rot(axis, 1), d))):
                        return False
            return True
        if reason == 2:
            assert x in assigned and x != tiles[i]
            tally['avoid'] += 1
            return all(within_every_square((marks[x][0]-w[0], marks[x][1]-w[1]), ea, eb, True)
                       for w in piece)
        assert reason == 4 and x != i
        tally['overlap'] += 1
        for b in range(bins):
            if not state[x][b]:
                continue
            for n, h in shapes.sum_edges(a, b):
                far = max(dot(n, p) for p in state[x][b])
                near = min(dot(n, w) for w in piece)
                if not far - near < h:
                    return False
        return True

    def node():
        nonlocal state, pos
        while True:
            index = pos
            row = take()
            if row[0] == 'C':
                i, a, A, B, C, reason, x, y = map(int, row[1:])
                assert not (A == 0 and B == 0 and C >= 0)
                keep, removed = clip(state[i][a], F(A), F(B), F(C, 1024))
                tally['cuts'] += 1
                if index in chosen and removed:
                    tally['sampled'] += 1
                    if not justify(i, a, removed, reason, x, y):
                        raise AssertionError(f'unjustified cut at line {index+1}: {" ".join(row)}')
                state[i] = state[i][:a] + [keep] + state[i][a+1:]
            elif row[0] == 'S':
                i, kind, value = map(int, row[1:])
                assert kind in (0, 1, 2)
                tally['splits'] += 1
                saved = state
                for child in (0, 1):
                    state = list(saved)
                    if kind == 2:
                        state[i] = [([] if ((a >= value) if child == 0 else (a < value))
                                     else saved[i][a]) for a in range(bins)]
                    else:
                        sign = 1 if child == 0 else -1
                        A, B = (sign, 0) if kind == 0 else (0, sign)
                        state[i] = [clip(poly, A, B, F(sign*value, 1024))[0] for poly in saved[i]]
                    node()
                return
            elif row[0] == 'G' and projections is not None:
                assert len(row) == 1
                projections.extend((tiles[i], *enclosure(state[i], units))
                                   for i in range(len(tiles)))
                tally['leaves'] += 1
                return
            else:
                assert row[0] == 'E', row
                assert not any(state[int(row[1])]), 'leaf tile still has a pose'
                tally['leaves'] += 1
                return

    node()
    assert pos == len(lines), 'text after the proof tree'
    return tally


def mutation_control(path, vacancies):
    """Cuts pushed deeper than their reason supports must be rejected, for every reason."""
    text = Path(path).read_text().split('\n')
    index, number = {}, 0
    for i, line in enumerate(text):
        if line.strip():
            index[i], number = number, number+1
    start = text.index('PROOF')
    rng = random.Random(5)
    rejected = 0
    for reason in ('0', '1', '2', '4'):
        pool = [i for i in range(start+1, len(text))
                if text[i].startswith('C ') and text[i].split()[6] == reason]
        for i in rng.sample(pool[:4000], min(3, len(pool))):
            row = text[i].split()
            row[5] = str(int(row[5]) - 200)
            mutated = list(text)
            mutated[i] = ' '.join(row)
            target = Path(str(path) + '.mutated')
            target.write_text('\n'.join(mutated))
            try:
                check(target, vacancies, BOARD, CORE/2, marks(), 0, 0, force={index[i]})
            except AssertionError as error:
                assert 'unjustified cut' in str(error), error
                rejected += 1
            else:
                raise AssertionError(f'mutated cut on line {i+1} (reason {reason}) was accepted')
    return rejected


def exclusion_job(job):
    engine_dir, line, sample, seed, mutate, nofilter = job
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    bins, nodes, digest, *raw = line.split()
    core = list(map(int, raw))
    vacancies = [i for i in range(32) if i not in core]
    key = ','.join(map(str, vacancies))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        checked_certificate(lib, engine_dir, tmp, core, int(bins), int(nodes))
        with (tmp/'certificate').open('rb') as data:
            assert hashlib.file_digest(data, 'sha256').hexdigest() == digest
        extra = ''
        if nofilter:
            # stock checker again with its integer pre-filter switched off
            run = subprocess.run([engine_dir/'e1check', 'config', 'certificate', key,
                                  '--nofilter'], cwd=tmp, capture_output=True, text=True,
                                 check=True)
            assert run.stdout.startswith(f'ACCEPT certificate U={key} ')
            assert ' filt=0 ' in run.stdout, run.stdout
            extra = ' exact-only e1check accepted'
        tally = check(tmp/'certificate', vacancies, BOARD, CORE/2, marks(), sample, seed)
        if mutate:
            extra += f' mutations rejected: {mutation_control(tmp/"certificate", vacancies)}'
    return f'U={key} bins={bins} nodes={nodes}', tally, extra


def projection_job(job):
    engine_dir, vacancies, name, sample = job
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with gzip.open(HERE/name, 'rb') as src, (tmp/'certificate').open('wb') as out:
            shutil.copyfileobj(src, out)
        (tmp/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN 27\nMARKS 32\n' +
                                  ''.join(f'{x} {y}\n' for x, y in marks()))
        key = ','.join(map(str, vacancies))
        run = subprocess.run([engine_dir/'check', 'config', 'certificate', key], cwd=tmp,
                             capture_output=True, text=True, check=True)
        printed = [tuple(map(int, line.split()[1:]))
                   for line in run.stdout.splitlines() if line.startswith('MARK ')]
        mine = []
        tally = check(tmp/'certificate', vacancies, BOARD, CORE/2, marks(), sample, 27,
                      projections=mine)
    assert mine == printed, f'leaf enclosures differ for {key}'
    return f'U={key} projection', tally, f' identical leaf enclosures: {len(mine)//27}'


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('--count', type=int, default=24, help='random exclusion recipes')
    parser.add_argument('--sample', type=int, default=300, help='cuts justified per certificate')
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--seed', type=int, default=27)
    parser.add_argument('--skip-projections', action='store_true')
    args = parser.parse_args()
    engine_dir = args.engine_dir.resolve()
    lines = [line for name in EXCLUSION_MANIFESTS
             for line in (RECIPES/name).read_text().splitlines()
             if line and not line.startswith('#')]
    picks = random.Random(args.seed).sample(lines, min(args.count, len(lines)))
    total = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        # every fourth certificate also gets the exact-only replay, the first the mutations
        jobs = [(engine_dir, line, args.sample, args.seed + k, k == 0, k % 4 == 0)
                for k, line in enumerate(picks)]
        results = list(pool.map(exclusion_job, jobs))
        if not args.skip_projections:
            results += list(pool.map(projection_job, [
                (engine_dir, u, name, args.sample)
                for u, name in ATTAINED_CERTIFICATES.items()]))
    for label, tally, extra in results:
        print(label, tally, extra)
        for k, v in tally.items():
            total[k] = total.get(k, 0) + v
    print(f'SPOT CHECK PASSED on {len(results)} certificates: {total}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
