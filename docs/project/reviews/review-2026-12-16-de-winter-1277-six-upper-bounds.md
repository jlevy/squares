# Six Upper Bounds at 127, 232, 271, 304, 306, and 308 (#1277): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1277](https://github.com/jlevy/squares/issues/1277) (“Smaller certified upper bounds
for n = 127, 232, 271, 304, 306 and 308”, filed 2026-12-16T07:10:05Z by Joost de Winter,
`@JoostdeWinter`), with six `Witness/v2` files in folder `under325_dec16/witnesses/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)
at commit `15f6f778e136d1398b9eceb394fc1aceb8857836`:

- six upper bounds, each the side of an exact rational packing rounded up at 12 places:
  $s(127) \le 11.798204264379$, $s(232) \le 15.758852775263$,
  $s(271) \le 16.945502780446$, $s(304) \le 17.920671785176$,
  $s(306) \le 17.962897893543$, and $s(308) \le 17.993248956824$;
- the statement that each new side also beats the previous packing after its centres are
  contracted uniformly to first contact;
- a derivation and credits for each count, naming earlier packings by Joost de Winter,
  Tomáš Kodaj, JoeGun, Alex Chilton, Evan Daniel, Francisco Couzo, and avazaku (through
  prvsiyan’s Kaggle compilation, CC BY-SA 4.0);
- a comparison with a Kaggle leaderboard of sides, and no claim of optimality.

**The author’s comment of 2026-12-16T08:04:11Z** changes the request, and this review
read it after its findings were frozen (finding F11). It says the 304 packing “ties” one
that samanyu1808 published on Kaggle on 15 December 2026 at side `17.920671785993`, asks
that 304 be credited to samanyu1808 and removed from the request, says 127, 232, 271,
and 308 stand, and offers to drop 306 “if that is simpler”.
This review keeps its pin, decides all six witnesses as filed, and leaves both
dispositions to the owner.

| File at the pinned commit | Bytes | SHA-256 |
| --- | ---: | --- |
| `under325_dec16/witnesses/n127.yaml` | 121,533 | `7f24d97326b7fec50ce51908c7e6667a130d6fad120cce31b0ec8a482a1151a6` |
| `under325_dec16/witnesses/n232.yaml` | 175,072 | `cd3990e91188ef99c9d4041b32962c6c37131d523edc51bb9b725c537fa1d9d5` |
| `under325_dec16/witnesses/n271.yaml` | 213,927 | `af7dd2136b924ce2310cdc1677fb0d54147871bdf2d3ab5ed0dd66f785772b9a` |
| `under325_dec16/witnesses/n304.yaml` | 279,903 | `60fb564912213511c0c47ad9c23e893d376388f475d4e76833c56d25876d95ba` |
| `under325_dec16/witnesses/n306.yaml` | 263,465 | `ca9c547a16e21c27c0c7cbf54bbd14c1bce54079169252e3372e04367950157d` |
| `under325_dec16/witnesses/n308.yaml` | 253,797 | `dec1bcf82c8345b5b7a70ba677179d5b599a492ea91657e9340db43984bbe3be` |

**Reviewed at:** `main` at `22987ee03e`, and the commit above.

**Reviewer:** Claude (Anthropic), run as the blind Stage 4 review lane `r1277`, a
sub-agent in a worktree of its own; the coordinator set its tier and reasoning level.
The issue states that GPT-6.3 Astra did the work, so producer and reviewer belong to
different AI system families (finding F10). The lane froze its plan and controls
(`af350faf50`), then its checker and self-tests (`d2d55a134d`), before cloning the
source, and froze its findings (`f07cd48149`) before writing this document.
Programs, digests, and receipts are in
[`packing/resources/web/de-winter-1277-review-2026-12-16/`](../../../packing/resources/web/de-winter-1277-review-2026-12-16/README.md).
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet retains none of the source’s files.
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all six upper bounds hold.** Each witness is a packing of exactly $n$ unit
squares in the box of its stated side, decided in exact rational arithmetic by two
programs that share no code: this repository’s maintained verifier
(`sqpack.witness.exact_verify`) and a checker written for this review from the
`Witness/v2` schema alone.
Every side is strictly below the register’s verified bound, and below the standing
packing shrunk to first contact.
There are no blocking, major, or minor findings, and eleven notes (F1–F11).

| $n$ | Exact side $S$ (first 30 of 75 decimal places) | 12-place ceiling, equal to the issue’s | Register on `main` (`T-NNN`), 12-place ceiling | Exact margin $R - S$ | At most the claimed value | Verdict |
| ---: | --- | ---: | --- | ---: | --- | --- |
| 127 | `11.798204264378542805007982224809` | `11.798204264379` | `11.800793726615` (`T-341`) | $2.589462236 \times 10^{-3}$ | yes | pass |
| 232 | `15.758852775262987712868391496545` | `15.758852775263` | `15.759531623541` (`T-340`) | $6.788482771 \times 10^{-4}$ | yes | pass |
| 271 | `16.945502780445282082292936982768` | `16.945502780446` | `16.947786891164` (`T-406`) | $2.284110718 \times 10^{-3}$ | yes | pass |
| 304 | `17.920671785175599647847750577941` | `17.920671785176` | `17.920944093341` (`T-369`) | $2.723081646 \times 10^{-4}$ | yes | pass |
| 306 | `17.962897893542098060521901419140` | `17.962897893543` | `17.962897960649` (`T-408`) | $6.710609077 \times 10^{-8}$ | yes | pass |
| 308 | `17.993248956823998909207508461226` | `17.993248956824` | `17.993415893337` (`T-409`) | $1.669365120 \times 10^{-4}$ | yes | pass |

Margins compare exact rationals; the ceilings are shown for reading only.
The complete sides are in `out/decisions.json`.

- **The gain at 306 is real, and it is a refinement.** The margin is $6.71 \times
  10^{-8}$, while the standing packing (`T-408`, Evan Daniel) carries $1.80 \times
  10^{-19}$ of padding, so the gain is $3.7 \times 10^{11}$ times anything that
  shrinking the standing packing could recover.
  The new packing pairs one to one with the standing one; no square moves more than
  $0.0083$ or turns more than $0.54^\circ$ (finding F4).

- **Your first-contact sentence reproduces.** The first-contact side in your
  `records.csv` equals this repository’s `devtools.contraction_margin` exactly at all
  six counts, and each new side is below it (F5).

- **Your “Current bound” column is rounded to nearest**, so at 232, 304, 306, and 308 it
  reads one unit in the twelfth place below the register’s upward ceiling.
  No bound depends on it (F3).

- **Not run here:** `verify.py` was read and not run, because this lane’s brief forbids
  running code from the source.
  Its totals of 1,548 squares, 211,381 pairs, and 6,192 wall inequalities equal the
  counts of this review (F9).

- **Your correction at 304 and your offer at 306 are recorded, not acted on.** The 304
  witness at the pinned commit is a valid packing, $8.17 \times 10^{-10}$ below the side
  you quote for samanyu1808’s; that packing is not in this repository’s record and was
  not examined (F11).

Credit, the dispositions at 304 and 306, the CC BY-SA 4.0 statement on the 304 layout,
and registration are the owner’s decisions and are listed under
[Questions for the Owner](#questions-for-the-owner).

## Claims by Status

*Decided* means decided by both exact routes of this review.
*Measured* means a maintained repository measurement that bears on credit or padding and
not on whether the packing is valid.
*Read only* means read in the issue or the source folder and not checked.

| Claim of issue #1277 | Status | Result |
| --- | --- | --- |
| Each witness is a packing of $n$ unit squares in the box of its side | decided | true at all six counts, two routes, 0 disagreements |
| Each stated bound is the side rounded up at 12 places | decided | true: each exact 12-place ceiling equals the issue’s value |
| Each side is below the current known-best bound | decided | true against the register’s verified upper bound on `main`, exact rationals |
| The “Current bound” column | decided | rounded to nearest; one unit low in the twelfth place at four counts (F3) |
| The “Decrease” column | decided | agrees with the exact margins at its 12 places |
| Each new side beats the previous packing contracted to first contact | measured | true: `within_margin: false` at all six (F5) |
| Derivations from earlier packings | measured in part | 306 is a refinement of the house; 304 and 308 pair one to one with theirs; 127, 232, and 271 do not (F6). Search programs not run |
| Sides match or trail Kaggle team scores | read only | sides without coordinates cannot be checked (F8) |
| Provenance and licences | read only | recorded as the source states them (F7) |
| `verify.py` checks all squares, pairs, and walls | read only | read, not run; its totals equal this review’s (F9) |
| GPT-6.3 Astra did the work | read only | as stated (F10) |
| Comment: the 304 packing ties samanyu1808’s public Kaggle packing of 15 December | read only | not checked; the side quoted for it is $8.17 \times 10^{-10}$ above this witness’s (F11) |

## Scope

**Read before the plan freeze:** the text of issue #1277 (`programs/issue-1277.json`, no
comments), `packing/campaign/result-import.md`, the `Witness/v2` schema,
`sqpack.witness`, the docstrings of `devtools.measure_identity` and
`devtools.contraction_margin`, the frontier headers of the six counts, and the reviews
of [#1243](review-2026-12-14-evand-1243-six-upper-bounds.md) and
[#1269 and #1270](review-2026-12-15-de-winter-1269-1270-n497-n592-n636.md) for the
report shape.

**Written and frozen before the source was cloned:** `r1277_exact.py`,
`r1277_selftest.py`, and the driver `r1277_run.py`, tested on synthetic input and on
this repository’s own house at 127.

**Read as data after the decisions:** the folder’s `README.md`, `REVIEW.md`,
`SHA256SUMS`, `verify.py`, `records.csv`, `credits/SOURCES.md`,
`credits/public-inputs.csv`, `methods/304/README.md`, `methods/306/Method.md`,
`priorcheck/README.md`, and the first line of each `certificates/N.cert`. Digests are in
`out/custody.json`.

**Read after the findings freeze:** the author’s comment of 08:04:11Z
(`programs/issue-1277-comments.json`), and the source’s commit log after the pin.

**Not read:** the rest of the folder, among it the search and replay programs under
`methods/`, `replay/`, `checkpoints/`, and `metric/`, the gallery, and the bodies of the
`.cert` files. **Not run:** anything from the source.

## Custody and Licences

- Source: `https://github.com/JoostdeWinter/square-packing`, cloned with `--no-checkout`
  outside this repository.
  The pinned commit, “Add packings for n = 127, 232, 271, 304, 306 and 308”, was
  authored and committed by Joost de Winter at 2026-12-16T07:09:22Z, 43 seconds before
  the issue was filed.
  The folder holds 148 files; all 147 entries of its `SHA256SUMS` match the extracted
  bytes.
