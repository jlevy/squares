"""Exact arithmetic and gap-pair checks for the accompanying geometric proof."""

from fractions import Fraction as F
from itertools import combinations_with_replacement, product


def slacks(d, r):
    """Affine expressions in d that must be positive in the proof interval."""
    h = d-r
    k = (1-d)/2
    return {
        'positive gap radius': h,
        'positive common region': 1-d,
        'diamond disjoint ranges': d-4*h,
        'same-gap diamond overlap': r-h,
        'both distances reach beyond the core': r-d/2,
        'outside of extreme center lines excluded': F(1,2)-h-((1+d)/2-r),
        'one projection alone is insufficient': r-d/2-h,
        'wrong sign below half-width': k-h+F(1,2),
    }


def verify():
    r = F('0.618')
    d0, d1 = F('0.82'), F('0.824')
    assert r*r+r < 1
    assert d1 == 4*r/3
    lower, upper = slacks(d0, r), slacks(d1, r)
    assert all(lower[key] > 0 and upper[key] >= 0 for key in lower)

    gaps = list(product(range(3), repeat=2))
    survivors = []
    for (i,j), (a,b) in combinations_with_replacement(gaps, 2):
        if (i,j) == (a,b):
            continue
        if i != a and abs(j-b) <= 1:
            continue
        if j != b and abs(i-a) <= 1:
            continue
        assert abs(i-a) == abs(j-b) == 2
        survivors.append(((i,j),(a,b)))
    assert survivors == [((0,0),(2,2)), ((0,2),(2,0))]
    print('PASS: eight affine inequalities hold throughout 4.82 <= L < 4.824.')
    print(f'PASS: from 45 unordered gap pairs, the only pairs left for the final overlap argument are {survivors}.')


if __name__ == '__main__':
    verify()
