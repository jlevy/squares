# De Winter’s Cell-and-Segment Proofs of s(775) = 28 and s(832) = 29, Pinned 2026-12-29

This packet retains the folder `s775_s832_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), Joost
de Winter’s computer-assisted proofs that $s(775) = 28$ and $s(832) = 29$, the cases
$k = 28$ and $k = 29$ of $s(k^2 - 9) = k$.

Its Frontier key is **[de Winter s775 s832 exact 2026-12-29]**. The author asked for
registration in [jlevy/squares#1498](https://github.com/jlevy/squares/issues/1498);
bead `think-mpqw` owns the import.
The claims below are stated as the source states them.
Nothing here has read the argument, built `verify.c` or run any program of the source.
The review and the replay are owed to the validation bead `think-6uza`, which holds
those of the same checker for #1496. What code written here checked is under
[Checks Made Here](#checks-made-here).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`2b8a0ac8d28a4c70e0114b2bccb360b3d5e08ad4`](https://github.com/JoostdeWinter/square-packing/tree/2b8a0ac8d28a4c70e0114b2bccb360b3d5e08ad4), tree `a3e52cad7e76b640a3cc81fbac30ebeb1c8e62de`, “Add proofs of s(775) = 28 and s(832) = 29”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-29T09:48:23Z (authored at the same second), by Joost de Winter, the only commit that touches `s775_s832_proof/` (by `git log` with that path), one commit after `1dd4188`, which the packet [`de-winter-s891-s1671-exact-2026-12-29`](../de-winter-s891-s1671-exact-2026-12-29/) retains |
| Head when retrieved | The same commit, by `git ls-remote` at 2026-12-29T10:55Z |
| Pin chosen here | The issue links `tree/main/s775_s832_proof`, a branch, and names no commit |
| Retrieved | 2026-12-29T10:55Z: a bare clone and a checkout of the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; the folder has none of its own. `verify.c` adapts asa.jp’s checker and keeps asa.jp’s MIT notice, which `rigorous/LICENSE-asa.txt` repeats |
| Pinned subtree | 41 files, 3,026,249 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 40 files, 3,025,177 bytes as published, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1498](https://github.com/jlevy/squares/issues/1498), opened by the author at 09:59:52Z on 2026-12-29 |

Every one of the 39 lines of the folder’s `SHA256SUMS` passes, and it lists every file
of the folder but itself.
`rigorous/CORE-PROOF.md` is the copy of asa.jp’s `PROOF.md` that the #1490 packet
retains, with a four-line attribution note put before it; `rigorous/LICENSE-asa.txt` and
`replay.cmd` are the #1490 packet’s copies with one attribution line or paragraph added.
So the three are retained here, not pinned to those copies.
Unlike the #1496 folder, this one holds no `upstream/verify_exact.c`.

## Credit and AI Assistance, as the Source States Them

The issue’s credit line says: “The covering method, the original checker and the
starting data are by asa.jp.
GPT-6.3 Astra did the work under my direction.
Claude Opus 5.6 repeated both full checks with the same counts and tested the checker
with a separately written program.”

The README says that “GPT-6.3 Astra performed the numerical search, produced the two
certificates, adapted the verifier and prepared the proof under the direction of Joost
de Winter”. It credits asa.jp with the covering method and the original starting data,
from asa.jp’s work for $k^2 - 9$, and the reference checker at resolution 1/24 to
asa.jp’s $k^2 - 10$ repository. The starting profile descends from the side-32 and
side-31 work through an earlier side-30 search, and `Search.md` names the side-30 table
it started from (SHA-256 `daf9525f…`, not in the folder). The geometric estimates carry
over from the #1496 folder; the two tables, their checks and an optional faster replay
are stated as new.
Its section “Checks by a second AI model” says that Claude Opus 5.6 (Anthropic) repeated
both full calculations on one core each with the same counts, computed the masses with
separate code, and ran two floating-point tests with a separately written program: no
unit square of mass below 1 in 28,407 and 28,908 searches (lowest $1 + 2.44 \cdot 10^{-6}$
and $1 + 8.66 \cdot 10^{-5}$), and no checker bound above a mass in 140,694 and 140,994
accepted regions sampled, “not part of the proof”.
The two tables end, and the logs begin, with an attribution line naming GPT-6.3 Astra.
There is no Lean proof.

## What the Source Claims

**$s(775) = 28$ and $s(832) = 29$.** Removing nine squares from the 28 × 28 and 29 × 29
grids gives the upper bounds.
For each side $K$, a table (`side28.txt`, `side29.txt`, header `FINITE K 24 4294967296`)
holds nonnegative integer densities over $d = 2^{32}$: a symmetric $12K \times 12K$
quarter of area densities on cells of side 1/24, and $\lfloor K/2 \rfloor = 14$ rows of
line densities on segments of length 1/24 of the lines $x = j$, extended to the whole
board and to the lines $y = j$ by the board’s symmetries; on the even board the line
$x = 14$ is its own mirror image. The last line of each table reads `# GPT-6.3 Astra`,
and `verify.c` refuses a table without it.
Every closed unit square in the open square $(0, K)^2$, at every position and angle, has
mass at least 1, and the total mass is below the count:

