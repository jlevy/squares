"""Recount the vacancy classes of the 27-square rack and their cover from plain data.

Usage: python3 -B data/recount.py        (Python standard library only; a few seconds)

Reads only
  data/boards.json                         the 32 marks, as exact fractions;
  s27_shared_exclusions.zip                the 48 stored exclusion certificates (their names are their supports);
  recipes_portable/*.recipes               one row per regenerated exclusion certificate (its support: the occupied
                                           marks) and one row per projection tree (its vacant marks);
  s27_classes.csv                          the table of classes, which is compared with the recount.

It does not read any certificate and does not import any project script.  It does
  1. compute the symmetries of the rack from the coordinates: the maps (x, y) -> (x or B-x, y or B-y), with the axes
     optionally exchanged, that send the marks onto the marks (the expected number is 4);
  2. enumerate the C(32,5) = 201,376 sets of five vacant marks and their orbits (the expected number is 50,449);
  3. mark an orbit as excluded when one of its sets is disjoint from the support of some exclusion certificate (the
     5 vacant marks are then all outside the support, so the certificate applies);
  4. check that every orbit not excluded is a key of a projection manifest or one of the six attained classes (92 in all);
  5. compare the result row by row with s27_classes.csv.
It prints OK and exits with 0 only if all of that holds.  It checks the counting, not the certificates.
"""
import csv, itertools, json, math, sys, zipfile
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUSION_MANIFESTS = ['s27_pass2.recipes', 's27_pass4_exclusions.recipes', 's27_pass5_exclusions.recipes',
                       's27_pass6_exclusions.recipes', 's27_pass7_exclusions.recipes',
                       's27_pass8_exclusions.recipes', 's27_pass9_exclusions.recipes']
PROJECTION_MANIFESTS = ['s27_pass3.recipes', 's27_pass4_projections.recipes', 's27_pass5_projections.recipes',
                        's27_pass7_projections.recipes', 's27_pass8_projections.recipes',
                        's27_pass9_projections.recipes']
ATTAINED = [(6, 8, 11, 20, 24), (6, 8, 16, 20, 24), (7, 8, 11, 20, 24), (7, 11, 13, 19, 20),
            (7, 11, 13, 20, 24), (11, 12, 13, 19, 20)]


def fail(message):
    print('FAILED:', message)
    sys.exit(1)


def main():
    rack = json.load(open(ROOT / 'data' / 'boards.json'))['rack_27']
    side = F(rack['side'])
    marks = [(F(x), F(y)) for x, y in rack['marks']]
    index = {p: i for i, p in enumerate(marks)}
    assert len(index) == len(marks) == 32
    # 1. symmetries
    perms = []
    for swap, fx, fy in itertools.product((False, True), repeat=3):
        axes = [(y, x) if swap else (x, y) for x, y in marks]
        image = [(side - x if fx else x, side - y if fy else y) for x, y in axes]
        if all(p in index for p in image):
            perms.append(tuple(index[p] for p in image))
    print(f'{len(perms)} symmetries of the rack')
    if len(perms) != 4:
        fail('expected 4 symmetries')
    canon = lambda v: min(tuple(sorted(p[i] for i in v)) for p in perms)
    # 2. orbits
    sets = list(itertools.combinations(range(32), 5))
    classes = sorted({canon(v) for v in sets})
    print(f'{len(sets)} sets, {len(classes)} classes')
    if len(sets) != math.comb(32, 5) or len(classes) != 50449:
        fail('wrong number of sets or classes')
    # 3. supports
    supports = []
    with zipfile.ZipFile(ROOT / 's27_shared_exclusions.zip') as archive:
        for name in archive.namelist():
            supports.append(tuple(map(int, name[:-5].split('-'))))
    stored = len(supports)
    for manifest in EXCLUSION_MANIFESTS:
        for line in (ROOT / 'recipes_portable' / manifest).read_text().splitlines():
            if line and not line.startswith('#'):
                supports.append(tuple(map(int, line.split()[3:])))
    print(f'{stored} stored and {len(supports) - stored} regenerated exclusion supports')
    if stored != 48 or len(supports) != 7479:
        fail('expected 48 + 7,431 = 7,479 supports')
    excluded = set()
    for support in supports:
        free = [i for i in range(32) if i not in support]
        if len(free) < 5 or len(support) > 27:
            fail(f'support {support} cannot exclude a class of five vacant marks')
        for v in itertools.combinations(free, 5):
            excluded.add(canon(v))
    print(f'{len(excluded)} classes are disjoint from some support')
    if len(excluded) != 50357:
        fail('expected 50,357 excluded classes')
    # 4. the rest
    projected = set()
    for manifest in PROJECTION_MANIFESTS:
        for line in (ROOT / 'recipes_portable' / manifest).read_text().splitlines():
            if line and not line.startswith('#'):
                v = tuple(map(int, line.split()[0].split(',')))
                if v in projected:
                    fail(f'class {v} twice in the projection manifests')
                projected.add(v)
    rest = set(classes) - excluded
    if projected & excluded or set(ATTAINED) & excluded or projected & set(ATTAINED):
        fail('a class is both excluded and projected or attained')
    if rest != projected | set(ATTAINED):
        fail('the classes that are not excluded are not the projection keys and the attained classes')
    print(f'{len(projected)} projection trees and {len(ATTAINED)} attained classes: {len(rest)} classes remain, all accounted for')
    # 5. the table
    rows = list(csv.DictReader(open(ROOT / 's27_classes.csv')))
    if [tuple(map(int, r['vacancies'].split(','))) for r in rows] != classes:
        fail('s27_classes.csv does not list the classes in order')
    for r in rows:
        v = tuple(map(int, r['vacancies'].split(',')))
        if (r['status'] == 'excluded') != (v in excluded):
            fail(f'status of {v} in s27_classes.csv')
    counts = {}
    for r in rows:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    print(counts)
    if counts.get('attained') != 6 or counts.get('projection-bound', 0) + counts.get('projection-infeasible', 0) != 86:
        fail('statuses of the non-excluded classes')
    print('OK')


main()
