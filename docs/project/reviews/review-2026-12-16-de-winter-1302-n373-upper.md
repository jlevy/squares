# Joost de Winter’s Upper Bound at 373 (#1302): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1302](https://github.com/jlevy/squares/issues/1302) (“s(373) ≤ 19.800019930720:
smaller certified upper bound”, filed 2026-12-16T16:57:20Z by Joost de Winter,
`@JoostdeWinter`, no comments when read).
It reports a packing of 373 unit squares in a square of side `19.8000199307192932203…`,
backed by folder `n373_dec16/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/da4722b87cb17e8c2f1f2cb7bebf682a71f50589)
at commit `da4722b87cb17e8c2f1f2cb7bebf682a71f50589`, the head of `main` when read.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n373_dec16/SquareMath/n373.yaml` (`Witness/v2`) | 362,392 | `8e492cccbab2e3c75b1ef9564fc4f4f9f89f565cc3a0140b7393004885a11950` |
| `n373_dec16/exact/n373.pin` | 111,108 | `e7b5b3e9cdfbd054569347c83f9638865c075f0ea6c275d6761e5906b835c5f9` |
| `n373_dec16/coordinates/n0373.txt` | 307,212 | `1b365e973abc925c14d2f111341ab61527f3daae2462e37bdad010cd8988a92d` |

The folder holds 18 files.
All 18 and the root `LICENSE` are pinned by byte length, Git blob and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1302-review-2026-12-16/out/custody.json).
The issue states no digests.
The folder’s own `SHA256SUMS` lists the other 17, and all 17 match.

