# Review Packet: Issue #1132, $s(31) = 6$ (Stage 4 Blind Review, 6 December 2026)

Programs and JSON receipts of blind Stage 4 review lane `r1132-1206` (bead `think-t2ex`)
for [`docs/project/reviews/review-2026-12-06-wlo2-1132-n31.md`](../../../../docs/project/reviews/review-2026-12-06-wlo2-1132-n31.md).
The subject is `wlo2`’s repository
[wlo2/s31-exact-proof](https://github.com/wlo2/s31-exact-proof) at commit
`c9e65f422b1a5fa7a9d2adcb4fe675d34d3ca5d9` (tag `claim-2026-12-03`).
Neither the source’s bulk archives (`data/cases.json.xz`, 22.8 MB; `data/parts.tar.xz`,
63.8 MB; release asset `n31_replay_out.zip`, 518 MB) nor the unlicensed upstream kernel
(`Mira-Cult/math@78bec6aa`, #1050) are retained here (OR-18).

## Programs

All four scripts use only the Python 3.14 standard library, import nothing from the
source or from this repository, and pass both `ruff check` and
`basedpyright -p packing/pyproject.toml` at zero findings.
The first three (`r1132_cover.py`, `r1132_table_and_fine.py`, `r1132_recount.py`) were
written from the mathematical specifications and data schemas before opening any source
program; `r1132_guards.py` was written after auditing `S31Guard.lean`, `S31Classes.lean`,
and `tools/n31b.py` to test cross-implementation equivalence, negative controls, and all
223 pigeonhole leaves of class `1fffffcff`.

| Program | What it checks |
| --- | --- |
| `r1132_cover.py` | Bentz’s 33-mark cover premise in exact rational arithmetic: near-axis horizontal-chord lemma on $t \in [0, 1/16]$ and exact rotated-frame sweep-line on $t \in [1/16, 5/12]$ for closed $[0, 6]^2$, plus 9 negative controls (shrunk side, enlarged board, 6 dropped marks, 1 shifted mark) |
| `r1132_table_and_fine.py` | Exact rational check of all 64 rows (V1 cores, V2 axes, central symmetry, hull normal form, 2,112 initial polygons) of `lean_cover/part2/initial-64`, plus exact rational verification of all 128 fine-stage rows of `docs/ENGINE_SPEC.md` §5.6 across four rounding/mid-frame variants and two negative controls |
| `r1132_recount.py` | Independent recount of all 33 marks, 528 vacant pairs, 273 mirror orbits (18 mirror-fixed; Burnside), all 17,959,567 nodes and 8,979,920 leaves of `data/cases.json.xz`, all 273 part-file SHA-256 digests and 8,979,920 rows of `data/parts.tar.xz` (including 1-to-1 preorder path bijection, owned tiles, guard `(axis, tiles)` matches, grid census), and bit-for-bit recomputation of `verdict_sha256` |
| `r1132_guards.py` | Exact equality of `chord_floor` (`n31b.py`) vs `chordFloor` (`S31Guard.lean`) on all 192 bins ($G = 64, 128$), exact coordinate bijection of all 273 `S31Classes.classList` entries with `data/classes.csv`, clean-room positive/negative controls on `verify_band`, `verify_pigeon`, and the 25-box feasible control, and structural audit of all 223 pigeonhole leaves of class `1fffffcff` |

## How to Run

Let `SRC` be a checkout of `wlo2/s31-exact-proof` at
`c9e65f422b1a5fa7a9d2adcb4fe675d34d3ca5d9`, `PY` be `packing/.venv/bin/python3`, and `P`
be this packet’s `programs/` directory:

```bash
$PY $P/r1132_cover.py $SRC out/cover_receipt.json
$PY $P/r1132_table_and_fine.py $SRC out/table_and_fine_receipt.json
$PY $P/r1132_guards.py $SRC out/guards_receipt.json
$PY $P/r1132_recount.py $SRC out/recount_receipt.json
```

## Receipts

| File in `out/` | Result | Wall time (s) |
| --- | --- | ---: |
| `cover_receipt.json` | `PROVED_FOR_CLOSED_0_6` ($t \in [0, 1/16]$) and `COVERED` ($t \in [1/16, 5/12]$, 23 bins, depth 6); 9 of 9 controls `UNCOVERED_POSE_FOUND` | 0.2 |
| `table_and_fine_receipt.json` | `initial-64`: `VALID_ALL_64_ROWS` (2,112 polygons, min V1 slack $0.0528$); fine 128 (§5.6): `VALID_ALL_128_ROWS` across 4 rounding variants (min V1 slack $18.0$, min V2 slack $2{,}157{,}340.74$); both controls rejected | 0.8 |
| `guards_receipt.json` | `chord_floor == chordFloor` on 192/192 bins; 273/273 Lean vs CSV class bijection (18 mirror cuts); band/pigeon/25-box controls passed; class `1fffffcff`: 223/223 pigeonhole leaves plain (`split = 0`), grid 64 | 5.3 |
| `recount_receipt.json` | 273 classes, 17,959,567 nodes, 8,979,920 leaves; all 273 part SHA-256s match; 1-to-1 preorder path bijection and guard `(axis, tiles)` match; `GUARD_GRIDS={64: 6667823, 128: 12912}`; `PIGEON_GRIDS={64: 223}`; `verdict_sha256` matches `127a5091…` | 473.1 |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
