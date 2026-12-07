# Removing `hproj`: plan and status (working notes)

Goal: replace the hypothesis `hproj : ∀ m ∈ projA27, SideGEH ...` of `Sq27.s27_lower_bound` by a
hypothesis of the same kind as `hex`: `ExternalProj27 projA27`, "each of the 92 classes has a
certificate (a statement tree with leaves `E` and `G`) that the compiled Lean checker accepts".
The checker's soundness is proved in Lean, and the compiled checker is run on the 92 certificates
(`sqproj`, `s27_lean_projections.py`).

Started 2 December 2026. The proof part was finished on 2 December 2026; the run of the 92
certificates is open (see the table at the end).

## Architecture (reuses upstream, commit 62c2534)

* Tree walk, state invariant, cut/split/`E`-leaf soundness: upstream `SqCheck.Tree` (`runT`),
  `Sq26.Tree.TreeNeeds`, `SqCheck.treeNeeds_tileFam`, `tileFam_of_classFamily`; cached walk
  `SqCheck.TreeFast` (`treeRunFastG`, any leaf test `lf : Ctx → State → Bool`) and
  `Sq26.Tree.tf_runG` (cached acceptance gives reference acceptance).  All unchanged (the 35
  upstream files of the build are byte-identical to the blobs of the commit).
* New, Mathlib-free (`lean_checker/`): `SqLeaf27.lean` (the corner test over exact rationals on
  boxes), `SqLeaf27State.lean` (`leafOk27 : Ctx → State → Bool`: boxes from the state, then the
  test), `SqLeaf27Header.lean` (`rackHeaderOk`), `SqLeaf27Check.lean` (`projRun27`: header, then
  `treeRunFastG leafOk27`).
* New, Mathlib (`lean27/Sq27/`): `LeafIv`, `RowBound`, `LeafRow`, `LeafGeom`, `LeafNE`, `LeafSound`
  (`leafTest_sound`), `LeafState` (`leafOk27_sound`), `Proj` (`runT_sound` copy, `sideGEH_of_tree`,
  `projRun27_sound`, `projected_of_run`, `ExternalProj27`), and `Final.lean`
  (`s27_lower_bound` with `ExternalProj27 projA27`).
* `S27Endpoint.lean` supplies the row and middle-square geometry (`projected_row_support`,
  `endpoint_from_offsets`); it is a module of the Lean build.

## What `leafOk27_sound` proves

For a family of the class (reduced angles) whose poses lie in the state in the union form
(`PoseIn`), with disjoint open squares, in any container `boardAt t s`: `H ≤ s`.  Steps:

1. union form → boxes (`boxOfRow_sound`): centre in `hullR` of a polygon gives x, y bounds, the
   direction in a bin cone gives bounds of `min(sin, cos)` (`cone_tilt`).
2. Enlarge the container to side `max s 5.7`; then only translation-invariant box facts and the
   container walls are used.
3. Row lemma (`rowChordsOk_sound`): boxes of four tiles + the container walls → `4a+b ≤ a·px + b·py`
   (`projected_row_support`), with the chord height chosen by the test (cases `s ≤ 0`, `s ≥ 0`).
4. Tip of the anchor within .61 of the middle square (`tipOk_sound`); closed anchor square vs open
   middle square: the tip is `Outside` (interiors are disjoint; a closed vertex is not in an open
   square, by density).
5. `endpoint_from_offsets` gives `H ≤ L` (`ne_sound`, the northeast corner).
6. Other corners: transport the family and the container by the board symmetry (flips,
   `flipOk`); boxes transform by `x ↦ B − x`, `y ↦ B − y` (`leafTest_sound`).

## Points found on the way

* The corner test is translation invariant except in the row supports, which come from the
  container walls; so a container of any position and side `≥ 5` works.  `SideGEH` is stated for
  every container `boardAt t s` and every `s`; for `s < 5.7` the enlarged container is used.
* The tilt box is of `min(sin, cos)`; the middle square needs `a = sin θ, b = cos θ` in `[.59, .81]`
  (from `min ≥ .59` and unit length); the row tiles use the quarter-turn representative with small
  `|sin|`.  Mirror images change the sign of the anchor tilt and swap `a, b`; both are covered.
* The Lean test chooses the roles by the nearest centre (a different selection from the Python test's
  role table) and tries all four corners by flips.  Nothing about the selection has to be proved.
* `S27Endpoint.lean` is used unchanged (last modified 1 December 2026): the proof of the leaf test
  was written against its lemmas as they stood.  The leaf test itself is new code that mirrors
  `s27_opposite.py`, so the hand link between the Python test and the lemmas is replaced by a proof
  about the Lean test, not about the Python one.

## Status

| piece | state |
|---|---|
| upstream tree modules compile in the offline build (`TreeInst`, `TreeFastSound`, ...) | done |
| `lean_checker/SqLeaf27.lean`: leaf test over exact rationals | done; accepted all dumped leaves; four mutated data sets rejected |
| `LeafIv`, `RowBound`, `LeafRow`, `LeafGeom`, `LeafNE`, `LeafSound`: `leafTest_sound` | done (compiles; standard axioms) |
| `LeafState`: `leafOk27_sound` | done |
| `Proj`: `proj_runT_sound` (copy), `sideGEH_of_tree`, `projRun27_sound`, `projected_of_run` | done (standard axioms) |
| `Final.lean`: `s27_lower_bound` with `ExternalProj27 projA27` | done |
| `sqproj` v2 (`projRun27`), driver `s27_lean_projections.py` v2, build script, lakefile | done; built from scratch with `build_sqcheck.sh` |
| from-scratch offline build of all modules (`build_offline.py`, 2 December 2026, `build_offline.log`) | done: 56 modules, no error, no `sorry`; axioms as above |
| run on a real tree (stored attained certificate 7,11,13,20,24) | accepted: 456,602 cuts, one `G` leaf, 1,423 s, 196 MB |
| driver on one regenerated tree (5,6,8,19,20) | accepted: 424,640 cuts, one `G` leaf, 1,198 s, 192 MB |
| run of the 92 certificates | started 2 December 2026 15:52 on 8 workers (paused 15:56 to 16:31), ended 22:20: 92 of 92 accepted, 47,249,592 cuts, 197 `G` leaves, 44.1 hours of checker time (`s27_lean_projections.receipt`) |