**Reviewed at:** `main` at `7ee3f3cc5a`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`tree_sha256` `c1f5c787a1d4ab64ade33b9a717a76724fee88db80179658c8dec0a33d9e596a`),
which is where this repository holds its known-best packings above 324.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1302` (bead `think-zym8`). The issue says GPT-6.3
Astra did the work, and the source commit carries a `Co-Authored-By: Claude Opus 5.5`
trailer, so this reviewer shares a system family with the trailer (finding F8). The lane
froze its plan and controls (`e3a417632a`) before fetching any object of the source,
then its one new program and the self-test receipt (`bd6dd6172c`) before opening any
program of the source, then its receipts and findings (`4d8ac17142`), before writing
this document. Programs, digests and receipts are in
[`packing/resources/web/de-winter-1302-review-2026-12-16/`](../../../packing/resources/web/de-winter-1302-review-2026-12-16/README.md).
The method, the two deciding programs and the shape of this report are those of the
[review of #1278](review-2026-12-16-de-winter-1278-eleven-upper-bounds.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: the packing is valid, and it proves the upper bound the issue states.** Two
exact routes decided the witness file: this repository’s `sqpack.witness.exact_verify`
over all 69,378 pairs in GMP rationals, and a clean-room verifier written from the
witness schema alone.
They agree exactly on the side, the least wall clearance and the least pair gap.
Your own programs were read and were not run.

| Quantity | Value |
| --- | --- |
| Exact certified side $S$ | `19.8000199307192932203088357638173487472855…` (124 places, in full below) |
| Issue’s bound (12 places, rounded up) | `19.800019930720`, the exact 12-place ceiling of $S$ |
| Standing side on `main` at 373 | `19.8036954362559171` |
| Exact margin | `0.003675505536623879691164236182…` |
| Verdict | pass |

The side in full, a terminating decimal with denominator $2 \times 10^{124}$:

```text
19.8000199307192932203088357638173487472855539069962442703361574432133585477869270580930754784386939872691995893581644423440505
```

Three things for you to know:

- **Your witness file loads here as submitted (F1).** It carries the `claim` block that
  your earlier files under `pinwheels_dec16/` lacked, and this repository’s loader
  accepts it unchanged.
- **Your `.pin` certificate, your `coordinates/n0373.txt` and your witness file hold the
  same packing**, square by square in exact rationals (F2).
- **Your comparison figures are the record’s, rounded (F3).** `19.80369543625592` is the
  standing side at 14 places, and `0.003675506` is the exact margin at 9.

Ten findings, all notes; none blocking.

## Claims by Status

*Decided* means decided in exact rational arithmetic by both routes, which share no
code. *Measured* means computed by a maintained repository tool that decides identity or
padding and nothing about validity.
*Read only* means read in the issue or the source and not checked.

| Claim of issue #1302 | Status | Result |
| --- | --- | --- |
| The file is a packing of 373 unit squares in a square of side $S$ | decided | true on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| $S$ begins `19.8000199307192932203` | decided | true |
| `19.800019930720` is $S$ rounded upward at 12 places | decided | true |
| “The current value … is 19.80369543625592” | decided | true to 14 places: the standing side is `19.8036954362559171` (F3) |
| “The new side is smaller by 0.003675506” | decided | true to 9 places against the exact margin (F3) |
| `exact/n373.pin` has common denominator $10^{124}$ | decided | true |
| `SquareMath/n373.yaml` is “the same packing in Witness/v2 format” | decided | true: it validates against the schema as submitted, and equals the `.pin` square by square (F1, F2) |
| `verify_package.py` “checks containment and all 69,378 pairs with two independent integer methods” | read only | consistent with the programs as read; they were not run (F7) |
| The new packing is not the standing one with padding removed | measured | `within_margin: false`; the gain is $3.9 \times 10^{6}$ times the standing witness’s contraction margin |
| Relation of the packing to the standing arrangement | measured | reported under [Identity](#identity-against-the-standing-packing); kind is not decided here |
| The two tilted 84-square blocks started as crops of the $n = 498$ packing in pablodiegoo’s CC0 dataset | read only | recorded under [Stated Provenance](#stated-provenance-and-licences-found); the dataset was not fetched |
| The Kaggle team Nevska “reports the same side to all 50 printed decimals” | read only | a side-only score with no coordinates; the 50-place figure the folder records is $S$ truncated at 50 places (F6) |
| “Their coordinates are not public, and none were used here” | read only | not checkable here |
| “GPT-6.3 Astra did the work” | read only | the commit trailer names a different system (F8) |
| No claim of optimality | read only | the README says none is made, and none is reviewed |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), and this repository: `AGENTS.md`, the review of #1278 and its packet’s
  README, plan, control plan and the interfaces of its programs.
  No object of the source had been fetched.
- **Then** the source was cloned with `--no-checkout` and the folder was extracted with
  `git show` into an empty directory.
  The README, the data files and the witness header were read, and the lane’s one new
  program, `r1302_bookkeeping.py`, was written and frozen before any program of the
  source was opened.
- **Then** the frozen programs decided the file.
  Every Python process that read a source file ran with `-I`. Nothing in the clone was
  executed, and no Kaggle data was fetched.
- **Four deviations from the frozen plan**, each recorded in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1302-review-2026-12-16/frozen/findings.txt):
  - Route 2 is the #1278 packet’s verifier, written by another lane from the witness
    schema. This lane wrote no verifier of its own, as its brief directs, and the plan
    says so. The lane had also read the #1278 review’s account of this author’s earlier
    folders, so it was blind to this folder and not to the author’s habits.
  - The author’s programs were read after both routes had decided and their output had
    been seen.
  - The 50-place comparison in F6 and the decimal forms of the two clearances were
    computed by hand after the checker freeze.
    They decide nothing.
  - The two maintained tools read a byte-identical copy of the witness placed beside
    this repository’s schema.
    No claim block was added.
- **Not done.** No registry, `result-requests.yaml` or `intake-watch.yaml` was edited,
  and nothing was registered.

## Exact Verification

### Route 1: This Repository’s Verifier

The document was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The driver validates the document as if it sat beside this repository’s schema, so no
file of the source could supply one (`out/route1-sqpack.json`).

| $n$ | Loader, as submitted | Pairs tested | Touching pairs | Wall contacts | Least wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 373 | accepted | 69,378 | 0 | 0 | $5.000 \times 10^{-116}$ | $1.000 \times 10^{-115}$ | 18.2 |

The packing is strictly separated: no two squares touch and no square touches a wall.
The seconds were measured on a machine shared with other lanes.

### Route 2: Clean-Room Verifier

[`r1278_exact.py`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/r1278_exact.py)
imports nothing of `sqpack`, `devtools` or the source: Python 3.14’s
`fractions.Fraction`, with PyYAML for parsing.
It checks the count, the ids, that every basis is an exact unit vector and every square
an exact unit square, and that every corner lies in $[0, S]^2$. It decides each pair
twice: by the separating-axis test on the four edge normals (Method A), and by exact
Sutherland–Hodgman clipping with twice the exact area of the intersection (Method B). A
pair is skipped only when its centres are at squared distance 8 or more
(`out/route2-cleanroom.json`).

| $n$ | Pairs decided by Method A | Clipped by Method B | Boxes apart | Too far to touch | A/B disagreements | Tightest pair (0-based) | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 373 | 3,457 | 324 | 3,133 | 65,921 | 0 | `(52, 78)` | 3.3 |

Route 2’s side, least wall clearance and least pair gap equal Route 1’s as exact
rationals, numerator and denominator.

### The `.pin` Certificate and the Coordinate File

The issue’s stated check runs on `exact/n373.pin`, not on the witness file.
`r1302_bookkeeping.py` reads the `.pin` by the format row of the folder’s README (first
line $n$, numerator of the side, common denominator $D$; then rows $x\ y\ t$ with centre
$(x/D, y/D)$ and basis $((D^2 - t^2)/(D^2 + t^2),\ 2tD/(D^2 + t^2))$) and compares it
with the witness in file order.
Side, centres and bases are identical for all 373 squares, and $D = 10^{124}$.
`coordinates/n0373.txt` holds the same side and the same 373 centres and bases as exact
fractions, and `exact/side.txt` is $S$ (`out/pin-equivalence.json`). The verdict above
therefore holds for all three encodings.
`Kaggle/n373.csv`, a decimal export centred on the origin, was not compared.

### The Author’s Programs, Read and Not Run

- `code/verify.py` (24 lines): integer arithmetic on the `.pin` rows.
  Walls by the axis half-width $(\lvert c \rvert + \lvert s \rvert)/2$; a pair is
  skipped at squared centre distance 2 or more, where two unit squares cannot overlap;
  otherwise the four-axis separating test with contact allowed.
  Sound as read.
- `code/verify_vertices.py` (30 lines): integer corners, bounding boxes, then
  projections on the four edge directions.
  Sound as read.
- `code/verify_package.py` (64 lines): runs both on the `.pin`, compares the three
  encodings with each other, checks `SHA256SUMS` and the arithmetic of `benchmarks.csv`.
  It stops when Python runs with assertions disabled.
- `code/metric_check.py` and `code/replay_kaggle.py`: export the `.pin` to decimal text
  and score it with a Kaggle metric notebook that is not in the folder (F6).

None was relied on for the verdict.
F7 lists what reading them turned up.

## Controls

- **Synthetic self-tests, before the checker freeze (`out/selftest.json`):** the 8
  self-tests of `r1278_exact.py` were rerun unchanged, and 8 of 8 passed.
- **Subject controls, on both routes (`out/controls.json`):** 4 of 4 refused by Route 1
  and by Route 2, with no Method A/B disagreement.

| Control | Perturbation | Route 1 | Route 2 |
| --- | --- | --- | --- |
| `K1_tightest_pair_overlap` | square 78 moved toward square 52 by the gap plus $10^{-30}$ | refused: 52 and 78 overlap, and 74 and 78 | refused: the same two pairs, least gap exactly $-10^{-30}$ |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | refused: 45 wall violations | refused: 45 corners outside, least wall clearance exactly $-10^{-30}$ |
| `K3_corner_deform` | basis cosine of the first square raised by $10^{-30}$ | refused: edges not of unit length | refused: basis not a unit vector |
| `K4_duplicate_square` | last square given the first square’s centre and basis | refused: 0 and 372 overlap | refused: the same pair |

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The standing file `n-0373.yaml` was fetched over
HTTPS, matched the SHA-256 its `_receipt.json` lists
(`dfbc304edcf8bc62808432fa2c00eda37ed1d7effb2a91481c30fbde5b5883f6`), and was verified
here on both routes before its side was used (`out/standing-comparison.json`,
`out/figures.json`).

| Quantity | Value |
| --- | --- |
| Standing exact side | `198036954362559171/10000000000000000`, that is `19.8036954362559171` |
| Holder in the manifest | Sergio Fernández Rubio (GeiserX) |
| 12-place ceiling of the standing side | `19.803695436256` |
| Issue’s “current value” | `19.80369543625592`, the standing side rounded to 14 places |
| Exact margin, standing less new | `0.003675505536623879691164236182…` |
| Issue’s decrease | `0.003675506`, the margin rounded to 9 places |

`packing/frontier/results.yaml` holds no entry above 324.

### Padding (Option D)

`devtools.contraction_margin --no-routes` shrank the standing witness until its squares
first touch and compared the new side with that floor, on exact sides
(`out/contraction-n0373.json`). The owner’s rule of 17 November 2026 (`think-b0w5`,
option D) counts a later certificate as a restatement when it does not beat that floor.

| $n$ | Standing contraction margin | Gain of the new side | Gain over margin | `within_margin` |
| ---: | ---: | ---: | ---: | --- |
| 373 | $9.439 \times 10^{-10}$ | $3.676 \times 10^{-3}$ | $3.89 \times 10^{6}$ | `false` |

### Identity Against the Standing Packing

`devtools.measure_identity` compared the new packing with the standing one under the
box’s eight symmetries (`out/identity-n0373.json`). This is a measurement.
Whether the count is a new arrangement or a refinement is the owner’s to record.

| Packing | Tilted beyond $1^\circ$ (positive / negative) | Tilt range |
| --- | --- | --- |
| new | 107 (107 / 0) | $24.87^\circ$ to $30.03^\circ$ |
| standing | 104 (52 / 52) | $26.50^\circ$ to $26.96^\circ$ |

No symmetry pairs the two packings square for square.
Under the best assignment 70 squares move beyond 0.1, the largest move is 1.005, and no
tilt angle is shared within $10^{-4}$ degrees.
Of the 107 tilted squares of the new packing, 88 are paired with an untilted square of
the standing one.

### Neighbouring Counts

Against the manifest’s standing sides, no count below 373 has a standing side above the
new side, and no count above has one below it.
The standing sides at 372 and 374 are `19.7933708787865791` and `19.8261471912852149`.
Adopting this bound would by itself move no neighbouring count.

## Stated Provenance and Licences Found

Facts as read in the issue, the README, `methods/original_blocks.csv`,
`methods/progress.csv`, `benchmarks.csv` and `comparison.csv`. None was checked against
a source packing, and none is a decision about credit.

- **Starting blocks.** The packing has two tilted groups.
  Their two 84-square blocks “started as differently oriented crops of the n = 498
  packing” in pablodiegoo’s Kaggle dataset “Unit square packing: certified bounds”,
  version 12, which `original_blocks.csv` labels “CC0: Public Domain”.
  The file lists block A as the $13 \times 6$ crop at $(8, 0)$, transposed and reflected
  in $x$, and block B as the same crop reflected in $x$ and $y$.
- **Refinement.** The README names local contact exchanges, repeated linear optimization
  and nonlinear corrections, then rounding to the common denominator $10^{124}$ “with a
  small outward margin”.
  `progress.csv` lists nine stages from an “Original certificate” at
  `19.80002054006474954961…` down to $S$.
- **Credit request.** The issue asks: “Please credit that dataset for the starting
  blocks.”
- **Kaggle.** The issue says the team Nevska reports the same side to all 50 printed
  decimals on the per-puzzle leaderboard, that their coordinates are not public and that
  none were used.
- **Tooling.** The issue and the README attribute the work to GPT-6.3 Astra, under the
  direction of Joost de Winter.

Licences found at the pinned commit:

| Path | What it is | SHA-256 |
| --- | --- | --- |
| `LICENSE` (repository root) | MIT, “Copyright (c) 2026 Joost de Winter” | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |
| `n373_dec16/SquareMath/witness.schema.yaml` | a copy of this repository’s witness schema, byte for byte | `754ddd6eea0558344c174302318ed1e7235d9665f37ef4f6fdea1f1e627664dc` |

The folder holds no licence file of its own and no copy of the CC0 dedication.
The root MIT licence is the file the reviews of #1269, #1270 and #1278 pinned.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2` and `sqpack.verify`’s separating-axis test
  over all pairs, and `sqpack.witness`’s materialization of centre-basis squares.
