"""Independent count of the 4-hole classes of the 45 marks (first 45 lines of the trees file) under the
symmetries of the board that map the mark set to itself; compares with the exceptional list's size."""
import sys, hashlib
from itertools import combinations, product
lines = open(sys.argv[1]).read().split('\n')
for f in sys.argv[1:]:
    print('input', f.split('/')[-1], hashlib.sha256(open(f, 'rb').read()).hexdigest())
marks = [tuple(int(v) for v in l.split()) for l in lines[:45]]
assert len(set(marks)) == 45
idx = {m: i for i, m in enumerate(marks)}
group = []
for swap, a, b in product((False, True), (1, -1), (1, -1)):
    f = (lambda p, a=a, b=b: (a*p[1], b*p[0])) if swap else (lambda p, a=a, b=b: (a*p[0], b*p[1]))
    img = [f(m) for m in marks]
    if all(q in idx for q in img):
        group.append([idx[q] for q in img])
print('symmetries of the mark set:', len(group))
seen, classes = set(), 0
for four in combinations(range(45), 4):
    key = frozenset(four)
    if key in seen: continue
    classes += 1
    for g in group: seen.add(frozenset(g[i] for i in four))
# Burnside
from math import comb
def fixed(g):
    # count 4-subsets fixed by permutation g: cycles must be unions
    seen_c, cyc = set(), []
    for i in range(45):
        if i in seen_c: continue
        c, j = 0, i
        while j not in seen_c: seen_c.add(j); j = g[j]; c += 1
        cyc.append(c)
    # number of ways to choose cycles summing to 4
    ways = [1] + [0]*4
    for c in cyc:
        for t in range(4, c-1, -1): ways[t] += ways[t-c]
    return ways[4]
print('classes by enumeration', classes, 'by Burnside', sum(fixed(g) for g in group)//len(group), 'of', comb(45, 4))
ex = open(sys.argv[2]).read().split()
print('exceptional list entries', len(ex), 'distinct', len(set(ex)))
