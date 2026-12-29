# De Winter’s Cell-and-Segment Proof of s(1590) = 40, Pinned 2026-12-29

This packet retains the folder `s1590_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), Joost
de Winter’s computer-assisted proof that $s(1590) = 40$, the case $k = 40$ of
$s(k^2 - 10) = k$.

Its Frontier key is **[de Winter s1590 exact 2026-12-29]**. The author asked for
registration in [jlevy/squares#1500](https://github.com/jlevy/squares/issues/1500); bead
`think-9c2z` owns the import.
The claims below are stated as the source states them.
Nothing here has read the argument, built `verify.c` or run any program of the source.
The review and the replay are owed to the validation bead `think-6uza`, which holds
those of the same checker for #1496 and #1498. What code written here checked is under
[Checks Made Here](#checks-made-here).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`07982abaf876930b0223a467ea08da125f794533`](https://github.com/JoostdeWinter/square-packing/tree/07982abaf876930b0223a467ea08da125f794533), tree `49295c0a7bafd1ca277b13f6e84909f59fa4da0d`, “Correct a link in the folder on s(1590) = 40”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-29T13:26:50Z (authored at the same second), by Joost de Winter, the later of the two commits that touch `s1590_proof/` (by `git log` with that path) |
| The other commit | `c94cd7679ba1e71d93152e3f64fc8ed097516d4b`, committed 2026-12-29T13:25:37Z, “Add proofs on unused area up to side 32 and of s(1590) = 40”, adds the folder, the folder `five_units_dec29/` (jlevy/squares#1501, imported apart) and two paragraphs of the root README; `07982ab` changes one link in `s1590_proof/README.md`, from #1450 to asa.jp’s $k^2 - 10$ repository |
| Head when retrieved | The same commit, by `git ls-remote` at 2026-12-29T14:27Z |
| Pin chosen here | The issue links `tree/main/s1590_proof`, a branch, and names no commit |
| Retrieved | 2026-12-29T14:27Z: a clone and a checkout of the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; the folder has none of its own. `verify.c` adapts asa.jp’s checker and keeps asa.jp’s MIT notice, which `LICENSE-asa.txt` and `rigorous/LICENSE-asa.txt` repeat |
| Pinned subtree | 15 files, 2,469,700 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 8 files, 2,392,981 bytes as published, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1500](https://github.com/jlevy/squares/issues/1500), opened by the author at 13:36:52Z on 2026-12-29 |

The folder has no `SHA256SUMS`. Each retained file is bound to the pin by its Git blob
(`devtools.acquire_source`), and `replay.py` requires of `side40.txt` and `verify.c` the
SHA-256 digests they have (`checks/transcripts.txt`).

## Credit and AI Assistance, as the Source States Them

The issue’s credit line says: “The method and the original program are by asa.jp.
GPT-6.3 Astra did the new work under my direction.
Claude Opus 5.6 repeated the full check with the same counts, and tested the table with
a separately written program.”

The README says that “The original covering method and checker are by asa.jp”, that the
earlier finite-table refinements are from Joost de Winter’s side-30 and side-41
submission (#1496), and that “GPT-6.3 Astra (OpenAI) did the new search and the first
verification under Joost de Winter’s direction”; `Changes.md` names the starting table,
`side41.txt` of the earlier `SquareMath-LP-30-41.zip` (SHA-256 `01df9fb1…`, not in the
folder).
Its section “Checks by a second AI model” says that Claude Opus 5.6 (Anthropic) repeated
the full calculation on one core in 21 minutes with the same counts as
`search-replay.log`, and searched with a separately written program for unit squares of
mass below 1: in 18,092 searches over 5.2 million positions the lowest mass was
$1 + 2.00 \cdot 10^{-5}$, in floating point, “not part of the proof”.
The root README’s paragraph, added by `c94cd76` and not retained, says the same.
There is no Lean proof.

## What the Source Claims

**$s(1590) = 40$.** Removing ten tiles from the 40 × 40 grid gives the upper bound.
The table `side40.txt` (header `FINITE 40 24 4294967296`) holds nonnegative integer
densities over $d = 2^{32}$: a symmetric 480 × 480 quarter of area densities on cells of
side 1/24, and 20 rows of line densities on segments of length 1/24 of the lines
$x = 1, \ldots, 20$, extended to the whole board and to the lines $y = j$ by the board’s
symmetries; the line $x = 20$ is its own mirror image and occurs once in each direction.
The source’s argument dilates a packing in a smaller square about the centre, so that
the concentric closed unit squares are disjoint and lie strictly inside the open board,
and requires every such square to have mass at least 1:

| $K$ | $n$ | Total mass | $n$ less the mass | Starting boxes | Unresolved |
| ---: | ---: | --- | ---: | ---: | ---: |
| 40 | 1590 | $54631577338267/34359738368 = 1589.988164436\ldots$ | $406666853/34359738368 = 0.011835563142$ | 6,220,800 | 0 |

So 1590 squares do not fit below side 40. `verify.c` decides the covering in integer
arithmetic over $480^2$ pairs of unit coordinate intervals and 27 intervals of width 1/64
in $u = \tan(\theta/2)$, the last clipped at an upper enclosure of $\sqrt 2 - 1$.
The first run (`search-replay.log`) made 476,948,018 bound evaluations and accepted
241,358,891 boxes, with 451,036 counted as special (a box whose centre lies beyond the
quarter) and a smallest accepted bound of 24,376 ticks of $1/(576 \cdot 2^{44})$.
The README gives it “about 47 CPU minutes”.
The log’s column rows end in whole wall-clock seconds (`time(NULL)` less the time the
column loop started), 2,341 at the last, and after the run it holds a shell’s timing,
`real 39m1.588s`, `user 47m1.626s` and `sys 0m11.703s`: 2,341.588 wall-seconds and
2,833.329 CPU-seconds, user and system time summed over the threads.
The log does not say how many threads ran.
The issue gives “20 to 50 minutes of processor time” for the replay, and the README’s
21-minute single-core repeat has no log here.
The log is not the launcher’s output: it has no `M =` line and no `PASS.` line, which
`replay.py` prints, and ends in a shell’s timing, so the flags its program was built
with, the overflow and shift traps included, are not recorded.

`Changes.md` says the run of `search-replay.log` “used a more permissive input guard for
a range of sides”, while the packaged `verify.c` restricts the side and the deficit, with
the same geometric core. It says the geometry, integer operations and subdivision of
`verify.c` between the `#include <stdint.h>` and `#ifndef NO_MAIN` markers are byte for
byte those of the #1496 checker at `1dd4188` (SHA-256 `d14e0de2…`, the `verify.c` the
packet [`de-winter-s891-s1671-exact-2026-12-29`](../de-winter-s891-s1671-exact-2026-12-29/)
retains), and that only two conditions in `main` differ: the reader expects a side of 40,
and the greatest integer strictly below the deficit must equal ten.
The final table is the intermediate table’s weights multiplied by $T/(T - 199298549565)$,
$T = 576 \cdot 2^{44}$, and rounded up in units of $2^{-32}$; the intermediate table is
not in the folder.
By monotonicity the source states $s(n) = 40$ for $1590 \le n \le 1600$; with side 41
(#1496) and asa.jp’s theorem from side 42 onward (T-555), $s(k^2 - 10) = k$ for every
$k \ge 40$, and it makes no claim that 40 is the least cutoff.

## What Is Retained

Of the 15 files in the manifest, 8 are retained byte-identical at their upstream paths:
the README, `Changes.md`, `extend/CHECK24.md`, `search-replay.log`, `replay.py`,
`Replay-Windows.cmd`, the table and `verify.c`. `extend/CHECK24.md` differs from #1496’s
copy only where it names the sides, the start columns and the counts. The folder holds no
proof PDF.

Seven are **pinned by digest only**, each byte-identical to a copy another packet
retains, whose basis, the MIT licences stated above, is this packet’s too:

- the root `LICENSE`, `rigorous/CORE-PROOF.md` (asa.jp’s `PROOF.md`), `LICENSE-asa.txt`
  and `rigorous/LICENSE-asa.txt`, to the copies of
  [`de-winter-s952-exact-2026-12-28`](../de-winter-s952-exact-2026-12-28/);
- `extend/AllTilts.md`, `extend/Arithmetic.md` and `extend/SmallTilt.md`, to the copies
  of [`de-winter-s891-s1671-exact-2026-12-29`](../de-winter-s891-s1671-exact-2026-12-29/).

## Checks Made Here

Four programs written for the triage, kept in [`checks/`](checks/) with their output.
Each reads the files as data, and none runs, compiles or imports any program of the
source. They decide the premises below and nothing about the covering.

- [`checks/mass.py`](checks/mass.py) ([output](checks/mass.txt)): the table’s header
  ($d = 2^{32}$), entry count, signs, the range $[0, 16d]$ and the symmetry of its
  quarter, and its total mass as an exact fraction, by rebuilding the whole board cell by
  cell and line by line from the stated reflections, not from the source’s closed form.
  The total equals the README’s, as do the README’s closed form
  $(4A + 96(2B - Z))/(576 \cdot 2^{32})$, $1590$ less the total, and the log’s deficit
  $24768291638376/2473901162496$; it lies strictly below 1590. The issue’s rounded
  1589.988 is this total. The tables of #1496 (sides 41 and 30, T-587 and T-586), #1498
  (sides 28 and 29, T-588 and T-589) and #1490 (side 31, T-579) are the controls and give
  the totals those intakes recorded. Nine altered copies of the side-40 table are
  refused: an asymmetric quarter, another side in the header, a trailing entry, a missing
  entry, a signed entry, the denominator $2^{31}$, a trailing attribution line, a corner
  cell at $16d$, which lifts the mass over the count, and the central lines counted
  twice, the error `extend/CHECK24.md` warns of, which lifts it to 1600.27.
- [`checks/transcripts.py`](checks/transcripts.py) ([output](checks/transcripts.txt)):
  the log’s deficit line is $K^2$ less the stated total with $c = 10$; its 20 column
  rows, in consecutive lines, cover start columns 0 to 19 once each with no open box and
  cumulative counts; it ends in its smallest-bound and PROVED lines with the README’s
  totals; and its last row lies within a second of the shell’s `real`. Six altered
  copies of the log fail: a column row removed, an open box, $c = 9$, the PROVED line
  removed, another total and a failed start between two rows. `replay.py`, read with
  `ast`, requires the digests `side40.txt` and `verify.c` have and the README’s total.
  The starting boxes are $(24\lceil K/2 \rceil)^2 \cdot 27 = 6{,}220{,}800$.
- [`checks/checker_diffs.py`](checks/checker_diffs.py)
  ([output](checks/checker-diffs.txt)): the issue’s comparison, made here. From
  `#include <stdint.h>` to the line before `#ifndef NO_MAIN` (lines 42 to 598, 557 lines
  and 34,809 bytes) `verify.c` is identical byte for byte to #1496’s `verify.c` and to
  #1498’s (its lines 46 to 602). The lines before the range (1 to 41 here and in #1496’s
  file, 1 to 45 in #1498’s) hold nothing but comments and whitespace, which the program
  checks with comments blanked: no preprocessor directive, no other code and no line
  continued by a backslash, a backslash followed only by spaces, tabs, form feeds,
  vertical tabs or NUL bytes included, since GCC splices those too, so nothing before
  the range changes how it compiles. Its three controls are copies of this `verify.c`
  with one line inserted before `#include <stdint.h>`: the directive
  `#define SQPACK_CONTROL 1`, the comment `// SQPACK_CONTROL \`, whose final backslash
  continues it onto the include line, which only the count of continued lines can see,
  and the same comment with a space after the backslash. Each copy’s range is still
  identical byte for byte, so only the check of the lines before it can tell it apart;
  the program reports each as a prefix the check must refuse, and refused, and exits 1
  if it does not refuse all three. Outside the range, against #1496’s checker GNU `diff`
  counts 2 lines removed and 2 added, both in `main`, and the header comment is the
  same; with comments stripped the two statements are the side, 40 in place of 30 or 41, and the greatest integer
  strictly below the deficit, required to equal 10 in place of at least 9 or 10. Against
  #1498’s it counts 32 removed and 7 added (12 changed lines in the header comment, 27
  in `main`); the ordinary builds differ in the side, 40 in place of 28 or 29, and that
  integer, 10 in place of 9, with no read of an attribution line, and this checker has
  no guided build.
- [`checks/neighbours.py`](checks/neighbours.py) ([output](checks/neighbours.txt)): the
  lower bounds the record’s general entries state at 1590, evaluated from their stated
  formulas and from T-180’s certified lines as retained in the packet
  `wand125-closed-form-2026-10-14`, and G-007’s border step walked down from
  $s(1590) = 40$. The largest bound is T-543’s $s(1590) > 39.953073674$ (V3/C2); the walk
  reaches $s(1513) = 39$, $s(1438) = 38$, $s(1365) = 37$, $s(1294) = 36$ and
  $s(1225) = 35$ and stops.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-s1590-exact-2026-12-29/checks/mass.py TABLE K N ...`,
`… checks/transcripts.py FOLDER`, `… checks/checker_diffs.py NEW OLD ...` and
`… checks/neighbours.py INTERVALS`; each takes under three seconds.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-s1590-exact-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

`think-6uza`: the stage 4 review of `verify.c`, which this packet’s identity check
reduces to the review of #1496’s checker plus the two statements above, and of the four
notes under `extend/`; the replay of the table with the source’s packaged program and
controls, which no log here records, since the logged run used another input guard; and
the independent checker of the cell-and-segment format that `think-6y7b` owes for #1490.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