- The source moved after the pin.
  Commit `3304698149e9a57634f2a26427b17673f7948b18` (2026-12-16T08:08:02Z, “Remove n =
  304 and n = 973, which tie earlier public packings”) changes 45 paths of the folder
  and deletes `under325_dec16/witnesses/n304.yaml` among them.
  At the later head `52aabe548c21d02b9b0641a447d71b437c7c0aca` the other five witnesses
  are the same Git blobs as at the pin.
  Only the pinned commit holds the 304 witness.
- The six witnesses were extracted with `git archive` and copied alone into an empty
  directory, so that route 1 validated them against this repository’s schema.
  The folder’s own `witness.schema.yaml` is byte-identical to it.
- The six files under `priorcheck/` are byte-identical to
  `packing/witnesses/known-best/n-NNN.yaml` on `main`, so the source compared against
  the same standing packings as this review.
- Licences as the source states them: the repository `LICENSE` is MIT, `Copyright (c)
  2026 Joost de Winter`. `credits/SOURCES.md` carries Evan Daniel’s MIT notice and this
  project’s licence for reused data, and says that adaptations of prvsiyan’s Kaggle
  compilation, “including the 303 donor excerpt and resulting 304 layout, retain CC
  BY-SA 4.0” (F7).

## The Claim, Re-Derived

