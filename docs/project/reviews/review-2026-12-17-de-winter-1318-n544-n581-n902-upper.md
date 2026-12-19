# Joost de Winter’s Upper Bounds at 544, 581 and 902 (#1318): Stage 4 Mathematical Review

**Date:** 2026-12-17 UTC. **Subject:** issue
[#1318](https://github.com/jlevy/squares/issues/1318) (“Smaller certified upper bounds
for n = 544, 581 and 902”, filed 2026-12-17T10:20:19Z by Joost de Winter,
`@JoostdeWinter`, no comments when read).
It reports three packings of unit squares, each below this repository’s standing side,
backed by folder `kaggle_level_dec17/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/94b9193cde3e960b6e10b816790cdbcd50e9e88d)
at commit `94b9193cde3e960b6e10b816790cdbcd50e9e88d`, the head of `main` when read and
when the review ended.

| File under `kaggle_level_dec17/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `n544/witnesses/n-0544.txt` (integer certificate) | 31,395 | `87f1990a426cd8105f8c79d5aa08b10d770e99270b58b96fccb1625c303c7e73` |
| `n544/witnesses/n-0544.yaml` (`Witness/v2`) | 307,772 | `70f7fe21d6edf6f504154b2e84d42add1782f3c4fd3d3917dbfd899301782edc` |
| `n544/verify.py` | 10,965 | `75ab97ca50966b03563fac1bc87cbd22ecea705e62e821d0514f309ffdb43a39` |
| `n581/witnesses/n-0581.txt` (integer certificate) | 31,927 | `60d0e802bb3f12356b0b9c713cb7f66417839b17bafc82ea9bfbcd708f39967d` |
| `n581/witnesses/n-0581.yaml` (`Witness/v2`) | 278,596 | `559ee0f8989b1cd4368fb036ac2588569f23d33c5fc866f56626197fae206ac1` |
| `n581/verify.py` | 11,091 | `f3a2bd67eefc291175c67965c2456f2a44eda054f0fadb02b379fa63e44fa233` |
| `n902/witnesses/n-0902.txt` (integer certificate) | 55,225 | `8af059b94cde1055634334688854ca6e6f9fc20af7715ece7c2608b8892d7731` |
| `n902/witnesses/n-0902.yaml` (`Witness/v2`) | 899,180 | `fd8b4b1711cac115421665e1305ae47a36d4bb1d08bc7098e9b5f41cce68e0c7` |
| `n902/verify.py` | 10,948 | `93b46fba7eca02010b9d8676555666591f441271adc38b2f122d4e89780cc05b` |

The folder holds 116 files.
All 116 and the root `LICENSE` are pinned by byte length, Git blob and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/out/custody.json).
The issue states no digests.
Each subfolder’s own `SHA256SUMS` lists every other file in it, and all 112 listed
digests match.

