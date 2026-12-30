# De Winter’s Cell-and-Segment Proofs of s(891) = 30 and s(1671) = 41, Pinned 2026-12-29

This packet retains the folder `s891_s1671_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), Joost
de Winter’s computer-assisted proofs that $s(891) = 30$, the case $k = 30$ of
$s(k^2 - 9) = k$, and $s(1671) = 41$, the case $k = 41$ of $s(k^2 - 10) = k$.

Its Frontier key is **[de Winter s891 s1671 exact 2026-12-29]**. The author asked for
registration in [jlevy/squares#1496](https://github.com/jlevy/squares/issues/1496); bead
`think-tqpp` owns the import.
The claims below are stated as the source states them.
Nothing here has read the argument, built `verify.c` or run any program of the source;
the review, the replay and an independent checker are owed to the validation bead
`think-6uza`. What code written here checked is under [Checks Made Here](#checks-made-here).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`1dd41886ad8a6249396958e79bc7ecb7f724f611`](https://github.com/JoostdeWinter/square-packing/tree/1dd41886ad8a6249396958e79bc7ecb7f724f611), tree `bddbe8bccde39d23c7b05bc1e1b5abdececec797`, “Add candidate proofs that 891 and 1671 unit squares need sides 30 and 41”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-29T07:33:53Z (authored at the same second), by Joost de Winter, the only commit that touches `s891_s1671_proof/` (by `git log` with that path) |
| Head when retrieved | The same commit, by `git ls-remote` at 2026-12-29T08:46Z |
| Pin chosen here | The issue links `tree/main/s891_s1671_proof`, a branch, and names no commit |
| Retrieved | 2026-12-29T08:46Z: a bare clone and a checkout of the pin; `Proof.pdf` at 11:15Z from a blobless sparse clone checked out at the pin, when the head was `2b8a0ac8`, which leaves the folder unchanged |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; the folder has none of its own. `verify.c` adapts asa.jp’s checker and keeps asa.jp’s MIT notice, which `rigorous/LICENSE-asa.txt` and `upstream/LICENSE-asa.txt` repeat |
| Pinned subtree | 33 files, 4,523,099 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 28 files, 4,480,435 bytes as published, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1496](https://github.com/jlevy/squares/issues/1496), opened by the author at 07:36:07Z on 2026-12-29 |

Every one of the 31 lines of the folder’s `SHA256SUMS` passes, and it lists every file
of the folder but itself. `upstream/verify_exact.c` is `exact/verify_exact.c` of
[asa20261224/squares-k2-minus-10](https://github.com/asa20261224/squares-k2-minus-10)
at `8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff`, byte for byte (SHA-256 `ca81b3d9…`), the
revision the source’s README links. `rigorous/CORE-PROOF.md` is the copy of asa.jp’s
`PROOF.md` that the #1490 packet retains, byte for byte.

## Credit and AI Assistance, as the Source States Them

The issue’s credit line says: “GPT-6.3 Astra did the work under my direction. The
method, the original checker and the starting data are by asa.jp.
New here are the two tables and sharper estimates of the error along the edges of a
square. Claude Opus 5.6 repeated both full checks and searched with a separate program
for squares with weight below 1.”

The README says that “GPT-6.3 Astra performed the numerical search, adapted the
verification program and prepared these files under the direction of Joost de Winter”.
It credits asa.jp with the method and the base checker, from asa.jp’s work for
$k^2 - 9$. The side-30 search started from de Winter’s side-31 work for #1490, which used
asa.jp’s side-32 data; the side-41 starting profile is asa.jp’s $k^2 - 10$ data at
`8c7ba69` (header `COVER 20 24 1048576`). The search adapted parts of de Winter’s
`s58_proof/search/find_weights.cpp`, made with Claude Opus 5.6. Its section “Checks by a
second AI model” says that Claude Opus 5.6 (Anthropic) repeated both full calculations
on one core with the same counts, computed the masses with separate code, and searched
for unit squares of mass below 1 with a separately written program (lowest found
$1 + 1.24 \cdot 10^{-5}$ at side 30 and $1 + 1.91 \cdot 10^{-6}$ at side 41, in floating
point, not part of the proof).
“The underlying covering method is due to asa.jp.” There is no Lean proof.

## What the Source Claims

**$s(891) = 30$ and $s(1671) = 41$.** Removing 9 squares from the 30 × 30 grid and 10
from the 41 × 41 grid gives the upper bounds.
For each side $K$, a table (`side30.txt`, `side41.txt`, header `FINITE K 24 4294967296`)
holds nonnegative integer densities over $d = 2^{32}$: a symmetric $12K \times 12K$
quarter of area densities on cells of side 1/24, and $\lfloor K/2 \rfloor$ rows of line
densities on segments of length 1/24 of the lines $x = j$, extended to the whole board
and to the lines $y = j$ by the board’s symmetries.
Every closed unit square in the open square $(0, K)^2$, at every position and angle, has
mass at least 1, and the total mass is below the count:

| $K$ | $n$ | Total mass | $n$ less the mass | Starting boxes | Unresolved |
| ---: | ---: | --- | ---: | ---: | ---: |
| 30 | 891 | $61227824286507/68719476736 = 890.982108634\ldots$ | 0.017891365409 | 3,499,200 | 0 |
| 41 | 1671 | $344487905059219/206158430208 = 1670.986263873\ldots$ | 0.013736126852 | 6,858,432 | 0 |

So $n$ squares do not fit below side $K$. `verify.c` decides the covering in integer
arithmetic over every start column; its AVX-512 runs (`logs/side30.log`,
`logs/side41.log`) made 142,601,987 and 440,820,572 bound evaluations and accepted
72,882,884 and 223,447,320 boxes, with 335,419 and 784,364 outside the quarter and
smallest accepted bounds of 4,863 and 1,635 ticks of $1/(576 \cdot 2^{44})$, in 512.33
and 1,656.73 CPU-seconds; the scalar runs took 785.02 and 2,309.17.

The unmodified checker of asa.jp’s $k^2 - 10$ repository, `upstream/verify_exact.c`, was
also run on both tables, and its logs are partial runs, not its acceptance of either
table. Its rows cover each start column once with no open box (2,990,378,862 and
9,123,315,302 bound evaluations in all), but no invocation covered every start column,
so none printed PROVED. The first run of each side stops after start column 11
(`logs/upstream30a.log`, `logs/upstream41a.log`) and the second after column 12
(`logs/upstream30b.log`, `logs/upstream41b.log`), cut off, as the source states, when the
compute environment restarted. So neither prints the closing lines, the smallest accepted
bound and PARTIAL RUN or PROVED, that `verify_exact.c` prints only once the requested
columns finish. The ten later runs, two in `logs/upstream30c.log` (columns 13 and 14) and
eight in `logs/upstream41c.log` (13 to 20), each cover one column and end in the checker’s
closing line for a partial range, “PARTIAL RUN: … no claim”. The source calls these runs
supplementary checks.

New against asa.jp’s method, by `Changes.md`: the two tables, a crossing bound for each
edge from the lesser of a global displacement and a local angle-derivative estimate, an
optional AVX-512 path that bounds the part of a jump of known sign separately, and
one-sided curvature bounds in the first-order line estimate.
`Changes.md` also lists the central line of the even board counted once in each
direction, which is not new against asa.jp: all three of asa.jp’s checkers, at
`c393827`, `fe374ed` and `8c7ba69`, already count it so in `load_finite`.
`extend/SmallTilt.md`, `extend/AllTilts.md` and `extend/Arithmetic.md` prove the
estimates and the integer ranges, and `extend/CHECK24.md` gives the scales, the rounding
allowances (281,088 ticks under the uniform $2^{20}$) and the last half-angle interval.
By monotonicity the source states $s(n) = 30$ for $891 \le n \le 900$ and $s(n) = 41$
for $1671 \le n \le 1681$; with #1490 and asa.jp’s results for $k \ge 32$ (#1450) and
$k \ge 42$ (`asa20261224/squares-k2-minus-10`), $s(k^2 - 9) = k$ for every $k \ge 30$ and
$s(k^2 - 10) = k$ for every $k \ge 41$.

## What Is Retained

Of the 33 files in the manifest, 28 are retained byte-identical at their upstream paths:
`Proof.pdf`, the README, `Changes.md`, `SHA256SUMS`, the four notes under `extend/`, the
eleven logs, `replay.py` and `reference.py`, the two tables, the tests, `verify.c` and
`upstream/verify_exact.c`.

`Proof.pdf` (591,301 bytes, five pages) is the proof note that the source’s README says
to start with, and no source text of it was published, so this copy is the only one the
record holds. The checks below cite its pages 2 and 5, and the audit `think-6uza` reads
it. It was pinned by digest only until review A of PR 1499 (finding A4), and was then
retained from the same commit, with the SHA-256 the manifest had recorded.
A source is published since 17:01:11Z on 29 December 2026: `make_proof.py` in
`pdf_sources/` at `8323c89`, which the packet
[`de-winter-pdf-sources-2026-12-29`](../de-winter-pdf-sources-2026-12-29/README.md)
retains. The author says the original script could not be found and this one was written
afterwards to give the same PDF, so this copy of the PDF stays the record’s text of the
note. That commit leaves the PDF unchanged, by the digest its `SHA256SUMS` states, and
changes the folder’s README by one sentence linking the source.

Five are **pinned by digest only**: the root `LICENSE`, `rigorous/CORE-PROOF.md`,
`rigorous/LICENSE-asa.txt`, `upstream/LICENSE-asa.txt` and `replay.cmd`, which are
byte-identical to the copies the packet
[`de-winter-s952-exact-2026-12-28`](../de-winter-s952-exact-2026-12-28/) retains; its
basis, the MIT licences stated above, is this packet’s too.

## Checks Made Here

Three programs written for the triage, kept in [`checks/`](checks/) with their output.
Each reads the files as data, and none runs or imports any program of the source.
They decide the premises below and nothing about the covering.

- [`checks/mass.py`](checks/mass.py) ([output](checks/mass.txt)): each table’s header,
  entry count, signs, the range $[0, 16d]$ and the symmetry of its quarter, and its
  total mass, as an exact fraction, by rebuilding the whole board cell by cell and line
  by line from the stated reflections, not from the source’s closed form. Both totals
  equal the stated ones, as do the closed form and the sums $A$, $L$ and $Z$ that
  `Proof.pdf` page 2 gives, and each lies below its count. The issue’s rounded totals,
  890.982109 and 1670.986264, are these. The table of #1490 (T-579) is the control and
  gives the total that intake recorded, $2299914148327/2415919104$. Five altered copies
  of each table are refused: an asymmetric quarter, another side in the header, a
  trailing entry, a signed entry, and a corner cell at $16d$, which lifts the mass over
  the count.
- [`checks/transcripts.py`](checks/transcripts.py) ([output](checks/transcripts.txt)):
  each of the ten run logs (all but `logs/diagnostics.log`, which has no column rows)
  covers its start columns once with no open box and states the deficit $K^2$ less the
  exact total; the four full runs end in their PROVED lines; the two AVX-512 runs’
  totals agree with `Proof.pdf` page 5; and the upstream checker’s runs together cover
  each column once with the stated combined counts. The receipt also lists the first 40
  characters of each upstream invocation’s last line, and the endings described above
  are read from the logs, not asserted. It prints the starting boxes,
  $(24\lceil K/2 \rceil)^2 \cdot 27$, from the formula, compared with nothing.
- [`checks/checker_diffs.py`](checks/checker_diffs.py)
  ([output](checks/checker-diffs.txt)): the lines GNU `diff` removes and adds between
  the checkers, the measure of the #1490 intake, whose 307 it reproduces. `verify.c` (645
  lines) changes 548 lines against asa.jp’s `squares-k2-minus-8` checker at `c393827`,
  the one the reviews of #1405 and #1416 audited (SHA-256 `b6b4fd2e…`); 545 against
  `squares-k2-minus-9` at `fe374ed`, the base of `verify31.c`; 540 against
  `squares-k2-minus-10` at `8c7ba69`; and 370 against `verify31.c` (465 lines), 95 lines
  removed and 275 added. It keeps `verify31.c`’s functions, with `sharp` in place of
  `edgeNear`, and adds the AVX-512 path. asa.jp’s three files were read from those
  commits and are not retained.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-s891-s1671-exact-2026-12-29/checks/mass.py TABLE K N ...`,
