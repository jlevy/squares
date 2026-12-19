"""Clean-room independent verification of #1333 (Karakuş, seven deletions):
- Exact integer/rational field masses for all 8 counts (42, 57, 74, 93, 114, 137, 162, 189)
- Exact disk cost and corner-distance coverage for 42, 57, 74, 137, 162
- Independent n=114 compensation graph construction & full audit:
  * Recompute all 12 segment weights from data/114.txt
  * Build 96-vertex (12 marks x 8 dihedral symmetries) graph
  * Verify every cell has diameter < 1
  * Verify every coexisting pair (max_dist(cell_a, cell_b) >= 1) has strictly disjoint segments
  * Build edges where max_dist >= 1 and min_dist(seg_a, seg_b) <= sqrt(2)
  * Brute-force verify ZERO triangles across all C(96, 3) = 142,880 triples -> max clique <= 2
  * Verify every edge has d_a + d_b <= max(excess_a, excess_b), and every vertex has d <= min(weight, excess)
  * Independently verify the 36 residual groups partitioning the 64 remaining oriented cells
- Verify exact agreement with issue #1333's reported table and margins.
"""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import combinations
from math import isqrt
from pathlib import Path

BASE = Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1325-1333")
SRC = BASE / "src/karakus-1333/verification/external/seven-deletions"
G = 997_920_000
H = G // 2

ISSUE_EXPECTED = {
    42: ("6.875", ">", 997_880_000, 41_908_648_277, 448_064, 0, 1_863_659),
    57: ("7.914", ">", 997_848_000, 56_871_460_767, 2_833_392, 0, 3_041_841),
    74: ("8.9465", ">", 997_898_000, 73_843_285_833, 448_032, 0, 718_135),
    93: ("9.975", ">", 997_866_000, 92_801_065_491, 0, 0, 472_509),
    114: ("11", "=", 997_865_500, 113_753_598_372, 0, 2_607_456, 461_172),
    137: ("12", "=", 997_760_000, 136_688_084_852, 936_112, 0, 4_099_036),
    162: ("13", "=", 997_690_000, 161_618_131_292, 3_096_392, 0, 4_552_316),
    189: ("14", "=", 997_820_000, 188_584_909_980, 0, 0, 3_070_020),
}


def parse_ints(path: Path) -> list[list[int]]:
    return [[int(x) for x in line.split()] for line in path.read_text().splitlines() if line.strip()]