**Reviewed at:** `main` at `eda0338ab3`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`tree_sha256` `c1f5c787a1d4ab64ade33b9a717a76724fee88db80179658c8dec0a33d9e596a`),
which is where this repository holds its known-best packings above 324.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1318` (bead `think-0d11`). The issue says GPT-6.3
Astra did the work, and the source commit carries a `Co-Authored-By: Claude Opus 5.5`
trailer, so this reviewer shares a system family with the trailer (finding F12). The
lane froze its plan and controls (`0b130a0a2d`) before fetching any object of the
source, then its clean-room verifier, driver and self-test receipt (`7b920026fa`) before
opening any program of the source, then its receipts and findings (`b390277a36`), before
writing this document.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1318-review-2026-12-17/`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/README.md).
The shape of this report is that of the
[review of #1302](review-2026-12-16-de-winter-1302-n373-upper.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all three packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every file: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals, and a clean-room verifier
this lane wrote from your READMEs before opening your programs.
They agree exactly on the side, the least wall clearance and the least pair gap at each
count. Your `verify.py` was then read and run, and every number it prints equals the
value held here.

| $n$ | Exact certified side $S_n$ | Issue’s bound, the 12-place ceiling of $S_n$ | Standing side on `main` | Exact margin | Verdict |
| ---: | --- | --- | --- | --- | --- |
| 544 | `23.7941295452996529005056` | `23.794129545300` | `23.7957047220507566` | `0.0015751767511036994944` | pass |
| 581 | `24.5937748817863849602048` | `24.593774881787` | `24.5960431177971122` | `0.0022682360107272397952` | pass |
| 902 | `30.5140787740619704216119` | `30.514078774062` | `30.5166578186981468` | `0.0025790446361763783881` | pass |

Every figure in the table is an exact terminating decimal.
As fractions the three sides are `464729092681633845713/19531250000000000000`,
`240173582829945165627/9765625000000000000` and
`305140787740619704216119/10000000000000000000000`.

Four things for you to know:

- **Your witness files load here as submitted (F3).** Each carries a `claim` block, and
  this repository’s loader accepts all three unchanged.
- **Your two encodings hold the same packing** at each count, square for square and in
  the same corner order (F2).
- **Your local runs of this repository’s tools reproduce (F8).** The contraction margins
  and the identity measurements in `receipts/project/` equal the ones computed here.
- **Your “current SquareMath value” is the standing side rounded upward (F4).** At 581
  the issue has `24.59604311779712`, and the standing side is `24.5960431177971122`.

Fourteen findings, all notes; none blocking.

## Claims by Status

*Decided* means decided in exact rational arithmetic by both routes, which share no
code. *Measured* means computed by a maintained repository tool that decides identity or
padding and nothing about validity.
*Replayed* means the author’s program was read here and then run in isolation.
*Read only* means read in the issue or the source and not checked.

| Claim of issue #1318 | Status | Result |
| --- | --- | --- |
| Each file is a packing of $n$ unit squares in a square of side $S_n$, for $n = 544, 581, 902$ | decided | true on both routes at all three counts, with 0 disagreements between the two pair predicates of Route 2 |
| The three sides “rounded upward at 12 places” | decided | true: each is the exact 12-place ceiling of $S_n$ |
| “Current SquareMath value” `23.79570472205076`, `24.59604311779712`, `30.51665781869815` | decided | each is the standing side rounded upward at 14 places (F4) |
| “Below it by” `0.00157518`, `0.00226824`, `0.00257904` | decided | each is the exact margin rounded at 8 places |
| `verify.py` is “an offline exact check of all pairs in the new and the reference packing” | replayed | true: integer arithmetic, no network, and its pair predicate ran $n(n-1)$ times, two full passes (F7) |
| The “reference packing” of each subfolder | decided | this repository’s standing witness, byte for byte (F6) |
| None is the standing packing with padding removed | measured | `within_margin: false`; the gains are $3.2 \times 10^{6}$ to $4.3 \times 10^{8}$ times the standing contraction margins |
| Relation of each packing to the standing arrangement | measured | reported under [Identity](#identity-against-the-standing-packings); kind is not decided here |
| “Beyond the best public coordinates” by `0.00010159`, `0.00226823`, `0.00021285` | read only | each is the folder’s own survey estimate less $S_n$, rounded at 8 places; the estimates were not checked (F4, F14) |
| 544 combines 75 squares of a public 542-square packing with 469 of a public 544-square packing | read only | recorded under [Stated Provenance](#stated-provenance-and-licences-found); no dataset was fetched |
| 581 is a new diagonal-strip construction using a 19-square end pattern of a public 534-square packing | read only | as above |
| 902 starts from the public layout in Alex Chilton’s starter kit v193, and most of its gain was already public | read only | as above |
| Sunstone North Lab (544, 581) and mambo (902) “reached the same scores earlier, within 2E-10” | read only | the scores the folder records are above $S_n$ by $1.0 \times 10^{-13}$, $1.3 \times 10^{-13}$ and $9.4 \times 10^{-13}$; no leaderboard was fetched (F11) |
| “Their coordinates are not public, and I make no priority claim over them” | read only | not checkable here |
| “GPT-6.3 Astra did the work” | read only | the witness files and the commit trailer name other systems (F12) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), issue #1281 and its intake record, and this repository: `AGENTS.md`, the
  review of #1302 with its packet, the driver of the #1278 packet, and the standing
  witnesses and manifest of the partition.
  No object of the source had been fetched, and the clean-room verifier of the #1278
  packet was not opened.
  The lane had read the #1302 review’s account of this author’s earlier folder, so it
  was blind to this folder and not to the author’s habits.
- **Then** the source was cloned with `--no-checkout` and the folder was extracted with
  `git archive` into an empty directory.
  The READMEs, `SOURCES.md`, `REPLAY.md`, the data files and the receipts were read, and
  `r1318_exact.py`, `r1318_run.py` and `r1318_bookkeeping.py` were written and frozen
  before any program of the source was opened.
- **Then** the frozen programs decided the files, and the maintained tools measured
  them. Every Python process that read a source file ran with `-I`.
- **Then** `verify.py` was read in full and run once per count, from a second fresh
  extraction, with `env -i`, `-I`, `-B`, an empty `HOME` and networking removed
  (`unshare -n`). No other program of the source was run, and no Kaggle data was
  fetched.
- **Seven deviations from the frozen plan**, each recorded in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/frozen/findings.txt).
  The three that bear on a reader’s trust:
  - Two small programs, `r1318_count_pairs.py` and `r1318_author_compare.py`, were
    written after the checker freeze and after `verify.py` had been read.
    They decide nothing about validity.
  - The plan provided for the folder’s “reference” files being public packings.
    They are this repository’s standing witnesses, so the “best public coordinates” are
    not in the folder and the issue’s last column stays read only.
  - Route 2 measures the gap of every pair at squared centre distance below 8, where the
    plan put the filter at 2, so that its least gap is the least over all pairs.
- **Not done.** No registry, witness, `result-requests.yaml` or `intake-watch.yaml` was
  edited, and nothing was registered.

## Exact Verification

### The Number System of the Certificates

All three certificates are rational; none uses an algebraic number (F1,
`out/number-system.json`).

- **The integer certificate** (`.txt`) has a first line `n H D` and one row `x y t` per
  square. The container is $[0, H/D]^2$ with $D = 10^{22}$ at all three counts.
  A square has centre $(x/D, y/D)$ and edge direction
  $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$, so $t/D$ is the tangent of half the
  rotation angle.
- **Rotations are rational points of the unit circle.** That edge direction has length
  exactly 1 for every integer $t$, so every square is exactly a unit square.
  Nothing is scaled: the side is $H/D$ in units of the square’s edge.
- **The `Witness/v2` file** stores the four corners of each square as reduced fractions,
  with denominators of up to 64, 64 and 67 digits.
- **Axis-parallel squares** have $t = 0$: 377 of 544, 479 of 581 and 90 of 902. At 902 a
  further 454 rows have $0 < \lvert t \rvert / D < 10^{-9}$, rotations too small to see
  that the certificate carries exactly.

### Route 1: This Repository’s Verifier

Each `Witness/v2` file was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The driver validates the document as if it sat beside this repository’s schema, so no
file of the source could supply one (`out/route1-sqpack-n0544.json` and its two
siblings).

| $n$ | Loader, as submitted | Pairs tested | Touching pairs | Corner coordinates on a wall | Least wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 544 | accepted | 147,696 | 0 | 148 | 0 | $8.753 \times 10^{-18}$ | 4.7 |
| 581 | accepted | 168,490 | 0 | 108 | 0 | $9.623 \times 10^{-18}$ | 3.4 |
| 902 | accepted | 406,351 | 0 | 60 | 0 | $8.714 \times 10^{-18}$ | 31.8 |

Each packing touches its walls and leaves every pair strictly apart (F5). The seconds
were measured on a machine shared with other lanes.

### Route 2: Clean-Room Verifier

[`r1318_exact.py`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py)
imports the Python standard library only: `int` and `fractions.Fraction` for every
decision, `json` for parsing.
It was run twice per count, on the integer certificate and on the `Witness/v2` file,
which is written as JSON, so Route 2 shares no parser with Route 1. It checks the count
and the ids, that every square is exactly a unit square (two unit edges, perpendicular,
closing a parallelogram), and that every corner lies in $[0, S_n]^2$.

Every pair is decided, in one of three ways by the squared distance $d^2$ of the two
centres:

- **$d^2 \ge 8$:** decided by the distance alone.
  A unit square lies in the disc of radius $\sqrt{2}/2$ about its centre.
- **$2 \le d^2 < 8$:** decided by the same filter, and the gap is still measured by
  Method A, which must agree.
- **$d^2 < 2$:** decided by Method A, the separating-axis test on the four edge
  directions.

Method B decides again every pair whose bounding boxes meet, by exact Sutherland–Hodgman
clipping and twice the exact area of the intersection (`out/route2-cleanroom-n0544.json`
and its two siblings).

| $n$ | Pairs | Decided by distance, $d^2 \ge 8$ | Filter and Method A, $2 \le d^2 < 8$ | Method A, $d^2 < 2$ | Clipped by Method B | Disagreements | Tightest pair (0-based) | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 544 | 147,696 | 142,486 | 3,823 | 1,387 | 455 | 0 | `(92, 99)` | 1.0 |
| 581 | 168,490 | 163,002 | 4,095 | 1,393 | 258 | 0 | `(501, 504)` | 0.8 |
| 902 | 406,351 | 397,193 | 6,871 | 2,287 | 993 | 0 | `(376, 380)` | 2.8 |

At each count Route 2 returns the same result from both encodings, and its side, least
wall clearance and least pair gap equal Route 1’s as exact rationals, numerator and
denominator.

### The Two Encodings

`r1318_bookkeeping.py` rebuilds the four corners of every square from the integer
certificate and compares them with the `Witness/v2` file in file order.
At each count the sides are equal and all $n$ squares have the same four corners in the
same order (`out/encodings.json`). The verdict therefore holds for both encodings.

### The Author’s `verify.py`, Read and Then Run

The three files differ only in their constants and in the tilt class they count.
Each one, as read:

- **Works in integers on the `.txt` certificate.** It checks the identity
  $a^2 + b^2 = d^2$ of each edge direction, the four walls by the square’s half-extent
  $(\lvert a \rvert + \lvert b \rvert)/2d$, and every pair by the four-axis separating
  test with contact allowed.
  Its `exhaustive` flag is set, so no pair is skipped.
- **Ties the two encodings and the bytes together.** It rebuilds the corners, requires
  them equal to the `Witness/v2` file, and pins both files by SHA-256.
- **Checks the reference too.** It parses `references/n-NNNN.yaml` by its fixed line
  layout, pins it by SHA-256, checks its walls and all its pairs, and contracts its
  centres uniformly to first contact.
- **Checks comparisons.** It requires $S_n$ below the recorded Kaggle score, the score
  below the contracted reference, the tilt-class counts, and the arithmetic of the
  survey rows.
- **Raises `ValueError`**, so it also stops when Python runs with assertions disabled.
  It uses the standard library only, opens no connection and writes no file.

The program is sound as read.
Run from a fresh extraction, each exited 0 in under two seconds
(`out/author-verify-n544.txt` and its two siblings, `out/author-verify.json`):

| $n$ | First line printed | Calls of its pair predicate | Expected, $n(n-1)$ | Printed numbers equal to this lane’s exact values |
| ---: | --- | ---: | ---: | --- |
| 544 | `PASS 544 exact unit squares. All four walls and 147,696 pairs per packing.` | 295,392 | 295,392 | all |
| 581 | `PASS 581 exact unit squares. All four walls and 168,490 pairs per packing.` | 336,980 | 336,980 | all |
| 902 | `PASS 902 unit squares. All four walls and 406,351 pairs per packing.` | 812,702 | 812,702 | all |

The numbers compared are the side, the standing side, their difference, the saving after
contraction at 24 places, the tilt-class counts, and the two differences from the
folder’s Kaggle score and survey estimate.
At 544 and 902 the output equals the folder’s `receipts/offline.txt` byte for byte; the
581 subfolder ships no such receipt.
The verdict above does not rely on this run.

## Controls

- **Synthetic self-tests, before the checker freeze (`out/selftest.json`):** 13 of 13
  passed. They cover a grid of contacts read through both formats, a rotated contact, an
  overlap of $10^{-40}$ straight and rotated, a corner outside by $10^{-40}$, a
  stretched square and a unit rhombus, a wrong count, a duplicate, the distance filter
  at exactly $d^2 = 2$, and a decimal scalar.
- **Subject controls, on both routes (`out/controls-n0544.json` and its two siblings):**
  12 of 12 refused by Route 1 and by Route 2, with no Method A/B disagreement.

| Control | Perturbation | 544 | 581 | 902 |
| --- | --- | --- | --- | --- |
| `K1_tightest_pair_overlap` | one square of the tightest pair moved toward the other by the gap plus $10^{-30}$ | both refuse: 92 and 99 overlap | both refuse: 501 and 504 overlap | both refuse: 376 and 380 overlap |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse: 86 wall violations | both refuse: 44 | both refuse: 1 |
| `K3_unit_deform` | corner 1 of the first square moved $10^{-30}$ in $x$ | both refuse: not a unit square | both refuse | both refuse |
| `K4_duplicate_square` | last square given the first square’s corners | both refuse: 0 and 543 overlap | both refuse: 0 and 580 | both refuse: 0 and 901 |

In `K1` Route 2’s least pair gap is exactly $-10^{-30}$ at all three counts, and in `K2`
its least wall clearance is exactly $-10^{-30}$.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The three standing files were fetched over HTTPS,
matched the SHA-256 the partition’s `_receipt.json` lists, and were verified here on
both routes before their sides were used (`out/standing-comparison-n0544.json` and its
two siblings). `packing/frontier/results.yaml` holds no entry above 324, so none of the
three counts has a `T-` id.

| $n$ | Standing exact side | Decimal | Holder in the manifest | Source in the manifest |
| ---: | --- | --- | --- | --- |
| 544 | `118978523610253783/5000000000000000` | `23.7957047220507566` | avazaku | Kaggle competition notebook, through Evan Daniel’s catalogue, 1 December 2026 |
| 581 | `122980215588985561/5000000000000000` | `24.5960431177971122` | Sergio Fernández Rubio (GeiserX) | `GeiserX/squares-in-squares`, 18 November 2026 |
| 902 | `76291644546745367/2500000000000000` | `30.5166578186981468` | malyshevdanil | Kaggle competition notebook, through Evan Daniel’s catalogue, 24 November 2026 |

The exact margins, standing side less new side, are those of the summary table:
`123060683679976523/78125000000000000000`, `177205938338065609/78125000000000000000` and
`25790446361763783881/10000000000000000000000` (`out/figures.json`).

### Padding (Option D)

`devtools.contraction_margin --no-routes` shrank each standing witness until its squares
first touch and compared the new side with that floor, on exact sides
(`out/contraction-n0544.json` and its two siblings).
The owner’s rule of 17 November 2026 (`think-b0w5`, option D) counts a later certificate
as a restatement when it does not beat that floor.

| $n$ | Standing contraction margin | Gain of the new side | Gain over margin | `within_margin` |
| ---: | ---: | ---: | ---: | --- |
| 544 | $4.934 \times 10^{-12}$ | $1.575 \times 10^{-3}$ | $3.19 \times 10^{8}$ | `false` |
| 581 | $7.078 \times 10^{-10}$ | $2.268 \times 10^{-3}$ | $3.20 \times 10^{6}$ | `false` |
| 902 | $6.060 \times 10^{-12}$ | $2.579 \times 10^{-3}$ | $4.26 \times 10^{8}$ | `false` |

None of the three is the standing packing with its padding removed.

### Identity Against the Standing Packings

`devtools.measure_identity` compared each new packing with the standing one under the
box’s eight symmetries (`out/identity-n0544.json` and its two siblings).
`r1318_bookkeeping.py` counted, exactly, the squares in the tilt class each README names
(`out/tilts.json`). These are measurements.
Whether a count is a new arrangement or a refinement is the owner’s to record.

| $n$ | A symmetry pairs the two square for square | Squares moved beyond 0.1 | Largest move | Tilt class | In the class, standing / new | Exactly axis-parallel, standing / new |
| ---: | --- | ---: | ---: | --- | --- | --- |
| 544 | yes | 26 | 0.819 | more than $15^\circ$ from an axis | 143 / 155 | 173 / 377 |
| 581 | no | 124 | 0.890 | $\lvert \sin 2\theta \rvert > 0.96$ | 93 / 94 | 49 / 479 |
| 902 | no | 640 | 1.098 | more than $15^\circ$ from an axis | 299 / 300 | 202 / 90 |

The tilt-class counts are invariant under a symmetry of the box, a relabelling and a
uniform contraction of centres, and they differ at every count.
That is an exact proof that none of the three is the standing packing under those
operations.

- **544 keeps most of the standing arrangement.** 518 of 544 squares lie within 0.1 of a
  standing square and 391 within 0.01. The change is local, with 12 more squares in the
  tilted class, where the author says the joint between two inclined bands was rebuilt
  from a 542-square packing.
- **581 is a different arrangement.** No symmetry pairs the two packings, and the new
  one sets 479 squares exactly axis-parallel where the standing one sets 49.
- **902 is a different arrangement from the standing one.** 640 of 902 squares move
  beyond 0.1. The issue calls it a reoptimized public layout.
  That layout is not in this repository and was not fetched, so its relation to the new
  packing is as the author states it.

### Neighbouring Counts

Against the manifest’s standing sides, no count below 544, 581 or 902 has a standing
side above the new side at that count, and no count above has one below it
(`out/neighbours.json`). Adopting these bounds would by itself move no neighbouring
count.

## Stated Provenance and Licences Found

Facts as read in the issue, the READMEs, each `SOURCES.md` and the `audit/` files.
None was checked against a source packing, and none is a decision about credit.

- **544, a composite.** 75 squares come from the 542-square packing in goodpjw2008’s
  Union Register v179, which the folder says credits samanyu1808, windnict and JoeGun.
  469 come from the 544-square packing in jinusun’s Bank Merge + Hopper v77, whose
  source table refers to jonathan1506’s notebook.
  A graph cut selects the squares; the joint is then reoptimized.
  `SOURCES.md` says both dataset listings give CC BY 4.0.
- **581, a new construction.** A diagonal strip in six sections, with a 19-square end
  pattern adapted from the 534-square layout in Evgen Dvorkin’s Packing Atlas v55, used
  twice. The README says no 581-square coordinates were an input.
  `SOURCES.md` says the Atlas lists Apache 2.0, and that the Atlas’s own verification
  report notes uncertainty about rights to an upstream archive.
- **902, a reoptimized public layout.** It starts from `best_current.csv` in Alex
  Chilton’s starter kit v193, whose 902 rows the folder says are identical to those in
  jazivxt’s Boxed In v115. `SOURCES.md` says `audit/effective.csv` records earlier work
  on that family by Sargis Khachatryan, venkateshwar jambula, Malyshev Danil, windnict,
  Areeb Ali and jazivxt, and it states no licence for the starter kit.
- **The gain already public.** At 544 and 902 the folder says most of the gain over the
  standing side was available in public files, and that only the difference beyond them
  is the new work: `0.00010159` and `0.00021285` by its survey.
  Both counts are among the 183 of the author’s pointer in #1281; 581 is not (F13).
- **Kaggle.** The folder records scores by Sunstone North Lab at 544 (13 December 2026)
  and 581 (7 December) and by mambo at 902 (15 December), from version 383697876 of
  inversion’s per-puzzle notebook.
  It says the scores guided the search, that no coordinates of those teams were used,
  and that the teams keep priority for the scores.
- **Tooling.** The issue and the READMEs attribute the work to GPT-6.3 Astra (OpenAI),
  under the direction of Joost de Winter.

Licences and notices found at the pinned commit:

| Path | What it is | SHA-256 |
| --- | --- | --- |
| `LICENSE` (repository root) | MIT, “Copyright (c) 2026 Joost de Winter” | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |
| `n*/notices/Squares-Project-LICENSE.txt` | this repository’s `LICENSE`, byte for byte | `37e843e6f72de34505f3d361b4c74f2556dcf634610672ec270b0cff77ebeb21` |
| `n*/notices/Evan-Daniel-LICENSE.txt` | MIT, “Copyright (c) 2026 Evan Daniel” | `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578` |
| `n581/notices/GeiserX-NOTICE.txt` | GeiserX’s notice: Apache 2.0 for code, CC BY 4.0 for everything else | `1467edb3e517d16736748a3a72018d0a73fb47de825e5fb0b707a82a92361863` |
| `n581/notices/Apache-2.0.txt` | the Apache License 2.0 | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |

The folder holds no licence text of any Kaggle dataset.
The root MIT licence is the file the reviews of #1269, #1270, #1278 and #1302 pinned.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, `sqpack.verify`’s
  separating-axis test over all pairs, and `sqpack.witness`’s reading of corner squares.
- **Route 2** trusts CPython’s `int`, `Fraction` and `json`, and its own 670 lines, held
  by 13 self-tests and here by 12 subject controls.
  It shares no code with Route 1 or with the source.
  On the integer certificate it also shares no input file with Route 1.
- **What the two share:** the Python interpreter, this reviewer and, in Route 2’s second
  run, the bytes of the `Witness/v2` file.
  A fault common to both would have to lie in one of those.
- **The standing witnesses** reach Route 2 through PyYAML, since those files are block
  YAML; the driver parses them and hands the mapping to the clean-room verifier.
- **The measurements** (`contraction_margin`, `measure_identity`) read byte-identical
  copies of the witnesses; the receipts carry their SHA-256.
- **Confirmation wording:** each bound is independently re-implemented on Route 2,
  reproduced with this repository’s verifier on Route 1, and reproduced with the
  producer’s `verify.py`, which was read first and is not what the verdict rests on.

## Findings

Fourteen notes, as frozen before this document was written.
None is blocking.

- **F1 (note, number system):** rational throughout, with one denominator $10^{22}$ in
  the integer certificate and rotations given by $\tan(\theta/2) = t/D$. Every square is
  exactly unit and nothing is scaled.
- **F2 (note, encodings and digests):** the two encodings hold the same packing at each
  count, and each subfolder’s `SHA256SUMS` matches every file it lists (40, 35 and 37).
- **F3 (note, the witness files):** all three load as submitted.
  Each carries `claim` (`coordinate_provenance: verified`, `method: exact-algebraic`)
  and two further blocks, `source` and `certificate`. `verified` is the schema’s word
  for coordinates this repository can re-derive; whether an imported copy keeps that
  value is the import’s to set.
  `source.url` names a Kaggle dataset of a parent packing, not the folder.
- **F4 (note, the issue’s figures):** the “current SquareMath value” is the standing
  side rounded upward at 14 places at all three counts.
  At 581 rounding to nearest gives `…711` where the issue has `…712`. “Below it by” is
  the exact margin rounded at 8 places.
  “Beyond the best public coordinates” is the `adjusted` estimate of the folder’s
  `audit/best.csv` less $S_n$; that estimate is a numerical survey figure and was not
  checked.
- **F5 (note, slack in the certificates):** no two squares touch in any of the three,
  and the least pair gaps are about $9 \times 10^{-18}$. The walls are touched, on 148,
  108 and 60 corner coordinates.
  The bound proved is $S_n$.
- **F6 (note, bundled references and notices):** `references/n-NNNN.yaml` are this
  repository’s standing witnesses byte for byte, redistributed with the notices listed
  above.
- **F7 (note, the author’s programs):** `verify.py` is sound as read and reproduces.
  Its `main` also requires the recorded Kaggle score to lie between $S_n$ and the
  contracted reference, so the program fails if a leaderboard constant changes.
  `COUNTS`, `REVISION` and three imports are unused.
  `run.py`, identical in the three subfolders, and everything under `method/` were not
  run: `run.py --prepare` downloads dependencies and `method/rebuild/replay.py --fetch`
  can request Kaggle. Of those only `run.py`’s docstring was read.
- **F8 (note, the author’s project receipts):** `receipts/project/contraction-*.json`
  and `identity-*.json`, made with this repository’s tools at `95cef1654a`, reproduce
  here. Margin and gain are equal as exact fractions, and the `assignment` and `centred`
  blocks of `measure_identity` are equal.
- **F9 (note, identity):** 544 keeps most of the standing arrangement and changes a
  joint; 581 and 902 match the standing packings under no symmetry.
  The exact tilt-class counts differ at all three.
- **F10 (note, neighbours):** adopting the bounds moves no neighbouring count.
- **F11 (note, Kaggle statements read only):** `audit/leaderboard.json` records the
  three scores. $S_n$ is below each by $1.01 \times 10^{-13}$, $1.32 \times 10^{-13}$ and
  $9.36 \times 10^{-13}$. At 902 the recorded score has 15 decimals, and its 12-place
  ceiling is `30.514078774063`, one unit above the issue’s figure.
  No leaderboard was fetched.
- **F12 (note, AI disclosure):** the issue and the READMEs name GPT-6.3 Astra (OpenAI).
  The witness files’ `certificate.notes` say “Computed with OpenAI GPT-6 (Codex)”. The
  commit that added the folder carries `Co-Authored-By: Claude Opus 5.5` and a
  `Claude-Session` line, as the commits reviewed for #1269, #1270, #1278 and #1302 did.
  This review ran on Claude, so it shares a system family with the trailer and none with
  the systems the issue and the files name.
- **F13 (note, cross-reference):** the issue cites #1281 for the earlier public gain at
  902\. The folder cites #1279 at 544 and 902, which its author marked superseded by
  #1281.
- **F14 (note, the survey):** `audit/screen.csv` (133, 127 and 136 rows) and
  `audit/best.csv` are numerical estimates from Kaggle files.
  `verify.py` checks their arithmetic only, and nothing here checks them.

## Open Questions for the Owner

This review decides none of these.

1. **Credit at each count.** At 544, the two public parents and the people their
   datasets credit, beside the holder the manifest records.
   At 581, the author’s construction and the 19-square end pattern from Packing Atlas
   v55. At 902, the starter kit’s layout and the earlier work `audit/effective.csv`
   names. The author says only the difference beyond the public coordinates is his new
   work at 544 and 902.
2. **Licence acceptability.** Whether packings adapted from Kaggle datasets stated to be
   CC BY 4.0 (544) and Apache 2.0 with a noted upstream uncertainty (the 581 end
   pattern), and from a starter kit with no licence stated in the folder (902), may
   enter the corpus from a repository under MIT, and under what notice.
3. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above: 544 keeps most of the standing arrangement, 581 and 902
   do not.
4. **The Kaggle scores.** Whether and how the record notes that Sunstone North Lab and
   mambo posted scores within $10^{-12}$ of these sides earlier, with no public
   coordinates, and what that means for priority.
   The author claims none.
5. **The gain already public.** How the record treats a certificate whose gain over the
   standing side was mostly available in public files the repository has not imported,
   and how this report relates to the pointer in #1281 and its bead `think-224f`.
6. **Registration and its path.** Whether and how the bounds enter the `n = 325..1024`
   partition. The review of #1271 audits that path.
7. **The `claim` value.** Whether an imported witness keeps
   `coordinate_provenance: verified` and the `source` and `certificate` blocks as the
   author wrote them (F3).
8. **The AI statement.** Which of the three statements the record carries (F12).

## What Was Not Checked

- No Kaggle data was fetched: no dataset, notebook, leaderboard or metric.
  The parents at 544, the end pattern at 581, the starting layout at 902, the survey
  estimates and the leaderboard scores are as the author states them.
- `run.py` and the programs under `method/` were neither run nor read, so no replay of
  the construction is on file.
- `comparison.svg`, `method/parent.flt`, `method/selected.csv` and the other method data
  were not compared with the certificates.
- No statement about optimality, local or global, was reviewed; the READMEs make none.
- A commit to the source after `94b9193cde3e960b6e10b816790cdbcd50e9e88d` is not
  covered, nor is a comment on the issue after it was read.
- The comparison is with the partition pinned on `main` at `eda0338ab3`. A bound adopted
  after that commit is not in it.
- Neighbour monotonicity was read from the manifest’s sides, exact where the entry is
  rational and binary64 for its nine algebraic entries.

## What I Ran

Everything of this lane ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The
lane used under ten CPU-minutes, against a cap of 40 CPU-hours.

| Program or step | Output | Wall time |
| --- | --- | ---: |
| `r1318_exact.py --selftest` | `13/13`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1318_run.py` (Route 1, Route 2 on both encodings, the standing witnesses, 12 controls; one document at a time) | valid on both routes with exact agreement at all three counts, 12 of 12 controls refused by both, `ALL_OK True` | 273 s on a shared machine |
| `r1318_bookkeeping.py` | custody, encodings, number system, figures, tilt classes and neighbours (six files in `out/`) | under 10 s |
| `devtools.contraction_margin --no-routes`, three counts | `within_margin: false` three times (`out/contraction-n0544.json` and siblings) | 10 s, 10 s, 29 s |
| `devtools.measure_identity`, three counts | `out/identity-n0544.json` and siblings | 2 s, 2 s, 4 s |
| the author’s `verify.py`, three counts, isolated | exit 0 three times (`out/author-verify-n544.txt` and siblings) | 0.5 s, 0.6 s, 1.4 s |
| `r1318_count_pairs.py` and `r1318_author_compare.py` | two full passes of the pair predicate at each count; every printed number equal (`out/author-verify.json`) | under 5 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files, save
the three short texts `verify.py` printed.
An import lane can reuse the receipts and the digests in `out/custody.json`.

## Second Pass Addendum (2026-12-19): Five Additional Packings (`n = 533, 549, 789, 847, 907`)

**Date:** 2026-12-19 UTC. **Subject:** five additional subfolders added to
`kaggle_level_dec17/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/3448143e457743a5b486c3044a58e2d1711e08dc/kaggle_level_dec17)
at commit `3448143e457743a5b486c3044a58e2d1711e08dc` (`n533/`, `n549/`, `n789/`,
`n847/`, and `n907/`), extending issue
[#1318](https://github.com/jlevy/squares/issues/1318) from three counts to eight.
Reviewed by Stage 4 verification sweep Lane E (`ub-sweep-dec19`) against
`corpus/n-325-1024/witnesses/v1/manifest.json` (SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, 749,613 bytes).
Receipts are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).

