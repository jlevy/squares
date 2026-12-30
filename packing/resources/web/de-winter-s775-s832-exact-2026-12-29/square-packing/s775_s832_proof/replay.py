# Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter.
"""Reproduce the exact covering calculations with Python 3.9+ and 64-bit GCC."""
import argparse
from fractions import Fraction
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from reference import REFERENCE, SOURCE_HASH, SCALAR, FAST, FAST_SCALAR, GUIDE_HASH, HINTS

ROOT = Path(__file__).resolve().parent
FLAGS = ['-O3', '-march=native', '-fopenmp',
         '-fsanitize=signed-integer-overflow,shift',
         '-fsanitize-undefined-trap-on-error']
ROW = re.compile(r'start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), '
                 r'special (\d+), open (\d+), (\d+) s')
UNIT = 24 * 24 * (1 << 32)
TARGET = {28: 775, 29: 832}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table_mass(data, k):
    data = data.replace(b'\r\n', b'\n')
    require(data.endswith(b'\n# GPT-6.3 Astra\n'), 'wrong table footer')
    parts = data.rsplit(b'#', 1)[0].split()
    require(parts[:4] == [b'FINITE', str(k).encode(), b'24', b'4294967296'], 'wrong header')
    values = list(map(int, parts[4:]))
    n = 12*k
    require(len(values) == n*(n+k//2), 'wrong number of entries')
    require(0 <= min(values) and max(values) <= 16*(1 << 32), 'entry out of range')
    require(all(values[i*n+j] == values[j*n+i] for i in range(n) for j in range(i)),
            'asymmetric area table')
    a, l = sum(values[:n*n]), sum(values[n*n:])
    centre = sum(values[-n:]) if k % 2 == 0 else 0
    mass = Fraction(4*a + 4*24*(2*l-centre), UNIT)
    require(Fraction(k*k) - mass >= Fraction(901, 100), 'mass exceeds the release limit')
    return mass


def check_output(lines, k, column=None, scalar=False, fast=False):
    if lines and lines[0] == '# GPT-6.3 Astra':
        lines = lines[1:]
    rows = [tuple(map(int, match.groups())) for line in lines
            if (match := ROW.fullmatch(line))]
    expected = list(range((k+1)//2)) if column is None else [column]
    require([r[0] for r in rows] == expected, 'incomplete column sequence')
    require(all(r[4] == 0 for r in rows), 'unresolved boxes')
    require(len(lines) == len(expected)+3, 'missing or unexpected output')
    require(not any(l.startswith(('failed ', 'REJECTED')) for l in lines), 'rejection')
    c = k*k - TARGET[k]
    ref = REFERENCE[k]
    deficit = k*k - Fraction(ref['mass'])
    require(lines[0].startswith(f'K^2 - total mass = {deficit*UNIT} / {UNIT} = ')
            and lines[0].endswith(f'so c = {c}'), 'wrong mass report')
    require(re.fullmatch(r'smallest accepted bound: [1-9]\d* ticks of 1/\(576\*2\^44\)',
                         lines[-2]), 'missing positive minimum')
    if column is None:
        last = f'PROVED: s({k}^2-{c}) = s({TARGET[k]}) = {k}'
        require(lines[-1] == last, 'missing proof completion')
        native, simple = (FAST[k], FAST_SCALAR[k]) if fast else (ref, SCALAR[k])
        options = [simple] if scalar else [native, simple]
        results = [list(r[1:4]) for r in rows]
        match = next((v for v in options if results == v['counts'] and
                      lines[-2].startswith(f"smallest accepted bound: {v['minimum']} ")), None)
        require(match is not None, 'unexpected counts')
        ref = match
        require(lines[-2].startswith(f"smallest accepted bound: {ref['minimum']} "),
                'unexpected minimum')
    else:
        require(lines[-1] == f'PARTIAL RUN: columns {column} to {column} accepted, no claim',
                'expected a partial run')


def unpack(k, output):
    import lzma
    header = b'# GPT-6.3 Astra\n'
    with output.open('wb') as dest:
        dest.write(header)
        for name, digest, size in HINTS[k]:
            data = (ROOT / 'splits' / name).read_bytes()
            require(sha256(data).hexdigest() == digest and data.startswith(header),
                    'incorrect split data for ' + name)
            raw = lzma.decompress(data[len(header):])
            require(len(raw) == size, 'incorrect split data length')
            dest.write(raw)
            del raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument('--scalar', action='store_true', help='disable AVX-512 estimates')
    parser.add_argument('--cc', default=os.environ.get('CC', 'gcc'))
    parser.add_argument('--side', type=int, choices=sorted(REFERENCE), help='check only one side')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--column', type=int, help='one column of the selected side')
    mode.add_argument('--mass-only', action='store_true', help='omit geometric check')
    path = parser.add_mutually_exclusive_group()
    path.add_argument('--plain', action='store_true', help='derive every split at run time')
    path.add_argument('--fast', action='store_true', help='require optional split files')
    args = parser.parse_args()
    require(not args.fast or (args.column is None and not args.mass_only),
            'fast replay requires a full check')
    fast = (args.fast or (not args.plain and (ROOT / 'splits').is_dir()
                          and args.column is None and not args.mass_only))
    if fast:
        require((ROOT / 'splits').is_dir(), 'make the folder splits first (see Replay.md), or omit --fast')
    require(args.threads > 0, 'need a positive thread count')
    if args.column is not None:
        require(args.side and 0 <= args.column < (args.side+1)//2, 'specify side and valid column')
    sides = [args.side] if args.side else sorted(REFERENCE)
    saved = {}
    for k in sides:
        data = (ROOT / f'side{k}.txt').read_bytes().replace(b'\r\n', b'\n')
        require(sha256(data).hexdigest() == REFERENCE[k]['hash'], 'table differs from release')
        saved[k] = data
        mass = table_mass(data, k)
        require(mass == Fraction(REFERENCE[k]['mass']), 'unexpected total mass')
        print('Side', k, '  exact mass', mass, '  gap below', TARGET[k], TARGET[k]-mass, flush=True)
    if args.mass_only:
        print('Only table format, symmetry and mass were checked.')
        return
    src = (ROOT / 'verify.c').read_bytes().replace(b'\r\n', b'\n')
    require(sha256(src).hexdigest() == SOURCE_HASH, 'C source differs from release')
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / 'verify.c').write_bytes(src)
        exe = d / ('verify.exe' if os.name == 'nt' else 'verify')
        flags = FLAGS + (['-DQ24_SCALAR'] if args.scalar else [])
        if fast:
            guide = (ROOT / 'guidance.h').read_bytes().replace(b'\r\n', b'\n')
            require(sha256(guide).hexdigest() == GUIDE_HASH, 'guidance.h differs from release')
            (d / 'guidance.h').write_bytes(guide)
            flags.append('-DQ24_GUIDED')
        print('Recorded subdivisions' if fast else 'Ordinary subdivision search', flush=True)
        subprocess.run([args.cc, *flags, 'verify.c', '-o', str(exe)], cwd=d, check=True)
        for k in sides:
            (d / 'table.txt').write_bytes(saved[k])
            if fast:
                unpack(k, d / 'splits.txt')
            cmd = [str(exe), 'table.txt']
            if args.column is not None:
                cmd.extend([str(args.column)] * 2)
            env = dict(os.environ, OMP_NUM_THREADS=str(args.threads))
            env.pop('Q24_BUDGET', None)
            print('Requested OpenMP threads', args.threads, flush=True)
            start = time.monotonic()
            lines = []
            with subprocess.Popen(cmd, cwd=d, env=env, stdout=subprocess.PIPE,
                                  text=True) as proc:
                for line in proc.stdout:
                    print(line, end='', flush=True)
                    lines.append(line.rstrip())
                require(proc.wait() == 0, 'C checker failed')
            check_output(lines, k, args.column, args.scalar, fast)
            print('Elapsed seconds for the checker', round(time.monotonic()-start, 2))
            if args.column is None:
                count = ((k+1)//2)**2 * 24**2 * 27
                print(f'PASS. All {count:,} starting boxes covered. s({TARGET[k]}) = {k}.', flush=True)
            else:
                print('Partial check only. No global conclusion.')


if __name__ == '__main__':
    main()
