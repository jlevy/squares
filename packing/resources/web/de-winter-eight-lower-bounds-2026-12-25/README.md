# Joost de Winter’s Lower Bounds at Eight Counts From 52 to 90, Pinned 2026-12-25

This packet retains the folder `lower_bounds_dec22_lines/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing): eight
computer-assisted lower bounds by Joost de Winter, each of the form $s(n) \ge L$, by
weights on line segments.

Its Frontier key is **[de Winter eight lower bounds 2026-12-25]**. Issue
[jlevy/squares#1454](https://github.com/jlevy/squares/issues/1454) reports the folder,
and the import bead `think-md5c` owns it.
The claims below are stated as the source states them; nothing here has run the
programs, and no review has read the argument.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`5ccd72bb7602c8c6f165a20cb2f28867c75a58fb`](https://github.com/JoostdeWinter/square-packing/tree/5ccd72bb7602c8c6f165a20cb2f28867c75a58fb/lower_bounds_dec22_lines), tree `2f4390939e6620c98d168749a0e7bcb1954fc5b6`, “Add exact packings of 704, 759 and 966 squares”, the head of `main` when retrieved |
| Committed | 2026-12-25T22:16:04Z, by Joost de Winter |
| The folder’s history | Its only commit is `7eb5478c23d8986731f4c5a09404d7e188d54be3` (2026-12-25T21:37:10Z, “Add lower bounds for eight counts between 52 and 90”, 25 files). The head changes nothing in it: the folder’s Git tree is `a2c9f357ae2827a4e5b22d8aa26a9353321e3732` at `7eb5478` and at the pin. The head’s own commit adds `n704_n759_n966/`, which [#1455](https://github.com/jlevy/squares/issues/1455) reports, and a paragraph and three thumbnails to the root README. The folder’s README is dated 22 December 2026 |
| Retrieved | 2026-12-25T22:35Z: a clone without blobs and a sparse checkout of the root `LICENSE` and `README.md` and the folder; `git ls-remote` at 22:22:22Z and at 22:35:01Z gave the pin as `HEAD` and `main` |
| Licence | MIT, “Copyright (c) 2026 Joost de Winter”, by the root `LICENSE` and the folder’s own `LICENSE`, the same bytes. The root README: files are under the MIT licence “except where a folder names another licence”. The folder names none for its own files; `credits/` holds the licence texts “of the earlier packages on which the second program builds” (below) |
| Pinned subtree | 27 files, 545,764 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 26 files, 544,692 bytes, byte-identical under [`source/`](source/) |
| Request | [jlevy/squares#1454](https://github.com/jlevy/squares/issues/1454) (Joost de Winter, 2026-12-25T21:38:44Z), with the folder at `tree/main`. Import bead `think-md5c`, under the epic `think-sy2r` of the intake pass of 25 December 2026 |

## Credit and AI Assistance, as the Source States Them

The folder’s `README.md`: “**Author:** Joost de Winter, independent researcher.
**Credit:** Claude Opus 5.6 (Anthropic) did the work under the direction of Joost de
Winter.” Its Sources section says that the method, the estimates and the second program
come from the package of 18 December 2026,
[`lower_bounds_dec18`](https://github.com/JoostdeWinter/square-packing/tree/294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5/lower_bounds_dec18)
([issue 1325](https://github.com/jlevy/squares/issues/1325)), where “GPT-6.3 Astra
(OpenAI) did that work”; that the main program was written for this package; and that
the use of weighted sets for these bounds builds on Hiroaki Hosono, Hakan Karakuş and
the contributors named on the Squares Project.
`PROOF.md` says the chord and wall estimates come from the packages of 16 and 18
December 2026, made with GPT-6.3 Astra, and points to `CHARGES.md` in
`lower_bounds_dec18`.
The issue states the credit the same way.
Neither commit from `7eb5478` to the pin carries a `Co-Authored-By` trailer.

`credits/` holds seven licence texts: Joost de Winter’s MIT licence twice
(`Joost-de-Winter-MIT.txt`, `licenses/LICENSE-de-Winter.txt`), the Apache License 2.0
(`LICENSE`) and CC BY 4.0 (`LICENSE-CC-BY-4.0`), wand125’s MIT licence
(`licenses/HOSONO_LICENSE.txt`), this project’s own licence
(`licenses/SQUARES_PROJECT_LICENSE.txt`, byte-identical to the repository’s `LICENSE`)
and David Park’s MIT licence (`notices/Park-LICENSE.txt`).
Each but Park’s is byte-identical to a copy another packet already retains.

## What the Source Claims

Each bound rests on a witness, `witnesses/<n>.txt`: a nonnegative weight on horizontal
segments at heights $Y_1 < \dots < Y_h$ between knots $K_0 < \dots < K_k$, and the same
table on the vertical lines, so that the weight has the eight symmetries of the board.
Every closed unit square inside the board of side $L$, at every position and angle, is
claimed to contain weight at least $T$, while the total weight $C$ is less than $nT$.
`PROOF.md`’s proposition then gives $s(n) \ge L$: a packing in a smaller board, dilated
to side $L$, would have pairwise disjoint closed squares each holding weight at least
$T$. The conclusion is $s(n) \ge L$, not a strict bound, because two squares that touch
along an edge could share the weight on a segment there.
Every number in a witness is an integer in units of $1/G$, $G = 10^9$; its first line
gives $n$, $G$, the side $N$, $T$, $h$ and $k$, so each bound is $N/G$ exactly.

| n | Bound $L = N/G$ | Earlier bound on main (T-440) | Gain | $T$ (units of $1/G$) | Heights $h$ | Segments $k$ | Witness bytes |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 52 | 7.59788518 | 7.58754859 | 0.01033659 | 999799040 | 104 | 151 | 26,742 |
| 53 | 7.67599426 | 7.6519366 | 0.02405766 | 999782794 | 302 | 153 | 41,898 |
| 54 | 7.73856132 | 7.71552654 | 0.02303478 | 999414325 | 296 | 155 | 42,274 |
| 56 | 7.8612148 | 7.84593232 | 0.01528248 | 999718191 | 298 | 157 | 42,760 |
| 73 | 8.89284678 | 8.88943193 | 0.00341485 | 999033028 | 374 | 177 | 65,396 |
| 88 | 9.72604364 | 9.71029967 | 0.01574397 | 999816890 | 412 | 155 | 61,100 |
| 89 | 9.7775365 | 9.75631387 | 0.02122263 | 999817129 | 416 | 157 | 60,566 |
| 90 | 9.82545282 | 9.80944804 | 0.01600478 | 999826579 | 390 | 157 | 58,229 |

The gains are those of `bounds.csv`, and its earlier bounds are T-440’s values on main
(#1325 Claim B, `V3/C3`), which T-440 proves at these counts by area-density
certificates of `lower_bounds_dec18` checked by its `cover.cpp`.
The folder says the value of $s(n)$ remains open at all eight counts.

The checking, by the folder’s `README.md` and `PROOF.md`: `verify.py` checks the file
digests, recomputes the total weight with exact integers, then compiles and runs the main
program, `src/check.cpp`, which covers every centre and slope with boxes and proves a
weight of at least $T$ on each box in 64- and 128-bit integers; floating point only
chooses which side of a box is halved next, which lines are looked at again and when to
stop early on a box that will fail.
With `--cross` it also compiles and runs `src/cross.cpp`, which keeps every weight in 128-bit
integers, treats every segment by itself and computes every box from scratch.
The two programs share the estimates of `PROOF.md`, Section 3, and the places of the
first cuts. `tests/damage.py` is stated to confirm that four damaged certificates are
refused, and `tests/probe.cpp` compares the main program’s box bounds with the true
weight in random squares.
The README says a complete run took 47 s of wall on two cores and 83 s of processor
time, `--cross` about 10 minutes more on two cores, and that both programs passed for
all eight counts.

What the two programs are, by their headers and the source’s own words, against the
programs of `lower_bounds_dec18`:

- `src/check.cpp` (299 lines, 21,193 bytes) “was written for this package”.
- `src/cross.cpp` (122 lines, 9,339 bytes) says that its “Interpolation lemma, box
  recursion and rounding follow charges.cpp” of the 18 December package, with “the
  heights and knots … free lists read from the witness instead of a regular grid”.
- Compared line by line with `lower_bounds_dec18`’s two charge checkers, `charges.cpp`
  (`05bfeb3964cb32e4…`) and `replay.cpp` (`7c71319bac3b57ff…`), the digests #1325’s
  Stage 4 review names, neither new file shares more than its includes, its assertion
  guard and two one-statement lines. Many of `cross.cpp`’s names (`Atom`, `Axis`,
  `Band`, `Box`, `Chord`, `sqroot`) are `charges.cpp`’s. So neither is a copy of a
  program the record has audited or run.

## What Is Retained

The scope is the root `LICENSE` and `README.md` and the whole folder, 27 files.
Twenty-six are retained byte-identical at their upstream paths under
[`source/`](source/): the root `README.md` and all 25 files of the folder, its eight
witnesses, `bounds.csv`, `PROOF.md`, `README.md`, `SHA256SUMS`, `LICENSE`, the driver,
the two programs, the two tests and the seven licence texts under `credits/`.
One file is **pinned by digest only**:

| Upstream path | Bytes | SHA-256 | Why |
| --- | ---: | --- | --- |
| `LICENSE` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` | Byte-identical to the `LICENSE` that [de-winter-upper-bounds-227-229-260-2026-10-17](../de-winter-upper-bounds-227-229-260-2026-10-17/source/LICENSE) retains, and to the retained `lower_bounds_dec22_lines/LICENSE` |

