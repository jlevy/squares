# Second-Pass Plan: Issue 1318, Upper Bounds at n = 549, 847 and 907

**Lane:** `lane-r1318b` (bead `think-pix6`). **Frozen:** 2026-12-17 UTC, before any
object of `JoostdeWinter/square-packing` past the first pin was fetched.

## 1. What Was Read Before This Freeze

- The two comments on issue 1318, kept as `programs/issue-1318-comments-pass2.json`: the
  project's reply of 2026-12-17T15:00:08Z and the author's comment of
  2026-12-17T21:36:06Z, which reports three more counts in the same folder.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` is at
  `d5599d1b2fa11a9822f7080ba0c8d97c9d7aa78b`. No object was fetched.
- This repository on `main` at `d20bb6ff6a`: the first pass of this review, with its
  packet (plan, programs, findings, receipts), and the second pass of the review of
  issue 1278 with its packet, as the model for a later pass.
- The published partition `corpus/n-325-1024/witnesses/v1`: `manifest.json`,
  `_receipt.json`, `n-0549.yaml`, `n-0847.yaml` and `n-0907.yaml`, fetched over HTTPS.
  These are this repository's record, not the source.

The lane has read the first pass's account of the folder's layout and of `verify.py` at
544, 581 and 902, so it is blind to the three new subfolders and not to the author's
habits.

## 2. Claim Under Review

| n | Comment's side, rounded upward at 12 places | "Current SquareMath value" | "Below it by" | "Beyond the best public coordinates" |
| ---: | --- | --- | --- | --- |
| 549 | `23.889507234608` | `23.88956416880045` | `0.00005693` | `0.00005452` |
| 847 | `29.591769348431` | `29.59604311806820` | `0.00427377` | `0.00427377` |
| 907 | `30.598801627958` | `30.60247990718280` | `0.00367828` | `0.00367828` |

The last column, the stated origins (cosmorin's database v11 at 549; two copies of a
19-square end pattern of a 534-square packing in Packing Atlas v55 at 847 and 907), the
Kaggle leaderboard statement and the AI statement are recorded as read and decided by
nobody in this lane.

## 3. Method

The hypotheses H1 to H8 of `programs/plan.md` and the controls `K1` to `K4` of
`programs/controls-plan.json`, unchanged, at the three new counts, decided by the frozen
programs at their frozen digests:

- `r1318_exact.py` (Route 2), `41bc8cff…`;
- `r1318_run.py` (Route 1, Route 2 on both encodings, the standing witnesses, the
  controls), `bf42625d…`;
- `r1318_bookkeeping.py` (custody, encodings, number system, tilt counts, neighbours),
  `ec7f8daf…`.

The driver and the bookkeeping program name the first three counts and their figures in
module constants. A new program, `programs/r1318_pass2.py`, imports both unchanged, sets
those constants to the three new counts and the comment's figures, and calls their
functions. It adds the comparison of the comment's columns with the exact values, since
the frozen `figures` function reads files a new subfolder may not hold. It is written
after the new subfolders' READMEs and data files are read and before any program in them
is opened, and is frozen then with the three digests above.

Also in this pass:

- **Custody.** The commit is pinned in full. Every file of the folder at the new commit
  is pinned by byte length, Git blob and SHA-256, and compared with `out/custody.json`
  of the first pass, to state whether any file of the 544, 581 and 902 subfolders
  changed.
- **The exact gain.** `R_n - S_n` as a fraction, from the standing witness held to the
  receipt's digest and verified on both routes. At 549 the comment's gain is about
  $5.7 \times 10^{-5}$; the comparison is on exact sides only.
- **Option D.** `devtools.contraction_margin --no-routes` on the standing witness
  against the new one, through `r1278_runmod.py` as the first pass ran it.
- **Relation to the standing packing.** `devtools.measure_identity` and exact tilt
  counts; the kind is not decided.
- **Neighbours.** From the manifest's sides, and also against the three sides the first
  pass decided at 544, 581 and 902, which are not in the partition.
- **The author's `verify.py`.** Read after both routes have decided, then run once per
  count from a second fresh extraction, with `env -i`, `-I`, `-B`, an empty `HOME` and
  no network. The frozen `r1318_count_pairs.py` counts its pair predicate if the program
  has the same shape. Not relied on for the verdict.

## 4. Not Done by Design

- No Kaggle data is fetched.
- No registry, witness, `result-requests.yaml` or `intake-watch.yaml` is edited, nothing
  is registered, and no rung is stated. Credit, licence, kind and priority are owner
  questions.
- The first pass's receipts in `out/` and its frozen files are not changed. Second-pass
  receipts go to `out/pass2/`.

## 5. Budget

About 2.3 million pair tests on Route 1 (three subjects, three standing witnesses and
twelve controls, the largest count 907). Under one CPU-hour expected, against a cap of
40. A single computation is stopped at 30 minutes and recorded as undecided.
