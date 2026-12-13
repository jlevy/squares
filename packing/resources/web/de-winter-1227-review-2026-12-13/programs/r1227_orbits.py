"""Lane r1227: the orbit census of ordered mask pairs (clean room).

Written from the statement in the proof text only: 22 red marks (rows y = 0.9, 1.7,
2.5, 3.3, 4.1; x = 1..4 on the first, third and fifth rows, x = 0.5..4.5 on the other
two), sorted lexicographically by (x, y); blue mark i is the image of red mark i under
(x, y) -> (5 - y, x).  A mask pair is (set of 20 selected red marks, set of 20 selected
blue marks).  The 8 isometries of [0, 5]^2 act on the 44 marks; one that maps red onto
blue exchanges the two masks.  The census counts orbits two ways: explicit enumeration
and Burnside's lemma.

Usage: python3 -I r1227_orbits.py OUT.json [--rows Y1,Y2,Y3,Y4,Y5] [--group all|preserving]
       [--keys DECISIONS.json CASE-INDEX.csv]
"""

from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from fractions import Fraction as Q

SIDE = Q(5)
ISOMETRIES = {
    "id": lambda x, y: (x, y),
    "rx": lambda x, y: (SIDE - x, y),
    "ry": lambda x, y: (x, SIDE - y),
    "half": lambda x, y: (SIDE - x, SIDE - y),
    "diag": lambda x, y: (y, x),
    "quarter": lambda x, y: (SIDE - y, x),
    "quarter3": lambda x, y: (y, SIDE - x),
    "anti": lambda x, y: (SIDE - y, SIDE - x),
}


def red_marks(rows: list[Q] | None = None) -> list[tuple[Q, Q]]:
    if rows is None:
        rows = [Q(9, 10), Q(17, 10), Q(25, 10), Q(33, 10), Q(41, 10)]
    pts = []
    for i, y in enumerate(rows):
        xs = [Q(1), Q(2), Q(3), Q(4)] if i % 2 == 0 else [Q(1, 2), Q(3, 2), Q(5, 2), Q(7, 2), Q(9, 2)]
        pts.extend((x, y) for x in xs)
    pts.sort()
    return pts


def blue_marks(red: list[tuple[Q, Q]]) -> list[tuple[Q, Q]]:
    return [ISOMETRIES["quarter"](x, y) for (x, y) in red]


def induced(red, blue, names):
    """For each isometry: ('keep', pr, pb) or ('swap', red->blue, blue->red), or None."""
    ri = {p: i for i, p in enumerate(red)}
    bi = {p: i for i, p in enumerate(blue)}
    out = {}
    for name in names:
        g = ISOMETRIES[name]
        gr = [g(*p) for p in red]
        gb = [g(*p) for p in blue]
        if all(p in ri for p in gr) and all(p in bi for p in gb):
            out[name] = ("keep", tuple(ri[p] for p in gr), tuple(bi[p] for p in gb))
        elif all(p in bi for p in gr) and all(p in ri for p in gb):
            out[name] = ("swap", tuple(bi[p] for p in gr), tuple(ri[p] for p in gb))
        else:
            out[name] = None
    return out


def act(perm, pair):
    """Act on a pair of unselected sets (frozensets of 2 indices each)."""
    kind, f, g = perm
    a, b = pair
    if kind == "keep":
        return (frozenset(f[i] for i in a), frozenset(g[i] for i in b))
    # swap: f maps red -> blue, g maps blue -> red; new red set = g(b), new blue = f(a)
    return (frozenset(g[i] for i in b), frozenset(f[i] for i in a))


def compose_closed(perms) -> bool:
    """The induced permutations of the 44 points are closed under composition."""
    def as44(p):
        kind, f, g = p
        if kind == "keep":
            return tuple(list(f) + [22 + j for j in g])
        return tuple([22 + j for j in f] + list(g))

    table = {as44(p) for p in perms}
    return all(tuple(b[a[i]] for i in range(44)) in table for a in table for b in table)


