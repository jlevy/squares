# receipt.py RUN SIDE WORKERS [ORDER_LEDGER] : one pinned run of all classes with a receipt for every class (answers the mends of REVIEW R90).
# RUN is a NEW folder below runs/ (an existing one is refused). It gets its own copies of source, marks and cover check; their sha256 must equal the pins below; the binary is
# compiled there from the copy (compiler status 0, no binary before). One process a class, no splitting. A class is accepted only if: exit status 0, nothing on stderr, exactly one line,
# the line is EMPTY for exactly the class asked for, the whole tree done (prog 1), failed 0, stalled 0, below the node and time limits, and the mirror cut stands exactly where it may.
# A fifth argument N = a test of the runner on the N shortest classes only (its result can only be FAIL, 269 are asked for).
# receipts.jsonl: one line a class (arguments, environment, status, output). RESULT.json: pins, compiler, counts, PASS or FAIL. ORDER_LEDGER only orders the queue (longest first).
import sys, os, re, json, time, hashlib, subprocess, threading, queue, shutil, platform
from itertools import combinations
assert __debug__
W = os.path.dirname(os.path.abspath(__file__)); run = os.path.join(W, 'runs', sys.argv[1]); U = int(sys.argv[2]); workers = int(sys.argv[3])
assert re.fullmatch(r'[A-Za-z0-9_]+', sys.argv[1]) and 1 <= workers <= 28
PIN = {'ck.cc': '34932ee00c9e5a681b3ca3272934bed5ecf59f9028a88519bc96c4910e61e90b', 'coverpoly.py': 'd8ea3223433859ee3c5d0a8e46d5a2807ae4a24ba2febf8ef61c2bf1bc9ed06e',
       'marks.txt': {7000000: 'cd41cf6735dae9f5ade6543fc3f1176c3366026b969d288321ca8ad874fb6fbc', 6950000: '0eb8dbc2006dff4d38d991548c6d9c9d7993b092b8be510d3b42c174bb24fd59'}[U]}
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); now = lambda: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
os.mkdir(run); t0 = now()
for a, b in (('ck_v5.cc', 'ck.cc'), ('coverpoly.py', 'coverpoly.py'), ('marks/p%d.txt' % U, 'marks.txt'), ('receipt.py', 'receipt.py')): shutil.copyfile(W + '/' + a, run + '/' + b)
pins = {f: sha(run + '/' + f) for f in ('ck.cc', 'coverpoly.py', 'marks.txt', 'receipt.py')}
for f, h in PIN.items(): assert h is None or pins[f] == h, ('pin', f, pins[f])
cc = ['g++', '-std=c++20', '-O3', '-march=native', '-mprefer-vector-width=512', '-ffp-contract=off', '-DSIDE=%d' % U, '-DMG0=1500', 'ck.cc', '-o', 'ck']
assert not os.path.exists(run + '/ck'); c = subprocess.run(cc, cwd=run, capture_output=True, text=True, stdin=subprocess.DEVNULL); assert c.returncode == 0 and os.path.isfile(run + '/ck'), c.stderr[-2000:]
os.chmod(run + '/ck', 0o555); pins['ck'] = sha(run + '/ck'); ver = subprocess.run(['g++', '--version'], capture_output=True, text=True).stdout.splitlines()[0]
v = subprocess.run(['python3', '-B', '-I', 'coverpoly.py', 'marks.txt', str(U), '0', '5/12'], cwd=run, capture_output=True, text=True, stdin=subprocess.DEVNULL)
assert v.returncode == 0 and v.stderr == '' and v.stdout.count('PASS') == 1 and 'STUCK' not in v.stdout and 'FAIL' not in v.stdout, v.stdout + v.stderr
print(t0, 'compiled', pins['ck'][:16], '| cover', v.stdout.strip()[:150], flush=True)
M = [tuple(map(int, l.split())) for l in open(run + '/marks.txt')]; at = {p: i for i, p in enumerate(M)}; assert len(M) == len(at) == 45
maps = [[at[(U - x if q & 1 else x, U - y if q & 2 else y)] for x, y in M] for q in range(4)]
image = lambda p, m: tuple(sorted(m[i] for i in p)); reps = sorted({min(image(p, m) for m in maps) for p in combinations(range(45), 2)}); assert len(reps) == 269
cost = {}
if len(sys.argv) > 4: cost = {tuple(map(int, l.split()[1:3])): float(l.split(' sec ')[1].split()[0]) for l in open('%s/runs/%s.led' % (W, sys.argv[4]))}
LIMIT, CAP = 10000000, 14000; ENV = {'PATH': '/usr/bin:/bin', 'LM': '2.9', 'LD': '10'}
form = re.compile(r'EMPTY (\d+) (\d+) \| prog 1\.00000 nodes (\d+) ends (\d+) full (\d+) sides (\d+) lines (\d+) bis (\d+) depth (\d+) failed 0 stalled 0 \| cut (-?\d+) start ([\d.]+) root ([\d.]+) sec ([\d.]+) src (\d+) rss (\d+)\n')
def judge(p, rc, out, err):
    m = form.fullmatch(out)
    if rc != 0 or err or not m: return 'status %s, form %s, stderr %d' % (rc, bool(m), len(err))
    g = [float(x) if '.' in x else int(x) for x in m.groups()]
    if (g[0], g[1]) != p: return 'another class'
    if not (g[2] < LIMIT and g[12] < CAP and g[4] <= g[3]): return 'limits'
    cut = g[9]
    if image(p, maps[1]) == p: return None if 0 <= cut < 45 and cut not in p and 2 * M[cut][0] == U else 'mirror cut'
    return None if cut == -1 else 'cut without a mirror'
