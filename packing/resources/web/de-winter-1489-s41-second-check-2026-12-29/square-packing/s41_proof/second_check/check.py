"""Checks a part of the 37 exceptional cases a second time, with the program in ../checker.

    python3 check.py

Needs Python 3.10+ and g++ or clang++ (on Windows use WSL). The program is compiled from ../checker with one change:
the board has side SIDE instead of 6.9267. SIDE is larger than the exact side L*, so a case that is impossible on this
board is impossible on every side up to L*.
"""
import shutil, subprocess, sys, time
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent
TOP = HERE.parent
sys.path.insert(0, str(TOP))
import run

SIDE = '6.9266931'
OLD = 'constexpr D HALF=3.46335;'
NEW = f'constexpr D HALF={SIDE}/2;'

def main():
    # L* is the only root of the polynomial for 7 - side near 0.0733; the first digits are enough here
    if not Decimal(SIDE) > Decimal('6.92669309446880223159'): sys.exit('The side is not above L*')
    source = run.BUILD/'second_check'
    if source.exists(): shutil.rmtree(source)
    shutil.copytree(TOP/'checker', source)
    text = (source/'engine.h').read_text()
    if text.count(OLD) != 1: sys.exit('engine.h has changed')
    (source/'engine.h').write_text(text.replace(OLD, NEW))
    exe = run.build(source/'check.cpp', 'second320', '-DKBINS=320')
    marks = (TOP/'trees.txt').read_text().split('\n')[:45]
    cases = (TOP/'exceptional.txt').read_text().split()
    trees = [l for l in (HERE/'trees.txt').read_text().split('\n') if l]
    wanted = {int(l.split()[0]): l.split()[1] for l in trees}
    if len(wanted) != len(trees) or any(cases[n] != m for n, m in wanted.items()): sys.exit('A tree does not belong to its case')
    t0 = time.time()
    r = subprocess.run([str(exe)], input='\n'.join(marks + trees) + '\n', capture_output=True, text=True)
    done = {int(w[1]): w[2] for w in (l.split() for l in r.stdout.splitlines()) if w[0] == 'PASS'}
    for n, m in sorted(done.items()): print(f'case {m}: impossible on side {SIDE}')
    if r.returncode or done != wanted: sys.exit('FAILED: ' + r.stderr[-300:])
    print(f'PASSED: {len(done)} of the {len(cases)} exceptional cases are impossible on side {SIDE}. {time.time()-t0:.0f} s')
if __name__ == '__main__': main()
