"""Lane r1113's route E: every pair by separating axes, in integers, with no filter.

Written apart from method A (r1113_geometry.py): it uses no fraction in its loop, no
centre-distance lemma and no grid. Positions are integers over one common denominator
``dp`` and directions over one common denominator ``dc``.

For squares i and j with directions u_i = (C_i, S_i)/dc and centres (X, Y)/dp, both
squares' half-extents along any of the four edge directions sum to
``1/2 + (|u_i.u_j| + |u_i x u_j|)/2``, the same for all four axes of the pair, since
the two edge directions of a square are a quarter turn apart. So an axis ``a`` of the pair
separates the interiors iff

    2 dc |dX a_x + dY a_y| >= dp (dc^2 + |C_i C_j + S_i S_j| + |S_i C_j - C_i S_j|)

with ``a`` the integer direction (C, S) or (-S, C) of either square. A pair is *apart*
when some axis holds strictly, *touching* when none does and some axis holds with
equality, and *overlapping* otherwise.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from math import lcm

from r1113_reader import Square

_STATE: dict[str, list] = {}


def scaled(squares: tuple[Square, ...] | list[Square]) -> dict[str, list]:
    dp = lcm(*[v.denominator for sq in squares for v in (sq.x, sq.y)])
    dc = lcm(*[v.denominator for sq in squares for v in (sq.c, sq.s)])
    xs = [int(sq.x * dp) for sq in squares]
    ys = [int(sq.y * dp) for sq in squares]
    cs = [int(sq.c * dc) for sq in squares]
    ss = [int(sq.s * dc) for sq in squares]
    for sq, x, y, c, s in zip(squares, xs, ys, cs, ss, strict=True):
        if (x, y, c, s) != (sq.x * dp, sq.y * dp, sq.c * dc, sq.s * dc):
            raise AssertionError("the common denominators do not clear a pose")
    # one class per distinct direction; the right-hand side depends on the two classes only
    classes = sorted(set(zip(cs, ss, strict=True)))
    index = {pair: k for k, pair in enumerate(classes)}
    kind = [index[(c, s)] for c, s in zip(cs, ss, strict=True)]
    rhs = [
        [dp * (dc * dc + abs(ci * cj + si * sj) + abs(si * cj - ci * sj)) for cj, sj in classes]
        for ci, si in classes
    ]
    # directions pre-multiplied by 2 dc, so a projection compares with rhs directly
    c2 = [2 * dc * c for c in cs]
    s2 = [2 * dc * s for s in ss]
    return {"xs": xs, "ys": ys, "c2": c2, "s2": s2, "kind": kind, "rhs": rhs, "dp": [dp], "dc": [dc]}


def _span(bounds: tuple[int, int]) -> tuple[int, int, list[tuple[int, int]], list[tuple[int, int]]]:
    lo, hi = bounds
    xs, ys, c2, s2, kind, rhs = (_STATE[key] for key in ("xs", "ys", "c2", "s2", "kind", "rhs"))
    n = len(xs)
    pairs = apart = 0
    touching: list[tuple[int, int]] = []
    overlapping: list[tuple[int, int]] = []
    for i in range(lo, hi):
        xi, yi, ci, si, row = xs[i], ys[i], c2[i], s2[i], rhs[kind[i]]
        for j in range(i + 1, n):
            pairs += 1
            dx = xs[j] - xi
            dy = ys[j] - yi
            limit = row[kind[j]]
            best = abs(dx * ci + dy * si)
            if best > limit:
                apart += 1
                continue
            value = abs(dy * ci - dx * si)
            if value > limit:
                apart += 1
                continue
            best = max(best, value)
            cj, sj = c2[j], s2[j]
            value = abs(dx * cj + dy * sj)
            if value > limit:
                apart += 1
                continue
            best = max(best, value)
            value = abs(dy * cj - dx * sj)
            if value > limit:
                apart += 1
                continue
            best = max(best, value)
            if best == limit:
                touching.append((i, j))
            else:
                overlapping.append((i, j))
    return pairs, apart, touching, overlapping


def _init(state: dict[str, list]) -> None:
    _STATE.clear()
    _STATE.update(state)


def spans(n: int, parts: int) -> list[tuple[int, int]]:
    """Row ranges holding roughly equal numbers of pairs."""
    total = n * (n - 1) // 2
    cuts, done, start = [], 0, 0
    for i in range(n):
        done += n - 1 - i
        if done >= total * (len(cuts) + 1) // parts and len(cuts) < parts - 1:
            cuts.append((start, i + 1))
            start = i + 1
    cuts.append((start, n))
    return cuts


def decide(squares: tuple[Square, ...] | list[Square], workers: int = 2) -> dict:
    """Every pair (zero-based i < j): the counts, the touching and the overlapping pairs."""
    if workers not in (1, 2):
        raise ValueError("at most two workers")
    state = scaled(squares)
    n = len(squares)
    if workers == 1 or n < 400:
        _init(state)
        results = [_span((0, n))]
    else:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(state,)) as pool:
            results = list(pool.map(_span, spans(n, 8)))
    pairs = sum(r[0] for r in results)
    if pairs != n * (n - 1) // 2:
        raise AssertionError("route E did not visit every pair")
    return {
        "pairs": pairs,
        "apart": sum(r[1] for r in results),
        "touching": sorted(p for r in results for p in r[2]),
        "overlapping": sorted(p for r in results for p in r[3]),
        "position_denominator_bits": state["dp"][0].bit_length(),
        "direction_denominator_bits": state["dc"][0].bit_length(),
        "direction_classes": len(state["rhs"]),
    }