def audit_field(n: int) -> dict:
    rows = parse_ints(SRC / "data" / f"{n}.txt")
    k = isqrt(n + 7)
    assert k * k - 7 == n
    head = rows[0]
    body = rows[1:]
    if k <= 10:
        side, r, m, edge, target = head
        assert side == k and m % 2 == 0
        knots = body[0]
        body = body[1:]
        assert len(knots) == m + 1 and knots[0] == 0 and knots[-1] == edge
        assert all(knots[i] < knots[i + 1] for i in range(m))
        assert all(knots[i] + knots[m - i] == edge for i in range(m + 1))
        widths = [knots[i + 1] - knots[i] for i in range(m)]
        uniform = False
    else:
        side, r, shorten, target = head
        assert side == k and shorten == 0 and G % r == 0
        edge = k * G
        m = k * r
        knots = [i * (G // r) for i in range(m + 1)]
        widths = [G] * m  # segment weights directly (density * width = weight)
        uniform = True

    c = m // 2
    ordinary = body[:c]
    rest = body[c:]
    assert len(ordinary) == c

    # Exact rational mass in ticks = exact_num / G
    exact_num = 0
    for idx, row in enumerate(ordinary, start=1):
        assert len(row) == c and min(row) >= 0
        row_sum = sum(w * d for w, d in zip(row, widths[:c]))
        # idx < c: 2 horizontal rows x 2 halves x 2 (H+V) = 8
        # idx == c: 1 central horizontal row x 2 halves x 2 (H+V) = 4
        mult = 4 if idx == c else 8
        exact_num += mult * row_sum

    shifted_rows = 0
    if k in (10, 11, 12):
        rays = rest[0]
        cnt = rest[1]
        spec = rest[2:]
        assert len(cnt) == 1 and cnt[0] == len(spec)
        nr = rays[0]
        assert len(rays) == 1 + nr
        shifted_rows = len(spec)
        for srow in spec:
            h_idx = srow[0]
            assert 1 <= h_idx <= c
            offsets = srow[1 : 1 + 2 * nr]
            weights = srow[1 + 2 * nr :]
            assert len(weights) == c and min(weights) >= 0
            assert offsets[0] == offsets[1]
            # Even at h_idx == c, both +shift and -shift are retained -> mult = 8
            exact_num += 8 * sum(w * d for w, d in zip(weights, widths[:c]))
    elif k == 13:
        cnt = rest[0]
        spec = rest[1:]
        assert len(cnt) == 1 and len(spec) == cnt[0] * 6
        shifted_rows = len(spec)
        for srow in spec:
            shift, weights = srow[0], srow[1:]
            assert shift != 0 and abs(shift) <= H and len(weights) == c and min(weights) >= 0
            exact_num += 8 * sum(w * d for w, d in zip(weights, widths[:c]))
    else:
        assert len(rest) == 0

    exact_mass = Fraction(exact_num, G)
    B = (exact_num + G - 1) // G
    if uniform:
        assert exact_num % G == 0, f"Uniform board n={n} should have exact integer mass!"
    if n == 93:
        assert exact_mass == Fraction(5_568_063_929_423, 60), f"n=93 exact mass mismatch: {exact_mass}"

    cuts = sorted({p for x in knots for p in (x - H, x + H) if H <= p <= edge // 2} | {edge // 2})
    assert cuts[0] == H and cuts[-1] == edge // 2
    return {
        "n": n,
        "k": k,
        "L": str(Fraction(edge, G)),
        "L_decimal": ISSUE_EXPECTED[n][0],
        "target": target,
        "exact_mass_num": exact_mass.numerator,
        "exact_mass_den": exact_mass.denominator,
        "B": B,
        "ordinary_rows": c,
        "shifted_rows": shifted_rows,
        "num_cuts": len(cuts) - 1,
        "cuts": cuts,
        "ordinary": ordinary,
        "edge": edge,
    }


def audit_114_compensation(info: dict, ref_dir: Path) -> dict:
    """Completely independent audit of n=114 compensation & residual groups."""
    step = G // 32
    edge = 11 * G
    ordinary = info["ordinary"]

    # Parse PAY lines from 114.txt
    pay_lines = [l for l in (ref_dir / "114.txt").read_text().splitlines() if l.startswith("PAY ")]
    amounts: dict[tuple[int, int, int], int] = {}
    for line in pay_lines:
        _, i, j, band, d, *_ = line.split()
        key = (int(i), int(j), int(band))
        assert key not in amounts
        amounts[key] = int(d)
    assert len(amounts) == 20

    # Parse MARK lines from 114-local.txt
    mark_lines = [l for l in (ref_dir / "114-local.txt").read_text().splitlines() if l.startswith("MARK ")]
    marks: dict[tuple[int, int, int], tuple[tuple[int, int, int, int], int, int]] = {}
    for line in mark_lines:
        _, i, j, band, x0, x1, y0, y1, w, exc = line.split()
        key = (int(i), int(j), int(band))
        seg = (int(x0), int(x1), int(y0), int(y1))
        w_i, exc_i = int(w), int(exc)
        # Recompute segment weight independently from data/114.txt
        sx0, sx1, sy0, sy1 = seg
        assert 0 <= sx0 <= sx1 <= edge // 2 and 0 <= sy0 <= sy1 <= edge // 2
        if sx0 == sx1:
            assert sy0 < sy1 and sx0 % step == 0 and sx0 > 0
            row = ordinary[sx0 // step - 1]
            lo, hi = sy0, sy1
        else:
            assert sy0 == sy1 and sx0 < sx1 and sy0 % step == 0 and sy0 > 0
            row = ordinary[sy0 // step - 1]
            lo, hi = sx0, sx1
        exact_seg_weight = Fraction(
            sum(max(0, min(hi, (col + 1) * step) - max(lo, col * step)) * wt for col, wt in enumerate(row)),
            step,
        )
        recomp_w = exact_seg_weight.numerator // exact_seg_weight.denominator
        assert recomp_w == w_i, f"Segment weight mismatch at {key}: {recomp_w} != {w_i}"
        assert w_i >= amounts[key], f"Segment weight < deficit at {key}"
        assert exc_i >= amounts[key], f"Excess < deficit at {key}"
        marks[key] = (seg, w_i, exc_i)
    assert len(marks) == 12

    def sym(box: tuple[int, int, int, int], g: int) -> tuple[int, int, int, int]:
        x0, x1, y0, y1 = box
        if g & 1:
            x0, x1, y0, y1 = y0, y1, x0, x1
        if g & 2:
            x0, x1 = edge - x1, edge - x0
        if g & 4:
            y0, y1 = edge - y1, edge - y0
        return (x0, x1, y0, y1)

    def min_dist2(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> int:
        dx = max(0, a[0] - b[1], b[0] - a[1])
        dy = max(0, a[2] - b[3], b[2] - a[3])
        return dx * dx + dy * dy

    def max_dist2(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> int:
        dx = max(abs(a[0] - b[1]), abs(a[1] - b[0]))
        dy = max(abs(a[2] - b[3]), abs(a[3] - b[2]))
        return dx * dx + dy * dy

    # Build 96 vertices
    vertices = []
    for key, (seg, w_i, exc_i) in marks.items():
        i, j, _ = key
        base_cell = ((16 + i) * step, (17 + i) * step, (16 + j) * step, (17 + j) * step)
        for g in range(8):
            cbox = sym(base_cell, g)
            assert max_dist2(cbox, cbox) < G * G
            vertices.append({
                "key": key,
                "g": g,
                "cell": cbox,
                "seg": sym(seg, g),
                "deficit": amounts[key],
                "weight": w_i,
                "excess": exc_i,
            })
    assert len(vertices) == 96

    adj = [set() for _ in range(96)]
    edges = []
    coexisting_pairs = 0
    min_coexisting_seg_dist2 = None
    worst_edge_margin = None
    worst_edge_info = None
    max_pair_deficit = 0
    both_310k_edges = 0

    for u, v in combinations(range(96), 2):
        va, vb = vertices[u], vertices[v]
        if max_dist2(va["cell"], vb["cell"]) < G * G:
            continue  # Cannot coexist in any packing (centers would be < 1 apart)
        coexisting_pairs += 1
        sd2 = min_dist2(va["seg"], vb["seg"])
        assert sd2 > 0, f"Coexisting pair ({u}, {v}) has overlapping segments!"
        if min_coexisting_seg_dist2 is None or sd2 < min_coexisting_seg_dist2:
            min_coexisting_seg_dist2 = sd2
        if sd2 <= 2 * G * G:
            adj[u].add(v)
            adj[v].add(u)
            pair_def = va["deficit"] + vb["deficit"]
            avail = max(va["excess"], vb["excess"])
            margin = avail - pair_def
            assert margin >= 0, f"Edge ({u}, {v}) deficit {pair_def} > max excess {avail}"
            max_pair_deficit = max(max_pair_deficit, pair_def)
            if va["excess"] == 310_000 and vb["excess"] == 310_000:
                both_310k_edges += 1
            if worst_edge_margin is None or margin < worst_edge_margin:
                worst_edge_margin = margin
                worst_edge_info = {
                    "u": (va["key"], va["g"]),
                    "v": (vb["key"], vb["g"]),
                    "pair_deficit": pair_def,
                    "max_excess": avail,
                    "margin": margin,
                }
            edges.append((u, v))

    assert len(edges) == 108

    # Exhaustive C(96, 3) = 142,880 triangle check!
    triangles = 0
    for a, b, c in combinations(range(96), 3):
        if b in adj[a] and c in adj[a] and c in adj[b]:
            triangles += 1
    assert triangles == 0, f"Found {triangles} triangles!"

    # Connected components & degree stats
    degs = sorted(len(s) for s in adj)
    seen = set()
    comp_sizes = []
    for u in range(96):
        if u in seen:
            continue
        stack = [u]
        comp = []
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            comp.append(cur)
            stack.extend(adj[cur] - seen)
        comp_sizes.append(len(comp))
    comp_sizes.sort(reverse=True)

    # Audit the 8 remaining types (64 oriented cells -> 36 groups)
    remaining_keys = sorted(k for k in amounts if k not in marks)
    assert len(remaining_keys) == 8
    groups_spec = [
        (range(8), [((24, 126, 4), 0), ((37, 100, 4), 0), ((129, 33, 2), 1)]),
        (range(8), [((91, 65, 1), 0), ((62, 97, 2), 1)]),
        (range(0, 8, 2), [((24, 30, 4), 0), ((24, 30, 4), 1)]),
        (range(8), [((28, 89, 4), 0)]),
        (range(8), [((95, 127, 1), 0)]),
    ]
    uncovered = {(k, g) for k in remaining_keys for g in range(8)}
    residual_total = 0
    group_count = 0
    max_group_diam2 = 0
    group_details = []
    for syms, members in groups_spec:
        group_max_d2 = 0
        group_cap = max(amounts[k] for k, _ in members)
        for g in syms:
            group_count += 1
            boxes = []
            for key, tr in members:
                q = g ^ tr
                assert (key, q) in uncovered, f"Duplicate or invalid member {(key, q)}"
                uncovered.remove((key, q))
                i, j, _ = key
                boxes.append(sym(((16 + i) * step, (17 + i) * step, (16 + j) * step, (17 + j) * step), q))
            for ba in boxes:
                for bb in boxes:
                    d2 = max_dist2(ba, bb)
                    assert d2 < G * G, f"Group diameter >= 1: {d2} >= {G*G}"
                    group_max_d2 = max(group_max_d2, d2)
                    max_group_diam2 = max(max_group_diam2, d2)
            residual_total += group_cap
        group_details.append({
            "members": [(k, tr, amounts[k]) for k, tr in members],
            "copies": len(list(syms)),
            "cap": group_cap,
            "subtotal": len(list(syms)) * group_cap,
            "max_diam_sq_over_G2": float(Fraction(group_max_d2, G * G)),
        })
    assert not uncovered
    assert group_count == 36
    assert residual_total == 2_607_456

    return {
        "vertices": len(vertices),
        "coexisting_pairs": coexisting_pairs,
        "min_coexisting_seg_dist": float(Fraction(min_coexisting_seg_dist2, G * G)) ** 0.5,
        "edges": len(edges),
        "triangles_checked_142880_triples": triangles,
        "max_clique": 2,
        "min_degree": degs[0],
        "max_degree": degs[-1],
        "component_sizes": comp_sizes,
        "both_310k_edges": both_310k_edges,
        "max_pair_deficit": max_pair_deficit,
        "worst_edge": worst_edge_info,
        "residual_groups": group_count,
        "residual_total": residual_total,
        "max_group_diam_over_1": float(Fraction(max_group_diam2, G * G)) ** 0.5,
        "group_details": group_details,
    }


def audit_disks(n: int, info: dict, ref_dir: Path) -> int:
    pts_path = SRC / "data" / f"{n}.pts"
    if not pts_path.exists():
        return 0
    edge = info["edge"]
    cuts = info["cuts"]
    disks = []
    for x, y, w in parse_ints(pts_path):
        assert w > 0
        for a, b in ((x, y), (y, x)):
            for u in (a, edge - a):
                for v in (b, edge - b):
                    disks.append((u, v, w))
    pay_lines = [l for l in (ref_dir / f"{n}.txt").read_text().splitlines() if l.startswith("PAY ")]
    for line in pay_lines:
        _, i, j, band, d, *_ = line.split()
        i, j, d = int(i), int(j), int(d)
        cov = 0
        for u, v, w in disks:
            dx = max(abs(u - cuts[i]), abs(u - cuts[i + 1]))
            dy = max(abs(v - cuts[j]), abs(v - cuts[j + 1]))
            if dx * dx + dy * dy <= (H - 1) ** 2:
                cov += w
        assert cov >= d, f"Disk coverage short at n={n}, ({i},{j},{band}): {cov} < {d}"
    return sum(w for _, _, w in disks)


def main() -> None:
    report = {"boards": {}}
    ref_dir = SRC / "reference"
    for n, exp in ISSUE_EXPECTED.items():
        info = audit_field(n)
        D = audit_disks(n, info, ref_dir)
        E = 0
        comp = None
        if n == 114:
            comp = audit_114_compensation(info, ref_dir)
            E = comp["residual_total"]
        margin = n * info["target"] - info["B"] - D - E
        exp_L, exp_rel, exp_T, exp_B, exp_D, exp_E, exp_margin = exp
        assert info["target"] == exp_T
        assert info["B"] == exp_B
        assert D == exp_D
        assert E == exp_E
        assert margin == exp_margin
        assert margin > 0
        entry = {
            "n": n,
            "k": info["k"],
            "L": info["L"],
            "L_decimal": exp_L,
            "relation": exp_rel,
            "T": info["target"],
            "exact_mass": f"{info['exact_mass_num']}/{info['exact_mass_den']}",
            "B": info["B"],
            "D": D,
            "E": E,
            "margin": margin,
            "ordinary_rows": info["ordinary_rows"],
            "shifted_rows": info["shifted_rows"],
            "center_cells_per_axis": info["num_cuts"],
        }
        if comp:
            entry["compensation_114"] = comp
        report["boards"][str(n)] = entry
        print(f"n={n:3d}  s({n}) {exp_rel} {exp_L:<6s}  T={info['target']}  B={info['B']}  D={D}  E={E}  margin={margin}  PASS")

    out = BASE / "receipts/karakus-1333/cleanroom_1333.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nWrote {out}")
    c114 = report["boards"]["114"]["compensation_114"]
    print(
        f"n=114 compensation: {c114['vertices']} vertices, {c114['edges']} edges, "
        f"{c114['triangles_checked_142880_triples']} triangles (142,880 triples checked), "
        f"deg in [{c114['min_degree']}, {c114['max_degree']}], max_pair_deficit={c114['max_pair_deficit']}, "
        f"worst_edge_margin={c114['worst_edge']['margin']}, "
        f"residual={c114['residual_total']} across {c114['residual_groups']} groups (max diam={c114['max_group_diam_over_1']:.4f} < 1)"
    )


if __name__ == "__main__":
    main()