| $K$ | $n$ | Total mass | $n$ less the mass | Starting boxes | Unresolved |
| ---: | ---: | --- | ---: | ---: | ---: |
| 28 | 775 | $479297586320905/618475290624 = 774.966427255\ldots$ | 0.033572744150 | 3,048,192 | 0 |
| 29 | 832 | $128631264080093/154618822656 = 831.925000271\ldots$ | 0.074999728363 | 3,499,200 | 0 |

So $n$ squares do not fit below side $K$. `verify.c` decides the covering in integer
arithmetic over every start column.
On the AVX-512 path with four threads (`logs/side28.log`, `logs/side29.log`) it made
156,030,296 and 161,979,626 bound evaluations and accepted 79,386,245 and 82,461,065
boxes, with 305,998 and 556,696 outside the quarter and smallest accepted bounds of
22,089 and 10,426 ticks of $1/(576 \cdot 2^{44})$.
The README gives those runs 694.91 and 817.40 CPU-seconds (user and system time summed
over the threads) and 205.97 and 264.16 wall-seconds; the scalar runs 951.94 and
1,104.53 CPU-seconds on four and three threads.
The logs themselves hold only whole wall-clock seconds: each column line ends in
`time(NULL)` less the time the column loop started, so the CPU seconds are the README’s
statement and no log’s.
`Replay.md` adds eight-thread runs of the same build (713.58 and 723.74 CPU-seconds, 95.12
and 102.60 wall-seconds, the same counts) and of an optional guided build.

`Changes.md` says the geometric bounds, the arithmetic constants, the subdivision and
the acceptance test of the #1496 checker are unchanged, from a copy with SHA-256
`d14e0de2…`, which is the `verify.c` the #1496 packet retains.
New are the two tables, the restriction to $K = 28$ or 29 with the greatest integer
strictly below the deficit equal to 9, the attribution line, and the guided build:
compiled with `-DQ24_GUIDED` it reads recorded subdivision directions through
`guidance.h` and sends every terminal box to the ordinary test. The directions are not
in the folder, the launcher uses them only when a folder `splits/` exists, and no claim
here rests on them.
asa.jp’s unmodified $k^2 - 10$ checker was run on the last start column of each board
only (column 13 of side 28, column 14 of side 29; `logs/upstream28.log`,
`logs/upstream29.log`), which it accepted with no open box; the folder holds no run of
the other columns, and `Replay.md` says these runs establish neither equality.
By monotonicity the source states $s(n) = 28$ for $775 \le n \le 784$ and $s(n) = 29$ for
$832 \le n \le 841$; with #1496, #1490 and asa.jp’s result for $k \ge 32$ (#1450),
$s(k^2 - 9) = k$ for every $k \ge 28$.

## What Is Retained

Of the 41 files in the manifest, 40 are retained byte-identical at their upstream paths:
the README, `SquareMath-775-832.pdf`, `Changes.md`, `Replay.md`, `Search.md`,
`SHA256SUMS`, the four notes under `extend/`, `rigorous/CORE-PROOF.md` and
`rigorous/LICENSE-asa.txt`, the fourteen logs, `replay.py`, `replay.cmd` and
`reference.py`, the two tables, `verify.c`, `guidance.h` and the seven files under
`tests/`. The PDF (515,442 bytes, five pages) is the proof note that the source’s README
says to start with, and no source text of it was published, so it is retained, as
#1496’s `Proof.pdf` is (finding A4 of review A of PR 1499). It was first pinned by digest
only and was fetched at the pin at 14:18Z with the digest the manifest had recorded.
Its source is published since 17:01:11Z on 29 December 2026: the Python and ReportLab
scripts `note.py` and `refs.py` in `pdf_sources/` at `8323c89`, which the packet
[`de-winter-pdf-sources-2026-12-29`](../de-winter-pdf-sources-2026-12-29/README.md)
retains. That commit leaves the PDF unchanged, by the digest its `SHA256SUMS` states, and
changes the folder’s README by one sentence linking the source. One
is **pinned by digest only**: the root `LICENSE`, byte-identical to the copy the packet
[`de-winter-s952-exact-2026-12-28`](../de-winter-s952-exact-2026-12-28/) retains; its
basis, the MIT licence stated above, is this packet’s too.

