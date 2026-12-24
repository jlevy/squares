# Plan of the Stage 4 Review of Issue 1416, Frozen Before the Source Was Opened

**Lane:** `lane-r1416`, bead `think-6mvt`, 24 December 2026 UTC. **Subject:** issue 1416
of `jlevy/squares` by `JoostdeWinter`, filed 2026-12-24T08:14:43Z, with no comment and
no label when read, as stored beside this file (`issue-1416.json`,
`issue-1416-comments.json`). **Claim:** $s(476) = 22$, the case $k = 22$ of
$s(k^2 - 8) = k$, by a finite table in asa.jp’s format on the open board of side 22 with
total weight 475.98950 and every closed unit square at least 1, checked by the exact C
checker of `asa20261224/squares-k2-minus-8` at commit `c393827`, said to be byte for
byte the same file.

## What Was Read Before This Plan

- The issue, as data.
- On `main` at `9fc6518c30`: the review of issue 1405 (the audit of this checker) and
  its packet, the review of issue 1399 with its replay addendum and its packet, and the
  register.
- Not read: any file of `JoostdeWinter/square-packing`. The folder `s476_proof` has not
  been cloned or opened by this lane.
- Read by the two earlier lanes and so known to this one through their reviews: asa.jp’s
  `PROOF.md` and `exact/verify_exact.c` at the pin, in full.
  This lane is blind to the table, to the logs, to the folder’s own `PROOF.md`, to
  `run.py` and to the Lean data, and it is not blind to the checker.

## What Must Hold (Written Blind)

For the claim to be proved by the route the issue describes, all of these must hold.

- **B1, identity.** The folder resolves at a commit of the public repository.
  `original/certificates/cover_k22.txt` has SHA-256 `55854bd3…78ed`.
  `original/certificates/verify_exact.c` has SHA-256 `b6b4fd2e…6efc` and equals, byte
  for byte, `exact/verify_exact.c` of `asa20261224/squares-k2-minus-8` at
  `c393827610a703c1f017c534c4a9905e49971070`, the file the 1405 lane read in full.
- **B2, the table.** Header `FINITE 22 12 4294967296`; a quarter table of
  $132 \times 132$ cell densities, symmetric in the diagonal; 11 rows of 132 line
  densities (the lines 1 to 11, the eleventh being the middle line, counted once); every
  entry an integer from 0 to $2^{35}$.
- **B3, the mass.** The exact mass $M$, a whole number of units of $1/(144 \cdot
  2^{32})$, is below 476 and rounds to 475.98950; $484 - M$ lies strictly between 8 and
  9, so the checker’s rule gives $c = 8$ and $n = 476$.
- **B4, the covering inequality.** Every closed unit square inside the open square of
  side 22 has measure at least 1, at every position and angle.
  What decides it here: one complete run of the unmodified checker over all 11 start
  columns, ending in `PROVED: s(22^2-8) = s(476) = 22` with no open box and no trap.
  What supports it from outside the checker, at points only: no sampled or adversarial
  square below 1 in the 1405 lane’s exact evaluator, and no upright square below 1 in
  the 1399 lane’s exact scan of every upright limit.
- **B5, the run equals the stated one.** 538,222,840 bound evaluations and no open box,
  and every other count and the smallest accepted bound equal to the author’s two logs,
  line for line apart from times.
- **B6, the lemma.** Mass below $N$ and every closed unit square in the open container
  at least 1 give $s(N) \ge K$: read as sound by the 1399 review (its F5); not repeated.
- **B7, the upper side and the record.** 476 squares fit in side 22 (the grid).
  No standing side below 22 at 476 to 484, and no registered lower bound above 22. Run
  before this freeze (`r1416_register.py`): 9 counts, no contradiction; the registered
  lower bounds at 476 are $21957/1000$ (T-441) and $9661/440 = 21.9568$ (T-458 at
  $k = 22$).
- **B8, the checker can refuse this table’s neighbours.** A damaged copy of the table
  must not be accepted.

The “faster check” `run.py`, the folder’s `PROOF.md` and the Lean folder are not part of
B1 to B8: the issue says the result follows without them.
They are examined after, and reported apart.

## Order of Work

1. This plan, the controls and the register comparison are frozen by digest and pushed.
2. The repository is cloned without checkout into a fresh directory; the commit is
   pinned; the files needed are written out of Git objects into a directory that holds
   no program of this lane.
   asa.jp’s repository is cloned the same way for the byte comparison.
3. The table is checked without the checker: `r1405_spot.py` (mass, symmetry, sampled
   and adversarial squares) and `r1399_measure.py` (mass, symmetry, every upright
   square), both unchanged from `main`, plus a short program of this lane for the range
   of the entries, the shape and the comparison with asa.jp’s table for side 24. That
   program is frozen before any program of the folder is opened.
4. The checker file is compared, not read again: if it is the pinned file, the 1405
   lane’s reading stands for it.
   It is compiled here with the issue’s flags less `-march=native` and less `-fopenmp`,
   and run once, complete, on one core.
5. Controls D1 to D6.
6. Only then: the folder’s `PROOF.md` and `run.py` are read; a differential test of the
   sharper estimate is designed after reading and labelled so; `run.py` is run after it
   is read.
7. The Lean folder is compared with the pin of issue 1399 file by file; a word search; a
   build only if the kept toolchain and Mathlib are still here.
8. Findings are frozen before the review document is written.

## Controls

Listed in `controls-plan.json`. The designs are fixed here, before the table is read.
Controls designed after reading are allowed and are labelled.

## Handling

The source is untrusted: no checkout, files written out of Git objects, Python with
`-I`, compiled code run with an empty environment and in a network namespace with no
interface, the source read before it is compiled or run.

## Limits

4 CPU-hours for the lane.
20 CPU-minutes for one computation, with one exception set by the coordinator: the
complete run of the checker, up to 75 CPU-minutes.
One core while the load is above 3. The lane’s tree stays under 2 GB. No registry
record; `result-requests.yaml` is not touched.
No rung is proposed and no owner question is decided.

## Disclosure

The reviewer is Claude Fable 5.2. The checker and its proof are by Claude Opus 5.6
(review of issue 1399, F9), and the issue says Claude Opus 5.6 repeated the complete
runs on the second machine: **one model family with the reviewer**. The issue says
GPT-6.3 Astra made the table, the faster check and the Lean data.
The audit this review leans on for the checker (review of issue 1405) is by the same
reviewer model.
