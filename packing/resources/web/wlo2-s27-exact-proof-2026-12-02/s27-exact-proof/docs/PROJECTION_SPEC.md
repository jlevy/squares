# Specification of the projection trees and their leaves `G` and `P`

Written on 2 December 2026 from the programs, not before them. Where this text and a program differ, the program is
what ran. Each statement names the file that makes it. The exclusion certificates are in the format of `docs/SPEC.md`
of [packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) (commit
62c2534d67872d16757482f12a92a4a87c42ed75) and are not described here.

## 1. What a projection tree is for

Of the 50,449 vacancy classes of the rack, 92 are not excluded. For each of them the claim is not that no packing
exists, but that every packing of 27 unit squares in a square of side `s` with the class's five vacant marks has
`s >= H = 5 + sqrt(2)/2` (the Lean statement `SideGEH B27 marks27 rho27 (maskSet support)`). A projection tree is a
proof tree of the same kind as an exclusion certificate (cuts, splits, empty-tile leaves `E`) in which the branches
that are not excluded end in a leaf `G`: the tree has reduced the poses of the 27 squares to boxes, and the
rational corner test of section 4 shows that squares inside those boxes force `s >= H`.

The 92 classes: 8 whose replay shows only infeasible leaves (`s27_portable.receipt`: every leaf of the branch
analysis is an `E` leaf, so the corner test is not needed there), 78 whose trees have leaves `G` that pass the corner
test, and 6 attained classes whose stored certificates are projection trees too (`s27_class_*.cert.gz`,
`s27_endpoint_class.cert.gz`). `s27_classes.csv` lists them (`projection-infeasible`, `projection-bound`,
`attained`). The number of `G` leaves of each case is in the progress file of the `sqproj` run
(`s27_lean_projections.jsonl`, field `gleaves`).

## 2. File format

A projection certificate is a text file with the header and proof lines of `docs/SPEC.md` of
packing-26-unit-squares: header lines `L`, `RHO`, `MARKS`, `GRID`, `TILES`, `ASSIGNED`, then `PROOF`, then one step
per line. Cuts `C`, splits `S` and the empty-tile leaf `E` are as in that specification. The additions are:

| step | meaning |
|---|---|
| `G` | projection leaf: no argument. The tiles' pose enclosures at this node must pass the corner test (section 4). |
| `P` | "outside" leaf of the patch `s27_opposite.patch`: the node lies outside four strict branch inequalities of one analysis (marks 6, 6, 7, 25 and thresholds 2198, 2304, 1937, 3915 over 1024). Defined in the patch only. |

Header values of the 92 certificates: `L 71339/12500`, `RHO 9999/20000`, 32 marks (`data/boards.json`), a grid of 256
or 384 angle bins, `TILES` and `ASSIGNED` the 27 marks outside the class's vacant set. There is no `RHALF` and
no `RBINS` line (those belong to the s(26) side argument and are not used here).

The patch `s27_opposite.patch` is applied to the stock `e1check.cpp` to give `check`. At a leaf `G`, `check` prints one
line per tile, `MARK i xl xu yl yu sl su`, and its final line is `ACCEPT PROJECTION ...` instead of `ACCEPT ...`:

* `xl, xu, yl, yu` bound the centre of tile `i` over all remaining pose polygons of all angle bins, in units of
  1/100000 of the board, rounded outwards;
* `sl, su` bound `min(|sin theta|, |cos theta|)` of its side angle over the same bins (same units, from the bin's
  geometry), and `sl >= 0`, `su <= 100000`.

`s27_opposite.py` (`verify`, `find_corner`) reads those lines and runs the corner test with exact rationals.

## 3. What the walk checks

The cuts, splits and `E` leaves are checked exactly as for an exclusion certificate, by the same code in each checker:

* `check` (patched `e1check`, GMP integers);
* `s27_sample_check.py` (second implementation, exact `Fraction`s, no code shared with `e1check`);
* `sqproj` (the cached tree walk of the Lean checker of packing-26-unit-squares, `SqCheck.treeRunFastG`, unchanged;
  `lean_checker/SqProj.lean` only parses the file).

