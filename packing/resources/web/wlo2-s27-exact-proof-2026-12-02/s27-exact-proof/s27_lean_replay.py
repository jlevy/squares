"""Replay every exclusion certificate with the Lean checker of the s(26) project.

The checker is `sqcheck`, built from `lean/SqCheck/{Core,Ref,Fast,Boards,Tree}.lean` and
`lean/SqCli.lean` of packing-26-unit-squares at commit 62c2534d67872d16757482f12a92a4a87c42ed75.
Its soundness theorem `Sq26.checkCertFast_sound` is proved in Lean for any board, marks and
tiles.  Nothing here uses e1check.  Each certificate is regenerated from its recipe, held to the
recorded SHA-256, written to a temporary file, passed to `sqcheck`, and deleted.

One JSON line per certificate goes to the progress file, so an interrupted run resumes.  The
certificates are taken in a fixed random order (seed 27), so any prefix of a run is a random
sample of all of them.

    python3 -B s27_lean_replay.py ENGINE_DIR SQCHECK --progress FILE [--jobs 4]
        [--limit N] [--manifest NAME ...] [--no-archive]
    python3 -B s27_lean_replay.py ENGINE_DIR SQCHECK --progress FILE --summary [--excluded FILE]

A run takes the lock `FILE.lock`, so two runs cannot share a progress file.  Creating the file
`FILE.stop` asks the run to finish the certificates in flight and exit; delete it before the next
run.  Killing the run is also safe: finished certificates are already in the progress file, and
the few in flight are redone.  `kill -STOP` and `kill -CONT` on the process group pause it.

`sqcheck` does not check that the header of a certificate is the rack's (`HeaderOK27` of `ExternalRun27`); that is
done by `sqhead` on the same files, with `s27_lean_headers.py`, which needs this run's progress file.

`--summary` reads the progress file only.  With `--excluded` (the list written by
`s27_verify_all.py --write-excluded`) it also compares the classes covered by the supports that
the Lean checker accepted with that list.
"""
import argparse
import fcntl
import hashlib
import json
import os
import random
import re
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

from s27_feasibility import BOARD, CORE, census, load_module, marks, permutations
from s27_shared_exclusions import excluded_vacancy_masks, mask
from s27_verify_all import ARCHIVE, EXCLUSION_MANIFESTS, RECIPES

HERE = Path(__file__).resolve().parent
ACCEPT = re.compile(r'^ACCEPT (\S+) steps=(\d+) cuts=(\d+) pair=(\d+) leaves=(\d+) splits=(\d+) '
                    r'tiles=([\d,]+) used=([\d,]*) parse_ms=(\d+) fast_ms=(\d+)$')
ENVIRONMENT = {**os.environ, 'ELAN_TOOLCHAIN': 'leanprover/lean4:v4.36.0'}


def run_sqcheck(sqcheck, path):
    """Run the checker and return its parsed ACCEPT line, or a REJECT description."""
    run = subprocess.run([sqcheck, path], capture_output=True, text=True, env=ENVIRONMENT)
    line = run.stdout.strip()
    found = ACCEPT.match(line)
    if run.returncode == 0 and found:
        return {'verdict': 'ACCEPT', 'steps': int(found[2]), 'cuts': int(found[3]),
                'pair': int(found[4]), 'leaves': int(found[5]), 'splits': int(found[6]),
                'tiles': found[7], 'used': found[8], 'ms': int(found[10])}
    return {'verdict': 'REJECT', 'output': (line + ' ' + run.stderr.strip())[:400]}


def regenerate(lib, bins, nodes, core, directory):
    points = marks()
    grid = lib.angle_grid(bins)
    result = lib.run_engine(BOARD, CORE/2, points, core, core, K=bins, grid=grid, maxnodes=nodes,
                            workdir=str(directory), cert=str(directory/'tree'))['result']
    if result != 'EXCLUDED':
        raise ValueError(f'Producer returned {result}')
    lib.write_bundle(str(directory/'certificate'), BOARD, CORE/2, points, core, core, grid,
                     str(directory/'tree'))
    return directory/'certificate'


def jobs_from_manifests(names, with_archive):
    jobs = []
    if with_archive:
        with ZipFile(HERE/ARCHIVE) as archive:
            jobs += [('archive', name[:-5], None, None, None) for name in archive.namelist()]
    for name in names:
        for line in (RECIPES/name).read_text().splitlines():
            if line and not line.startswith('#'):
                bins, nodes, digest, *raw = line.split()
                core = ','.join(raw)
                jobs.append((name, core, int(bins), int(nodes), digest))
    return jobs


def key_of(job):
    return f'{job[0]}:{job[1].replace("-", ",")}'


