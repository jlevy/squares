
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25553525.svg)](https://doi.org/10.5281/zenodo.25553525)

# Square packing proofs

Machine-checked Lean 4 proofs about packing unit squares in a square: for a number n, **s(n)** is the least side of a square that
holds n non-overlapping unit squares, each at any position and any rotation. The **Grade** column says what a proof rests on:
*kernel* = Lean's kernel and the three standard axioms only; *native* = also `native_decide` evaluations, which trust Lean's
compiler; *computer-assisted* = a Lean reduction plus an exact computation outside Lean.

For a result of grade *kernel* or *native*, the closing Lean theorem states `IsOptimal n L`: n unit squares fit in side L, and no
smaller side works. The computer-assisted proof of v1.3.0 is different: its Lean theorem has a hypothesis about one reference
board, and an exact computation outside Lean settles it. v1.5.0 proves that hypothesis in Lean. The four theorems about rectangles
in v1.5.0 are packing bounds, not `IsOptimal` statements. Every folder records the axioms of its theorem and the build that
checked it.

By **Poojan Vachharajani**, with AI assistance from Anthropic **Claude Fable 5.2** (prover and lead), Anthropic **Claude Opus 5.6**
(prover) and OpenAI **GPT-6.2 Astra** (reviewer and second prover).

## Results

| n | s(n) | Lean theorem | Grade | Status before | Folder |
|---|---|---|---|---|---|
| 38 | **6 + √2/2** | `SqPack.isOptimal_38 : IsOptimal 38 (6 + Real.sqrt 2 / 2)` | native | open: best lower bound 6.580066127955 ([#1330](https://github.com/jlevy/squares/issues/1330)) | [`s38/`](s38/) |
| 43 | **7** | `SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7` | native | open: best lower bound 6.94363044577 ([#1330](https://github.com/jlevy/squares/issues/1330)) | [`s43/`](s43/) |
| 190 | **14** | `SqPack.isOptimal_190 : IsOptimal 190 14` | kernel | open: best lower bound 13.962837446 ([squaremath.org](https://squaremath.org/cases/190.html)) | [`s190/`](s190/) |
| 248 (k² − 8 for k = 16) | **16** | `H248c0.isOptimal_248 : SqPack.IsOptimal 248 16` | native | open: best lower bound 15.9645 ([#1330](https://github.com/jlevy/squares/issues/1330)) | [`s248/`](s248/) |
| 521 (k² − 8 for k = 23) | **23** | `Astra521.isOptimal_521 : SqPack.IsOptimal 521 23` | native | reported, not in Lean, by Tessera ([#1405](https://github.com/jlevy/squares/issues/1405)) | [`s521/`](s521/) |
| k² − 5, every k ≥ 9 (76, 95, 116, 139, …) | **k** | `SqPack.T2.isOptimal_sq_sub_five_from_nine : 9 ≤ k → IsOptimal (k^2 - 5) k` | kernel | reported for k ≥ 7 by M. Khalili and S. Gharabaghi ([#973](https://github.com/jlevy/squares/issues/973)); for k ≥ 10 by a Lean reduction to one board, which programs outside Lean check | [`k2minus5/`](k2minus5/) |
| k² − 6, every k ≥ 11 (115, 138, 163, 190, 219, …) | **k** | `SqPack.isOptimal_sq_sub_six_from_eleven : 11 ≤ k → IsOptimal (k^2 - 6) k` | kernel | k ≤ 31 (except 190, v1.0.0 here): reported, not in Lean, by J. de Winter ([#1290](https://github.com/jlevy/squares/issues/1290)); k ≥ 32: open | [`k2minus6/`](k2minus6/) |
| k² − 6, every k ≥ 9 (75, 94, 115, 138, …) | **k** | `SqPack.isOptimal_sq_sub_six_from_nine : 9 ≤ k → IsOptimal (k^2 - 6) k` | kernel | reported, not fully in Lean: 94 by J. de Winter ([#1290](https://github.com/jlevy/squares/issues/1290)), 75 and every k ≥ 9 by H. Karakuş ([#1309](https://github.com/jlevy/squares/issues/1309)); k ≥ 11: v1.1.0 here | [`k2minus6-k9/`](k2minus6-k9/) |
| 354, 393, 434 (k² − 7 for k = 19, 20, 21) | **19, 20, 21** | `SqPack.isOptimal_354 : IsOptimal 354 19`, `isOptimal_393`, `isOptimal_434` | kernel | open | [`k2minus7-cells/`](k2minus7-cells/) |
| 317, 477 (k² − 7 for k = 18, 22) | **18, 22** | `SqPack.isOptimal_317 : IsOptimal 317 18`, `SqPack.isOptimal_477 : IsOptimal 477 22` | kernel | reported, not in Lean, by J. de Winter ([#1325](https://github.com/jlevy/squares/issues/1325) for 317, [#1330](https://github.com/jlevy/squares/issues/1330) for 477); 477 also computer-assisted: v1.3.0 here ([#1331](https://github.com/jlevy/squares/issues/1331)) | [`k2minus7-cells-317-477/`](k2minus7-cells-317-477/) |
| k² − 7, every k ≥ 22 (477, 522, 569, …, 954, …) | **k** | reduction `SqPack.Board49.deficit_of_cover` in Lean; the reference side 23 by exact computation (now in Lean too: next row) | computer-assisted | open | [`k2minus7-family/`](k2minus7-family/) |
| k² − 7, every k ≥ 22 (477, 522, 569, …, 954, …) | **k** | `SqPack.isOptimal_sq_sub_seven_from_twentytwo : 22 ≤ k → IsOptimal (k^2 - 7) k` | kernel | every k ≥ 22, computer-assisted: v1.3.0 here ([#1331](https://github.com/jlevy/squares/issues/1331)); 19 ≤ k ≤ 33, not in Lean: J. de Winter ([#1330](https://github.com/jlevy/squares/issues/1330)); 477 already in Lean: v1.4.0 here | [`k2minus7-family-lean/`](k2minus7-family-lean/) |

```text
'SqPack.isOptimal_190' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_sq_sub_six_from_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_sq_sub_six_from_nine' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_354' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_393' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_434' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_317' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_477' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.T2.isOptimal_sq_sub_five_from_nine' depends on axioms: [propext, Classical.choice, Quot.sound]
'SqPack.isOptimal_sq_sub_seven_from_twentytwo' depends on axioms: [propext, Classical.choice, Quot.sound]
```

`SqPack.isOptimal_38` depends on the three standard axioms and on 12,031 `native_decide` evaluations of a search program that is
written and proved correct in Lean (`s38/receipts/axioms.txt` lists all 12,034 names); see [`s38/README.md`](s38/README.md).
In the same way, `SqPack.T2.N43Join.isOptimal_43` depends on the three standard axioms and 269 `native_decide` evaluations of a
search program, and `H248c0.isOptimal_248` and `Astra521.isOptimal_521` on the three and 6,145 and 1,537 evaluations of a
program that checks a table of weights; the programs and their soundness proofs are in Lean. See
[`s43/README.md`](s43/README.md), [`s248/README.md`](s248/README.md) and [`s521/README.md`](s521/README.md).

The k² − 6 theorem is one statement for infinitely many n, not a list of cases: s(k² − 6) = k for every natural k ≥ 11.
Inside the competition range n ≤ 1000 it gives the 21 cells 115, 138, 163, 190, 219, 250, 283, 318, 355, 394, 435, 478, 523,
570, 619, 670, 723, 778, 835, 894, 955. The k ≥ 9 release (v1.1.1) adds the cells 75 and 94: it formalizes in Lean the certificates of
J. de Winter and H. Karakuş, who reported these two values first, and joins them with the k ≥ 11 theorem.

## What is in a folder

A folder holds one cell, a group of cells or a family: `s<n>/` for a single cell, `k2minus5/` for the family n = k² − 5
(k ≥ 9), `k2minus6/` (k ≥ 11) and `k2minus6-k9/` (k ≥ 9) for the family
n = k² − 6, `k2minus7-cells/` and `k2minus7-cells-317-477/` for single cells of n = k² − 7, `k2minus7-family/` for the family
n = k² − 7 (k ≥ 22) as a computer-assisted proof, and `k2minus7-family-lean/` for the same family with every step in Lean, together
with four theorems about ab − 7 unit squares in a rectangle (two for a, b ≥ 22, one for a ≥ 2, b ≥ 75, one for a, b ≥ 75).
The folders are not all alike; the README of each says what it holds. In general:

- `README.md`: the exact theorem, the definitions it is stated with, how the proof works, how to build it (in some
  folders partly in `PROOF.md` and `BUILD.md`);
- `AUDIT.md` (not in `s38/`, `s248/`, `s521/` and `k2minus7-family/`): the soundness audit (axioms, `sorry`/`native_decide`/`axiom` scan,
  statement check, pinned dependencies, and any difference from the tree that was built);
- `lean/`: the Lake project, pinned to an exact Lean toolchain and exact Mathlib and dependency commits. In `s38/` and
  `k2minus7-family-lean/` a script first writes part of the modules, 12,028 and 20,439 files. In `k2minus7-family/` the project is
  the reduction only; the computation for the reference board is not in Lean. `k2minus5/` has no project of its own: its
  `lean-overlay/` holds three modules that are added to the project of `k2minus6-k9/`;
- `receipts/`: the record of the build that checked it (axiom output, exit codes). The layout differs from folder to folder. The
  SHA-256 of every shipped `.lean` file is in a list there or at the top of the folder;
- `tools/` (in most folders): the build and check scripts.

## How this repository is kept up to date

- **New results get new folders**, and a row in the table above, only after the Lean build has passed and a review has accepted
  the result. Partial results (lower bounds, conditional theorems) are not added as results.
- **What comes next.** The next cells after 38 whose best known packing has side k + √2/2.
- **Releases.** Every addition is a tagged release (`v1.0.0` = s(190), `v1.1.0` = s(k² − 6) = k for k ≥ 11, `v1.1.1` = the same for k ≥ 9, `v1.2.0` = s(354), s(393), s(434), `v1.3.0` = s(k² − 7) = k for every k ≥ 22, computer-assisted, `v1.4.0` = s(38), s(317), s(477) and s(k² − 5) = k for k ≥ 9, `v1.5.0` = s(k² − 7) = k for every k ≥ 22, with every step in Lean, `v1.5.1` = s(43), s(248) and s(521)). The tag identifies the
  release. The DOI [10.5281/zenodo.25241145](https://doi.org/10.5281/zenodo.25241145) leads to the latest version deposited on
  Zenodo; on 23 December 2026 Zenodo listed v1.0.0, v1.1.0, v1.1.1 and v1.3.0, the last with the cells of v1.2.0. Folders of
  earlier releases are not changed afterwards, except for documentation fixes, which are listed in the folder's `AUDIT.md` if it
  has one.

## Where this comes from

The proofs grew out of the Kaggle competition [Squares in Squares](https://www.kaggle.com/competitions/squares-in-squares),
which asks for the best packings for every n from 1 to 1000. My team, **Cats and boxes**, holds a strong **#1 on the public
[leaderboard](https://www.kaggle.com/competitions/squares-in-squares/leaderboard)** (public score 22.0247894 on 16 December
2026, 0.0034 ahead of second place). A proof of optimality settles a cell for good: for n = k² − 6 with k ≥ 11 no packing can
beat the k × k grid with six squares left out.

## Citing and licence

See [`CITATION.cff`](CITATION.cff). Licensed under Apache-2.0 ([`LICENSE`](LICENSE)). The proofs build on
[Mathlib](https://github.com/leanprover-community/mathlib4) and on two vendored Apache-2.0 libraries, credited in the
folders that use them: `square-packing` by H. Karakuş, and
[`square-packing-archive`](https://github.com/chelokot/square-packing-archive) by the contributors of the Square Packing Archive
([who did what](https://github.com/chelokot/square-packing-archive/blob/e1e9ef5de4cf419f62cd7971f7a8faaffaa7771e/ATTRIBUTION.md)).
`k2minus6-k9/` also uses J. de Winter's MIT-licensed certificate data,
and the searches of `s38/` and `s43/` follow his MIT-licensed programs `exclude.cpp` and `check.cc`; their folders hold the
licence texts and notices.
