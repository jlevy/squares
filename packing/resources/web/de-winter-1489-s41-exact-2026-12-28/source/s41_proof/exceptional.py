"""Checks the exceptional part of the proof: the 37 cases that the trees leave open, and the exact side.

The programs are those of the archive of GPT 6.3 Astra, in the folder gpt/ (unchanged). This file only starts them, on several
processors at the same time. What they write for the pairs and the further cuts must equal the stored files, byte for
byte, and each of the nine single cases must report PASS. It does the same as the scripts exact.sh, geometry.sh and nine/replay.sh in gpt/S41-Exact-Hard.
"""
import hashlib, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
GPT = HERE/'gpt'
EX = GPT/'S41-Exact-Hard'
WINDOWS = os.name == 'nt'
PIVOT2 = '20 9 31 16 24 22 18 2 38 8 32 10 30 28 12 3 37 15 25 19 21 14 26 27 13 7 33 120 220 119 121 209 231 222 218 210 230 216 224 238 202'
PIVOT3 = '20 9 31 16 24 22 18 2 38 8 32 10 30 28 12 3 37 15 25'
# program: source, options (the same as in the scripts of the archive)
PROGRAMS = {'joint': ('joint.cc', ['-O3']), 'treecheck': ('replay/check.cpp', ['-O3']), 'hull': ('diamond/hull.cpp', ['-O2']),
            'sweep': ('united/sweep.cc', ['-O2']), 'two': ('nine/two/check.cpp', ['-O3']), 'seven': ('nine/seven/check.cpp', ['-O3', '-pthread'])}
FLAGS = ['-std=c++17', '-ffp-contract=off', '-fno-fast-math', '-w']

class Failed(Exception): pass
def need(ok, why):
    if not ok: raise Failed(why)

def run(cmd, cwd, stdin=None, **settings):
    env = {k: v for k, v in os.environ.items() if k not in ('PIVOT', 'PYTHONOPTIMIZE', 'ZONES', 'ITERS', 'BATCH', 'LOOPS', 'HALF')}
    env.update(LC_ALL='C', PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1', **{k: str(v) for k, v in settings.items()})
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       creationflags=0x4000 if WINDOWS else 0)
    need(r.returncode == 0, f'{Path(str(cmd[0])).name} {" ".join(map(str, cmd[1:3]))} stopped with an error:\n' +
         (r.stdout[-600:] + r.stderr[-1200:]).decode('utf8', 'replace'))
    return r.stdout

def python(script, *args): return run([sys.executable, '-B', script, *args], EX)
def same(a, b):
    a, b = (x if isinstance(x, bytes) else Path(x).read_bytes() for x in (a, b))
    need(a == b, 'the output differs from the stored output')

def files():
    """the files in gpt/ are those of the archive (its folder ordinary/ is left out: the trees replace it)"""
    n = 0
    for line in (EX/'MANIFEST.sha256').read_text().splitlines():
        digest, name = line.split(None, 1); name = name.lstrip('*').strip()
        if name.startswith(('ordinary/', './ordinary/')): continue
        need(hashlib.sha256((EX/name).read_bytes()).hexdigest() == digest, 'changed file: ' + name); n += 1
    return f'{n} files unchanged'

