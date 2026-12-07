"""Clean-room adversarial audit of:
1. chordFloor (S31Guard.lean) vs chord_floor (tools/n31b.py) across all bins of G=64 and G=128,
   plus exact rational verification of the chord-length inequality.
2. Coordinate-based bijection between S31Cover.markList / S31Classes.classList (Lean) and
   data/marks.json / data/classes.csv (n31b.py) across all 273 classes and 18 mirror cuts.
3. Clean-room reimplementation + boundary negative controls for bandOK / verify_band and
   verify_pigeon (plain and split modes), plus verification of the 25-box feasible control.
4. Structural audit of all 223 pigeonhole leaves of class 1fffffcff in data/cases.json.xz.
"""

from __future__ import annotations

import csv
import json
import lzma
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any


def w_of_t(t: Fraction) -> Fraction:
    return (1 - t * t + 2 * t) / (1 + t * t)


def chord_floor_lean(D: int, B: int, k: int) -> int:
    """Exact port of S31Guard.lean `chordFloor`."""
    peak_w = Fraction(14142136, 10_000_000)
    t0 = Fraction(k, B)
    t1 = Fraction(k + 1, B)
    if (t1 + 1) ** 2 <= 2:
        w = w_of_t(t1)
    elif (t0 + 1) ** 2 >= 2:
        w = w_of_t(t0)
    else:
        w = peak_w
    val = Fraction(D) * (1 + w - w * w) / 2
    return val.numerator // val.denominator


def chord_floor_python(B: int, k: int) -> int:
    """Exact port of tools/n31b.py `chord_floor`."""
    sqrt2m1_half_low = Fraction(207106, 1_000_000)
    assert (2 * sqrt2m1_half_low + 1) ** 2 < 2
    t0 = Fraction(k, B)
    t1 = Fraction(k + 1, B)
    if (t1 + 1) ** 2 < 2:
        t = t1
    elif not ((t0 + 1) ** 2 < 2):
        t = t0
    else:
        val = sqrt2m1_half_low * 1_000_000
        return val.numerator // val.denominator
    w = w_of_t(t)
    val = (1 + w - w * w) / 2 * 1_000_000
    return val.numerator // val.denominator


def chord_length_on_vertical_line(c: Fraction, s: Fraction, d: Fraction) -> Fraction:
    """Exact length of intersection of vertical line x = d with closed unit square Q(0, (c, s))."""
    assert c >= 0 and s >= 0 and c * c + s * s == 1
    if s == 0:
        return Fraction(1, 1) if abs(d) <= Fraction(1, 2) else Fraction(0, 1)
    if c == 0:
        return Fraction(1, 1) if abs(d) <= Fraction(1, 2) else Fraction(0, 1)
    lo_a = (-Fraction(1, 2) - c * d) / s
    hi_a = (Fraction(1, 2) - c * d) / s
    lo_b = (-Fraction(1, 2) + s * d) / c
    hi_b = (Fraction(1, 2) + s * d) / c
    lo = max(lo_a, lo_b)
    hi = min(hi_a, hi_b)
    return max(Fraction(0, 1), hi - lo)


def check_chord_floors() -> dict[str, object]:
    D = 1_000_000
    total_bins = 0
    for G in (64, 128):
        for k in range(G):
            fl_lean = chord_floor_lean(D, G, k)
            fl_py = chord_floor_python(G, k)
            assert fl_lean == fl_py, f"G={G} k={k}: Lean {fl_lean} != Python {fl_py}"
            # Verify exact chord length >= 1 at endpoints and midpoint of bin k at offset fl_lean / D
            for t in (Fraction(k, G), Fraction(2 * k + 1, 2 * G), Fraction(k + 1, G)):
                den = 1 + t * t
                c = (1 - t * t) / den
                s = (2 * t) / den
                clen = chord_length_on_vertical_line(c, s, Fraction(fl_lean, D))
                assert clen >= Fraction(1, 1), f"G={G} k={k} t={t}: chord length {float(clen)} < 1"
            total_bins += 1

    # Negative control: at bin 0 endpoint t=0, offset 500001/10^6 has chord length 0 < 1
    c0, s0 = Fraction(1, 1), Fraction(0, 1)
    assert chord_length_on_vertical_line(c0, s0, Fraction(500_001, D)) == Fraction(0, 1)
    # At bin containing t=sqrt(2)-1 (k=26 of 64, t=26/64=0.40625 to 27/64=0.421875),
    # test t = 29/70 (very close to sqrt(2)-1 = 0.41421356): chordFloor = 207106 -> len >= 1,
    # while offset 207107 / 10^6? At t = 29/70: w = 1.4142135..., exact h = 207106.78, so 207108 gives len < 1!
    t_near = Fraction(29, 70)
    c_n = (1 - t_near * t_near) / (1 + t_near * t_near)
    s_n = (2 * t_near) / (1 + t_near * t_near)
    assert chord_length_on_vertical_line(c_n, s_n, Fraction(207_106, D)) >= Fraction(1, 1)
    assert chord_length_on_vertical_line(c_n, s_n, Fraction(207_108, D)) < Fraction(1, 1)

    return {
        "bins_checked_64_and_128": total_bins,
        "lean_equals_python_all_bins": True,
        "exact_chord_ge_1_all_endpoints_and_midpoints": True,
        "tightness_negative_controls_passed": True,
    }


