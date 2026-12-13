"""Compare the archive check.py side enclosures with lane r1223's root receipts. Decides nothing."""
import json, re, sys
from fractions import Fraction as F
from pathlib import Path

def parse_check(path):
    out = {}
    n = None
    for line in Path(path).read_text().splitlines():
        m = re.match(r'\s*PASS (\d+) squares', line)
        if m:
            n = int(m.group(1)); continue
        m = re.match(r'\s*\[([0-9.]+), ([0-9.]+)\]', line)
        if m and n is not None:
            out[n] = (F(m.group(1)), F(m.group(2))); n = None
    return out

arch = parse_check(sys.argv[1])
root = Path(sys.argv[2])
for n in sorted(arch):
    p = root / f'n{n}.json'
    if not p.exists():
        print(n, 'no lane receipt'); continue
    d = json.loads(p.read_text())
    lo, hi = F(d['side_lo']), F(d['side_hi'])
    alo, ahi = arch[n]
    inter = max(lo, alo) <= min(hi, ahi)
    print(n, 'intersect' if inter else 'DISJOINT', 'archive width %.1e' % float(ahi - alo), 'lane width %.1e' % float(hi - lo))
