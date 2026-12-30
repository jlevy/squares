"""Checks the packing of 41 unit squares in tests/packing.txt with 80 decimals: x, y, cosine and sine for each square.
The numbers are rounded to 60 decimals, so touching squares may overlap by about 1e-59. This supports the upper bound.
The exact proof with algebraic numbers is in gpt/"""
import sys
from decimal import Decimal as D, getcontext
from itertools import combinations
from pathlib import Path
getcontext().prec = 80
HALF = D(1)/2

def main():
    rows = [tuple(map(D, l.split())) for l in open(Path(__file__).resolve().parent/'tests'/'packing.txt') if l.strip()]
    assert len(rows) == 41
    unit = max(abs(c*c + s*s - 1) for x, y, c, s in rows)
    side = 2*max(max(abs(x), abs(y)) + (abs(c) + abs(s))/2 for x, y, c, s in rows)
    worst, touching = D(9), 0
    for p, q in combinations(rows, 2):
        best = D(-9)
        for a, b in ((p, q), (q, p)):                              # side directions of a
            dx, dy, c, s = b[0]-a[0], b[1]-a[1], a[2], a[3]
            w = (abs(c*b[2] + s*b[3]) + abs(c*b[3] - s*b[2]))/2     # half width of b along them
            best = max(best, abs(dx*c + dy*s) - HALF - w, abs(-dx*s + dy*c) - HALF - w)
        worst = min(worst, best); touching += abs(best) < D('1e-50')
    ok = unit < D('1e-55') and worst > D('-1e-55')
    print(f'packing: 41 unit squares, side {str(side)[:42]}, {touching} pairs touch, largest overlap {max(D(0), -worst):.1e}: {"fine" if ok else "FAULT"}')
    return 0 if ok else 1
if __name__ == '__main__': sys.exit(main())
