"""Build the Lean files of this directory against a pinned copy of packing-26-unit-squares.

No network and no Lake: the modules of the upstream project that `Sq27` imports are copied from
a checkout and compiled with `lean` in dependency order, then the modules of `Sq27`.

    UPSTREAM=/path/to/packing-26-unit-squares/lean \\
    LEAN_LIBS=/path/a/lib/lean:/path/b/lib/lean:...   (Mathlib and its dependencies, built) \\
    python3 build_offline.py [BUILD_DIR]

The checkout must be at commit 62c2534d67872d16757482f12a92a4a87c42ed75.  Lean 4.36.0 and
Mathlib at revision fc4f59e577feb1a4956671bc04ac18aaaf8cd842 (the one that checkout pins).
It prints one line per module and the axioms of the main theorem; the log is the receipt.
"""
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = Path(os.environ['UPSTREAM'])
BUILD = Path(sys.argv[1] if len(sys.argv) > 1 else HERE/'build').resolve()
ENV = {**os.environ, 'ELAN_TOOLCHAIN': 'leanprover/lean4:v4.36.0',
       'LEAN_PATH': os.environ['LEAN_LIBS'] + ':' + str(BUILD/'lib')}
TARGETS = ['Sq26Lean.Framework.Classes', 'Sq26Lean.Framework.Concentric', 'Sq26Lean.CP.Sound',
           'Sq26Lean.Checker.Main', 'Sq26Lean.Checker.TreeInst', 'Sq26Lean.Checker.TreeFastSound']
PROJECT = HERE.parent
# our modules in dependency order, with the directory that holds each: `S27Endpoint` is in the
# project root, the leaf test of the projection checker (no Mathlib) in `lean_checker/`
OURS = [('Sq27.Marks', HERE), ('Sq27.CP', HERE), ('Sq27.Core', HERE), ('Sq27.Sym', HERE),
        ('Sq27.Cover', HERE), ('Sq27.Run', HERE), ('Sq27.Data', HERE),
        ('S27Endpoint', PROJECT),
        ('SqLeaf27', PROJECT/'lean_checker'), ('SqLeaf27State', PROJECT/'lean_checker'),
        ('SqLeaf27Header', PROJECT/'lean_checker'), ('SqLeaf27Check', PROJECT/'lean_checker'),
        ('Sq27.LeafIv', HERE), ('Sq27.RowBound', HERE), ('Sq27.LeafRow', HERE),
        ('Sq27.LeafGeom', HERE), ('Sq27.LeafNE', HERE), ('Sq27.LeafSound', HERE),
        ('Sq27.LeafState', HERE), ('Sq27.Proj', HERE), ('Sq27.Final', HERE)]


def source(mod):
    return UPSTREAM/(mod.replace('.', '/') + '.lean')


order, seen = [], set()


def visit(mod):
    if mod in seen:
        return
    seen.add(mod)
    if not source(mod).exists():
        return                      # Lean core or Mathlib
    for dep in re.findall(r'^import\s+(\S+)', source(mod).read_text(), flags=re.M):
        visit(dep)
    order.append(mod)


for target in TARGETS:
    visit(target)

(BUILD/'src').mkdir(parents=True, exist_ok=True)
(BUILD/'lib').mkdir(parents=True, exist_ok=True)


def compile_module(mod, root):
    out = BUILD/'lib'/(mod.replace('.', '/') + '.olean')
    out.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    run = subprocess.run(['lean', '-R', str(root), '-o', str(out), '-i', str(out.with_suffix('.ilean')),
                          str(root/(mod.replace('.', '/') + '.lean'))],
                         capture_output=True, text=True, env=ENV)
    print(f'{"ok" if run.returncode == 0 else "FAILED"} {mod} {time.time() - started:.0f}s', flush=True)
    if run.stdout.strip():
        print(run.stdout.strip(), flush=True)
    if run.returncode != 0:
        print(run.stderr[-2000:])
        raise SystemExit(1)


for mod in order:                   # upstream modules, copied unchanged
    dst = BUILD/'src'/(mod.replace('.', '/') + '.lean')
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source(mod), dst)
    compile_module(mod, BUILD/'src')
for mod, root in OURS:
    compile_module(mod, root)