- **Route 2** trusts CPython’s `int` and `Fraction`, PyYAML’s `CSafeLoader` for parsing,
  and its own 470 lines, held by 8 self-tests and here by 4 subject controls.
  It shares no code with Route 1 or with the source.
- **What the two share:** the Python interpreter, PyYAML’s parser, the witness bytes,
  and this reviewer. A fault common to both would have to lie in one of those.
- **The measurements** (`contraction_margin`, `measure_identity`) read a byte-identical
  copy of the witness; the receipts carry its SHA-256.
- **Confirmation wording:** the bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producer’s code, which was not run.

## Findings

Ten notes, as frozen before this document was written.
None is blocking.

- **F1 (note, `SquareMath/n373.yaml`):** the file loads as submitted.
  It carries a `claim` block (`coordinate_provenance: verified`,
  `method: exact-algebraic`) and names `witness.schema.yaml`, of which the folder ships
  a byte-identical copy.
  `verified` is the schema’s word for coordinates this repository can re-derive; whether
  an imported copy keeps that value is the import’s to set.
- **F2 (note, three encodings):** `exact/n373.pin` and `coordinates/n0373.txt` hold the
  witness’s packing square by square, `exact/side.txt` is $S$, and `SHA256SUMS` matches
  all 17 files it lists.
