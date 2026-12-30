#!/usr/bin/env python3
"""check.py : the closing check, after everything is built. usage: python3 -I tools/check.py      (from anywhere; tools/run_all.sh calls it at the end)
It compiles no module of the project again. It takes the compiled files and Lake's own records below lean/SqPack/.lake as they are: use it on a tree that you built yourself. It asks:
 1  sources   lean/SqPack (without .lake) holds exactly the files of SOURCES.sha256, with those digests
 2  scan      outside comments and strings no word that could go round the kernel (list FORBIDDEN); `native_decide` once in each of the 269 class modules and nowhere else
 3  classes   each class module is one import, one comment, ONE theorem, one `#print axioms`; its proposition is the one of tools/lists/CLASSES.tsv
 4  built     Lake calls every module up to date with its source, its imports, the toolchain and the options (`lake build --no-build`: it would stop at the first module that is not)
 5  theorem   a new Lean process takes the theorem for the statement `SqPack.IsOptimal 43 7`; its axioms are the 272 names of tools/lists/AXIOMS.txt
 6  without   `isOptimal_43_of_evaluations` has the statement written below, with the calls of the class modules as its two hypotheses, and rests on the three standard axioms alone
 7  types     the audit (N43Join/Audit.lean), run again by a new Lean process, says PASS, and the 269 axioms of the evaluations have the types `decide (proposition of the class) = true`
Last line CHECK PASS (exit 0) or CHECK FAIL (exit 1)."""
import hashlib, os, re, subprocess, sys
if not __debug__: sys.exit('NOT STARTED: Python must run without -O')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = ROOT + '/lean/SqPack'; LAKE = os.environ.get('LAKE', 'lake').split(); N = 269; THEOREM = 'SqPack.T2.N43Join.isOptimal_43'; STATEMENT = 'SqPack.IsOptimal 43 7'
PLAIN = '[4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000]'; FINE = '[4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 36, 44, 54, 70, 1000]'; Q = 'SqPack.T2.Opus.N43.Prog43.'; WITHOUT = 'SqPack.T2.Opus.N43.Conditional43.isOptimal_43_of_evaluations'
os.environ['PATH'] = (os.environ.get('ELAN_HOME') or os.path.expanduser('~/.elan')) + '/bin:' + os.environ['PATH']; os.makedirs(ROOT + '/logs', exist_ok=True); bad = []
FORBIDDEN = 'sorry admit axiom constant opaque unsafe partial extern export implemented_by csimp reduceBool ofReduceBool reduceNat trustCompiler unsafeCast skipKernelTC run_cmd run_elab run_meta run_tac by_elab eval native addDecl addAndCompile modifyEnv setEnv Elab Meta CoreM MetaM TermElabM CommandElabM Environment elab elab_rules macro macro_rules syntax notation infix infixl infixr prefix postfix initialize builtin_initialize init builtin_init simproc declare_simp_like_tactic'.split()
def say(ok, what):
    print(('ok    ' if ok else 'WRONG ') + what, flush=True)
    if not ok: bad.append(what)
