"""Check exact Göbel strip placements, their diagonal chords and owner controls.

Run with Python 3 and SymPy. All geometric decisions are in Q(sqrt(2)).
The owner controls enumerate all choices of nearest marks, including ties.

The chord check uses the tips (1,L-4) and (L-4,1) of two opposing
axis-aligned staircase tiles. In a putative smaller board their distance
is sqrt(2)*(L-5) for L >= 5. If these points remain occupied by other
tiles and an intervening unit square contains the midpoint in its interior,
its chord on the tip line has length at most the tip separation. A line at
distance <= 1/4 from the tile centre and within 15 degrees of a tile axis
cuts a chord of length >= 1. Indeed for folded angle a, c=cos(a), s=sin(a),
the threshold distance for a length-one chord is (c+s)/2-c*s >= 1/4.
The parallel case has chord length one directly. This gives L >= 5+sqrt(2)/2
under those hypotheses. The computation checks the geometry in the endpoint
placements. S27Endpoint.lean gives a moving-tip proof in an explicit pose box.
This script also tests that box throughout the longitudinal slide families.
"""
from itertools import combinations, product
from functools import cmp_to_key
from sympy import QQ, sqrt
from s27_feasibility import BOARD, CORE, marks, permutations

FIELD = QQ.algebraic_field(sqrt(2))
ROOT = FIELD.from_sympy(sqrt(2))
Q = ROOT / 2
H = 5 + Q
HALF = FIELD.one / 2


def lift(r):
    return FIELD(r.numerator) / r.denominator


def sign(z):
    coeffs = ([0, 0] + z.to_list())[-2:]
    b, a = coeffs  # a + b sqrt(2)
    if a * b >= 0:
        return int(a + b > 0) - int(a + b < 0)
    change = a * a - 2 * b * b
    return (1 if a > 0 else -1) * (int(change > 0) - int(change < 0))


def absolute(z):
    return z if sign(z) >= 0 else -z


def packing(low_corner, high_corner, fraction):
    tiles = []
    for i in range(4):
        for j in range(4 - i):
            x, y = H - FIELD(i) - HALF, FIELD(j) + HALF
            tiles.extend([(x, y, False), (y, x, False)])
    if low_corner:
        tiles.append((HALF, HALF, False))
    if high_corner:
        tiles.append((H - HALF, H - HALF, False))
    count = 7 - low_corner - high_corner
    lo = 1 + Q / 2 if low_corner else Q
    last = H - (1 + Q / 2 if high_corner else Q)
    slack = last - lo - (count - 1) * Q
    assert sign(slack) > 0
    start = lo + fraction * slack
    diamonds = [start + i * Q for i in range(count)]
    tiles.extend((t, t, True) for t in diamonds)
    # Probe between the tips (1+Q,1) and (1,1+Q).
    # The first diamond after the optional corner slot meets this probe.
    distance = ROOT * absolute(diamonds[0 if low_corner else 1] - (1 + Q / 2))
    assert sign(FIELD.one / 4 - distance) > 0
    return tiles


def check_packing(tiles):
    assert len(tiles) == 27
    for x, y, tilted in tiles:
        r = Q if tilted else HALF
        assert all(sign(d - r) >= 0 for d in (x, H - x, y, H - y))
    for (x, y, tilted), (u, v, other) in combinations(tiles, 2):
        dx, dy = x - u, y - v
        gaps = []
        if not (tilted and other):
            radii = (Q if tilted else HALF) + (Q if other else HALF)
            gaps.extend([absolute(dx) - radii, absolute(dy) - radii])
        if tilted or other:
            radii = (Q if tilted else FIELD.one) + (Q if other else FIELD.one)
            gaps.extend([absolute(dx + dy) - radii, absolute(dx - dy) - radii])
        assert any(sign(g) >= 0 for g in gaps)


def controls(tiles, points, perms):
    shift = (lift(BOARD) - H) / 2
    choices = []
    for x, y, tilted in tiles:
        best, owners = None, []
        for i, (u, v) in enumerate(points):
            dx, dy = x + shift - u, y + shift - v
            if tilted:
                # max(|dx+dy|, |dx-dy|)/sqrt(2)
                distance = Q * (absolute(dx) + absolute(dy))
            else:
                a, b = absolute(dx), absolute(dy)
                distance = a if sign(a - b) >= 0 else b
            comparison = -1 if best is None else sign(distance - best)
            if comparison < 0:
                best, owners = distance, [i]
            elif comparison == 0:
                owners.append(i)
        assert sign(lift(CORE) / 2 - best) >= 0
        choices.append(owners)
    for owners in product(*choices):
        assert len(set(owners)) == 27
        vacancies = set(range(32)) - set(owners)
        yield min(tuple(sorted(p[i] for i in vacancies)) for p in perms)