def check_lean_vs_csv_classes(source_root: Path) -> dict[str, object]:
    """Verify exact coordinate bijection between S31Cover.markList/S31Classes.classList and data/."""
    marks_json = json.loads((source_root / "data" / "marks.json").read_text(encoding="utf-8"))["marks"]
    py_marks = [(Fraction(x), Fraction(y)) for x, y in marks_json]

    # Parse S31Cover.markList from S31Cover.lean
    cover_text = (source_root / "lean_cover" / "S31Cover.lean").read_text(encoding="utf-8")
    m_marks = re.search(r"def markList : List \(ℚ × ℚ\) :=\s*\[([^\]]+)\]", cover_text, re.DOTALL)
    assert m_marks is not None
    lean_marks: list[tuple[Fraction, Fraction]] = []
    for x_s, y_s in re.findall(r"\(([^,]+),\s*([^)]+)\)", m_marks.group(1)):
        lean_marks.append((Fraction(x_s.strip()), Fraction(y_s.strip())))
    assert len(lean_marks) == 33
    assert set(lean_marks) == set(py_marks)

    lean_to_py = {i: py_marks.index(pt) for i, pt in enumerate(lean_marks)}

    # Parse S31Classes.classList from S31Classes.lean
    cls_text = (source_root / "lean_cover" / "S31Classes.lean").read_text(encoding="utf-8")
    m_cls = re.search(r"def classList : List ClassEntry :=\s*\[([^\]]+)\]", cls_text, re.DOTALL)
    assert m_cls is not None
    lean_classes: list[tuple[int, int, int | None]] = []
    for a_s, b_s, cut_s in re.findall(r"\((\d+),\s*(\d+),\s*(none|some \d+)\)", m_cls.group(1)):
        cut_v = None if cut_s == "none" else int(cut_s.split()[1])
        lean_classes.append((int(a_s), int(b_s), cut_v))
    assert len(lean_classes) == 273

    with (source_root / "data" / "classes.csv").open(encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    assert len(csv_rows) == 273

    cut_matches = 0
    for idx, (la, lb, lcut) in enumerate(lean_classes):
        row = csv_rows[idx]
        assert int(row["index"]) == idx
        pa, pb = sorted((lean_to_py[la], lean_to_py[lb]))
        assert (pa, pb) == (int(row["vacant_a"]), int(row["vacant_b"])), (
            f"index {idx}: Lean {(pa, pb)} != CSV {(row['vacant_a'], row['vacant_b'])}"
        )
        mc_str = row["mirror_cut"].strip()
        if lcut is None:
            assert mc_str == ""
        else:
            pcut = lean_to_py[lcut]
            assert mc_str == f"{pcut} 0 3000000", f"index {idx}: Lean cut {pcut} != CSV {mc_str}"
            cut_matches += 1

    # Confirm index 228 is class 1fffffcff
    assert csv_rows[228]["mask"] == "1fffffcff"
    return {
        "marks_bijection_verified": True,
        "classes_count": len(lean_classes),
        "all_273_classes_match_in_order": True,
        "mirror_cuts_matched": cut_matches,
        "index_228_mask": csv_rows[228]["mask"],
    }


def clean_band_ok(grid: int, boxes: dict[int, list[tuple[int, int, int, int, int]]], axis: int, tiles: list[int]) -> bool:
    if axis not in (0, 1) or len(tiles) != 6 or len(set(tiles)) != 6 or grid <= 0:
        return False
    lo_i, hi_i = (1, 2) if axis == 0 else (3, 4)
    tops: list[int] = []
    bottoms: list[int] = []
    for t in tiles:
        rows = boxes.get(t)
        if not rows:
            return False
        for r in rows:
            if not (0 <= r[0] < grid and r[1] <= r[2] and r[3] <= r[4]):
                return False
            h = chord_floor_lean(1_000_000, grid, r[0])
            tops.append(r[hi_i] - h)
            bottoms.append(r[lo_i] + h)
    return max(tops) < min(bottoms)


def clean_pigeon_ok(
    grid: int,
    boxes: dict[int, list[tuple[int, int, int, int, int]]],
    axis: int,
    lines: list[int],
    tiles: list[int],
    split: list[Any],
) -> bool:
    if axis not in (0, 1) or grid <= 0 or len(set(tiles)) != len(tiles):
        return False
    lo_i, hi_i = (1, 2) if axis == 0 else (3, 4)

    def covered_open(v0: int, v1: int, h: int, ls: list[int]) -> bool:
        if h <= 0 or v0 > v1:
            return False
        reach: int | None = None
        for l_val in sorted(ls):
            if reach is None:
                if l_val - h < v0 < l_val + h:
                    reach = l_val + h
            elif l_val - h < reach:
                reach = max(reach, l_val + h)
        return reach is not None and reach > v1

    def tile_ok(t: int, ls: list[int], clip_a: int | None = None, clip_b: int | None = None) -> bool:
        rows = boxes.get(t)
        if not rows:
            return False
        for r in rows:
            if not (0 <= r[0] < grid and r[1] <= r[2] and r[3] <= r[4]):
                return False
            v0, v1 = r[lo_i], r[hi_i]
            if clip_a is not None and clip_b is not None:
                if v1 < clip_a or v0 > clip_b:
                    continue
                v0 = max(v0, clip_a)
                v1 = min(v1, clip_b)
            if not covered_open(v0, v1, chord_floor_lean(1_000_000, grid, r[0]), ls):
                return False
        return True

    if not split:
        return len(tiles) > 5 * len(lines) and all(tile_ok(t, lines) for t in tiles)

    j: int = int(split[0])
    pieces: list[tuple[int, int, list[int]]] = [(int(p[0]), int(p[1]), [int(v) for v in p[2]]) for p in split[1]]
    if j not in tiles or not pieces or j not in boxes or not boxes[j]:
        return False
    lo = min(r[lo_i] for r in boxes[j])
    hi = max(r[hi_i] for r in boxes[j])
    if pieces[0][0] > lo or pieces[-1][1] < hi:
        return False
    for idx, (a, b, ls) in enumerate(pieces):
        if a > b or not (1 <= len(ls) <= 6) or len(tiles) <= 5 * len(ls):
            return False
        if idx + 1 < len(pieces) and pieces[idx + 1][0] > b:
            return False
        if not all(tile_ok(t, ls) for t in tiles if t != j):
            return False
        if not tile_ok(j, ls, a, b):
            return False
    return True


def check_guard_controls_and_feasible_control(source_root: Path) -> dict[str, object]:
    """Synthetic positive/negative controls for bandOK and verify_pigeon + 25-box feasible control."""
    # Bin 0 of G=64 has chord_floor = 484611 (let's compute)
    h0 = chord_floor_lean(1_000_000, 64, 0)
    # 1. Band guard: 6 tiles with box [1_000_000, 1_000_000] on axis 0 -> max(hi - h) < min(lo + h)
    boxes_ok = {t: [(0, 1_000_000, 1_000_000, 1_000_000, 1_000_000)] for t in range(6)}
    assert clean_band_ok(64, boxes_ok, 0, list(range(6)))
    # Boundary tie: tile 0 at [0, 0], tile 1 at [2*h0, 2*h0] -> hi1 - h0 = h0 == lo0 + h0 = h0 -> REJECT
    boxes_tie = {
        0: [(0, 0, 0, 0, 0)],
        1: [(0, 2 * h0, 2 * h0, 0, 0)],
        2: [(0, h0, h0, 0, 0)],
        3: [(0, h0, h0, 0, 0)],
        4: [(0, h0, h0, 0, 0)],
        5: [(0, h0, h0, 0, 0)],
    }
    assert not clean_band_ok(64, boxes_tie, 0, list(range(6)))
    # Move tile 1 in by 1 grid unit (2*h0 - 1) -> ACCEPTED
    boxes_tie[1] = [(0, 2 * h0 - 1, 2 * h0 - 1, 0, 0)]
    assert clean_band_ok(64, boxes_tie, 0, list(range(6)))
    # Duplicate tile -> REJECTED
    assert not clean_band_ok(64, boxes_ok, 0, [0, 1, 2, 3, 4, 4])
    # Empty box list -> REJECTED
    boxes_empty = dict(boxes_ok)
    boxes_empty[5] = []
    assert not clean_band_ok(64, boxes_empty, 0, list(range(6)))

    # 2. Pigeonhole guard: 31 tiles, 6 lines spaced by 2*h0 - 1000 covering [500_000, 5_500_000]
    lines6 = [500_000 + k * 960_000 for k in range(6)]
    p_boxes = {t: [(0, 500_000, 5_300_000, 1_000_000, 1_000_000)] for t in range(31)}
    assert clean_pigeon_ok(64, p_boxes, 0, lines6, list(range(31)), [])
    # Only 30 tiles for 6 lines (30 <= 5*6) -> REJECTED
    assert not clean_pigeon_ok(64, p_boxes, 0, lines6, list(range(30)), [])
    # Touching open windows (gap 0 at boundary: l1 - h0 == l0 + h0) -> REJECTED
    lines_gap = [500_000 + k * (2 * h0) for k in range(6)]
    assert not clean_pigeon_ok(64, p_boxes, 0, lines_gap, list(range(31)), [])
    # Split pigeonhole: tile 30 split across two pieces [500_000, 2_900_000] and [2_900_000, 5_300_000]
    split_ok = [30, [[500_000, 2_900_000, lines6], [2_900_000, 5_300_000, lines6]]]
    assert clean_pigeon_ok(64, p_boxes, 0, lines6, list(range(31)), split_ok)
    # Split with 1-unit gap -> REJECTED
    split_gap = [30, [[500_000, 2_900_000, lines6], [2_900_001, 5_300_000, lines6]]]
    assert not clean_pigeon_ok(64, p_boxes, 0, lines6, list(range(31)), split_gap)
    # Split missing 1 unit at end -> REJECTED
    split_short = [30, [[500_000, 2_900_000, lines6], [2_900_000, 5_299_999, lines6]]]
    assert not clean_pigeon_ok(64, p_boxes, 0, lines6, list(range(31)), split_short)

    # 3. Verify the 25-box feasible control from tools/n31b.py
    marks_json = json.loads((source_root / "data" / "marks.json").read_text(encoding="utf-8"))["marks"]
    marks = [(Fraction(x), Fraction(y)) for x, y in marks_json]
    side_box = Fraction(11, 10)
    half_box = side_box / 2
    centers: list[tuple[Fraction, Fraction]] = []
    chosen_marks: list[int] = []
    for i in range(5):
        for j in range(5):
            cx = Fraction(3, 4) + i * side_box
            cy = Fraction(3, 4) + j * side_box
            # Open box of side 11/10 inside [0, 6]^2
            assert cx - half_box > 0 and cx + half_box < 6
            assert cy - half_box > 0 and cy + half_box < 6
            centers.append((cx, cy))
            dists = [max(abs(mx - cx), abs(my - cy)) for mx, my in marks]
            best_d = min(dists)
            assert best_d < Fraction(1, 2)
            chosen_marks.append(dists.index(best_d))
    assert len(set(chosen_marks)) == 25
    # Pairwise disjoint open boxes of side 11/10
    for a in range(25):
        for b in range(a + 1, 25):
            assert max(abs(centers[a][0] - centers[b][0]), abs(centers[a][1] - centers[b][1])) >= side_box
    # Verify exact-point boxes of these 25 tiles do NOT trigger band guard (at most 5 per line, need 6)
    ctrl_boxes = {
        m: [(0, int(c[0] * 1_000_000), int(c[0] * 1_000_000), int(c[1] * 1_000_000), int(c[1] * 1_000_000))]
        for m, c in zip(chosen_marks, centers, strict=True)
    }
    # Check max tiles stabbed by any single vertical/horizontal line at h0
    max_stab = [0, 0]
    for axis in (0, 1):
        lo_i = 1 if axis == 0 else 3
        coords = [ctrl_boxes[m][0][lo_i] for m in chosen_marks]
        for u in coords:
            cnt = sum(1 for v in coords if abs(v - u) < h0)
            max_stab[axis] = max(max_stab[axis], cnt)
    assert max(max_stab) == 5  # 5 < 6, cannot fire band guard

    return {
        "band_controls_passed": True,
        "pigeon_plain_and_split_controls_passed": True,
        "feasible_25_box_control_valid": True,
        "feasible_25_box_max_line_overlap": max_stab,
    }


def audit_class_1fffffcff_pigeon_leaves(source_root: Path) -> dict[str, object]:
    """Audit all 223 pigeonhole leaf definitions of class 1fffffcff in data/cases.json.xz."""
    raw = lzma.decompress((source_root / "data" / "cases.json.xz").read_bytes())
    needle = b'"1fffffcff":'
    pos = raw.index(needle) + len(needle)
    # Decode just this single class object (~400 KB) without parsing all 700 MB of cases.json.
    slice_str = raw[pos : pos + 2_000_000].decode("utf-8", errors="ignore")
    del raw
    entry, _ = json.JSONDecoder().raw_decode(slice_str)
    owned_mask = int("1fffffcff", 16)
    owned_set = {i for i in range(33) if (owned_mask >> i) & 1}
    assert len(owned_set) == 31 and owned_set == set(range(33)) - {8, 9}

    stack = [entry["tree"]]
    pigeon_count = 0
    plain_count = 0
    split_count = 0
    max_pieces = 0
    min_tiles = 999
    max_lines = 0
    axes_counts = {0: 0, 1: 0}

    while stack:
        cur = stack.pop()
        if "cut" in cur:
            stack.append(cur["children"][1])
            stack.append(cur["children"][0])
        elif "pigeon" in cur:
            pigeon_count += 1
            p = cur["pigeon"]
            # Format: [grid, settings, axis, lines, tiles, *split]
            grid, _settings, axis, lns, tiles, *split = p
            assert grid == 64 and axis in (0, 1)
            axes_counts[axis] += 1
            assert len(set(tiles)) == len(tiles) and set(tiles) <= owned_set
            min_tiles = min(min_tiles, len(tiles))
            if not split:
                plain_count += 1
                assert len(tiles) > 5 * len(lns)
                max_lines = max(max_lines, len(lns))
            else:
                split_count += 1
                j, pieces = split
                assert j in tiles and len(pieces) >= 1
                max_pieces = max(max_pieces, len(pieces))
                for idx, (a, b, ls) in enumerate(pieces):
                    assert a <= b and 1 <= len(ls) <= 6 and len(tiles) > 5 * len(ls)
                    max_lines = max(max_lines, len(ls))
                    if idx + 1 < len(pieces):
                        assert pieces[idx + 1][0] <= b

    assert pigeon_count == 223 and axes_counts == {0: 100, 1: 123}
    return {
        "class_mask": "1fffffcff",
        "pigeon_leaves_total": pigeon_count,
        "axes_counts": axes_counts,
        "plain_pigeon_leaves": plain_count,
        "split_pigeon_leaves": split_count,
        "max_split_pieces": max_pieces,
        "min_tiles_in_pigeon_leaf": min_tiles,
        "max_lines_in_pigeon_leaf": max_lines,
        "all_pigeon_leaves_structurally_sound": True,
    }


def main() -> int:
    t0 = time.perf_counter()
    source_root = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    res_cf = check_chord_floors()
    res_cls = check_lean_vs_csv_classes(source_root)
    res_ctrl = check_guard_controls_and_feasible_control(source_root)
    res_pig = audit_class_1fffffcff_pigeon_leaves(source_root)
    elapsed = time.perf_counter() - t0

    receipt = {
        "chord_floor_audit": res_cf,
        "lean_vs_csv_classes": res_cls,
        "guard_controls_and_feasible_control": res_ctrl,
        "class_1fffffcff_pigeon_audit": res_pig,
        "elapsed_seconds": round(elapsed, 2),
    }
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"CHORD_FLOOR_ALL_MATCH={res_cf['lean_equals_python_all_bins']} ({res_cf['bins_checked_64_and_128']} bins)")
    print(f"LEAN_VS_CSV_CLASSES={res_cls['all_273_classes_match_in_order']} (cuts={res_cls['mirror_cuts_matched']})")
    print(f"GUARD_CONTROLS=PASS feasible_max_stab={res_ctrl['feasible_25_box_max_line_overlap']}")
    print(
        f"PIGEON_1FFFFFCFF={res_pig['pigeon_leaves_total']} "
        f"(plain={res_pig['plain_pigeon_leaves']}, split={res_pig['split_pigeon_leaves']}, "
        f"max_pieces={res_pig['max_split_pieces']}) elapsed={elapsed:.2f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
