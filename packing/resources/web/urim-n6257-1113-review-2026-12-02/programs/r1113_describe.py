"""Lane r1113: describe a certificate as a two-band L packing. Decides no bound.

Written after the checker's freeze. Given K and the two band widths, it reads the file's
squares as a grid, a tilted band on the right, a tilted band on top and upright squares at
the four band ends, and reports whether every square is where that reading puts it, with
the bands' parameters in the terms of this repository's filled-end lemma
(docs/project/research/research-2026-11-01-filled-end-lemma.md): W = b c + s,
h = b s + c, p = 1/c, the rows R, the free length F, the lift y, and at each end the
upright squares per level beside the most the lemma allows, floor(W - a_i) with
a_i = max(0, s + (i + 1 - y) c / s).

    python -I -B r1113_describe.py CERT K BV BH OUT.json
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader

HALF = Q(1, 2)


def floor(value: Q) -> int:
    return value.numerator // value.denominator


def lemma_layers(width_across: Q, c: Q, s: Q, lift: Q) -> list[int]:
    out, level = [], 0
    while True:
        a = max(Q(0), s + (level + 1 - lift) * c / s)
        m = floor(width_across - a)
        if m <= 0:
            return out
        out.append(m)
        level += 1


def band(name: str, tilted: list[tuple[Q, Q]], upright: list[tuple[Q, Q]], width: int, t: Q, length: Q) -> dict:
    """A band in its own frame: tilted and upright centres as (X, Y), X across, Y along."""
    c, s = reader.direction(t)
    w, deep, pitch = width * c + s, width * s + c, 1 / c
    rows, rest = divmod(len(tilted), width)
    first_y = min(y for _, y in tilted)
    lift = first_y - (HALF * s + HALF * c)
    expected = {(s + (i + HALF) * c - HALF * s, lift + j * pitch + (i + HALF) * s + HALF * c) for j in range(rows) for i in range(width)}
    free = length - (rows - 1) * pitch - deep
    most_rows = floor((length - deep) / pitch) + 1
    near = sorted((y, x) for x, y in upright if y < length / 2)
    far = sorted((length - y, w - x) for x, y in upright if y >= length / 2)

    def levels(items: list[tuple[Q, Q]]) -> tuple[list[int], bool]:
        counts: dict[Q, list[Q]] = {}
        for y, x in items:
            counts.setdefault(y, []).append(x)
        ordered = sorted(counts)
        placed = ordered == [k + HALF for k in range(len(ordered))] and all(
            sorted(xs) == [w - len(xs) + q + HALF for q in range(len(xs))] for xs in counts.values()
        )
        return [len(counts[y]) for y in ordered], placed

    near_counts, near_placed = levels(near)
    far_counts, far_placed = levels(far)
    return {
        "band": name,
        "width": width,
        "t": str(t),
        "t_display": reader.decimal(t, 15),
        "tan_theta_display": reader.decimal(s / c, 12),
        "tilted_squares": len(tilted),
        "rows": rows,
        "rows_are_whole": rest == 0,
        "every_tilted_square_on_the_row_lattice": set(tilted) == expected,
        "most_rows_the_length_holds": most_rows,
        "W_display": reader.decimal(w, 15),
        "pitch_display": reader.decimal(pitch, 15),
        "row_height_display": reader.decimal(deep, 15),
        "length_display": reader.decimal(length, 15),
        "free_length": str(free),
        "free_length_display": reader.decimal(free, 15),
        "lift": str(lift),
        "lift_display": reader.decimal(lift, 15),
        "far_lift_display": reader.decimal(free - lift, 15),
        "lift_within_free_length": 0 <= lift <= free,
        "near_end_upright_by_level": near_counts,
        "far_end_upright_by_level": far_counts,
        "upright_placed_as_the_lemma_places_them": near_placed and far_placed,
        "lemma_most_near": lemma_layers(w, c, s, lift),
        "lemma_most_far": lemma_layers(w, c, s, free - lift),
        "upright_squares": len(upright),
        "_w": w,
    }


def main(argv: list[str]) -> int:
    path, k, bv, bh, out = argv[1], int(argv[2]), int(argv[3]), int(argv[4]), argv[5]
    cert = reader.read_path(path)
    side = cert.side
    gx, gy = k - bv, k - bh
    grid, v_tilt, h_tilt, v_up, h_up, other = [], [], [], [], [], []
    tilts_v, tilts_h = set(), set()
    for index, sq in enumerate(cert.squares, 1):
        if sq.t == 0 and sq.x < gx and sq.y < gy:
            grid.append((sq.x, sq.y))
        elif sq.t > 0 and sq.x > gx:
            v_tilt.append((sq.x - gx, sq.y))
            tilts_v.add(sq.t)
        elif sq.t < 0 and sq.y > gy and sq.x < gx:
            h_tilt.append((sq.y - gy, sq.x))
            tilts_h.add(-sq.t)
        elif sq.t == 0 and sq.x > gx:
            v_up.append((sq.x - gx, sq.y))
        elif sq.t == 0 and sq.y > gy:
            h_up.append((sq.y - gy, sq.x))
        else:
            other.append(index)
    grid_whole = sorted(grid) == sorted((i + HALF, j + HALF) for i in range(gx) for j in range(gy))
    one_tilt_each = len(tilts_v) == 1 and len(tilts_h) == 1
    receipt: dict = {
        "program": "r1113_describe.py",
        "certificate_sha256": cert.sha256,
        "n": cert.n,
        "side_display": reader.decimal(side, 30),
        "K": k,
        "grid": {"columns": gx, "rows": gy, "squares": len(grid), "exactly_the_unit_grid": grid_whole},
        "squares_outside_the_reading": other,
        "one_tilt_in_each_band": one_tilt_each,
    }
    if one_tilt_each and not other:
        v = band("V (right)", v_tilt, v_up, bv, next(iter(tilts_v)), side)
        h = band("H (top)", h_tilt, h_up, bh, next(iter(tilts_h)), Q(gx))
        slack_v = side - (gx + v.pop("_w"))
        slack_h = side - (gy + h.pop("_w"))
        receipt["bands"] = [v, h]
        receipt["fit"] = {
            "side_less_K_minus_bV_plus_WV": str(slack_v),
            "V_display": reader.scientific(slack_v),
            "side_less_K_minus_bH_plus_WH": str(slack_h),
            "H_display": reader.scientific(slack_h),
        }
        receipt["count"] = {
            "grid": len(grid),
            "V_rows": len(v_tilt),
            "H_rows": len(h_tilt),
            "V_upright": len(v_up),
            "H_upright": len(h_up),
            "total": len(grid) + len(v_tilt) + len(h_tilt) + len(v_up) + len(h_up),
        }
        receipt["is_a_two_band_packing_as_read"] = bool(
            grid_whole
            and all(b["rows_are_whole"] and b["every_tilted_square_on_the_row_lattice"] and b["upright_placed_as_the_lemma_places_them"] and b["lift_within_free_length"] for b in (v, h))
        )
        receipt["end_layers_are_the_lemma's_most"] = all(
            b["near_end_upright_by_level"] == b["lemma_most_near"] and b["far_end_upright_by_level"] == b["lemma_most_far"] for b in (v, h)
        )
        receipt["parameters_as_a_filled_end_row"] = {
            "n": cert.n,
            "K": k,
            "side_exact": str(side),
            "bV": bv,
            "tV": v["t"],
            "yV": v["lift"],
            "bH": bh,
            "tH": h["t"],
            "yH": h["lift"],
        }
    with open(out, "w", encoding="ascii") as stream:
        json.dump(receipt, stream, indent=1)
        stream.write("\n")
    print(json.dumps({key: receipt.get(key) for key in ("n", "grid", "count", "fit", "is_a_two_band_packing_as_read", "end_layers_are_the_lemma's_most")}, indent=1))
    for b in receipt.get("bands", []):
        print({key: b[key] for key in ("band", "width", "t_display", "rows", "most_rows_the_length_holds", "free_length_display", "lift_display", "near_end_upright_by_level", "far_end_upright_by_level", "lemma_most_near", "lemma_most_far")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
