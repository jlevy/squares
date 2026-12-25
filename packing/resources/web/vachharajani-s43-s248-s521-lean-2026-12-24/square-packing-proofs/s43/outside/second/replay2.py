#!/usr/bin/env python3
"""replay2.py NAME WORKERS [a_b ..] : THE SECOND PROGRAM of n = 43 at side 7 BY ONE COMMAND, all 269 classes, in a new folder runs/NAME.

For each class: a logger (the search engine with a log of its steps; NOT trusted) writes a log, and the separate checker chk43.cc reads the whole log against the 45 marks, in one or more parts. A class counts only if every part of the
checker ends with status 0, writes nothing on stderr and exactly one line REFUTED for exactly this class, the parts name the same number of subtrees and skip together (parts - 1) x that number, and the log had one sha256 before and after.
The logger's own word is recorded and not used. The classes are made here from the marks (the pairs of the 45 marks up to the two reflections). HOW.tsv says with which of four versions of the logger, and with which value of one setting, the log of a
class is made, and what digest that log had in the first pass (2026-12-22): it steers the logger only, so it is not trusted either; equal digests are counted and reported.
Before the start every file is held against SHA256SUMS; the five programs are compiled anew. Needs g++ (C++20), python3, a CPU with AVX-512 for equal digests, about 6 GB of /dev/shm; about 25 core-hours in all.
With classes named after WORKERS: only those, and the last word is PART, never PASS. Last line PASS / PART / FAIL; exit 0 = PASS, 3 = PART with every named class accepted, 1 = FAIL."""
import hashlib, heapq, json, os, re, shutil, subprocess, sys, threading, time
from itertools import combinations
assert __debug__
H = os.path.dirname(os.path.abspath(__file__)); name, workers = sys.argv[1], int(sys.argv[2]); only = [tuple(map(int, c.split('_'))) for c in sys.argv[3:]]; assert re.fullmatch(r'\w+', name) and 1 <= workers <= 192
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); now = lambda: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); t0 = now(); LOGGERS = ['logger1', 'logger2', 'logger3', 'logger4']
want = {f: h for h, f in (l.split() for l in open(H + '/SHA256SUMS'))}; assert set(want) == {x + '.cc' for x in LOGGERS + ['chk43']} | {'marks.txt', 'HOW.tsv', 'replay2.py'}, 'SHA256SUMS names other files'
wrong = [f for f, h in want.items() if sha(f'{H}/{f}') != h]
if wrong: sys.exit(f'NOT STARTED: not the listed bytes: {wrong}')
run = f'{H}/runs/{name}'; os.makedirs(H + '/runs', exist_ok=True); os.mkdir(run)
for f in want: shutil.copyfile(f'{H}/{f}', f'{run}/{f}')
base = '-std=c++20 -O3 -march=native -mprefer-vector-width=512 -ffp-contract=off'.split(); FL = {**{x: base + ['-DSIDE=7000000', '-DMG0=1500'] for x in LOGGERS}, 'chk43': base + ['-fopenmp-simd']}
cc = {b: subprocess.Popen(['g++', *fl, b + '.cc', '-o', b], cwd=run, stderr=subprocess.PIPE, text=True) for b, fl in FL.items()}
for b, p in cc.items(): e = p.communicate()[1]; assert p.returncode == 0, e[-2000:]; os.chmod(f'{run}/{b}', 0o555)
pins = {f: sha(f'{run}/{f}') for f in [*want, *FL]}; assert all(pins[f] == h for f, h in want.items()); print(t0, 'SHA256SUMS', sha(H + '/SHA256SUMS'), flush=True)
marks = [tuple(map(int, l.split())) for l in open(run + '/marks.txt')]; U = 7000000; at = {p: i for i, p in enumerate(marks)}; assert len(marks) == len(at) == 45
maps = [[at[(U - x if q & 1 else x, U - y if q & 2 else y)] for x, y in marks] for q in range(4)]; image = lambda p, m: tuple(sorted(m[i] for i in p)); pairs = list(combinations(range(45), 2))
reps = sorted({min(image(p, m) for m in maps) for p in pairs}); assert len(pairs) == 990 and len(reps) == 269
how = {(int(r[0]), int(r[1])): (r[2][:-3], r[3], int(r[4]), r[5], float(r[7]), float(r[8])) for r in (l.rstrip('\n').split('\t') for l in list(open(run + '/HOW.tsv'))[1:])}; assert sorted(how) == reps and all(h[0] in LOGGERS and 1 <= h[2] <= 16 for h in how.values())
todo = only or reps; assert set(todo) <= set(reps) and len(set(todo)) == len(todo)
shm = f'/dev/shm/t2o43_{name}' if shutil.disk_usage('/dev/shm').free > 8e9 else run + '/logs'; os.mkdir(shm); path = lambda c: '%s/%d_%d.log' % (shm, *c)
form = re.compile(r'(?:PART (\d+)/(\d+)/(\d+) subtrees (\d+) skipped (\d+) )?REFUTED (\d+) (\d+) \| closures (\d+) splits (\d+) pairs (\d+) strips (\d+) depth (\d+) \| polygons tested (\d+) cut (\d+) planes (\d+) \| words (\d+) sec ([\d.]+)\n')
DEP = 4; ENV = {'PATH': '/usr/bin:/bin', 'LM': '2.9', 'LD': '10'}; cv = threading.Condition(); heap = []; live = 0; state = {}; ok = {}; bad = {}; log = open(run + '/receipts.jsonl', 'x')
def push(pr, task):
    global live
    heapq.heappush(heap, (-pr, task)); live += 1; cv.notify()
def call(a, env, limit):
    try: r = subprocess.run(a, cwd=run, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=limit); return r.returncode, r.stdout, r.stderr
    except Exception as e: return 'exception', '', repr(e)[:300]
