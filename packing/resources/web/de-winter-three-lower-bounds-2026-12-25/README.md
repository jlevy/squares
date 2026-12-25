# Joost de Winter’s Lower Bounds at 281, 315 and 316, Pinned 2026-12-25

This packet retains the folder `three_lower_bounds_dec25/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), three
computer-assisted strict lower bounds by Joost de Winter:

- $s(281) > 278171/16384 = 16.97821044921875$, on a board of side 17;
- $s(315) > 73467/4096 = 17.936279296875$, on a board of side 18;
- $s(316) > 147411/8192 = 17.9945068359375$, on a board of side 18.

Its Frontier key is **[de Winter three lower bounds 2026-12-25]**. No issue reports the
folder: the sweep of 25 December 2026 found it in a watched repository, and the import
bead `think-jpdt` owns it (no issue).
The claims below are stated as the source states them; nothing here has run the
checkers, and no review has read the argument.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`4d6eee8452be668e85e58aa1da9be3ebe4be094e`](https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/three_lower_bounds_dec25), tree `54ca710c243e0a35fc4648c33396f2469d474ebd`, “Add an exact packing of 295 squares”, the head of `main` when retrieved |
| Committed | 2026-12-25T13:46:23Z, by Joost de Winter |
| The folder’s history | First in `acb23a7cd5a03835d2dc6358d0fe85ecf13ebe00` (2026-12-25T09:30:02Z, “Add lower bounds for 281, 315 and 316 squares”), amended by `8b5aeb34e5144a4678904f5874d01e4b6aed2753` (09:30:23Z, one line of `SHA256SUMS`) and `4a6ea0134d7c72ff1d7f2255d597e2cd94510a4b` (09:38:04Z, “Name the AI model for the bounds of 281 and 315”, one line each of `README.md` and `SHA256SUMS`). The head changes nothing in it: the folder’s Git tree is `8cbc77f1805243c8ec29c4d9714791f1fad84573` at `4a6ea01` and at the pin. The head’s own commit adds `n295_dec25/` (#1449, `think-9g32`) and a paragraph to the root README, and repoints its n295 thumbnail |
| Retrieved | 2026-12-25T17:08Z: a clone without blobs and a sparse checkout of the root `LICENSE` and `README.md` and the folder; `git ls-remote` at 17:08Z gave the pin as `HEAD` and `main` |
| Licence | MIT, “Copyright (c) 2026 Joost de Winter”, by the root `LICENSE`. The folder’s `NOTICE.md` and `n316/NOTICE.md` name the code it changes and its licences: Hakan Karakuş’s eight-deletions code (Apache License 2.0, its text CC BY 4.0), asa.jp’s checker (MIT) and Joost de Winter’s `s476_proof` (MIT), whose licence texts are in `n316/licenses/` and “apply to the programs in both places” |
| Pinned subtree | 44 files, 53,333,315 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 40 files, 5,230,667 bytes, byte-identical under [`source/`](source/) |
| Request | None: no issue reports the folder. Import bead `think-jpdt`, under the epic `think-sy2r` of the intake pass of 25 December 2026 |

## Credit and AI Assistance, as the Source States Them

The folder’s `README.md`: “The method and the checker go back to Poojan Vachharajani,
asa.jp ([issue 1399](https://github.com/jlevy/squares/issues/1399)) and Hakan Karakuş
([issue 1424](https://github.com/jlevy/squares/issues/1424)). The bound for 316 was
produced with GPT-6.3 Astra (OpenAI). The bounds for 281 and 315 were produced with
Gemini Neon (Google), starting from the package for 316. Claude Opus 5.6 (Anthropic)
repeated the complete checks and wrote [second_check](second_check/). All worked under
the direction of Joost de Winter.”

`n316/NOTICE.md` says of the package for 316: “The search, modifications, replay and
note were produced with OpenAI ChatGPT and Codex. No endorsement by the cited authors is
implied.” The root README says that the repository’s searches, proofs and programs “were
produced with AI models, which Joost de Winter prompted and steered”. Each of the four
commits from `acb23a7` to the pin carries a trailer, `Co-Authored-By: Claude Opus 5.6`.

`NOTICE.md` names the sources the programs are changed from, with their pins:

- **Hakan Karakuş**, `Hakkush-07/square-packing` at
  `182e923753df4b49286f67a5726b23400e8812ce`, `verification/external/eight-deletions`
  (issue 1424): the direct source. `src/cover.h`, `src/verify.c`, `src/probe.c` and
  parts of `audit.py` are “modified from the corresponding code at that revision”, the
  numerical starting point for 316 was that folder’s `cover_k19.txt`, and the note’s
  exposition is adapted from its `PROOF.md`.
- **asa.jp**, `asa20261224/squares-k2-minus-8` at
  `c393827610a703c1f017c534c4a9905e49971070` (issue 1399): “Original finite covering
  checker, analytic estimates and integer enclosures.”
- **Joost de Winter**, `s476_proof` at `97b89e9a519832ac046898290b77a35e8565c92a` of
  this repository (issue 1416): “Integrated crossing bound, faster traversal and
  verifier design.”
- **Poojan Vachharajani**, `square-packing-proofs` v1.0.0 (Zenodo
  `10.5281/zenodo.25241146`): the area and line approach.

The programs for 281 and 315 in `verifier/` and `verify_all.py` are, by `NOTICE.md`,
“changed copies of the programs in `n316`”, changed to allow odd boards, other counts
and other spacings; the two tables for 281 and 315 are new, and the table for 316 is
reoptimized from Karakuş’s `cover_k19.txt` (`n316/NOTICE.md`).

## What the Source Claims

Each bound rests on a table of weights, a non-negative measure on the board of side
$K\rho$, where $\rho = 1 - h/32768$, made of densities on a grid of $48K$ by $48K$ fine
cells and on the interior grid lines $x = j\rho$ and $y = j\rho$. Every open unit square
inside the board is claimed to weigh at least 1 and the whole board less than $n$, so
$n$ unit squares with disjoint interiors do not fit in a square of side $K\rho$.

| n | Bound | Board side $K$ | Gap $h$ | Table | Board mass by the log | Guided run on two threads |
| ---: | --- | ---: | ---: | --- | --- | ---: |
| 281 | $278171/16384 = 16.97821044921875$ | 17 | 42 | `proofs/s281/cover_281.txt` | 280.99979985071224 | 170.1 s |
| 315 | $73467/4096 = 17.936279296875$ | 18 | 116 | `proofs/s315/cover_315.txt` | 314.99979989835157 | 93.4 s |
| 316 | $147411/8192 = 17.9945068359375$ | 18 | 10 | `n316/cover_316.txt` | 315.999970999431 | 309.3 s |

The checking, by the folder’s `README.md` and `n316/README.md`: a Python driver checks
the table’s SHA-256, recomputes the board’s mass in integers, and tests every upright
unit square on 769 or 817 knots per axis; a branch-and-bound C program then covers every
position and positive tilt with boxes and proves a weight of at least 1 on each box in
integer arithmetic, with overflow traps. In `guided` mode it replays the subdivision a
`guide.xz` stores, and in `full` mode it builds its own. `n316/NOTE.md` gives the
argument for 316, and the folder’s `README.md` the two changes for 281 and 315: an odd
side, whose midline is not a grid line, and the wider spacing, which stays inside the
rounding estimate.
`evidence/guided_281_315.txt` and `evidence/guided_316.txt` log the guided runs of 25
December 2026, each ending `PASS`, with 0 open boxes. `verifier/run_tests.py` and
`n316/run_tests.py` are stated to refuse damaged inputs (`n316/logs/rejection.txt`: 15 C
rejections and one Python upright rejection), and `second_check/` compares the checker’s
box bounds with weights computed another way, in floating point, at 720,000 positions
for each count, which its README calls “a test and … not part of the proof”.

## What Is Retained

The scope is the root `LICENSE` and `README.md` and the whole folder, 44 files.
Forty are retained byte-identical at their upstream paths under [`source/`](source/):
the root `README.md`, and of the folder its notices and READMEs, `SHA256SUMS`, the
three tables of weights (1,612,017, 1,799,653 and 1,601,917 bytes), every program, the
note, the licence texts and the logs. Four files are **pinned by digest only**:

| Upstream path | Bytes | SHA-256 | Why |
| --- | ---: | --- | --- |
| `LICENSE` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` | Byte-identical to the `LICENSE` that [de-winter-upper-bounds-227-229-260-2026-10-17](../de-winter-upper-bounds-227-229-260-2026-10-17/source/LICENSE) retains, and to the retained `n316/licenses/Joost-MIT.txt` |
| `three_lower_bounds_dec25/n316/guide.xz` | 33,327,784 | `b44aa4740af36fdcc9ba1dbcdd25ecac7dcd9aba7dbf07fb8cdf7ecd02f12e58` | Bulk data (OR-18) |
| `three_lower_bounds_dec25/proofs/s281/guide.xz` | 8,195,988 | `d64a0ce516b0b69a399eae41de5fb6bb46ca016b94c417fd001a794a38fcbb9b` | Bulk data (OR-18) |
| `three_lower_bounds_dec25/proofs/s315/guide.xz` | 6,577,804 | `e5ec751b3d330c09812b8dfbd1d2ee94c613da7dc7eb3045c987dbb61ad37b52` | Bulk data (OR-18) |

