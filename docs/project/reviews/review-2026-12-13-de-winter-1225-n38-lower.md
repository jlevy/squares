# Joost de Winter’s Lower Bound for 38 Squares by a Reweighted Rectangle Field (#1225): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the two claims of issue
[#1225](https://github.com/jlevy/squares/issues/1225) (“Lower bound for n = 38, s(38) >
329/50 = 6.58”, filed 2026-12-12T20:09:10Z by the account `JoostdeWinter`), with
`attachments/SquareMath-s38-6.58.zip` (1,259,238 bytes, SHA-256
`c29fa4b54c77ddd6ef582d5da0db40a2cba9858efceec24b1d2cddef5b604547`) of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`:

- 38 unit squares with disjoint interiors, each free to rotate, do not fit in the closed
  square of side $329/50$, so $s(38) > 6.58$, by the field `s38/field.json.gz` (664
  rows, 25,532 bytes, SHA-256
  `6ab4be37f823968fa40ef4f5b4e3d085ece64e5aea3d8629af24662c6a84ffd3`);
- the same with side $131577/20000 = 6.57885$, by `s38/baseline/field.json.gz` (701
  rows, 112,331 bytes, SHA-256
  `8f4cecc0896de57b1d443939a5d8ed177b8c8289b469d37cad687af959caa3b3`).

Both fields have total mass $38 - 10^{-9}$. The register’s lower bound at 38 is T-375’s
$65779/10000 = 6.5779$; the claims are $21/10000$ and $19/20000$ above it.

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning, run as the blind Stage 4
mathematical and computational review lane `r1224`, which reviewed #1224 in
[its own document](review-2026-12-13-de-winter-1224-eight-lower.md) with the same
programs. The import bead is `think-hret`. The issue names GPT-6.3 Astra for the search
and the verification; the checker the package runs was written by a Claude review lane
of this project, and this reviewer is Claude (F8). The order of work and the digests are
in
[`packing/resources/web/de-winter-1225-review-2026-12-13/`](../../../packing/resources/web/de-winter-1225-review-2026-12-13/README.md);
the programs are in the packet of #1224. It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: no gap found.
Both bounds are established by the replay of this project’s r1185 checker, whose
receipts here equal yours leaf for leaf, with the premises, the bin rule and the cover
of the pose space re-decided by this review’s own exact programs.**

| Field | Side | Cells | Leaves | Least accepted box bound | Least exact unit square found |
| --- | --- | ---: | ---: | --- | --- |
| `field.json.gz` | $329/50$ | 144 | 125,102 | $1 + 2.46 \times 10^{-12}$ | $1 + 7.66 \times 10^{-4}$, turned $0.16^\circ$, inside |
| `baseline/field.json.gz` | $131577/20000$ | 144 | 112,105 | $1 + 2.62 \times 10^{-11}$ | $1 + 4.14 \times 10^{-5}$, the corner |

- **The replays match yours exactly.** `r1185_decide.py FIELD --sigma none --levels 8
  --lowest 40 --workers 2` gave `DECIDED` on all 144 cells of each field, with every
  cell’s leaf digest, box count and least accepted bound equal to `record.json` and
  `baseline/record.json`.
- **The thin bound is not a thin margin.** $1 + 2.46 \times 10^{-12}$ is where the
  branch and bound stopped splitting one box, as your README says (line 9). The rounding
  allowance in r1185’s bounds on this field is $1.19 \times 10^{-12}$, measured as the
  gap between r1185’s estimate and this review’s exact value at 432 poses; it lowers
  every bound and never raises one.
  With every mass lowered by one part in $10^9$, about 800 times that allowance, r1185
  still decides all 144 cells, with 126 more boxes (K7). The least exact unit-square
  capture found is $1.000766$.
- **What this review decided without r1185.** The premises of both fields in exact
  rationals (664 and 701 rows; 5,288 and 5,576 distinct rectangles after the eight-fold
  expansion, the first as your README says), the bin rule for every bin the leaves use,
  every cell’s leaf digest, and the cover of the reduced pose space by the leaves.
- **Your exact core value is reproduced.** The least exact core capture at r1185’s
  lowest-estimate poses is $1.0000000573201762$, your README’s line 11 to the last
  digit.
- **The baseline’s margin is at the corner.** The axis-parallel corner square of the
  6.57885 field captures $1 + 4.14 \times 10^{-5}$, below every square in r1185’s own
  list for it ($1.000625$).

Nine findings, all notes.
There are four [questions](#questions-for-the-author).

## Claims by Status

The statuses are those of the
[review of #1224](review-2026-12-13-de-winter-1224-eight-lower.md#claims-by-status).

| Claim of the issue | Status | Result |
| --- | --- | --- |
| $s(38) > 329/50$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| $s(38) > 131577/20000$ | replayed; premises, bins and cover decided | holds, given r1185’s box bounds |
| r1185 decided all 144 cells with no gaps, 79,577,305 boxes, 125,102 leaves, least bound 1.0000000000024585 | replayed | reproduced exactly |
| The baseline: 59,562,151 boxes, 112,105 leaves | replayed | reproduced exactly |
| 664 rows and 5,288 distinct rectangles after expansion | decided | true |
| The least sampled core mass is about 1.0000000573201762 | measured | $1.0000000573201762$ at the same pose |
| `fast/` gives identical leaves with 79,577,321 boxes | read only | not run; not used for either bound (F7) |
| The increase over 6.5780777 is 0.0019223 | arithmetic | true of that number, which the record does not hold (F4) |
| How the fields were built (`rebuild.py`, the linear program) | not needed | each field decides on its own |
| The search and the verification were done by GPT-6.3 Astra | read only | (F8) |

## Scope

The reading before each freeze is that of the
[review of #1224](review-2026-12-13-de-winter-1224-eight-lower.md#scope), with, for this
issue, the package’s `README.md`, `METHOD.md` and `ISSUE.md`, `MANIFEST.sha256`, and the
structure of `record.json`, `baseline/record.json` and the field files, all before the
plan freeze. After the findings freeze it read the package’s `verify.py`, `rebuild.py`,
`baseline/rebuild.py`, `spot_check.py` and `test_area.py` as programs (none opens a
network connection; the only subprocesses are `r1185_decide.py` and `gcc`), compared
`fast/` with `r1185/`, and read the triage entry for #1225 on `main` at `f0526b8482` and
the reviews on `main`, which hold no earlier review of #1225.

**Run after the findings freeze.** `rebuild.py`, `baseline/rebuild.py`,
`verify.py --saved`, `verify.py --baseline --saved`, `spot_check.py` and `test_area.py`,
once each, offline, in a copy ([After the Freeze](#after-the-freeze)). `verify.py`
without `--saved` was never run, nor `fast/r1185_decide.py`.

## Custody and Licences

- The zip was written out with `git cat-file` from a `git clone --no-checkout` at the
  pin into a directory of its own; its SHA-256 is as above, and all 26 lines of its
  `MANIFEST.sha256` match.
- Commit `f64ace07b675fbc87002afc855fa177bb4d727c4` (2026-12-12T20:07:41Z) added the zip
  alone, 1 minute 29 seconds before the issue; `attachments/SHA256SUMS` and the table of
  `attachments/README.md` do not list it (F6).
- `s38/r1185/r1185_bnb.c`, `r1185_common.py`, `r1185_cover.py` and `r1185_decide.py` are
  this project’s
  [`de-winter-n161-n188-1185-review-2026-12-10/programs/`](../../../packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/README.md)
  files byte for byte, and `s38/r1185/LICENSE` is this repository’s `LICENSE`.
  `s38/fast/r1185_bnb.c` and `s38/fast/r1185_decide.py` differ from them.
- The zip carries no licence of its own for the author’s files; the repository’s root
  licence is MIT, copyright Joost de Winter.
- The packet retains none of the package’s files.

## The Argument, Re-Derived

METHOD.md states the argument of PROOF.md of #1224 for one field, and the
[re-derivation there](review-2026-12-13-de-winter-1224-eight-lower.md#the-argument-re-derived)
applies unchanged: the contradiction and strictness (METHOD.md lines 7 and 9), the
reduction to $[T/2, T - \rho(t)]^2$ and $t \in [0, \sqrt 2 - 1]$ (lines 13 to 17), the
core of side $1 - 2z$ and its rule, which holds for every $0 < z < 3$ (line 21), the
Brunn–Minkowski bound on a box (lines 27 to 31), and the cover (line 23). The board is
$6.58$, so the rounding argument of `r1185_bnb.c`, written for coordinates up to 14,
applies as written.

How the field was found (a piecewise linear change of coordinates and a linear program
on the masses with a target of 1.0008 at sampled poses, README.md lines 48 to 50) plays
no part in the proof, which reads the field as given.

## What This Review Decided With Its Own Programs

| Field | Rows | Distinct rectangles | $n$ minus the total | Premises | Bins used | Cover |
| --- | ---: | ---: | --- | --- | ---: | --- |
| $329/50$ | 664 | 5,288 | $10^{-9}$ | true | 10,382 | covered, no gap |
| $131577/20000$ | 701 | 5,576 | $10^{-9}$ | true | 7,301 | covered, no gap |

Every cell’s leaf list has the digest its record states, and every bin used satisfies
the bin rule exactly.

**Exact samples.** As for #1224: r1185’s 120 unit squares for each field (K5), the 432
cores at its lowest-estimate poses (K6), the local minima of both float searches, 100
uniformly random squares and the corner square, each clipped in rationals.
None captures less than 1.

| Field | Exact unit squares | Least unit-square capture | Where | Least core capture at r1185’s poses | Exact minus estimate, least |
| --- | ---: | --- | --- | --- | --- |
| $329/50$ | 326 | $1.0007663342$ | $\theta = 0.16^\circ$, centre $(4.4995, 3.8949)$ | $1.0000000573$ | $1.19 \times 10^{-12}$ |
| $131577/20000$ | 326 | $1.0000413923$ | $t = 0$, the corner | $1.0000004427$ | $1.26 \times 10^{-12}$ |

## The Replays

| Field | Status | Boxes | Least accepted bound | Identical to the author’s record | CPU here (s) | CPU, source (s) |
| --- | --- | ---: | --- | --- | ---: | ---: |
| $329/50$ | `DECIDED`, 144 of 144 | 79,577,305 | 1.0000000000024585 | yes | 500.6 | 686.9 |
| $131577/20000$ | `DECIDED`, 144 of 144 | 59,562,151 | 1.0000000000261888 | yes | 455.8 | 1,311.1 |

Same program, options and comparison as for #1224. The CPU of the first run here is
inflated by other work on the machine at the time.

## The Thin Margin and r1185’s Rounding

The brief asked how much the least accepted bound, $2.46 \times 10^{-12}$ above 1,
depends on `r1185_bnb.c`’s rounding.
Four measurements answer it.

1. **What the number is.** A box is accepted as soon as its bound reaches 1
   (`r1185_bnb.c` line 341), so the least accepted bound is how far the last split of
   one box happened to clear 1. It is not the least capture of the field, and the
   author’s README says so (line 9).
2. **How large the allowance is.** Every box bound and corner estimate is deflated by
   $(N + n_{\text{act}} + 64)\, 2^{-52}$, with $N = 5{,}288$ rectangles here, about
   $1.19 \times 10^{-12}$, besides the inward $10^{-14}$ on each region.
   At all 432 lowest-estimate poses of the main field, r1185’s estimate lies below this
   review’s exact core capture, by at least $1.19 \times 10^{-12}$: the deflation term
   to three digits. The allowance works against acceptance, so the box accepted at
   $1 + 2.46 \times 10^{-12}$ had a bound of about $1 + 3.6 \times 10^{-12}$ before the
   deflation. The decision of that box needs the rounding analysis to be right to within
   that amount; A1 of the #1224 review finds it right with room.
3. **How far the field is from failing.** The least exact unit-square capture found is
   $1.000766$, and the least exact core capture at r1185’s lowest-estimate poses is
   $1 + 5.7 \times 10^{-8}$, at a level-2 bin where the core’s side is
   $1 - 8.75 \times 10^{-5}$. The unit squares have a margin of about
   $7.7 \times 10^{-4}$; the cores of the coarse bins, smaller than a unit square, have
   far less, and they are what the branch and bound must clear.
4. **Does the decision survive a larger error?** K7 multiplies every mass by
   $1 - 10^{-9}$, which lowers every capture by about $10^{-9}$: some 800 times the
   deflation term and 400 times the excess of the least accepted bound.
   r1185 still decides all 144 cells, with 125,102 leaves and the same counts by level,
   79,577,431 boxes against 79,577,305: 26 cells split a few boxes more and one cell’s
   leaf list changed. Its least accepted bound is $1 + 2.0 \times 10^{-11}$, and the cell
   that held $1 + 2.46 \times 10^{-12}$ in the replay now accepts at
   $1 + 3.1 \times 10^{-9}$. The decision rests on the field’s margin at the cores, not
   on the last $10^{-12}$ of one bound.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K1: every mass times $\varphi = 1 - 2(c_{\min} - 1)$ on the cell of the least square, eight levels, 300-second cap | not decided; an exact square below 1 | not decided: the main field reached the cap with no verdict and, rerun at two levels (added), was `REFUTED` (659,992 boxes); the baseline `REFUTED` (4,072 boxes); that square of the scaled field captures $0.999232$ and $0.999959$ exactly |
| K2: an empty margin of $1/1000$ around the board, on the cell of the least wall square, two levels | reported; an exact square below 1 expected | `REFUTED`, both fields; the square moved to the new corner captures $0.567$ and $0.218$ exactly |
| K3: every mass times $38/(38 - 10^{-9})$ | refused | `PREMISES_FAIL` and refused, both fields |
| K4: one row outside, one mass negated, the total raised by $10^{-30}$ | refused | refused, each by the named premise, both fields |
| K5: exact value at each square of r1185’s list | equal | equal, 120 of 120, both fields |
| K6: exact core capture at r1185’s lowest-estimate poses | not below the estimate by more than $10^{-9}$ | never below; above by at least $1.19$ and $1.26 \times 10^{-12}$ |
| K7 (added after the checker freeze): every mass times $1 - 10^{-9}$, all cells of the main field | decided | `DECIDED`, 144 of 144; 79,577,431 boxes, 126 more than the replay; least accepted bound $1 + 2.0 \times 10^{-11}$ |

## Trust Boundaries

As for [#1224](review-2026-12-13-de-winter-1224-eight-lower.md#trust-boundaries): the
premises, bin rule, leaf digests, cover and exact samples are this review’s own; each
leaf’s box bound is r1185’s alone, the program the author ran.

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): same implementation, tuned against it.** The issue’s “unmodified r1185
verifier” is this project’s checker, byte for byte, and the replay reproduces the
author’s receipts cell for cell.
The field was reweighted by a linear program and accepted when r1185 accepted it.
Confirmation: reproduced with the producer’s code, with the premises, bins and cover
re-implemented; the box bounds are shared.

**F2 (note): the thin accepted bound depends on the rounding only as every bound does.**
See [the section above](#the-thin-margin-and-r1185s-rounding): the allowance is
$1.19 \times 10^{-12}$ and lowers bounds; the field’s least capture found is $1.000766$.
With every mass lowered by $10^{-9}$ the field still decides (K7).

**F3 (note): the author’s run evaluated no exact unit square.** `record.json` and
`baseline/record.json` were made with `--lowest 0`, and `spot_check.py` evaluates one
core a cell. The squares this review evaluated are the measurement of each field’s
margin; for the baseline, the corner square, which r1185’s list does not reach, is the
least.

**F4 (note): the gain is stated from a number the record does not hold.** README.md line
3 and `ISSUE.md` line 3 measure the increase from 6.5780777, the side of
`predecessor.json.gz`. The register’s bound at 38 is T-375’s 6.5779, so the gains are
$21/10000$ (329/50) and $19/20000$ (131577/20000).

**F5 (note): the README’s account of where r1185 came from.** README.md line 46 says the
#1060 archive supplied the r1185 code, licence and audit wrapper.
The triage found no r1185 file in #1060’s attachments; r1185 is this project’s,
published with the review of #1185 on 10 December, and the same files are in #1224’s
zip.

**F6 (note): custody of the zip.** It is not in `attachments/SHA256SUMS` or the table of
`attachments/README.md`, and it holds no licence for the author’s files; the
repository’s root licence is MIT.

**F7 (note): `fast/` was not examined.** METHOD.md lines 33 to 45 describe a single-cut
area shortcut and a $10^{-12}$ reserve, with coordinates in $[0, 7]$. Neither bound uses
it, and nothing of it was run here.
*After the freeze:* `test_area.py` ran its shortcut
([After the Freeze](#after-the-freeze)).

**F8 (note): one system family with this review.** The issue and README.md line 46 say
GPT-6.3 Astra did the search and the verification; the checker was written by a Claude
review lane of this project; this reviewer is Claude.

**F9 (note): the baseline is superseded if the main bound stands.** $131577/20000$ is
$23/20000$ below $329/50$; both are decided by the same route.

## Things That Did Not Go to Plan

The
[review of #1224](review-2026-12-13-de-winter-1224-eight-lower.md#things-that-did-not-go-to-plan)
lists what applies to both issues: three programs written after the checker freeze, a
second, denser float search, and K2 stopped at eight levels and rerun at two.
Three things concern this issue alone.

- **K7 was added after the checker freeze**, to measure what the plan’s audit (A1) could
  only read: whether the main field’s decision depends on the last $10^{-12}$ of r1185’s
  bounds.
- **K1 on the main field reached its 300-second cap** at eight levels without a verdict:
  the scaled field fails over a wide region, since every one of the 20 lowest local
  minima each float search listed lies between 1.000766 and 1.0008, the target of the
  field’s linear program, and scaling by $\varphi = 0.99847$ takes each below 1. It was
  rerun on the same cell at two levels, as K2 was, and refuted in 5 seconds.
- **The first replay of the main field ran under load.** Its 500.6 CPU-seconds, against
  455.8 for the larger baseline run, measure the shared machine as much as the run.

## Questions for the Owner

This review decides none of these.

1. **Confirmation.** As for #1224: a replay of this project’s checker, the producer’s
   own, with premises, bins and cover re-decided (F1). Which `C` rung that supports is
   the owner’s.
2. **The baseline.** Whether $131577/20000$ is recorded at all once $329/50$ stands
   (F9).
3. **Significance.** S3 is confirmed below.

## Questions for the Author

1. Where was the 6.5780777 certificate published (F4)?
2. Which archive supplied the r1185 code you ran (F5)?
3. Would you list the zip in `attachments/SHA256SUMS` and the attachments README, and
   state its licence (F6)?
4. Is GPT-6.3 Astra, as the issue says, the AI assistance to record?

## Verdict

**Both bounds hold, given the box bounds of r1185.** $s(38) > 329/50$ and
$s(38) > 131577/20000$: replayed with this project’s checker, the producer’s own, with
receipts equal to the author’s leaf for leaf; premises, bin rule, leaf digests and the
cover decided independently in exact arithmetic; no exact square below 1; the thin
accepted bound explained and shown not to rest on the rounding allowance (K7).
Confirmation: reproduced with the producer’s code, with named components re-implemented.

## After the Freeze

Written after the findings freeze (`dba06250e8`), from the reading and runs listed under
[Scope](#scope).

**No earlier review to compare.** `main` at `f0526b8482` holds no review of #1225. Its
triage entry read the least accepted bound, $2.5 \times 10^{-12}$ above 1, as meaning
that “the outward rounding of r1185_bnb.c carries the result”.
K7 measured the opposite: with every mass lowered by $10^{-9}$ the field still decides
([above](#the-thin-margin-and-r1185s-rounding)). The same entry notes that the record
has no second whole-pose checker sharing no kernel with r1185, and this review does not
supply one: each leaf’s box bound is r1185’s.

**The package’s quick checks pass here.** Each was run once in a copy with the project’s
interpreter, `-IBu` and an empty environment, offline; about 13 CPU-seconds in all.

| Program | Output |
| --- | --- |
| `rebuild.py` | `PASS reconstructed the exact field at 329/50` |
| `baseline/rebuild.py` | `PASS reconstructed 6.57885 with unchanged masses` |
| `verify.py --saved` | 144 cells, 125,102 leaves, 79,577,305 boxes, 664 rows; 144 damaged covers rejected |
| `verify.py --baseline --saved` | 144 cells, 112,105 leaves, 59,562,151 boxes, 701 rows; 144 damaged covers rejected |
| `spot_check.py` | least sampled core mass $1.0000000573201762$ |
| `test_area.py` | 5,000 area lower bounds of `fast/` against rational clipping |

The two `--saved` audits run `r1185_cover.py` on the stored leaves and trust their
bounds, as their output says; with `spot_check.py` they repeat checks this review made
with its own programs.
The two rebuilds are the author’s construction from `predecessor.json.gz` and
`weights.json`, which this review did not attempt.

**`fast/`.** `fast/r1185_decide.py` differs from r1185’s only in compiling with `-O3`
for `-O2`; `fast/r1185_bnb.c` adds one function, a shortcut for a rectangle that one
side of the core may cut, called in place of `area_lo`. Neither bound uses it, and F7
stands.

**Changed above after the freeze:** the Scope paragraphs on reading and running, and a
pointer at the end of F7. No verdict or grade changed.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

**Kind:** `lower-bound`, one count, two certificates.
As the source presents them, the main field reweights the author’s #1060 field at 38
after a change of coordinates, and the baseline moves that field’s rectangles with its
masses unchanged (README.md lines 46 to 56). As this review decided them, each is a
statement about one explicit density and depends on no registered result.

- **Verification (`V`):** each bound has a machine certificate that replays, the
  predicate of `V3`.
- **Confirmation (`C`):** one complete replay of each, reproduced with the producer’s
  code, which is this project’s registered verifier `V-de-winter-1185-review-slit-bnb`,
  with the premises, bin rule, leaf digests and cover re-decided by this review’s own
  programs and the box bound shared (F1).
  [result-import.md](../../../packing/campaign/result-import.md) asks for one complete
  replay for `C3`; the relation to record is the owner’s.

**Significance:** `S3`, confirmed: a raise of $21/10000$ over T-375 (`S4`) at one count,
of the kind T-380 (`S3`, two counts) and T-391 (`S3`, one count) were scored.
The baseline adds nothing of its own once the main bound stands (F9).

**Novelty:** both values are new against the register; the main bound supersedes the
baseline.

**Credit as the source states it:** the issue names no credit in words; it starts from
“the n = 38 rectangle field in #1060 by Joost de Winter after Hiroaki Hosono”, as
README.md line 46 does.
AI assistance as stated: GPT-6.3 Astra did the search and the verification.

## What I Ran

The host, interpreter and accounting are as in the
[review of #1224](review-2026-12-13-de-winter-1224-eight-lower.md#what-i-ran).

| Run | Result | CPU (s) |
| --- | --- | ---: |
| `r1185_decide.py`, both fields, all 144 cells, eight levels, two workers | `DECIDED`, identical to the author’s records | 956, and 9 outside the branch and bound |
| `r1224_receipts.py`, `r1224_sample.py exact`, `r1224_cover.py`: digests, bins, K5, K6, cover | as above | 21 |
| `r1224_sample.py premises`, `r1224_controls.py k4`, and K3 | as above | 1 |
| `r1224_sample.py search`, twice, and the corner squares | none below 1 | 33 |
| K1, K1b and K2 | as in the controls | about 300, nearly all K1 on the main field, which ran to its cap |
| K7: `r1185_decide.py`, all cells, every mass times $1 - 10^{-9}$ | `DECIDED`, 144 of 144 | 492 |
| The package’s six quick checks, after the freeze | all pass | 13 |

About 1,820 CPU-seconds, 0.51 CPU-hours; the lane’s total is in the review of #1224.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the zip at the pin, with the digests above; it
  is not in `attachments/SHA256SUMS` (F6). The deciding program is the retained
  `r1185_decide.py` (`V-de-winter-1185-review-slit-bnb`), unchanged.
  The receipts are `out/decide-38main.json.gz` and `out/decide-38base.json.gz` in this
  review’s packet, with their `compare-`, `leaves-`, `cover-` and `check-` files, and
  K7’s `out/k7-r1185-38main.json.gz`.
- **The baseline** is $23/20000$ below the main bound; whether to record it is the
  owner’s (F9).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