def census(red, blue, group: str = "all"):
    names = list(ISOMETRIES) if group == "all" else ["id", "rx", "ry", "half"]
    ind = induced(red, blue, names)
    usable = {k: v for k, v in ind.items() if v is not None}
    perms = list(usable.values())
    unsel = [frozenset(c) for c in itertools.combinations(range(22), 2)]
    pairs = [(a, b) for a in unsel for b in unsel]
    # explicit orbits
    seen = set()
    sizes = Counter()
    reps = []
    for pr in pairs:
        if pr in seen:
            continue
        orb = {act(p, pr) for p in perms}
        seen |= orb
        sizes[len(orb)] += 1
        reps.append(min(orb, key=lambda q: (mask_int(q[0]), mask_int(q[1]))))
    # Burnside
    fix_total = 0
    for p in perms:
        fix_total += sum(1 for pr in pairs if act(p, pr) == pr)
    burnside = Q(fix_total, len(perms))
    return {
        "group_names": names,
        "isometry_action": {k: (None if v is None else v[0]) for k, v in ind.items()},
        "usable_isometries": len(perms),
        "closed_under_composition": compose_closed(perms),
        "pairs": len(pairs),
        "orbits_explicit": len(reps),
        "orbit_sizes": {str(k): sizes[k] for k in sorted(sizes)},
        "orbits_burnside": str(burnside),
        "agree": burnside == len(reps),
    }, reps


def mask_int(unselected: frozenset) -> int:
    """22-bit mask of the selected marks, bit i for mark i in sorted order."""
    return (1 << 22) - 1 - sum(1 << i for i in unselected)


def key_probe(reps, decisions_path, case_index_path):
    """Probe: are the mask pairs the source names the least pair of their orbit?"""
    rep_set = {(mask_int(a), mask_int(b)) for (a, b) in reps}
    names = set()
    with open(decisions_path) as fh:
        for k in json.load(fh):
            r, b = k.split("_")[:2]
            names.add((int(r), int(b)))
    with open(case_index_path) as fh:
        for line in fh:
            parts = line.strip().split(",")
            for part in parts:
                bits = part.split("_")
                if len(bits) >= 2 and bits[0].isdigit() and bits[1].isdigit():
                    names.add((int(bits[0]), int(bits[1])))
    def is_mask(v: int) -> bool:
        return 0 <= v < (1 << 22) and bin(v).count("1") == 20

    other = sorted(n for n in names if not (is_mask(n[0]) and is_mask(n[1])))
    names = {n for n in names if is_mask(n[0]) and is_mask(n[1])}
    good = sorted(n for n in names if n in rep_set)
    bad = sorted(n for n in names if n not in rep_set)
    return {"named_pairs": len(names), "least_in_orbit": len(good), "not_least": [list(x) for x in bad],
            "ignored_tokens_not_masks": [list(x) for x in other]}


def main(argv: list[str]) -> int:
    out = argv[1]
    rows = None
    group = "all"
    keys = None
    i = 2
    while i < len(argv):
        if argv[i] == "--rows":
            rows = [Q(s) for s in argv[i + 1].split(",")]
            i += 2
        elif argv[i] == "--group":
            group = argv[i + 1]
            i += 2
        elif argv[i] == "--keys":
            keys = (argv[i + 1], argv[i + 2])
            i += 3
        else:
            raise SystemExit(f"unknown argument {argv[i]}")
    red = red_marks(rows)
    blue = blue_marks(red)
    res, reps = census(red, blue, group)
    res["red"] = [[str(x), str(y)] for x, y in red]
    res["blue"] = [[str(x), str(y)] for x, y in blue]
    if keys:
        res["key_probe"] = key_probe(reps, *keys)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    print(
        f"ORBITS pairs={res['pairs']} isometries={res['usable_isometries']} "
        f"orbits={res['orbits_explicit']} burnside={res['orbits_burnside']} "
        f"sizes={res['orbit_sizes']} agree={res['agree']}"
        + (f" keys={res['key_probe']['least_in_orbit']}/{res['key_probe']['named_pairs']}" if keys else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