`… checks/transcripts.py LOGS` and `… checks/checker_diffs.py NAME=PATH ... A:B ...`;
each takes under a second.

The receipt [`checks/checker-diffs.txt`](checks/checker-diffs.txt) is the output of the
command below, run from `packing/` with `P` set to
`resources/web/de-winter-s891-s1671-exact-2026-12-29` and `K2M8`, `K2M9` and `K2M10` to
copies of `exact/verify_exact.c` read as data from
`asa20261224/squares-k2-minus-8@c393827610a703c1f017c534c4a9905e49971070`,
`asa20261224/squares-k2-minus-9@fe374ed5898eb224bfd5237345328c46210ced64` and
`asa20261224/squares-k2-minus-10@8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff`
(for example by `git fetch --depth 1` of the commit into a bare repository and
`git cat-file -p COMMIT:exact/verify_exact.c`):

```bash
.venv/bin/python -I $P/checks/checker_diffs.py \
  k2m8=$K2M8 k2m9=$K2M9 k2m10=$K2M10 \
  upstream=$P/square-packing/s891_s1671_proof/upstream/verify_exact.c \
  verify31=resources/web/de-winter-s952-exact-2026-12-28/square-packing/s952_proof/verify31.c \
  verify=$P/square-packing/s891_s1671_proof/verify.c \
  k2m10:upstream k2m8:k2m9 k2m9:k2m10 k2m9:verify31 \
  k2m8:verify k2m9:verify k2m10:verify verify31:verify
```

The receipt records each file’s SHA-256, so a copy fetched later can be checked first.
The command was reconstructed from the receipt’s order and re-run on 2026-12-29 on fresh
fetches of the three commits, and it reproduced the receipt byte for byte.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-s891-s1671-exact-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

`think-6uza`: the stage 4 review of `verify.c`’s changes against `verify31.c` and
asa.jp’s checker and of the four notes under `extend/`, the replay of both tables with
the source’s program and controls, and an independent checker of the cell-and-segment
format, which `think-6y7b` owes for #1490 as well.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
