# De Winter’s Second Check of 21 of the 37 Exceptional Cases for s(41), Pinned 2026-12-29

This packet retains what commit `79b8aca` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) adds to
and changes in `s41_proof/`, the candidate proof that $s(41) = L^* =
6.92669309446880223158\ldots$ registered as reported as T-580: the folder
`second_check/`, which checks 21 of the proof’s 37 exceptional cases a second time with
the checker written for its ordinary cases, and the folder’s `README.md`, `ARGUMENT.md`
and `SHA256SUMS` as the commit changes them.

Its Frontier key is **[de Winter s41 second check 2026-12-29]**. The packet
[`de-winter-1489-s41-exact-2026-12-28`](../de-winter-1489-s41-exact-2026-12-28/README.md)
retains the folder at `8acb498`, the commit
[jlevy/squares#1489](https://github.com/jlevy/squares/issues/1489) names; no issue or
comment names this commit, which the intake watch found. The bead `think-cokq` owns its
intake.
The claims below are stated as the source states them.
Nothing here has built the checker or run any program of the source, `check.py`
included; the review of the argument is `think-sqlc` and the replay `think-rojb`.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`79b8acae1f6a56cbd63aa6b99436d0c81b6725c9`](https://github.com/JoostdeWinter/square-packing/tree/79b8acae1f6a56cbd63aa6b99436d0c81b6725c9/s41_proof/second_check), tree `c6196d026c7a1af5fb0e70f683373c7a08d8b50f`, folder tree `bd52ac6874b038409e3f0f55accd03b501547c05`, “Add a second check of 21 of the 37 exceptional cases for 41 squares”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-29T16:00:27Z (authored at the same second), by Joost de Winter, the second and last commit that touches `s41_proof/` after `8acb498`; it adds `second_check/README.md`, `check.py` and `trees.txt` and changes `ARGUMENT.md`, `README.md` and `SHA256SUMS` (88 lines added, 5 removed) |
| Head when retrieved | `8323c89818e0e86e75db62065306ac96e7745492` (17:01:11Z) by `git ls-remote` at 2026-12-29T17:16:20Z, one commit later, which adds `pdf_sources/` and changes nothing under `s41_proof/` |
| Pin | This packet’s: the commit that adds the files |
| Retrieved | 2026-12-29T17:16Z: a clone without blobs and a sparse checkout of `s41_proof/second_check/` at the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, by `s41_proof/LICENSE`, unchanged since `8acb498`. The author submitted the folder in #1489 |
| Pinned subtree | 7 files, 136,275 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 6 files, 135,203 bytes, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1489](https://github.com/jlevy/squares/issues/1489), closed on 29 December 2026 after the project’s final reply, whose question for information asked whether any other program had checked some of the 37 exceptional cases |

The folder’s `SHA256SUMS` now has 883 lines, the 880 of `8acb498` with the lines of
`ARGUMENT.md` and `README.md` changed and three added for `second_check/`. The lines for
the six files of this packet’s scope that it lists hold against the checkout.

## Credit and AI Assistance, as the Source States Them

`second_check/README.md` ends: “Claude Opus 5.6 made this check on 29 December 2026,
directed by Joost de Winter.” The commit carries a Co-Authored-By trailer naming Claude
Opus 5.6. The folder’s README credits the rest of the proof as the earlier packet
records.

## What the Source Claims

- **What it does.** `second_check/check.py` copies `../checker/`, the program written for
  the 37,489 ordinary cases separately from the programs in `../gpt/`, replaces
  `constexpr D HALF=3.46335;` in `engine.h` by half of 6.9266931, builds `check.cpp` with
  `-DKBINS=320`, so with the angles divided into 320 steps, and runs it on the 45 marks
  and the trees of `second_check/trees.txt`. It requires each tree’s set of empty marks
  to be `exceptional.txt`’s at the tree’s index and a `PASS` for exactly those cases, and
  prints `PASSED` last. The board’s side, 6.9266931, is larger than
  $L^* = 6.92669309446880\ldots$, so “a case that is impossible on this board is also
  impossible on every side up to L*”. The README gives under a minute for the run, with
  Python 3.10 or newer and g++ or clang++; `run.py` does not use the folder.
- **Which cases.** `trees.txt` lists 21 cases with the way each is divided: “all nine
  cases that `../gpt/S41-Exact-Hard/nine/` treats with one set of marks, and 12 of the 28
  cases that need the marks turned by 90° there.”
- **What is left.** “For the other 16 cases this program found no proof on this board.
  The known packing belongs to some of them, so those cannot be excluded on a board
  larger than L*. These 16 cases, and the exact side itself, still rest on the programs
  in `../gpt/` alone.”
- **The folder’s own account**, in its README’s table of checks: “21 of the 37
  exceptional cases \| separate programs by GPT and Claude (`second_check/`)” and “the
  other 16 exceptional cases and the exact side \| the programs in GPT’s archive only”,
  then “For 16 exceptional cases and the exact side there is no second, separately
  written program yet. There is no Lean proof, and no person has reviewed the argument
  yet.” Section 8 of `ARGUMENT.md` says the same.

## What Is Retained

Six of the seven files in the manifest are retained byte-identical at their upstream
paths: `second_check/README.md`, `check.py` and `trees.txt`, and `ARGUMENT.md`,
`README.md` and `SHA256SUMS` as the commit leaves them. `s41_proof/LICENSE` is **pinned
by digest only**, byte-identical to the copy the packet
[`de-winter-1489-s41-exact-2026-12-28`](../de-winter-1489-s41-exact-2026-12-28/)
retains; its basis, the MIT licence stated above, is this packet’s too. Every other file
of `s41_proof/` is unchanged since `8acb498`, where that packet retains or pins it.

## Checks Made Here

One program written for the intake, kept in [`checks/`](checks/) with its output. It
reads the files as data, and it neither runs nor imports any program of the source. It
decides which cases the second check names and nothing about whether its checker
excludes them.

- [`checks/second41.py`](checks/second41.py) ([output](checks/second41.txt)): `trees.txt`
  has 21 lines with 21 distinct indices, and each line’s set of four empty marks is
  `exceptional.txt`’s set at that index, counted from 0. Compared as classes under the
  four mirror images of the 45 marks (`gpt/S41-Exact-Hard/m41.txt`), the classes
  `exceptional.py` uses, the 21 are 21 distinct classes among the 37. The nine single
  cases, the seven `HARD` sets of `gpt/S41-Exact-Hard/nine/seven/data.txt` and the two
  sets `4005080` and `40010440` of the binary trees that `nine/README.md` names, are nine
  classes, and all nine are among the 21, as `second_check/README.md` says. The other 12
  are therefore among the other 28 of the 37. The 16 cases the second check does not name
  are listed. Its two controls, a tree line given the next case’s index and a single case
  the trees do not name, are refused.

Run from `packing/` with the command in the output’s first line; it takes under a second.
`nine/seven/data.txt` is pinned only, in the earlier packet; the run read a copy fetched
at this pin, with the SHA-256 that packet’s manifest records, `83c6f25f…`.

That the checker excludes the 21 cases on that board, and in under a minute, is the
source’s statement and is not checked here.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-1489-s41-second-check-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

- `think-sqlc`: the review now has a second program for 21 of the 37 exceptional cases to
  weigh, the ordinary checker on a board $5.5 \cdot 10^{-9}$ wider than $L^*$, beside the
  programs in `gpt/`; the other 16 cases and the exact side still rest on `gpt/` alone.
- `think-rojb`: the replay, to which `check.py` adds a run the source gives as under a
  minute.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
