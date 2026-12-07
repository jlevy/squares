"""Write the pose boxes of every projection leaf `G` of the 86 trees and the six attained certificates.

For each case the certificate is regenerated (or unpacked) as in s27_lean_projections.py, the patched
checker `check` and the rational corner test accept it, and the boxes it printed at every `G` leaf are
stored as integers in units of 1/100000: for each tile (by mark) xlo xhi ylo yhi slo shi, where
[slo, shi] bounds min(sin, cos) of the side angle.  The output is the data against which a leaf test is
developed; it is not evidence for the bound.

    python3 -B s27_leaf_poses.py ENGINE_DIR OUT.json [--jobs 2] [--keys K ...]
"""
import argparse
import contextlib
import io
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from s27_branches import replay_plain
from s27_feasibility import load_module
from s27_lean_projections import jobs_all, key_of, obtain


def job(task):
    engine_dir, job_row = task
    lib = load_module('sqlib', engine_dir/'sqlib.py')
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        vacancies = obtain(job_row, engine_dir, lib, directory)
        poses = []
        with contextlib.redirect_stdout(io.StringIO()):
            replay_plain(engine_dir/'check', directory/'certificate', True, vacancies,
                         check_pose=poses.append)
    leaves = []
    for pose in poses:
        leaves.append({str(mark): [int(v*100000) for pair in (x, y, tilt) for v in pair]
                       for mark, (x, y, tilt) in pose.items()})
    return key_of(job_row), leaves


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('engine_dir', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--jobs', type=int, default=2)
    parser.add_argument('--keys', nargs='*')
    args = parser.parse_args()
    engine_dir = args.engine_dir.resolve()
    jobs = jobs_all(set(args.keys or []))
    result = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for key, leaves in pool.map(job, [(engine_dir, j) for j in jobs], chunksize=1):
            result[key] = leaves
            print(key, len(leaves), flush=True)
            args.out.write_text(json.dumps(result))
    print(f'{len(result)} cases, {sum(map(len, result.values()))} G leaves')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
