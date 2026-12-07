"""Positive control: follow real packings through the projection certificates.

The exact packings at H are spread by a few parts per million so that they sit strictly
inside the reference board (side 5.70712 > H).  Diamond angles are replaced by a nearby
rational half-angle tangent.  Containment, strict separation, core membership and nearest
marks are then verified in exact rational arithmetic.  For every vacancy class realised:
  1. it must not be among the excluded classes;
  2. if its certificate is given, the checker's trace mode must carry the packing through
     the whole tree without any accepted step removing it;
  3. with --fuzz, random cuts through each traced pose must be refused under every rule.

    python3 -B s27_positive_control.py ENGINE_DIR [--excluded FILE] [--fuzz N]

FILE is the list written by s27_verify_all.py --write-excluded.
"""
import argparse
import gzip
import itertools
import json
import random
import shutil
import subprocess
import tempfile
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

from s27_feasibility import BOARD, CORE, census, marks, permutations
from s27_verify_all import ATTAINED_CERTIFICATES

HERE = Path(__file__).resolve().parent
ROOT2 = F(isqrt(2*10**60), 10**30)
H = 5 + ROOT2/2
HALF = F(1, 2)
# rational t = tan(22.5 degrees) to about 1e-18
T45 = F(isqrt(2*10**36), 10**18) - 1


def unit(t):
    d = 1 + t*t
    return (1-t*t)/d, 2*t/d


def layouts():
    """(x, y, is_diamond) for exact packings at H, with sqrt(2) taken to 30 digits."""
    q = ROOT2/2
    a, b, c, d, e = [F(i) + HALF for i in range(5)]
    A, Bm, C, D, E = [H - v for v in (a, b, c, d, e)]
    t = 1 + q/2
    coords = [(a, a), (b, a), (C, a), (Bm, a), (A, a), (a, b), (b, D), (t+1, t), (C, D),
              (Bm, b), (A, b), (Bm, c), (A, c), (a, C), (b, C), (c, C), (a, Bm), (b, Bm),
              (c, Bm), (d, d), (t+3, t+3), (A, d), (a, A), (b, A), (c, A), (d, A), (A, A)]
    two = [(x, y, i in (7, 20)) for i, (x, y) in enumerate(coords)]
    yield 'two-diamond', two
    shifted = list(two)
    x, y, k = shifted[13]
    shifted[13] = (x, y - F(7, 10), k)
    yield 'two-diamond-shifted', shifted
    data = json.loads((HERE/'s27_additional_witnesses.json').read_text())
    for name, rows in data.items():
        yield name, [((F(u[0]) + u[1]*ROOT2)/4, (F(v[0]) + v[1]*ROOT2)/4, k)
                     for u, v, k in rows]
    for low, high, step in itertools.product((0, 1), (0, 1), range(5)):
        tiles = []
        for i in range(4):
            for j in range(4-i):
                x, y = H - i - HALF, j + HALF
                tiles += [(x, y, False), (y, x, False)]
        if low:
            tiles.append((HALF, HALF, False))
        if high:
            tiles.append((H-HALF, H-HALF, False))
        count = 7 - low - high
        lo = 1 + q/2 if low else q
        last = H - (1 + q/2 if high else q)
        start = lo + F(step, 4)*(last - lo - (count-1)*q)
        tiles += [(start + i*q, start + i*q, True) for i in range(count)]
        yield f'gobel-{low}{high}-{step}', tiles


def images(tiles):
    for swap, fx, fy in itertools.product((0, 1), repeat=3):
        out = []
        for x, y, k in tiles:
            if swap:
                x, y = y, x
            out.append((H-x if fx else x, H-y if fy else y, k))
        yield out


def placed(tiles, stretch, dx, dy):
    """Spread the centres by 1+stretch about the middle and shift by (dx, dy)."""
    out = []
    for x, y, k in tiles:
        u = BOARD/2 + (x - H/2)*(1+stretch) + dx
        v = BOARD/2 + (y - H/2)*(1+stretch) + dy
        u = F(round(u*10**15), 10**15)
        v = F(round(v*10**15), 10**15)
        out.append((u, v, T45 if k else F(0)))
    return out


