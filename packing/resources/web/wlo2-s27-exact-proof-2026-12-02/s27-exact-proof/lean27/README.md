# Lean statement for 27 unit squares

`Sq27.Final.s27_lower_bound` says: if the Lean checker accepts the certificate of each exclusion
support (`ExternalRun27 supports27`) and the Lean checker `sqproj` accepts a projection certificate
for each of the 92 classes that are not excluded (`ExternalProj27 projA27`), then every packing of 27
unit squares has side at least `H = 5 + √2/2`.

The statement is conditional on those two families of facts, which the computations establish
(see `../S27_PROOF_STATUS.md`).  Both are of the same kind: a certificate, and a checker whose
acceptance is proved in Lean to give the class statement (`SideGEH`).  What the Lean files prove, with `#print axioms` in `Final.lean`:

| file | content | axioms |
|---|---|---|
| `Marks.lean` | the 32 marks as rationals | none beyond core |
| `CP.lean` | `cp_27`: every unit square in the board of side 71339/12500 has a mark within 9999/20000 of its centre in the square's own maximum norm. 61 angle bins, each checked by the kernel (`decide +kernel`) with the checker `CPCheck.binOKt` of packing-26-unit-squares | propext, Classical.choice, Quot.sound |
| `Sym.lean` | the three reflections of the rack are permutations of the marks, `IsMarkSym` | same |
| `Core.lean` | `side_ge_of_sideGEH`: the reduction from a packing to the classes of the marked board, for the threshold `H`. The argument of `Sq26.side_ge_of_sideGE_assigned` with `U` replaced by `H` | same |
| `Cover.lean` | `cover_sound`: if 32 rows (bit tables over the pairs symmetry × support, `coverRow`) pass the test `coverTop`, every set of five vacant marks is, up to the four symmetries, disjoint from some support | same |
| `Run.lean` | `excluded_of_run`: an accepted certificate excludes its support, from `Sq26.checkCertFast_sound` | same |
| `LeafIv.lean`, `RowBound.lean`, `LeafRow.lean`, `LeafGeom.lean`, `LeafNE.lean`, `LeafSound.lean` | soundness of the leaf test `SqLeaf27.leafTest` (`../lean_checker/SqLeaf27.lean`, the corner test of `s27_opposite.py` over exact rationals): if it accepts boxes of poses, every family of unit squares with disjoint interiors in those boxes that lies in a container of side `s` has `H ≤ s`. Uses `../S27Endpoint.lean` (the geometry of the row bound and of the middle square). `Sq27.leafTest_sound` | propext, Classical.choice, Quot.sound |
| `LeafState.lean` | from the state of a node to the boxes (`SqLeaf27State.lean`): `leafOk27_sound` | same |
| `Proj.lean` | `sideGEH_of_tree`, `projRun27_sound`, `projected_of_run`: an accepted projection certificate (`SqLeaf27.projRun27`: header is the rack, upstream's cached tree walk with the leaf test `leafOk27`) gives `SideGEH` for its class. Contains a copy of upstream's generic tree induction (`runT_sound`) | same |
| `Data.lean` | the 7,479 supports and the 92 classes as bit masks; the 32 rows of the cover test, each compared with `coverRow` by `decide +kernel`; `coverTop27` by `decide +kernel`; `cover27`, every set of five vacant marks covered | same |
| `Final.lean` | `s27_lower_bound` (and `s27_lower_bound_of_sideGEH`, with the 92 classes given as `SideGEH` statements) | the above |

## Trust boundary

* `hex`: the certificates are not in Lean. They are regenerated from the recipes
  (`../s27_search.py`), held to their SHA-256, and accepted by `sqcheck`, the executable of the
  checker whose soundness theorem is used (`../s27_lean_replay.py`).  The header of each certificate
  (`HeaderOK27`, part of `ExternalRun27`) is not checked by `sqcheck`; the executable `sqhead`
  (`../lean_checker/SqHead.lean`) checks it on the same file (`../s27_lean_headers.py`), and
  `Sq27.externalRun27_of_checks` (`Proj.lean`) combines the two acceptances.
* `hproj` (now `ExternalProj27 projA27`): the 86 classes closed by projection trees and the six
  attained classes.  Each has a projection certificate (a tree of cuts, splits and leaves `E` and
  `G`, regenerated from the recipe, `../s27_lean_projections.py`) that `sqproj`
  (`../lean_checker/SqProj.lean`) must accept for the support of the class.  `projRun27_sound` proves in
  Lean that an accepted run gives `SideGEH`: the header is the rack with every assigned mark in the
  support, the walk is the cached walk of packing-26-unit-squares, and at every leaf `G` the corner test
  `leafOk27` is proved sound.  The run of the 92 certificates: all accepted, none rejected (47,249,592 cuts, 197 `G` leaves;
  `../s27_lean_projections.receipt`; status in `../S27_LEAN_PROJECTION_PLAN.md`).  What is not in Lean: the runs, which execute the checkers as compiled
  code, and that `projA27` is the list of supports that the driver passes (checked by `--summary`).  The
  parsers and the origin of the files do not matter for soundness: the premises ask only that accepted
  certificates exist (`../docs/PREMISES.md`).
* `cover27` (the finite cover of the 201,376 sets) is checked by the kernel (`decide +kernel`); nothing
  uses `native_decide`.
* No human has read these files.  The reduction (`Core.lean`) is a copy of the upstream proof with
  one constant changed.

## Build

The log `build_offline.log` is of the from-scratch build of 3 December 2026 (after the last edit of a Lean file):
56 modules, no error, no `sorry`, 417 s in all; `Data.lean` takes 162 s and about 4 GB of memory more than
the other modules, because the kernel checks the cover there.

`build_offline.py` compiles everything with `lean` and no network, including `../S27Endpoint.lean` and
the Mathlib-free modules `../lean_checker/SqLeaf27*.lean`; see its header.  `lakefile.toml`
is the Lake form of the same dependency and has not been tried.  `gen/` regenerates `Marks.lean`,
`CP.lean`, `Sym.lean` and `Data.lean` from the repository's data.

The upstream project is MIT-licensed (Michael Lingzhi Li, packing-26-unit-squares, commit
62c2534d67872d16757482f12a92a4a87c42ed75).  `Core.lean` is derived from its
`Sq26Lean/Class/SideGE.lean`.