def finish(c, why, rec):
    rec.update({'class': c, 'accepted': why is None, 'why': why, 'end': now()}); (ok if why is None else bad)[c] = rec; log.write(json.dumps(rec) + '\n'); log.flush()
    if os.path.exists(path(c)): os.remove(path(c))  # a log is made again from the pinned logger; its digest stands in the receipt
def make(c):
    lg, kappa, m, dig, s1, s2 = how[c]; f = path(c); s = now()
    rc, out, err = call(['./' + lg, 'marks.txt', str(c[0]), str(c[1]), '5', '11', '10000000', '3733', kappa, '6000', '0', '14000'], dict(ENV, LOG=f), 20 * s1 + 900)
    rec = {'start': s, 'logged': now(), 'logger': lg, 'kappa': kappa, 'logger rc': rc, 'logger says': out, 'logger err': err[-300:]}; good = rc == 0 and os.path.exists(f)
    if good: os.chmod(f, 0o444); rec['log sha256'] = sha(f); rec['log bytes'] = os.path.getsize(f); rec['log as in the first pass'] = rec['log sha256'] == dig
    with cv:
        if not good: finish(c, 'no log', rec)
        else:
            state[c] = (rec, {})
            for j in range(m): push(s2 / m + 1e4, (1, c, j))  # a log that stands is read before new ones are made
def read(c, i):
    m, s2 = how[c][2], how[c][5]; f = path(c); rc, out, err = call(['./chk43', 'marks.txt', f] + ([str(i), str(m), str(DEP)] if m > 1 else []), ENV, 20 * s2 + 900); g = form.fullmatch(out); why = None
    if rc != 0 or err or not g: why = f'part {i}: status {rc}, form {bool(g)}: {(out + err)[-200:]}'
    elif (int(g[6]), int(g[7])) != c: why = 'another class'
    elif (g[1] is not None) != (m > 1) or m > 1 and (int(g[1]), int(g[2]), int(g[3])) != (i, m, DEP): why = 'another part'
    with cv:
        rec, parts = state[c]; parts[i] = (why, out)
        if len(parts) < m: return
        rec['parts'] = [parts[j][1] for j in range(m)]; w = [parts[j][0] for j in range(m) if parts[j][0]]
        if not w and m > 1: G = [form.fullmatch(x) for x in rec['parts']]; w = ['subtrees'] if len({x[4] for x in G}) != 1 or sum(int(x[5]) for x in G) != (m - 1) * int(G[0][4]) else []
        if not w and sha(f) != rec['log sha256']: w = ['the log changed']
        finish(c, w[0] if w else None, rec)
def work():
    global live
    while True:
        with cv:
            while not heap and live: cv.wait()
            if not heap: return
            _, t = heapq.heappop(heap)
        try: make(t[1]) if t[0] == 0 else read(t[1], t[2])
        except Exception as e:
            with cv: bad.setdefault(t[1], {'why': 'driver: ' + repr(e)[:300]})
        with cv: live -= 1; cv.notify_all()
with cv:
    for c in todo: push(how[c][4] + how[c][5] / how[c][2], (0, c, 0))
def note():
    with cv: json.dump({'time': now(), 'accepted': len(ok), 'of': len(todo), 'refused': {'%d_%d' % c: r['why'] for c, r in bad.items()}, 'logs as in the first pass': sum(r['log as in the first pass'] for r in ok.values()), 'share of the work': round(sum(how[c][4] + how[c][5] for c in ok) / sum(how[c][4] + how[c][5] for c in todo), 3)}, open(run + '/progress.json', 'w'))
th = [threading.Thread(target=work) for _ in range(workers)]; [t.start() for t in th]
while any(t.is_alive() for t in th): th[0].join(5) if th[0].is_alive() else time.sleep(1); note()
log.close(); same = all(sha(f'{run}/{f}') == h for f, h in pins.items()); R = [json.loads(l) for l in open(run + '/receipts.jsonl')]; acc = {tuple(r['class']) for r in R if r['accepted']}; once = sorted(tuple(r['class']) for r in R) == sorted(todo)
left = [p for p in pairs if not any(image(p, m) in acc for m in maps)]; fine = same and once and not bad and acc == set(todo); word = ('PART' if only else 'PASS' if len(acc) == 269 and not left else 'FAIL') if fine else 'FAIL'
G = [form.fullmatch(x) for r in R if r['accepted'] for x in r['parts']]; eq = sum(bool(r.get('log as in the first pass')) for r in R if r['accepted'])
json.dump({'result': word, 'classes accepted by the checker': len(acc), 'of': len(todo), 'pairs of 990 left': len(left), 'refused': {'%d_%d' % c: r['why'] for c, r in bad.items()}, 'files unchanged': same, 'one receipt a class': once, 'logs with the digest of the first pass': eq,
           'pair steps read': sum(int(g[10]) for g in G), 'polygons tested': sum(int(g[13]) for g in G), 'checker s': round(sum(float(g[17]) for g in G)), 'log bytes': sum(r.get('log bytes', 0) for r in R), 'sha256': pins, 'SHA256SUMS': sha(H + '/SHA256SUMS'),
           'receipts sha256': sha(run + '/receipts.jsonl'), 'flags': FL, 'start': t0, 'end': now()}, open(run + '/RESULT.json', 'x'), indent=1)
if not os.listdir(shm): os.rmdir(shm)
print(now(), word, 'accepted', len(acc), 'of', len(todo), '| pairs left', len(left), 'of 990 | refused', len(bad), '| logs with the digest of the first pass', eq, flush=True); sys.exit({'PASS': 0, 'PART': 3, 'FAIL': 1}[word])