def work(job, engine_dir, sqcheck, lib):
    source, core_text, bins, nodes, digest = job
    core = [int(x) for x in re.split('[,-]', core_text)]
    started = time.time()
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        if source == 'archive':
            with ZipFile(HERE/ARCHIVE) as archive:
                (directory/'certificate').write_bytes(archive.read(core_text.replace(',', '-') + '.cert'))
        else:
            regenerate(lib, bins, nodes, core, directory)
            with (directory/'certificate').open('rb') as data:
                if hashlib.file_digest(data, 'sha256').hexdigest() != digest:
                    raise ValueError(f'certificate hash differs for {core}')
        with (directory/'certificate').open('rb') as data:
            sha = hashlib.file_digest(data, 'sha256').hexdigest()
        result = run_sqcheck(sqcheck, str(directory/'certificate'))
    if result['verdict'] == 'ACCEPT':
        if [int(x) for x in result['tiles'].split(',')] != core:
            result = {'verdict': 'REJECT', 'output': 'tiles differ from the recipe'}
        elif not set(map(int, filter(None, result['used'].split(',')))) <= set(core):
            result = {'verdict': 'REJECT', 'output': 'USED not inside the support'}
    return {'key': key_of(job), 'source': source, 'core': core, 'bins': bins, 'nodes': nodes,
            'sha256': sha, 'seconds': round(time.time() - started, 1), **result}


def summarize(progress, excluded_file):
    rows = {}
    for line in progress.read_text().splitlines():
        row = json.loads(line)
        rows[row['key']] = row
    rejected = [r for r in rows.values() if r['verdict'] != 'ACCEPT']
    accepted = [r for r in rows.values() if r['verdict'] == 'ACCEPT']
    print(f'certificates in the progress file: {len(rows)}')
    print(f'  accepted by the Lean checker: {len(accepted)}')
    print(f'  rejected: {len(rejected)}')
    for r in rejected[:20]:
        print('    ', r['key'], r.get('output'))
    by_source = {}
    for r in accepted:
        entry = by_source.setdefault(r['source'], [0, 0, 0])
        entry[0] += 1
        entry[1] += r['cuts']
        entry[2] += r['ms']
    for name, (n, cuts, ms) in sorted(by_source.items()):
        print(f'  {name}: {n} accepted, {cuts} cuts replayed, {ms/1000:.0f} s checker time')
    if excluded_file:
        points = marks()
        symmetries = permutations(points)
        supports = {mask(p[i] for i in r['core']) for r in accepted for p in symmetries}
        masks = excluded_vacancy_masks(supports, len(points), len(points) - 27)
        covered = {v for v in census(points) if mask(v) in masks}
        stock = {tuple(map(int, line.split(','))) for line in excluded_file.read_text().split()}
        print(f'classes covered by the supports the Lean checker accepted: {len(covered)}')
        print(f'classes the stock replay excluded: {len(stock)}')
        print(f'  excluded by stock only: {len(stock - covered)}   by Lean only: {len(covered - stock)}')
    return not rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('sqcheck', type=Path)
    parser.add_argument('--progress', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--manifest', action='append', help='only these manifests (default: all)')
    parser.add_argument('--no-archive', action='store_true')
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--excluded', type=Path)
    args = parser.parse_args()
    if args.summary:
        raise SystemExit(0 if summarize(args.progress, args.excluded) else 1)
    engine_dir, sqcheck = args.engine_dir.resolve(), args.sqcheck.resolve()
    run_lock = open(str(args.progress) + '.lock', 'w')   # held until the process exits
    try:
        fcntl.flock(run_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit(f'another run holds {args.progress}.lock')
    stop = Path(str(args.progress) + '.stop')
    if stop.exists():
        raise SystemExit(f'{stop} exists: delete it to start a run')
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    done = set()
    if args.progress.exists():
        done = {json.loads(line)['key'] for line in args.progress.read_text().splitlines()
                if json.loads(line)['verdict'] == 'ACCEPT'}
    names = args.manifest or list(EXCLUSION_MANIFESTS)
    jobs = [j for j in jobs_from_manifests(names, not args.no_archive) if key_of(j) not in done]
    random.Random(27).shuffle(jobs)   # any prefix of a run is then a random sample
    if args.limit:
        jobs = jobs[:args.limit]
    print(f'{len(done)} already accepted; {len(jobs)} to run with {args.jobs} workers', flush=True)
    lock = threading.Lock()
    counter = [0]

    def task(job):
        if stop.exists():
            return None
        try:
            row = work(job, engine_dir, sqcheck, lib)
        except Exception as error:  # a failure is a record, not a stop
            row = {'key': key_of(job), 'source': job[0], 'core': job[1], 'verdict': 'REJECT',
                   'output': f'driver error: {error}'[:400]}
        with lock:
            with args.progress.open('a') as out:
                out.write(json.dumps(row) + '\n')
            counter[0] += 1
            if row['verdict'] != 'ACCEPT' or counter[0] % 100 == 0:
                print(f'[{counter[0]}/{len(jobs)}] {row["key"]} {row["verdict"]} '
                      f'{row.get("output", "")}', flush=True)
        return row

    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(task, jobs))
    skipped = sum(r is None for r in rows)
    rows = [r for r in rows if r is not None]
    bad = [r for r in rows if r['verdict'] != 'ACCEPT']
    print(f'run finished: {len(rows) - len(bad)} accepted, {len(bad)} rejected'
          + (f', {skipped} left for a later run (stop file)' if skipped else ''), flush=True)
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