Q = queue.Queue(); [Q.put(p) for p in sorted(reps, key=lambda p: -cost.get(p, 1e9))[-int(sys.argv[5]) if len(sys.argv) > 5 else 0:]]; lock = threading.Lock(); ok = {}; bad = {}; log = open(run + '/receipts.jsonl', 'x')
def work():
    while True:
        try: p = Q.get_nowait()
        except queue.Empty: return
        a = ['./ck', 'marks.txt', str(p[0]), str(p[1]), '5', '11', str(LIMIT), '3733', '65', '6000', '0', str(CAP)]; s = now()
        try: r = subprocess.run(a, cwd=run, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); rc, out, err = r.returncode, r.stdout, r.stderr
        except Exception as e: rc, out, err = 'exception', '', repr(e)
        why = judge(p, rc, out, err)
        with lock:
            (ok if why is None else bad)[p] = out if why is None else why
            log.write(json.dumps({'class': p, 'accepted': why is None, 'why': why, 'argv': a, 'env': ENV, 'rc': rc, 'out': out, 'err': err[-500:], 'start': s, 'end': now()}) + '\n'); log.flush(); os.fsync(log.fileno())
th = [threading.Thread(target=work) for _ in range(workers)]; [t.start() for t in th]; [t.join() for t in th]; log.close()
same = all(sha(run + '/' + f) == h for f, h in pins.items()); R = [json.loads(l) for l in open(run + '/receipts.jsonl')]
once = len(R) == 269 and sorted(tuple(r['class']) for r in R) == reps; again = {tuple(r['class']) for r in R if judge(tuple(r['class']), r['rc'], r['out'], r['err']) is None}
left = [p for p in combinations(range(45), 2) if not any(image(p, m) in again for m in maps)]
tot = [sum(int(form.fullmatch(r['out']).group(k)) for r in R if r['accepted']) for k in (3, 4, 14)]; cpu = sum(float(form.fullmatch(r['out']).group(13)) for r in R if r['accepted'])
good = same and once and len(again) == 269 and not left and not bad
json.dump({'result': 'PASS' if good else 'FAIL', 'side': U, 'classes accepted': len(again), 'pairs 990 left': len(left), 'refused': {'%d %d' % p: w for p, w in bad.items()}, 'files unchanged': same, 'one receipt a class': once,
           'nodes': tot[0], 'ends': tot[1], 'sources': tot[2], 'cpu s': round(cpu), 'sha256': pins, 'receipts sha256': sha(run + '/receipts.jsonl'), 'compile': cc, 'compiler': ver, 'cover': v.stdout.strip(), 'machine': platform.machine(), 'start': t0, 'end': now()}, open(run + '/RESULT.json', 'x'), indent=1)
print(now(), 'PASS' if good else 'FAIL', 'accepted', len(again), 'pairs left', len(left), 'refused', len(bad), 'nodes %d ends %d cpu %.0f' % (tot[0], tot[1], cpu), flush=True); sys.exit(0 if good else 1)