- **F3 (note, the issue’s comparison figures):** `19.80369543625592` is
  $2.9 \times 10^{-15}$ above the standing side, which is that side rounded to 14
  places. `0.003675506` is the exact margin rounded to 9 places.
  `comparison.csv` computes its gain from the binary64 value `19.803695436255918`, so
  its 124-place “gain” differs from the exact margin from the 16th decimal on.
- **F4 (note, padding left in the certificate):** the least wall clearance is exactly
  $5 \times 10^{-116}$ and the least pair gap is just under $10^{-115}$, so the stated
  side sits slightly above its own first-contact side.
  The bound proved is $S$.
- **F5 (note, an earlier certificate the issue does not mention):** `benchmarks.csv` and
  `comparison.csv` class the packing as a “Refinement” and name a `prior` of
  `19.80002054006474954961…` from `Square-Packing-Second-Wave.zip/exact/n373.pin`. That
  figure is $6.09 \times 10^{-7}$ above $S$ and is itself below the standing side.
  No commit of the repository holds a file of that name.
  It was not reviewed.
- **F6 (note, Kaggle statements read only):** `benchmarks.csv` records a
  `requested_cutoff` of `19.80001993071929` and Nevska’s reported side at 50 places.
  That 50-place figure is $S$ truncated at 50 places.
  `Kaggle/result.csv` is one score row from Kaggle metric 362888901 for the author’s own
  export. No leaderboard was fetched.
  `code/metric_check.py` loads a metric notebook pinned by SHA-256 and executes it;
  neither the program nor the notebook was run or fetched.
