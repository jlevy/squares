# Guide for an independent review of the result on 27 unit squares

Written on 2 December 2026, updated 3 December 2026. Status lines carry their date. The run of the Lean projection checker on the 92 certificates
is complete (ended 22:20) and its result is entered below.

## Purpose

This guide is for a reviewer who did not take part in the project and should assume that any part of it may be wrong.
It states what is claimed, what each claim rests on, where to attack first, and what each check costs. Every program
and proof here that is not upstream was written by Claude models working as agents. No human and no outside party has
reviewed any of it, so a review by a human, or by a model of another family, would add information that nothing in
this repository can supply.

## What is claimed

Let s(27) be the smallest side of a square that contains 27 unit squares with pairwise disjoint interiors, and let
H = 5 + sqrt(2)/2 = 5.70710678..., the side of Göbel's packing of 1979.

| claim | status |
|---|---|
| s(27) >= H (no packing of 27 unit squares has side below H; the bound is not strict) | complete at the level of the exact checkers; the Lean theorem `Sq27.s27_lower_bound` is conditional on two families of certificate acceptances (below). `sqproj` run: 92 of 92 accepted |
| s(27) = H | the above, with Göbel's packing as the upper bound (verified exactly in the tracker's record; not formalised here) |

The record before this work: verified lower bound 1131/200 = 5.655 (Hosono, fine-net certificate), upper bound H.

## The argument in seven steps

Each step names the document that states it and the Lean theorem that proves it. `Sq27.` names are in `lean27/Sq27/`,
`Sq26.` names are in the Lean project of packing-26-unit-squares (commit 62c2534d67872d16757482f12a92a4a87c42ed75).

1. **The problem.** `Packs 27 s`: 27 closed unit squares, each with a centre and an angle, lie in the board `[0, s]^2` and
   have pairwise disjoint open interiors (upstream `Sq26Lean/Defs.lean`). The final statement is `Sq27.s27_lower_bound :
   ExternalRun27 supports27 → ExternalProj27 projA27 → ∀ s, Packs 27 s → H ≤ s` (`lean27/Sq27/Final.lean`).
2. **The mark property.** 32 marks on the board of side B = 71339/12500 = 5.70712, such that every unit square in the board
   has a mark within rho = 9999/20000 of its centre in the maximum norm of its own frame. `Sq27.cp_27`
   (`lean27/Sq27/CP.lean`: 61 angle bins, each by `decide +kernel`); also `s27_cover_check.py` (exact rationals).
3. **Cases.** Each square owns its nearest mark. Since rho < 1/2 no mark has two owners, so 27 squares own 27 of the 32
   marks and five are unowned. A case is the set of five unowned marks up to the four symmetries of the rack: 50,449
   cases for 201,376 sets (`data/recount.py`, `Sq27.symPerms_sym`, `Sq27.cover27`, checked by the Lean kernel).
   The reduction is `Sq27.side_ge_of_sideGEH` (`lean27/Sq27/Core.lean`, derived from upstream `Sq26Lean/Class/SideGE.lean`).
4. **Exclusion.** For 50,357 cases a certificate proves that no packing has this case on the board. 7,479 certificates
   (7,007 with a full 27-tile support, 472 with 12 to 26 tiles that cover several cases). `Sq27.excluded_of_run`, from
   upstream `Sq26.checkCertFast_sound`.
5. **The side argument.** For 92 cases (8 trees with only infeasible leaves, 78 bound cases, 6 attained cases) a tree of the same
   kind reduces the poses of the squares to boxes at its leaves `G`, and a rational corner test on the boxes shows that
   squares in them force `s >= H` (`docs/PROJECTION_SPEC.md`). The geometry is the lemma on nine squares of Göbel's
   packing, `S27Endpoint.lean` (855 lines). `Sq27.leafTest_sound`, `Sq27.leafOk27_sound`, `Sq27.projRun27_sound`.