### Custody and Manifest Checks

The repository root `LICENSE` (1,072 bytes, MIT, SHA-256
`324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`) is unchanged from
the first pass, and third-party `notices/` are retained inside the subfolders.
Every subfolder’s `SHA256SUMS` was verified locally: `11/11` (`n533`), `44/44` (`n549`),
`12/12` (`n789`), `40/40` (`n847`), and `40/40` (`n907`) — **147/147 OK**.

| File under `kaggle_level_dec17/` | Format | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `n533/witnesses/n533-basis.yaml` | `Witness/v2` (`center-basis`) | 160,523 | `c898a28eb714ad92f604fd423725187c458c459202bc479d86e642d41f0a4df5` |
| `n533/certificates/n533.pin` | integer certificate | 53,662 | `2e18e9a1eb2d4ecef2b8d18abf533d0d6da9fe533ce1f9c7780e8d6a3b303344` |
| `n549/witnesses/n-0549.yaml` | `Witness/v2` (`corners`) | 343,280 | `0cf4db51450cab7762cf381f768af4dd2501c8cdb749ed7f3450dca807e92133` |
| `n549/witnesses/n-0549.txt` | integer certificate | 32,902 | `c863bf7aeefb8ba7fe7f39137aa8b555ed29c2940573c739cff1bb0ffd39565d` |
| `n789/witnesses/n789-basis.yaml` | `Witness/v2` (`center-basis`) | 301,141 | `50ba3a67f942d93729f74fc653de66784b7f78fef9c08d404f18c1dc5fc93a6c` |
| `n789/certificates/n789.pin` | integer certificate | 83,732 | `bf76bd203bd6931ba0b4a661a5cba97a6f91030da2358dfc2c898a3a65891660` |
| `n847/witnesses/n-0847.yaml` | `Witness/v2` (`corners`) | 382,482 | `6ecf1de0a70a8baf31f2d39fbc990d90fa3d740e2349a2714047e5136e5fa299` |
| `n847/witnesses/n-0847.txt` | integer certificate | 46,135 | `ffd8f2f637c1b8547cd1ea79d3352898226dc7d242ffeda64c2482def2bdafd3` |
| `n907/witnesses/n-0907.yaml` | `Witness/v2` (`corners`) | 408,857 | `5de6b9fcb3aaa3caec48e6e09c29ddce5d4ee449ccdd5342466e403bebe9821d` |
| `n907/witnesses/n-0907.txt` | integer certificate | 49,442 | `7f842a7752c6d73fc17beaee88c7723e48729b18b111c16a638adc6f66480179` |

