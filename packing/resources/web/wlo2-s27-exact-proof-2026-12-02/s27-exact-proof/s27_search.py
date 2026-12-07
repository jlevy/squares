"""Producer for the pass-nine certificates: search a list of vacancy classes.

  exclude  stock engine and stock e1check, trying (bins:node budget) stages in order
  project  the split-tree engine of s27_neighbor_replay.py with the patched checker,
           trying (bins:extra split depth) stages until every leaf is closed

TARGETS has one class per line (five comma-separated vacant marks).  OUTPUT_DIR receives
`recipes` (manifest rows), `status` and, for projections, one receipt per class.
Runs are resumable.  Nothing here is trusted: s27_verify_all.py replays every row.

    python3 -B s27_search.py exclude ENGINE_DIR TARGETS OUTPUT_DIR --jobs 8
    python3 -B s27_search.py project ENGINE_DIR TARGETS OUTPUT_DIR --jobs 8
"""
import argparse
import contextlib
import hashlib
import io
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from s27_branches import replay_plain
from s27_build_obstruction import checked_certificate
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_neighbor_replay import make_engine

STAGES = {'exclude': '24:1,40:1,64:1',
          'project': '256:0,256:2,256:5,256:8'}


def digest_of(path):
    with path.open('rb') as data:
        return hashlib.file_digest(data, 'sha256').hexdigest()


def exclude(engine_dir, key, bins, nodes, tmp, timeout):
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    vacancies = tuple(map(int, key.split(',')))
    occupied = [i for i in range(32) if i not in vacancies]
    run = lib.run_engine
    lib.run_engine = lambda *a, **k: run(*a, timeout=timeout, **k)
    try:
        checked_certificate(lib, engine_dir, tmp, occupied, bins, nodes)
    except ValueError as error:
        return str(error), None, ''
    return 'closed', (bins, nodes, digest_of(tmp/'certificate'), *occupied), ''


def project(engine_dir, key, bins, extra_depth, tmp, timeout):
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    vacancies = tuple(map(int, key.split(',')))
    occupied = [i for i in range(32) if i not in vacancies]
    engine = make_engine((engine_dir/'engine.cpp').read_bytes(), tmp, vacancies, extra_depth)
    grid = lib.angle_grid(bins)
    result = lib.run_engine(BOARD, CORE/2, marks(), occupied, occupied, engine=str(engine),
                            grid=grid, K=bins, maxnodes=300, mindepth=.00002,
                            maxsweeps=1000, workdir=tmp, cert=str(tmp/'tree'), timeout=timeout)
    if result['result'] != 'EXCLUDED':
        return 'producer returned '+result['result'], None, ''
    certificate = tmp/'certificate'
    lib.write_bundle(str(certificate), BOARD, CORE/2, marks(), occupied, occupied, grid,
                     str(tmp/'tree'))
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            replay_plain(engine_dir/'check', certificate, True, vacancies)
    except SystemExit as error:
        return str(error), None, output.getvalue()
    return 'closed', (key, bins, extra_depth, digest_of(certificate)), output.getvalue()


def search(task):
    mode, engine_dir, key, stages, timeout = task
    log, text = [], ''
    for first, second in stages:
        with tempfile.TemporaryDirectory() as tmp:
            verdict, recipe, text = {'exclude': exclude, 'project': project}[mode](
                engine_dir, key, first, second, Path(tmp), timeout)
        log.append(f'{key} {first}:{second} {verdict}')
        if recipe:
            return key, recipe, text, log
    return key, None, text, log


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('mode', choices=sorted(STAGES))
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('targets', type=Path)
    parser.add_argument('output_dir', type=Path)
    parser.add_argument('--stages', help='comma-separated pairs, defaults depend on mode')
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--timeout', type=float, default=900)
    args = parser.parse_args()
    stages = [tuple(map(int, s.split(':')))
              for s in (args.stages or STAGES[args.mode]).split(',')]
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    status = out/'status'
    done = {line.split()[0] for line in status.read_text().splitlines()} if status.exists() else set()
    keys = [k for k in args.targets.read_text().split() if k not in done]
    survivors = []
    with ProcessPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(search, (args.mode, args.engine_dir.resolve(), key, stages,
                                        args.timeout)) for key in keys]
        for future in as_completed(futures):
            key, recipe, text, log = future.result()
            if text:
                (out/f'{key}.receipt').write_text(text)
            if recipe:
                with (out/'recipes').open('a') as f:
                    print(*recipe, file=f)
            else:
                survivors.append(key)
            with status.open('a') as f:
                print(key, 'closed' if recipe else 'open', log[-1].split(' ', 1)[1], file=f)
    (out/'survivors').write_text(''.join(k+'\n' for k in sorted(survivors)))
    print(f'searched {len(keys)}, closed {len(keys)-len(survivors)}, open {len(survivors)}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