No file is over the per-blob ceiling of
[`added-blobs.yaml`](../../../devtools/added-blobs.yaml), and no file is compressed:
the largest witness has 211 lines.

[`acquisition/sources.json`](acquisition/sources.json) records the pin and every file,
and from `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-eight-lower-bounds-2026-12-25 --checkout CHECKOUT`
rebuilds the packet from a checkout at the pin; `--check` re-derives it without one.

## Checked Here at Retention

Checks of custody, in seconds, on the checkout at the pin; they are not a review and
move no rung:

- `sha256sum -c SHA256SUMS` in the folder: all 24 lines hold. The manifest lists every
  file of the folder but itself.
- The first line of each witness names the count, $G = 10^9$ and the side the README
  gives, as the table above shows.

## The Replay, Priced

By the source’s figures, a complete replay of all eight bounds with both programs is
about 0.36 CPU-hours: 83 s of processor time for `verify.py`, and about 10 minutes more
on two cores for `--cross`. From a copy of
[`source/lower_bounds_dec22_lines/`](source/lower_bounds_dec22_lines/) outside the
repository, with Python 3.10 or later and a C++17 compiler with 128-bit integers:

```sh
python3 -B verify.py --cross
python3 -B tests/damage.py
```

The run must end with `COMPLETE`. Stage 4 of the runbook runs these from the retained
copy, read before they are run (`think-0u6g`).
A clean-room recomputation of each witness’s $C < nT$ from `PROOF.md`, Section 2, has no
tool here yet, and no first-party checker here decides the coverage of a line measure at
every angle.

## Limitations

- **Nothing run here.** The total weights, the box covers and the damage tests are the
  source’s.
- **No review has read it.** The argument of `PROOF.md`, the estimates it takes from
  `CHARGES.md` of `lower_bounds_dec18` for heights and knots at general places, and the
  integer arithmetic of both programs are unreviewed here.
  #1325’s Stage 4 review read `charges.cpp` and `replay.cpp` in full and ran them on the
  four exact values of T-439; neither is a program this folder runs.
- **The second program is not independent of the first by the source’s own account.**
  The two share `PROOF.md`’s estimates and the places of the first cuts.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
