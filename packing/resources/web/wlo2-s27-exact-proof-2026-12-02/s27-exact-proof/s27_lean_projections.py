"""Replay the projection trees with the Lean checker `sqproj`, whose acceptance is proved in Lean to give `SideGEH`.

`sqproj SUPPORT FILE` (lean_checker/SqProj.lean) runs `SqLeaf27.projRun27`: the header of the
certificate must be the rack of 27 squares with every assigned mark in the support, and the cached
tree walk of packing-26-unit-squares (`SqCheck.treeRunFastG`, commit
62c2534d67872d16757482f12a92a4a87c42ed75) must accept the tree with the leaf test `leafOk27`
(lean_checker/SqLeaf27State.lean, the corner test of s27_opposite.py in exact rational arithmetic)
at every projection leaf `G`.  `Sq27.projRun27_sound` (lean27/Sq27/Proj.lean) proves that an
accepted run gives `SideGEH B27 marks27 rho27 (maskSet SUPPORT)`.

For each of the 86 projection trees and the six stored attained certificates this script

  1. regenerates the certificate from its recipe and holds it to the recorded SHA-256 (the six
     attained ones are the stored archives);
  2. runs `sqproj` with the bit mask of the occupied marks (27 of the 32 marks, those that are not
     vacancies of the class), which must accept;
  3. (with --python-check) also runs the patched checker `check` and the Python corner test
     (`s27_branches.replay_plain`), which must accept and leave no unresolved leaf: an independent
     check that the Python and the Lean corner tests agree on the leaves of the tree.

`--summary` also compares the set of supports that `sqproj` accepted with the list `projA27` of
lean27/Sq27/Data.lean, the list that `Sq27.s27_lower_bound` takes (`ExternalProj27 projA27`).

One JSON line per certificate goes to the progress file, so an interrupted run resumes.  A run
takes the lock `FILE.lock`; creating `FILE.stop` asks it to finish the certificates in flight.

    python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --progress FILE [--jobs 4] [--keys K ...]
        [--python-check]
    python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --progress FILE --summary
    python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --control KEY      (mutation controls)
"""
import argparse
import contextlib
import fcntl
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from s27_branches import read_tree, replay_plain
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_neighbor_replay import make_engine
from s27_spot_projections import all_rows
from s27_verify_all import ATTAINED_CERTIFICATES

HERE = Path(__file__).resolve().parent
ACCEPT = re.compile(r'^ACCEPT PROJECTION (\S+) support=(\d+) steps=(\d+) cuts=(\d+) pair=(\d+) '
                    r'leaves=(\d+) gleaves=(\d+) splits=(\d+) tiles=([\d,]+) parse_ms=(\d+) '
                    r'fast_ms=(\d+)$')
DATA = HERE/'lean27'/'Sq27'/'Data.lean'

ENVIRONMENT = {**os.environ, 'ELAN_TOOLCHAIN': 'leanprover/lean4:v4.36.0'}


def attained_key(vacancies):
    return 'attained:' + ','.join(map(str, vacancies))


def jobs_all(keys=None):
    jobs = [('recipe', key, *row[1:]) for key, row in all_rows().items()]
    jobs += [('attained', ','.join(map(str, u)), name, None, None)
             for u, name in ATTAINED_CERTIFICATES.items()]
    if keys:
        jobs = [j for j in jobs if j[1] in keys]
    return jobs


def key_of(job):
    return job[1] if job[0] == 'recipe' else attained_key(tuple(map(int, job[1].split(','))))


def obtain(job, engine_dir, lib, directory):
    """Write the certificate of the job into directory/'certificate'; return its vacancies."""
    kind, key, a, b, digest = job
    vacancies = tuple(map(int, key.split(',')))
    cert = directory/'certificate'
    if kind == 'attained':
        with gzip.open(HERE/a, 'rb') as source:
            cert.write_bytes(source.read())
        return vacancies
    bins, extra = int(a), int(b)
    occupied = sorted(set(range(32)) - set(vacancies))
    engine = make_engine((engine_dir/'engine.cpp').read_bytes(), directory, vacancies, extra)
    grid = lib.angle_grid(bins)
    result = lib.run_engine(BOARD, CORE/2, marks(), occupied, occupied, engine=str(engine),
                            grid=grid, K=bins, maxnodes=300, mindepth=.00002, maxsweeps=1000,
                            workdir=directory, cert=str(directory/'tree'))
    if result['result'] != 'EXCLUDED':
        raise RuntimeError(f'producer returned {result["result"]}')
    lib.write_bundle(str(cert), BOARD, CORE/2, marks(), occupied, occupied, grid,
                     str(directory/'tree'))
    with cert.open('rb') as data:
        if hashlib.file_digest(data, 'sha256').hexdigest() != digest:
            raise ValueError(f'certificate hash differs for {key}')
    return vacancies


def support_mask(vacancies):
    """The bit mask of the occupied marks: the 27 marks that are not vacancies."""
    return sum(1 << k for k in range(32) if k not in vacancies)