def link(trees, exceptional):
    """the cases that the programs in gpt/ exclude are exactly those in exceptional.txt, for the same 45 marks"""
    marks = [tuple(map(int, l.split())) for l in open(trees).read().split('\n')[:45]]
    theirs = [tuple(Fraction(x)*4000000 for x in l.split()) for l in (EX/'m41.txt').read_text().splitlines()]
    need(marks == theirs and len(set(marks)) == 45, 'different marks')
    bits = lambda h: [i for i in range(45) if h >> i & 1]
    move = lambda h, table: sum(1 << table[i] for i in bits(h))
    mirrors = [[marks.index((s*x, t*y)) for x, y in marks] for s, t in product((1, -1), repeat=2)]
    first = lambda h: min(move(h, m) for m in mirrors)
    # two views of one packing: the marks, and the marks turned by 90 degrees. A pair says which marks stay empty in each.
    turned = [(-y, x) for x, y in marks]
    half = [turned.index((-x, -y)) for x, y in turned]
    symmetries = []
    for swap, s, t in product((False, True), (1, -1), (1, -1)):
        f = (lambda p: (s*p[1], t*p[0])) if swap else (lambda p: (s*p[0], t*p[1]))
        a, b = (turned, marks) if swap else (marks, turned)
        symmetries.append((swap, [a.index(f(p)) for p in marks], [b.index(f(p)) for p in turned]))
    pairs, lines = set(), (EX/'plan').read_text().splitlines()
    for line in lines:
        mode, a, b, turn = line.split(); a, b = int(a, 16), int(b, 16)
        need(mode in '01' and turn in ('1', '-1') and len(bits(a)) == len(bits(b)) == 4, 'plan')
        if turn == '-1': b = move(b, half)
        for swap, i, j in symmetries:
            u, v = move(a, i), move(b, j)
            pairs.add((v, u) if swap else (u, v))
    live = {a for a, b in pairs}
    need(pairs == set(product(live, repeat=2)), 'some pairs are missing')
    paired = {first(h) for h in live}
    need(live == {move(h, m) for h in paired for m in mirrors}, 'pairs and mirror images')
    data = (EX/'nine/seven/data.txt').read_text().splitlines()
    need(all(abs(Fraction(v)*4000000-u) < Fraction(1, 1000) for l, p in zip(data[3:48], marks) for v, u in zip(l.split(), p)), 'marks in data.txt')
    single = {first(int(l.split()[1], 16)) for l in data if l.startswith('HARD ')} | {first(0x4005080), first(0x40010440)}
    wanted = {first(int(x, 16)) for x in open(exceptional).read().split()}
    need(len(single) == 9 and len(paired) == 28 and not single & paired and single | paired == wanted and len(wanted) == 37, 'other exceptional cases')
    return f'9 cases on one set of marks and 28 on two sets ({len(lines)} pairs)'

def find_programs(build, compiled):
    if compiled: return {n: HERE/'windows'/f'{n}.exe' for n in PROGRAMS}
    return {n: build(EX/source, n, *FLAGS, *options) for n, (source, options) in PROGRAMS.items()}

