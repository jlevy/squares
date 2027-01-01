# Goregaokar’s Claim That $s(55) \ge 997/128$ by a Measure of Shifted Directional Selectors (#1537): Stage 4 Review With a Replay, a Second Coverage Checker and 31 Altered Witnesses

**Date:** 2026-12-31 to 2027-01-01 UTC. **Subject:** issue
[#1537](https://github.com/jlevy/squares/issues/1537) (“s(55) >= 997/128: registration
request”), filed 2026-12-31T18:21:44Z by `Manishearth`, open with the label `intake` and
no comment when read again on 2027-01-01. Its credit name is Manish Goregaokar.
It is the reporter’s second report by this method, after
[#1526](https://github.com/jlevy/squares/issues/1526), $s(57) \ge 2027/256$, which
[the review of #1526](review-2026-12-31-goregaokar-1526-s57-selector.md) covers.
The issue credits Joost de Winter for the method
([#1485](https://github.com/jlevy/squares/issues/1485), building on
[#1454](https://github.com/jlevy/squares/issues/1454)) and for the standing bound
([#1325](https://github.com/jlevy/squares/issues/1325)), and says the witness, the Rust
verifier and the Lean file were made “using agents (mostly Gemini models + some Claude
Opus)”.

**The material is public and was read.** The verifier, the proof text and the Lean files
are, byte for byte, the ones the review of #1526 read; the witness and its folder are
new.

| Pinned object | Identity |
| --- | --- |
| The source | [Manishearth/agentic-math@67ac3f55](https://github.com/Manishearth/agentic-math/tree/67ac3f55697211c403ba742934e9b0cd943397a3), commit `67ac3f55697211c403ba742934e9b0cd943397a3` (2026-12-31T11:27:30Z, the 52nd commit, one author), tree `80e69a5226f017b6aec39996910947b5ada0e2c9`, 112 files; Apache-2.0, stated by `LICENSE` (SHA-256 `c71d239d…0ab4`, the file of the #1526 pin) and by `license = "Apache-2.0"` in the crate’s `Cargo.toml` |
| The witness | `squares/lower/n55/witness.json`, 258,195 bytes, SHA-256 `54d2149e6f228fc4c19ad3e6766e5508f6c29499049e31e7d0f2ea97957fe0b8`, as the issue states it; Git blob `2d5784ce9242c5082554627c8516bebb03578cde`; folder tree `e0bf96c2002382167f92b4878a27810f979f296c` |
| The folder’s notes | `squares/lower/n55/README.md` `95ba555d…8b4a`; `SHA256SUMS` `76a2c180…9166` |
| The proof text | `squares/lower/n57/PROOF.md` `3649b5da…c47d`, unchanged from the #1526 pin; the folder for 55 has no proof text of its own |
| The verifier | `squares/rust/selector-verify/`, tree `77ecd7fc5c125e317952ce10832a0b6c01b1e2c0`, the tree of the #1526 pin: six source files of 2,741 lines, `Cargo.toml` `4b841e61…6451`, `Cargo.lock` `1f07c760…ba07` |
| The Lean deduction | `squares/lean/Squares/Lower/Selector.lean` `a3669b5b…3f6b` and `Squares/Geometry.lean` `5288b869…5425`, both unchanged from the #1526 pin, as are the Lean project’s three configuration files |
| The head when read | `ff019061527d` when first cloned, 13 commits past the pin; `918627f148fc` when cloned again on 2027-01-01, 23 commits past it. Commit `41e0d5dd` of 2026-12-31T21:38:00Z, after the issue, rewrites the verifier (F9) |

**Reviewed at:** `main` at `07d252f638` (the commit the issue cites), merged with `main`
at `2df43bf2a5` before the last push.
That merge brings the issue’s row in `result-requests.yaml`, at triage pending under
bead `think-5ggg` with nothing retained or registered, and no review of it.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 review lane `lane-r1537` (bead `think-w2m8`). The issue says the reporter’s
agents were mostly Gemini models and in part Claude Opus, so this reviewer’s family
overlaps part of the assistance the work had (F13). The coverage checker this review
adds was written by the same reviewer in the same session, after reading the reporter’s
proof text and verifier.
Programs, digests and receipts are in
[`packing/resources/web/goregaokar-1537-review-2026-12-31/`](../../../packing/resources/web/goregaokar-1537-review-2026-12-31/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit, order
or novelty.

## Verdict

**The computation the claim rests on reproduces here in full, with the program the
review of #1526 read line by line.** The verifier, built from the pinned source against
its locked dependencies and run with no network and an empty environment, certified
580,766 boxes with none left uncovered and none discarded, to depth 40, and printed
`VERDICT: VERIFIED — s(55) >= 997/128`. Every count of its eight slabs equals the
issue’s and the source’s. The witness is the stated file.
Its mass with all eight images is $118104096225/2^{31} = 54.99650548\ldots$, below 55 by
$7504415/2^{31}$. The claim is $s(55) \ge 997/128$, not strict, and that is what the
argument gives; $997/128$ exceeds the standing $48649389/6250000$ by exactly
$258013/50000000$.

**Coverage was also decided here by a second program that shares no code with the
reporter’s, which the review of #1526 did not have.** `r1537_cover`, written for this
review in C++ with binary64 arithmetic rounded outward, bounds the claim on boxes that
tile the whole domain $[R(t), L/2]^2 \times (0, 1]$. It certified 880,907 boxes with
none left uncovered, to depth 56, in 396 CPU-seconds, and checked the mass in exact
integers: exit 0. Its partition, its bounds for the terms in $1/t$, its arithmetic and
its search are its own (F4).

**That second decision has one author and no reader.** The program is 1,054 lines
written in this session by this reviewer, who had read the reporter’s proof text and
verifier first, so it is an independent implementation and not a clean-room one.
It shares the mathematics: the reduction of a claim to 18 directions, the corner
principle for a sum of concave bounds, and the clamp $\min(\text{length}, k \cdot
\text{margin})$ at the vertical axis.
An error in that mathematics would be common to both programs.
What tests it: on 1,800 boxes its bound never exceeds the claim that an exact evaluator
finds inside, and it refuses every one of 27 tables that are not certificates, each also
at the very tile the evaluator names (F5, F7).

**The two programs agree on how much room the table has.** Both accept it with the
threshold raised to $1.00007$, and both refuse it at $1.0001$. The evaluator finds a
tile that claims $1.0000747$, at $45°$ beside $(2.68367, 3.52252)$. So the least claim
lies between $1.00007$ and $1.0000747$, against a threshold of 1 (F6).

**Nothing in the claim’s files weakens a check that the review of #1526 read.** The
verifier’s tree, the proof text and the Lean files are identical at the two pins; the 39
files that differ are the new folder for 55, material for a claim about 42 squares that
this issue does not make, CI configuration and notes (F2). The source’s head has since
replaced the verifier’s core with a faster one.
The issue pins the earlier program, which is what was replayed; the later one was
neither read nor run (F9).

Nothing found blocks the claim.
What remains is that both decisions of coverage follow one method, whose only readers on
`main` are this reviewer’s two reviews.

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Replayed here* means the reporter’s program, read first, was run here and gave the
stated result. *Verified by reading* means read in the source at the pin and checked by
no program. *Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1537 | Status | Result |
| --- | --- | --- |
| “Lower bound $s(55) \ge \frac{997}{128} = 7.7890625$ for unrestricted unit-square packings with independent rotations and disjoint interiors” | mass and coverage verified here by an independently re-implemented checker, and replayed here with the reporter’s; the deduction from them proved in Lean, built for the review of #1526 from the same files | F1, F3, F4; the link from the checked quantity to the Lean definition is by reading |
| Both lower lanes at 55 hold $48649389/6250000$, from de Winter’s `T-440` | verified here | `packing/frontier/n-055.md` and `T-440` at `V3/C3`; `main` records it as strict |
| The improvement is $258013/50000000 = 0.00516026$ | verified here | exact; the side is below the verified upper bound $7.94577100750392$ by $0.1567$ |
| “828-segment” measure, “443 zero-shift line-measure segments and 385 segments with non-zero 14-ray shifts” | verified here | F3 |
| “threshold $\theta = 1$ and exact $D_4$-symmetrized total mass $M = 118{,}104{,}096{,}225/2{,}147{,}483{,}648$”, margin $7{,}504{,}415/2{,}147{,}483{,}648$ | verified here | F3; three programs agree |
| The repository, the pin and the licence | verified here | Apache-2.0 by `LICENSE` and `Cargo.toml`; the head has moved (F9) |
| The witness’s SHA-256 | verified here | equal; LF line ends, as `.gitattributes` asks |
| `sha256sum -c squares/lower/n55/SHA256SUMS` | replayed here | 9 of 9 `OK` at the pin; at the head the file lists other digests for four source files (F9) |
| “exact `BigRational` structural and total-mass check”, “exact `i128` fixed-point (`SCALE = 2^40`, zero floating-point decisions in any bound, release `overflow-checks = true`)” | verified by reading, in the review of #1526 | the same six files |
| “3D adaptive 8-corner concave branch-and-bound over $[R(t), L/2]^2 \times (0, 1]$ using Step 6 near-critical affine charts on $(0, 1/128]$ and 7 regular slabs” | verified by reading, in the review of #1526 | “concave” as in F6 of that review |
| “`580,766` verified boxes, `0` pruned, `max_depth = 40`, `0` uncovered boxes” | replayed here | equal, slab by slab |
| “`695.084s` on 4 threads” | not checked | 256 s here on one thread, 250 CPU-seconds (F11) |
| “`12/12` `cargo test --release` tests pass, including negative soundness tests” | replayed here | 12 passed, 0 failed |
| The CI run on `67ac3f5` | not checked | the run was not opened |
| Lean “proves the abstract directional-selector counting reduction (`Squares.Lower.selectorMeasure_no_packing_lt` …) with zero `sorry` and zero `native_decide`” | verified for the review of #1526; not rebuilt here | `Selector.lean`, `Geometry.lean` and the project files are byte-identical to those built there (F12) |
| “`Squares/Verify.lean` reports only `[propext, Classical.choice, Quot.sound]`, and `lake env leanchecker Squares.Verify` exits `0`” | not checked | `Verify.lean` imports the whole library and gained three lines for a claim about 42 since the #1526 pin; neither review built it |
| The Lean CI run on `620d747`; “`squares/lean/` unchanged since” | the run not opened; the difference verified here | `git diff 620d747 67ac3f5 -- squares/lean` is empty |
| “`selector-verify` is the sole checker in the repository for the concrete 3D coverage step” | verified by reading | true at the pin |
| “No second independent coverage checker is included in the repository” | verified by reading | true; this review’s packet now holds one (F4) |
| “Uses the 14-ray directional-selector framework introduced by Joost de Winter in #1485” | verified by reading, in the review of #1526 | F2 of that review |
| “Developed by Manish Goregaokar using agents (mostly Gemini models + some Claude Opus)” | not checked | as the issue states it; `ATTRIBUTIONS.md` names Gemini only (F13) |

## Scope and Order of Work

The brief for this review asked for what the review of #1526 left open, above all an
independent decision of coverage, and for the source’s difference from the pin read
there.

1. **Before the source was cloned** the lane read the issue as data, the Stage 4 section
   of `result-import.md`, the case file for 55, `T-440`, and the review of #1526 with
   its packet.
2. **Custody, with nothing run.** The repository was cloned without checkout and the pin
   checked out into a fresh directory; file list, sizes, digests, licence, `SHA256SUMS`,
   the history and the difference from the #1526 pin were read.
3. **The replay.** The crate is the tree the review of #1526 read in full, so it was
   built and run without a second reading; then the source’s tests and this lane’s mass
   program.
4. **The evaluator and the first search.** `r1537_claim.py` is the evaluator of the
   review of #1526, unchanged but for its name; its self-tests were run on this table,
   and then a search for a tile of least claim.
5. **The second checker.** `r1537_cover.cpp` was written after steps 1 to 4, from the
   definition of a claim and a derivation of box bounds that the
   [packet’s README](../../../packing/resources/web/goregaokar-1537-review-2026-12-31/README.md#the-second-checker)
   gives in full. Its author knew the reporter’s verifier from the review of #1526.
   Nothing was copied from it, and what is shared as mathematics is listed under
   [The Second Coverage Check](#the-second-coverage-check).
   It went through three designs before its search finished; the packet keeps the last,
   and the README says what the earlier ones lacked.
6. **Tests of the checker** against the evaluator on boxes of several sizes, then the
   complete run.
7. **Controls.** 31 altered copies of the witness, each run through both checkers; then
   the checker alone at each recorded deficient tile, on the altered copy and on the
   original.
8. **The tightest place**, from the boxes the checker could not certify at a raised
   threshold, and the control made from it.
9. **One line of the checker was then rewritten**, so that a rule it relies on holds by
   construction and not by an argument about which branch can be reached.
   The complete run, the checker’s half of all 31 controls and its tests were repeated
   with that build, with equal counts; the packet keeps those receipts.
10. **The source’s head** was read again on 2027-01-01, for what had changed.

The complete run and every control used the reporter’s unmodified source.
No copy of the verifier was changed.

## The Claim Against the Record on `main`

At `main` the case file `packing/frontier/n-055.md` holds $48649389/6250000 =
7.78390224$ in both lower lanes, and $7.94577100750392$ as the verified upper bound
($7.94577100750391$ reported).

| Entry | Kind | Class | What it holds |
| --- | --- | --- | --- |
| `T-440` | lower bound | `V3/C3` | de Winter’s $s(55) > 48649389/6250000$ (#1325), by an area-density certificate replayed with his verifier |
| `T-576` | optimality | `V0/C0` | de Winter’s $s(58) = 8$ (#1485), the method this claim uses; neither the argument nor `verify.cpp` audited or run on `main`; review bead `think-x5cg` |
| `T-577`, `T-578` | optimality | `V0/C0` | de Winter’s $s(93) = 10$ and $s(217) = 15$ (#1486), same program |

No register entry and no review names #1537. Its row in `result-requests.yaml`, entered
while this review ran, holds the claim as stated and not checked, at triage pending
(`think-5ggg`), and names this review’s bead.
The claim contradicts nothing recorded: $7.78390224 < 7.7890625 < 7.94577100750391$. The
case stays open either way.

**Order of reports.** The owner’s rule of 14 October 2026 is written for upper bounds at
one count; read for lower bounds, it asks whether a stronger report at 55 came first.
None did. No open issue other than #1537 states a bound at 55, and no other row of
`result-requests.yaml` holds one that exceeds $7.78390224$. The open reports nearest in
count are #1526 (57, the same reporter), #1524 (54) and #1523 (53).

**Is this a kind of measure `main` has reviewed?** As the review of #1526 found: the
counting argument is one `main` has reviewed, for Karakuş’s integrated selectors of
#1333; the claim test for fourteen independent ray values is one `main` has recorded
and, outside these two reviews, not reviewed.
No shifted row of this witness is of the narrower kind either: in none do the values on
the parameter-4 rays interpolate their neighbours.

## Material and Identity

- **The clone.** One directory, made for it; `git clone --no-checkout`, then the pin.
  Nothing in the clone was run before it was read, and what was run ran with an empty
  environment, no credentials and no network interface.
- **The files.** 112 files at the pin.
  The claim uses `squares/lower/n55/` (3 files, 264,228 bytes), the proof text of the
  folder for 57, the crate `squares/rust/selector-verify/` (8 files), and two Lean files
  with the Lean project’s three configuration files.
- **The witness.** JSON, one object: `schema`, `n = 55`, `side_num = 997`,
  `side_den = 128`, `threshold_num = threshold_den = 1`, `coord_denom = 256`,
  `weight_denom = 67108864`, `shift_denom = 128`, and 828 rows, each with a height
  `h_num`, an interval `a_num`, `b_num`, a weight and two lists of seven shift values.
  It has LF line ends, 19,885 of them, so the defect F10 of the review of #1526 does not
  apply to this file. Git still reports the witness for 57 and
  `squares/upper/witnesses/n536.json` as modified in a fresh checkout.
- **`SHA256SUMS`** covers the witness, `Cargo.toml`, `Cargo.lock` and the six source
  files, with paths from the repository’s root; all nine verify at the pin.
  It does not cover `PROOF.md` or the folder’s `README.md`.
- **Against the pin of #1526 (F2).** `git diff 28c6d3c7 67ac3f55` names 39 files, 46,570
  lines added and 13 removed.
  None is in the crate, in `squares/lower/n57/` or under `squares/lean/Squares/Lower/`:
  those three trees have equal object names at the two pins, and so do `Geometry.lean`,
  the Lean project’s configuration files and `LICENSE`. What differs: the folder for 55;
  a folder `squares/lower/n42/`, a crate `squares/rust/mark-cover/` and
  `squares/lean/Squares/Cases/N42.lean` for a claim about 42 squares; `Squares.lean` and
  `Verify.lean`, which import and print the axioms of that module; graph-theory files;
  three CI workflows, one of which gains a job `verify-n55`; and notes.
- **Licence and disclosure.** Apache-2.0. `ATTRIBUTIONS.md` credits de Winter for the
  method at 57 and 55, this project for frontier data under CC BY 4.0, and says the work
  was done “with substantial assistance from AI coding agents (Google Gemini models via
  Antigravity)”.
- **Retention.** The licence allows keeping the witness.
  This packet keeps none of the source’s files all the same, as the packet for #1526
  does: the witness and the source are recorded by digest, and whether they are retained
  is put to the owner.

## The Argument

**The theorem.** Let $L = 997/128$. For every $L' < L$, 55 unit squares with disjoint
interiors do not fit in a square of side $L'$. Hence $s(55) \ge L$.

The argument is that of the review of #1526, section
[The Argument, From the Table to the Claim](review-2026-12-31-goregaokar-1526-s57-selector.md#the-argument-from-the-table-to-the-claim),
with 55 for 57 and this table for that one.
The proof text is the same file.
In short: a *row* is a height $h$, an interval $[a, b]$, a weight $w$ and a shift $f$
given on fourteen rays; it stands for the selectors $q_X(v) = X v_1 + h v_2 + f(v)$,
$X \in [a, b]$. A closed unit square *claims* $q_X$ when $q_X(v)$ lies in the square’s
shadow along every direction $v$, and its *claim* $W$ is the sum, over the rows and the
eight images of the square under the symmetries of the board, of $w$ times the length of
the set of $X$ it claims.

| Step | In my words | Status for this claim |
| --- | --- | --- |
| 1. Room | A packing in side $L' < L$, dilated and turned by one small angle, gives 55 disjoint closed tiles in $[0, L]^2$, none parallel to the board | proved in Lean for any $n$ and $L$; built for the review of #1526 from the same files |
| 2. Exclusivity | Two disjoint closed tiles claim no selector in common | proved in Lean, as above |
| 3. Counting | The 55 claims total at most $M = 8 \sum w (b - a)$, so if $W \ge \theta$ on the tiles with centre in $[R(t), L/2]^2$ and slope $t \in (0, 1]$, then $55\,\theta \le M$ | proved in Lean, with coverage as a hypothesis |
| 4. Eighteen directions | For a row with a shift, the shadow condition need only be tested on the two axes, the fourteen rays and the tile’s two edge normals | proved by reading, in the review of #1526; tested here on 300 intervals of this table against 520 directions |
| 5 to 7. Boxes | A lower bound for $W$ on a box of positions and slopes, from values at its corners | two derivations: the reporter’s, read for #1526, and this lane’s own for `r1537_cover` |
| Coverage | $W \ge 1$ on the whole domain | verified here by `r1537_cover`, 880,907 boxes; replayed here with the reporter’s verifier, 580,766 boxes |
| Mass | $M = 118104096225/2^{31} < 55$ | verified here, by two of this lane’s programs and the reporter’s |

**What every checker here assumes.** Steps 1 to 3 as Lean states them; Step 4, which is
in no proof assistant; and that the quantity each program bounds is the `claimedWeight`
of the Lean file, which is established by reading the definitions side by side.
An error in Step 4 or in that reading would pass both coverage checkers and the
evaluator, since all three take the claim of a tile on a shifted row to be the length
left by the 18 conditions.
The evaluator’s second self-test bears on Step 4 directly: points inside the interval it
computes pass the defining inequality at 520 further directions, and points just outside
fail it.

**Strictness.** The claim is $\ge$ and the argument gives $\ge$: Step 1 needs $L' < L$.
`T-440` is recorded as strict at a smaller number, so no question of strictness arises
between them.

## The Verifier

The crate is the tree the review of #1526 audited:
`77ecd7fc5c125e317952ce10832a0b6c01b1e2c0` at both pins.
Its sections
[What It Decides, and in What Arithmetic](review-2026-12-31-goregaokar-1526-s57-selector.md#what-it-decides-and-in-what-arithmetic),
[The Audit, by Reading](review-2026-12-31-goregaokar-1526-s57-selector.md#the-audit-by-reading)
and [What It Assumes](review-2026-12-31-goregaokar-1526-s57-selector.md#what-it-assumes)
apply word for word, and this review adds no second reading.
Three things there matter for a new table, and each holds for this one:

- **Nothing about the claim is built in.** The count, the side, the threshold and the
  three denominators are read from the witness.
  Here `coord_denom` is 256 where the table for 57 has 512; the controls that raise the
  side by $1/256$ and by $1/128$ are refused.
- **The small-tilt charts.** The program takes for the strips’ width the largest power
  of two, at most $1/128$, at which neighbouring strips do not overlap.
  For this table that is $1/128$, and the run has the eight slabs the issue names.
  Three controls that move a height or the side change it to $1/512$, and the run then
  has a ninth slab, $(1/512, 1/128]$.
- **Overflow aborts.** The run finished, so no product left 128 bits.

## The Table Without the Verifier

`programs/r1537_mass.py`, standard library only, exact rationals:

| Quantity | Value |
| --- | --- |
| Rows | 828: 443 with no shift, 385 with one; 385 distinct shifts |
| Heights | 96 distinct, from $69/128$ to $997/256 = L/2$ |
| Intervals | $a \ge 37/128$, $b \le L/2$; lengths $10/256$, $27/256$ and $54/256$; no two rows of one height and shift overlap |
| Weights | all positive, at most $34486119/2^{25}$ |
| Shifts | at most $160/128$ in absolute value |
| Mass of the rows | $118104096225/2^{34}$ |
| With eight images | $M = 118104096225/2^{31} = 54.99650548445061\ldots$ |
| $55 - M$ | $7504415/2^{31} = 0.00349451554\ldots$ |
| Of which rows with a shift | $7102827907/2^{29} = 13.2300\ldots$ |
| $997/128 - 48649389/6250000$ | $258013/50000000$ |
| Critical coordinates in $[1/2, L/2]$ | 103, at least $5/256$ apart |

**The evaluator.** `programs/r1537_claim.py` is the evaluator of the review of #1526: it
computes the claim of a tile from the definition, in exact rationals, and shares no code
with either coverage checker.
Its four self-tests were run on this table (`out/selftest.txt`).

**The search** (`programs/r1537_scan.py`, `out/scan.txt`). 600,000 random tiles in the
domain, with the same mixture of walls, corner and small tilts as for #1526: the least
claim is $1.000358$, 82 are below $1.001$, the median is $1.038$, and none is below 1.
Descents from the 300 lowest, with the 40 lowest ends evaluated exactly: least
$1.000232632$ at $(x, y, t) = (3.434032, 2.581758, 0.289752)$. As for #1526, this search
did not find the tightest place.

**Where the checkers find the table tightest.** With the threshold raised to
$10001/10000$ both checkers refuse the table, each in the range of slope $(1/2, 1]$
alone. `programs/r1537_tight.py` evaluates the claim at the middle of the eight boxes
`r1537_cover` could not certify there and descends from each (`out/tight.txt`):

| Least exact claim | Near $(x, y)$ | Slope $t$ |
| --- | --- | --- |
| $1.000074663$ | $(2.683669, 3.522518)$ | $1$ to nine decimals |
| $1.000232632$ | $(3.434032, 2.581758)$ | $0.289752$ |
| $1.000323098$ | $(0.523731, 3.272547)$ | $0.048704$ |

No exact claim is below 1. The first is a tile at $45°$; the other two are from the
first search.

## The Complete Run

Built with `cargo build --release --locked --offline -j 1` after one `cargo fetch
--locked` into a private directory; 25.9 s, exit 0; `rustc` and `cargo` 1.100.1. The
run:

```sh
unshare -n env -i PATH=/usr/bin:/bin selector-verify verify witness.json --threads 1
```

It differs from the documented `cargo run --release -- verify …` in two ways: the binary
is run directly, and `--threads 1` keeps it to the one core this lane had.

| Slab | Tilt range | Root boxes | Certified, stated | Certified, here | Depth, stated | Depth, here | Uncovered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (Step 6) | $(0, 1/128]$ | 94,864 | 108,309 | 108,309 | 19 | 19 | 0 |
| 1a | $(1/128, 1/64]$ | 100 | 91,298 | 91,298 | 33 | 33 | 0 |
| 1b | $(1/64, 1/32]$ | 100 | 73,918 | 73,918 | 40 | 40 | 0 |
| 1c | $(1/32, 1/16]$ | 100 | 70,602 | 70,602 | 36 | 36 | 0 |
| 1d | $(1/16, 1/8]$ | 100 | 52,346 | 52,346 | 32 | 32 | 0 |
| 2 | $(1/8, 1/4]$ | 100 | 37,196 | 37,196 | 28 | 28 | 0 |
| 3 | $(1/4, 1/2]$ | 100 | 58,396 | 58,396 | 28 | 28 | 0 |
| 4 | $(1/2, 1]$ | 100 | 88,701 | 88,701 | 31 | 31 | 0 |
| **All** |  | 95,564 | 580,766 | 580,766 | 40 | 40 | 0 |

Exit 0; 256.5 s of wall time and 249.9 CPU-seconds.
The mass and margin it prints equal F3’s. The source’s own tests,
`cargo test --release --locked --offline -j 1`: 12 passed, 0 failed, 19 CPU-seconds.

## The Second Coverage Check

### What It Decides

`r1537_cover cover witness.json` exits 0 only if both hold for the table it reads:

- **mass**, in exact integers of 128 bits: $8 \sum w (b - a) < n\theta$;
- **coverage**: every unit square with centre in $[R(t), L/2]^2$ and slope $t \in (0,
  1]$, $R(t) = (1 + t)/(2\sqrt{1 + t^2})$, claims at least $\theta$ from the rows and
  their eight images.

That is the whole of what the reporter’s verifier decides, so this is a complete second
decision and not a sample.
Nothing about the claim is built in: the count, the side, the threshold, the rows and
the denominators are read from the witness.
The reader accepts only integers, and only tables whose four denominators are powers of
two, so that every number of the table is a binary64 number exactly.

### How

A box is a range of slope $[t_0, t_1]$ and, for each coordinate, two edges that are
lines in $t$. For each box the program computes one number and proves it a lower bound
for the claim of every tile of the box that lies in the domain.
A box whose number is at least the threshold is certified; any other is halved along one
axis, down to depth 90, and one box left at that depth fails the run.
The derivation is in the
[packet’s README](../../../packing/resources/web/goregaokar-1537-review-2026-12-31/README.md#the-second-checker).
Its outline:

1. **A piece** is one row under one image.
   What a tile claims on it is the length left by the 18 conditions of Step 4, and is
   never negative. The bound for a piece is $w \cdot \min(U - \Lambda, k m)$, where $U$
   is the least of the upper ends, $\Lambda$ the greatest of the lower ends, $m$ the
   margin of the condition at the vertical axis, and $k \ge 0$ a factor the program is
   free to choose. Where $m < 0$ the tile claims nothing and the bound is negative; where
   $m \ge 0$ the bound is at most the length.
2. **In position.** At a fixed slope every end is linear in the centre and $m$ is linear
   in it, so the bound of a piece is concave in the centre, and so is any sum of such
   bounds with weights in $[0, 1]$. The sum over a box’s cross-section is therefore
   least at one of its four corners.
3. **In slope.** Along each of the four corner paths of a box, every end is replaced by
   a function that is on the right side of it and is concave (for an upper end) or
   convex (for a lower end) in $t$. The sum is then concave along each path and is least
   at one of the path’s two ends.
   Eight values decide the box.
4. **Rounding.** Every operation is rounded toward the side that lowers the bound.

What replaces an end in step 3 depends on the end.
The rays’ half widths and the flat edge normal are lowered by a penalty $C\,\Delta
t^2/8$, with $C$ an enclosure of the exact second derivative over the box’s range of
slope.
The steep edge normal has the form $c_x + D_1 + D_0/t \pm g(t)$ along a path, with
$g$ concave: where $D_0/t$ is concave it is used as it is, where it is convex it is
replaced by a tangent line, and only where the sign of $D_0$ is undecided does it take a
penalty in $1/t_0^3$. On the range that reaches $t = 0$ the margin is divided by $t$,
and the same three cases are taken with their limits at $t = 0$.

### What It Shares With the Reporter’s Verifier, and What It Does Not

|  | `selector-verify` (the reporter’s) | `r1537_cover` (this lane’s) |
| --- | --- | --- |
| Language and size | Rust, 2,741 lines, 22 crates | C++17, 1,054 lines, the standard library |
| Arithmetic | integers of 128 bits at scale $2^{40}$; rationals for the mass | binary64, every operation rounded outward; integers of 128 bits for the mass |
| Reader | `serde_json`, typed fields, unknown fields accepted | its own; integers only; denominators must be powers of two |
| Curvature in slope | closed constants: $\min(2t, 0.65)$ for the rays, $2N/t_0^3$ for the steep normal | interval enclosures of the exact second derivatives; tangent lines for the convex terms in $1/t$, a penalty only where the sign is undecided |
| Slopes near zero | strips $[c - t, c]$, $[c, c + t]$ and the gaps, for $t \le 1/128$; two affine minorants | fans $c \pm K t$ through each critical coordinate on five ranges of slope up to $1/8$; exact limits at $t = 0$ |
| Margin factor $k$ | 16 near zero, $\max(64, 16/t_1)$ elsewhere | four offered, from $16$ to $2^{20}$ (over $t_1$, or over $t$ on the range that reaches zero), mixed with weights that sum to at most 1 |
| Root boxes | 94,864 strips and 700 rectangles | 474,320 fan cells and 192 rectangles |
| Search | one axis chosen by a rule, depth 48 | all three axes tried, one chosen by the gain, depth 90 |
| Certified boxes for this table | 580,766, depth 40 | 880,907, depth 56 |

**Shared, as mathematics:** Step 4; that a sum of bounds concave in position and concave
in slope along a line is least at a corner; the clamp $\min(\text{length}, k m)$,
including a factor proportional to $1/t_1$; and cells at small slope that follow lines
through the critical coordinates.
**Shared, as material:** the witness file, and this reviewer’s reading of the reporter’s
code. **Not shared:** any code, the parser, the arithmetic, the partition, the curvature
bounds, the search.

### The Run

Built with `g++ 13.3.0`, `-O2 -frounding-math -ffp-contract=off`; run with no network
and an empty environment on one thread (`out/cover-original.log`).

| Range of slope | Root boxes | Certified | Outside the wall | Depth | Uncovered |
| --- | ---: | ---: | ---: | ---: | ---: |
| $(0, 1/128]$, fans | 94,864 | 133,527 | 0 | 40 | 0 |
| $[1/128, 1/64]$, fans | 94,864 | 118,217 | 9 | 28 | 0 |
| $[1/64, 1/32]$, fans | 94,864 | 131,842 | 5 | 27 | 0 |
| $[1/32, 1/16]$, fans | 94,864 | 173,181 | 53 | 29 | 0 |
| $[1/16, 1/8]$, fans | 94,864 | 157,371 | 1,711 | 29 | 0 |
| $[1/8, 1/4]$, grid | 64 | 31,109 | 1 | 25 | 0 |
| $[1/4, 1/2]$, grid | 64 | 51,624 | 4 | 26 | 0 |
| $[1/2, 1]$, grid | 64 | 84,036 | 4 | 56 | 0 |
| **All** | 474,512 | 880,907 | 1,787 | 56 | 0 |

`VERDICT: HOLDS: the mass is below n times the threshold, and every tile of the domain
claims at least the threshold`; exit 0; 396.4 s of wall time and 395.7 CPU-seconds;
2,923,604 box evaluations.
“Outside the wall” counts boxes with no point of the domain, below $x = R(t)$ or
$y = R(t)$; they are discarded only when the box’s upper edge is below a chord of a
lower bound of $R$ at both ends of its range of slope.
Built a second time with `clang++ 18.1.3`, `-O2 -ffp-model=strict`, the program gives
the same counts in every range and the same verdict, in 471 CPU-seconds
(`out/cover-clang.log`).

### What Tests It

- **Against the evaluator, on boxes** (`programs/r1537_boxtest.py`, `out/boxtest.txt`).
  1,800 boxes in six groups: rectangles of width $10^{-2}$, $10^{-3}$, $10^{-5}$ and
  $10^{-8}$ in every range of slope, slanted boxes through a critical coordinate that
  reach $t = 0$, and slanted boxes beside one with $t_0 > 0$. The evaluator’s claim at
  the eight corners and four random tiles of each, 1,200 of them near $t = 0$ in exact
  arithmetic, is never below the program’s bound by more than binary64 rounding in the
  evaluator ($10^{-11}$ allowed, $9 \times 10^{-16}$ seen).
  The bound is close: for the boxes of width $10^{-5}$ and $10^{-8}$ it is within
  $10^{-6}$ of the least claim sampled in all 600.
- **Against tables that are not certificates** (next section): 27 of 27 refused, and for
  each of the 19 with a recorded deficient tile, the run restricted to the root boxes
  that hold that tile refuses the altered table and, where the rows differ, certifies
  the original (`programs/r1537_attile.py`, `out/attile.txt`).
- **Against the reporter’s verifier:** the same verdict on the original, on all 31
  altered copies but one that differs only in how strict the two readers are, and on
  three raised thresholds (F6).

### What It Assumes

That the processor and `g++` honour the rounding mode (`fesetround(FE_UPWARD)`, with
`-frounding-math`, and a self-test of directed addition, multiplication, division and
square root that must pass before any table is read); that `sqrt` is correctly rounded;
and that this reviewer’s derivation and its transcription into code are right.
Nobody else has read either.
It was built with two compilers, `g++ 13.3.0` and `clang++ 18.1.3`, which gave equal
counts, on one machine.

## Damaged Witnesses

`programs/r1537_mutate.py` writes each altered copy and, for those that damage coverage,
records a tile in the domain whose exact claim on the altered table is below the
threshold, found with the evaluator.
Such a table is not a certificate, so a sound checker must refuse it.
Both checkers were run on each (`out/controls/`): the reporter’s unmodified verifier in
full, and `r1537_cover` stopped at the first range of slope that fails.

| Control | What is changed | Exact claim of the recorded tile | The reporter’s verifier | `r1537_cover` |
| --- | --- | --- | --- | --- |
| `tightest` | the weight of row 404 lowered by $13468/2^{26}$ | $0.99999$, at the tightest tile found, in $(1/2, 1]$ | refused; only the slab $(1/2, 1]$ fails | refused, in $[1/2, 1]$ |
| `slab-0` to `slab-7` | one weight lowered, by between $105826/2^{26}$ and $1869336/2^{26}$, so that a tile in one range of slope claims just under 1; one control per range | $0.99990$ in each | all eight refused; in each, the range of the recorded tile is among those that fail | all eight refused |
| `row-removed` | row 283 removed | $0.95031$ | refused, all eight slabs fail | refused |
| `shift-altered` | one of the 14 shift values of row 702 changed by $32/128$ | $0.99786$ | refused | refused |
| `end-shortened` | the interval of row 283 shortened by $1/256$ | $0.99931$ | refused | refused |
| `interval-moved` | the interval of row 402 moved by $4/256$; the mass is the original’s | $0.99919$ | refused | refused |
| `height-moved` | the height of row 402 lowered by $1/256$; the mass is the original’s | $0.99942$ | refused | refused |
| `side-raised-256` | side $1995/256$, rows unchanged | $0.99414$ | refused | refused |
| `side-raised-128` | side $998/128$, rows unchanged | $0.98803$ | refused | refused |
| `chirality` | the two lists of shift values exchanged in every row | $0.89440$ | refused | refused |
| `threshold-raised` | threshold $1001/1000$ | $1.000233$, the least of the first search | refused, in all eight slabs | refused |
| `threshold-sharp` | threshold $2001/2000$ | the same | refused, in seven | refused |
| `threshold-probe` | threshold $10001/10000$ | $1.0000747$, found afterwards | refused, in $(1/2, 1]$ alone | refused, in $[1/2, 1]$ |
| `mass-above` | the weight of row 0 raised by $138971/2^{26}$, so that $M = 55 + 19/2^{31}$ | none needed | refused at the mass check | refused at the mass check |
| `mass-equal` | two weights raised so that $M = 55$ exactly | none needed | refused at the mass check | refused at the mass check |
| five malformed copies | a negative weight; $a = b$; a fractional height; a missing shift list; a zero denominator | none: not a table | each refused when read | each refused when read |
| `rows-reversed` | the rows in reverse order | none: the table is the original | accepted, 580,766 boxes | accepted, 880,907 boxes |
| `threshold-probe-20000`, `threshold-probe-100007` | threshold $20001/20000$; threshold $100007/100000$ | none: no tile found below either | both accepted | both accepted |
| `unknown-field` | one extra field at the top, and in a row an extra field holding `1.0` | none: the table is the original | accepted, 580,766 boxes | refused when read: it reads integers only (F8) |

That is 31 copies. Of the 27 that are not certificates, both checkers refuse all 27. Of
the four that are, both accept three, and they differ on `unknown-field`, where the
difference is the reader’s strictness and not the table.
The recorded tiles come from the first search, except those of `tightest` and
`threshold-probe`, which were found from the checker’s own output.

`r1537_cover` stops at the first range that fails, which is often not the range of the
recorded tile, since a lowered weight usually damages several.
So it was run again on each of the 19 controls with a recorded tile, restricted to the
root boxes that hold that tile: it refuses each altered table there, and for the 15
whose rows differ from the original’s it certifies the original there.

The brief for this review asked for at least 20 alterations across mass, segment
endpoints, shifts, threshold and side.
They are here: two of mass, two of endpoints, one of height, two of shifts, three of
threshold that must be refused and two that must not, two of side, nine of weight, one
removed row, and the malformed and format copies.

## The Lean Deduction

Not rebuilt for this review.
`Selector.lean`, `Geometry.lean`, `lakefile.toml`, `lake-manifest.json` and
`lean-toolchain` have the same Git object names at this pin as at the pin of #1526,
where the review built `Squares.Lower.Selector`, printed the axioms of
`selectorMeasure_no_packing_lt` (`propext`, `Classical.choice`, `Quot.sound`) and ran
`leanchecker` on the module.
[That section](review-2026-12-31-goregaokar-1526-s57-selector.md#the-lean-deduction)
says what the theorem states and what it leaves out.
It is general in $n$, $L$ and the pieces, and is not instantiated with this table any
more than with that one.

## Findings

No finding is blocking.

**F1. The complete run reproduces (replayed here; note).** 580,766 certified boxes, none
uncovered, none discarded, depth 40, exit 0; every count of the eight slabs equals the
reporter’s.

**F2. Nothing the claim uses was weakened since the pin of #1526 (verified here;
note).** The crate, the folder for 57 with `PROOF.md`, and `squares/lean/Squares/Lower/`
have the tree objects `77ecd7fc…`, `213d5c73…` and `c99f8ee8…` at both pins.
The audit of the review of #1526 therefore applies to the program that was run here, and
its findings F6, F11 and F12 about that program and its proof text stand unchanged.

**F3. The table and its mass are as stated (verified here; note).** 828 rows, 443 and
385; $M = 118104096225/2^{31}$; $55 - M = 7504415/2^{31}$. Three programs agree: this
lane’s in Python rationals, this lane’s in C++ integers, and the reporter’s.

**F4. Coverage is decided by a second program that shares no code with the reporter’s
(verified here; the main fact this review adds).** `r1537_cover` certifies the whole
domain in 880,907 boxes.
By the ladder of `epistemics.md` it is independently re-implemented after reading the
producer’s code: `clean_room` false, no shared component, coverage full.
What the two programs share is listed under
[The Second Coverage Check](#what-it-shares-with-the-reporters-verifier-and-what-it-does-not).

**F5. The second program is new, by this reviewer, and unread (a limit on F4; major for
how much weight F4 can bear, and not a defect of the claim).** It was written in one
session, went through three designs, and has been read by no second person or system.
Its author’s family overlaps part of the reporter’s assistance (F13). It uses binary64
with directed rounding, which rests on the compiler honouring the rounding mode, where
the reporter’s integers do not.
Its tests are those under [What Tests It](#what-tests-it); none is a proof that its
bounds are sound.

**F6. Both checkers bracket the least claim between $1.00007$ and $1.0000747$ (verified
here; note).** Each accepts the table with the threshold at $20001/20000$ and at
$100007/100000$, and each refuses it at $10001/10000$, in the range $(1/2, 1]$ only.
The evaluator’s exact claim at a tile of slope 1 beside $(2.683669, 3.522518)$ is
$1.000074663$. So coverage holds with between $7.0 \times 10^{-5}$ and $7.5 \times
10^{-5}$ to spare, against a mass margin of $0.0035$ in 55, which is $6.4 \times
10^{-5}$ of it. A random search of 600,000 tiles came no closer than $1.00036$, and its
descents no closer than $1.00023$; the checkers’ own output pointed to the tighter
place.
With the side raised by $1/256$ and the rows unchanged, the evaluator finds a tile
claiming $0.994$ and both checkers refuse the table.

**F7. Every altered witness that should be refused is refused by both checkers (replayed
here for the reporter’s, verified here for this lane’s; note).** 27 of 27, the sharpest
by a margin of $10^{-5}$ in the claim: the control `tightest` lowers one weight by
$13468/2^{26}$ and both refuse it in the one range that holds the deficient tile.

**F8. The two readers differ in strictness (verified here; minor).** The reporter’s
reader accepts fields it does not know and does not compare `schema`
(`witness.rs:12–62`, F11 of the review of #1526); a copy with two extra fields is
accepted and gives the original’s counts.
`r1537_cover` ignores unknown keys too, but refuses any number that is not an integer,
so it refuses that copy, whose extra field in a row holds `1.0`. Neither behaviour
admits a table that is not a certificate.
`r1537_cover` also refuses a table whose denominators are not powers of two, which this
witness and the one for 57 satisfy and a table in another format might not.

**F9. The source’s head no longer holds the verifier the issue describes (verified by
reading the history; note for the claim, which pins the earlier commit; a question for
the owner).** Commit `41e0d5dd`, 2026-12-31T21:38:00Z, three hours after the issue,
“Optimize selector-verify (~15x speedup, 100% exact integer arithmetic)”, changes
`verify.rs`, `geometry.rs`, `fixed.rs` and `lib.rs` by 2,053 lines added and 718
removed, and rewrites parts of `PROOF.md`. By its message it changes what is proved
along the way: “Tighter exact curvature penalties”, “exact 0-penalty concavity of 14-ray
half-widths everywhere except k=4 on C3 above 1/sqrt(2)”, “Merged symmetric Step 6
$[c - t, c + t]$ charts”, “ancestor-intersection-sound base_acc freezing”; and it states
457,150 boxes for this table in place of 580,766. At the head,
`squares/lower/n55/SHA256SUMS` lists the new digests for the four files, while the
folder’s `README.md`, unchanged, still shows the earlier program’s output.
None of this was read beyond the commit message and the list of changed files, and the
later program was not built or run.
The audit of the review of #1526 does not cover it.

**F10. The source’s notes call the reporter’s verifier “Independent” (verified by
reading; minor, a matter of presentation).** `README.md:14`, `squares/README.md:20` and
`squares/lower/README.md:10` describe the run as “Independent exact `BigRational` +
`i128` … Rust 3D B&B”, and the folder’s README calls the witness “independently
verifiable”.
The program is the reporter’s own and the only checker the repository holds,
as the issue itself says accurately: “`selector-verify` is the sole checker in the
repository for the concrete 3D coverage step.”

**F11. The stated time was not reproduced, in the harmless direction (not checked;
note).** “`695.084s` on 4 threads” against 256 s here on one thread.
The counts are equal, so only the machine differs.

**F12. The Lean theorem is general and was not rebuilt here (verified for the review of
#1526; note).** The files are identical.
`Verify.lean`, which the issue cites for the axioms, is not: it gained three
`#print axioms` lines for the module `Cases/N42.lean`, which `Squares.lean` now imports.
Neither review built the whole library.

**F13. The two disclosures of AI assistance differ, and part of it is of this reviewer’s
family (for information; note).** The issue: “mostly Gemini models + some Claude Opus”.
`ATTRIBUTIONS.md`: “Google Gemini models via Antigravity”.
Which parts Claude models wrote is not stated.
If they wrote part of `selector-verify`, then the two coverage checkers, though they
share no code, share a system family in their authorship.

**F14. The repository holds other results that no issue here reports (verified by
reading file names and notes only; note).** Listed under
[Open Questions for the Owner](#open-questions-for-the-owner), item 6; none was checked.

## What Would Strengthen the Second Decision

- **A reading of `r1537_cover.cpp` by another hand**, of another system family or a
  human, against the derivation in the packet’s README. It is 1,054 lines, of which the
  box bound is about 390.
- **Another machine.** The decision rests on directed rounding in binary64; two
  compilers on one processor gave equal counts.
- **A clean-room checker**: a program by someone who has read neither verifier.
  The evaluator’s exact claim at a point, with a Lipschitz bound in position and slope,
  would be a different method; the slack of $7 \times 10^{-5}$ prices its grid.
- **De Winter’s checker generalized to a rational side** and a per-row interval, once
  `think-x5cg` has read it, as the review of #1526 noted.
- **A review of the method at the level of `think-x5cg`:** Step 4 and the link to the
  Lean definition are common to everything here.

## Questions for the Reporter

1. Which verifier do you want to stand behind this claim: the one at the pin `67ac3f55`,
   which the issue describes and which two reviews here have run, or the rewritten one
   of commit `41e0d5dd` (F9)?
2. `PROOF.md` is shared by the folders for 57 and 55 and was changed at the head.
   Would you pin, in the issue or the folder, the revision of the proof text that goes
   with each witness?
3. Would you word the READMEs so that “independent” is not said of your own checker
   (F10)?
4. Which parts of the work did which family of model write (F13)?
5. The questions of the review of #1526 on `PROOF.md` Step 5, on unknown fields and on
   `max_uncovered_report` apply to this claim unchanged, since the files are the same.

## Open Questions for the Owner

This review decides none of these.

1. **Registration and rung.** Nothing is registered for #1537; its request row is at
   triage pending (`think-5ggg`). As facts for the decision: the complete run was
   replayed with the stated counts; the verifier is the one the review of #1526 audited
   by reading with no defect found; the mass was recomputed exactly by two programs of
   this lane; a second program that shares no code with the reporter’s decided coverage
   in full; 31 controls behaved as they should in both checkers; an evaluator found no
   tile below 1 and no box whose bound exceeds a claim inside it.
   Against that: both coverage programs follow one method; the second was written by
   this reviewer, has had no reader, and is not clean-room; its author’s family overlaps
   the reporter’s assistance.
2. **Whether `r1537_cover` is registered in `verifiers.yaml`, and what must happen to it
   first.** This review registers nothing.
   The packet’s README gives the fields of an independence record as `epistemics.md`
   defines them, for a recording lane to use or discard.
   Whether an adversarial review of the program by another family or a human comes
   before it counts as an independent implementation is the owner’s.
3. **Whether the same program is run on the witness of #1526.** The review of #1526 had
   no second decision of coverage.
   `r1537_cover` reads tables of that format; it was not run on that witness here.
4. **Whether the class of shifted selectors with fourteen rays needs a method-level
   review before anything registers at `V3`,** as asked under #1526 and not answered.
   `T-576`, `T-577` and `T-578` wait on `think-x5cg`.
5. **Supersession at 55 and how de Winter is shown.** `T-440` holds
   $s(55) > 48649389/6250000$ at `V3/C3` in both lower lanes.
   If this claim registers, the reported lane, the verified lane or both would move by
   $258013/50000000$. De Winter is credited twice over by the issue: for the method and
   for the bound it passes.
6. **The other results in the repository, none reported in an issue here and none
   checked.** At the pin: `squares/lower/n42/` with a crate `mark-cover` and
   `Cases/N42.lean`, stated as $s(42) \ge 69/10$, where `T-438` holds $s(42) > 6.875$
   and the source’s own notes set it beside an unverified $6.95$ of #1466;
   `Cases/N536.lean`, stated as $s(536) \le 23.65659870130244613$; fourteen Lean files
   of upper bounds for 54, 101, 122, 124, 145, 148, 173, 178, 197, 200, 226, 290, 291
   and 294; `Lower/MarkCover.lean`; and a folder on graph theory.
   After the pin: the rewritten verifier of F9, and 21 commits of graph theory.
7. **Which revision a packet would retain, and whether the repository is watched.** It
   is Apache-2.0, stated by `LICENSE` and by the crate’s `Cargo.toml`. The claim’s files
   are 264,228 bytes for the folder and about 100 KB for the crate and the two Lean
   files. This packet retains none of them.
   The head now differs from the pin in the verifier itself (F9), and the question of
   watching the repository, asked under #1526, is not answered.
8. **Credit name and the AI disclosure.** The issue gives “Manish Goregaokar” with the
   account `Manishearth`, and states AI assistance in two different wordings (F13).
9. **Whether the reporter is sent this review and the questions above.**

## What Was Not Checked

- The soundness of `r1537_cover` beyond its author’s derivation and the tests described.
  It is not formally verified, and no second reader has seen it.
- The reporter’s verifier by a second reading: this review relies on the audit of the
  review of #1526 for the identical files.
- The rewritten verifier at the source’s head, and the changed `PROOF.md` there.
- Lean: nothing was built here.
  `Squares/Verify.lean` and the rest of the library were not built in either review.
- De Winter’s `verify.cpp` for soundness.
- The two CI runs the issue links, the reporter’s timing, and how the table was found
  (“LP search”).
- No other machine than this one.
- Everything else in the repository, the claim about 42 squares included.

## What I Ran

Linux x86-64, 4 cores shared with another lane, one used; `rustc` and `cargo` 1.100.1;
`g++` 13.3.0 and `clang++` 18.1.3; this lane’s Python 3.14.7 with `-I`; source code with
an empty environment and no network interface.

| What | CPU |
| --- | --- |
| The reporter’s verifier: build, the complete run, its tests | 24 s, 250 s, 19 s |
| Mass, the evaluator’s self-tests, the box tests | about 200 s |
| The first search: 600,000 tiles and 300 descents | about 1,080 s |
| Writing `r1537_cover`: trial runs of three designs, most of them stopped | about 6,500 s |
| `r1537_cover`, complete runs: two with the build before the last change, one with the final build, one built with `clang++`, and one unoptimized build stopped part way | 812 s, 396 s, 471 s, about 720 s |
| 31 altered witnesses through the reporter’s verifier | 5,722 s |
| The same through `r1537_cover`, before and after the last change | 2,933 s and 2,824 s |
| The checker at the recorded tiles, twice; the tightest boxes; making the copies | about 600 s |
| **Total** | **about 22,500 s, 6.3 CPU-hours** |

The lane’s budget was 8 CPU-hours, with a limit of 40. The two local validation tiers
are not in the table.

Commands are in the packet’s README under “To Repeat”.
The clones, caches, build directories and altered witnesses this lane made were removed
afterwards.

## Relation to the Import

Nothing is imported or registered by this review.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files or build products; the witness and the source are recorded by digest.
[The packet’s README](../../../packing/resources/web/goregaokar-1537-review-2026-12-31/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-w2m8`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
