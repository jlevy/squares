"""Write one selector table of issue 1550 in the JSON form that r1537_cover and r1550_claim read.

    python3 -I r1550_convert.py TABLE.dat OUT.json [--side-num N] [--theta-exact]

Written for the stage 4 review of issue 1550. The author's text table is

    SIDE U nh ns W / heights / piece ends / rows / rows of "line piece weight f[14]" / n tn td

A row "line piece w f" becomes the segment with height heights[line], interval
[ends[piece], ends[piece + 1]], weight w / W per unit of length, and the fourteen
shift values f[0..6] at the vectors (8,1), (4,1), (2,1), (1,1), (1,2), (1,4), (1,8)
and f[7..13] at (-8,1), ..., (-1,8), in units of 1/128. That reading is the one the
author's verify.cpp makes (F[0] at the vectors (a, b), F[1] at (-a, b)) and the one
his own converter for the table of 58 makes (s58_proof/second_check/convert.cjs,
read and not run).

The threshold. r1537_cover reads a threshold whose numerator and denominator are
below 2^20, and the tables state theirs over 10^9. By default the threshold tn/td of
the table is therefore replaced by the least fraction p/q >= tn/td with q < 2^20 (its
upper neighbour in the Farey sequence of that order), which exceeds the stated
threshold by less than 5e-12 for each of the 15 tables and can only make coverage harder to prove: a table
that covers at the raised threshold covers at the stated one. The converter prints
both and the difference. The mass inequality at the stated threshold is decided by
r1550_mass.py, not by the checker that reads this file. With --theta-exact the
stated threshold is written unchanged (for r1550_claim, which reads any integers).
With --theta NUM DEN a threshold of the caller's choice is written (for probes).

--side-num N writes the side N/U in place of the table's, with the rows unchanged
(for the controls that raise the side).
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction

sys.path.insert(0, __import__("os").path.dirname(__file__))
from r1550_mass import facts, read  # noqa: E402


def upper_neighbour(tn: int, td: int, order: int) -> tuple[int, int]:
    """The least fraction p/q >= tn/td with 0 < q <= order."""
    x = Fraction(tn, td)
    f = x.limit_denominator(order)
    if f >= x:
        return f.numerator, f.denominator
    a, b = f.numerator, f.denominator  # a/b < x is the nearest fraction; its successor in the Farey sequence is the answer
    d0 = (-pow(a, -1, b)) % b if b > 1 else 0
    d = d0 + b * ((order - d0) // b)
    c = (a * d + 1) // b
    assert b * c - a * d == 1 and 0 < d <= order and Fraction(c, d) >= x
    # no fraction of that order lies strictly between a/b and c/d, and a/b < x <= c/d
    return c, d


def convert(t: dict, side_num: int | None = None, theta_exact: bool = False, theta: tuple[int, int] | None = None) -> dict:
    u, wden = t["u"], t["wden"]
    heights, ends = t["heights"], t["ends"]
    tn, td = t["tn"], t["td"]
    if theta is not None:
        tn, td = theta
    elif not theta_exact:
        tn, td = upper_neighbour(tn, td, (1 << 20) - 1)
    segs = []
    for line, piece, w, f in t["rows"]:
        segs.append(
            {
                "h_num": heights[line],
                "a_num": ends[piece],
                "b_num": ends[piece + 1],
                "f_pos": list(f[:7]),
                "f_neg": list(f[7:]),
                "weight_num": w,
            }
        )
    return {
        "schema": "r1550.selector-table.v1",
        "n": t["n"],
        "side_num": t["side"] if side_num is None else side_num,
        "side_den": u,
        "threshold_num": tn,
        "threshold_den": td,
        "coord_denom": u,
        "weight_denom": wden,
        "shift_denom": 128,
        "segments": segs,
    }


def main(argv: list[str]) -> int:
    side_num = None
    theta_exact = False
    theta = None
    pos = []
    i = 0
    while i < len(argv):
        if argv[i] == "--side-num":
            side_num = int(argv[i + 1])
            i += 2
        elif argv[i] == "--theta-exact":
            theta_exact = True
            i += 1
        elif argv[i] == "--theta":
            theta = (int(argv[i + 1]), int(argv[i + 2]))
            i += 3
        else:
            pos.append(argv[i])
            i += 1
    try:
        t = read(pos[0])
        problems = facts(t)["problems"]
        if problems:
            raise ValueError("; ".join(problems))
    except (ValueError, IndexError) as e:
        print(f"REFUSED when read: {str(e).rsplit('/', 1)[-1] or type(e).__name__}")
        return 1
    w = convert(t, side_num, theta_exact, theta)
    with open(pos[1], "w") as fh:
        json.dump(w, fh, indent=0)
        fh.write("\n")
    print(
        f"n={w['n']} side={w['side_num']}/{w['side_den']} rows={len(w['segments'])} "
        f"threshold written {w['threshold_num']}/{w['threshold_den']} = {w['threshold_num'] / w['threshold_den']:.12f} "
        f"(stated {t['tn']}/{t['td']} = {t['tn'] / t['td']:.12f}; written minus stated "
        f"{float(Fraction(w['threshold_num'], w['threshold_den']) - Fraction(t['tn'], t['td'])):.3e})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