def main(trees, listed, jobs, build, compiled):
    t0 = time.time(); exe = find_programs(build, compiled)
    with tempfile.TemporaryDirectory() as folder:
        top = Path(folder); (top/'data').mkdir(); (top/'trees').mkdir()
        plan = (EX/'plan').read_bytes().splitlines(keepends=True)
        size = -(-len(plan)//max(1, jobs)); blocks = [plan[i:i+size] for i in range(0, len(plan), size)]
        def pairs(k):                                              # joint: excludes pairs, or writes what is left of them
            d = top/f'pairs{k}'; d.mkdir(); shutil.copy(EX/'m41.txt', d)
            out = run([exe['joint']], d, b''.join(blocks[k]), ZONES=1); (d/'m41.txt').unlink()
            for f in d.iterdir(): f.rename(top/'data'/f.name)
            return out
        def after_pairs(outputs):
            (top/'trace.log').write_bytes(b''.join(outputs)); same(top/'trace.log', EX/'trace.log'); names = []
            for c in sorted((EX/'certificates').glob('*.sqt'), key=lambda c: c.name.encode()):
                shutil.copy(c, top/'trees'); shutil.copy(top/'data'/(c.stem+'.remain'), top/'trees'); names.append(c.stem)
            out = run([exe['treecheck']], top/'trees', ('\n'.join(names)+'\n').encode())
            (top/'replay.log').write_bytes(out); same(out, EX/'replay.log')
            python('audit.py', '--generated', top)
        def diamond():
            d = top/'diamond'; s = [d/n for n in ('sweep1', 'sweep2', 'sweep3', 'last')]
            for x in s: x.mkdir(parents=True); shutil.copy(EX/'m41.txt', x)
            roots = [EX/'data'/r for r in (EX/'diamond'/'inputs').read_text().split()]; need(len(roots) == 3, 'inputs')
            run([exe['hull'], *roots], s[0], ITERS=1800, BATCH=3, LOOPS=3)
            run([exe['hull'], *(f'../sweep1/left{i}' for i in (1, 2, 3))], s[1], ITERS=1800, PIVOT=PIVOT2, BATCH=6, LOOPS=2)
            run([exe['hull'], *(f'../sweep2/left{i}' for i in (1, 2, 3))], s[2], ITERS=1800, PIVOT=PIVOT2, BATCH=8, LOOPS=3)
            run([sys.executable, '-B', EX/'diamond'/'divide.py', '../sweep3/left2', '16,33'], s[3])
            run([exe['hull'], 'in01', 'in02'], s[3], ITERS=1800, PIVOT=PIVOT3, BATCH=3, LOOPS=1)
            (s[3]/'left1.remain').rename(s[3]/'left5.remain'); (s[3]/'left2.remain').rename(s[3]/'left6.remain')
            for i in (1, 3): shutil.copy(s[2]/f'left{i}.remain', s[3])
            for i in (1, 3, 5, 6): same(s[3]/f'left{i}.remain', EX/'diamond'/'data'/f'left{i}.remain')
            python('diamond/check.py', s[3])
        def added():
            d = top/'added'; d.mkdir(); shutil.copy(EX/'m41.txt', d)
            run([exe['hull'], EX/'data'/'joint8005100_40020440_-1_01111011'], d, ITERS=1800, PIVOT=' '.join(map(str, range(41))), BATCH=3, LOOPS=2)
            same(d/'left1.txt', EX/'added'/'left1.txt'); python('added/check.py')
        def united():
            d = top/'united'; d.mkdir(); shutil.copy(EX/'m41.txt', d)
            run([sys.executable, '-B', EX/'united'/'combine.py', 'all'], d)
            run([exe['sweep'], 'all'], d, HALF=13853387, ITERS=1800, BATCH=3, LOOPS=1)
            same(d/'surv1.remain', EX/'united'/'E.remain')
        def single(name):
            if name == 'seven': return passes(run([exe['seven'], EX/'nine'/'seven'/'data.txt'], top), 8)
            passes(run([exe['two'], EX/'nine'/'two'/f'tree_{name}.bin', name, '6.92669309446881'], top), 1)
        def passes(out, n): need(sum(l.startswith(b'PASS') for l in out.splitlines()) == n, 'not every case passed')
        tasks = [('two of the nine cases', lambda: single('40010440')), ('seven of the nine cases', lambda: single('seven')),
                 ('first of the nine cases', lambda: single('4005080')), ('further cuts, first part', diamond), ('further cuts, second part', added),
                 ('further cuts, third part', united), ('exact polynomial', lambda: (python('reference.py'), python('polynomial.py'))),
                 ('exact angles', lambda: python('reduce_angles.py')), ('exact endpoint', lambda: python('endpoint.py')),
                 ('cover', lambda: python('cover/check.py')), ('rational bounds', lambda: (python('replay/constants.py'), python('grid_bounds.py'))),
                 ('pairs, exact weights', lambda: (python('uuu/paired.py', '.'), python('tally.py'))),
                 ('second exact check', lambda: (python(GPT/'algebra'/'check.py'), python(GPT/'algebra'/'rigidity.py')))]
        print('  ' + files()); print('  ' + link(trees, listed), flush=True)
        with ThreadPoolExecutor(max(1, jobs)) as pool:
            other = {pool.submit(f): name for name, f in tasks[:2]}
            parts = [pool.submit(pairs, k) for k in range(len(blocks))]
            other.update((pool.submit(f), name) for name, f in tasks[2:])
            waiting, total, last = set(parts) | set(other), len(parts)+len(other)+1, None
            try:
                while waiting:
                    done, waiting = wait(waiting, return_when=FIRST_COMPLETED)
                    for f in done:
                        try: f.result()
                        except (Failed, OSError) as e: raise Failed(f'{other.get(f, "pairs")}: {e}')
                    if last is None and all(p.done() for p in parts):
                        last = pool.submit(after_pairs, [p.result() for p in parts]); other[last] = 'pairs, trees and stored output'; waiting.add(last)
                    print(f'\r  {total-len(waiting)-(last is None)} of {total} parts passed, {time.time()-t0:.0f} s   ', end='', flush=True)
            except Failed as e:
                for f in waiting: f.cancel()
                sys.exit(f'\nNOT PROVED. {e}')
        files()
    print(f'\n  the 37 exceptional cases are impossible on every side below L*, and side L* works. {time.time()-t0:.0f} s')