def run_sqproj(sqproj, mask, path):
    """Run sqproj on the support `mask`; its stdout is one ACCEPT line.  On macOS the peak memory is
    read from `/usr/bin/time -l`."""
    timed = ['/usr/bin/time', '-l'] if sys.platform == 'darwin' else []
    run = subprocess.run([*timed, sqproj, str(mask), path], capture_output=True, text=True,
                         env=ENVIRONMENT)
    lines = run.stdout.splitlines()
    found = ACCEPT.match(lines[-1]) if lines else None
    peak = re.search(r'^\s*(\d+)\s+maximum resident set size', run.stderr, re.M)
    if run.returncode == 0 and found:
        return True, {'support': int(found[2]), 'steps': int(found[3]), 'cuts': int(found[4]),
                      'pair': int(found[5]), 'leaves': int(found[6]), 'gleaves': int(found[7]),
                      'splits': int(found[8]), 'tiles': found[9], 'ms': int(found[11]),
                      'rss_mb': round(int(peak[1])/2**20) if peak else None}
    return False, {'verdict': 'REJECT',
                   'output': (' '.join(lines[-3:]) or run.stderr.strip())[:400]}


def work(job, engine_dir, sqproj, lib, python_check=False):
    started = time.time()
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        vacancies = obtain(job, engine_dir, lib, directory)
        cert = directory/'certificate'
        with cert.open('rb') as data:
            sha = hashlib.file_digest(data, 'sha256').hexdigest()
        occupied = sorted(set(range(32)) - set(vacancies))
        mask = support_mask(vacancies)
        gleaves = sum(tag == 'G' for _, tag in read_tree(cert, vacancies))
        corner = None
        if python_check:        # the patched checker and the Python corner test, as a cross-check
            report = io.StringIO()
            with contextlib.redirect_stdout(report):
                replay_plain(engine_dir/'check', cert, True, vacancies)
            corner = sum('endpoint' in line for line in report.getvalue().splitlines())
        accepted, info = run_sqproj(sqproj, mask, str(cert))
    row = {'key': key_of(job), 'source': job[0], 'sha256': sha, 'gleaves': gleaves,
           'seconds': round(time.time() - started, 1)}
    if not accepted:
        return {**row, **info}
    if info['tiles'] != ','.join(map(str, occupied)) or info['support'] != mask:
        return {**row, 'verdict': 'REJECT', 'output': f'header of the answer differs: {info}'}
    if info['gleaves'] != gleaves:
        return {**row, 'verdict': 'REJECT',
                'output': f'{info["gleaves"]} G leaves in the answer, {gleaves} in the tree'}
    return {**row, 'verdict': 'ACCEPT', 'mask': mask,
            **({'corner_leaves': corner} if corner is not None else {}), **info}


def projA27_masks():
    """The list `projA27` of lean27/Sq27/Data.lean."""
    text = DATA.read_text()
    start = text.index('def projA27')
    return [int(x) for x in re.findall(r'\d+', text[start:text.index(']', start)])][1:]


def summarize(progress):
    rows = {}
    for line in progress.read_text().splitlines():
        row = json.loads(line)
        rows[row['key']] = row
    wanted = {key_of(j) for j in jobs_all()}
    accepted = [r for r in rows.values() if r['verdict'] == 'ACCEPT']
    rejected = [r for r in rows.values() if r['verdict'] != 'ACCEPT']
    missing = sorted(wanted - set(rows))
    print(f'projection cases in the manifests and the attained archives: {len(wanted)}')
    print(f'  replayed and accepted by the Lean checker: {len(accepted)}')
    print(f'  rejected: {len(rejected)}   not yet run: {len(missing)}')
    for r in rejected[:20]:
        print('    ', r['key'], r.get('output'))
    print(f'  cuts replayed: {sum(r["cuts"] for r in accepted)}   E leaves: '
          f'{sum(r["leaves"] for r in accepted)}   G leaves tested: '
          f'{sum(r["gleaves"] for r in accepted)}   checker time: '
          f'{sum(r["ms"] for r in accepted)/1000:.0f} s   peak memory of one '
          f'checker: {max([r.get("rss_mb") or 0 for r in accepted] or [0])} MB')
    lean_list = projA27_masks()
    masks = [r['mask'] for r in accepted]
    same = sorted(masks) == sorted(lean_list) and len(set(masks)) == len(masks)
    print(f'  supports accepted: {len(set(masks))}; the list projA27 of {DATA.relative_to(HERE)} has '
          f'{len(lean_list)}; ' + ('the same set' if same else 'THE SETS DIFFER'))
    done = not rejected and not missing and len(accepted) == len(wanted) and same
    print('RESULT: ' + ('ALL PROJECTION CASES REPLAYED' if done else 'INCOMPLETE'))
    return done


