# Blind Stage 4 Review Plan: Issue 1318 (Joost de Winter, Upper Bounds at n = 544, 581 and 902)

**Lane:** `lane-r1318` (bead `think-0d11`). **Frozen:** 2026-12-17 UTC, before cloning
`JoostdeWinter/square-packing` and before opening any file of it.

## 1. What Was Read Before This Freeze

- Issue 1318's title and body (zero comments), kept as `programs/issue-1318.json`.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` is at
  `94b9193cde3e960b6e10b816790cdbcd50e9e88d`. No object of the repository was fetched.
- This repository on `main` at `eda0338ab3`: `AGENTS.md`, the review of issue 1302
  (`docs/project/reviews/review-2026-12-16-de-winter-1302-n373-upper.md`) with its
  packet's README, plan, control plan, findings and `r1302_bookkeeping.py`, and the
  driver `r1278_route1_controls_v2.py` of the 1278 packet. The clean-room verifier
  `r1278_exact.py` was not opened.
- The published partition `corpus/n-325-1024/witnesses/v1` (`tree_sha256 c1f5c787...`):
  `manifest.json`, `_receipt.json`, `n-0544.yaml`, `n-0581.yaml` and `n-0902.yaml`,
  fetched over HTTPS. These are this repository's record, not the source.
- The titles and bodies of issue 1281 and of its intake record, which the issue cites.

Not read: any file of the source repository, and any other review of issue 1318 (none
is on `main` or on a pushed branch). The lane has read the 1302 review's account of the
author's earlier folder and programs, so it is blind to this folder and not to the
author's habits.

## 2. Claim Under Review

Three packings of unit squares, each stated with its side rounded upward at 12 places:

| n | `D12`, the issue's side | Issue's "current SquareMath value" | Issue's "below it by" |
| ---: | --- | --- | --- |
| 544 | `23.794129545300` | `23.79570472205076` | `0.00157518` |
| 581 | `24.593774881787` | `24.59604311779712` | `0.00226824` |
| 902 | `30.514078774062` | `30.51665781869815` | `0.00257904` |

Stated source: folder `kaggle_level_dec17`, one subfolder per count, each with a
`verify.py` said to check "all pairs in the new and the reference packing". The
column "beyond the best public coordinates", the stated origins (a composite of two
public packings at 544, a new construction at 581, a reoptimized public layout at
902), the Kaggle leaderboard statement and the AI statement are recorded as read and
decided by nobody in this lane.

## 3. Hypotheses, Decided in Exact Arithmetic With No Tolerance

For each count `n`, with `S_n` the exact side the certificate states:

- **H1 (count).** The certificate holds exactly `n` squares.
- **H2 (unit).** Every square is exactly a unit square: its two edge vectors are
  orthogonal and each has squared length exactly 1. If the certificate is scaled, the
  scale is stated and the ratio of side to square edge is what is compared.
- **H3 (containment).** Every corner lies in the closed square `[0, S_n]^2`, or in the
  closed container the certificate states, of side `S_n`.
- **H4 (disjoint interiors).** All `n(n-1)/2` pairs have disjoint interiors. A pair is
  decided by an exact filter (squared centre distance at least 2) or by the
  separating-axis test on the four edge normals; contact is allowed, overlap is not.
- **H5 (side).** `ceil(10^12 * S_n) / 10^12 = D12`.
- **H6 (agreement).** Route 1 and Route 2 agree on `S_n`, the least wall clearance and
  the least pair gap as exact numbers.
- **H7 (standing).** `R_n`, the exact side of `n-NNNN.yaml` of the partition, held to
  the digest `_receipt.json` lists and verified here on both routes, satisfies
  `S_n < R_n`. The exact margin `R_n - S_n` is reported, and the issue's "current
  value" and "below it by" are compared with `R_n` and the margin.
- **H8 (encodings).** If the folder holds a packing in more than one encoding, the
  encodings hold the same packing square by square. Recorded as not decided for any
  encoding whose format the folder does not state.
- **H9 (reference packings).** If the folder holds the "reference" packings, each is
  decided by Route 2 as a packing of its count, and the difference of its side from
  `S_n` is compared with the issue's last column. Whether a reference file is the best
  public packing, or the file of the Kaggle source named, is not decided: no Kaggle
  data is fetched.

The lane also states, per certificate: the number system (rationals with one common
denominator, per-square denominators, or algebraic numbers), how rotations are
represented, and whether squares are exactly unit or scaled.

**Route 1** is this repository's verifier, `sqpack.witness.exact_verify` with
`rational_backend="gmp"`, over all pairs with no spatial filter, on a `Witness/v2`
document validated against `packing/witnesses/witness.schema.yaml`. If the folder
ships a `Witness/v2` file, that file is read as submitted, by the rule of the 1278
driver (a missing `claim` block is added in memory and reported). If it ships none,
the lane converts the certificate to an in-memory `Witness/v2` document; the
conversion is then the lane's, is named as a trust boundary, and Route 2 reads the
author's own certificate so that the two routes do not share the conversion.

**Route 2** is a new clean-room program, `programs/r1318_exact.py`, written by this
lane after the folder's README and data files are read and before any program of the
source is opened. It imports nothing of `sqpack`, `devtools`, the 1278 packet or the
source. It decides H1 to H5 in Python integers or `fractions.Fraction`, decides every
pair not excluded by the exact distance filter with the separating-axis test (Method
A), and decides again, by exact clipping area (Method B), every pair whose bounding
boxes overlap. A disagreement between A and B is a failure of the review.

If a certificate uses algebraic numbers that Route 1 cannot read, Route 1 is recorded
as not run for that count and the verdict for it rests on Route 2 with a second
clean-room predicate, stated as such.

**Measurements (not decisions).** Option D (`think-b0w5`):
`devtools.contraction_margin --no-routes` on the standing witness `--against` the new
one, on exact sides. `devtools.measure_identity` of the new packing against the
standing one, and against the folder's reference packing if there is one, to report
whether each count reads as a refinement of a known arrangement or as a different
one. Neighbouring counts from the manifest's sides. The lane decides no kind and no
credit.

**The author's `verify.py`.** Read after both routes have decided. Then run, once per
count, from a fresh copy of the folder in an empty directory, with `env -i`, the
project interpreter and `-I`, no credentials in the environment, and this lane's
programs elsewhere. Its output is compared with the lane's receipts. It is not relied
on for the verdict.

## 4. Controls

`programs/controls-plan.json`: synthetic self-tests of Route 2 before the checker
freeze, and `K1`-`K4` on each of the three subjects on both routes, each required to
be refused by both.

## 5. Not Done by Design

- No Kaggle data is fetched: no dataset, notebook, leaderboard or metric.
- No registry, witness, `result-requests.yaml` or `intake-watch.yaml` is edited;
  nothing is registered; credit, licence, kind and priority are owner questions.
- No claim of optimality is reviewed.

## 6. Budget

Two hours wall. At `n = 902` there are 406,351 pairs; Route 1 measured about 3,800
pairs a second in the 1302 review, so about two minutes a document there. Three
subjects, three standing witnesses and twelve controls come to about 4.3 million pair
tests on Route 1, run one document at a time. Whole lane expected under one CPU-hour,
against a cap of 40. A single computation is stopped at 30 minutes and recorded as
undecided.
