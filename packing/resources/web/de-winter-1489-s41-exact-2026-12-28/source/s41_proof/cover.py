"""Checks that every unit square inside the board of side 6.9267 has one of the 45 marks within 0.494301 of its centre,
measured along its own sides.

For one angle t the question is whether 45 axis-parallel squares of half side R (around the rotated marks) cover the
rotated board of possible centres. That is decided strip by strip. For an interval t-e .. t+e the half side is divided by
1+e, because turning by at most e multiplies the distance by at most cos e + sin e <= 1+e, and the board of centres is
taken at its largest. Intervals that fail are halved. All tests are strict by TINY, far above the rounding of doubles.
"""
import sys
from math import cos, sin, pi
SIDE, R, TINY = 6.9267, 0.494301, 1e-10

def covered(marks, t, r, b):
    c, s = cos(t), sin(t)
    pts = [(x*c + y*s, -x*s + y*c) for x, y in marks]
    q = [(x*c + y*s, -x*s + y*c) for x, y in ((-b, -b), (b, -b), (b, b), (-b, b))]
    r -= TINY
    left, right = min(p[0] for p in q), max(p[0] for p in q)
    cuts = sorted({left, right} | {p[0] for p in q} | {z for u, v in pts for z in (u-r, u+r) if left < z < right})
    def bounds(x):                               # lowest and highest point of the board of centres at abscissa x
        lo, hi = 9.0, -9.0
        for i in range(4):
            (x1, y1), (x2, y2) = q[i], q[(i+1) % 4]
            if min(x1, x2) - TINY <= x <= max(x1, x2) + TINY:
                ends = (y1, y2) if abs(x2-x1) < 1e-7 else (y1 + (y2-y1)*(x-x1)/(x2-x1),)
                lo, hi = min(lo, *ends), max(hi, *ends)
        return lo, hi
    for x1, x2 in zip(cuts, cuts[1:]):
        if x2 - x1 < 1e-13: continue             # squares are closed and overlap the cut by TINY
        (l1, h1), (l2, h2) = bounds(x1), bounds(x2)
        mid = (x1+x2)/2
        act = sorted(v for u, v in pts if abs(u-mid) <= r)
        gaps, top = [], -9.0
        for v in act:
            if v-r > top: gaps.append((top, v-r))
            top = max(top, v+r)
        gaps.append((top, 9.0))
        for g1, g2 in gaps:                      # does the gap g1..g2 meet the board of centres inside this strip?
            a, z = 0.0, 1.0                      # part of the strip with low < g2 and high > g1
            for f1, f2 in ((g2+TINY-l1, g2+TINY-l2), (h1-g1+TINY, h2-g1+TINY)):
                if f1 <= 0 and f2 <= 0: a, z = 1.0, 0.0
                elif f1 <= 0: a = max(a, f1/(f1-f2))
                elif f2 <= 0: z = min(z, f1/(f1-f2))
            if a < z: return False
    return True

def main(name):
    rows = open(name).read().split('\n')[:45]
    marks = [tuple(int(v)/4e6 for v in r.split()) for r in rows]
    assert len(set(marks)) == 45
    todo, done, smallest = [(i*pi/2/64, (i+1)*pi/2/64) for i in range(64)], 0, 9.0
    while todo:
        a, b = todo.pop()
        t, e = (a+b)/2, (b-a)/2*(1+1e-9) + 1e-13
        w = min(cos(a)+sin(a), cos(b)+sin(b))/2  # smallest half width of the unit square over the interval
        if covered(marks, t, R/(1+e), SIDE/2-w+TINY): done += 1; smallest = min(smallest, b-a)
        elif b-a < 1e-8: print('cover: FAILS near angle', t); return 1
        else: todo += [(a, t), (t, b)]
    print(f'cover: every unit square has a mark within {R} ({done} angle intervals, smallest {smallest:.1e})')
    return 0
if __name__ == '__main__': sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else 'trees.txt'))
