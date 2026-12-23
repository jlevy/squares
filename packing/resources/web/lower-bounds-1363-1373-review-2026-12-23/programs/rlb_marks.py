"""Mark files for the clean-room programs of review lane lane-rlb.

``a`` writes the 32 marks of issue 1363 as transcribed by the reviewer from the table of
section 1 of ``S29-5849-Fast.tex`` (pairs ``(x, h)``; all distinct points
``(+-x, +-(H - h))`` with ``H = 2924500`` millionths). ``kim CERT.json`` converts one
certificate of issue 1373, checking that its ``marks`` list is what its ``rows_half``
table generates. Marks are written in ascending ``(y, x)`` order, which is the index
order every clean-room program uses. Standard library only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

A_SIDE = 5_849_000
A_TABLE = [
    (0, 952739),
    (941624, 933251),
    (1924502, 911432),
    (499999, 1818762),
    (1452390, 1792969),
    (2392013, 1795400),
    (0, 2684786),
    (999998, 2684786),
    (1924502, 2674506),
]


def ordered(points: set[tuple[int, int]]) -> list[list[int]]:
    return [[x, y] for x, y in sorted(points, key=lambda p: (p[1], p[0]))]


def marks_a() -> dict[str, object]:
    half = A_SIDE // 2
    pts = {(sx * x, sy * (half - h)) for x, h in A_TABLE for sx in (1, -1) for sy in (1, -1)}
    if len(pts) != 32:
        raise SystemExit("claim A: not 32 marks")
    return {"claim": "A", "n": 29, "side_millionths": A_SIDE, "bound": "5849/1000", "marks": ordered(pts)}


def marks_kim(path: Path) -> dict[str, object]:
    cert = json.loads(path.read_text(encoding="utf-8"))
    side = int(cert["L_millionths"])
    if side % 2 or int(cert["U"]) != 1_000_000:
        raise SystemExit("unexpected units")
    half = side // 2
    pts = {(int(x), int(y)) for x, y in cert["marks"]}
    if len(pts) != int(cert["M"]) or len(cert["marks"]) != int(cert["M"]):
        raise SystemExit("mark count differs from M")
    rows = cert["rows_half"]
    lens = cert["row_lens"]
    gen: set[tuple[int, int]] = set()
    for row in rows:
        for x, h in row:
            for sx in (1, -1):
                gen.add((sx * int(x), int(h) - half))
                if len(rows) < len(lens):
                    gen.add((sx * int(x), half - int(h)))
    n = int(cert["target_n"])
    return {
        "claim": f"B{n}",
        "n": n,
        "side_millionths": side,
        "bound_millionths": side - 200,
        "u": int(cert["u_miss"]),
        "rows_half_generates_marks": gen == pts,
        "row_lens": lens,
        "marks": ordered(pts),
    }


def main() -> int:
    if sys.argv[1] == "a":
        data = marks_a()
    else:
        data = marks_kim(Path(sys.argv[2]))
    Path(sys.argv[-1]).write_text(json.dumps(data) + "\n", encoding="utf-8")
    print({k: v for k, v in data.items() if k != "marks"}, len(data["marks"]))  # type: ignore[arg-type]
    return 0


if __name__ == "__main__":
    sys.exit(main())
