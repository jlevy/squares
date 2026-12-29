# De Winter’s Five-Unit Area Tables Through Side 32, Pinned 2026-12-29

This packet retains the folder `five_units_dec29/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), Joost
de Winter’s computer-assisted proof that for every $6 \le k \le 31$ and
$k^2 < n < (k + 1)^2$, $s(n)^2 \ge \min\{(k + 1)^2, n + 5\}$, strict where
$s(n) < k + 1$, so that a square of side $\sqrt{k^2 + 6}$ holds exactly $k^2$ unit
squares, with 19 new area tables that also raise 22 lower bounds from $n = 442$ to $965$.

Its Frontier keys are **[de Winter five units 2026-12-29]**, for the statement in rows
$21 \le k \le 31$, and **[de Winter 22 lower bounds 2026-12-29]**, for the raised lower
bounds. The author asked for registration in
[jlevy/squares#1501](https://github.com/jlevy/squares/issues/1501); bead `think-r58e`
owns the import.
The claims below are stated as the source states them.
Nothing here has read the area engine, built any program of the source or run one.
The review and the replay are owed to the validation bead `think-cq12`. What code written
here checked is under [Checks Made Here](#checks-made-here).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`c94cd7679ba1e71d93152e3f64fc8ed097516d4b`](https://github.com/JoostdeWinter/square-packing/tree/c94cd7679ba1e71d93152e3f64fc8ed097516d4b), tree `b30a792c523c90d14945a7aa2d469f798942dc9f` (folder tree `8171ba7a2d080dc7de7580c2ba24cba5922975a2`), “Add proofs on unused area up to side 32 and of s(1590) = 40”, with a Co-Authored-By trailer |
| Committed | 2026-12-29T13:25:37Z (authored at 13:25:22Z), by Joost de Winter, the only commit that touches `five_units_dec29/` (by `git log` with that path); it also adds `s1590_proof/`, which #1500’s import retains, and a paragraph of the root README |
| Head when retrieved | `07982abaf876930b0223a467ea08da125f794533`, by `git ls-remote` at 2026-12-29T14:27Z, which changes only `s1590_proof/README.md` |
| Pin chosen here | The issue links `tree/main/five_units_dec29`, a branch, and names no commit |
| Retrieved | 2026-12-29T14:27Z: a full clone and a checkout of the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; the folder has none of its own. It keeps the notices of what it copies: Apache-2.0 for Karakuş’s calculator data (`baseline/LICENSE-Karakus.txt`), the Squares Project’s data under CC BY 4.0 as its README says, Hosono’s licence and de Winter’s MIT notices for the engines |
| Pinned subtree | 153 files, 3,855,006 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 86 files, 2,213,945 bytes as published, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1501](https://github.com/jlevy/squares/issues/1501), opened by the author at 13:38:03Z on 2026-12-29, with no comment when read |

Every one of the 151 lines of the folder’s `SHA256SUMS` passes, and it lists every file
of the folder but itself.

## Credit and AI Assistance, as the Source States Them

The issue’s credit line says: “The earlier results belong to their authors, who are
listed in PROOF.md.
GPT-6.3 Astra did the new work under my direction.
Claude Opus 5.6 repeated the check of all 19 tables with the same counts, and tested the
tables with a separately written program.”

`PROOF.md` says that “GPT-6.3 Astra (OpenAI) carried out the search, the checks and the
draft under Joost de Winter’s direction”, that the initial weights and geometric engines
come from de Winter’s earlier packages, and that credit for the earlier theorems remains
with their authors.
The README’s section “Checks by a second AI model” says that Claude Opus 5.6 (Anthropic)
repeated the geometry of all 19 tables on one core with the integer traps, all passing
with the logged counts of positions, no table above 158 seconds and 24 minutes in all;
rebuilt the list of 19 missing counts and the comparison with #1434’s 457 counts with
separate code; and searched each table with a floating-point program for unit squares of
mass below 1, about 100 million in all, finding none (lowest $1 + 5.4 \cdot 10^{-5}$, at
964), “not part of the proof”.
It takes the historical tables, de Winter’s covers of #1461, from Karakuş’s calculator
(61 of the 62 are used), takes the engines unchanged from de Winter’s earlier folders,
and says that Hakan Karakuş, Joost de Winter and the Squares Project contributors retain
credit for the prior work and that independent project review remains pending.
There is no Lean proof.

## What the Source Claims

**The five-unit statement.** For every integer $6 \le k \le 31$ and $k^2 < n < K^2$,
$K = k + 1$, $s(n)^2 \ge \min\{K^2, n + 5\}$; more precisely, if $s(n) < K$ then
$s(n)^2 > n + 5$. So $P(\sqrt{k^2 + 6}) = k^2$, where $P(L)$ is the most unit squares at
side $L$, and the same holds throughout $[k, \sqrt{k^2 + 6}]$.
Karakuş’s *Five units above the area bound*, Corollary 2, gives the capacity statement
for $6 \le k \le 20$ and $k \ge 610$; the paper is in the packet
[`karakus-1491-1494-2026-12-28`](../karakus-1491-1494-2026-12-28/) and is not
registered. `PROOF.md` settles rows 6 to 20 itself, from #1325, #1344, #1290’s six
deletions and the exact values at 44, 59, 75 and 190, and the record’s verified bounds
already settle all 390 of their counts in the strict form (`rows_6_to_20.py` below).
His finite tests (`five.py`) leave 24 counts in rows 21 to 31; five of them
(578 and 843 from #1290, 731 from #1344 with transfers to 678 and 627) clear the
threshold with earlier reported results, and 19 new bounds settle the rest.
`family.csv` gives one justification per nonsquare from 37 to 1023, which `ledger.py`
rebuilds. In rows 21 to 31 the last eight counts of each row rest on #1416, #1405 and
#1399, 453 counts on #1461’s periodic covers extended by whole periods and the border
rule, twelve on #1290 (578, 843), #1344 (627, 678, 731) and #1494 (531, 679, 680, 845,
846, 908, 971), and 19 on the new tables.

**The tables.** Each file `area/A-<n>-<L>.txt` has a header $n, V, N, S, D$ with
$S = 10^9$ and $D = 10^{10}$, the board side $V/S$; $N + 1$ integer knots reflected about
the midpoint; and nonnegative densities in units of $1/D$ on the folded interval pairs.
Its total mass is below $n$, and every unit square on the board, at every position and
tilt, covers mass at least 1, so $s(n) > L$.
Nineteen tables give

| $n$ | 442 | 485 | 530 | 577 | 578 | 626 | 730 | 785 | 786 | 787 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $L$ | 21.149 | 22.1474 | 23.141 | 24.1352 | 24.1559 | 25.1298 | 27.1202 | 28.116 | 28.1337 | 28.1473 |

| $n$ | 842 | 843 | 844 | 901 | 903 | 962 | 963 | 964 | 965 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $L$ | 29.112 | 29.1292 | 29.1424 | 30.1083 | 30.1375 | 31.1 | 31.117 | 31.13 | 31.145 |

and one border step gives $s(531) > 23.1559$, $s(677) > 26.1202$ and $s(902) > 30.117$
from 578, 730 and 963: 22 raised lower bounds, which `improvements.csv` compares with
“the strongest earlier values identified, including pending ones”.
The tables at 578 and 843 are not needed for the statement; the issue says they complete
the comparison with #1434.
The covering is decided by de Winter’s engine of #1290, unchanged: `check.py` and
`proofcheck.py` write each table’s centre windows (one for a board below side 22, four
otherwise) and 84 angle roots for each, and run the compiled `engine/accelerated/check.cpp`;
all roots must return a bound of at least $2^{48}$ checker units.
The 19 checks cover 6,132 roots, and the issue says the check of all 19 took about 25
minutes on one processor core.
The table at 962 alone also gives $P(k + 0.10) = k^2$ for $1 \le k \le 31$, by $31 - k$
border steps.

## What Is Retained

Of the 153 files in the manifest, 86 are retained byte-identical at their upstream paths:
`PROOF.md`, the README, `SHA256SUMS`, the 19 tables under `area/` and their 19 logs,
`family.csv`, `family-files.csv`, `improvements.csv`, `pending.csv`, `prices.csv`, the
programs `check.py`, `proofcheck.py`, `ledger.py`, `compare.py` and `tests.py`,
`Replay-Windows.cmd`, 13 of the 16 files under `baseline/` and 21 of the 22
under `engine/`.
`engine/ref/SquarePacking.pdf` (591,984 bytes) is the earlier area note that `PROOF.md`
cites for geometric background, byte-identical to `lower_bounds_dec16/ref/SquarePacking.pdf`
of #1290 at `9547af04`; no packet retains it and no source text of it is published, so it
is retained, as finding A4 of review A of PR 1499 asked of #1496’s `Proof.pdf`.

Sixty-seven are **pinned by digest only**, each byte-identical to a copy another packet
retains, so the basis of that copy is this packet’s too:

- the root `LICENSE`, as the packet
  [`de-winter-s952-exact-2026-12-28`](../de-winter-s952-exact-2026-12-28/) retains it;
- the 62 periodic tables under `historical/`, de Winter’s MIT witnesses of #1461 as
  Karakuş’s calculator distributes them, which the packet
  [`karakus-1491-1494-2026-12-28`](../karakus-1491-1494-2026-12-28/) retains under
  `verification/external/interpolation/winter/witnesses/`, and
  `engine/periodic/src/check.cpp`, the same packet’s `winter/src/check.cpp`;
- `baseline/1344.csv` and `baseline/1461.csv`, de Winter’s `Public-comparison.csv` at
  `370c42de` and `bounds.csv` at `d195a287`, as the packet
  [`karakus-1494-1446-intake-2026-12-29`](../karakus-1494-1446-intake-2026-12-29/)
  retains them under `inputs/`; and `baseline/1454.csv`, the `bounds.csv` of the packet
  [`de-winter-eight-lower-bounds-2026-12-25`](../de-winter-eight-lower-bounds-2026-12-25/).

The whole subtree is 3.86 MB, and nothing in it is bulk by OR-18: the largest file is
the PDF, and the largest table 48,428 bytes.

## Checks Made Here

Six programs, four written for the triage and two for its review, kept in
[`checks/`](checks/) with their output. Each reads the source’s files as data, and none
runs, compiles or imports any program of the source. They decide the premises below and
nothing about the covering.

- [`checks/mass.py`](checks/mass.py) ([output](checks/mass.txt)): each table’s header,
  scales $S = 10^9$ and $D = 10^{10}$, its $n$ and side $V/S$ against its file name, its
  knots (count, order, endpoints, reflection), its density count and signs, and its total
  mass as an exact fraction, summed over all $N \times N$ cells of the whole board from
  this packet’s reading of `PROOF.md`’s description, not by the folded multiplicities the
  source also uses. All 19 totals lie strictly below their counts, $n - M$ from
  $1.0214 \times 10^{-6}$ (442) to $1.0471 \times 10^{-6}$ (901), and equal both
  `prices.csv` and the totals the logs print; $L^2 - n - 5$ is as `PROOF.md` states, least
  $441/40000$ at 965. Two grids of #1290 in the same format at `9547af04`,
  `G106_10.588294` and `G326_18.198655`, are the controls: their SHA-256 and totals are
  those the stage 4 review of #1290 recorded
  ([its packet](../de-winter-1290-review-2026-12-16/README.md)), and no packet retains
  the grids themselves, so the two control lines reproduce only from a fetch of the
  source (`earlier_copies.py` below lists them). Six altered copies of
  each new table are refused, 114 in all: a negative density, a centre density raised so
  the mass reaches $n$, a density dropped, the scale $S = 10^8$, an asymmetric knot and
  another $n$.
- [`checks/transcripts.py`](checks/transcripts.py) ([output](checks/transcripts.txt)):
  the 19 logs are 12 trap replays, each on two threads by its first line, and 7 original
  checks whose first line names a working file name; every digest they print is the
  released table’s, every progress line counts to the table’s 84 or 336 roots, 6,132 in
  all, the original checks report 0 unresolved, and every minimum is at least $2^{48}$.
  The trap replays’ seconds are `proofcheck.py`’s wall time; the original checks’ are a
  counter of a program the folder does not hold; no log states a CPU time. The logs hold
  4,812 seconds in all (80.2 minutes), 449 at most (903), and 17 of the 19 exceed 158
  seconds: the README’s one-core replay (at most 158 seconds a table, 24 minutes in all)
  and the issue’s 25 minutes are their statements, and no log is of that run.
- [`checks/record_1501.py`](checks/record_1501.py) ([output](checks/record-1501.txt),
  [receipt](checks/record-1501.json)): the comparison of
  [`karakus-1494-1446-intake-2026-12-29`](../karakus-1494-1446-intake-2026-12-29/README.md)’s
  `compare_1494.py`, with T-584 and T-585 now read as part of the record, closed under
  G-006 and G-007 to a fixpoint. All 22 bounds raise the record’s largest lower bound,
  which is T-584’s $B(n)$ at 16 counts, T-585 at 531, 787, 844, 903 and 965 (the values
  the issue names there) and T-454’s $s(731) > 27.145$ less 3 by the border step at 578
  ($24.145$); at the other 17 the issue names #1290’s values, which are above the record
  and unregistered (#1434). The closure of the record with the 19 tables raises exactly
  these 22 counts, to the issue’s values. In rows 21 to 31 it reads the case split in
  three ways:
  - T-584’s formula alone leaves 301 of the 572 nonsquares below
    $\min\{K, \sqrt{n + 5}\}$, 21 to 34 a row; the 24 the issue names are what Karakuş’s
    `five.py` leaves, not what T-584 leaves.
  - The record before #1501 leaves 24 counts without $v \ge K$ or $v^2 > n + 5$: 21 of
    the issue’s 24 (the 19, and 578 and 843, where the record holds 24.145 and 29.0400)
    and 1002, 1008 and 1013. At 627, 678 and 731 it holds T-454 (V3/C3), with G-007.
    Without the strict inequality, T-584 holds the bound at 1002, 1008 and 1013, where
    $B(n) = \sqrt{n + 5}$.
  - Every side `family.csv` cites settles its count. By the result cited: the 88 counts
    at $K^2 - 8$ and above are held by the record (T-540, T-541 and T-542, V3/C2, and
    T-442, V3/C3, with G-006, each within its registered scope, and T-584); of the 453 on #1461’s covers the record holds 450 (T-550 at 242,
    T-585 at 202, T-454 and the families of T-548, T-579, T-586, T-588 and T-589 at the
    rest); the 12 individual results are held but for #1290’s 578 and 843, which the new
    tables at those counts also settle; and the 19 new tables are needed.
  - At 1002, 1008 and 1013 `family.csv` uses #1461’s covers 16.7614, 16.857 and 16.933
    extended by 15 whole periods, beyond T-550’s scope (which ends at 1000, with these
    covers at up to 14 periods). The masses `prices.csv` states for them,
    $C + 2jS + j^2 P$ from its $C$, $S$ and $P$, lie below 1002, 1008 and 1013 by 0.324,
    0.285 and 0.400, and at every number of periods T-550 lists for those covers give
    exactly T-550’s count. The totals $C$, $S$ and $P$ themselves are not recomputed here.

  A value the assembly takes from a register entry counts only at that entry’s own
  `scope.n_values`: T-427’s $s(k^2 - 6) = k$, registered to $n = 320$, is not credited at
  the eleven counts $K^2 - 6$ from 478 to 1018, which T-442’s $s(K^2 - 7) = K$ holds
  there with G-006.
- [`checks/rows_6_to_20.py`](checks/rows_6_to_20.py) ([output](checks/rows-6-to-20.txt)):
  rows $6 \le k \le 20$, the 390 nonsquares from 37 to 440, against the record’s verified
  sources alone: the case records’ verified lanes, and the stated lower bounds and
  $s(k^2 - d) = k$ families of entries at V2 or V3, each within its `scope.n_values`, with
  T-454’s per-count values, closed under G-006 and G-007. No count is left without
  $v \ge K$ or $v^2 > n + 5$, and none below the side `family.csv` cites; at 15 counts from
  37 to 72 the verified lane equals that side, weak where `family.csv` states it strict,
  and its square exceeds $n + 5$ all the same. The first holders are the verified lanes
  at 276 counts, T-454 (V3/C3) at 93 and T-442 (V3/C3) at 21, so rows 6 to 20 do not wait
  on Karakuş’s paper.
- [`checks/checker_diffs.py`](checks/checker_diffs.py)
  ([output](checks/checker-diffs.txt)): all 14 engine files are byte-identical to their
  earlier copies, the area engine to `lower_bounds_dec16/` at `9547af04` (#1290) and the
  periodic route to `lower_bounds_dec26_walls/` at `d195a287`, T-550’s `verify.py` and
  `src/check.cpp`. The area engine as compiled, `accelerated/check.cpp` with
  `smallhigh/speedup/split.cpp`, `spatial.h` and `group.h`, is 1,200 lines (41,696
  bytes); it shares six trivial lines (`return 0;` and the like) with the `verify.c` of
  #1496 and #1498, asa.jp’s format of cells and segments of side 1/24, and no code. The
  folder’s own code is 648 lines of Python. Each line of the receipt gives the SHA-256 of
  the packet’s file and of the earlier copy, and the copy’s git blob id, which
  `git rev-parse <commit>:<path>` in a clone of the source gives without fetching the
  file.
- [`checks/earlier_copies.py`](checks/earlier_copies.py)
  ([output](checks/earlier-copies.json)): the 16 earlier copies that `checker_diffs.py`
  and `mass.py` read, which no packet retains as copies of those commits: the 14 engine
  files at `9547af04` and `d195a287` and #1290’s two control grids at `9547af04`, each
  with its full commit, path, git blob id, SHA-256 and size, and for the 14 the packet
  file it is compared with. Both receipts reproduce only from copies fetched from the
  source by `git show`, as the two programs’ docstrings say; run without `--write`, the
  program compares such a fetch, and the packet’s files, with the manifest and exits 1 on
  any difference, so the fetch need not be trusted. The blob ids were checked against
  `git rev-parse` in a clone of the source, 16 of 16.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-five-units-2026-12-29/checks/mass.py FOLDER CONTROLS OUT`
and likewise for the others, with the arguments each docstring gives; all six together
take under five seconds.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-five-units-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

`think-cq12`: the stage 4 review of the area engine, which no review here has read (the
#1290 review read the notes of its area families and decided two of its grids with its
own clean room), and of `proofcheck.py`’s windows and roots; the replay of the 19 tables
with controls; an independent decision of them, for which the clean room of the #1246
review reads this format unchanged, as the #1290 review’s `r1290_grid_cleanroom.py` used
it; and the totals of the three covers that `family.csv` extends to 1002, 1008 and 1013.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
