# Blind Stage 4 Review of jlevy/squares#1131: Programs and Receipts

Lane `r1131-1206` of the intake pass of 6 December 2026 (bead `think-3huz`). This packet
holds the clean-room audit programs and JSON receipts for the stage 4 mathematical review
of `zengxiaohan66-ui`’s conditional case-exclusion claim at $n = 18$: any packing of 18
unit squares in a square of side $L = 60286/12500 = 4.82288$ requires at least four
tilted squares. The review itself is
[`docs/project/reviews/review-2026-12-06-zeng-1131-n18-four-tilted.md`](../../../../docs/project/reviews/review-2026-12-06-zeng-1131-n18-four-tilted.md).

The source is read as data from
[zengxiaohan33/n18-at-least-four-tilted](https://github.com/zengxiaohan33/n18-at-least-four-tilted/tree/a0b24b275c08f97933ad5fca8af9ec82302e640a)
at commit `a0b24b275c08f97933ad5fca8af9ec82302e640a`. Because the source carries no
licence, none of its files is copied into this packet. Complete file digests and ZIP
integrity checks are recorded in `out/inventory-and-cover.json`.

## Programs

All programs are clean-room implementations that import nothing from the source
repository and run under the project interpreter (`packing/.venv/bin/python3`, CPython
3.14.7, NumPy 2.5.2, SciPy 1.17.1 HiGHS; `ortools` is not installed).

| Program | Reads | Purpose | Receipt |
| --- | --- | --- | --- |
| `programs/r1131_audit_inventory.py` | source repo, `SHA256SUMS`, replay ZIP, stage JSONLs | Verifies SHA-256 digests, ZIP parity, licence absence, 4,900 $\to$ 241 $\to$ 161 symmetry census, and exact 574-leaf cover | `out/inventory-and-cover.json` |
| `programs/r1131_audit_geometry.py` | nothing | Exact-rational checks of interior marks, full-line clearance $\rho(w)$, wall exclusion + $L = 4.9$ control, band/core inclusion, arc enclosure, `disk_axes`, `pair_support`, `shared_lines`, and rounding | `out/geometry-audit.json` |
| `programs/r1131_mutations.py` | `n18_wide_exact.py`, `n18_wide_support_check.py`, `n18-14flat-wide-exact.json` | Runs the two standard-library witness verifiers normally, under `python -O`, and on overlap and shrunk-side mutants; audits `__debug__` guards in `n18_fifteen_audit.py` and `n18_fifteen_controls.py` | `out/source-script-checks.json` |
| `programs/r1131_search.py` | `n18-14flat-wide-exact.json` (as control & perturbation seed) | 600-start two-phase SLP search for 15-flat + 3-tilted packings at $n = 18$ | `out/counterexample-search.json` |
| `programs/r1131_verify_best_15flat.py` | `out/counterexample-search.json` | Exact rational SAT verification of a slightly dilated best 15-flat + 3-tilted packing ($243853/50000 = 4.87706$) | `out/best-15flat-exact.json` |
| `programs/r1131_highs_milp.py` | `n18_fifteen_verified.jsonl` | Clean-room SciPy HiGHS sparse MILP builder and 32-leaf pilot + initial controls | `out/highs-pilot.json` |
| `programs/r1131_highs_split.py` | `n18_fifteen_verified.jsonl` | Fixed-pose HiGHS MILP solver for pose-split leaves and 20-leaf `pair` benchmark + sharp controls | `out/highs-pair-test.json` |
| `programs/r1131_highs_audit.py` | `n18_fifteen_verified.jsonl` | Stratified 205-leaf clean-room HiGHS audit across all 4 leaf modes + 4 sharp negative controls | `out/highs-stratified-audit.json` |
| `programs/r1131_full_highs_replay.py` | source repo (`SHA256SUMS`, `n18_fifteen_verified.jsonl`, `n18-14flat-wide-exact.json`) | Complete 574/574-leaf clean-room SciPy HiGHS MILP replay (33,766 subproblems, 3.025 CPU-h, 0 `FEASIBLE`, 0 `UNKNOWN`) + 7 controls (`N1`–`N4`, `M1`–`M2`, `P1`) closing finding F1 | `out/full-574-highs-receipt.json` |

## Reproduction

With `zengxiaohan33/n18-at-least-four-tilted` checked out at
`a0b24b275c08f97933ad5fca8af9ec82302e640a` and `PY=packing/.venv/bin/python3`:

```bash
$PY programs/r1131_audit_inventory.py
$PY programs/r1131_audit_geometry.py
$PY programs/r1131_mutations.py
$PY programs/r1131_search.py
$PY programs/r1131_verify_best_15flat.py
PYTHONPATH=programs $PY programs/r1131_highs_audit.py
$PY programs/r1131_full_highs_replay.py --source-dir /path/to/n18-at-least-four-tilted --work-dir out --workers 6
```

### 2026-12-07 Full-Replay Digests

- `out/full-574-highs-receipt.json` (retained verbatim from the completed run): SHA-256 `6d281282d7ccf48a57b021c6cddf094fcaf2907045a39850fd526a6573568c07`.
- `programs/r1131_full_highs_replay.py`: retained copy SHA-256 `10d97059a55e84405f1a8ee3455a1769f5a06a07f0ee6f07e391966dd67d9c8a` (formatting/lint cleanup only from the run script SHA-256 `54247a0342db5b96476f28747415a0fb8210d0326db521698566110bf1703a09`, with zero solver or mathematical logic changes).
- Deterministic 574-leaf roster SHA-256: `60a148fdf92bb5babf8041ad465345d9c401594e9fb3823f6c25db2b7e359bfb`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