**The guides are left out under OR-18.** Each is over the 5 MiB per-blob ceiling of
[`added-blobs.yaml`](../../../devtools/added-blobs.yaml), they come to 48,101,576 bytes
together, and xz data does not compress further in Git. The proof does not rest on them:
by the folder’s `README.md`, “The guides only store how the boxes were divided, and
every inequality is computed again”, and `full` mode builds the division from the table
alone. `verify_all.py` hashes every file `SHA256SUMS` lists, the three guides among
them, in every mode and before either proof starts, so on this copy it stops at the
first guide line (`n316/guide.xz`) and checks neither 281 nor 315. A guide-free replay
there first runs `grep -v 'guide\.xz$' SHA256SUMS | sha256sum -c` in the folder, which
checks the other 36 lines, the programs among them; then
`python3 -B verifier/verify.py proofs/sN/cover_N.txt --target N full` for each of 281
and 315, comparing the `SHA256` it prints with `SHA256SUMS`; and
`python3 -B n316/verify.py`, which runs `full` when no guide is present, reads no
manifest and checks its own table’s digest. A guided replay fetches the guides from the
pin and checks them against the manifest here, as the folder’s own `SHA256SUMS` does; a
hosted data release
([Publishing Hosted Data](../../../../development.md#publishing-hosted-data)) is owed
only if the record comes to rely on them.

[`acquisition/sources.json`](acquisition/sources.json) records the pin and every file,
and from `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-three-lower-bounds-2026-12-25 --checkout CHECKOUT`
rebuilds the packet from a checkout at the pin; `--check` re-derives it without one.

## Checked Here at Retention

Checks of custody, in seconds, on the checkout at the pin; they are not a review and
move no rung:

- `sha256sum -c SHA256SUMS` in the folder: all 39 lines hold, the three guides among
  them. The manifest lists every file of the folder but itself and the two evidence
  logs.
- The header line of each table names the parameters the README gives:
  `SHRINK 17 48 4294967296 42`, `SHRINK 18 48 4294967296 116` and
  `SHRINK 18 48 4294967296 10`, that is $K$, 48 fine cells a unit, the scale $2^{32}$
  and the gap $h$.

## The Replay, Priced

By the source’s logs, the guided replay of all three bounds is 572.8 s of wall time on
two threads, about 0.32 CPU-hours, after a fetch of the three guides from the pin:

```sh
python3 -B verify_all.py guided --threads 2
python3 -B n316/verify.py guided --threads 2
python3 -B verifier/run_tests.py
python3 -B n316/run_tests.py
```

`n316/README.md` gives 256.0 s on five threads for 316, about 0.326 CPU-hours. A `full`
replay, which reads no guide and is the route independent of the producer’s subdivision,
is not priced by the source; at 281 and 315 it runs through `verifier/verify.py` per
count, as above, since `verify_all.py` first hashes the guides its manifest lists. Stage
4 of the runbook runs these from the retained copy, read before it is run, with the
guides fetched and checked against the manifest.

## Limitations

- **Nothing run here.** The masses, the upright minima, the tilted covers and the
  rejection tests are the source’s.
- **No review has read it.** The argument of `n316/NOTE.md`, its changes for an odd side
  and a wider spacing, and the C enclosures are unreviewed here. The checker is a
  changed copy of Hakan Karakuş’s eight-deletions verifier at `182e923`, which the record
  has not audited (the request entry for issue 1424, `think-6vw5`).
- **The source’s second check is internal.** `second_check/` was written by one of the
  models that did the work, by the folder’s README, and decides nothing.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
