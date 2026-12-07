"""Second implementation applied to regenerated projection trees.

Regenerates each tree exactly as s27_verify_all.py does and requires the recorded digest.  The
independent replay of s27_sample_check.py then applies every cut and split in exact Fractions,
justifies a random sample of cuts from first principles, requires every empty-tile leaf to be
empty, and recomputes the pose enclosures at projection leaves.  These must equal the ones
printed by the patched checker.  A spot check of the patched checker, not a replacement for it.

    python3 -B s27_spot_projections.py ENGINE_DIR [--classes K ...] [--sample 300] [--jobs 3]
    python3 -B s27_spot_projections.py ENGINE_DIR --all --progress FILE --receipt FILE
                                       [--skip-receipt FILE ...] [--sample 300] [--jobs 3]

Without --all it checks the nine trees of DEFAULT_CLASSES (or the --classes given), as for
s27_portable_projection_spot.receipt.  With --all it takes every row of every projection manifest
(86 trees) except those listed in a --skip-receipt (a receipt of an earlier run: its U=... lines
count as covered).  A tree that fails is recorded and the run goes on; --progress is a JSON-lines
file, one row per tree, and a rerun skips the trees that passed.  The receipt is written only when
every tree of the manifests is covered by this run or by a skipped receipt.
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import s27_sample_check as sc
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_neighbor_replay import make_engine
from s27_verify_all import PROJECTION_MANIFESTS, RECIPES

DEFAULT_CLASSES = ['5,12,13,19,26', '5,14,15,17,24', '6,9,16,18,20', '6,14,16,17,20',
                   '6,14,16,18,20', '7,14,16,17,20', '11,13,15,17,19', '5,6,8,19,20',
                   '5,6,8,24,26']


def all_rows():
    """Every projection recipe row, key -> [key, bins, extra, digest]; keys must be distinct."""
    rows = {}
    for name in PROJECTION_MANIFESTS:
        for line in (RECIPES/name).read_text().splitlines():
            if line and not line.startswith('#'):
                row = line.split()
                assert len(row) == 4 and row[0] not in rows, f'bad or duplicate row {line}'
                rows[row[0]] = row
    return rows


def receipt_keys(path):
    """The trees named by the U=... lines of an earlier receipt."""
    return {line.split()[0][2:] for line in Path(path).read_text().splitlines()
            if line.startswith('U=')}


def job(task):
    engine_dir, key, bins, extra, digest, sample = task
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    source = (engine_dir/'engine.cpp').read_bytes()
    vacancies = tuple(map(int, key.split(',')))
    occupied = sorted(set(range(32)) - set(vacancies))
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        engine = make_engine(source, directory, vacancies, int(extra))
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
        (directory/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN 27\nMARKS 32\n' +
                                        ''.join(f'{x} {y}\n' for x, y in marks()))
        run = subprocess.run([engine_dir/'check', 'config', 'certificate', key], cwd=directory,
                             capture_output=True, text=True, check=True)
        printed = [tuple(map(int, line.split()[1:]))
                   for line in run.stdout.splitlines() if line.startswith('MARK ')]
        mine = []
        tally = sc.check(cert, list(vacancies), BOARD, CORE/2, marks(), sample, 27,
                         projections=mine)
    assert mine == printed, f'leaf enclosures differ for {key}'
    return (f'U={key} bins={bins} extra={extra} projection', tally,
            f'identical leaf enclosures: {len(mine)//27}')


def guarded(task):
    """job() with its outcome as data, so that one failing tree does not end a long run."""
    started = time.time()
    try:
        label, tally, extra = job(task)
    except (Exception, SystemExit) as error:
        return {'key': task[1], 'status': 'FAIL', 'kind': type(error).__name__,
                'error': str(error)[:300], 'seconds': round(time.time() - started)}
    return {'key': task[1], 'status': 'PASS', 'label': label, 'tally': tally, 'extra': extra,
            'seconds': round(time.time() - started)}


def passed_rows(progress):
    """Latest row of each tree in the progress file."""
    latest = {}
    if progress and progress.exists():
        for line in progress.read_text().splitlines():
            row = json.loads(line)
            latest[row['key']] = row
    return latest


def run_all(args, engine_dir, rows):
    covered_elsewhere = set()
    for path in args.skip_receipt:
        covered_elsewhere |= receipt_keys(path)
    unknown = covered_elsewhere - set(rows)
    assert not unknown, f'skipped receipts name trees that have no recipe row: {sorted(unknown)}'
    done = {k: r for k, r in passed_rows(args.progress).items() if r['status'] == 'PASS'}
    todo = [row for key, row in rows.items() if key not in covered_elsewhere and key not in done]
    todo.sort(key=lambda row: -int(row[2]))      # trees with extra splits first: they are larger
    print(f'{len(rows)} trees in the manifests; {len(covered_elsewhere)} covered by receipts; '
          f'{len(done)} passed earlier in this run; {len(todo)} to do on {args.jobs} workers; '
          f'{args.sample} cuts justified per tree', flush=True)
    started, failed = time.time(), []
    if todo:
        with ProcessPoolExecutor(args.jobs) as pool:
            pending = [pool.submit(guarded, (engine_dir, *row, args.sample)) for row in todo]
            for count, future in enumerate(as_completed(pending), 1):
                row = future.result()
                if args.progress:
                    with args.progress.open('a') as out:
                        out.write(json.dumps(row) + '\n')
                if row['status'] == 'PASS':
                    done[row['key']] = row
                    print(f'[{count}/{len(todo)}] {row["label"]} {row["tally"]} {row["extra"]} '
                          f'{row["seconds"]} s', flush=True)
                else:
                    failed.append(row)
                    print(f'[{count}/{len(todo)}] FAILED U={row["key"]} {row["kind"]}: '
                          f'{row["error"]}', flush=True)
    missing = sorted(set(rows) - covered_elsewhere - set(done))
    if failed or missing:
        print(f'INCOMPLETE: {len(failed)} failed, {len(missing)} not covered: {missing}')
        raise SystemExit(1)
    total = {}
    lines = []
    for key in rows:
        if key in done:
            row = done[key]
            lines.append(f'{row["label"]} {row["tally"]} {row["extra"]}')
            for k, v in row['tally'].items():
                total[k] = total.get(k, 0) + v
    lines.append(f'SPOT CHECK PASSED on {len(done)} projection certificates: {total}')
    lines.append(f'COVERAGE: {len(rows)} of {len(rows)} trees of the manifests: {len(done)} here, '
                 f'{len(covered_elsewhere)} in ' + ', '.join(p.name for p in args.skip_receipt) +
                 f'; {time.time() - started:.0f} s on {args.jobs} workers')
    print('\n'.join(lines[-2:]))
    if args.receipt:
        args.receipt.write_text('\n'.join(lines) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('--all', action='store_true', help='every tree of every projection manifest')
    parser.add_argument('--classes', nargs='*', default=DEFAULT_CLASSES)
    parser.add_argument('--skip-receipt', type=Path, action='append', default=[],
                        help='with --all: trees named in this earlier receipt count as covered')
    parser.add_argument('--progress', type=Path, help='with --all: JSON-lines file, resumable')
    parser.add_argument('--receipt', type=Path, help='with --all: written when all are covered')
    parser.add_argument('--sample', type=int, default=300, help='cuts justified per certificate')
    parser.add_argument('--jobs', type=int, default=3)
    args = parser.parse_args()
    engine_dir = args.engine_dir.resolve()
    rows = all_rows()
    if args.all:
        return run_all(args, engine_dir, rows)
    if args.progress or args.receipt or args.skip_receipt:
        parser.error('--progress, --receipt and --skip-receipt need --all')
    tasks = [(engine_dir, *rows[key], args.sample) for key in args.classes]
    total = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for label, tally, extra in pool.map(job, tasks):
            print(label, tally, extra, flush=True)
            for k, v in tally.items():
                total[k] = total.get(k, 0) + v
    print(f'SPOT CHECK PASSED on {len(tasks)} projection certificates: {total}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
