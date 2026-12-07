"""Do the recorded certificate digests survive an engine built without fused multiply-add?

Regenerates a random sample of exclusion certificates with `engine_nofma` (c++ -ffp-contract=off)
and compares each SHA-256 with the digest in its recipe row.  The recorded digests were made with
the default Apple clang build, which fuses multiply-adds on arm64; an x86-64 build does not.
"""
import hashlib
import random
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
PROJECT = sys.argv[1]
ENGINE_DIR = Path(sys.argv[2])
ENGINE = sys.argv[3]
COUNT = int(sys.argv[4])
OUT = sys.argv[5]
CHECKER = sys.argv[6] if len(sys.argv) > 6 else None
sys.path.insert(0, PROJECT)
from s27_feasibility import BOARD, CORE, load_module, marks  # noqa: E402

lib = load_module('sqlib', ENGINE_DIR/'sqlib.py')
names = ['s27_pass2.recipes'] + [f's27_pass{n}_exclusions.recipes' for n in (4, 5, 6, 7, 8, 9)]
rows = []
for name in names:
    for line in (Path(PROJECT)/'recipes_portable'/name).read_text().splitlines():
        if line and not line.startswith('#'):
            bins, nodes, digest, *core = line.split()
            rows.append((name, int(bins), int(nodes), digest, [int(x) for x in core]))
random.Random(101).shuffle(rows)
points = marks()
import json, subprocess
same = differ = 0
record = []
accepted = refused = 0
started = time.time()
for name, bins, nodes, digest, core in rows[:COUNT]:
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        grid = lib.angle_grid(bins)
        result = lib.run_engine(BOARD, CORE/2, points, core, core, K=bins, grid=grid, maxnodes=nodes,
                                workdir=str(d), cert=str(d/'tree'), engine=ENGINE)['result']
        if result != 'EXCLUDED':
            print('NOT EXCLUDED', name, core, result)
            differ += 1
            continue
        lib.write_bundle(str(d/'certificate'), BOARD, CORE/2, points, core, core, grid, str(d/'tree'))
        got = hashlib.sha256((d/'certificate').read_bytes()).hexdigest()
        if CHECKER:
            key = ','.join(str(i) for i in range(32) if i not in core)
            (d/'config').write_text(f'L {BOARD}\nRHO {CORE/2}\nN {len(core)}\nMARKS 32\n' +
                                    ''.join(f'{x} {y}\n' for x, y in points))
            run = subprocess.run([CHECKER, 'config', 'certificate', key], cwd=d, capture_output=True, text=True)
            if run.stdout.startswith(f'ACCEPT certificate U={key} '):
                accepted += 1
            else:
                refused += 1
                print('E1CHECK REFUSED', core, run.stdout[:200], run.stderr[:200])
        record.append([','.join(map(str, core)), got, digest])
    if got == digest:
        same += 1
    else:
        differ += 1
        print('DIGEST DIFFERS', name, ','.join(map(str, core)), got[:12], digest[:12], flush=True)
Path(OUT).write_text(json.dumps(record))
print(f'e1check accepted {accepted}, refused {refused}')
print(f'{same} equal, {differ} different, of {same + differ} regenerated in {time.time() - started:.0f} s')
