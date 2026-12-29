"""Checks the complete proof that the smallest square containing 41 unit squares has side L* = 6.92669309446880223...

    python run.py                 everything, on all processors
    python run.py --jobs 4        with 4 processes
    python run.py --only exceptional    only the 37 exceptional cases and the exact side
    python run.py --only ordinary       only the 37,489 ordinary cases
    python run.py --sample 200    ordinary part with only 200 random trees (a trial, not a proof)
    python run.py --tests         tests of the checker of the ordinary part
    python run.py --compile       on Windows: compile the programs with clang++ instead of using windows/

Needs Python 3.10+ with sympy. Linux, WSL and macOS also need g++ or clang++. The folder windows/ holds the same
programs, compiled.
"""
import argparse, os, random, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cases
import cover
import exceptional
import packing

HERE = Path(__file__).resolve().parent
BUILD = HERE/'build'
WINDOWS = os.name == 'nt'

def compiler():
    names = [os.environ['CXX']] if os.environ.get('CXX') else (['clang++'] if WINDOWS else ['g++', 'clang++'])
    for n in names:
        if shutil.which(n): return [n], '-march=native'
    sys.exit('No C++ compiler found. Install g++ or clang++. On Windows the easiest way is WSL.')

def build(source, target, *options):
    cxx, cpu = compiler()
    BUILD.mkdir(exist_ok=True)
    out = BUILD/(target + ('.exe' if WINDOWS else ''))
    # -ffp-contract=off: the compiler may not merge roundings by itself, so every processor gives the same result
    cmd = cxx + ['-std=c++17', '-O3', cpu, '-ffp-contract=off', '-w', *options, str(source), '-o', str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit('Compilation failed:\n' + r.stderr[-3000:])
    return out

def call(exe, text, *args):
    p = subprocess.Popen([str(exe), *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         creationflags=0x4000 if WINDOWS else 0)          # below normal priority on Windows
    if WINDOWS:                                                            # and no power saving for this program
        import ctypes
        from ctypes import wintypes
        class State(ctypes.Structure):
            _fields_ = [(n, wintypes.ULONG) for n in ('version', 'control', 'state')]
        s = State(1, 1, 0)
        ctypes.windll.kernel32.SetProcessInformation(wintypes.HANDLE(int(p._handle)), 4, ctypes.byref(s), ctypes.sizeof(s))
    o, e = p.communicate(text.encode())
    return p.returncode, o.decode().replace('\r', ''), e.decode().replace('\r', '')

def check(exe, head, rows, receipts, jobs, label):
    """runs the trees in parallel; returns the numbers that passed with the right receipt and those left open"""
    size = max(1, min(40, len(rows)//(8*jobs) + 1))
    rows = rows[:]; random.Random(1).shuffle(rows)
    parts = [rows[i:i+size] for i in range(0, len(rows), size)]
    passed, still, t0, shown, info = set(), set(), time.time(), 0.0, ''
    def work(part): return part, call(exe, head + '\n'.join(part) + '\n')
    with ThreadPoolExecutor(jobs) as pool:
        for n, (part, (code, out, err)) in enumerate(pool.map(work, parts), 1):
            if code not in (0, 1): sys.exit('The checker stopped: ' + err[-500:])
            asked, answered = {int(r.split(' ', 1)[0]) for r in part}, set()
            for line in out.splitlines():
                word, rest = line.split(' ', 1); number = int(rest.split()[0]); answered.add(number)
                if word == 'PASS':
                    if rest.rsplit(' ', 1)[0] != receipts[number]: sys.exit(f'Tree {number}: unexpected receipt\n{line}')
                    passed.add(number)
                elif word == 'OPEN': still.add(number)
                else: sys.exit('Unexpected output: ' + line)
            if asked != answered: sys.exit('Some trees got no answer')
            info = err.split(' angle')[0]
            if time.time()-shown > 5 or n == len(parts):
                shown = time.time()
                print(f'\r  {label}: {len(passed)} of {len(rows)} trees passed, {len(still)} open, {shown-t0:.0f} s   ', end='', flush=True)
    print(f' [{info}]')
    return passed, still

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
    a.add_argument('--trees', default=str(HERE/'trees.txt'))
    a.add_argument('--sample', type=int, default=0)
    a.add_argument('--tests', action='store_true')
    a.add_argument('--only', choices=('ordinary', 'exceptional'))
    a.add_argument('--compile', action='store_true')
    o = a.parse_args(); t0 = time.time()
    if o.tests:
        for name in ('packings', 'pairs'):
            for n, (text, extra) in enumerate((('', []), (' without rounding allowance', ['-DSHARP']),
                                (' without rounding allowance, fewer directions', ['-DSHARP', '-DTOLK=3e-4f']),
                                (' without rounding allowance, 320 angle steps', ['-DSHARP', '-DKBINS=320']))):
                exe = build(HERE/'tests'/f'{name}.cpp', f'test_{name}_{n}', *extra)
                print(f'{name}{text}:', flush=True)
                if subprocess.run([str(exe), '20', str(random.randrange(10**6))], cwd=HERE).returncode: sys.exit('A TEST FAILED')
        print('All tests passed.'); return
    try: import sympy
    except ImportError:
        if o.only != 'ordinary' and not o.sample: sys.exit('This needs the Python package sympy:  python -m pip install sympy')
    exceptional_too, ordinary_too = o.only != 'ordinary' and not o.sample, o.only != 'exceptional'
    compiled = WINDOWS and not o.compile
    normal, fine = HERE/'windows'/'check160.exe', HERE/'windows'/'check320.exe'
    if ordinary_too and not compiled:
        print('Compiling the checker ...', flush=True)
        normal = build(HERE/'checker'/'check.cpp', 'check160')
        fine = build(HERE/'checker'/'check.cpp', 'check320', '-DKBINS=320')
    print('1. Packing, marks and list of cases', flush=True)
    if packing.main() or cover.main(o.trees): sys.exit(1)
    receipts = cases.main(o.trees, str(HERE/'exceptional.txt'))
    if exceptional_too:
        print('2. The 37 exceptional cases and the exact side', flush=True)
        exceptional.main(o.trees, HERE/'exceptional.txt', o.jobs, build, compiled)
    if ordinary_too:
        print('3. The 37,489 ordinary cases', flush=True)
        lines = open(o.trees).read().split('\n')
        head, rows = '\n'.join(lines[:45]) + '\n', [l for l in lines[45:] if l]
        if o.sample: rows = random.sample(rows, min(o.sample, len(rows)))
        passed, still = check(normal, head, rows, receipts, o.jobs, '160 angle steps')
        if still:
            more, still = check(fine, head, [r for r in rows if int(r.split(' ', 1)[0]) in still], receipts, o.jobs, '320 angle steps')
            passed |= more
        if still: sys.exit(f'NOT PROVED: open trees {sorted(still)}')
        if o.sample: print(f'All {len(passed)} trees of the sample passed. This is a trial, not a proof. {time.time()-t0:.0f} s'); return
        if passed != set(receipts): sys.exit('NOT PROVED: some trees are missing')
        print(f'  all {len(passed)} trees passed, so the ordinary cases are impossible on side 6.9267')
    if exceptional_too and ordinary_too: print(f'PROVED: s(41) = 6.92669309446880223158... Every part passed. {time.time()-t0:.0f} s')
    else: print(f'DONE: the {o.only} part passed. The other part was not run. {time.time()-t0:.0f} s')
if __name__ == '__main__':
    if not __debug__: sys.exit('Run Python without -O: the checks are assertions.')
    try: main()
    except (AssertionError, exceptional.Failed, OSError) as e: sys.exit(f'NOT PROVED. {type(e).__name__}: {e}')