- **F7 (note, the author’s programs):** `verify.py` returns $n(n-1)/2$ as its pair
  count, where it tests by axes only the pairs within squared centre distance 2. The
  others are decided by that exact filter, so every pair is decided.
  `verify_vertices.py` counts every pair it visits.
  `verify_package.py` refuses to run with assertions disabled, which answers the note
  the review of #1278 made on the earlier folders.
- **F8 (note, AI disclosure):** the issue and the README say GPT-6.3 Astra did the work.
  The commit that added the folder carries `Co-Authored-By: Claude Opus 5.5` and a
  `Claude-Session` trailer, as the commits reviewed for #1269, #1270 and #1278 did.
  This review ran on Claude, so it shares a system family with the trailer and none with
  the system the issue names.
- **F9 (note, identity):** the new packing tilts all 107 of its tilted squares one way,
  where the standing packing tilts 52 each way, and no symmetry pairs the two square for
  square.
- **F10 (note, neighbours):** adopting the bound moves no neighbouring count.

## Open Questions for the Owner

This review decides none of these.

1. **Credit.** How the count is credited, given the author’s request to credit
   pablodiegoo’s dataset for the starting blocks, and the holder the manifest already
   records at this count.
2. **Licence acceptability.** Whether material whose starting blocks are stated to come
   from a CC0 Kaggle dataset, published in a repository under MIT with no licence file
   in the folder, may enter the corpus, and under what notice.