6. **Assembly.** `Sq27.s27_lower_bound_of_sideGEH` and `Sq27.s27_lower_bound` (`Final.lean`, 106 lines): the cover gives, for
   every set of five vacant marks, a symmetry and either an excluded support or one of the 92 classes; for a container
   above 5.70712 the bound is trivial.
7. **Upper bound.** Göbel's packing is not formalised here.

## Two lines of support

The claims rest on two lines that share the certificates but not all of the checking programs.

The first is exact checking outside Lean. The engine (floating point) finds each certificate; nothing rests on the
engine. The stock `e1check` accepted all 7,479 exclusion certificates and the patched `check` all 86 projection trees and
six attained certificates. A second implementation in exact `Fraction`s (`s27_sample_check.py`) replayed all 92
projection certificates and 24 random exclusion certificates, justifying 300 cuts per certificate from first
principles; its author had read `e1check.cpp` (`docs/INDEPENDENCE.md`).

The second is Lean. The Lean checker `sqcheck` of packing-26-unit-squares accepted all 7,479 exclusion certificates, and
`Sq26.checkCertFast_sound` (proved upstream) turns each acceptance into the exclusion of its classes. The Lean checker
`sqproj` runs the tree walk of the same upstream code with a new leaf test, and `Sq27.projRun27_sound` proves in Lean that
acceptance gives the bound for the class. Sharing the upstream cut rules does not weaken the Lean line, because they are
proved sound; it means that `sqcheck` and `sqproj` are not independent of each other. `sqproj` accepted all 92 projection certificates (47,249,592 cuts, 233 `E` leaves, 197 `G` leaves, 44.1 hours of checker
time; `s27_lean_projections.receipt`). All of `lean27/`, the cover of the 201,376 sets
included, is on the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`); nothing uses `native_decide`.

Controls: the Lean projection checker refused all 12 mutants of one tree (cuts, the leaf `G`, the header; `s27_lean_projection_controls.receipt`); the stock and Lean exclusion checkers refused 12 mutants of an exclusion certificate (`s27_negative_control.receipt`).

For the exclusion certificates the header (`HeaderOK27`, a conjunct of `ExternalRun27` that `sqcheck` does not check) is
checked by the Lean program `sqhead` on the same files, with the parser of `sqcheck`: 7,479 of 7,479 accepted, none rejected (1.96 worker-hours, 59 minutes on 2 workers)
(`s27_lean_headers.receipt`; `Sq27.externalRun27_of_checks`).

What remains outside Lean. The premises ask only that, for each support, some certificate exist that the Lean checker
accepts; the value that an executable parsed from a file is such a certificate whatever the parser did, so neither the
parsers nor the origin of the files matter for soundness (a parser fault can only make a check fail). The runs rest on
(1) the Lean compiler, which turned `checkCertFast`, `rackHeaderOk` and `projRun27` into the executables, and the few lines
around them that print `ACCEPT` only for an accepted certificate; (2) the supports given to `sqhead` and `sqproj`, which
they print back and the drivers compare, being the lists `supports27` and `projA27` of `lean27/Sq27/Data.lean` (the
drivers' `--summary`); (3) for the exclusions, `sqhead` and `sqcheck` having parsed the same bytes, so that the header
check and the run concern one certificate (the driver compares the SHA-256 and the parsed counts). The SHA-256 against
the recipes otherwise serves reproducibility: the files are those the search produced.

## Where I would attack first

Ordered by how much damage an error would do relative to how little the point has been examined.

1. **The statement.** Everything between the hypotheses and the conclusion of `Sq27.s27_lower_bound` is checked by the
   Lean kernel, so what must be read is short: `Packs` (upstream `Sq26Lean/Defs.lean`), `H` (`lean27/Sq27/Core.lean`),
   the theorem (`Final.lean`), and what the hypotheses ask. `ExternalRun27` (`Run.lean`) asks, for each support of
   `supports27`, for a certificate that `checkCertFast` accepts and whose header passes `rackHeaderOk`
   (`Sq27.externalRun27_of_checks`). `ExternalProj27` (`Proj.lean`) asks, for each support of `projA27`, for a
   certificate that `projRun27` accepts. Intermediate notions (`SideGEH`, `ClassExcluded`, `HeaderOK27`,
   `ProjHeaderOK27`) need no reading: a wrong one makes a proof fail, it cannot make the theorem false.
2. **The runs that establish the hypotheses.** `sqcheck`, `sqhead` and `sqproj` are compiled from those definitions.
   Read the few lines that print `ACCEPT` (`processFile` of upstream `SqCli.lean`, `headFile` of
   `lean_checker/SqHead.lean`, `processProj` of `lean_checker/SqProj.lean`). Read also the drivers' comparisons of the
   printed supports with `supports27` and `projA27`, and of the bytes that `sqhead` and `sqcheck` read
   (`s27_lean_replay.py`, `s27_lean_headers.py`, `s27_lean_projections.py`, `--summary`). A bug there would not be
   visible to Lean.
3. **The build.** Rebuild with `lean27/build_offline.py` (417 s). Check that `#print axioms` lists only `propext`,
   `Classical.choice` and `Quot.sound` and that no module has `sorry`. `S27Endpoint.lean` (855 lines of geometry), the
   interval calculus (`Sq27/Leaf*.lean`, `RowBound.lean`, about 1,800 lines) and the copy of upstream's tree induction in
   `Proj.lean` are proved. Nobody has read them, which matters for understanding the argument, not for its soundness.
