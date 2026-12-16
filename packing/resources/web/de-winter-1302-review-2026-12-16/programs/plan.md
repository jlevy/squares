# Blind Stage 4 Review Plan: Issue 1302 (Joost de Winter, an Upper Bound at n = 373)

**Lane:** `lane-r1302` (bead `think-zym8`). **Frozen:** 2026-12-16 UTC, before cloning
`JoostdeWinter/square-packing` and before opening any file of it.

## 1. What Was Read Before This Freeze

- Issue 1302's title and body (zero comments), kept as `programs/issue-1302.json`.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` is at
  `da4722b87cb17e8c2f1f2cb7bebf682a71f50589`. No object of the repository was fetched.
- This repository on `main` at `7ee3f3cc5a`: `AGENTS.md`, the review of issue 1278
  (`docs/project/reviews/review-2026-12-16-de-winter-1278-eleven-upper-bounds.md`), and
  its packet's README, plan, control plan, `r1278_pin_equivalence.py`, `r1278_runmod.py`
  and the argument handling of `r1278_route1_controls_v2.py`.

Not read: any file of the source repository at the pinned head, and any other review of
issue 1302 (none exists on `main` or on a pushed branch). The lane has read the 1278
review's account of the author's earlier folders and programs, so it is blind to this
folder and not to the author's habits.

## 2. Claim Under Review

A packing of 373 unit squares in a square of side `19.8000199307192932203…`, stated as
`19.800019930720` rounded upward at 12 places, against a "current value" of
`19.80369543625592` and a stated decrease of `0.003675506`. Stated sources: folder
`n373_dec16`, files `exact/n373.pin` (common denominator `10^124`) and
`SquareMath/n373.yaml` (`Witness/v2`). Stated provenance, credit request and the Kaggle
comparison are recorded as read and decided by nobody in this lane.

## 3. Hypotheses, Decided in Exact Rational Arithmetic

H1 to H7 of the 1278 plan (`../de-winter-1278-review-2026-12-16/programs/plan.md`,
SHA-256 `15f3f1d1b66393307a784f82af94a2ba32a0c697c9262fd85d8d4aceeebf1ee4`), with one
count, `D12 = 19.800019930720`, and `R_373` the exact side of `n-0373.yaml` of
`corpus/n-325-1024/witnesses/v1` (`tree_sha256 c1f5c787...`), held to its
`_receipt.json` digest and verified on both routes. Added:

- **H6b.** The first 19 decimals of `S` are those the issue prints,
  `19.8000199307192932203`.
- **H7b.** The 14-place value of `R_373` is compared with the issue's
  `19.80369543625592`, and `R_373 - S` with `0.003675506`.
- **H8 (`.pin`).** `exact/n373.pin` holds the packing of the witness file, square by
  square in exact rationals, read by the format the folder's README states. If the
  README states no format, this is reported as not decided.
- **H9 (loads as submitted).** `sqpack.witness`'s validation of the file as submitted is
  recorded beside the geometry verdict; earlier files of this author lacked `claim`.

Route 1 and Route 2 are the two programs of the 1278 packet, used unchanged and in
place: `r1278_route1_controls_v2.py` (SHA-256
`73138a7280d227ef454e303841983ac90ab612774417848016f2423b65bd6a20`) and the
clean-room `r1278_exact.py` (SHA-256
`b68ad19e96e07a9c19b13deb35e2a0823badc9e58384a68c68369fe49062dfc6`). Route 2 was
written by another lane from the witness schema; this lane wrote no verifier and reuses
it as its brief directs. The driver's in-memory claim block names issue 1278 in its
`limitations` text; that string touches no geometry.

Option D (`think-b0w5`): `devtools.contraction_margin --no-routes` on the standing
witness `--against` the new one. `devtools.measure_identity` against the standing
witness. Neighbouring counts from the partition's manifest. These are measurements; the
lane decides no kind and no credit.

## 4. Controls

`programs/controls-plan.json`: the eight synthetic self-tests rerun, and `K1`-`K4` on
the subject on both routes, each required to be refused by both.

## 5. Not Done by Design

- The author's checker is read after both routes have decided, and is not run.
- No Kaggle data is fetched: neither the CC0 dataset named as the source of the starting
  blocks nor any leaderboard.
- No registry, `result-requests.yaml` or `intake-watch.yaml` is edited; nothing is
  registered; credit, licence and kind are listed as owner questions.

## 6. Budget

75 minutes wall. Route 1 at `n = 373` tests 69,378 pairs; the 1278 review measured 16 to
40 s at 343 and 421. Whole lane expected well under one CPU-hour, against a cap of 40.