## Checks Made Here

Three programs written for the triage, kept in [`checks/`](checks/) with their output.
Each reads the files as data, and none runs, compiles or imports any program of the
source. They decide the premises below and nothing about the covering.

- [`checks/mass.py`](checks/mass.py) ([output](checks/mass.txt)): each table’s header
  ($d = 2^{32}$), entry count, signs, the range $[0, 16d]$, the symmetry of its quarter
  and its last line, and its total mass, as an exact fraction, by rebuilding the whole
  board cell by cell and line by line from the stated reflections, not from the source’s
  closed form. Both totals equal the stated ones, as do the closed form and the sums $A$,
  $L$ and $Z$ that `SquareMath-775-832.pdf` page 2 gives, and each lies strictly below
  its count. The issue’s rounded totals, 774.966427 and 831.925000, are these. The
  tables of #1496 (T-586) and #1490 (T-579) are the controls and give the totals those
  intakes recorded. Nine altered copies of each new table are refused: an asymmetric
  quarter, another side in the header, a trailing entry, a signed entry, the denominator
  $2^{31}$, no attribution line, another attribution line, an entry after it, and a
  corner cell at $16d$, which lifts the mass over the count.
- [`checks/transcripts.py`](checks/transcripts.py) ([output](checks/transcripts.txt)):
  each of the twelve run logs starts with its attribution line and states the deficit
  $K^2$ less the exact total with $c = 9$. The ten full runs cover their start columns
  once with no open box, end in their PROVED lines, and have the totals the README,
  `Replay.md` and the PDF’s page 5 state, column by column as `reference.py` lists them
  (read as literals, not run). Their last rows lie within a second of the stated wall
  times. The two upstream runs each accept one column and claim nothing. The starting
  boxes are $(24\lceil K/2 \rceil)^2 \cdot 27$.
- [`checks/checker_diffs.py`](checks/checker_diffs.py)
  ([output](checks/checker-diffs.txt)): the issue’s comparison, made here. In each file
  the lines from `#include <stdint.h>` to the line before `#ifndef NO_MAIN` (lines 42 to
  598 of #1496’s `verify.c`, 46 to 602 of this one, 557 lines and 34,809 bytes) are
  identical byte for byte. The lines before the range (1 to 41 of #1496’s file, 1 to 45
  of this one) hold nothing but comments and whitespace, which the program checks with
  comments blanked: no preprocessor directive, no other code and no line continued by a
  backslash, a backslash followed only by spaces, tabs, form feeds, vertical tabs or NUL
  bytes included, since GCC splices those too, so nothing before the range changes how
  it compiles. Its three controls are copies of this `verify.c` with one line inserted
  before `#include <stdint.h>`: the directive `#define SQPACK_CONTROL 1`, the comment
  `// SQPACK_CONTROL \`, whose final backslash continues it onto the include line, which
  only the count of continued lines can see, and the same comment with a space after the
  backslash. Each copy’s range is still identical byte for byte, so only the check of
  the lines before it can tell it apart; the program reports each as a prefix the check
  must refuse, and refused, and exits 1 if it does not refuse all three. Outside the
  range GNU `diff` counts 7 lines removed and 32 added (12 changed lines in the header
  comment, 27 in `main`). With comments stripped, the ordinary build makes three
  changes in `main`: the sides accepted (28 and 29 in place of 30 and 41), the deficit
  test (the greatest integer strictly below the deficit required to equal 9 in place
  of at least 9 or 10) and the attribution-line read. The guided build adds
  `#include "guidance.h"` and five more statement runs that read the directions and
  call `guided_search`.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-s775-s832-exact-2026-12-29/checks/mass.py TABLE K N ...`,
`… checks/transcripts.py FOLDER` and `… checks/checker_diffs.py OLD NEW`; each takes
under two seconds.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-s775-s832-exact-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

`think-6uza`: the stage 4 review of `verify.c`, which this packet’s identity check
reduces to the review of #1496’s checker plus the three changes in `main` above, and of
the four notes under `extend/`; the replay of both tables with the source’s ordinary
build and controls; and the independent checker of the cell-and-segment format that
`think-6y7b` owes for #1490.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