`sqproj` also checks the header (`rackHeaderOk`, `lean_checker/SqLeaf27Header.lean`): the side, the core, the 32
marks, and that every assigned mark is in the support passed on the command line. `sqproj` refuses `P` and refuses
`RHALF`/`RBINS` (unknown header keys); an accepted certificate has neither.

## 4. The corner test at a leaf `G`

At a leaf `G` each tile `i` has a box `X_i x Y_i` for its centre and a range `T_i` for `min(|sin|, |cos|)`. The test
is on exact rationals (`s27_opposite.py`; in Lean `SqLeaf27.leafTest`, `lean_checker/SqLeaf27.lean`). For a corner
of the board, taken after the reflection that sends it to the northeast:

1. **Roles.** The tile whose box centre is nearest to `(B - 1.43, B - 1.43)` is the *middle* square. Two rows of
   four tiles are chosen along the two walls at the corner, tile `k` of a row nearest to `(3.5 - k, B - 0.5)` (the
   second row by exchanging the axes). The nine tiles must be distinct. `B = 71339/12500`.
2. **Middle square.** `min(|sin|, |cos|) >= 0.59` and the two components then lie in `[0.59, 0.81]`.
3. **Anchors.** The first tile of each row (the anchor) has `su <= 7/100`. Its tip (the corner of the anchor square
   nearest the middle square) is computed in interval arithmetic and must lie within `0.61` of the middle square's
   centre along the wall and across it.
4. **Rows.** For each row a chord height `h` is chosen from `1/4`, `8/25`, `7/20` and `j/1000` for `251 <= j <= 349`
   such that for the other three tiles of the row, the offsets from the anchor, taken in the anchor's frame, lie
   in the strip required by the Lean lemma `S27Endpoint.projected_row_support` (offset of tile `k` within `1/4`
   of `-k` along the row, height clearance, relative cosine at least `0.99`).
   When no single height works for every sine of the anchor, one height for `s <= 0` and one for `s >= 0` is used.
5. **Result.** The tests give the hypotheses of `S27Endpoint.nine_square_bound` / `endpoint_from_offsets`:
   the container has side at least `H`.

The Python test tries the four corners in the order northeast, southwest, northwest, southeast and takes the first
that passes. The Lean test tries all four. The Lean test is a re-implementation, not a transcription: its role
selection is the same nearest-centre rule, and nothing about the selection needs a proof, only the inequalities
that are tested.

## 5. What is proved about the test

`Sq27.leafTest_sound` (`lean27/Sq27/LeafSound.lean`): if `leafTest` accepts boxes, every family of unit squares with
pairwise disjoint open interiors whose centres and angles are in those boxes, inside any axis-parallel container
of side `s`, has `H <= s`. `Sq27.leafOk27_sound` (`LeafState.lean`) adds the step from the state of a tree node to
the boxes: poses in the state's polygons and bins give the boxes (`boxOfRow_sound`, `cone_tilt`). The geometry is
`S27Endpoint.lean`; the interval calculus is `lean27/Sq27/Leaf*.lean` and `RowBound.lean`. `Sq27.projRun27_sound`
(`Proj.lean`): an accepted `projRun27` run gives `SideGEH` for the class of the support. These theorems use
`propext`, `Classical.choice`, `Quot.sound` only (`lean27/build_offline.log`).

## 6. What is not specified here

* The recipe of each tree (bins, extra split depth) and its SHA-256 are in `recipes_portable/*projections.recipes`;
  the engine that regenerates the trees is `engine.cpp` of packing-26-unit-squares with the options in
  `s27_search.py`. Nothing in this document says that the engine's output is complete or minimal.
* The leaf `P` is not used by `sqproj`; if a certificate contained it, `sqproj` would refuse it. None of the 92
  certificates contains `P`: `sqproj` accepted all 92 (`s27_lean_projections.receipt`) and refuses `P` (the control that replaces the first
  `G` leaf by `P` is refused, `s27_lean_projection_controls.receipt`).
* The Python and Lean corner tests are not proved equal. The Lean test is proved sound; the Python test is checked
  against the Lean one on the leaves that were run (`S27_LEAN_PROJECTION_PLAN.md`).