4. **The generator and the digests.** The engine is floating point and its output is held only by SHA-256. A different
   engine build produces different, equally valid certificates; the claim does not depend on the digests, only on
   what the checkers accept. `portability/README.md` records what was tried on other platforms.
5. **The cover.** `Sq27.cover27` is checked by the Lean kernel over 7,479 + 92 supports: 32 rows of 30,284 bits, each
   compared with its definition, and the test on them (`lean27/Sq27/Cover.lean`, `Data.lean`); `data/recount.py` recomputes the
   count in plain Python and `s27_verify_all.py` by a second census.
6. **The corner test.** Python and Lean implementations by one author. The Lean test is proved sound
   (`Sq27.leafOk27_sound`), so the Lean theorem depends neither on the Python test nor on their agreement; the Python test
   matters only for the line outside Lean. They agree on the leaves that were run.
7. **Everything is written by one model family.** A shared misreading of the problem is possible.

## What each check costs

| check | cost |
|---|---|
| `python3 -B data/recount.py` | 2 s |
| `python3 -B s27_cover_check.py` | 30 s |
| Lean build of `lean27/` (56 modules, `lean27/build_offline.py`) | 417 s, the sum of the per-module times in `lean27/build_offline.log` (Mathlib already built); of these, 162 s for `Data.lean`, where the kernel checks the cover (about 4 GB of memory more than the other modules) |
| `s27_verify_all.py` (regenerate and replay everything with stock and patched checkers) | 5,493 s wall with 4 workers |
| `sqcheck` on all 7,479 exclusion certificates | 115.1 CPU-hours |
| `sqproj` on the 92 projection certificates | 44.1 hours of checker time (the wall clock of the checker processes), 47.1 worker-hours with the regeneration of each certificate, 5 h 53 min of running time on 8 workers; one certificate takes 11.5 to 81 minutes and at most 409 MB |
| second implementation on all 92 projection certificates | about 6.6 worker-hours (plus 9 trees of the spot check) |

`docs/REPLAY.md` has one command for each of them.

## Not done

* No human and no outside review.
* The `sqproj` run is complete (92 of 92 accepted). In Lean its acceptances are still premises (`ExternalProj27`), established by running
  compiled code.
* The certificates are regenerated by the same search program that produced them; a checker cannot find a certificate that the
  search did not produce.
* No clean-room second implementation of the corner test outside Lean (the Lean theorem does not need one: `leafOk27` is
  proved sound).
* A full replay on another machine, on Intel hardware, with another glibc.
* The proofs have not been read by a human.
