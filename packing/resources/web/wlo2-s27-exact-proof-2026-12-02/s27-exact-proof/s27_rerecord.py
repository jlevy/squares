"""Re-record the certificate digests of every recipe for the portable engine build.

The digests first recorded for this project came from an engine compiled with the default flags of
Apple clang on arm64, which fuses multiplications and additions.  An x86-64 build does not fuse them
and produces other bytes for about nine certificates in ten.  The certificates are equally valid (the
checkers verify them exactly), but a reader could not compare digests.  The portable build is

    c++ -O2 -std=c++17 -ffp-contract=off engine.cpp -o engine

and its certificates are the same on arm64 and on x86-64 (tested on 100 certificates).  This script
reads the old recipe files of this folder, regenerates each certificate with the engine of ENGINE_DIR,
requires the stock e1check (exclusions) or the patched checker with the corner test (projections) to
accept it, and writes the same rows with the new digest into recipes_portable/.  It changes nothing
else: bins, node budgets, splits and supports are copied.  A manifest with a failing row is not
written.

    python3 -B s27_rerecord.py ENGINE_DIR [--jobs 4] [--out DIR] [--limit N]
"""
import argparse
import contextlib
import hashlib
import io
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from s27_branches import replay_plain
from s27_build_obstruction import checked_certificate
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_neighbor_replay import make_engine
from s27_verify_all import EXCLUSION_MANIFESTS, HERE, PROJECTION_MANIFESTS, RECIPES

NOTE = ('# Digests re-recorded with the portable engine build '
        '(c++ -O2 -std=c++17 -ffp-contract=off) by s27_rerecord.py; the old digests are in the '
        'files of the same name in the parent folder.')


def digest_of(path):
    with Path(path).open('rb') as data:
        return hashlib.file_digest(data, 'sha256').hexdigest()


def exclusion(task):
    engine_dir, bins, nodes, core = task
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        try:
            checked_certificate(lib, engine_dir, tmp, list(core), int(bins), int(nodes))
        except Exception as error:
            return None, f'{type(error).__name__}: {str(error)[:200]}'
        return digest_of(tmp/'certificate'), ''


def projection(task):
    engine_dir, key, bins, extra = task
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    source = (engine_dir/'engine.cpp').read_bytes()
    vacancies = tuple(map(int, key.split(',')))
    occupied = sorted(set(range(32)) - set(vacancies))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        try:
            engine = make_engine(source, tmp, vacancies, int(extra))
            grid = lib.angle_grid(int(bins))
            result = lib.run_engine(BOARD, CORE/2, marks(), occupied, occupied, engine=str(engine),
                                    grid=grid, K=int(bins), maxnodes=300, mindepth=.00002,
                                    maxsweeps=1000, workdir=tmp, cert=str(tmp/'tree'))
            if result['result'] != 'EXCLUDED':
                return None, f'producer returned {result["result"]}'
            lib.write_bundle(str(tmp/'certificate'), BOARD, CORE/2, marks(), occupied, occupied,
                             grid, str(tmp/'tree'))
            with contextlib.redirect_stdout(io.StringIO()):
                replay_plain(engine_dir/'check', tmp/'certificate', True, vacancies)
        except (Exception, SystemExit) as error:
            return None, f'{type(error).__name__}: {str(error)[:200]}'
        return digest_of(tmp/'certificate'), ''


def rewrite(pool, engine_dir, name, is_projection, out, limit):
    lines = (HERE/name).read_text().splitlines()
    rows = [line.split() for line in lines if line and not line.startswith('#')]
    if limit:
        rows = rows[:limit]
    if is_projection:
        tasks = [(engine_dir, key, bins, extra) for key, bins, extra, _ in rows]
        results = list(pool.map(projection, tasks, chunksize=1))
    else:
        tasks = [(engine_dir, bins, nodes, tuple(map(int, raw))) for bins, nodes, _, *raw in rows]
        results = list(pool.map(exclusion, tasks, chunksize=4))
    failures = [(row, why) for row, (new, why) in zip(rows, results) if new is None]
    changed = same = 0
    text = [line for line in lines if line.startswith('#')] + [NOTE]
    for row, (new, _) in zip(rows, results):
        if new is None:
            continue
        old = row[3] if is_projection else row[2]
        changed += new != old
        same += new == old
        if is_projection:
            text.append(' '.join([row[0], row[1], row[2], new]))
        else:
            text.append(' '.join([row[0], row[1], new, *row[3:]]))
    if not failures:
        out.mkdir(parents=True, exist_ok=True)
        (out/name).write_text('\n'.join(text) + '\n')
    return len(rows), changed, same, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--out', type=Path, default=RECIPES)
    parser.add_argument('--limit', type=int, help='only the first N rows of each manifest (a test)')
    args = parser.parse_args()
    engine_dir = args.engine_dir.resolve()
    for binary in ('engine', 'engine.cpp', 'sqlib.py', 'e1check', 'check'):
        if not (engine_dir/binary).exists():
            parser.error(f'missing {binary} in ENGINE_DIR')
    started = time.time()
    report, bad = [], 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for names, is_projection in ((EXCLUSION_MANIFESTS, False), (PROJECTION_MANIFESTS, True)):
            for name in names:
                total, changed, same, failures = rewrite(pool, engine_dir, name, is_projection,
                                                         args.out, args.limit)
                line = (f'{name}: {total} rows, {changed} digests changed, {same} unchanged, '
                        f'{len(failures)} failed, {time.time() - started:.0f} s')
                print(line, flush=True)
                report.append(line)
                for row, why in failures[:10]:
                    print('   FAILED', ' '.join(row[:6]), why, flush=True)
                    report.append('   FAILED ' + ' '.join(row[:6]) + ' ' + why)
                bad += len(failures)
    report.append('RESULT: ' + ('ALL ROWS RE-RECORDED' if not bad else f'{bad} ROWS FAILED'))
    print(report[-1])
    if not args.limit:
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out/'rerecord.receipt').write_text('\n'.join(report) + '\n')
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