def control(args, lib):
    """Mutations that the Lean checker must reject."""
    import random
    job = next(j for j in jobs_all({args.control}))
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        vacancies = obtain(job, args.engine_dir.resolve(), lib, directory)
        mask = support_mask(vacancies)
        text = (directory/'certificate').read_text().split('\n')
        start = text.index('PROOF')
        cuts = [i for i in range(start + 1, min(start + 3000, len(text))) if text[i].startswith('C ')]
        rng = random.Random(5)
        outcomes = {}

        def verdict(lines):
            target = directory/'mutated'
            target.write_text('\n'.join(lines))
            accepted, info = run_sqproj(args.sqproj.resolve(), mask, str(target))
            return 'ACCEPT' if accepted else info['output']


        for reason in ('0', '1', '2', '4'):
            pool = [i for i in cuts if text[i].split()[6] == reason]
            for i in rng.sample(pool, min(2, len(pool))):
                row = text[i].split()
                row[5] = str(int(row[5]) - 200)        # a cut deeper than its reason supports
                mutated = list(text)
                mutated[i] = ' '.join(row)
                outcomes[f'reason {reason}, line {i + 1}'] = verdict(mutated)
        g = next(i for i in range(start + 1, len(text)) if text[i].strip() == 'G')
        outcomes[f'first G leaf (line {g + 1}) replaced by E 0'] = verdict(text[:g] + ['E 0'] + text[g + 1:])
        outcomes[f'first G leaf (line {g + 1}) replaced by P'] = verdict(text[:g] + ['P'] + text[g + 1:])
        outcomes['G leaf with an argument'] = verdict(text[:g] + ['G 0'] + text[g + 1:])
        # a wrong header: a mark moved, a wrong board side, a mark outside the support
        outcomes['board side 71339/12500 changed'] = verdict(
            [x.replace('71339/12500', '71340/12500', 1) if x == 'L 71339/12500' else x for x in text])
        first_mark = text.index('MARKS 32') + 1
        outcomes['first mark changed'] = verdict(
            text[:first_mark] + [text[first_mark].replace('23589/25000', '23590/25000', 1)]
            + text[first_mark + 1:])
        other = next(i for i, x in enumerate(text) if x.startswith('ASSIGNED '))
        fields = text[other].split()
        fields[1] = str(int(fields[1]) + 1)
        fields.append(str(vacancies[0]))       # a mark that is not in the support
        outcomes['an assigned mark outside the support'] = verdict(
            text[:other] + [' '.join(fields)] + text[other + 1:])
    for name, result in outcomes.items():
        print(f'{name}: {result[:110]}')
    bad = [name for name, result in outcomes.items() if result == 'ACCEPT']
    print('CONTROLS: ' + ('every mutation was rejected' if not bad else f'ACCEPTED: {bad}'))
    raise SystemExit(1 if bad else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('sqproj', type=Path)
    parser.add_argument('--progress', type=Path)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--keys', nargs='*', help='only these cases (vacancies as 5,6,8,19,20)')
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--control', help='mutation controls on this recipe case')
    parser.add_argument('--python-check', action='store_true',
                        help='also run the patched checker and the Python corner test on each case')
    args = parser.parse_args()
    engine_dir, sqproj = args.engine_dir.resolve(), args.sqproj.resolve()
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    if args.control:
        control(args, lib)
    if not args.progress:
        parser.error('--progress is needed')
    if args.summary:
        raise SystemExit(0 if summarize(args.progress) else 1)
    run_lock = open(str(args.progress) + '.lock', 'w')
    try:
        fcntl.flock(run_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit(f'another run holds {args.progress}.lock')
    stop = Path(str(args.progress) + '.stop')
    if stop.exists():
        raise SystemExit(f'{stop} exists: delete it to start a run')
    done = set()
    if args.progress.exists():
        done = {json.loads(line)['key'] for line in args.progress.read_text().splitlines()
                if json.loads(line)['verdict'] == 'ACCEPT'}
    jobs = [j for j in jobs_all(set(args.keys or [])) if key_of(j) not in done]
    jobs.sort(key=lambda j: j[0] != 'recipe')      # the attained certificates (large) last
    print(f'{len(done)} already accepted; {len(jobs)} to run with {args.jobs} workers', flush=True)
    lock, counter = threading.Lock(), [0]

    def task(job):
        if stop.exists():
            return
        try:
            row = work(job, engine_dir, sqproj, lib, args.python_check)
        except (Exception, SystemExit) as error:      # a failure is a record, not a stop
            row = {'key': key_of(job), 'source': job[0], 'verdict': 'REJECT',
                   'output': f'driver error: {type(error).__name__}: {error}'[:400]}
        with lock:
            with args.progress.open('a') as out:
                out.write(json.dumps(row) + '\n')
            counter[0] += 1
            print(f'[{counter[0]}/{len(jobs)}] {row["key"]} {row["verdict"]} '
                  f'{row.get("cuts", "")} cuts {row.get("seconds", "")} s '
                  f'{row.get("output", "")}', flush=True)

    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(task, jobs))
    print(f'run finished: {counter[0]} done' + (' (stop file)' if stop.exists() else ''))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