### Verdict and Exact Bounds (`V3/C3` on All Five Counts)

**Verdict: all five additional packings are valid (`V3/C3`), strictly beat the standing
sides on `main`, and prove their stated 12-place upper bounds.** Each `Witness/v2` file
loaded unchanged through `sqpack.witness.load_yaml`, passed schema validation, and was
decided by two independent exact GMP rational routes (`sqpack.witness.exact_verify` and
`clean_room_exact_rational_sat_mpq`) with exact agreement on side, wall clearance (`0`),
and least pair gap. Each companion integer certificate (`.pin` or `.txt`) matched its
YAML witness square for square in exact file order.

| $n$ | Witness id | Exact certified side $S_n$ (fraction) | 12-place ceiling | Standing side on `main` (holder) | Exact margin (fraction and decimal) | Verdict |
| ---: | --- | --- | --- | --- | --- | --- |
| 533 | `W-n533-refinement-20261218` | `235833823639015421604161145315403426021884817/10^43` | `23.583382363902` | `1491460236631800055245714488437203384273/63240926511987246743846500000000000000` (`23.583782194417`, Kirill Tymchishin) | `505713044131015832440894526214762029306121631360561136146942819/1264818530239744934876930000000000000000000000000000000000000000000` (`0.000399830514844812…`) | **`V3/C3`** |
| 549 | `W-strip-bridge-20261217-n0549` | `23889507234607017534209/10^21` | `23.889507234608` | `4777912833760089/200000000000000` (`23.889564168800445`, prvsiyan) | `56934193427465791/10^21` (`0.000056934193427465791`) | **`V3/C3`** |
| 789 | `W-n789-refinement-20261218` | `57166777725681552149380591237458886441436481/2*10^42` | `28.583388862841` | `142950082199186731/5000000000000000` (`28.5900164398373462`, GeiserX) | `13255153993140250619408762541113558563519/2*10^42` (`0.006627576996570125…`) | **`V3/C3`** |
| 847 | `W-strip-extension-20261217-n0847` | `36122765317907992861/1220703125000000000` | `29.591769348431` | `73990107795170479/2500000000000000` (`29.5960431180681916`, GeiserX) | `166944126482962823/39062500000000000000` (`0.0042737696379638482688`) | **`V3/C3`** |
| 907 | `W-strip-extension-20261217-n0907` | `7470410553700676587/244140625000000000` | `30.598801627958` | `306024799071827903/10^16` (`30.6024799071827903`, GeiserX) | `114946225775593739/31250000000000000000` (`0.003678279224818999648`) | **`V3/C3`** |

