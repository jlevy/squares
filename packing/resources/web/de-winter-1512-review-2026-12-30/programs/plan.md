# Plan of the Stage 4 Review of Issue 1512, Frozen Before the Long Runs

**Lane:** `lane-r1512`, bead `think-jxhi`, 30 December 2026 UTC. **Subject:** issue 1512
of `jlevy/squares` by `JoostdeWinter`, filed 2026-12-30T08:32:33Z, with no comment and
no label when read, as stored beside this file (`issue-1512.json`,
`issue-1512-comments.json`). **Source:** `JoostdeWinter/square-packing` at
`7577cdc91669bc8c8fbb7403019f7b5c915b40e2`, folder `s720_proof`.

**Claims.**

1. $s(720) = 27$, so $s(n) = 27$ for $720 \le n \le 729$: a measure of total mass
   $445301986169899/618475290624$ on the open square of side 27 gives every closed unit
   square in it at least 1, decided by `verify.c`.
2. With issues 1490, 1496, 1498 and asa.jp’s result in issue 1450, $s(k^2 - 9) = k$ for
   every $k \ge 27$.
3. Every packing of 720 unit squares in a square of side 27 contains a chain of 27
   unturned squares from one wall to the opposite wall, each sharing part of an edge
   with the next; from 725 squares, in both directions (`CHAINS.md`).
4. A packing in a rectangle with whole-number sides that leaves at most two units of
   area empty has no turned square (`ALIGNMENT.md`); for a side above 27 the proof uses
   asa.jp’s covering theorem.

## What Was Read Before This Plan

- The issue, as data.
- On `main` at `57f524a7e9`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the first part of the review of issue 1424 and
  its packet’s README, plan, controls plan and two shims; the entries of issues 1450,
  1490, 1496, 1498 and 1501 in `result-requests.yaml`; which register entries name a
  count from 720 to 729.
- Of the source at the pin: `README.md`, `Changes.md`, `replay.py`, `verify.c` (read
  once, not yet audited), `replay.log` and `scalar.log`, `SHA256SUMS`, and the diffs of
  `verify.c` against the three sibling checkers of the same repository and against
  asa.jp’s `verify_exact.c`.
- Not yet read: `rigorous/CORE-PROOF.md`, the four files under `extend/`, `CHAINS.md`,
  `ALIGNMENT.md`, `LONG.md`, `Upright.md`, `Side-27.pdf`, the six short Python programs
  and their logs, `audit/`, `rectangle/`, and the table `side27.txt` as data.
- Not read and not to be read before the findings are frozen: any review of issue 1512
  (none exists on `main` or in an open pull request at this time).

## First Finding, Which Shapes the Plan

**`verify.c` (644 lines, SHA-256 `37d5802a…dca9`) is not a checker that `main` has
audited.** Against the checker the review of issue 1405 audited (asa.jp’s
`exact/verify_exact.c`, `b6b4fd2e…6efc`, 381 lines) `diff` reports 547 changed lines.
Against the checkers of issues 1496 (`d14e0de2…2e3a`) and of the side-40 folder it
differs in three places, all in the header comment and in `main`: the usage line, the
side guard and the deficit guard.
Against the checker of issue 1498 it differs in the same places and by that file’s
optional guided search and credit line.
Issues 1490, 1496 and 1498 are registered at `V0/C0` with nothing audited or run.
So this checker is read here in full, every line, and the reading serves the three
sibling files to the extent their bytes agree.

## What Must Hold

- **B1, identity.** The pin resolves; every file of the folder has the digest
  `SHA256SUMS` gives; `replay.py` pins the table and the checker by the same digests.
- **B2, the table is a measure.** Header `FINITE 27 24 4294967296`; 324 rows of 324 cell
  densities and 13 rows of 324 line densities, non-negative integers in the range the
  loader allows; the quarter is symmetric about its diagonal; reflection in both
  midlines and exchange of coordinates give the full measure.
  The lines charged are $x = j$ and $y = j$ for $1 \le j \le 26$, inside the open board.
  Side 27 is odd, so no integer line lies on a midline and every stored segment unfolds
  eight times.
- **B3, the mass.** Exactly $445301986169899/618475290624$, below 720 by
  $223079381/618475290624$, by this lane’s reading of the table, by `replay.py`’s and by
  the C loader’s.
- **B4, the lemma.** From a packing of 720 unit squares in a square of side $\ell < 27$
  to 720 pairwise disjoint closed unit squares strictly inside the open board, and from
  there to $720 \le \mu(D) < 720$. The points: closed squares disjoint, so segments are
  not counted twice; the measure finite and non-negative; the coverage statement needed
  is for every closed unit square strictly inside the open board, upright ones included,
  or else the squares are turned a little first.