A `Witness/v2` file of representation `center-basis` gives each square a rational centre
$c$ and a rational vector $u = (a, b)$. With $v = (-b, a)$, the square is
$\{c + \alpha u + \beta v : \lvert \alpha \rvert,
\lvert \beta \rvert \le 1/2\}$. The bound $s(n) \le S$ follows from four hypotheses,
each decided exactly:

- **H1 (count):** the file states $n$ and holds exactly $n$ records, with rational
  scalars and unit `square_size`.
- **H2 (unit squares):** $a^2 + b^2 = 1$ for every record, so every corner is rational
  and every square has side 1.
- **H3 (containment):** all $4n$ corners lie in $[0, S]^2$.
- **H4 (disjoint interiors):** for every pair, the largest gap between the two squares
  over their four edge directions is at least 0. For two convex polygons the edge
  normals are the only candidate separating axes, so this is exact.

Route 2 decides H4 a second time by clipping one square against the other and requiring
zero intersection area.
It skips the projection only for pairs whose centres are 2 or more apart, which are at
least $2 - \sqrt{2}$ apart as sets.

## What This Review Decided With Its Own Programs

Both routes accept all six files, with zero failures and zero disagreements between
route 2’s two pair deciders.
The routes agree exactly on the side, the pair count, the least wall clearance, and the
least pair gap at every count (`out/summary.json`).

