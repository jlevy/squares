# Joost de Winter’s Candidate Proof That s(41) = 6.92669309446880…, Pinned 2026-12-28

This packet retains part of the folder `s41_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing): a
candidate computer-assisted proof that the least side of a square holding 41 unit
squares, rotated freely, is $L^* = 6.92669309446880223158\ldots$, the side of the known
packing, where $7 - L^*$ is a root of an irreducible polynomial of degree 42.

Its Frontier key is **[de Winter s41 exact 2026-12-28]**. Issue
[jlevy/squares#1489](https://github.com/jlevy/squares/issues/1489) reports the folder,
and the import bead `think-pwx9` owns it.
The claims below are stated as the source states them.
Nothing here has run any program of the source, and no review has read the argument; the
review is `think-sqlc` and the replay `think-rojb`.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`8acb498597456e5b0737f10d877e762ef8a56e73`](https://github.com/JoostdeWinter/square-packing/tree/8acb498597456e5b0737f10d877e762ef8a56e73/s41_proof), “Add a candidate proof of the exact side for 41 unit squares”, the commit the issue names; root tree `e12c209c5e42177f5772e2ea28c986323b8b39e9`, folder tree `c25d5ac80eeb1d3b1ff52aabe2ecdfc587d3837e` |
| Committed | 2026-12-28T20:30:00Z, by Joost de Winter, with no `Co-Authored-By` trailer |
| The folder’s history | The pin is the folder’s only commit. The head of `main` by `git ls-remote` at 02:06:24Z on 29 December 2026 was `591f56ddbdb4` (21:41:24Z, the proof for 952 of [#1490](https://github.com/jlevy/squares/issues/1490)), one commit past the pin, which changes nothing under `s41_proof/` |
| Retrieved | 2026-12-29T02:08Z: a clone without blobs and a sparse checkout of `s41_proof/` at the pin |
| Licence | MIT, “Copyright (c) 2026 Joost de Winter”, by `s41_proof/LICENSE`. The folder names no other licence; `gpt/` is stated to be part of the archive `S41-Replay-Optimized`, unchanged. The author submitted the folder in #1489 |
| Pinned subtree | 882 files, 52,518,753 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256). All 880 lines of the folder’s own `SHA256SUMS` hold against the checkout; it lists every file but itself and `gpt/S41-Exact-Hard/nine/SHA256SUMS` |
| Retained here | 33 files, 333,275 bytes, byte-identical under [`source/`](source/) |
| Pinned only | 849 files, 52,185,478 bytes, listed with their reasons in [`acquisition/sources.json`](acquisition/sources.json) |
| Request | [jlevy/squares#1489](https://github.com/jlevy/squares/issues/1489) (Joost de Winter, 2026-12-28T20:36:51Z). Import bead `think-pwx9`, under the epic `think-sy2r` of the intake pass of 29 December 2026 |

## Credit and AI Assistance, as the Source States Them

The folder’s `README.md` and the issue credit the packing to Thomas Schadt, who found it
in December 2025, and David Ellsworth, who found it again, refined and optimized it from
December 2025 to January 2026, citing the Kingbird catalogue and the record’s exact
upper bounds T-101 and T-155. The approach with marks, empty marks and excluded cases is
credited to FFMeat’s proofs for 29 and 40 squares,
[#1463](https://github.com/jlevy/squares/issues/1463) and
[#1462](https://github.com/jlevy/squares/issues/1462), which “came first and were
studied before this work”.

The proof is stated to be “all of it by AI models, directed by Joost de Winter”:

- Claude Opus 5.6 (Anthropic): the 45 marks, the first program for the cases, the
  original trees of the ordinary cases and two of the nine trees for single exceptional
  cases; for this package the new checker of the ordinary cases, the shorter trees, the
  tests and `run.py`.
- Gemini Neon (Google): the three equations for the exact side, a first local proof near
  the packing (replaced later), and the trees for seven of the nine single exceptional
  cases, with the program their checker descends from.
- GPT-6.3 Astra (OpenAI): found and corrected an error in the first program, closed the
  exceptional cases still open, wrote the exact proof for the final regions and the
  exact check of the packing, and completed the proof.

The folder names neither Yubin Kim’s 45-mark bounds of
[#1373](https://github.com/jlevy/squares/issues/1373) nor Ender Bailey’s of
[#1466](https://github.com/jlevy/squares/issues/1466), which use the same structure of
45 marks with four left empty in 37,526 classes.

## What the Source Claims

1. **The value.** $s(41) = L^*$, with $7 - L^*$ the root in $(0.073306, 0.073307)$ of
   the primitive integer polynomial of degree 42 in
   [`gpt/S41-Exact-Hard/coefficients.txt`](source/s41_proof/gpt/S41-Exact-Hard/coefficients.txt),
   irreducible by a Frobenius test modulo 7.
2. **The upper half.** An exact algebraic packing over $\mathbb{Q}(z)$ with 24 wall
   contacts and 84 contacts between squares, each gap exactly zero, its coordinates
   rational polynomials in the root $z$, checked by `gpt/algebra/check.py` with the
   standard library and no numerical solver. `UPPER.md` says an earlier upper check,
   which rebuilt seven coordinates from binary64 values, missed an overlap of about
   $1.51 \cdot 10^{-15}$ between squares 2 and 35, and that this construction repairs
   it. `packing.py` checks an 80-decimal copy in `tests/packing.txt`.
3. **The cover and the cases.** 45 fixed marks such that every unit square on the board
   of side 6.9267 has one within 0.494301 of its centre in its own $L^\infty$ distance
   (`cover.py`, in floating point with a margin of $10^{-10}$ and halving of angle
   intervals). Each square owns its nearest mark, so 41 squares leave exactly four marks
   empty: 148,995 sets in 37,526 classes under the two mirror symmetries.
4. **The ordinary cases.** 37,489 classes are impossible on side 6.9267, larger than
   $L^*$, by 14,177 trees and `checker/check.cpp`: convex polygons of at most eight
   corners per mark and angle bin, in single precision, with every half plane enlarged
   by 0.000133 for rounding (`ARGUMENT.md`). `cases.py` checks that the trees treat them
   and leave exactly the 37 classes of `exceptional.txt`.
5. **The exceptional cases.** Nine classes are excluded on side 6.92669309446881 by
   seven text trees and two binary trees.
   The other 28 are taken on the marks and on the marks turned by 90°: 99 orientations
   and 1,268 pairs up to symmetry, reduced by joint geometry, ten binary trees, 777
   rational combinations and a common enclosure at side 6.9266935 to four branches that
   rational and integer arithmetic exclude for every side below $L^*$ (`PROOF.md`,
   `PAIRED.md`, `AUDIT.md`).
6. **What was checked.** The packing by two programs; the marks and the case list by
   separate programs; the ordinary cases by separate programs by GPT and Claude, “This
   package contains Claude’s”; the exceptional part by GPT’s programs only.
   No Lean proof, and no person has reviewed the argument.
   A complete run took 273 s on a laptop with 16 processes; on two processes of a cloud
   Xeon the two parts took 110 s and 1,610 s.

`gpt/S41-Exact-Hard/README.md`, dated 27 December 2026, says the earlier ordinary
checker “can discard valid local configurations” and that the ordinary stage remained
open; `PROOF.md` gives a legal two-square placement its edge screen discarded.
The top `README.md` says the ordinary cases have been checked since with the new checker
in `checker/`.

## What Is Retained

The scope is the whole folder.
Retained under [`source/`](source/): the folder’s `README.md`, `ARGUMENT.md`, `LICENSE`,
`SHA256SUMS` and `.gitattributes`; the scripts `run.py`, `cover.py`, `cases.py`,
`packing.py` and `exceptional.py`; `exceptional.txt`; the ordinary checker
(`checker/check.cpp`, `engine.h`, `simd.h`), its tests and the packing in `tests/`, and
`search/search.cpp`; the prose of the GPT archive (`README.md`, `PROOF.md`, `PAIRED.md`,
`AUDIT.md`, `ANGLES.md`, `UPPER.md`), its polynomial (`coefficients.txt`) and its marks
(`m41.txt`); and `gpt/algebra/` but its coordinates.

**Pinned by digest only**, by
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob):
the folder is 52.5 MB, and its files under 200 KB alone come to 26.9 MB. A hosted data
release is owed before any replay here, and `think-rojb` holds it.

| Files | Count | Bytes |
| --- | ---: | ---: |
| `trees.txt`: the 45 marks and the 14,177 ordinary trees | 1 | 3,656,746 |
| `windows/`: eight programs compiled for Windows, `build.sh` and `binary.cpp` | 10 | 5,562,825 |
| `gpt/S41-Exact-Hard/*/**`: the archive’s subdirectories (polygon files, trees, certificates, logs and the programs of each stage) | 801 | 38,113,538 |
| `gpt/S41-Exact-Hard/` top level: programs, data, `plan` and `MANIFEST.sha256` | 36 | 4,261,267 |
| `gpt/algebra/coordinates.json` | 1 | 591,102 |

The marks in `trees.txt` are also `gpt/S41-Exact-Hard/m41.txt`, which is retained.

## Checked Here at Triage

Two programs written for the triage, kept in [`checks/`](checks/) with their output.
Each reads the source’s files as data; neither runs or imports any program of the
source. They decide two premises of the claim and nothing about the bound.

- [`checks/poly41.py`](checks/poly41.py) ([output](checks/poly41.txt)): the case
  record’s minimal polynomial at 41 (`packing/frontier/n-041.md` on `main` at
  `ac303ae4af`, from the Kingbird catalogue), under $s = 7 - z$, equals
  `coefficients.txt` coefficient for coefficient; that polynomial has one root in
  $(0.073306, 0.073307)$, giving
  $L^* = 6.926693094468802231581078913560208948681\ldots$; the exact rational side of
  T-155, the verified upper bound, lies $1.748 \cdot 10^{-36}$ above it; and the
  polynomial is irreducible modulo 7 of degree 42, so of degree 42 over $\mathbb{Q}$.
  SymPy 1.14.0, under 1 s.
- [`checks/classes41.py`](checks/classes41.py) ([output](checks/classes41.txt)): the 45
  marks of `trees.txt` have exactly four symmetries of the board, and give 37,526
  classes of four empty marks, by enumeration and by Burnside’s lemma; `exceptional.txt`
  lists 37 distinct sets.
  Under 1 s.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-1489-s41-exact-2026-12-28/checks/poly41.py CASE COEFFICIENTS`
and `… checks/classes41.py TREES EXCEPTIONAL`. `trees.txt` is pinned only; its digest in
the receipt is the manifest’s.

## Later Revision

Commit `79b8aca` (16:00:27Z on 29 December 2026) adds `s41_proof/second_check/`, a second
check of 21 of the 37 exceptional cases with the ordinary-case checker on a board of side
6.9266931, and changes `README.md`, `ARGUMENT.md` and `SHA256SUMS` to say so; the other
16 cases and the exact side still rest on `gpt/` alone. The packet
[`de-winter-1489-s41-second-check-2026-12-29`](../de-winter-1489-s41-second-check-2026-12-29/README.md)
retains those files at that commit. Every other file of the folder is unchanged, so this
packet’s copies and pins stand.

## Still to Do

- `think-sqlc`: the stage 4 review of the argument, the ordinary checker and its
  rounding allowance, and the exceptional reduction, with the second check of 21
  exceptional cases that the later packet retains.
- `think-rojb`: the hosted data release of the pinned files, then the replay with the
  producer’s code (about 1 CPU-hour by the source’s figures), the cover checked exactly
  at radius 0.494301, an independent count of the classes the trees treat, and an exact
  check of the algebraic packing.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