def possible_owners(start, end, points):
    """Nearest marks anywhere along a diamond centre's diagonal segment.

    The tile-frame distance, up to a positive factor, is |t-x|+|t-y|.
    Split at its kinks. On a segment each candidate's differences to all
    competitors are affine, so their simultaneous nonpositive set is an
    exactly computable closed interval. This includes isolated ties.
    """
    events = {start, end}
    for point in points:
        for coordinate in point:
            if sign(coordinate - start) > 0 and sign(end - coordinate) > 0:
                events.add(coordinate)
    events = sorted(events, key=cmp_to_key(lambda a, b: sign(a - b)))
    owners = set()
    for lo, hi in zip(events, events[1:]):
        f = [absolute(lo - x) + absolute(lo - y) for x, y in points]
        g = [absolute(hi - x) + absolute(hi - y) for x, y in points]
        for i in range(len(points)):
            left, right = FIELD.zero, FIELD.one
            for a, b in zip(f, g):
                first, last = f[i] - a, g[i] - b
                if sign(first) <= 0 and sign(last) <= 0:
                    continue
                if sign(first) > 0 and sign(last) > 0:
                    break
                crossing = first / (first - last)
                if sign(first) > 0 and sign(crossing - left) > 0:
                    left = crossing
                elif sign(last) > 0 and sign(crossing - right) < 0:
                    right = crossing
                if sign(left - right) > 0:
                    break
            else:
                owners.add(i)
    return owners


def sliding_class_bound(low, high, points, perms):
    start = packing(low, high, FIELD.zero)
    end = packing(low, high, FIELD.one)
    shift = (lift(BOARD) - H) / 2
    options = []
    for (x, y, tilted), (u, _, _) in zip(start, end):
        if tilted:
            options.append(possible_owners(x + shift, u + shift, points))
        else:
            distances = []
            for a, b in points:
                dx, dy = absolute(x + shift - a), absolute(y + shift - b)
                distances.append(dx if sign(dx - dy) >= 0 else dy)
            minimum = min(distances, key=cmp_to_key(lambda a, b: sign(a - b)))
            options.append([i for i, d in enumerate(distances) if sign(d - minimum) == 0])
    # In either corner frame the four captured row centres have
    # coordinates (7/2-i,1/2), with i=0 at the tip nearest the middle tile.
    for se, indices, ids in [(True, (18, 14, 8, 0), (1, 2, 3, 4)),
                             (False, (19, 15, 9, 1), (5, 16, 21, 27))]:
        for i, (index, owner) in enumerate(zip(indices, ids)):
            x, y, tilted = start[index]
            uv = (H-x, y) if se else (H-y, x)
            assert not tilted and start[index] == end[index]
            assert uv == (7*HALF-FIELD(i), HALF)
            assert set(options[index]) == {owner}

    # Every individual centre is between its two uniform-slack extrema,
    # since the other diamonds need at least Q of longitudinal spacing.
    k = next(i for i, t in enumerate(start) if t[2]) + (0 if low else 1)
    assert set(options[k]) == {6}
    assert sign(start[k][0] - FIELD(13)/10) >= 0
    assert sign(FIELD(156)/100 - end[k][0]) >= 0
    assert start[k][0] == start[k][1] and end[k][0] == end[k][1]
    assert sign(Q-FIELD(3)/5) >= 0 and sign(FIELD(4)/5-Q) >= 0
    assert sign(H-FIELD(565)/100) >= 0 and sign(FIELD(5708)/1000-H) >= 0
    for assignment in product(*options):
        if len(set(assignment)) == 27:
            vacant = set(range(32)) - set(assignment)
            yield min(tuple(sorted(p[i] for i in vacant)) for p in perms)


def main():
    points = marks()
    perms = permutations(points)
    exact_points = [(lift(x), lift(y)) for x, y in points]
    classes = set()
    slide_bound = set()
    for low, high in product((0, 1), repeat=2):
        slide_bound.update(sliding_class_bound(low, high, exact_points, perms))
        for step in range(5):
            tiles = packing(low, high, FIELD(step) / 4)
            check_packing(tiles)
            classes.update(controls(tiles, exact_points, perms))
    print("All four slide families satisfy the nine-square pose boxes with fixed role owners.")
    print("20 placements passed 108 wall and 351 pair tests each.")
    print("Distinct witnessed vacancy classes:", len(classes))
    print(" ".join(",".join(map(str, c)) for c in sorted(classes)))
    assert classes <= slide_bound
    print("Upper bound on classes for all ordered longitudinal slides:", len(slide_bound))
    if slide_bound != classes:
        print("Additional candidates:", sorted(slide_bound - classes))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    main()