| $n$ | Pairs | Projected / clipped (route 2) | Tilted squares | Least wall clearance | Least pair gap (0-based pair) | Touching pairs |
| ---: | ---: | --- | ---: | ---: | --- | ---: |
| 127 | 8,001 | 457 / 169 | 74 | $0$ | $6.510 \times 10^{-76}$ (26, 33) | 0 |
| 232 | 26,796 | 872 / 185 | 76 | $5.000 \times 10^{-76}$ | $1.327 \times 10^{-76}$ (64, 68) | 0 |
| 271 | 36,585 | 1,031 / 298 | 108 | $0$ | $5.686 \times 10^{-76}$ (16, 23) | 0 |
| 304 | 46,056 | 1,181 / 358 | 176 | $0$ | $4.278 \times 10^{-76}$ (65, 66) | 0 |
| 306 | 46,665 | 1,189 / 310 | 126 | $0$ | $7.582 \times 10^{-76}$ (58, 64) | 0 |
| 308 | 47,278 | 1,190 / 353 | 135 | $0$ | $9.846 \times 10^{-76}$ (35, 36) | 0 |

Every side is a terminating decimal of 75 places, and every packing is padded by about
$10^{-75}$ (F1). Read against the frontier headers on `main`, each side exceeds the
verified lower bound at its count, and none is below the verified upper bound one count
down, so no neighbouring case moves.

## Controls

Before the checker freeze, `r1277_selftest.py` passed 8 of 8 synthetic tests, among them
300 random rational pairs at contact and $10^{-30}$ either side of it (98 overlapping,
94 touching, 108 apart) with no disagreement between the two pair deciders.

On the six witnesses, 42 of 42 controls came out as planned on both routes
(`out/controls.json`):

| Control | Mutation, at each of the six counts | Route 1 and route 2 |
| --- | --- | --- |
| `K1a` | Tightest pair closed to exact contact | both accept, one touching pair |
| `K1b` | Tightest pair moved $10^{-30}$ past contact | both refuse, naming the pair |
| `K2a` | Side lowered to the largest corner coordinate | both accept |
| `K2b` | Side lowered $10^{-30}$ further | both refuse on the walls |
| `K3a` | Last record dropped, $n$ unchanged | both refuse (route 1 at `load_witness`) |
| `K3b` | Last record overwritten with a copy of the first | both refuse on the overlap |
| `K4` | Basis of one tilted square scaled by $1 + 10^{-30}$ | both refuse as not a unit square |

## The Source’s Checker, Read

