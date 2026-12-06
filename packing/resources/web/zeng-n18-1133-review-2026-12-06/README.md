# Blind Stage 4 Review of jlevy/squares#1133: Programs and Receipts

Lane `r1133-1206` of the intake pass of 6 December 2026 (bead `think-ofho`). This packet
holds the clean-room verification programs, source file digest inventory, and receipts
for a blind Stage 4 mathematical and computational review of `zengxiaohan66-ui`'s
conditional branch exclusion at $n = 18$, side $L = 4.82287$ with transverse B/C
separation. The review itself is
`docs/project/reviews/review-2026-12-06-zeng-1133-n18-bc.md`.

The source is read strictly as data at
[zengxiaohan33/n18-bc-transverse-exclusion `ac1d077c`](https://github.com/zengxiaohan33/n18-bc-transverse-exclusion/tree/ac1d077c530503332dbf0d5f7151b00cf8d03992);
`programs/source-files.sha256` records the SHA-256 digests of all 39 tracked files. The
source states no licence, so none of its files is copied here.

## Programs

Every program is this lane's own, imports nothing from the source or from this
repository, passes `ruff check` and `basedpyright` at zero findings against
`packing/pyproject.toml`, and runs under the project interpreter (`packing/.venv/bin/python3`,
CPython 3.14.7) with NumPy 2.5.2 and SciPy 1.17.1 (HiGHS).

| Program | Reads | Decides |
| --- | --- | --- |
| `r1133_witness_exact.py` | the source's `replay/n18_bc_transverse_witness_BC.json` | exact rational verification of the 16-square witness (unit edges, walls, 120 disjoint pairs, 14 strict interior marks, B/C boxes and clockwise angles, transverse B/C clearance) plus 5 mutated negative controls |
| `r1133_bounds_audit.py` | nothing | exact-rational and grid audit of every geometric lemma and conservative rounding bound in `PROOF.md` (forced rectangles, clean-room polygon clipping for surviving bands, dense verification of D's 4 pruned bands, inscribed core containment, chord relaxation, arc-triangle enclosure) |
| `r1133_milp_verify.py` (SciPy HiGHS) | nothing | clean-room continuous-coordinate MILP verification (with $+10^{-5}$ outward relaxation on every inequality) of 17-square `BCD`, 18-square `ABCD` (full and 4 B/C bisected splits), 17-square `ABC` (exhaustive 19-leaf adaptive angle partition with exact 100% volume coverage), and feasible negative controls |
| `r1133_search.py` (NumPy, SciPy) | nothing | independent multi-start continuous counterexample search (`L-BFGS-B` + `Powell` polish, exact SAT evaluation) on `BC` (positive control), `ABC`, `BCD`, and `ABCD` |

## Reproduction Commands

From a local clone of `zengxiaohan33/n18-bc-transverse-exclusion` at commit
`ac1d077c530503332dbf0d5f7151b00cf8d03992` (path `$SRC`), using the repository's
Python 3.14 interpreter (`$PY = packing/.venv/bin/python3`):

```sh
$PY programs/r1133_witness_exact.py \
    --witness "$SRC/replay/n18_bc_transverse_witness_BC.json" \
    --out out/witness_exact.json

$PY programs/r1133_bounds_audit.py --out out/bounds_audit.json

$PY programs/r1133_milp_verify.py --out out/milp_verify.json --workers 4 --time-limit 45

$PY programs/r1133_search.py --out out/search.json --starts 80
```

## Receipts

- `out/witness_exact.json`: `valid = true`, `all_controls_rejected = true` (5/5),
  B transverse gap `0.1321051914`, C transverse gap `0.1176114395`, minimum pair gap
  `0.13095665` (`F9`–`B`), minimum box margin `6e-16` (`B` lower x-edge).
- `out/bounds_audit.json`: all checks pass; surviving bands at step `0.02` match
  `{A: 21, B: 21, C: 21, D: 17}`; 0 violations across 19,404 continuous samples in D's
  4 pruned bands, 9,471 chord checks, and 231 arc-enclosure checks.
- `out/milp_verify.json`: `BCD` `INFEASIBLE` (6.18 s), `ABCD` full `INFEASIBLE`
  (11.19 s), all 4 `ABCD` splits `INFEASIBLE` (6.90–9.19 s), `ABC` 19-leaf exhaustive
  partition `all_infeasible = true` (`exact_volume_match = true`, 0 unresolved).
  Negative controls `ctrl_BC_16_feasible` (4.16 s), `ctrl_ABC_relaxed_side_4_95`
  (36.92 s), and `ctrl_BCD_relaxed_side_4_95` (7.74 s) all return `FEASIBLE`. Two extra
  4-tile controls (`ctrl_ABCD_relaxed_side_5_10` and `ctrl_ABCD_no_transverse_4_95`)
  reached the 45 s per-run cap (`TIME_LIMIT`).
- `out/search.json`: positive control `BC` finds 7/30 feasible packings (`best_min_gap = +0.006351`);
  adversarial searches find 0/80 feasible for `ABC` (`-0.007388`), 0/80 for `BCD`
  (`-0.006711`), and 0/80 for `ABCD` (`-0.053848`).
