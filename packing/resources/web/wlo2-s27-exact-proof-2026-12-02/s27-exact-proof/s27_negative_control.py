"""Negative control: every checker must refuse a certificate whose cuts are pushed too deep.

For each of the four cut reasons (0 core, 1 nearer mark, 2 assigned mark inside, 4 overlap) the
script takes a few of the first 4000 cut lines of that reason in an accepted certificate (early
cuts, while the polygons are large), subtracts 200/1024 from the offset of the cut so that the cut
removes more than its reason justifies, and runs the stock checker `e1check`
and the Lean checker `sqcheck` on the result.  Every mutant must be refused by both, and the
unmutated certificate must be accepted by both.

    python3 -B s27_negative_control.py E1CHECK SQCHECK CERTIFICATE VACANCY_KEY [--per-reason 3]

VACANCY_KEY is the comma-separated list of vacant marks of the certificate's class.
"""
import argparse
import os
import random
import subprocess
import tempfile
from pathlib import Path

from s27_feasibility import BOARD, CORE, marks

ENVIRONMENT = {**os.environ, 'ELAN_TOOLCHAIN': 'leanprover/lean4:v4.36.0'}


def e1check(binary, certificate, key, count):
    with tempfile.TemporaryDirectory() as td:
        directory = Path(td)
        (directory/'certificate').write_bytes(certificate.read_bytes())
        (directory/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN {count}\nMARKS 32\n' +
                                        ''.join(f'{x} {y}\n' for x, y in marks()))
        run = subprocess.run([binary, 'config', 'certificate', key], cwd=directory,
                             capture_output=True, text=True)
    return run.stdout.startswith('ACCEPT'), (run.stdout or run.stderr).strip()[:100]


def sqcheck(binary, certificate):
    run = subprocess.run([binary, certificate], capture_output=True, text=True, env=ENVIRONMENT)
    return run.returncode == 0 and run.stdout.startswith('ACCEPT'), run.stdout.strip()[:100]


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('e1check', type=Path)
    parser.add_argument('sqcheck', type=Path)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('key')
    parser.add_argument('--per-reason', type=int, default=3)
    args = parser.parse_args()
    lines = args.certificate.read_text().split('\n')
    start = lines.index('PROOF')
    count = 32 - len(args.key.split(','))
    ok1, out1 = e1check(args.e1check, args.certificate, args.key, count)
    ok2, out2 = sqcheck(args.sqcheck, args.certificate)
    print(f'original: e1check {"ACCEPT" if ok1 else "REFUSE"}, sqcheck {"ACCEPT" if ok2 else "REFUSE"}')
    assert ok1 and ok2, (out1, out2)
    rng = random.Random(27)
    refused = 0
    for reason in ('0', '1', '2', '4'):
        pool = [i for i in range(start + 1, len(lines))
                if lines[i].startswith('C ') and lines[i].split()[6] == reason][:4000]
        for i in rng.sample(pool, min(args.per_reason, len(pool))):
            row = lines[i].split()
            row[5] = str(int(row[5]) - 200)
            mutated = list(lines)
            mutated[i] = ' '.join(row)
            with tempfile.TemporaryDirectory() as td:
                path = Path(td)/'mutant.cert'
                path.write_text('\n'.join(mutated))
                ok1, out1 = e1check(args.e1check, path, args.key, count)
                ok2, out2 = sqcheck(args.sqcheck, path)
            print(f'reason {reason} line {i + 1}: e1check {"ACCEPTED" if ok1 else "refused"}, '
                  f'sqcheck {"ACCEPTED" if ok2 else "refused"}')
            assert not ok1 and not ok2, f'a mutant was accepted: {out1} | {out2}'
            refused += 1
    print(f'NEGATIVE CONTROL PASSED: {refused} mutants refused by both checkers')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
