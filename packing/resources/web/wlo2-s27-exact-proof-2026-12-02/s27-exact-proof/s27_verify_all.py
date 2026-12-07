"""Replay every retained certificate and check that all 50,449 vacancy classes are covered.

A class counts as covered only through a certificate replayed in this run:
  excluded    a support accepted by the stock e1check lies in its occupied marks
              (no packing with this class exists on the reference board, side 5.70712);
  projection  a split tree accepted by the patched checker in which every leaf is
              infeasible or passes the rational corner test of s27_opposite.py
              (every packing with this class has side at least H = 5 + sqrt(2)/2).
The old pilot log is not used.

The run starts with the exact check of the 32-mark cover (s27_cover_check.py) and ends
with a second census over all 201,376 labelled vacancy sets.

ENGINE_DIR holds the pinned engine.cpp and sqlib.py, with the compiled binaries
engine, e1check (stock) and check (e1check.cpp patched with s27_opposite.patch).

    python3 -B s27_verify_all.py ENGINE_DIR --jobs 8 [--receipt FILE]
"""
import argparse
import contextlib
import gzip
import hashlib
import io
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path
from zipfile import ZipFile

import s27_cover_check
from s27_branches import replay_plain
from s27_feasibility import BOARD, CORE, census, load_module, marks, permutations
from s27_neighbor_replay import make_engine
from s27_shared_exclusions import ENDPOINTS, excluded_vacancy_masks, mask, replay_recipes

HERE = Path(__file__).resolve().parent
ARCHIVE = 's27_shared_exclusions.zip'
RECIPES = HERE/'recipes_portable'   # digests of the engine built with -ffp-contract=off
EXCLUSION_MANIFESTS = tuple(f's27_pass{n}.recipes' for n in (
    '2', '4_exclusions', '5_exclusions', '6_exclusions', '7_exclusions',
    '8_exclusions', '9_exclusions'))
PROJECTION_MANIFESTS = tuple(f's27_pass{n}.recipes' for n in (
    '3', '4_projections', '5_projections', '7_projections', '8_projections',
    '9_projections'))
ATTAINED_CERTIFICATES = {
    (11, 12, 13, 19, 20): 's27_endpoint_class.cert.gz',
    (6, 8, 11, 20, 24): 's27_class_6_8_11_20_24.cert.gz',
    (7, 11, 13, 19, 20): 's27_class_7_11_13_19_20.cert.gz',
    (6, 8, 16, 20, 24): 's27_class_6_8_16_20_24.cert.gz',
    (7, 8, 11, 20, 24): 's27_class_7_8_11_20_24.cert.gz',
    (7, 11, 13, 20, 24): 's27_class_7_11_13_20_24.cert.gz',
}


def say(*words):
    print(*words, flush=True)


def archive_supports(checker):
    points = marks()
    cores = []
    with ZipFile(HERE/ARCHIVE) as archive, tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        names = archive.namelist()
        if not names or len(set(names)) != len(names):
            raise ValueError('empty archive or duplicate entries')
        for name in names:
            if not re.fullmatch(r'[0-9]+(?:-[0-9]+)*\.cert', name):
                raise ValueError(name)
            core = tuple(map(int, name[:-5].split('-')))
            if tuple(sorted(set(core))) != core or any(i not in range(32) for i in core):
                raise ValueError(name)
            key = ','.join(str(i) for i in range(32) if i not in core)
            (directory/'config').write_text(
                f'L {BOARD}\nRHO {CORE/2}\nN {len(core)}\nMARKS 32\n' +
                ''.join(f'{x} {y}\n' for x, y in points))
            with archive.open(name) as source, (directory/'certificate').open('wb') as target:
                shutil.copyfileobj(source, target)
            replay = subprocess.run([checker, 'config', 'certificate', key], cwd=directory,
                                    check=True, capture_output=True, text=True)
            if not replay.stdout.startswith(f'ACCEPT certificate U={key} '):
                raise RuntimeError(replay.stdout)
            cores.append(core)
    return cores


def labelled_census(supports, class_covers):
    """Recount without canonical representatives: every one of the C(32,5) labelled vacancy
    sets needs a certificate.  The rack reflections are rebuilt here from the coordinates."""
    points = marks()
    index = {p: i for i, p in enumerate(points)}
    reflections = []
    for flip_x, flip_y in product((False, True), repeat=2):
        reflections.append(tuple(index[(BOARD-x if flip_x else x, BOARD-y if flip_y else y)]
                                 for x, y in points))
    covered = set()
    images = {frozenset(r[i] for i in support) for support in supports for r in reflections}
    for image in images:
        covered.update(map(frozenset, combinations([i for i in range(32) if i not in image], 5)))
    covered.update(frozenset(r[i] for i in u) for u in class_covers for r in reflections)
    everything = sum(1 for _ in combinations(range(32), 5))
    return len(covered), everything