def strictly_valid(poses):
    def half_width(axes, n):
        return (abs(axes[0]*n[0] + axes[1]*n[1]) + abs(-axes[1]*n[0] + axes[0]*n[1]))/2
    frames = [unit(t) for _, _, t in poses]
    for (x, y, _), (c, s) in zip(poses, frames):
        r = (c+s)/2
        if not (r < x < BOARD-r and r < y < BOARD-r):
            return False
    for i, j in itertools.combinations(range(len(poses)), 2):
        x, y, _ = poses[i]
        u, v, _ = poses[j]
        if (x-u)**2 + (y-v)**2 > 2:
            continue
        for c, s in (frames[i], frames[j]):
            if any(abs((x-u)*n[0] + (y-v)*n[1]) >
                   half_width(frames[i], n) + half_width(frames[j], n)
                   for n in ((c, s), (-s, c))):
                break
        else:
            return False
    return True


def assignment(poses, points):
    owners = []
    for x, y, t in poses:
        c, s = unit(t)
        distances = [max(abs(c*(u-x) + s*(v-y)), abs(-s*(u-x) + c*(v-y))) for u, v in points]
        best = min(distances)
        if best >= CORE/2 or distances.count(best) != 1:
            return None
        owners.append(distances.index(best))
    return owners if len(set(owners)) == 27 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('--excluded', type=Path, help='canonical excluded classes, one per line')
    parser.add_argument('--samples', type=int, default=40, help='random placements per image')
    parser.add_argument('--fuzz', type=int, default=0, help='random cuts per traced packing')
    args = parser.parse_args()
    points = marks()
    perms = permutations(points)
    reps = set(census(points))
    excluded = set()
    if args.excluded:
        excluded = {tuple(map(int, l.split(','))) for l in args.excluded.read_text().split()}
    rng = random.Random(27)
    slack = (BOARD - H)/2
    realised = {}
    tried = valid = 0
    for name, base in layouts():
        for number, tiles in enumerate(images(base)):
            for _ in range(args.samples):
                stretch = slack/(H/2)*F(rng.randint(100, 900), 1000)
                room = slack - stretch*H/2
                dx = room*F(rng.randint(-950, 950), 1000)
                dy = room*F(rng.randint(-950, 950), 1000)
                poses = placed(tiles, stretch, dx, dy)
                tried += 1
                owners = assignment(poses, points)
                if owners is None:
                    continue
                vacancies = tuple(sorted(set(range(32)) - set(owners)))
                if vacancies in realised:
                    continue
                if not strictly_valid(poses):
                    continue
                valid += 1
                realised[vacancies] = (f'{name} image {number}', poses, owners)
    canonical = {min(tuple(sorted(p[i] for i in v)) for p in perms) for v in realised}
    assert canonical <= reps
    print(f'Placements sampled: {tried}')
    print(f'Labelled vacancy sets realised by strictly valid packings: {len(realised)}')
    print('Canonical classes realised:', len(canonical))
    for v in sorted(canonical):
        print('   ', ','.join(map(str, v)), 'attained' if v in ATTAINED_CERTIFICATES else 'other')
    if canonical & excluded:
        raise SystemExit(f'CONTRADICTION: realised classes marked excluded: {canonical & excluded}')
    if args.excluded:
        print(f'None of them is among the {len(excluded)} excluded classes.')

    traced = 0
    for vacancies, (label, poses, owners) in sorted(realised.items()):
        if vacancies not in ATTAINED_CERTIFICATES:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN 27\nMARKS 32\n' +
                                            ''.join(f'{x} {y}\n' for x, y in points))
            with gzip.open(HERE/ATTAINED_CERTIFICATES[vacancies], 'rb') as src, \
                    (directory/'certificate').open('wb') as out:
                shutil.copyfileobj(src, out)
            (directory/'poses').write_text(''.join(
                f'{m} {x} {y} {t}\n' for m, (x, y, t) in zip(owners, poses)))
            key = ','.join(map(str, vacancies))
            command = [args.engine_dir.resolve()/'check', 'config', 'certificate', key,
                       '--trace', 'poses']
            result = subprocess.run(command, cwd=directory, capture_output=True, text=True,
                                    check=True).stdout.strip()
            print(label, '|', result)
            assert 'tree=complete' in result and ' violations=0' in result, result
            traced += 1
            if args.fuzz:
                for dlog in (22, 30):
                    result = subprocess.run(command + ['--fuzz', '27', str(args.fuzz), str(dlog)],
                                            cwd=directory, capture_output=True, text=True,
                                            check=True).stdout.strip()
                    print(label, '|', result)
                    assert ' reasons_that_held=0' in result, result
    print(f'Traced packings carried through their certificates without violation: {traced}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