- **B5, the upright limit.** The checker decides positive tilts.
  A closed upright square has on a line through one of its edges the whole edge, and a
  square turned a little has less there.
  Which of the two statements the proof needs, which the checker gives, and how the
  limit is taken must agree.
- **B6, symmetry reduction and roots.** The start boxes, 14 columns by 14 rows of
  $24 \times 24$ cells by 27 intervals of $u = \tan(\theta/2)$, cover every position of
  the bounding-box corner with the centre in one quarter and every tilt in $(0°, 45°]$;
  the measure has the symmetries used.
- **B7, a bound is a bound.** For every box the search accepts, the number is at most
  the infimum of $\mu(Q) - 1$ over the box:
  - **B7a** the area value at the reference point (`prepare`, `edge`, `sharp`);
  - **B7b** its first-order terms and the variation `V`, in particular the new
    `crossings` estimate with its `jump` tables at seven paddings, and `sharp` for the
    first interval of tilts;
  - **B7c** the line part: `first_order` with `addend`, and `lines_small` with
    `pairmin`;
  - **B7d** rounding: each rounding lowers the bound or is covered by `SLACK` $= 2^{20}$
    ticks, re-derived for the mesh of $1/24$;
  - **B7e** overflow at 648 cells per side and entries up to $2^{36}$: every narrowing
    conversion traps or is shown to fit, including the 32-bit `unsigned` arithmetic of
    `crossings` and the packed `pairs` words;
  - **B7f** the vector path and the scalar path of `crossings` each bound the same
    quantity; the vector path gathers with 32-bit indices and masks its last lanes.
- **B8, the search covers.** `outside` removes only boxes with no admissible square;
  `halve` covers its parent; an unresolved box ends the run in `REJECTED`; `Q24_BUDGET`
  can only reject; a partial column range prints no claim.
- **B9, the runs.** `replay.py --threads 1`, unmodified, here: the vector path with
  274,908,440 bounds, 138,705,365 accepted boxes and least bound 4,332; `--scalar` with
  293,439,574 bounds and least bound 1,787; no open box; column counts equal to
  `replay.log` and `scalar.log`.
- **B10, the record.** No standing side below 27 at 720 to 729 and no registered lower
  bound at or above 27 at 720; what `main` already holds at 721 and 722.
- **B11, the chain statement.** Each step of `CHAINS.md` follows; each computed fact it
  uses is recomputed here; each earlier result it uses is named with its rung on `main`.
- **B12, the alignment statement.** The same for `ALIGNMENT.md`, with what is taken from
  asa.jp’s C9 covering theorem (issue 1450) said separately, since that part is only as
  strong as an entry at `V0/C0`.
- **B13, the family statement.** Which side comes from which issue, and each one’s rung
  on `main`. Not reviewed again here.

## Order of Work

1. This plan and the controls plan are committed before any long run starts.
2. The table is read as data with the 1424 packet’s evaluator, unchanged
   (`r1424_spot.py`, `r1424_limit.py`): shape, mass, every upright square, the limit of
   small tilt on the mesh, and exact squares at points.
3. The two complete runs are started on one core, from a copy of the folder written out
   of Git, with an empty environment and no network interface.
4. While they run: `CORE-PROOF.md` and `extend/` are read against `verify.c`, line by
   line; then `CHAINS.md`, `ALIGNMENT.md`, `LONG.md`, `Upright.md` and the short
   programs.
5. Controls E2 to E9. Controls that depend on the checker’s structure are fixed after
   the reading and labelled so.
6. Findings are frozen by digest before the review document is finished.

## Handling

The source is untrusted: cloned without checkout into a fresh directory, files written
out of Git, Python with `-I`, compiled code run with an empty environment in a network
namespace with no interface, each program read before it is compiled or run.
No file of the source is kept in this packet apart from short diffs that define the
mutated copies.

## Limits

15 CPU-hours for the lane; one core for a long run.
No registry, campaign or release record is changed.
No rung is proposed and no owner question is decided.

## Disclosure

The reviewer is Claude, run as a review lane.
The issue says GPT-6.3 Astra did the work under the reporter’s direction and that Claude
Opus 5.6 repeated the full check, read the two hand arguments and tested the weights
with a separate program: the second is of this reviewer’s family, so its reading of
`CHAINS.md` and `ALIGNMENT.md` is not counted here as independent of this one.
The checker descends from asa.jp’s, whose author by the review of issue 1399 and whose
auditor in the review of issue 1405 are of this reviewer’s family as well.
