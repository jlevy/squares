#!/usr/bin/env python3
"""check_logs.py LOGS WORKERS [a_b ..] : checks stored logs of the second program. Nothing is searched here.

LOGS is a folder with one file for each case, a_b.log or a_b.log.xz, where a < b are the numbers of the two free marks. (second/replay2.py makes such logs, has them checked and deletes them; README.md shows how to make one and keep it. Who made a log does not matter here.)
The checker second/chk43.cc is compiled anew, and ONE call of it reads each log whole, against the 45 marks of second/marks.txt. A case is accepted only if the call ends with status 0, writes nothing on stderr and prints exactly one
line, REFUTED, for exactly this case. The 269 cases are made here from the marks (the pairs of the 45 marks up to the two reflections); at the end the accepted cases are held against all 990 pairs.
A wrong or incomplete log can only make its call fail. How many logs have the digest of our own run (second/HOW.tsv) is reported and is no condition.
Needs g++ (C++20), python3, a CPU of the x86-64 family, and room in $TMPDIR for one unpacked log for each worker (ours have at most 256 MB each; a log of more than 1 GB is refused, so 1 GB for each worker is always enough). About 13 hours of processor time for all 269 cases; the longest one takes 35 minutes.
With cases named after WORKERS: only those, and the last line says PART, never PASS. Last line PASS / PART / FAIL; exit 0 = PASS, 3 = PART with every named case accepted, 1 = FAIL."""
import hashlib, lzma, os, re, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
if not __debug__: sys.exit('NOT STARTED: Python must run without -O')
H = os.path.dirname(os.path.abspath(__file__)) + '/second/'; LOGS, workers = os.path.abspath(sys.argv[1]), int(sys.argv[2]); only = [tuple(map(int, c.split('_'))) for c in sys.argv[3:]]; assert 1 <= workers <= 512
want = {f: h for h, f in (l.split() for l in open(H + 'SHA256SUMS'))}; wrong = [f for f in ('chk43.cc', 'marks.txt', 'HOW.tsv') if hashlib.sha256(open(H + f, 'rb').read()).hexdigest() != want[f]]
if wrong: sys.exit(f'NOT STARTED: not the listed bytes: {wrong}')
marks = [tuple(map(int, l.split())) for l in open(H + 'marks.txt')]; U = 7000000; at = {p: i for i, p in enumerate(marks)}; assert len(marks) == len(at) == 45
maps = [[at[(U - x if q & 1 else x, U - y if q & 2 else y)] for x, y in marks] for q in range(4)]; image = lambda p, m: tuple(sorted(m[i] for i in p)); pairs = list(combinations(range(45), 2))
reps = sorted({min(image(p, m) for m in maps) for p in pairs}); assert len(pairs) == 990 and len(reps) == 269
ours = {(int(r[0]), int(r[1])): r[5] for r in (l.split('\t') for l in list(open(H + 'HOW.tsv'))[1:])}; todo = only or reps; assert set(todo) <= set(reps) and len(set(todo)) == len(todo), 'not one of the 269 cases, or named twice'
form = re.compile(r'REFUTED (\d+) (\d+) \| closures \d+ splits \d+ pairs \d+ strips \d+ depth \d+ \| polygons tested \d+ cut \d+ planes \d+ \| words \d+ sec [\d.]+\n')
def source(c):
    return next((f for f in (f'{LOGS}/{c[0]}_{c[1]}.log', f'{LOGS}/{c[0]}_{c[1]}.log.xz') if os.path.isfile(f)), None)
def check(c, tmp):
    """(None or the reason of the refusal, the checker's line, the digest of the log)"""
    f = source(c); g = f'{tmp}/{c[0]}_{c[1]}.log'; h = hashlib.sha256()
    if f is None: return 'no log', '', ''
    try:
        with (lzma.open if f.endswith('.xz') else open)(f, 'rb') as s, open(g, 'wb') as d:
            for b in iter(lambda: s.read(1 << 20), b''):
                if d.tell() > 1 << 30: return 'more than 1 GB (our largest log has 256 MB)', '', ''
                d.write(b); h.update(b)
        size = os.path.getsize(g); head = struct.unpack('<4i', open(g, 'rb').read(16)) if size >= 16 else None     # a mark, the two free marks, the number of words that follow
        if not head or 16 + 4 * head[3] != size: return 'its length is not the one that its head names', '', h.hexdigest()
        r = subprocess.run([tmp + '/chk43', H + 'marks.txt', g], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=4 * 3600); m = form.fullmatch(r.stdout)
        why = f'status {r.returncode}: {(r.stdout + r.stderr).strip()[:200]}' if r.returncode != 0 or r.stderr or not m else 'the log of another case' if (int(m[1]), int(m[2])) != c else None
        return why, r.stdout.strip(), h.hexdigest()
    except Exception as e: return 'exception: ' + repr(e)[:200], '', ''
    finally:
        if os.path.exists(g): os.remove(g)
ok, equal = set(), 0
with tempfile.TemporaryDirectory(prefix='check_logs_') as tmp:
    subprocess.run('g++ -std=c++20 -O3 -march=native -mprefer-vector-width=512 -ffp-contract=off -fopenmp-simd'.split() + [H + 'chk43.cc', '-o', tmp + '/chk43'], check=True)
    with ThreadPoolExecutor(workers) as pool:
        big = sorted(todo, key=lambda c: -os.path.getsize(source(c)) if source(c) else 0); runs = [(c, pool.submit(check, c, tmp)) for c in big]     # the long ones first
        for c, r in runs:
            why, line, dig = r.result()
            if why is None: ok.add(c); equal += dig == ours[c]
            print(f'{c[0]}_{c[1]}', 'accepted' if why is None else 'REFUSED: ' + why, '|', line if why is None else '', '| log', dig, flush=True)
left = [p for p in pairs if not any(image(p, m) in ok for m in maps)]; word = ('PART' if only else 'PASS' if len(ok) == 269 and not left else 'FAIL') if ok == set(todo) else 'FAIL'
print(word, '| accepted', len(ok), 'of', len(todo), '| pairs of marks left', len(left), 'of 990 | logs with the digest of our run', equal); sys.exit({'PASS': 0, 'PART': 3, 'FAIL': 1}[word])