`verify.py` (4,478 bytes, SHA-256 `781b1b27…`) was read after the decisions and not run.
For each count it checks a `certificates/N.cert` file through two modules of its own
(`cornercheck.check` and `verification.projections.verify`), requires $0 < L <$ first
contact $\le$ prior side, and requires the `Witness/v2` file to equal, byte for byte,
its own conversion of the `.cert` file.
This review decided the `Witness/v2` files directly and confirmed only that each `.cert`
header states the same $n$ and the same exact side.
Because the source’s checker did not run here, the confirmation this review supplies is
an independent re-implementation, not a reproduction with the producer’s code.

## Against the Register

Facts for the import; this review touches no register, frontier, or witness file.

**Option D contraction margin (`devtools.contraction_margin`).** Each standing house was
contracted to first contact and the new side compared with the result, exact side
against exact side:

| $n$ | Standing house | House margin | Gain $R - S$ | Gain / margin | `within_margin` | Routes |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 127 | `T-341` | $1.180079 \times 10^{-19}$ | $2.589462 \times 10^{-3}$ | $2.19 \times 10^{16}$ | `false` | both routes |
| 232 | `T-340` | `0` | $6.788483 \times 10^{-4}$ | — | `false` | both routes |
| 271 | `T-406` | $1.694779 \times 10^{-19}$ | $2.284111 \times 10^{-3}$ | $1.35 \times 10^{16}$ | `false` | both routes |
| 304 | `T-369` | `0` | $2.723082 \times 10^{-4}$ | — | `false` | both routes |
| 306 | `T-408` | $1.796290 \times 10^{-19}$ | $6.710609 \times 10^{-8}$ | $3.74 \times 10^{11}$ | `false` | both routes |
| 308 | `T-409` | $1.799342 \times 10^{-19}$ | $1.669365 \times 10^{-4}$ | $9.28 \times 10^{14}$ | `false` | both routes |

**Arrangement identity (`devtools.measure_identity`, `out/identity-nNNN.json`).** Each
new packing was measured against the standing house witness, by nearest centre under the
box’s eight symmetries and by optimal assignment:

| $n$ | Against the house | One to one | Moved $> 0.1$ / $> 0.01$ | Largest move | Largest turn | Turned $> 1^\circ$ | Shared tilts ($\le 10^{-4\circ}$) |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: |
| 127 | `T-341` (de Winter’s packing, regularized here) | no | 67 / 70 | 1.054 | $36.88^\circ$ | 68 | 0 |
| 232 | `T-340` (de Winter’s certificate after Kodaj and JoeGun) | no | 31 / 68 | 0.960 | $30.71^\circ$ | 50 | 0 |
| 271 | `T-406` (Daniel) | no | 58 / 104 | 1.168 | $25.64^\circ$ | 25 | 0 |
| 304 | `T-369` (de Winter’s enclosure of Daniel’s `T-273` packing) | yes | 22 / 86 | 0.772 | $23.71^\circ$ | 6 | 0 |
| 306 | `T-408` (Daniel) | yes | 0 / 0 | 0.0083 | $0.538^\circ$ | 0 | 13 |
| 308 | `T-409` (Daniel) | yes | 10 / 135 | 0.193 | $19.14^\circ$ | 119 | 0 |

These measurements agree with the derivations the issue states: a rebuilt band at 127, a
turned block at 232, a new pinwheel core at 271, a 17-square exchange at 304 (22 squares
moved beyond a tenth), a local refinement at 306, and at 308 a pinwheel whose centres
stay near Evan Daniel’s while 119 squares turn by more than a degree.
None of the six is a copy of its house: the least change is at 306, where 21 squares
move beyond $10^{-3}$.

## Trust Boundaries

- **Route 1** trusts `sqpack.witness`, its schema validation, and GMP rationals.
  It is the verifier that decides this repository’s own witnesses.
- **Route 2** trusts CPython 3.14.7’s integers and `fractions.Fraction`, PyYAML for
  reading the text, and `r1277_exact.py` (about 400 lines), tested by 8 synthetic
  self-tests and the 42 controls.
  Its two pair deciders share the corners and nothing else.