def projection(task):
    """Regenerate one projection certificate and require every leaf to be closed."""
    engine_dir, key, bins, extra_depth, digest = task
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    source = (engine_dir/'engine.cpp').read_bytes()
    vacancies = tuple(map(int, key.split(',')))
    occupied = sorted(set(range(32)) - set(vacancies))
    if len(vacancies) != 5 or len(occupied) != 27:
        raise ValueError(f'invalid class {key}')
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        engine = make_engine(source, directory, vacancies, int(extra_depth))
        tree, cert = directory/'tree', directory/'certificate'
        grid = lib.angle_grid(int(bins))
        result = lib.run_engine(BOARD, CORE/2, marks(), occupied, occupied, engine=str(engine),
                                grid=grid, K=int(bins), maxnodes=300, mindepth=.00002,
                                maxsweeps=1000, workdir=directory, cert=str(tree))
        if result['result'] != 'EXCLUDED':
            raise RuntimeError(f'Incomplete producer tree for {key}')
        lib.write_bundle(str(cert), BOARD, CORE/2, marks(), occupied, occupied, grid, str(tree))
        with cert.open('rb') as data:
            if hashlib.file_digest(data, 'sha256').hexdigest() != digest:
                raise ValueError(f'Certificate digest mismatch for {key}')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            replay_plain(engine_dir/'check', cert, True, vacancies)
    return vacancies, output.getvalue()


def attained(task):
    engine_dir, vacancies, name = task
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp)/'tree'
        with gzip.open(HERE/name, 'rb') as source, tree.open('wb') as target:
            shutil.copyfileobj(source, target)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            replay_plain(engine_dir/'check', tree, True, vacancies)
    return vacancies, output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--write-excluded', type=Path,
                        help='write the classes excluded on the reference board, one per line')
    args = parser.parse_args()
    engine_dir = args.engine_dir.resolve()
    start = time.time()
    lines = []

    def report(text):
        lines.append(text)
        say(text)

    for binary in ('engine', 'engine.cpp', 'sqlib.py', 'e1check', 'check'):
        if not (engine_dir/binary).exists():
            parser.error(f'missing {binary} in ENGINE_DIR')

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        s27_cover_check.main()
    report(output.getvalue().strip())

    points = marks()
    symmetries = permutations(points)

    supports = set()
    accepted = []

    def add(core):
        accepted.append(core)
        supports.update(mask(p[i] for i in core) for p in symmetries)

    cores = archive_supports(engine_dir/'e1check')
    for core in cores:
        add(core)
    report(f'{ARCHIVE}: {len(cores)} certificates accepted by stock e1check')
    for name in EXCLUSION_MANIFESTS:
        recipes = replay_recipes(RECIPES/name, engine_dir, args.jobs)
        for core in recipes:
            add(core)
        report(f'{name}: {len(recipes)} certificates regenerated, digests match, '
               'accepted by stock e1check')

    reps = census(points)
    excluded_masks = excluded_vacancy_masks(supports, len(points), len(points)-27)
    excluded = {v for v in reps if mask(v) in excluded_masks}
    if args.write_excluded:
        args.write_excluded.write_text(''.join(','.join(map(str, u))+'\n'
                                              for u in sorted(excluded)))

    tasks = []
    for name in PROJECTION_MANIFESTS:
        rows = [line.split() for line in (RECIPES/name).read_text().splitlines()
                if line and not line.startswith('#')]
        tasks.extend((engine_dir, *row) for row in rows)
    keys = [task[1] for task in tasks]
    if len(set(keys)) != len(keys):
        raise ValueError('Duplicate class among projection manifests')
    with ProcessPoolExecutor(args.jobs) as pool:
        projected = dict(pool.map(projection, tasks))
        report(f'{len(projected)} projection certificates regenerated, digests match, '
               'every leaf closed')
        endpoint = dict(pool.map(attained, [(engine_dir, u, name)
                                            for u, name in ATTAINED_CERTIFICATES.items()]))
        report(f'{len(endpoint)} stored certificates for the attained classes replayed, '
               'every leaf closed')

    if set(endpoint) != ENDPOINTS:
        raise ValueError('attained class list differs from the witness list')
    if not set(projected) | ENDPOINTS <= set(reps):
        raise ValueError('noncanonical class in a manifest')
    if excluded & ENDPOINTS:
        raise ValueError('an exclusion contradicts an exact packing at H')

    covered = excluded | set(projected) | set(endpoint)
    uncovered = sorted(set(reps) - covered)
    only_projection = set(projected) - excluded
    report(f'Distinct supports after rack symmetries: {len(supports)}')
    report(f'Canonical vacancy classes: {len(reps)}')
    report(f'  excluded on the reference board: {len(excluded)}')
    infeasible = {u for u in only_projection
                  if all(line.endswith('| infeasible') for line in projected[u].splitlines()
                         if ' | ' in line)}
    report(f'  closed by a projection tree only: {len(only_projection)}')
    report(f'    every leaf infeasible (also excluded on the reference board, '
           f'patched checker): {len(infeasible)}')
    report(f'    lower bound H through the corner test, attainment open: '
           f'{len(only_projection)-len(infeasible)}')
    report(f'  attained classes, lower bound H replayed: {len(endpoint)}')
    report(f'  uncovered: {len(uncovered)}')
    found, everything = labelled_census(accepted, set(projected) | set(endpoint))
    report(f'Independent recount of labelled vacancy sets: {found} of {everything} covered')
    if (found == everything) != (not uncovered):
        raise ValueError('the two censuses disagree')
    for u in uncovered[:100]:
        report('    ' + ','.join(map(str, u)))
    report(f'Elapsed seconds: {time.time()-start:.0f}')
    report('RESULT: ' + ('ALL CLASSES COVERED' if not uncovered else 'INCOMPLETE'))
    if args.receipt:
        details = ''.join(f"\n== {','.join(map(str, u))}\n{text}"
                          for u, text in sorted({**projected, **endpoint}.items()))
        args.receipt.write_text('\n'.join(lines) + '\n' + details)
    if uncovered:
        raise SystemExit(1)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
