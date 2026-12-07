# Premise checklist

Follows the four preconditions that the tracker sets before an imported lower bound is promoted: identity,
premises, complete scope, labelling. Each entry names the file that states it. Where nothing states it, the entry
says so.

## Identity

* **Number of squares and side.** n = 27. The claim is `s(27) >= H` with `H = 5 + sqrt(2)/2 = 5.7071068...`. The rack
  board has side 71339/12500 = 5.70712, slightly above `H`. (`data/boards.json`, `lean27/Sq27/Marks.lean`,
  `lean27/Sq27/Data.lean`: `B27`, `H`.)
* **Distance bound.** `rho = 9999/20000` (core `9999/10000`, half of it). Required: `0 < rho < 1/2`
  (Lean `Sq27.ρ27_lt_half`, `lean27/Sq27/Final.lean`).
* **Marks.** 32 marks in six rows of 5, 6, 5, 5, 6, 5 at heights `0.900, 1.770, 2.640` and their mirror images,
  spacing `0.955`, centred on the board, numbered by increasing `(y, x)`: `data/boards.json` (exact fractions),
  `s27_feasibility.py` (`marks()`), `lean27/Sq27/Marks.lean`. `rackMarks` in `lean_checker/SqLeaf27Header.lean` holds
  the same list; `lean27/Sq27/Proj.lean` proves the two lists equal (`rackMarks_eq`, kernel computation).
* **Certificate format.** Exclusion certificates: `docs/SPEC.md` of packing-26-unit-squares (commit
  62c2534d67872d16757482f12a92a4a87c42ed75). Projection certificates: `docs/PROJECTION_SPEC.md`.
* **Hashes.** SHA-256 of the plaintext certificate. Certificates are regenerated and compared with
  `recipes_portable/*.recipes` (7,431 exclusion rows, 86 projection rows); 48 exclusion certificates and the six
  attained certificates are stored. Engine and checker sources are pinned in `S27_PROOF_STATUS.md` (commit
  62c2534, three SHA-256 digests); the engine must be built with `-ffp-contract=off` (`portability/README.md`).
* **Checkers of record.** Exclusions: stock `e1check` and the Lean checker `sqcheck`. Projection trees: patched
  `e1check` (`check`) with `s27_opposite.py`, and the Lean checker `sqproj`. `docs/INDEPENDENCE.md` says who wrote
  what.

## Premises

* **Containment convention.** Squares are closed, interiors pairwise disjoint, boundary contact allowed; a square
  lies in the container when it is a subset of it (Lean `Packs`, upstream `Sq26Lean/Defs.lean`).
  `unitSquare`, `openSquare`, `boardAt` of upstream's `Sq26Lean/Framework/Basic.lean` are what the leaf proof uses.
* **Mark property.** Every unit square inside the board has a mark within `rho` of its centre in the maximum norm of its
  own frame. Proved in Lean: `Sq27.cp_27` (`lean27/Sq27/CP.lean`; 61 angle bins, each by `decide +kernel` with the
  checker `CPCheck.binOKt` of packing-26-unit-squares). Checked outside Lean by `s27_cover_check.py` (exact
  rational polygons).
* **Ownership.** Because `rho < 1/2`, the mark chosen by a square is an interior point of it, so two squares do not
  choose the same mark, and 32 - 27 = 5 marks are unowned (`Sq27.side_ge_of_sideGEH` in `lean27/Sq27/Core.lean`, derived from upstream
  `Sq26Lean/Class/SideGE.lean`).
* **Symmetries.** Four maps of the board (the identity, the two mirror images and the half turn) are
  symmetries of the rack: `data/recount.py` recomputes this from the coordinates, `Sq27.symPerms_sym` proves it in Lean
  (`lean27/Sq27/Sym.lean`). The two axis exchanges are not symmetries.
* **Classes.** C(32,5) = 201,376 sets of five vacant marks fall into 50,449 orbits (`data/recount.py`,
  `s27_feasibility.py`, `s27_verify_all.py`); the Lean statement is `Sq27.cover27`, checked by the kernel (`coverRow`, `coverTop`, `cover_sound` in
  `lean27/Sq27/Cover.lean`; `decide +kernel` in `Data.lean`).
* **Exclusion.** For each of 7,479 supports (the occupied marks of a certificate) the certificate excludes every
  class whose five vacant marks lie outside the support (`Sq27.excluded_of_run`, from upstream
  `checkCertFast_sound`, for any board, marks and tiles).
* **Side argument.** For the 92 other classes, `Sq27.projRun27_sound`: an accepted run of `projRun27` gives `SideGEH`.
  The corner test is `SqLeaf27.leafTest`, proved sound by `Sq27.leafTest_sound` against `S27Endpoint.lean`.