- **Between the routes:** no code.
  Both read the same file through PyYAML.
- **With the source:** no code, and none of the source’s programs ran.
  `r1277_exact.py` was frozen before the source was cloned.
- **The measurements** (`contraction_margin`, `measure_identity`) are maintained tools
  of this repository and decide nothing about validity.
- **System family:** the issue names GPT-6.3 Astra as the producer; this lane is Claude.

## Findings

All eleven findings are graded **note**; none is blocking, major, or minor.

- **F1 (note, geometry):** Every witness is a terminating decimal of 75 places with no
  touching pair. Least pair gaps lie between $1.3 \times 10^{-76}$ and $9.9 \times
  10^{-76}$; five witnesses touch a wall exactly and 232 clears its nearest wall by $5
  \times 10^{-76}$.
- **F2 (note, bounds):** Each 12-place ceiling equals the issue’s value, and each exact
  side is strictly below the register’s verified upper bound, which equals the side of
  the standing house witness at every count.
- **F3 (note, the issue’s table):** The “Current bound” column is rounded to nearest.
  At 232, 304, 306, and 308 it is one unit in the twelfth place below the register’s
  upward ceiling (`15.759531623541`, `17.920944093341`, `17.962897960649`,
  `17.993415893337`). The “Decrease” column agrees with the exact margins.
- **F4 (note, 306):** The exact margin is $6.710609077974 \times 10^{-8}$. The house
  `T-408` contracts by $1.796290 \times 10^{-19}$ to first contact, so the new side is
  below the contracted house by the same $6.71 \times 10^{-8}$ and `within_margin` is
  `false`: under the owner’s option D this is a new result and not a restatement.
  It is also a refinement of the house.
  Nearest centres pair one to one, the largest move is $0.00827$, the largest turn
  $0.538^\circ$, 21 squares move beyond $10^{-3}$, and 13 tilt angles are shared within
  $10^{-4}$ degrees. Here 126 squares are turned at all, against 110 in the house.
  `methods/306/Method.md` describes it the same way: two angles of Evan Daniel’s witness
  changed, then a global fit, which moved two contacts.
- **F5 (note, first contact):** The source’s first-contact side of each house
  (`prior_first_contact_fraction` in `records.csv`) equals
  `devtools.contraction_margin`’s contracted side exactly at all six counts, and every
  new side is below it.
  The houses at 232 and 304 are already at contact.
- **F6 (note, identity):** Against the standing houses, 127, 232, and 271 pair one to
  one under no symmetry; 304, 306, and 308 pair one to one, with 22, 0, and 10 squares
  moved beyond a tenth.
- **F7 (note, provenance and licences):** Recorded as the source states them.
  `credits/SOURCES.md` asks that GPT 6.3 Astra be credited for the new search,
  rearrangements, and certificates, and lists the earlier work the issue lists.
  It says the 303 donor excerpt from prvsiyan’s compilation and the resulting 304 layout
  retain CC BY-SA 4.0; `methods/304/README.md` says the same of the modified packing
  coordinates and records Apache 2.0 for an earlier version of avazaku’s notebook.
  That note also describes a construction from Evan Daniel’s 304 alone, which reached a
  numerical side of `17.920671786656836`, $1.5 \times 10^{-9}$ above the certified one.
- **F8 (note, Kaggle):** The leaderboard comparison is of sides only.
  That 127, 232, and 308 match the best team scores to $3 \times 10^{-14}$, and that
  teams report smaller sides at 271, 304, and 306, was read and cannot be checked
  without coordinates.
- **F9 (note, the source’s checker):** `verify.py` was read and not run.
  Its stated totals equal this review’s counts, and each `.cert` header states the same
  $n$ and exact side as its witness.
- **F10 (note, AI disclosure):** The issue says GPT-6.3 Astra did the work, and the
  source asks that the credit name it.
  This review ran on Claude with no shared code.