3. **Kind.** Whether the count is a new arrangement or a refinement.
   The measurements are above; the folder’s own files call it a “Refinement” of the
   author’s earlier certificate (F5).
4. **The Kaggle side.** Whether and how the record notes that Nevska’s side-only
   leaderboard figure agrees with $S$ to 50 places, and what that means for priority.
   The folder states the agreement; this review fetched no leaderboard.
5. **Registration and its path.** Whether and how the bound enters the `n = 325..1024`
   partition. The review of #1271 audits that path.
6. **The `claim` value.** Whether an imported witness keeps
   `coordinate_provenance: verified` as the author wrote it (F1).
7. **The earlier certificate.** Whether the author’s `prior` at `19.80002054006475`,
   which is not published in the repository, is recorded at all (F5).

## What Was Not Checked

- The author’s programs were not run, so no offline replay of `verify_package.py` is on
  file.
- No Kaggle data was fetched: neither pablodiegoo’s dataset, nor the $n = 498$ packing,
  nor the leaderboard, nor the metric notebook.
  The derivation of the two blocks and the Nevska comparison are as the author states
  them.
- `Kaggle/n373.csv` was not compared with the witness.
- `methods/progress.csv` and the `prior` certificate were not checked against any
  packing.
- No statement about optimality, local or global, was reviewed; the README makes none.
- A commit to the source after `da4722b87cb17e8c2f1f2cb7bebf682a71f50589` is not
  covered, nor is a comment on the issue after it was read.
- The comparison is with the partition pinned on `main` at `7ee3f3cc5a`. A bound adopted
  after that commit is not in it.
- Neighbour monotonicity was read from the manifest’s sides, exact where the entry is
  rational and binary64 for its nine algebraic entries.

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The lane used
under five CPU-minutes, against a cap of 40 CPU-hours.

| Program or step | Output | Wall time |
| --- | --- | ---: |
| `r1278_exact.py --selftest` | `8/8`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1278_route1_controls_v2.py` (Route 1, Route 2, 4 controls, the standing witness; 2 workers) | valid on both routes with exact agreement, 4 of 4 controls refused by both, `ALL_OK True` | 69 s on a shared machine |
| `r1302_bookkeeping.py` | `.pin` and coordinate file equal the witness; figures and neighbours (`out/pin-equivalence.json`, `out/figures.json`, `out/custody.json`) | under 5 s |
| `devtools.contraction_margin --no-routes` | `within_margin: false` (`out/contraction-n0373.json`) | 10 s |
| `devtools.measure_identity` | `out/identity-n0373.json` | 2 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s program and receipts and none of the source’s files; an
import lane can reuse the receipts and the digests in `out/custody.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
