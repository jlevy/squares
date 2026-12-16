"""Driver over the 1246 packet's first-party clean-room decider (review of issue 1286).

Written before either attachment of issue 1286 was downloaded. It adds no decision logic:
it loads `r1246_exact.py`, `r1246_decide_core.py`, `r1246_decide_core_v2.py` and
`r1246_decide_core_v2.c` from the 1246 review packet, checks their SHA-256 against that
packet's frozen digests, and calls the unchanged worker `_worker_v2` on a chosen list of
intervals of t = tan(theta/2). Those programs were written by another review lane of this
repository, blind to de Winter's `quick.cpp` and `coverage.cpp`; this lane has not read
those two files either at the time of writing.

Two modes:

- `unit`: every unit square in the concentric board of side L, t in [t_lo, 83/200].
- `shrunk`: the field scaled by 1/r about its centre (r = 1 - 2^-bits) on the board of
  side (L - 1 + r)/r. A unit square at angle theta inside that board, scaled back by r,
  is a square of side r whose centre c satisfies |c| <= L/2 - 1/2 + r/2 - r h(theta), and
  L/2 - h(theta) <= L/2 - 1/2 + r/2 - r h(theta) because h >= 1/2. So this mode decides
  at least the statement "every unit square in B(L) has its concentric r-square capturing
  one" on the same t range.

The intervals are doubling from t_lo up to 83/25600 and then of width 83/25600 up to
83/200, which is above sqrt 2 - 1. The band [0, t_lo] is `r1286_axis.py`'s.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1286_field import field_from_doc, parse_field, read_field_bytes

DIGESTS = {
    "r1246_exact.py": "86624810e364b6790c3564bd160a435791cd125b8a40071ac56c513bef1077f4",
    "r1246_decide_core.py": "6d1d0e1c7aabbfe02d8a4e611da1d3b1bc267cc65511836a423f7e47743a3583",
    "r1246_decide_core.c": "31bde5884c748faba269c5017c7a0586992feb77342b8abe7cef4d9fecbd2a7c",
    "r1246_decide_core_v2.py": "83b567128508993e2d57ae2eb5a1f0b68033632dd4cff2371df8e435bfff7cdd",
    "r1246_decide_core_v2.c": "b2bcfa9852c415f9b87e9cad20c672851c3d2fe10160673a8988b876b33accc4",
}


def intervals(t_lo: Fraction) -> list[tuple[Fraction, Fraction]]:
    step = Fraction(83, 25600)
    out: list[tuple[Fraction, Fraction]] = []
    a = t_lo
    while a * 2 < step:
        out.append((a, a * 2))
        a *= 2
    out.append((a, step))
    for k in range(1, 128):
        out.append((step * k, step * (k + 1)))
    assert out[0][0] == t_lo and out[-1][1] == Fraction(83, 200)
    assert all(p[1] == q[0] for p, q in zip(out, out[1:], strict=False))
    assert (1 + out[-1][1]) ** 2 > 2
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--packet-1246", type=Path, required=True)
    ap.add_argument("--zip", type=Path)
    ap.add_argument("--member")
    ap.add_argument("--path", type=Path)
    ap.add_argument("--side", required=True)
    ap.add_argument("--mode", choices=["unit", "shrunk"], required=True)
    ap.add_argument("--shrink-bits", type=int, default=28)
    ap.add_argument("--t-lo", default="1/2500000")
    ap.add_argument("--mass-factor", default="1")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--root-depth", type=int, default=14)
    ap.add_argument("--child-depth", type=int, default=6)
    ap.add_argument("--max-ang-splits", type=int, default=14)
    ap.add_argument("--build-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    progs = args.packet_1246 / "programs"
    for name, want in DIGESTS.items():
        got = hashlib.sha256((progs / name).read_bytes()).hexdigest()
        if got != want:
            raise SystemExit(f"digest mismatch for {name}")
    sys.path.insert(0, str(progs))
    import r1246_decide_core as core  # noqa: PLC0415
    import r1246_decide_core_v2 as v2  # noqa: PLC0415
    import r1246_exact as ex  # noqa: PLC0415

    t0 = time.monotonic()
    side = Fraction(args.side)
    field = field_from_doc(parse_field(read_field_bytes(args.zip, args.member, args.path)))
    factor = Fraction(args.mass_factor)
    scale = Fraction(1)
    board = side
    if args.mode == "shrunk":
        r = 1 - Fraction(1, 2**args.shrink_bits)
        scale = 1 / r
        board = (side - 1 + r) / r
    rows = tuple(
        ex.RectRow(x0 * scale, y0 * scale, x1 * scale, y1 * scale, m * factor)
        for x0, y0, x1, y1, m in field.rows
    )
    spec = ex.FieldSpec(n=field.n, side=board, frame=field.frame * scale, rows=rows)
    prem = ex.check_field_premises(spec)
    if not prem["ok"]:
        raise SystemExit(f"premises: {prem['errors'][:5]}")
    encoded = core.encode_rects(prem["rects"])
    encoded.sort(key=lambda row: row[4])
    max_rect_w = max(row[6] - row[4] for row in encoded)
    lib = v2.compile_core_v2(args.build_dir)
    ivs = intervals(Fraction(args.t_lo))
    chunks: list[list[tuple[int, int, int, int]]] = [[] for _ in range(args.workers)]
    for idx, (a, b) in enumerate(ivs):
        chunks[idx % args.workers].append((a.numerator, a.denominator, b.numerator, b.denominator))
    jobs = [
        (
            str(lib), encoded, max_rect_w, board.numerator, board.denominator, ch,
            args.root_depth, args.child_depth, args.max_ang_splits,
        )
        for ch in chunks
    ]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(v2._worker_v2, jobs))
    ok = all(res["ok"] for res in results)
    out: dict[str, Any] = {
        "mode": args.mode,
        "side": str(side),
        "board_decided": str(board),
        "mass_factor": str(factor),
        "t_range": [args.t_lo, "83/200"],
        "intervals": len(ivs),
        "board_rects": prem["board_rects"],
        "status": "DECIDED" if ok else "NOT_DECIDED",
        "nodes": sum(res["nodes"] for res in results),
        "leaves": sum(res["leaves"] for res in results),
        "ang_splits": sum(res["ang_splits"] for res in results),
        "least_accepted_int": min((res["least_accepted"] for res in results if res["ok"]), default=None),
        "mass_scale": core.MASS_SCALE,
        "failures": [res for res in results if not res["ok"]][:4],
        "wall_seconds": round(time.monotonic() - t0, 1),
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