The five exact sides as terminating decimals:
`23.5833823639015421604161145315403426021884817` (`n = 533`), `23.889507234607017534209`
(`n = 549`), `28.5833888628407760746902956187294432207182405` (`n = 789`),
`29.5917693484302277517312` (`n = 847`), and `30.598801627957971300352` (`n = 907`).

### Route Telemetry and Tamper Controls

All five packings touch their walls (`wall_clearance = 0`) and keep every square pair
strictly separated (`touching_pairs = 0`). Five subject tamper controls
(`side_shrunk_past_wall_1e-30`, `pair_pushed_past_contact_1e-30`, `duplicate_square`,
`non_unit_shape_1e-30`, and `near_wall_breach_1e-30`) were run on each count — **25/25
rejected by both Route 1 and Route 2**.

| $n$ | Pairs tested | Container contacts | Least pair gap | Route 1 (s) | Route 2 near / pruned | Route 2 (s) | Companion match | Tamper controls |
| ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| 533 | 141,778 | 166 | $1.468 \times 10^{-42}$ | 7.95 | 16,636 / 125,142 | 0.66 | exact (`n533.pin`) | 5/5 both refuse |
| 549 | 150,426 | 60 | $8.679 \times 10^{-18}$ | 7.25 | 17,346 / 133,080 | 0.62 | exact (`n-0549.txt`) | 5/5 both refuse |
| 789 | 310,866 | 154 | $1.471 \times 10^{-42}$ | 29.94 | 25,776 / 285,090 | 2.93 | exact (`n789.pin`) | 5/5 both refuse |
| 847 | 358,281 | 156 | $9.087 \times 10^{-18}$ | 10.67 | 27,847 / 330,434 | 0.63 | exact (`n-0847.txt`) | 5/5 both refuse |
| 907 | 410,871 | 184 | $9.737 \times 10^{-18}$ | 12.39 | 30,043 / 380,828 | 0.74 | exact (`n-0907.txt`) | 5/5 both refuse |

### Stated Provenance, Credits, and Import Queue

- **533, 789, 847, and 907:** each uses two copies of the 19-square end pattern from the
  `n = 534` packing in Evgen Dvorkin’s Packing Atlas v55 (credited to JoeGun /
  `jonathan1506`), with numerical ties to Kaggle per-puzzle leaderboard scores by Max
  Gridnev (`n = 533`, $\Delta \approx 5.0 \times 10^{-13}$; `n = 847`,
  $\Delta \approx 2.72 \times 10^{-13}$), Tyler Vigen (`n = 789`,
  $\Delta \approx 1.5 \times 10^{-13}$), and mambo (`n = 907`,
  $\Delta \approx 4.13 \times 10^{-13}$).
- **549:** starts from `cosmorin`’s database v11 (Union register credits JoeGun /
  `jonathan1506` and `venkateshwar jambula`), with a numerical tie to Sunstone North Lab
  ($\Delta \approx 6.56 \times 10^{-14}$).
- **Not run in this addendum:** the author’s `verify.py` scripts were not replayed in
  this second pass, and no Kaggle data was fetched.
  All five counts remain subject to the same owner credit and licence questions recorded
  in the first pass above; corpus registration for `n > 324` is queued in bead
  `think-31o1`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
