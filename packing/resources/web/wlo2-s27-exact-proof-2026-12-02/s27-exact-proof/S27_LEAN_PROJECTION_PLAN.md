# Lean replay of the projection trees: what is built, what it shows, what it costs

Status (2 December 2026): the Lean proof that removes the hypothesis `hproj` is written and compiles,
and the checker `sqproj` that it is about has accepted all 92 certificates (the 86 trees and the six attained certificates). The
full run was started on 2 December 2026 at 15:52 on 8 workers, paused from 15:56 to 16:31 so that the second
implementation could have the machine, and ended at 22:20: 92 of 92 accepted, none rejected, 47,249,592 cuts, 233 `E` leaves,
197 `G` leaves, 44.1 hours of checker time, at most 409 MB (`s27_lean_projections.receipt`).

## What it is

* `sqproj SUPPORT FILE` ([lean_checker/SqProj.lean](lean_checker/SqProj.lean)) parses a projection
  certificate and runs `SqLeaf27.projRun27` ([lean_checker/SqLeaf27Check.lean](lean_checker/SqLeaf27Check.lean)):
  1. the header must be the rack of 27 squares (board 71339/12500, core half-side 9999/20000, the 32
     marks) with every assigned mark in the support `SUPPORT` (`rackHeaderOk`, no `RHALF`, no `RBINS`);
  2. the cached tree walk of packing-26-unit-squares (`SqCheck.treeRunFastG`: cuts, splits, `E`
     leaves; upstream code, unchanged) must accept the tree, with the leaf test `leafOk27` at every
     projection leaf `G`.
* `leafOk27` ([lean_checker/SqLeaf27State.lean](lean_checker/SqLeaf27State.lean),
  [SqLeaf27.lean](lean_checker/SqLeaf27.lean)) takes from the state of the node, for every tile, the
  box of the centre and the range of min(sin, cos) of the side angle, in units of 1/100000 rounded
  outwards, and applies the rational corner test of `s27_opposite.py` (rows of four squares along two
  walls, the middle square, chord heights, tip offsets within .61), for each of the four corners.
* `Sq27.projRun27_sound` ([lean27/Sq27/Proj.lean](lean27/Sq27/Proj.lean)) is proved in Lean: an accepted
  run gives `SideGEH B27 marks27 rho27 (maskSet SUPPORT)`. The proof uses upstream's tree induction
  (`tf_runG`, `treeNeeds_tileFam`, a copy of `runT_sound`), the soundness of the leaf test
  (`Sq27.leafOk27_sound`: `LeafState`, `LeafSound`, `LeafNE`, `LeafGeom`, `LeafRow`, `LeafIv`,
  `RowBound` and [S27Endpoint.lean](S27Endpoint.lean)), and the check of the header
  (`rackHeaderOk_sound`; the 32 marks are compared with `marks27Frac` by `decide +kernel`).
* `Sq27.s27_lower_bound` now takes `ExternalProj27 projA27`: each of the 92 classes has a projection
  certificate that `projRun27` accepts. Axioms of `projected_of_run` and `leafOk27_sound`: propext,
  Classical.choice, Quot.sound. `s27_lower_bound` has the same axioms (since 3 December 2026 the cover `cover27` is checked by the kernel).
* [s27_lean_projections.py](s27_lean_projections.py) regenerates each certificate from its recipe (SHA-256
  held; the six attained ones are the stored archives), passes `sqproj` the bit mask of the 27 occupied
  marks, and records the result. `--summary` also checks that the set of accepted supports is the list
  `projA27` of [lean27/Sq27/Data.lean](lean27/Sq27/Data.lean). `--python-check` also runs the patched
  checker and the Python corner test on each case, as a cross-check; `--control KEY` runs mutations.

## What it does not show

* The statement stays conditional on `ExternalProj27 projA27`: the 92 certificates have been run through `sqproj` and
  accepted, but nothing in Lean says that the certificates exist.
* The link between `projA27` and the supports passed to `sqproj` is the driver script (checked in `--summary`);
  the link between the recipes and the certificate files (SHA-256) serves reproducibility, not soundness.
* `sqproj` shares the cut rules with `sqcheck` (the same upstream code): it is not an independent
  implementation of them. The leaf test is new code, proved sound in Lean, and has the Python corner
  test as its model; the leaf test of the Lean checker and the Python test agree on the leaves that
  have been run (see below), but they are not the same program.
* Nobody has read the proofs. The geometry is the Lean file `S27Endpoint.lean` plus the files of
  `lean27/Sq27/Leaf*.lean` (about 1,800 lines in all).
