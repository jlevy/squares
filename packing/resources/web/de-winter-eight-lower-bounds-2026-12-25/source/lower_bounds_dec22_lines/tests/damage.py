"""Damaged certificates must be refused. Usage: python3 -B tests/damage.py"""
import subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp)/'check'
    subprocess.run(['g++', '-O3', '-std=c++17', '-pthread', '-Wno-psabi', str(ROOT/'src/check.cpp'), '-o', str(exe)], check=True)
    head, ys, ks, *w = (ROOT/'witnesses/53.txt').read_text().splitlines()
    h = head.split()
    T = int(h[3])
    row = max(range(len(w)), key=lambda i: sum(map(int, w[i].split())))
    lighter = [' '.join(str(int(x)*97//100) for x in r.split()) if i == row else r for i, r in enumerate(w)]
    cases = {
        'heaviest line made 3% lighter': (h, lighter),
        'threshold raised by 0.1%': (h[:3] + [str(T*1001//1000)] + h[4:], w),
        'one square fewer': (['52'] + h[1:], w),
        'threshold lowered below the weight': (h[:3] + [str(T-1)] + h[4:], w),
    }
    for name, (a, b) in cases.items():
        f = Path(tmp)/'w.txt'
        f.write_text('\n'.join([' '.join(a), ys, ks, *b]) + '\n')
        p = subprocess.run([str(exe), str(f)], capture_output=True, text=True)
        assert p.returncode and 'PASS' not in p.stdout, name
        print('refused:', name)
print('ALL REFUSED')
