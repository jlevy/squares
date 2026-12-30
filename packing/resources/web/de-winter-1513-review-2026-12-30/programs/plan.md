# Plan of the Stage 4 Review of Issue 1513, Frozen Before Any Program Was Run

**Lane:** `lane-r1513`, bead `think-o5i2`, 30 December 2026 UTC. **Subject:** issue 1513
of `jlevy/squares` by `JoostdeWinter`, filed 2026-12-30T08:33:39Z, with no comment and no
label when read, as stored beside this file (`issue-1513.json`,
`issue-1513-comments.json`). **Source:** `JoostdeWinter/square-packing` at
`7577cdc91669bc8c8fbb7403019f7b5c915b40e2`, folder `five_and_a_half_dec30`.

**Claims.**

- **A, capacity.** For every integer $7 \le k \le 31$, a square of side
  $\sqrt{k^2 + 13/2}$ holds exactly $k^2$ unit squares.
- **B, empty area.** For $7 \le k \le 31$ and $k \le L < k + 1$, if $n > k^2$ unit
  squares fit at side $L$ then $L^2 - n > 11/2$; that is, for each of the 950 nonsquares
  $49 < n < 1024$, $s(n) = \lceil\sqrt n\rceil$ or $s(n)^2 > n + 11/2$.
- **C, bounds.** 21 new weight tables (11 area, 10 periodic) raise the reported lower
  bound on $s(n)$ at the 26 counts of `improvements.csv`.

## What Was Read Before This Plan

This plan is not blind to the source.
It was written after reading, as data and without running any of it:

- the issue; the folder's `README.md`, `PROOF.md`, `check.py`, `proofcheck.py`,
  `capacity.py`, `check50.py`, `ledger.py`, `compare.py`, the four small CSV tables;
- every line of the area engine as compiled (`engine/accelerated/check.cpp`,
  `engine/smallhigh/speedup/split.cpp`, `engine/accelerated/spatial.h`, `group.h`),
  `engine/ref/upstream/geometry.py`, `engine/ref/ARITHMETIC.md`, `NOTES.md`,
  `TRANSLATIONS.md`, `INHERIT.md`, and the difference between `engine/ref/quick.cpp` and
  `split.cpp`;
- the periodic engine's `verify.py`, `PROOF.md`, `INTEGER.md` and `src/check.cpp`, the
  last once through.

On `main` at `57f524a7e9` it read the request records of issues 1434 and 1501, register
entries T-591 and T-592 with the list of entries tied to issues 1290, 1325, 1344, 1461,
1494 and 1501, the 1501 triage packet's `checker-diffs.txt` and `record_1501.py`, the
1290 review's statement of what it read, and the layout of the 1424 review packet.
It did not read draft pull request 1509 (another lane's review of issue 1434) or any
other open branch, and it had seen no log, no output and no table of the folder beyond
the file names and sizes.

## What Must Hold

- **B1, identity.** The commit resolves; the folder's `SHA256SUMS` holds; the 21 files of
  `update-files.csv` exist. The engine is compared file by file with the copies of issue
  1290 (`9547af04`, `lower_bounds_dec16`) and issue 1461 (`d195a287`,
  `lower_bounds_dec26_walls`), and each difference is listed.
- **B2, an area table is a measure.** Header, knots increasing from 0 to $V$ and
  reflected, widths at most 1, non-negative integer densities, the folded index rule of
  `PROOF.md`. Total $M = \sum d_{ij} w_i w_j / (D S^2) < n$, exactly, by a program of
  this lane that imports nothing of the source.
- **B3, a periodic table is a measure.** Knots and line heights reflected, non-negative
  cell and line densities; the period identities of the periodic `PROOF.md`, Section 2,
  hold for the depth $c$; $C$, $S$, $P$ exact; $C + 2jS + j^2P < n$ at each used $j$.
- **B4, coverage.** Every closed unit square in the board has mass at least 1 (area) or at
  least $T$ (periodic). The decision is the author's engine; this lane states what the
  engine proves, every hypothesis it takes from its Python driver, the rounding direction
  of every quantity it read, and the input validation.
- **B5, the reductions.** Centre in one quadrant, angle in $[0, \pi/4]$; the 84 angle
  roots and their trisection cover $\tan(\theta/2) \in [0, \sqrt2 - 1]$; the centre
  windows (one below side 22, four at and above) cover the quadrant and each window holds
  every cell a square centred in it can meet.
- **B6, table to bound.** Strict $s(n) > L$ for an area table (compactness); weak
  $s(n) \ge L_0 + j$ for a periodic table with line weights (dilation), and the periodic
  extension lemma.
- **B7, the deductions.** For each $k$ and each nonsquare $n$ in row $k$: the cited side
  $B$ has $B^2 > n + 11/2$ or the cited exact value is $k + 1$; the border step and
  monotonicity are applied in the right direction; `family.csv` covers all 950 counts.
- **B8, dependencies.** Each cited earlier result is found on `main` with its entry and
  rung, or is found absent. The verdict for each $k$ says which.
- **B9, the 26 bounds.** Each is recomputed from its table; each is compared with the
  largest registered lower bound on `main` at its count, with entry and rung, with and
  without T-591 and T-592 and the other reported entries.

## Programs (This Lane's, Exact Arithmetic, Importing Nothing of the Source)

- `r1513_tables.py`: B2, B3, B7 and the arithmetic of B9. Reads the tables and CSVs as
  data.
- `r1513_poses.py`: an exact evaluator of the mass of a table in a tilted unit square
  (rational directions, exact polygon clipping; line weights by exact chords), used on
  sampled and searched poses of all 21 new tables. A sample is a diagnostic: it can refute
  B4 and cannot prove it.
- `r1513_register.py`: B8 and B9 against `packing/frontier/results.yaml` and the case
  records, after `record_1501.py` of the 1501 packet, whose reading of the record it
  repeats, with a verified-only lane added.
- `r1513_clip.py` with `r1513_shim.cpp`: the engine's cell-clipping and enclosure
  functions, included unchanged, against exact areas on random cells, centres and angle
  bins.
- `r1513_run.sh`: one run of the source's programs with an empty environment, no network
  namespace, a CPU cap, and at most two threads.

## Controls (Details in `controls-plan.json`)

- **E0** the author's `check.py` (audit) and `tests.py`, then `--mode update --threads 2
  --trap`; counts compared with `logs/` and with `README.md`.
- **E1** damaged tables, each refused by the checker that accepted the original: densities
  scaled by 999/1000 on one area table per window layout and one periodic table; one cell
  zeroed in the interior and one at a wall; a table whose total is at or above $n$; a
  header whose side disagrees with the knots; the threshold $T$ raised on a periodic table.
- **E2** planted errors in the checker, each judged by `r1513_clip.py` or by E1's damaged
  tables: the error allowance of the supporting planes removed; a ceiling turned to a floor
  in the octagon integral; the two-triangle minimum turned to a maximum; the enclosure test
  widened; the pass threshold lowered; an angle root dropped in the driver.
- **E3** the exact evaluator against the engine: at sampled poses of accepted roots the
  exact mass is at least 1.

## Limits

15 CPU-hours for the lane; one core for long runs except E0 at two threads.
No campaign, register or release record is changed.
Owner questions are stated and not decided.

## Disclosure

The reviewer is an AI system of the same family as the model the issue names as having
repeated the author's check. The lane ran no program of the source before this plan and
its controls were committed.