* The corner test inside Lean is slightly different from the Python one in how it chooses the roles
  (nearest centre to a fixed point instead of a fixed role table) and in which orientations it tries
  (all four corners by flips). Only inequalities are tested; the choice of roles needs no proof.

## Tests so far

* The leaf test on dumped boxes: all dumped leaves of the trees dumped so far were accepted, and four
  mutated data sets were rejected (`leanhproj/t`).
* The header check: a changed board side, a changed mark, an assigned mark outside the support and a
  wrong support are each rejected before the walk starts.
* The stored certificate of the attained class 7,11,13,20,24 (456,602 cuts, two `E` leaves, one `G` leaf), run with `sqproj` and the support 4277131135: accepted, 1,423 s wall on a machine at load 20 to 30, 196 MB peak. This is the first run of `leafOk27` on boxes computed from a real tree (before, it had only seen dumped boxes).
* the driver on the regenerated tree 5,6,8,19,20 (digest held, `--python-check`): accepted, 424,640 cuts, two `E` leaves, one `G` leaf, 1,198 s, 192 MB peak; `--summary` reports 1 of 92 supports accepted and, as it should while 91 are missing, INCOMPLETE and "the sets differ".
* The full run (2 December 2026, 15:52 to 22:20): 92 of 92 accepted, none rejected (86 regenerated trees with their SHA-256, six stored
  attained certificates); 47,249,592 cuts, 233 `E` leaves, 197 `G` leaves; the driver compared the number of `G` leaves that `sqproj`
  printed with the number of `G` lines of the tree for every certificate. Eight supports (the projection-infeasible classes) have only `E`
  leaves; the other 84 have `G` leaves (1 to 34 each). No certificate has a `P` leaf (`sqproj` refuses it). `--summary` printed
  `ALL PROJECTION CASES REPLAYED` with the 92 supports equal to `projA27`.

## Cost

The earlier estimate of 11 to 14 CPU-hours for the old pass-through `sqproj` was too low. The one
large exclusion certificate (300,064 cuts) took 2.1 ms per cut, and the test tree of the old
`sqproj` about 3 ms per cut under load. The projection trees have 0.4 to 1.0 million cuts (about 50
million in all).

| | |
|---|---|
| Checker time | about 30 to 40 CPU-hours (50 million cuts at 2 to 3 ms), plus the leaf tests (small) |
| Wall time | about 3 to 4 hours on 10 free cores; about 5 hours on 8 |
| Memory | 196 MB peak for one checker on the stored certificate (`/usr/bin/time -l`) |
| Actual (2 December 2026) | 44.1 hours of checker time (wall clock of the checker processes; 158,852 s), 47.1 worker-hours with the regeneration of each certificate, 5 h 53 min of running time on 8 workers at `nice 15` (6 h 28 min from start to end, with the pause); one certificate 0.38 to 1.03 million cuts, 11.5 to 81 minutes, at most 409 MB. The estimate above was low. |
| Other | with `--python-check`, each case also runs the patched checker: about 1 minute of CPU |

## Commands

```sh
python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --progress FILE --jobs 8     # run (rerun resumes: accepted cases are skipped)
python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --progress FILE --summary    # "ALL PROJECTION CASES REPLAYED" when complete
```

`ENGINE_DIR` holds the portable engine (built with `-ffp-contract=off`), `SQPROJ` is the executable built by
`lean_checker/build_sqcheck.sh` (version 2, `projRun27`; SHA-256 of the one used on 2 December 2026:
a9e75ff38c17985b493b50f5f4277c5bb6eb9cfdde67e54b1e666c1993e7b662). The old pass-through `sqproj`
must not be used: it proves nothing about the leaves. A stop file `FILE.stop` ends the run after the cases in
flight. On 2 December 2026 the run was started with `nice -n 15` from a frozen copy of the scripts and
paused once (SIGSTOP of its process family) so that the second implementation could have the machine.

## Documents updated after the run

The counts of the run are in `README.md`, `REVIEW_GUIDE.md`, `claims.yaml`, `SUBMISSION_DRAFT.md`, `docs/ISSUE_FINAL.md`,
`docs/PREMISES.md`, `docs/PROJECTION_SPEC.md`, `docs/REPLAY.md`, `lean_checker/README.md`, `lean27/README.md`, `lean27/PROJ_PLAN.md` and
`S27_PROOF_STATUS.md` (entry of 2 December 2026, evening). Remaining premise: the run itself, compiled code; the origin of the files does not matter for
soundness (`docs/PREMISES.md`).
