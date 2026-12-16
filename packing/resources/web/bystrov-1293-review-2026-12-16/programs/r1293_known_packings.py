"""Control: no known optimal packing of 18 squares is an instance of a trace the source calls impossible.

Written AFTER the source was read (not one of the frozen clean-room checkers), from the Lean
definitions `Owns`, `Instance`, `Impossible`, `Cut.Holds` and the trace header that
`Decode.lean` reads. It reads the header of each `.p18` trace (occupied-mark mask, cut
triples, grid size, and the "proposed empty mark plus one" field) and nothing after it.

The source proves, for each trace whose last header field is positive, `Impossible s`: for
every side `L <= U = 4.822876` there is no assignment of poses to the marks of the mask in
which each pose fits the container centred in the test box, owns its mark (the mark is a
nearest mark in the tile's own maximum norm, at distance at most 0.499995), the open tiles
are pairwise disjoint and every cut holds. A packing at the optimal side `H < U` is such an
`L`. So each known packing at `H`, centred, in each of its eight images under the symmetries
of the box, must fail to be an instance of every such trace: some mark of the mask is owned
by no tile, or two marks of the mask fall to one tile, or a cut fails. An instance found
would be a counterexample to a statement the source says the kernel checked, or a misreading
of the definitions by this review.

Conversely the program counts, among the traces whose last field is zero (they end in
enclosures that feed a chord or face argument, or supply rows to other traces), those the
packing IS an instance of, so that a run that finds no instance anywhere is seen to be
vacuous.

Arithmetic is binary64. A comparison within `TOL` of equality counts as satisfied, which is
the conservative direction for the claim checked; every such near-tie is counted.

    python3 r1293_known_packings.py MARKS.json CERT_DIR PACKING.json [PACKING.json ...] --json OUT
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path

U = 4.822876
H = (7 + math.sqrt(7)) / 2
TOL = 1e-9
INSIDE = 0.499995


def header(path: Path) -> tuple[int, list[tuple[int, int, int]], int, int]:
    buf = path.read_bytes()[:65536]
    pos = 0

    def number() -> int:
        nonlocal pos
        n = buf[pos]
        v = int.from_bytes(buf[pos + 1 : pos + 1 + n], "little")
        pos += n + 1
        return v

    mask = number()
    cuts = [(number(), number(), number()) for _ in range(number())]
    return mask, cuts, number(), number()


def load_packing(path: Path) -> list[tuple[float, float, float]]:
    d = json.loads(path.read_text())
    r = math.sqrt(int(d["d"]))
    val = lambda p: float(Fraction(p[0])) + float(Fraction(p[1])) * r  # noqa: E731
    side = val(d["side"])
    assert abs(side - H) < 1e-12
    m = (U - side) / 2
    return [(val(s["x"]) + m, val(s["y"]) + m, math.atan2(val(s["s"]), val(s["c"]))) for s in d["squares"]]


SYMS = [(sw, fx, fy) for sw in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def apply(sym: tuple[int, int, int], tiles: list[tuple[float, float, float]]):
    out = []
    for x, y, th in tiles:
        if sym[0]:
            x, y, th = y, x, math.pi / 2 - th
        if sym[1]:
            x, th = U - x, math.pi - th
        if sym[2]:
            y, th = U - y, -th
        out.append((x, y, th % (math.pi / 2)))
    return out


def charts(th: float) -> list[float]:
    if th < 1e-12 or th > math.pi / 2 - 1e-12:
        return [0.0, 1.0]
    return [math.tan(th / 2)]


def analyse(tiles, marks):
    """Owner sets: for each mark, the tiles that own it (nearest within tolerance, inside)."""
    owners: dict[int, list[int]] = {}
    ties = 0
    worst_inside = 0.0
    for k, (x, y, th) in enumerate(tiles):
        c, s = math.cos(th), math.sin(th)
        dist = [max(abs(c * (mx - x) + s * (my - y)), abs(c * (my - y) - s * (mx - x))) for mx, my in marks]
        best = min(dist)
        worst_inside = max(worst_inside, best)
        if best > INSIDE + TOL:
            continue
        near = [j for j, v in enumerate(dist) if v <= best + TOL]
        ties += len(near) > 1
        for j in near:
            owners.setdefault(j, []).append(k)
    return owners, ties, worst_inside


def cut_holds(cut: tuple[int, int, int], x: float, y: float, t: float) -> bool:
    _, code, n = cut
    if code < 2:
        v = x * 1e6 - n
    elif code < 4:
        v = y * 1e6 - n
    else:
        v = t * 128 - n
    return v <= TOL * 1e6 if code % 2 == 0 else v >= -TOL * 1e6


def instance(mask: int, cuts, tiles, owners) -> bool:
    used = [m for m in range(21) if mask >> m & 1]
    if any(m not in owners for m in used):
        return False
    # each tile owns at most one used mark; choose a tile per mark (owner lists are tiny)
    def place(i: int, taken: frozenset[int]) -> bool:
        if i == len(used):
            return True
        m = used[i]
        mine = [c for c in cuts if c[0] == m]
        for k in owners[m]:
            if k in taken:
                continue
            x, y, th = tiles[k]
            if any(all(cut_holds(c, x, y, t) for c in mine) for t in charts(th)) and place(i + 1, taken | {k}):
                return True
        return False

    return place(0, frozenset())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("marks")
    ap.add_argument("certdir")
    ap.add_argument("packings", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    raw = json.loads(Path(a.marks).read_text())
    marks = [(mx * U / 2000, my * U / 2000) for mx, my in raw]
    traces = []
    for p in sorted(Path(a.certdir).glob("*.p18")):
        mask, cuts, k, last = header(p)
        traces.append((p.name, mask, cuts, k, last))
    listing = hashlib.sha256("\n".join(f"{n} {m:x} {c} {k} {last}" for n, m, c, k, last in traces).encode()).hexdigest()
    rep: dict = {
        "traces": len(traces),
        "traces_claiming_impossible": sum(1 for t in traces if t[4] > 0),
        "of_which_mask_only": sum(1 for t in traces if t[4] > 0 and not t[2]),
        "traces_ending_in_enclosures_or_rows": sum(1 for t in traces if t[4] == 0),
        "header_listing_sha256": listing,
        "tolerance": TOL,
        "packings": {},
    }
    bad = 0
    for path in a.packings:
        tiles0 = load_packing(Path(path))
        rows = []
        for sym in SYMS:
            tiles = apply(sym, tiles0)
            owners, ties, worst = analyse(tiles, marks)
            holes = sorted(set(range(21)) - set(owners))
            doubly = [m for m, ks in owners.items() if len(ks) > 1]
            hit = [t[0] for t in traces if t[4] > 0 and instance(t[1], t[2], tiles, owners)]
            live = [t[0] for t in traces if t[4] == 0 and instance(t[1], t[2], tiles, owners)]
            bad += len(hit)
            rows.append({"symmetry": {"swap": sym[0], "flipX": sym[1], "flipY": sym[2]}, "unowned_marks": holes,
                         "tiles_with_tied_nearest_marks": ties, "marks_owned_by_two_tiles": doubly,
                         "greatest_owner_distance": round(worst, 9),
                         "impossible_traces_it_is_an_instance_of": hit,
                         "other_traces_it_is_an_instance_of": live})
        rep["packings"][Path(path).name] = rows
    rep["instances_of_impossible_traces"] = bad
    rep["pass"] = bad == 0
    text = json.dumps(rep, indent=1)
    if a.json:
        Path(a.json).write_text(text + "\n")
    print(text)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