- **F11 (note, the author’s comment):** Fifty-four minutes after filing, the author
  wrote that the 304 packing ties one published by samanyu1808 in a Kaggle notebook on
  15 December 2026 at 18:11 UTC, side `17.920671785993`, listed in goodpjw2008’s dataset
  from version 179. He asks that 304 be credited to samanyu1808 and removed from the
  request, and offers to drop 306 because its gain is small.
  What this review can say: the 304 witness at the pin is valid, its exact side is
  $8.17 \times 10^{-10}$ below the quoted Kaggle side, and it pairs one to one with the
  house `T-369` (F6). Whether it is the same arrangement as samanyu1808’s was not
  measured, since that packing is not in the record and no Kaggle file was fetched.
  The comment does not withdraw 306; it leaves the choice to the project.
  This finding postdates `frozen/findings.txt`, which is unchanged.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
These are observations for the import lane, which records the fields; none is a
decision.

- **Confirmation:** each bound is independently re-implemented and decided exactly on
  two routes that share no code with the producer, by a reviewer of a different AI
  system family. The producer’s checker has not been replayed, and this is not a human
  oversight record.
- **Novelty against the record:** all six are below the register and below their houses
  at first contact. By the identity measurement, 127, 232, and 271 are new arrangements
  against their houses; 304 and 308 keep the house’s centre pattern with 22 and 10
  squares displaced beyond a tenth; 306 is a refinement.
- **Magnitudes, with precedents on `main`:** the gains at 127 and 271 ($2.6 \times
  10^{-3}$, $2.3 \times 10^{-3}$) are of the size of `T-409`’s at 308; those at 232,
  304, and 308 ($1.7$ to $6.8 \times 10^{-4}$) of the size of `T-408`’s at 306. The gain
  at 306 ($6.7 \times 10^{-8}$) is smaller than `T-352`’s $7.71 \times 10^{-6}$ at 271,
  which its review placed on the boundary of two scores.
- **Credit** is the owner’s (questions 1 to 5).

## Things That Did Not Go to Plan

- **A wrong expectation in the frozen plan.** `controls-plan.json` says self-test `S1`,
  four squares in a box of side 2, has four touching pairs.
  It has six: the two diagonal pairs meet at the centre.
  The self-test was corrected before the checker freeze; the plan stays as frozen.
- **A comparison bug in the frozen driver.** `r1277_run.py` compared route 1’s exact
  side with a truncated decimal of route 2’s, and so wrote `routes_agree_on_side: false`
  in `out/decisions.json` at all six counts.
  `r1277_summary.py`, written after the freeze, compares the fractions: the routes agree
  on side, pair count, wall clearance, and least gap at all six.
  The frozen driver and its receipt are unchanged.
- **`K4` on route 2.** The mutant with a non-unit basis is refused on shape, and route 2
  also reports disagreements between its pair deciders there, since both assume unit
  squares. The refusal does not rest on them.
- **Two contraction receipts postdate the findings freeze.** The houses at 232 and 304
  have denominators of more than 570 and 730 digits, so the lane first measured them
  with `--no-routes`, which keeps the exact wall and pair checks, and froze those
  receipts. The measurement with both maintained routes then finished, in 176 and 300
  CPU-seconds, with the same contracted side, binding pair, and gain.
  Both pairs of receipts are retained, and `frozen/findings.txt` still lists the
  two-route decision at these counts as not checked.
- **Isolated mode.** `python -I -m devtools…` does not find the module, since `-I` drops
  the working directory.
  The two measurements ran through a four-line wrapper that puts `packing/` on the path.

## Questions for the Owner

The first two follow the author’s comment (F11); this review decides neither.

1. **Disposition at 304.** The author asks that 304 be removed from the request and
   credited to samanyu1808, whose public Kaggle packing of 15 December is quoted at a
   side $8.17 \times 10^{-10}$ above this witness’s. Is the 304 bound recorded, from
   which packing, and to whom is it credited?
   The pinned commit still holds the verified witness; samanyu1808’s packing would need
   its own retention and validation.
2. **Disposition at 306.** The author offers to drop 306 “if that is simpler”.
   The bound holds and is a new result under option D (F4). Is it recorded?