* **Containers below the board.** A packing in a container of side `s <= 5.70712` is moved to the concentric board of
  side 5.70712; for `s > 5.70712` the bound `H < 5.70712` is trivial (`Sq27.s27_lower_bound_of_sideGEH`, the case
  split of `Final.lean`).
* **Upper bound.** Göbel's 1979 packing of side `H` is not formalised here. The tracker's record verifies it exactly.

## Complete scope

* **One class.** Every class is covered by an exclusion support or is one of the 92 projection and attained classes
  (`data/recount.py`: 50,357 + 92 = 50,449; the same count in `s27_classes.csv`, `s27_verify_all.py` and the Lean
  cover `Sq27.cover27`).
* **One certificate.** The tree is consumed exactly and every branch ends in a leaf (the upstream walk). The header
  of a certificate must be the rack with every assigned mark in the support (`rackHeaderOk`,
  `Sq27.rackHeaderOk_sound`). `sqproj` checks it for a projection certificate. For an exclusion certificate it is
  part of the statement `ExternalRun27` (`HeaderOK27`); `sqcheck` does not check it, and the Lean program `sqhead`
  (`lean_checker/SqHead.lean`) does, on the same file with the parser of `sqcheck`. `s27_lean_headers.py`
  regenerated each of the 7,479 certificates (the 48 stored ones are read), required its SHA-256 to equal the
  recipe's and the one recorded when `sqcheck` accepted it, ran `sqhead` with the support of the recipe, and required the
  parsed counts (steps, cuts, pair, leaves, splits, tiles) to equal those of `sqcheck`: 7,479 of 7,479 accepted, none rejected (1.96 worker-hours, 59 minutes on 2 workers)
  (`s27_lean_headers.receipt`). `Sq27.externalRun27_of_checks` (`lean27/Sq27/Proj.lean`) turns the two
  acceptances of one certificate into `ExternalRun27`. `s27_lean_replay.py` also checks that the tiles printed by
  `sqcheck` equal the support and that the used marks lie inside it.
* **The runs.** Stock `e1check`: 7,479 of 7,479 exclusion certificates; patched `check`: the 86 projection trees
  with every leaf infeasible or passing the corner test, and the six attained certificates (`s27_portable.receipt`).
  `sqcheck`: 7,479 of 7,479 (`s27_lean_replay.receipt`). `sqproj`: 92 of 92 accepted
  (`s27_lean_projections.receipt`). Second implementation: all 92 projection certificates and 24 random exclusion
  certificates (`s27_portable_projection_all.receipt`, `s27_portable_projection_spot.receipt`,
  `s27_portable_sample_check.receipt`).
* **Outside Lean.** The premises ask only that, for each support, some certificate exist that the Lean checker
  accepts. The value that an executable parsed from a file is such a certificate whatever the parser did, so neither the
  parsers nor the origin of the files are premises (a parser fault can only make a check fail). The runs rest on: the
  Lean compiler, which turned `checkCertFast`, `rackHeaderOk` and `projRun27` into the executables `sqcheck`, `sqhead`
  and `sqproj`, and the few lines around them that print `ACCEPT` only for an accepted certificate (`processFile` of
  upstream `SqCli.lean`, `headFile` of `SqHead.lean`, `processProj` of `SqProj.lean`); the supports given to `sqhead`
  and `sqproj`, which they print back and the drivers compare, being the lists `supports27` and `projA27` of
  `Data.lean` (the `--summary` of the drivers; `s27_lean_replay.py --summary` compares the classes covered); and, for
  the exclusions, `sqhead` and `sqcheck` having parsed the same bytes, so that the header check and the run concern
  one certificate (the driver compares the SHA-256 and the parsed counts; the parser is the same pure function). The
  SHA-256 against the recipes otherwise serves reproducibility: the files are those the search produced.

## Labelling

* The lower bound is complete at the level of the exact checkers for the exclusions (two complete runs of two
  checkers on the same certificates, which are two programs but not two methods) and for the projection trees on the Lean side (`sqproj`: 92 of 92 accepted). The Python corner test and the patched
  checker have run on all 92.
* The Lean theorem `Sq27.s27_lower_bound` is conditional on `ExternalRun27 supports27` and `ExternalProj27 projA27`.
  Its axioms are `propext`, `Classical.choice` and `Quot.sound`; the cover `cover27` is checked by the kernel.
* The second implementation is a sample for the exclusions (24 certificates) and complete for the projection trees,
  with 300 cuts per certificate justified from first principles. A sample does not establish a class.
* Attainment of `H` by a packing of side exactly `H` is open for 78 of the 92 classes; it does not affect the value.
* No human and no outside party has reviewed any program, proof or document.
