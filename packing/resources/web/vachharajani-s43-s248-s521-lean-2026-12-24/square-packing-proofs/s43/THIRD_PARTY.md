# Third-party work

## Mathematics and programs that this proof builds on

| what | whose | where |
|---|---|---|
| the 45 marks: rows of 6, 7, 6, 7, 6, 7, 6 points, at x = 1, …, 6 and x = 0.5, …, 6.5. We changed the heights of the rows, none of them by more than 0.0184 | Wolfram Bentz | *Optimal packings of 13 and 46 unit squares in a square*, Electronic Journal of Combinatorics 17 (2010), #R126, Theorem 8 and Figure 1 |
| a proof in Lean that 45 marks of this kind, with the rows at the heights 0.902 + 0.866 r, meet every unit square strictly inside the square of side 7 (`strict_unavoidable`), and s(46) = 7 from it (`s46_eq_seven`). It is older than ours; no file of it is used here | chelokot | github.com/chelokot/square-packing-archive, `formal/SquarePackingArchive/Records/Square46.lean` (first commit 4 September 2026; read at `e1e9ef5d`) |
| the rule for a triangle of marks with sides of length at most 1: a unit square with its centre in the triangle contains a corner of it | Erich Friedman; Bentz's paper names W. Stromquist for it, too | *Packing unit squares in squares*, Electronic Journal of Combinatorics, Dynamic Survey DS7, Lemma 3; in Bentz's paper Lemma 2 |
| the rule of chords: after the tiles have been separated, their closed chords on a common line are pairwise disjoint, so their lengths add (six squares at side 6; five at side 5, where the chords of four squares restrict the fifth). Behind it stands an observation: a line that lies near the centre of a unit square meets the square in a length of at least 1. What we use of both is proved in Lean here | in the later paper of Wolfram Bentz, proofs of Theorem 9 and Theorem 11; the observation is Hiroshi Nagamochi's, by Lemma 4 of that paper | *Optimal packings of 22 and 33 unit squares in a square*, arXiv:1606.03746 (2016), which cites H. Nagamochi, *Packing unit squares in a rectangle*, Electronic Journal of Combinatorics 12 (2005), #R37. Both theorems of the paper are in Lean in chelokot's archive (5 September 2026, s(33) = 6 and s(22) = 5); no file of it is used here |
| the set-up: a fixed set of marks such that every unit square in the container has one of them inside; every square takes a mark that is nearest to its centre, measured in the frame of the square; the marks that are left over give the cases, up to symmetry (18 squares: 21 marks, three left over, 187 cases). In the program of that proof also: the polygons of possible centres for ranges of turns, the cut of such a polygon by a forbidden region, and the rule for two squares by arcs of directions | Mira Cult | *The smallest square that holds 18 unit squares*, github.com/Mira-Cult/math, folder `notes/geometry/unit-square-packing-18` (first published 20 November 2026; read at `78bec6aa`: `proof.md`, the section "Covering every possible assignment"; `replay/lattice_kernel.cpp`, `replay/arc_pair_variant.py`); the rule for two squares is proved in the texts of wlo2 and of J. de Winter |
| this set-up with marks of Bentz, two of them left over (20 squares: the 22 marks of Figure 3 in Bentz's later paper, 231 pairs, 67 cases under the two reflections; every case is excluded there with the program of Mira Cult's proof). The text there also has the rule of chords, for five squares on one line at side 5 | Joost de Winter | github.com/JoostdeWinter/square-packing, folder `lower_n20/` (run of 20 November 2026) |
| the same set-up at side 6, for s(31) = 6: 33 marks (the red points of Figure 2 in the same paper of Bentz, at other heights), two of them free, with a program adapted from J. de Winter's `n20.py`, which runs the geometry kernel of Mira Cult's proof; a table of starting polygons for 64 ranges of turns (made with Mira Cult's program for such tables, changed by wlo2); the rule of chords for six squares on one line, with a depth of its own for each range of turns (proved in Lean there: `band_sound`). Much of that proof is in Lean, with a checker of leaves that is proved sound there, is run by `native_decide` and settles one case | wlo2 | github.com/wlo2/s31-exact-proof; github.com/jlevy/squares, issue 1132 |
| the set-up with 30 marks, four of them left over, for 26 squares. That proof is complete in Lean, with checkers of certificates that are proved right there and `native_decide` for each of the 13,755 cases; no file of it is used here | Michael Lingzhi Li | *The smallest square containing 26 unit squares*, November 2026, github.com/MichaelLLi/packing-26-unit-squares; github.com/jlevy/squares, issue 1114. Used by wlo2 for 27 squares (32 marks, five left over): github.com/wlo2/s27-exact-proof, issue 1130 |
| the set-up with 32 marks, four of them left over, for 28 squares. That proof is complete in Lean: a search program is proved right there (`lean/Sq28/SearchSound.lean`: `search_sound`, `classify_sound`), and 26 compiled evaluations (`decide +native`) run it on all of its 9,094 cases; one more evaluation makes the test for a last refinement. It is older than ours; no file of it is used here | FFMeat | github.com/FFMeat/packing-28-unit-squares (21 December 2026; read at `d0f86062`, texts at `701037a9`); github.com/jlevy/squares, issue 1357 (all 27 evaluations repeated by the registry: pull request 1409) |
| the search (on a line with six squares, branch on the first one that can leave the condition on chords); the rule that five squares with chords on one line restrict a sixth (by hand, with four and a fifth, in Bentz's proof for 22 squares); and much of the geometry of one case, for s(31) = 6. Our cut of a polygon by an open region follows `check.cc`, too | Joost de Winter | github.com/JoostdeWinter/square-packing, folder `s31_chords_dec20/` (`PROOF.md`, `check.cc`, `SOURCES.md`); github.com/jlevy/squares, issue 1355 |

These projects name the AI models that worked in them: M. L. Li and wlo2 name Claude (M. L. Li also GPT-6.2 Astra, as a reviewer); FFMeat names OpenAI Codex; chelokot's archive names GPT 6 Astra ("AI research and formalizations"); Mira Cult's text names GPT-6.2 Astra; J. de Winter's folder for 20 squares names GPT-6.2 Astra and Claude, and the one for s(31) names GPT-6.3 Astra.

## Files derived from a program of somebody else

These files are derived from J. de Winter's `check.cc` (MIT licence, Copyright (c) 2026 Joost de Winter). The licence text is in
`third_party/deWinter/LICENSE`; it goes with every copy of them.

- `outside/first/ck_v5.cc`
- `outside/second/logger1.cc`, `logger2.cc`, `logger3.cc`, `logger4.cc`
- the search in `lean/SqPack/SqPack/T2/Opus/N43/Search43.lean`, which `Wide43.lean` and `Deep43.lean` use. It is written anew in Lean and
  follows the search of `ck_v5.cc`. The file does not name J. de Winter, because its bytes are those of the runs: whoever passes it on has to pass on this notice and the licence text with it

The heads of the C++ files name the origin with the wrong repository ("jlevy/squares"). The files are printed here as they were run, because the
receipts are bound to their bytes. The right origin is the one in the table.

The checker `outside/second/chk43.cc` and the check of the cover `outside/first/coverpoly.py` were written apart from `check.cc`.

## Fetched at build time

The build fetches the Lean 4 toolchain `leanprover/lean4:v4.36.0` (Apache-2.0) and the packages of `lean/SqPack/lake-manifest.json` at their pinned revisions.
The last column is the first line of the LICENSE file of each package at that revision.

| package | repository | revision | first line of its LICENSE |
|---|---|---|---|
| mathlib | https://github.com/leanprover-community/mathlib4 | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` | Apache License |
| plausible | https://github.com/leanprover-community/plausible | `054b228ce0ac61d767c6e71ba73a24728f191b72` | Apache License |
| LeanSearchClient | https://github.com/leanprover-community/LeanSearchClient | `4fb58e749ef3fc0395fe274f6cab70c2ea85f1c9` | Apache License |
| importGraph | https://github.com/leanprover-community/import-graph | `8370c640afcd1cc3fb1cb9bf1560cc66eafee5e0` | Apache License |
| proofwidgets | https://github.com/leanprover-community/ProofWidgets4 | `2f0f3520daeac2d9310ff25b7a877a0e5cdaa203` | Apache License |
| aesop | https://github.com/leanprover-community/aesop | `66ff77cf0c4c898799e4b94d14db55f7a02d0c5a` | Apache License |
| Qq | https://github.com/leanprover-community/quote4 | `ff055a2fcc835935e0ae607339b455a5f5896b4b` | Apache License |
| batteries | https://github.com/leanprover-community/batteries | `b4b25a3886a16daacaf6615c2eea7170a6e8f458` | Apache License |
| Cli | https://github.com/leanprover/lean4-cli | `50810f72af7618bee62fe9800dc26e806c188703` | MIT License |
