"""Reproduce the exact side-31 check. Python 3.9+ with standard library only."""
import argparse
from fractions import Fraction
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent
FLAGS = ['-O3', '-march=native', '-fopenmp',
         '-fsanitize=signed-integer-overflow,shift',
         '-fsanitize-undefined-trap-on-error']
SOURCE_HASH = 'e06387bf6ff02ead257ddaa2cc4463986dfbd727f775da6512ed6eca1810f41b'
TABLE_HASH = '4ae9de134b18e24e439d5539912ad70dafdadec46cc9497f26b674fd027accb6'
MASS = Fraction(2299914148327, 2415919104)
LAST = 'PROVED: s(31^2-9) = s(952) = 31'
ROW = re.compile(r'start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), '
                 r'special (\d+), open (\d+), (\d+) s')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table_mass(data):
    parts = data.split()
    require(parts[:4] == [b'FINITE', b'31', b'24', b'16777216'], 'wrong header')
    values = list(map(int, parts[4:]))
    n = 372
    require(len(values) == n*(n+15), 'wrong number of entries')
    require(0 <= min(values) and max(values) <= 16*(1 << 24), 'entry out of range')
    require(all(values[i*n+j] == values[j*n+i] for i in range(n) for j in range(i)),
            'asymmetric area table')
    a, l = sum(values[:n*n]), sum(values[n*n:])
    mass = Fraction(4*a + 8*24*l, 24*24*(1 << 24))
    require(mass < 952, 'mass is too large')
    return mass


def check_output(lines, column=None):
    rows = [tuple(map(int, match.groups())) for line in lines
            if (match := ROW.fullmatch(line))]
    expected = list(range(16)) if column is None else [column]
    require([r[0] for r in rows] == expected, 'incomplete column sequence')
    require(all(r[4] == 0 for r in rows), 'unresolved boxes')
    require(not any(l.startswith(('failed ', 'REJECTED')) for l in lines), 'rejection')
    require(len(lines) >= 3 and lines[0].startswith('K^2 - total mass = ')
            and lines[0].endswith('so c = 9'), 'wrong mass report')
    require(re.fullmatch(r'smallest accepted bound: [1-9]\d* ticks of 1/\(576\*2\^44\)',
                         lines[-2]), 'missing positive minimum')
    if column is None:
        require(lines[-1] == LAST, 'missing proof completion')
        require(rows[-1][1:4] == (493135696, 154583528, 650626),
                'counts differ from the reference run')
        require(lines[-2].startswith('smallest accepted bound: 87006 '),
                'minimum differs from the reference run')
    else:
        require(lines[-1].startswith('PARTIAL RUN:'), 'expected a partial run')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument('--cc', default=os.environ.get('CC', 'gcc'))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--column', type=int, choices=range(16), help='partial run only')
    mode.add_argument('--mass-only', action='store_true', help='omit geometric check')
    args = parser.parse_args()
    require(args.threads > 0, 'need a positive thread count')
    data = (ROOT / 'table.txt').read_bytes()
    require(sha256(data).hexdigest() == TABLE_HASH, 'certificate differs from release')
    mass = table_mass(data)
    require(mass == MASS, 'unexpected total mass')
    print('Exact total mass', mass, '   gap below 952', 952-mass, flush=True)
    if args.mass_only:
        print('Only the certificate format, symmetry and mass were checked.')
        return
    src = (ROOT / 'verify31.c').read_bytes()
    require(sha256(src).hexdigest() == SOURCE_HASH, 'C source differs from release')
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / 'verify31.c').write_bytes(src)
        (d / 'table.txt').write_bytes(data)
        exe = d / ('verify31.exe' if os.name == 'nt' else 'verify31')
        subprocess.run([args.cc, *FLAGS, 'verify31.c', '-o', str(exe)], cwd=d, check=True)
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
        elapsed = time.monotonic() - start
        check_output(lines, args.column)
        print('Elapsed seconds for the checker', round(elapsed, 2))
        if args.column is None:
            print('PASS. All 3,981,312 starting boxes covered. s(952) = 31.')
        else:
            print('Partial check only. No global conclusion.')


if __name__ == '__main__':
    main()
