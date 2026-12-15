# Blind Stage 4 Review Packet — Joost de Winter Issue #1246 (2026-12-14)

Evidence packet for the Stage 4 mathematical and computational review
[`review-2026-12-14-de-winter-1246-220-lower-bounds.md`](../../../../docs/project/reviews/review-2026-12-14-de-winter-1246-220-lower-bounds.md)
of GitHub issue [#1246](https://github.com/jlevy/squares/issues/1246) (“Strict lower
bounds for 220 counts below 325”, `JoostdeWinter`).

**Pinned upstream source:** `JoostdeWinter/square-packing` commit
`284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` (unchanged at `main` head
`2ee1f4d07709e93d91789fa3e2fbe31f39694b8d`), `attachments/SquarePacking-LowerBounds.zip`
(6,086,138 bytes, SHA-256
`33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00`, 1,287 members).
No archive certificate files are copied into this repository.

## Freeze Order and Integrity

Three tamper-evident digest manifests enforce the blind review sequence:

1. `frozen/plan-frozen-digests.txt` (Commit `9d13eb6130`): binds `programs/plan.md`,
   `programs/controls-plan.json`, and `programs/issue-1246.json` before any download.
2. `frozen/checker-frozen-digests.txt` (Commit `a265afcc5d`): binds the four clean-room
   checker modules, `programs/r1246_selftest.py`, and `out/selftest.json` (`K0a`–`K0i`
   9/9 PASS) before downloading or listing the archive.
3. `frozen/findings-frozen-digests.txt` (Commit `bfd68ea860`): binds
   `frozen/findings.txt`, the post-freeze clean-room adapter and v2 decider (written
   while still blind to all author `.py`/`.cpp` files), `programs/source-files.json`,
   and all verification receipts in `out/`.

Verify all manifests from this directory:

```bash
shasum -a 256 -c frozen/plan-frozen-digests.txt
shasum -a 256 -c frozen/checker-frozen-digests.txt
shasum -a 256 -c frozen/findings-frozen-digests.txt
```

## Programs

All Python scripts run under the project’s CPython 3.14.7 (`packing/.venv/bin/python3`)
with `PYTHONPATH` containing `packing/src` and `packing`.

| File | Frozen at | What it read | Role |
| --- | --- | --- | --- |
| `programs/r1246_exact.py` | Commit 2 (`a265afcc5d`) | mathematics only (clean-room) | Exact `Fraction` rational/decimal parser, $D_4$ premise checker, Sutherland–Hodgman polygon clipper, derivation checkers |
| `programs/r1246_decide_core.c` / `.py` | Commit 2 (`a265afcc5d`) | mathematics only (clean-room) | v1 exact-`__int128` C whole-board branch-and-bound decider (upper-right quadrant, binary angle bisection, exact `__int128` hull clipping, PSD minorant) |
| `programs/r1246_frontier.py` | Commit 2 (`a265afcc5d`) | `packing/frontier/n-*.md` only (clean-room) | Exact rational / quadratic-surd comparator against `main` verified lower, reported lower, and verified upper bounds |
| `programs/r1246_selftest.py` | Commit 2 (`a265afcc5d`) | mathematics only (clean-room) | Synthetic self-test suite `K0a`–`K0i` (produces `out/selftest.json`) |
| `programs/r1246_decide_core_v2.c` / `.py` | Commit 3 (`bfd68ea860`) | mathematics + data prose only (clean-room; blind to author `.py`/`.cpp`) | v2 exact-`__int128` C decider adding enclosed-rectangle inheritance and local unresolved-box angular bisection |
| `programs/r1246_run_cleanroom.py` | Commit 3 (`bfd68ea860`) | archive prose docs and CSV/data headers only (blind to author `.py`/`.cpp`) | Disclosed data adapter and runner for `premises`, `decide`, `decide-v2`, and `controls` |
| `programs/source-files.json` | Commit 3 (`bfd68ea860`) | archive zip metadata | Pinned commit, archive SHA-256, and 1,287-member safety manifest |

## Receipts (`out/`)

| Receipt | Outcome | Summary |
| --- | --- | --- |
| `out/selftest.json` | PASS (9/9) | `K0a`–`K0i` synthetic self-tests, including 200/200 conservative PSD audits |
| `out/premises-all-219.json` | PASS | 219/219 direct certificates and 220/220 `results.csv` + `standalone.csv` transfers verified in exact `Fraction` (9.0 s wall) |
| `out/frontier-comparison.json` | PASS | 220/220 open, strictly above verified and reported lower bounds on `main` (`30d54c2f91` / `b7722c1bcd`), strictly below verified upper |
| `out/exact-probes-k6.json` | PASS | 1,218 exact `Fraction` unit-square poses across 29 stratified certificates (`0` below 1; min excess $+1.98 \times 10^{-4}$) |
| `out/cleanroom-decide-grids7.json` | PASS | Clean-room v1 whole-board decision of `G130_11.615` (7,518,706 nodes, 62.0 s wall) |
| `out/cleanroom-decide-v2-grids4.json` | PASS | Clean-room v2 whole-board decisions of `G130_11.615`, `G126_11.472815`, `G111_10.815511` (`n=111, 112`), `G149_12.43738` (45,619,788 nodes, 1,270.1 s wall) |
| `out/cleanroom-decide-v2-sample12.json`, `-sample7.json` | PASS | Clean-room v2 parameter sweeps on `G130_11.615` |
| `out/controls-cleanroom.json` | PASS | Clean-room negative controls `K1`–`K5` (all tampered certificates and derivations refused) |
| `out/controls-author-verifier.json` | PASS | Author verifier negative controls `T1`–`T4` (all refused) |
| `out/source-quick-checks.log` | PASS | Offline `verify.py`, `controls.py --geometry` (UBSan), `local_check.py --count 10000` (UBSan, 10,075 checks), `crosscheck.py`, `check.py` |
| `out/source-replay-best-whole.log` | PASS | Full offline `verify.py --replay best --whole --workers 6`: 219/219 direct proofs, 1,419,066,696 nodes, 6,610.65 CPU-s (6,387.65 s elapsed) |
| `out/replay-comparison.json` | PASS | 219/219 exact `nodes` and `least` matches against bundled archive receipts (`0.0%` diff) |
| `out/source-replay-ref-ubsan-30-37-126.log` | PASS | Offline `verify.py --replay best --whole --reference --sanitize --case 30 37 126` (`upstream/coverage.cpp` under UBSan, 3/3 PASS, 452.47 CPU-s) |

## How to Re-Run

Unpack `SquarePacking-LowerBounds.zip` (at pinned commit
`284c9ff0e939c6b0ef180048f1b8eb0e6d02d604`, SHA-256
`33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00`) into
`$SRC/SquarePacking-LowerBounds`, then run from `programs/`:

```bash
PY=/path/to/packing/.venv/bin/python3
"$PY" r1246_selftest.py
"$PY" r1246_run_cleanroom.py premises --src "$SRC/SquarePacking-LowerBounds" --frontier /path/to/packing/frontier --out-dir /path/to/scratch
"$PY" r1246_run_cleanroom.py decide-v2 --src "$SRC/SquarePacking-LowerBounds" --certs G130_11.615 G126_11.472815 G111_10.815511 G149_12.43738 --workers 6 --out /path/to/scratch/grids4.json
"$PY" r1246_run_cleanroom.py controls --src "$SRC/SquarePacking-LowerBounds" --workers 4 --out /path/to/scratch/controls.json
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
