"""Replay shared occupied-mark obstructions and count the vacancy orbits they exclude."""
import argparse
import ast
import hashlib
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from s27_feasibility import BOARD, CORE, census, marks, permutations, load_module
from s27_build_obstruction import checked_certificate

HERE = Path(__file__).resolve().parent
ENDPOINTS = {(11,12,13,19,20), (6,8,11,20,24), (7,11,13,19,20), (6,8,16,20,24),
             (7,8,11,20,24), (7,11,13,20,24)}


def mask(indices):
    return sum(1 << i for i in indices)


def excluded_vacancy_masks(supports, mark_count, vacancy_count):
    """Enumerate the labelled vacancy sets disjoint from a verified support."""
    bits = tuple(1 << i for i in range(mark_count))
    excluded = set()
    for occupied in supports:
        available = [bit for bit in bits if not (bit & occupied)]
        excluded.update(map(sum, combinations(available, vacancy_count)))
    return excluded


def replay_recipes(path, directory, jobs):
    lib = load_module('sqlib', directory/'sqlib.py')
    def replay(line):
        bins, nodes, digest, *raw = line.split()
        core = tuple(map(int,raw))
        if (not 1 <= len(core) <= 27 or tuple(sorted(set(core))) != core or
                any(i not in range(32) for i in core) or not re.fullmatch('[0-9a-f]{64}',digest)):
            raise ValueError(f'invalid recipe: {line}')
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            checked_certificate(lib,directory,tmp,list(core),int(bins),int(nodes))
            with (tmp/'certificate').open('rb') as src:
                if hashlib.file_digest(src,'sha256').hexdigest() != digest:
                    raise ValueError(f'certificate hash differs for {core}')
        return core
    lines = [line for line in path.read_text().splitlines() if line and not line.startswith('#')]
    with ThreadPoolExecutor(jobs) as pool:
        return list(pool.map(replay,lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checker', type=Path, help='stock e1check executable')
    parser.add_argument('archive', type=Path)
    parser.add_argument('--write-remaining', type=Path,
                        help='write uncovered canonical representatives, one per line')
    parser.add_argument('--recipes', type=Path, action='append', default=[],
                        help='regenerate and replay an obstruction manifest (repeatable)')
    parser.add_argument('--jobs', type=int, default=1, help='concurrent recipe replays')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('--jobs must be positive')
    points = marks()
    symmetries = permutations(points)
    supports = set()
    with ZipFile(args.archive) as archive, tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        names = archive.namelist()
        if not names or len(set(names)) != len(names):
            raise ValueError('empty archive or duplicate entries')
        for name in names:
            if not re.fullmatch(r'[0-9]+(?:-[0-9]+)*\.cert', name):
                raise ValueError(name)
            core = tuple(map(int,name[:-5].split('-')))
            if tuple(sorted(set(core))) != core or any(i not in range(32) for i in core):
                raise ValueError(name)
            vacancies = sorted(set(range(32))-set(core))
            config = directory/'config'
            config.write_text(f'L {BOARD}\nRHO {CORE/2}\nN {len(core)}\nMARKS 32\n'+
                              ''.join(f'{x} {y}\n' for x,y in points))
            cert = directory/'certificate'
            with archive.open(name) as source, cert.open('wb') as target:
                shutil.copyfileobj(source,target)
            key = ','.join(map(str,vacancies))
            replay = subprocess.run([args.checker.resolve(),'config','certificate',key],
                                    cwd=directory,check=True,capture_output=True,text=True)
            if not replay.stdout.startswith(f'ACCEPT certificate U={key} '):
                raise RuntimeError(replay.stdout)
            supports.update(mask(p[i] for i in core) for p in symmetries)

    num_recipes = 0
    for path in args.recipes:
        recipes = replay_recipes(path,args.checker.resolve().parent,args.jobs)
        num_recipes += len(recipes)
        for core in recipes:
            supports.update(mask(p[i] for i in core) for p in symmetries)
    if args.recipes:
        print(f'Accepted additional recipes with matching hashes: {num_recipes}')
    reps = census(points)
    excluded_masks = excluded_vacancy_masks(supports,len(points),len(points)-27)
    excluded = {vacancies for vacancies in reps if mask(vacancies) in excluded_masks}
    if excluded & ENDPOINTS:
        raise ValueError('shared exclusion contradicts an exact endpoint witness')
    pilot = {ast.literal_eval(line.split(')')[0]+')')
             for line in (HERE/'s27_pilot.log').read_text().splitlines()
             if line.rstrip().endswith(' CHECKED')}
    if not (pilot | ENDPOINTS) <= set(reps):
        raise ValueError('unexpected noncanonical class')
    remaining = sorted(set(reps) - excluded - pilot - ENDPOINTS)
    if args.write_remaining:
        args.write_remaining.write_text(''.join(','.join(map(str,u))+'\n' for u in remaining))
    print(f'Accepted subset certificates: {len(names)}')
    print(f'Distinct supports after rack symmetries: {len(supports)}')
    print(f'Excluded vacancy classes: {len(excluded)} of {len(reps)}')
    print(f'Overlap with {len(pilot)} reported pilot exclusions: {len(pilot & excluded)}')
    print(f'New relative to the pilot: {len(excluded - pilot)}')
    print(f'Outside combined coverage including the {len(ENDPOINTS)} exact endpoint classes: '
          f'{len(remaining)}')


if __name__ == '__main__':
    main()
