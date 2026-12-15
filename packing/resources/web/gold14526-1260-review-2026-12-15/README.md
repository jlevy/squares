# Issue #1260, Gold14526’s Lower Bound s(28) > 35913/6250 and Ellsworth Packing Local Isolation (Stage 4 Blind Review, 15 December 2026)

Plan, clean-room checkers, controls, and receipts of blind Stage 4 review lane `r1260`
for
[`docs/project/reviews/review-2026-12-15-gold14526-1260-n28-lower-and-isolation.md`](../../../../docs/project/reviews/review-2026-12-15-gold14526-1260-n28-lower-and-isolation.md).

Subjects: two GitHub user-attachment files from issue
[#1260](https://github.com/jlevy/squares/issues/1260), retrieved 2026-12-15 at HTTP 200
into an isolated scratch directory outside this repository:

- `squares28-proof.zip`: 200,854 bytes, SHA-256
  `57a3a0b09ea1de3113eb4d18f977b99ef7b0db490d2c07545cdbcac1de083415` (39 members,
  including `n28/lower/rectangles.txt` SHA-256
  `b4356e88712c71b77677a7bf20fa42c3714c05d900059d95c72734547bac2dc9`, claiming
  $s(28) > 35913/6250 = 5.74608$ and simultaneous local isolation of David Ellsworth’s
  $n = 28$ packing at fixed side $L_*$).
- `squares28.pdf`: 842,883 bytes, SHA-256
  `c85f3d047d9e3463004f8cd30a3c82c4699e8a4f0e897a41b63092d1fcb6e83d`.

This packet retains none of the submission’s files; `programs/source-files.json` records
all member filenames, byte sizes, and SHA-256 digests.

## Freeze Order

| Freeze | Commit, UTC | Files frozen |
| --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `8d95187464`, 2026-12-15 14:48:31Z | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1260.json` |
| `frozen/checker-frozen-digests.txt` | `6cfbcea2ff`, 2026-12-15 15:00:16Z | `programs/r1260_premises.py`, `r1260_cover.cpp`, `r1260_cover.py`, `r1260_local.py`, `r1260_selftest.py`, `out/selftest.json` |
| `frozen/findings-frozen-digests.txt` | `93cf65952f`, 2026-12-15 15:39:42Z | `frozen/findings.txt`, `programs/source-files.json`, `programs/r1260_local_verify.py`, and all 10 receipts/logs in `out/` below |

Verify all three freeze manifests from this directory:

```bash
shasum -a 256 -c frozen/plan-frozen-digests.txt
shasum -a 256 -c frozen/checker-frozen-digests.txt
shasum -a 256 -c frozen/findings-frozen-digests.txt
```

## Programs

Every program under `programs/` was written clean-room before reading any `.py` or
`.cpp` file in `squares28-proof.zip`:

- `r1260_premises.py` — exact `Fraction` $D_4$-symmetry completion, deduplication,
  premise checker (`< 28`), and exact Sutherland–Hodgman unit-square capture probe
  (frozen in Commit 2 before downloading the archive).
- `r1260_cover.cpp` / `r1260_cover.py` — clean-room signed `__int128` C++17 whole-board
  verifier using exact endpoint $|\sin(\theta - \hat{\theta}_0)|$ bounds,
  $\mathrm{AABB}(K)$ clipping for disjoint four-half-plane cut losses, and startup
  bit-width guards (frozen in Commit 2 before downloading the archive; passed unmodified
  at 4,096 intervals).
- `r1260_local.py` — exact rational interval arithmetic (`RInterval`), unique polynomial
  root isolator, 112-wall / 378-pair feasibility checker, axis-persistence checker, and
  dual contraction engine (frozen in Commit 2 before downloading the archive).
- `r1260_selftest.py` — synthetic self-tests `K0a`–`K0f` running without the submission
  (frozen in Commit 2).
- `r1260_local_verify.py` — Claim B clean-room runner built from `restricted28.md`,
  `local-proof.md`, and `dual.json` before reading `local.py` or `exact28.py`; checks
  exact algebraic reconstruction, identity vs `W-known-best-n028`, `rational.json`
  feasibility, 116 exact contact rows, 168 nonnegative dual rows, all five claimed
  neighbourhoods, and `K6a`–`K6d` negative controls.

## How to Run

Assuming `squares28-proof.zip` is unpacked at `$SRC/n28` and `$PY` is the project Python
3.14 interpreter (`packing/.venv/bin/python3`):

```bash
export PYTHONPATH="$PWD/programs"
$PY programs/r1260_selftest.py /Volumes/spud-ext3/tmp/selftest
tail -n +2 "$SRC/n28/lower/rectangles.txt" > /Volumes/spud-ext3/tmp/rects_nohdr.txt
$PY programs/r1260_premises.py /Volumes/spud-ext3/tmp/rects_nohdr.txt \
  --board-lo -0.00054 --board-hi 5.74554 --n-squares 28 \
  --coord-scale 1/1000000000 --mass-scale 1/100000000000000 --probe --n-random 100
$PY programs/r1260_cover.py /Volumes/spud-ext3/tmp/rects_nohdr.txt \
  --board-lo -0.00054 --board-hi 5.74554 --n-squares 28 \
  --coord-scale 1/1000000000 --mass-scale 1/100000000000000 \
  --threads 8 --intervals 4096 --work-dir /Volumes/spud-ext3/tmp/cover_run
$PY programs/r1260_local_verify.py
```

Isolated offline producer replays (on a fresh copy `$RUN/n28`):

```bash
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp CXX=c++ "$PY" -EB lower/verify.py -j 4)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp CXX=c++ "$PY" -EB lower/verify.py -j 4 --sanitize)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp CXX=c++ "$PY" -EB lower/cross.py lower/rectangles.txt 540000 -j 4)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp "$PY" -EB lower/rebuild.py)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp CXX=c++ "$PY" -EB lower/controls.py)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp "$PY" -EB local.py)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp "$PY" -EB unique28.py)
(cd "$RUN/n28" && env -i PATH=/usr/bin:/bin TMPDIR=/Volumes/spud-ext3/tmp "$PY" -EB search/check.py search/gen.rational search/c2.rational search/c4.rational)
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | Synthetic self-tests `K0a`–`K0f` before Commit 2: all `PASS` (`K0e` 200/200 sound) |
| `premises-and-probe.json` | Exact Claim A premises (3,074 $\to$ 7,068 rects, mass $27.9999756056808 < 28$) + 138-pose exact probe (`0` $< 1$, min $1.001009$) |
| `cleanroom-cover.json` | Retained 96-interval diagnostic run hitting `MAX_DEPTH = 48` at 11.96M nodes |
| `cleanroom-cover-4096.json` | Deciding clean-room run of unmodified Commit-2 `r1260_cover.cpp` (4,096 intervals): `PASS`, 242,661,643 nodes, 121,240,921 leaves, max depth 46 (1,259.5 CPU-s) |
| `controls-claim-a.json`, `controls-claim-a-extra.json` | Claim A negative controls `K1`–`K4b` (mass scales, open sides, dropped max-mass rects, mass $\ge 28$): all refused |
| `cleanroom-local.json` | Claim B clean-room exact verification (112 walls, 378 pairs, 116 contacts, 168 dual rows, 5/5 boxes 19/11/5/3/10 rounds, `K6a`–`K6d` refused): `ok` |
| `source-replay-verify.log` | Isolated offline `lower/verify.py -j 4`: `PASS`, 124,635,773 nodes, byte-for-byte match to `lower/replay.txt` (198.4 CPU-s) |
| `source-replay-verify-sanitize.log` | Isolated offline `lower/verify.py -j 4 --sanitize` (UBSan): `PASS`, 124,635,773 nodes, 0 UB, byte-for-byte match to `lower/replay.txt` (291.6 CPU-s) |
| `source-replay-cross.log` | Isolated offline `lower/cross.py lower/rectangles.txt 540000 -j 4`: `PASS`, 130,163,530 nodes, byte-for-byte match to `lower/crosscheck.log` (198.3 CPU-s) |
| `source-quick-replays.log` | Isolated offline `rebuild.py`, `controls.py`, `local.py`, `unique28.py`, `search/check.py`: all `PASS` (`local.log` and `unique.log` byte-for-byte matches) |

Total cost: ~1,978 CPU-seconds (~0.55 CPU-hours) for deciding clean-room passes,
premises, controls, Claim B verification, and all isolated offline producer replays
(~1,998 CPU-seconds / ~0.56 CPU-hours including the 96-interval diagnostic run and
synthetic self-tests).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
