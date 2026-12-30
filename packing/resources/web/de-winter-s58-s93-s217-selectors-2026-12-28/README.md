# De Winter’s Directional-Selector Proofs of s(58) = 8, s(93) = 10 and s(217) = 15, Pinned 2026-12-28

This packet retains two folders of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at the
commit both issues name: `s58_proof/`, Joost de Winter’s computer-assisted proof that
$s(58) = 8$, and `s93_s217_proof/`, the tables that prove $s(93) = 10$ and $s(217) = 15$
with the program and argument of `s58_proof/`.

Its Frontier key is **[de Winter s58 s93 s217 selectors 2026-12-28]**. The author asked
for registration in [jlevy/squares#1485](https://github.com/jlevy/squares/issues/1485)
($s(58) = 8$, bead `think-v6py`) and
[jlevy/squares#1486](https://github.com/jlevy/squares/issues/1486) ($s(93) = 10$ and
$s(217) = 15$, bead `think-pae0`). The claims below are stated as the source states
them. Nothing here has reviewed the argument, built `verify.cpp` or run any program of
the source; the review, the replay and an independent checker are priced on
`think-x5cg`. What was read and checked after triage is under
[Checks Made Here After Triage](#checks-made-here-after-triage).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`c1e86ec56c124257a32ed5da6a04dd1cafee2b07`](https://github.com/JoostdeWinter/square-packing/tree/c1e86ec56c124257a32ed5da6a04dd1cafee2b07), tree `936eda4290cfa916fa71a55452b0560c88e43efc`, “Update the readme files of the proofs for 58, 93 and 217” |
| Committed | 2026-12-28T08:30:34Z, by Joost de Winter, the last of four commits that build the folders: `ce10ef4` (06:41:26Z) adds both, `3b869ec` (08:15:10Z) corrects Step 5 and clarifies Steps 4, 6 and 7 of `PROOF.md`, `fa7d921` (08:26:09Z) changes one sentence of the README and a comment of `search/find_tree.cpp`. None carries a co-author trailer |
| Head when retrieved | `591f56ddbdb416f62257b5b25cbd105a5f668aa9` (2026-12-28T21:41:24Z), two commits later, which adds `s41_proof/` and `s952_proof/` and changes nothing in the two folders |
| Retrieved | 2026-12-29T02:05Z: a bare clone, `git ls-remote` at the same minute, and a sparse checkout of the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, `s58_proof/LICENSE` and `s93_s217_proof/LICENSE`, the same blob as the root `LICENSE` |
| Pinned subtree | 27 files, 9,255,778 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 23 files, 1,015,885 bytes as published, byte-identical under [`square-packing/`](square-packing/), two of them stored as deterministic gzip ([Compressed Files](#compressed-files)) |
| Requests | [#1485](https://github.com/jlevy/squares/issues/1485) and [#1486](https://github.com/jlevy/squares/issues/1486), opened by the author at 08:31:28Z and 08:31:45Z on 2026-12-28 |

The digests the issues state match the files: `verify.cpp` `e35ae52f…`, `data58.txt`
`2d57a0ef…`, `tree58.bin` `0b8e38aa…`, `data93.txt` `6bd7eb2a…`, `tree93.bin`
`53db8650…`, `data217.txt` `3dd9860d…` and `tree217.bin` `3de334e2…`. Every line of each
folder’s `SHA256SUMS` passes.

## Credit and AI Assistance, as the Source States Them

Both READMEs and both issues credit Joost de Winter and say that “Claude Opus 5.6
(Anthropic) did the work: the free selectors, the search, the check and the text”.
They name the sources of the method: directional selectors in de Winter’s
`lower_bounds_dec16/` (#1290) and `lower_bounds_dec18/`, put on whole lines by Hakan
Karakuş (#1333), and given two shifts on a line by Poojan Vachharajani (#1444). Both say
that there is no Lean proof and that no person has reviewed the argument yet.

## What the Source Claims

**$s(58) = 8$.** The 8 × 8 grid with six squares left out gives the upper bound.
`PROOF.md` gives the lower bound in seven steps.
A packing below side 8 is enlarged until its 58 unit squares are disjoint tiles in the
open square $(0, 8)^2$, none parallel to the board.
A selector is a positively homogeneous rule $q$ that names a number for every direction;
a tile claims it when $q(v)$ lies in the tile’s shadow for every $v$, so two disjoint
tiles never claim the same selector (Lemma 1). The table `data58.txt` has 843 rows, each
a height, a piece of a line, a shift given by its values at 14 vectors and a weight, and
the board’s 8 symmetries extend it, to a total weight of 57.876430 rounded up.
Every tile claims at least $\theta = 0.998015276$, so 58 tiles would claim at least
57.884886. `verify.cpp` (360 lines, 64- and 128-bit integers) decides the last statement
over 8,453 starting boxes of positions and slopes, divided by `tree58.bin` into
1,959,237 boxes, bounding each from its 8 corners by concavity in each variable (Lemma
3\) with curvature corrections and integer rounding allowances; none fails, in 18
seconds on one core and 222 seconds with overflow traps.

**$s(93) = 10$ and $s(217) = 15$**, the cases $k = 10$ of $s(k^2 - 7) = k$ and $k = 15$
of $s(k^2 - 8) = k$, by the same program with one table each:

| n | k | Rows | Total weight | Least claim | n × least claim | Boxes | One core |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 93 | 10 | 5,227 | 92.896720 | 0.998902 | 92.897886 | 6,825,024 | 293 s |
| 217 | 15 | 7,462 | 216.507803 | 0.997851638 | 216.533805 | 7,524,164 | 202 s |

The folders also state, combining these values with other reports, that $s(k^2 - 6) = k$
for every $k \ge 6$, $s(k^2 - 7) = k$ for every $k \ge 10$ and $s(k^2 - 8) = k$ for
every $k \ge 15$. The tests in `s58_proof/tests/` compute claims by separate code: the
best known packings of 50 to 55, 84 to 90, and 205, 210 and 211 squares, random pairs of
touching tiles, random tiles, and damaged tables.

## What Is Retained

Of the 27 files in the manifest, 23 are retained byte-identical at their upstream paths:
both READMEs, licences, `SHA256SUMS` and `.gitattributes` files, `PROOF.md`, the two
figures, the three tables, `verify.cpp`, the search programs and the tests.
Four are **pinned by digest only**:

- `s58_proof/tree58.bin` (977,506 bytes), `s93_s217_proof/tree93.bin` (3,401,781) and
  `s93_s217_proof/tree217.bin` (3,757,029), the subdivision trees, under OR-18. Only the
  source’s `verify.cpp` reads them, and it needs no trust in them, since a wrong tree
  fails the check. A replay fetches them at the pin and holds them to these digests.
- `s58_proof/PROOF.pdf` (103,577 bytes), “twice the same text” as `PROOF.md`.

## Compressed Files

The two tables of more than 1,000 lines are stored as deterministic gzip by the
archive’s rule (`devtools.retained_data`). The table gives the Git blob and SHA-256 of
the decompressed bytes, which are the upstream file.
Readers take the plain path and decompress through
`devtools.retained_data.read_retained_bytes`.

| Stored file | Origin | Git blob | SHA-256 |
| --- | --- | --- | --- |
| `square-packing/s93_s217_proof/data217.txt.gz` | upstream | `619344164aa816e8a5c47d8a173d9c0e97dec593` | `3dd9860dbfccbae8e12ee096ccbfb04336686e7b9a62485ad63c486b2ce006fb` |
| `square-packing/s93_s217_proof/data93.txt.gz` | upstream | `fd816b26542dd10f17e4c444c4e31cf4b740ea1f` | `6bd7eb2a7bab6fd1e266e6d8d526157983be3d99fdc336fe12a884070bf73b0a` |

## Checks Made Here After Triage

The author’s comments of 29 December 2026 on #1485
([issuecomment-8191061227](https://github.com/jlevy/squares/issues/1485#issuecomment-8191061227))
and #1486
([issuecomment-8191419596](https://github.com/jlevy/squares/issues/1486#issuecomment-8191419596))
answer the questions of the final replies; the intake of both (`think-cokq`) checked
what the retained files and the source’s history can decide.

- **Commit `3b869ec`, Step 5 (#1485).** The comment says the error in the old Step 5
  was found by reading, that the program already subtracted $c\delta^2/8$, and that
  `verify.cpp`, the table and the list of boxes did not change. By
  `git diff --stat 3b869ec^ 3b869ec` on a clone without blobs of the source at
  `8323c89`, the commit changes `s58_proof/PROOF.md` (10 lines), `PROOF.pdf`,
  `README.md` and `SHA256SUMS` and `s93_s217_proof/README.md` and `SHA256SUMS`, and
  nothing else. `verify.cpp`, `data58.txt` and `tree58.bin` have one Git blob each before
  the commit, after it, at this pin and at `8323c89` (`4784a079…`, `fa39a316…`,
  `d1def6e2…`); the first two are the blobs of the copies retained here, and the third has
  the SHA-256 the manifest records, `0b8e38aa…`. Read, not run: the three corrections
  `verify.cpp` makes (`listLoss`, line 118; `flatLoss`, line 143; `bow`, lines 119
  and 121) are $c\delta^2/8$ with the bounds $c$ that `PROOF.md` lists for the 14
  vectors, the directions $(\pm 1, t)$ and the directions $(\pm t, 1)$, with rounding
  units added.
- **`data93.txt` (#1486).** [`checks/rows93.py`](checks/rows93.py)
  ([output](checks/rows93.txt)) reads the table as `verify.cpp`’s reader describes it:
  5,227 rows, of which 177 have all 14 shift values 0 and 5,050 do not, with total weight
  $15585483337/167772160 = 92.896719795\ldots$ over the board’s 8 symmetries, the stated
  92.896720 rounded up. Row 2064, counted from 1, has height 2.05 and the piece
  $[1.95, 2]$, whose middle is $X = 1.975$, and a shift, as the comment says. The
  comment’s totals by asa.jp’s `packing_k10.txt` (largest 0.9953 over the 177 rows; 3,743
  of the 5,050 above 1, the largest 1.160 at row 2064), computed in floating point by a
  program the comment does not attach, are reported and not checked: no copy of
  `packing_k10.txt` is retained in this repository.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-s58-s93-s217-selectors-2026-12-28 --check`
re-derives the record and the manifest from the retained files.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
