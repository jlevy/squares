# Issue #1226, David Park’s Lower Bounds for 30 Squares (Stage 4 Blind Review, 13 December 2026)

Plan, clean-room checkers, controls, and receipts of blind Stage 4 review lane `r1226`
(import bead `think-kk7y`) for
[`docs/project/reviews/review-2026-12-13-park-1226-n30-lower.md`](../../../../docs/project/reviews/review-2026-12-13-park-1226-n30-lower.md).

Subjects: two GitHub user-attachment archives from issue
[#1226](https://github.com/jlevy/squares/issues/1226), retrieved 2026-12-13T14:09:36Z at
HTTP 200 into an isolated directory outside this repository:

- `Thirty-Squares-Public.zip`: 528,621 bytes, SHA-256
  `fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b` ($s(30) > 11789/2000
  = 5.8945$ plus supplementary results in `fast/` and `Projection-Note.md`).
- `Frontier-30-58952.zip`: 235,112 bytes, SHA-256
  `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38` (Revision 2,
  $s(30) > 7369/1250 = 5.8952$, plus `limit/obstruction.json` at side $5.896$).

This packet retains none of the submission’s files; `programs/source-files.json` records
all member filenames, byte sizes, and SHA-256 digests.

## Freeze Order

| Freeze | Commit, UTC | Files frozen |
| --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `f8e9510f15`, 2026-12-13 14:14:03Z | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1226.json`, `programs/source-files.json` |
| `frozen/checker-frozen-digests.txt` | `b11c593f37`, 2026-12-13 14:22:59Z | `programs/r1226_premises.py`, `r1226_exact.py`, `r1226_decide.c`, `r1226_decide.py`, `r1226_supp.py`, `r1226_selftest.py`, `r1226_controls.py`, `out/selftest.json` |
| `frozen/findings-frozen-digests.txt` | `2b1763b4c0`, 2026-12-13 15:22:06Z | `frozen/findings.txt`, `programs/r1226_decide_v2.c`, `programs/r1226_decide_v2.py`, and all 15 receipts/logs in `out/` below |

Verify all three freeze manifests from this directory:

```bash
shasum -a 256 -c frozen/plan-frozen-digests.txt
shasum -a 256 -c frozen/checker-frozen-digests.txt
shasum -a 256 -c frozen/findings-frozen-digests.txt
```

## Programs

Every program under `programs/` was written clean-room from the mathematical
specifications in the submission’s prose READMEs and PDFs before reading any `.py` or
`.cpp` file in either archive:

- `r1226_premises.py` — exact `Fraction` validator for `measure.json` and `angles.json`
  (positivity, board containment, total mass $< 30$, $D_4$ symmetry expansion and
  invariance, exact angular contiguity from $0$ past $\sqrt{2}-1$, exact midpoint unit
  vector, exact `__int128` overflow bit bounds).
- `r1226_exact.py` — exact `Fraction` Sutherland–Hodgman polygon clipper for unit squares
  and common octagons, plus float coordinate-descent search for weak poses.
- `r1226_decide.c` / `r1226_decide.py` — frozen v1 clean-room C decider (superseded by
  `v2` after float vertex proposals dropped grazing vertices on thin rectangles).
- `r1226_decide_v2.c` / `r1226_decide_v2.py` — clean-room exact-`__int128` C decider
  using exact integer edge-line intersections (zero float polygon clipping) and exact
  integer Brunn–Minkowski triangle PSD certification. Written while still blind to all
  submission source code.
- `r1226_supp.py` — clean-room exact checkers for supplementary Theorem 1 (`fast/charges.json`),
  Theorem 2 (180-copy barrier in exact $\mathbb{Q}(\sqrt{2})$), the `Projection-Note.md`
  30-square invalid layout, and Zip 2’s `limit/obstruction.json`.
- `r1226_selftest.py` — synthetic self-tests `K0a`–`K0h` (runs without the submission).
- `r1226_controls.py` — subject positive and negative controls `K1`–`K8`.

## How to Run

Assuming both zips are unpacked at `$SRC/zip1` and `$SRC/zip2`, and `$PY` is the
project’s Python 3.14 interpreter (`packing/.venv/bin/python3`):

```bash
export PYTHONPATH="$PWD/programs"
$PY programs/r1226_selftest.py --out /tmp/selftest.json
$PY programs/r1226_premises.py "$SRC/zip1/bound/measure.json" "$SRC/zip1/bound/angles.json"
$PY programs/r1226_premises.py "$SRC/zip2/measure.json" "$SRC/zip2/angles.json"
$PY programs/r1226_supp.py --zip1-dir "$SRC/zip1" --zip2-dir "$SRC/zip2"
$PY programs/r1226_controls.py --zip1-dir "$SRC/zip1" --zip2-dir "$SRC/zip2"
$PY programs/r1226_decide_v2.py "$SRC/zip1/bound/measure.json" "$SRC/zip1/bound/angles.json" --workers 8
$PY programs/r1226_decide_v2.py "$SRC/zip2/measure.json" "$SRC/zip2/angles.json" --workers 8
```

Isolated offline producer replays (on fresh copies `$RUN/zip1`, `$RUN/zip2`):

```bash
(cd "$RUN/zip1/bound" && env -i PATH=/usr/bin:/bin "$PY" -EB controls.py && env -i PATH=/usr/bin:/bin "$PY" -EB verify.py 8)
(cd "$RUN/zip2" && env -i PATH=/usr/bin:/bin "$PY" -EB controls.py && env -i PATH=/usr/bin:/bin "$PY" -EB verify.py 8 && env -i PATH=/usr/bin:/bin "$PY" -EB audit.py)
(cd "$RUN/zip1/fast" && env -i PATH=/usr/bin:/bin "$PY" -EB run_all.py)
(cd "$RUN/zip1" && env -i PATH=/usr/bin:/bin "$PY" -EB projection_test.py)
(cd "$RUN/zip2" && env -i PATH=/usr/bin:/bin "$PY" -EB limit/check_limit.py && env -i PATH=/usr/bin:/bin "$PY" -EB limit/reverse.py)
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json`, `selftest-v2.json` | Synthetic self-tests `K0a`–`K0h` and `v2` `K0e`/`K0f`: all `PASS` (200/200 sound, max gap $8.27 \times 10^{-8}$) |
| `premises-rev1.json`, `premises-rev2.json` | Exact rational premises for Rev 1 (477 rows, 3,423 intervals) and Rev 2 (481 rows, 4,473 intervals): both `ok` |
| `supplementary.json` | Clean-room exact verification of Theorem 1, Theorem 2 ($\mathbb{Q}(\sqrt{2})$), Projection-Note layout, and Zip 2 obstruction bound ($0.999999976973 < 1$) |
| `controls.json`, `controls-v2-k1.json` | Subject controls `K1`–`K8` (both `v1` and `v2` refuse `K1` mutations) plus interleaved nonzero-orbit alignment check: all `ok` |
| `decide-rev1.json`, `decide-v2-rev2.json`, `decide-v2-rev2-tail.json` | Retained intermediate diagnostic runs during blind `v1`/`v2` development |
| `decide-v2-rev1.json` | Final uninterrupted clean-room `v2` run on Rev 1 ($5.8945$): `PASS`, 3,423/3,423 intervals, 34,620,111 nodes, 17,311,767 leaves |
| `decide-v2-rev2-full.json` | Final uninterrupted clean-room `v2` run on Rev 2 ($5.8952$): `PASS`, 4,473/4,473 intervals, 47,144,521 nodes, 23,574,497 leaves |
| `source-replay-rev1.log` | Isolated offline `zip1/bound/verify.py 8`: `PASS`, 3,423 intervals, 34,620,199 nodes (531.0 CPU-s) |
| `source-replay-rev2.log` | Isolated offline `zip2/verify.py 8`: `PASS`, 4,473 intervals, 47,144,767 nodes (714.7 CPU-s) |
| `source-replay-rev2-audit.log` | Isolated offline `zip2/audit.py` (`batch.cpp` = de Winter `gram.cpp`): `PASS`, 4,484 intervals, 47,248,746 nodes, 11 splits (903.2 CPU-s) |
| `source-quick-replays.log` | Seven isolated offline quick source replays (`fast/run_all.py`, `projection_test.py`, both `controls.py`, `audit.py --inputs`, `limit/check_limit.py`, `limit/reverse.py`): all `PASS` |

Total cost: ~8,871 CPU-seconds (~2.46 CPU-hours) for final deciding clean-room passes,
controls, premises, supplementary checks, and all isolated producer replays (~5.59
CPU-hours including the three retained diagnostic runs during blind development).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
