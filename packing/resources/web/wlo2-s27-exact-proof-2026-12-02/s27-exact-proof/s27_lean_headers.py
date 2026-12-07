"""Check with a Lean program that every exclusion certificate has the header of the rack.

The statement `ExternalRun27` of lean27/Sq27/Run.lean asks, for each of the 7,479 supports, for a certificate
`c` whose header is the rack (board 71339/12500, rho 9999/20000, the 32 marks, every assigned mark in the
support) and which the Lean checker `checkCertFast` accepts.  `sqcheck` does not check the header.  The
executable `sqhead` (lean_checker/SqHead.lean) does: it parses a certificate with the parser of `sqcheck`
and checks `SqLeaf27.rackHeaderOk` for a support.  `Sq27.externalRun27_of_checks` (lean27/Sq27/Proj.lean) turns the
two acceptances of one certificate into `ExternalRun27`.

This driver regenerates each certificate exactly as s27_lean_replay.py does (the 48 stored ones are read from the
archive), and for each one

  1. requires its SHA-256 to equal the recorded digest of the recipe (stored certificates: only the next point);
  2. requires its SHA-256 to equal the one that s27_lean_replay.py recorded when `sqcheck` accepted that
     certificate (the replay progress file), so that both programs saw the same bytes;
  3. runs `sqhead` with the bit mask of the support of the recipe, which must accept;
  4. requires the counts that `sqhead` prints (steps, cuts, pair, leaves, splits, tiles) to equal those that
     `sqcheck` printed for the same file: the same parser gave the same certificate.

`--summary` also requires that the multiset of masks accepted is exactly the list `supports27` of
lean27/Sq27/Data.lean, the list that `Sq27.s27_lower_bound` takes (`ExternalRun27 supports27`).

One JSON line per certificate goes to the progress file, so an interrupted run resumes.  A run takes the lock
`FILE.lock`; creating `FILE.stop` asks it to finish the certificates in flight.

    python3 -B s27_lean_headers.py ENGINE_DIR SQHEAD --replay s27_lean_replay.jsonl --progress FILE [--jobs 2]
        [--limit N] [--no-archive]
    python3 -B s27_lean_headers.py ENGINE_DIR SQHEAD --replay s27_lean_replay.jsonl --progress FILE --summary
    python3 -B s27_lean_headers.py ENGINE_DIR SQHEAD --replay s27_lean_replay.jsonl --control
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

from s27_feasibility import load_module
from s27_lean_replay import jobs_from_manifests, key_of, regenerate
from s27_shared_exclusions import mask
from s27_verify_all import ARCHIVE, EXCLUSION_MANIFESTS

HERE = Path(__file__).resolve().parent
DATA = HERE/'lean27'/'Sq27'/'Data.lean'
HEADER_OK = re.compile(r'^HEADER-OK (\S+) support=(\d+) steps=(\d+) cuts=(\d+) pair=(\d+) leaves=(\d+) '
                       r'splits=(\d+) tiles=([\d,]+)$')
ENVIRONMENT = {**os.environ, 'ELAN_TOOLCHAIN': 'leanprover/lean4:v4.36.0'}
COUNTS = ('steps', 'cuts', 'pair', 'leaves', 'splits')


def supports27_masks():
    """The list `supports27` of lean27/Sq27/Data.lean."""
    text = DATA.read_text()
    start = text.index('def supports27')
    return [int(x) for x in re.findall(r'\d+', text[start:text.index(']', start)])][1:]


def load_replay(path):
    rows = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        rows[row['key']] = row
    return rows


def run_sqhead(sqhead, support, path):
    run = subprocess.run([sqhead, str(support), str(path)], capture_output=True, text=True, env=ENVIRONMENT)
    line = run.stdout.strip()
    found = HEADER_OK.match(line)
    if run.returncode == 0 and found:
        return {'ok': True, 'support': int(found[2]), 'steps': int(found[3]), 'cuts': int(found[4]),
                'pair': int(found[5]), 'leaves': int(found[6]), 'splits': int(found[7]), 'tiles': found[8]}
    return {'ok': False, 'output': (line + ' ' + run.stderr.strip())[:400]}


def work(job, engine_dir, sqhead, lib, replay):
    source, core_text, bins, nodes, digest = job
    key = key_of(job)
    core = [int(x) for x in re.split('[,-]', core_text)]
    started = time.time()
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        if source == 'archive':
            with ZipFile(HERE/ARCHIVE) as archive:
                (directory/'certificate').write_bytes(archive.read(core_text.replace(',', '-') + '.cert'))
        else:
            regenerate(lib, bins, nodes, core, directory)
        data = (directory/'certificate').read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        base = {'key': key, 'source': source, 'core': core, 'sha256': sha}
        if source != 'archive' and sha != digest:
            return {**base, 'verdict': 'REJECT', 'output': 'SHA-256 differs from the recipe'}
        before = replay.get(key)
        if before is None or before['verdict'] != 'ACCEPT':
            return {**base, 'verdict': 'REJECT', 'output': 'no accepted sqcheck row for this certificate'}
        if before['sha256'] != sha:
            return {**base, 'verdict': 'REJECT',
                    'output': 'SHA-256 differs from the file that sqcheck accepted'}
        support = mask(core)
        info = run_sqhead(sqhead, support, directory/'certificate')
    if not info['ok']:
        return {**base, 'verdict': 'REJECT', 'output': info['output']}
    differ = [name for name in COUNTS if info[name] != before[name]]
    if info['tiles'] != before['tiles']:
        differ.append('tiles')
    if info['support'] != support or differ:
        return {**base, 'verdict': 'REJECT',
                'output': f'sqhead and sqcheck disagree on {differ or "the support"}'}
    return {**base, 'verdict': 'ACCEPT', 'mask': support, **{n: info[n] for n in COUNTS},
            'tiles': info['tiles'], 'seconds': round(time.time() - started, 1)}


def summarize(progress, replay_path):
    rows = {}
    for line in progress.read_text().splitlines():
        row = json.loads(line)
        rows[row['key']] = row
    replay = load_replay(replay_path)
    accepted = [r for r in rows.values() if r['verdict'] == 'ACCEPT']
    rejected = [r for r in rows.values() if r['verdict'] != 'ACCEPT']
    wanted = {k for k, r in replay.items() if r['verdict'] == 'ACCEPT'}
    missing = sorted(wanted - set(rows))
    print(f'certificates accepted by sqcheck (replay progress file): {len(wanted)}')
    print(f'  header accepted by sqhead, same bytes and same counts: {len(accepted)}')
    print(f'  rejected: {len(rejected)}   not yet run: {len(missing)}')
    for r in rejected[:20]:
        print('    ', r['key'], r.get('output'))
    lean_list = supports27_masks()
    masks = [r['mask'] for r in accepted]
    same = sorted(masks) == sorted(lean_list)
    print(f'  supports accepted: {len(masks)}; the list supports27 of {DATA.relative_to(HERE)} has '
          f'{len(lean_list)}; ' + ('the same multiset' if same else 'THE LISTS DIFFER'))
    done = not rejected and not missing and len(accepted) == len(wanted) and same
    print('RESULT: ' + ('ALL EXCLUSION HEADERS CHECKED' if done else 'INCOMPLETE'))
    return done


def control(args, replay):
    """Mutations of the header that sqhead must reject, on one stored certificate."""
    with ZipFile(HERE/ARCHIVE) as archive:
        name = min(archive.infolist(), key=lambda i: i.file_size).filename
        text = archive.read(name).decode().split('\n')
    core = [int(x) for x in name[:-5].split('-')]
    support = mask(core)
    outcomes = {}
    with tempfile.TemporaryDirectory() as td:
        target = Path(td)/'mutated'

        def verdict(lines, m=support):
            target.write_text('\n'.join(lines))
            info = run_sqhead(args.sqhead.resolve(), m, target)
            return 'ACCEPT' if info['ok'] else info['output'].replace(str(target), '<file>')

        outcomes['the original'] = verdict(text)
        outcomes['board side 71339/12500 changed'] = verdict(
            ['L 71340/12500' if x == 'L 71339/12500' else x for x in text])
        outcomes['rho changed'] = verdict(['RHO 9998/20000' if x.startswith('RHO ') else x for x in text])
        first = text.index('MARKS 32') + 1
        marked = list(text)
        marked[first] = marked[first].replace('23589/25000', '23590/25000', 1)
        outcomes['first mark changed'] = verdict(marked)
        swapped = list(text)
        swapped[first], swapped[first + 1] = swapped[first + 1], swapped[first]
        outcomes['two marks exchanged'] = verdict(swapped)
        outcomes['one mark missing'] = verdict(text[:first] + text[first + 1:])
        outcomes['support lacking an assigned mark'] = verdict(text, support & ~(1 << core[0]))
        outcomes['a different support with the same size'] = verdict(
            text, (support & ~(1 << core[0])) | (1 << next(i for i in range(32) if i not in core)))
    for label, result in outcomes.items():
        print(f'{label}: {result[:110]}')
    bad = [label for label, result in outcomes.items() if (result == 'ACCEPT') != (label == 'the original')]
    print('CONTROLS: ' + ('the original is accepted and every mutation was rejected' if not bad
                          else f'WRONG VERDICT: {bad}'))
    raise SystemExit(1 if bad else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('sqhead', type=Path)
    parser.add_argument('--replay', type=Path, required=True, help='progress file of s27_lean_replay.py')
    parser.add_argument('--progress', type=Path)
    parser.add_argument('--jobs', type=int, default=2)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--no-archive', action='store_true')
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--control', action='store_true')
    args = parser.parse_args()
    replay = load_replay(args.replay)
    if args.control:
        control(args, replay)
    if not args.progress:
        raise SystemExit('--progress FILE is required')
    if args.summary:
        raise SystemExit(0 if summarize(args.progress, args.replay) else 1)
    engine_dir, sqhead = args.engine_dir.resolve(), args.sqhead.resolve()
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
    jobs = [j for j in jobs_from_manifests(list(EXCLUSION_MANIFESTS), not args.no_archive)
            if key_of(j) not in done]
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
            row = work(job, engine_dir, sqhead, lib, replay)
        except Exception as error:  # a failure is a record, not a stop
            row = {'key': key_of(job), 'source': job[0], 'core': job[1], 'verdict': 'REJECT',
                   'output': f'driver error: {error}'[:400]}
        with lock:
            with args.progress.open('a') as out:
                out.write(json.dumps(row) + '\n')
            counter[0] += 1
            if row['verdict'] != 'ACCEPT' or counter[0] % 200 == 0:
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