3. **Credit at 306.** The packing is a one-to-one refinement of `T-408` (Evan Daniel),
   $6.71 \times 10^{-8}$ below it and below it at first contact.
   Option D makes it a new result.
   Who is credited, and how is Evan Daniel’s packing recorded in it?
4. **Credit at 304 and 308.** Both pair one to one with houses that are Evan Daniel’s
   packings, with 22 and 10 squares moved beyond a tenth.
   Are they recorded as new arrangements or as refinements?
5. **The credit the source asks for.** The source asks that GPT 6.3 Astra be credited
   for the search and certificates; the issue was filed by Joost de Winter.
   How is the finder recorded?
6. **CC BY-SA 4.0 at 304.** The source says the 304 layout retains CC BY-SA 4.0 because
   a 17-square patch was taken from avazaku’s 303 through prvsiyan’s compilation.
   Can this repository retain and publish that witness under its own licence?
   The source also reports a route from Evan Daniel’s 304 alone, to a numerical side
   $1.5 \times 10^{-9}$ larger, for which it supplies no certificate.
7. **Registration and significance** at whichever counts are recorded.

## Questions for the Author

1. Is the “Current bound” column meant as rounded to nearest?
   The register prints upward ceilings, so four rows differ by one unit in the twelfth
   place.
2. At 304, do you hold an exact certificate of the shorter construction from Evan
   Daniel’s 304 alone, and what side does it reach?

## What Could Not Be Checked

- The search methods and replays under `methods/` and `replay/`: not run.
- The relation of the 304 packing to avazaku’s 303 and prvsiyan’s compilation: neither
  is in this repository’s record, and no Kaggle file was fetched.
- Every Kaggle figure (F8), and samanyu1808’s 304 packing and its publication time
  (F11).
- The bodies of the six `.cert` files, and `verify.py` as a running program.
- Local optimality: none is claimed, and none was examined.
- Earlier registered packings at these counts other than the standing houses: the
  identity measurement ran against the house alone.

## Verdict

**All six upper bounds hold.** Each of `n127.yaml`, `n232.yaml`, `n271.yaml`,
`n304.yaml`, `n306.yaml`, and `n308.yaml` at the pinned commit is decided to be a
packing of $n$ unit squares at its stated side, by `sqpack.witness.exact_verify` and by
an independent exact checker; each 12-place ceiling equals the issue’s value; each exact
side is below the register on `main` and below the standing house at first contact.
The gain at 306, $6.71 \times 10^{-8}$, is real and is a refinement of `T-408`. The
author has since asked that 304 be removed from the request and offered to drop 306;
those dispositions are the owner’s (F11).

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python3`) with `-I -B`, on a
four-core host.

| Program or step | Output | Wall / CPU |
| --- | --- | ---: |
| `r1277_selftest.py` | `SELFTEST 8/8` | under 1 s |
| `r1277_run.py` (two routes on six files, 42 controls) | `DECISIONS 6/6 accepted by both routes`, `CONTROLS 42/42 unexpected=[]` | 300 s / 271 s |
| `devtools.contraction_margin`, both routes, at six counts | six receipts, all `within_margin: false`, `routes_accept: true` | 569 CPU-s |
| `devtools.contraction_margin --no-routes` at 232 and 304 | two receipts, both `within_margin: false` | 23 CPU-s |
| `devtools.measure_identity` at six counts | six receipts | under 60 s |
| `r1277_summary.py` | route agreement and first-contact equality true at all six; `SHA256SUMS 147 of 147 match` | 1 s |

Deciding compute came to about 16 CPU-minutes, against the owner’s cap of 40 CPU-hours
an item.

## Relation to the Import

This review modifies no register, frontier, witness, atlas, or changelog record, and
registers nothing. The receipts `out/identity-n{127,232,271,304,306,308}.json` and
`out/contraction-n*.json` are ready for an import lane to reuse.
The witnesses to retain, for the counts the owner registers, are the files at the pinned
commit with the digests above; the 304 witness exists at that commit only.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
