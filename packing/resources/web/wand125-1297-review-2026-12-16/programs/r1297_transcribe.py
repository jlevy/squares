"""Transcription of the reviewed source's constants for R1 and R2 of lane r1297.

Written after the freeze, once the source had been read; the frozen checkers read its
output and nothing else of the source. Every expression below is typed by hand from the
pinned commit `e2c24cab` of `wand125/square-packing`, folder
`lean/n11-four-sections/Kit/src`, and the line it comes from is named beside it. Nothing
of the source is read at run time.

- `ElevenPose.lean` lines 7-12: `poly`, `Root` (the interval `0.3657693 < p <
  0.3657694`) and `side p = (4 + 6p)/(1 + 2p - p^2)`.
- `ElevenPose.lean` lines 76: `Root.data` sets `c = (1 - p^2)/(1 + p^2)`,
  `s = 2p/(1 + p^2)`, `L = side p`, `Y = 2p/(1 - p^2)`, which is `s/c`.
- `ElevenPose.lean` lines 106-107 and 163-174: `upright x y` is the tile of centre
  `(x, y)` and axis `(1, 0)`; `tilted u v` the tile of centre `(c u - s v, s u + c v)` and
  axis `(c, s)`; `u`, `v`, `z`, `k`, `Dm`; and the eleven tiles of `pose`.
- `BridgeSymm.lean` lines 8 and 53-58: `turn L A = (L - A.y, A.x, A.c, A.s)`, `go L k`
  its `k`-fold iterate, `act L k b` followed by `Mark.sw` when `b` is true.
- `ElevenSymm.lean` line 116: `sw a = (a.y, a.x, a.c, -a.s)`.

Usage: `python3 r1297_transcribe.py OUT_DIRECTORY` writes `source-endpoint.json`,
`source-endpoint-mutant.json`, `source-layouts.json` and `source-layouts-mutant.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

POLY = [5, -10, -2, 14, 12, -6, 2, 2, -1]
ROOT_INTERVAL = ["3657693/10000000", "3657694/10000000"]

U = "(3/2+2*s)"
V = "(c*(T-1)-s-1/2)"
Z = "(2*c-3/2)"
K = "(c*(T-1)+s*(s/c)-1/2)"
DM = "(c+s+1/2)"

Tile = tuple[str, str, str, str]


def upright(x: str, y: str) -> Tile:
    return (x, y, "1", "0")


def tilted(u: str, v: str) -> Tile:
    return (f"(c*{u}-s*{v})", f"(s*{u}+c*{v})", "c", "s")


POSE: list[Tile] = [
    upright("1/2", "(T-1/2)"),
    upright("1/2", "1/2"),
    upright("(T-1/2)", "(s/c+1/2)"),
    upright("(T-3/2)", "(T-1/2)"),
    upright("(T-1/2)", "(T-1/2)"),
    upright("(T-1/2)", "(T-3/2)"),
    tilted(U, V),
    tilted(f"({U}+c-s)", f"({V}-1)"),
    tilted(f"({U}-1)", f"({Z}+1)"),
    tilted(DM, Z),
    tilted(K, f"({Z}-1)"),
]


def turn(tile: Tile) -> Tile:
    x, y, c, s = tile
    return (f"(T-{y})", x, c, s)


def sw(tile: Tile) -> Tile:
    x, y, c, s = tile
    return (y, x, c, f"(-{s})")


def act(k: int, tile: Tile, *, b: bool) -> Tile:
    for _ in range(k):
        tile = turn(tile)
    return sw(tile) if b else tile


def layouts() -> list[list[dict[str, list[str]]]]:
    return [
        [
            {"centre": [x, y], "axis": [c, s]}
            for x, y, c, s in (act(k, tile, b=b) for tile in POSE)
        ]
        for k in range(4)
        for b in (False, True)
    ]


def main(argv: list[str]) -> int:
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    endpoint = {
        "id": "S11.Trial.Eleven: side p at the root of poly in (0.3657693, 0.3657694)",
        "kind": "rational-function",
        "gen_coeffs": POLY,
        "gen_interval": ROOT_INTERVAL,
        "num": "4 + 6*g",
        "den": "1 + 2*g - g**2",
        "expect": True,
    }
    mutant = {**endpoint, "id": "K1: numerator 4 + 6p changed to 4 + 7p", "num": "4 + 7*g"}
    mutant["expect"] = False
    moved = layouts()
    tile = moved[3][8]
    tile["centre"][0] = f"({tile['centre'][0]}+1/1000000000)"
    for name, value in (
        ("source-endpoint.json", [endpoint]),
        ("source-endpoint-mutant.json", [mutant]),
        ("source-layouts.json", layouts()),
        ("source-layouts-mutant.json", moved),
    ):
        (out / name).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
