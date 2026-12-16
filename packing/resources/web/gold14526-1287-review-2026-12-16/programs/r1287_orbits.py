"""Symmetry classes of omitted mark subsets, exactly.

Clean-room program of review lane r1287, written from the statement alone before any
file of the reviewed attachment was fetched. Standard library only.

Given a mark set in a square board, it finds which of the eight symmetries of the board
map the set to itself (exact comparison of rationals), turns each into a permutation of
the marks, and counts the orbits of k-subsets twice: by canonical form over all
C(n, k) subsets, and by Burnside's lemma from the cycle types. With a list of class
representatives it also decides whether the list is a transversal: every k-subset lies in
the orbit of exactly one listed representative.

``structures()`` needs no mark set: it enumerates every way 21 points can be closed under
the full symmetry group of the square (the centre, orbits of 4 on the midlines, orbits
of 4 on the diagonals, generic orbits of 8) and gives the class counts of 2-subsets and
3-subsets for each, under the full group and under its subgroups. It says which
structures are consistent with a stated pair of counts.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F
from itertools import combinations

Point = tuple[F, F]
Perm = tuple[int, ...]

# The eight symmetries of a square centred at the origin, as 2x2 integer matrices.
D4 = {
    "e": (1, 0, 0, 1),
    "r90": (0, -1, 1, 0),
    "r180": (-1, 0, 0, -1),
    "r270": (0, 1, -1, 0),
    "mx": (1, 0, 0, -1),
    "my": (-1, 0, 0, 1),
    "md": (0, 1, 1, 0),
    "ma": (0, -1, -1, 0),
}
SUBGROUPS = {
    "D4": list(D4),
    "C4": ["e", "r90", "r180", "r270"],
    "V_axes": ["e", "r180", "mx", "my"],
    "V_diagonals": ["e", "r180", "md", "ma"],
    "C2": ["e", "r180"],
    "trivial": ["e"],
}


def apply(mat: tuple[int, int, int, int], p: Point) -> Point:
    a, b, c, d = mat
    return (a * p[0] + b * p[1], c * p[0] + d * p[1])


def permutation(marks: list[Point], name: str) -> Perm | None:
    """The permutation a symmetry induces on centred marks, or None if it moves the set."""
    index = {m: i for i, m in enumerate(marks)}
    if len(index) != len(marks):
        raise ValueError("duplicate mark")
    image = []
    for m in marks:
        j = index.get(apply(D4[name], m))
        if j is None:
            return None
        image.append(j)
    return tuple(image) if sorted(image) == list(range(len(marks))) else None


def cycle_lengths(perm: Perm) -> list[int]:
    seen = [False] * len(perm)
    out = []
    for i in range(len(perm)):
        if not seen[i]:
            n = 0
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                n += 1
            out.append(n)
    return out


def fixed_subsets(perm: Perm, k: int) -> int:
    """Number of k-subsets a permutation fixes: unions of whole cycles of total size k."""
    poly = [1] + [0] * k
    for length in cycle_lengths(perm):
        for d in range(k, length - 1, -1):
            poly[d] += poly[d - length]
    return poly[k]


def burnside(perms: list[Perm], k: int) -> F:
    return F(sum(fixed_subsets(p, k) for p in perms), len(perms))


def mask_of(subset: tuple[int, ...]) -> int:
    return sum(1 << i for i in subset)


def canonical(mask: int, perms: list[Perm], n: int) -> int:
    best = None
    for p in perms:
        image = 0
        for i in range(n):
            if mask >> i & 1:
                image |= 1 << p[i]
        if best is None or image < best:
            best = image
    assert best is not None
    return best


def orbit_classes(n: int, k: int, perms: list[Perm]) -> dict[int, int]:
    """Canonical mask -> orbit size, over all k-subsets of n marks."""
    classes: dict[int, int] = {}
    for subset in combinations(range(n), k):
        c = canonical(mask_of(subset), perms, n)
        classes[c] = classes.get(c, 0) + 1
    return classes


def transversal_report(n: int, k: int, perms: list[Perm], omitted_masks: list[int]) -> dict[str, object]:
    classes = orbit_classes(n, k, perms)
    hits: dict[int, list[int]] = {c: [] for c in classes}
    bad = []
    for m in omitted_masks:
        if m.bit_count() != k or m >> n:
            bad.append(m)
            continue
        hits[canonical(m, perms, n)].append(m)
    missing = [c for c, got in hits.items() if not got]
    doubled = [c for c, got in hits.items() if len(got) > 1]
    return {
        "subsets": sum(classes.values()),
        "classes": len(classes),
        "listed": len(omitted_masks),
        "malformed": [hex(m) for m in bad],
        "orbits_with_no_listed_class": [hex(c) for c in missing],
        "orbits_with_two_listed_classes": [hex(c) for c in doubled],
        "is_transversal": not bad and not missing and not doubled,
    }


def synthetic(p_axis: int, q_diag: int, r_generic: int) -> list[Point]:
    pts: list[Point] = [(F(0), F(0))]
    for i in range(p_axis):
        a = F(1 + i, 10)
        pts += [(a, F(0)), (-a, F(0)), (F(0), a), (F(0), -a)]
    for i in range(q_diag):
        d = F(1 + i, 7)
        pts += [(d, d), (-d, d), (d, -d), (-d, -d)]
    for i in range(r_generic):
        x, y = F(3 + i, 11), F(1 + i, 13)
        pts += [(sx * x, sy * y) for sx in (1, -1) for sy in (1, -1)]
        pts += [(sx * y, sy * x) for sx in (1, -1) for sy in (1, -1)]
    return pts


def structures(total: int = 21) -> list[dict[str, object]]:
    rows = []
    for r in range(total // 8 + 1):
        rest = total - 1 - 8 * r
        if rest < 0 or rest % 4:
            continue
        for p in range(rest // 4 + 1):
            q = rest // 4 - p
            marks = synthetic(p, q, r)
            row: dict[str, object] = {"midline_orbits": p, "diagonal_orbits": q, "generic_orbits": r}
            for gname, members in SUBGROUPS.items():
                perms = [permutation(marks, g) for g in members]
                assert all(x is not None for x in perms)
                ps = [x for x in perms if x is not None]
                for k in (2, 3):
                    count = len(orbit_classes(total, k, ps))
                    assert burnside(ps, k) == count
                    row[f"{gname}_k{k}"] = count
            rows.append(row)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("structures")
    m = sub.add_parser("marks")
    m.add_argument("marks", help="JSON list of [x, y]")
    m.add_argument("--side", required=True, help="board side; marks are in [0, side]^2 unless --centred")
    m.add_argument("--centred", action="store_true")
    m.add_argument("--k", type=int, required=True)
    m.add_argument("--classes", help="JSON list of hexadecimal masks, one per class")
    m.add_argument("--mask-means", choices=["used", "omitted"], default="used")
    args = ap.parse_args()
    if args.cmd == "structures":
        print(json.dumps(structures(), indent=1))
        return 0
    side = F(args.side)
    with open(args.marks, encoding="utf-8") as fh:
        raw = json.load(fh)
    shift = F(0) if args.centred else side / 2
    marks = [(F(str(x)) - shift, F(str(y)) - shift) for x, y in raw]
    n = len(marks)
    group = {g: permutation(marks, g) for g in D4}
    perms = [p for p in group.values() if p is not None]
    out: dict[str, object] = {
        "marks": n,
        "symmetries_preserving_the_set": [g for g, p in group.items() if p is not None],
        "cycle_types": {g: sorted(cycle_lengths(p)) for g, p in group.items() if p is not None},
        "k": args.k,
        "classes_by_enumeration": len(orbit_classes(n, args.k, perms)),
        "classes_by_burnside": str(burnside(perms, args.k)),
    }
    if args.classes:
        with open(args.classes, encoding="utf-8") as fh:
            listed = [int(x, 16) for x in json.load(fh)]
        full = (1 << n) - 1
        omitted = [full ^ x for x in listed] if args.mask_means == "used" else listed
        out["transversal"] = transversal_report(n, args.k, perms, omitted)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