def bare(s):
    """the text without comments and strings (block comments of Lean may be nested)"""
    out, i, depth = [], 0, 0
    while i < len(s):
        two = s[i:i + 2]
        if two == '/-': depth += 1; i += 2
        elif depth and two == '-/': depth -= 1; i += 2
        elif depth: i += 1
        elif two == '--': i = s.find('\n', i); i = len(s) if i < 0 else i
        elif s[i] == '"':
            i += 1
            while i < len(s) and s[i] != '"': i += 2 if s[i] == '\\' else 1
            i += 1; out.append(' "" ')
        else: out.append(s[i]); i += 1
    assert depth == 0, 'a comment that does not end'
    return ''.join(out)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def run(*a, t=7200):
    r = subprocess.run([*LAKE, *a], cwd=P, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', timeout=t); return r.returncode, r.stdout

# 1. sources
want = {f: h for h, f in (l.rstrip('\n').split('  ', 1) for l in open(ROOT + '/SOURCES.sha256'))}
have = set()
for d, ds, fs in os.walk(P):
    if d == P: ds[:] = [x for x in ds if x != '.lake']
    have |= {os.path.relpath(os.path.join(d, f), ROOT) for f in fs + [x for x in ds if os.path.islink(os.path.join(d, x))]}     # a linked folder is not entered: it counts as one file too many
say(set(want) == have, f'sources: {len(want)} files listed, {len(have)} there' + (f'; not in both: {sorted(set(want) ^ have)[:5]}' if set(want) != have else '')); wrong = [f for f in want if not os.path.isfile(f'{ROOT}/{f}') or sha(f'{ROOT}/{f}') != want[f]]; say(not wrong, f'sources: every file has its digest {wrong[:3]}')
lean = sorted(f for f in have if f.endswith('.lean')); runs = [f for f in lean if f.startswith('lean/SqPack/N43Run/')]; say(len(runs) == N, f'sources: {len(runs)} class modules, {len(lean) - len(runs)} others')
# 2. scan
hits, nat = [], {}
for f in lean:
    w = re.findall(r'[A-Za-z_][A-Za-z_0-9]*', bare(open(f'{ROOT}/{f}').read())); nat[f] = w.count('native_decide')
    if not f.endswith('N43Join/Audit.lean'): hits += [f'{f}: {x}' for x in sorted(set(w) & set(FORBIDDEN))]
    elif 'sorry' in w: hits.append(f + ': sorry')
say(not hits, f'scan: no forbidden word outside comments and strings (N43Join/Audit.lean is a program that reads the environment, and is only asked for `sorry`) {hits[:4]}')
say(all(nat[f] == (f in runs) for f in lean), 'scan: native_decide once in each class module and nowhere else')
# 3. classes
cls = {}
for l in list(open(ROOT + '/tools/lists/CLASSES.tsv'))[1:]: r = l.rstrip('\n').split('\t'); cls[f'c{r[0]}_{r[1]}'] = r[6]
odd = []
for f in runs:
    c = os.path.basename(f)[:-5]; m = re.fullmatch(r'\s*import SqPack\.T2\.Opus\.N43\.(?:Wide43|Deep43)\s+theorem SqPack\.T2\.Opus\.N43\.Run\.(c\d+_\d+) : (.+?) := by native_decide\s+#print axioms SqPack\.T2\.Opus\.N43\.Run\.(c\d+_\d+)\s*', bare(open(f'{ROOT}/{f}').read()), re.S)
    a, b = c[1:].split('_')
    if not m or m[1] != c or m[3] != c or m[2] != cls.get(c) or m[2] != (f'{Q}Deep.runDeep 6 25 40 2 {FINE} = true' if c == 'c6_25' else f'{Q}runWide {a} {b} 2 {PLAIN} = true'): odd.append(c)
say(not odd and len(cls) == N, f'classes: {len(runs)} modules with one theorem each, the propositions of CLASSES.tsv {odd[:3]}')
# 4. built
rc, out = run('build', '--no-build', 'N43Join.Final', 'N43Join.Audit', 'SqPack.T2.Opus.N43.Conditional43', *(f'N43Run.{c}' for c in sorted(cls)))
open(ROOT + '/logs/check_nobuild.out', 'w').write(out); say(rc == 0, f'built: every module is up to date (status {rc}; logs/check_nobuild.out)')
# 5. theorem
src = ROOT + '/logs/Closing.lean'; open(src, 'w').write(f'import N43Join.Final\nimport SqPack.T2.Opus.N43.Conditional43\nexample : {STATEMENT} := {THEOREM}\nexample (plain : ∀ p ∈ SqPack.T2.Opus.Rack43.reps, p ≠ (6, 25) → {Q}runWide p.1.val p.2.val 2 {PLAIN} = true) (fine : {Q}Deep.runDeep 6 25 40 2 {FINE} = true) : SqPack.IsOptimal 43 7 := {WITHOUT} plain fine\n#check @{THEOREM}\n#print axioms {THEOREM}\n#print SqPack.IsOptimal\n#print SqPack.Packable\n#print SqPack.IsPacking\n#print SqPack.box\n#print axioms {WITHOUT}\n')
rc, rep = run('env', 'lean', src); open(ROOT + '/logs/closing.out', 'w').write(rep); flat = re.sub(r'\s+', ' ', rep)
g = re.findall(rf"'{re.escape(THEOREM)}' depends on axioms: \[([^\]]*)\]", flat); got = sorted(x.strip() for x in g[0].split(',')) if len(g) == 1 else []; exp = [l.strip() for l in open(ROOT + '/tools/lists/AXIOMS.txt') if l.strip()]
say(rc == 0 and 'error' not in rep and f'{THEOREM} : {STATEMENT}' in flat, f'theorem: {THEOREM} : {STATEMENT}')
say(got == sorted(exp) and len(set(exp)) == N + 3 and set(exp) == {'propext', 'Classical.choice', 'Quot.sound'} | {f'SqPack.T2.Opus.N43.Run.{c}._native.native_decide.ax_1_1' for c in cls}, f'theorem: {len(got)} axioms = propext, Classical.choice, Quot.sound and one for each of the {len(cls)} evaluations')
# 6. without evaluations
g = re.findall(rf"'{re.escape(WITHOUT)}' depends on axioms: \[([^\]]*)\]", flat); say(rc == 0 and 'error' not in rep and len(g) == 1 and sorted(x.strip() for x in g[0].split(',')) == ['Classical.choice', 'Quot.sound', 'propext'], f'without evaluations: 269 answers `true` give SqPack.IsOptimal 43 7, on the three standard axioms ({WITHOUT})')
# 7. types
rc, aud = run('env', 'lean', 'N43Join/Audit.lean'); open(ROOT + '/logs/audit.out', 'w').write(aud); leaf = dict(re.findall(r'^LEAF (\S+) : (.*)$', aud, re.M)); types = {f'SqPack.T2.Opus.N43.Run.{c}._native.native_decide.ax_1_1': f'decide ({p}) = true' for c, p in cls.items()}
say(rc == 0 and len(re.findall(rf'AUDIT43 PASS {re.escape(THEOREM)} : {re.escape(STATEMENT)}$', aud, re.M)) == 1 and 'AUDIT43 FAIL' not in aud, 'types: the audit, run again, passed'); say(leaf == types, f'types: the {len(leaf)} axioms of the evaluations have the types of their classes')
print('CHECK FAIL: ' + '; '.join(bad)[:600] if bad else 'CHECK PASS'); sys.exit(1 if bad else 0)
