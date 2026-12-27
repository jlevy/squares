---
type: is
id: is-01mawbdqdcm9b6zs7yspnppp69
title: "Import Ender Bailey: general Lean 4 theorems on squares near a full k x k grid (small tilts gain in proportion to the tilt exactly when k + m cells are empty, gains of order eps^2 with fewer holes, a line budget at any tilt; tilt_bound conditional on Cornered), ender-bailey/square-packing-results 7c9f40c lean-general/ (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T18:15:21.772Z
updated_at: 2026-12-27T18:15:21.772Z
---
Import of the general theorems that ender-bailey/square-packing-results adds in lean-general/ at 7c9f40c7bd9d94930def65e8afa2bb2fc8dc979e ("Add general theorems in Lean on squares near a full grid", authored and committed by Ender Bailey at 07:09:39Z on 27 December 2026, with a Co-Authored-By trailer naming Claude Opus 5.6), the head by `git ls-remote` at 18:14:53Z on 27 December. Read by lane-ag-1227 (intake pass of 27 December 2026, epic think-sy2r, coord-1225) from a clone made without a checkout, by `git log`, `git diff --stat`, `git show --name-status`, `git ls-tree -l`, `git grep` and `git show` of the READMEs, lean-toolchain and lakefile.toml; nothing retained, built, checked or run. No issue reports it.

The commit: 40 files, 11,460 lines added; lean-general/ is 39 files, 607,137 bytes (Git tree 5501a3648494), with one line added to the root README's licence note and a section "General theorems in Lean". Lean 4.36.0 (lean-toolchain), requiring Michael Lingzhi Li's packing-26-unit-squares at eb9815785e40585624ef3a09f673246af86a99d4 (subDir lean), which brings Mathlib; Theory.lean prints the axioms of each theorem. Licence: the root LICENSE is MIT (Ender Bailey); Marks/Overlap.lean is adapted from Li's project under LICENSE.Li (MIT).

Claims, as lean-general/README.md states them and not checked. For every k, about squares near a full k x k grid; "None of them solves an open case, and none gives a record packing"; Lean's kernel with its three standard axioms, without native_decide (git grep finds the word only in prose), no sorry or axiom declaration found by git grep; "Nobody outside the project has reviewed the statements".
- fewest_holes, least_holes, loosening_holes, loosened, beats_grid: with m the least whole number with k <= m^2 + m + 1, small tilts save a length in proportion to the tilt exactly when at least k + m cells are empty (k^2 - k - m squares turned by a small theta fit in side k - theta + (k + 3) theta^2 for 4(k + 1) theta <= 1; with more squares, tilts up to eps leave the side at k - 3 k^2 eps^2 or more for 9 k eps <= 1).
- side_ge, small_tilts, linear_gain, few_holes, more_holes: gains of order eps^2 with fewer empty cells, e.g. k^2 - k - 1 squares tilted by at most eps fit in side k - k eps^2/27 (linear_gain, 0 < eps <= 1/(20k)).
- tilt_bound: L >= k - (9k + 5) eps^2/4 for k^2 - k - 1 squares, conditional on the hypothesis Cornered (k - 1), which the README says is false for k = 4 to 9 and has a proof "by hand and with a solver" for k >= 10 that is not in Lean and not published.
- near_grid, exists_opposingPair, first_order, bend, spread, slack_le, one_per_cell, all_blocked, near_cells, one_extra_hole: structure near the grid for k^2 - k squares in side L < k.
- exact_budget, saving_le, chords_ge, gain_le, bare_lines, gaps_ge, chord_formula, block_saving, corner_cost, lone_square, not_all_alone: a line budget at any tilt; one tilted square saves at most 3 - 2 sqrt 2, so k^2 - k squares in side k - d need at least about 5.8 (k - 1) d tilted squares (the root README's example).
- push_across, push_upwards, push_both, hole, room, exists_factor, packing_hole, and the steps sides, pair_rule, P_rule, row_packing, row_right, column_packing, column_top, budget, upright_count, tilted_count.
The build is stated at about 10 minutes on four cores after `lake exe cache get`, with several gigabytes downloaded.

Credit, as the README states it: Ender Bailey using Claude Opus 5.6; "the main ideas are Joost de Winter's", for 30 squares (jlevy/squares#1364), and the rules of the Steps section are his (s30_proof), the Lean proofs made without his text; Hakan Karakus's exact count of lengths on one line (Hakkush-07/square-packing at 5debee2); the unit-chord test from wlo2 (#1132) and the wall-strip lemma of Stromquist and Nagamochi; Evan Daniel's ChordLine.lean and ChainLocalMin.lean (at 9f54954) and his RyuLayers.lean, which the README says already proves its left-out two-strip theorems; Hiroaki Hosono's small packings (e2c24ca); the definition Sq26.IsPacking is Li's. The README calls its searches for earlier versions weak evidence.

Stage 1 owes: the pin; the map of each theorem to the record (general-theorems.yaml, the asymptotic register, T-464 at 30 squares, and Daniel's and Karakus's Lean already retained), with what is new as the README itself flags it; whether tilt_bound's hypothesis is recorded as such; the credit and AI disclosure; a price for the replay (a Lean build of about 10 minutes on four cores by the source, under the cap); and the draft significance, since a result with no issue at S4 or above gets an issue the project opens. Nothing is decided here.
