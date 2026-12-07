"""Regenerate projection trees with a no-FMA engine and replay them with the patched checker."""
import contextlib, hashlib, io, os, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True
PROJECT, ENGINE_DIR, WRAP = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
KEYS = sys.argv[4:]
os.environ['PATH'] = WRAP + os.pathsep + os.environ['PATH']
sys.path.insert(0, PROJECT)
from s27_feasibility import BOARD, CORE, load_module, marks
from s27_neighbor_replay import make_engine
from s27_branches import replay_plain
lib = load_module('sqlib', ENGINE_DIR/'sqlib.py')
source = (ENGINE_DIR/'engine.cpp').read_bytes()
rows = {l.split()[0]: l.split() for l in (Path(PROJECT)/'recipes_portable'/'s27_pass9_projections.recipes').read_text().splitlines()
        if l and not l.startswith('#')}
for key in KEYS:
    _, bins, extra, digest = rows[key]
    vac = tuple(map(int, key.split(',')))
    occ = sorted(set(range(32)) - set(vac))
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        engine = make_engine(source, d, vac, int(extra))
        grid = lib.angle_grid(int(bins))
        r = lib.run_engine(BOARD, CORE/2, marks(), occ, occ, engine=str(engine), grid=grid, K=int(bins),
                           maxnodes=300, mindepth=.00002, maxsweeps=1000, workdir=d, cert=str(d/'tree'))
        if r['result'] != 'EXCLUDED':
            print(key, 'NOT EXCLUDED', r['result']); continue
        lib.write_bundle(str(d/'certificate'), BOARD, CORE/2, marks(), occ, occ, grid, str(d/'tree'))
        got = hashlib.sha256((d/'certificate').read_bytes()).hexdigest()
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                replay_plain(ENGINE_DIR/'check', d/'certificate', True, vac)
            verdict = 'patched checker + corner test: ACCEPT'
        except BaseException as e:  # noqa
            verdict = f'REFUSED: {type(e).__name__} {str(e)[:200]}'
    last = out.getvalue().strip().splitlines()[-1][:120] if out.getvalue().strip() else ''
    print(f'{key}: digest {"EQUAL" if got == digest else "differs"} to recorded; {verdict}; {last}; {time.time()-t0:.0f} s', flush=True)
