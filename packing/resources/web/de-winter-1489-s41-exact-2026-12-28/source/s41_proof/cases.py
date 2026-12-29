"""Counts which cases the trees cover. Written separately from the checker, which prints its own count for comparison.

A packing of 41 squares leaves exactly 4 of the 45 marks empty. The set of marks is symmetric in both axes, so the
148,995 possible sets of 4 empty marks fall into 37,526 classes. A line of the tree file is

    number  marks-that-may-be-empty (hexadecimal)  tree  ;

A node of the tree is  i:5:0  (first the cases where mark i is occupied, then those where it is empty),
i:d:t (the square of mark i lies on one side of a line, then on the other side),  .  (contradiction)  or
s  (not treated here).
"""
import sys
from itertools import combinations
from pathlib import Path

def read(name):
    lines = open(name).read().split('\n')
    marks = [tuple(int(v) for v in l.split()) for l in lines[:45]]
    return marks, [l.split() for l in lines[45:] if l]

def classes(marks):
    where = {m: i for i, m in enumerate(marks)}
    turn = [[where[(a*x, b*y)] for x, y in marks] for a in (1, -1) for b in (1, -1)]
    return {sum(1 << i for i in four): min(sum(1 << t[i] for i in four) for t in turn)
            for four in combinations(range(45), 4)}

def tree(tokens):
    """returns the receipt that the checker must print and the sets of empty marks that this tree excludes"""
    number, mask = int(tokens[0]), int(tokens[1], 16)
    free = [i for i in range(45) if mask >> i & 1]
    everything = [sum(1 << i for i in four) for four in combinations(free, 4)]
    at, nodes, leaves, skipped, skips = 2, 0, 0, set(), 0
    todo = [everything]
    while todo:
        cases = todo.pop()
        assert cases, 'empty branch'
        word = tokens[at]; at += 1; nodes += 1
        if word == '.': leaves += 1
        elif word == 's': skipped.update(cases); skips += 1
        else:
            i, d, t = map(int, word.split(':'))
            if d == 5:
                todo.append([c for c in cases if c >> i & 1]); todo.append([c for c in cases if not c >> i & 1])
            else:
                assert 0 <= d <= 3 and all(not c >> i & 1 for c in cases), 'the square must be present in all cases'
                todo += [cases, cases]
    assert at == len(tokens)-1 and tokens[at] == ';', 'end of the tree'
    names = ','.join(f'{c:x}' for c in sorted(skipped)) or '-'
    return number, f'{number} {mask:x} {nodes} {leaves} {skips} {names}', set(everything) - skipped, leaves

def main(name, exceptional):
    marks, rows = read(name)
    kind = classes(marks)
    seen, numbers, total, receipts = set(), set(), 0, {}
    for r in rows:
        number, receipt, cases, leaves = tree(r)
        assert number not in numbers; numbers.add(number)
        receipts[number] = receipt; total += leaves
        seen |= {kind[c] for c in cases}
    left = set(kind.values()) - seen
    listed = {int(l, 16) for l in open(exceptional).read().split()}
    assert left == listed, f'{len(left)} classes left, {len(listed)} listed'
    print(f'cases: {len(rows)} trees with {total} end cases treat {len(seen)} of {len(set(kind.values()))} classes; '
          f'the other {len(left)} are those in {Path(exceptional).name}')
    return receipts
if __name__ == '__main__': main(*(sys.argv[1:3] if len(sys.argv) > 2 else ('trees.txt', 'exceptional.txt')))
