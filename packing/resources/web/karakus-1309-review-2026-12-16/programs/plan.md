# Review Plan for Issue 1309, Frozen Before Reading the Source

Written 2026-12-16 from 20:57 UTC by lane `lane-r1309` (bead `think-2shi`), on `main` at
`0f232a8027`. At this point the lane has read the issue text and its one comment
(`issue-1309.json`, `issue-1309-comments.json`), this repository’s process documents,
the review of issue 1290 with its packet, and the watch read of the source on `main`. It
has not listed, cloned or opened `Hakkush-07/square-packing` at the pin.

## Claims Under Review

- **A.** $s(75) = 9$, by a charge certificate on the board of side 9: line masses and
  directional selectors of total cost $M = 74{,}804{,}053{,}508$, and two C++ checkers
  that certify a payment of at least $T$ to every closed unit square in the board, with
  $75T > M$ ($T = 997{,}950{,}000$ and $T = 997{,}500{,}000$).
- **B.** For integers $a, b \ge 14$, a rectangle of width below $a$ and height below $b$
  holds at most $ab - 7$ unit squares, by a covering measure of mass $ab - 6.258339660$.
- **C.** With de Winter’s certificates at sides 10 to 13, $s(k^2 - 6) = k$ for every
  integer $k \ge 9$; and cube corollaries, which are outside this record’s scope and are
  read only for what planar statements they take.

## What Would Make Each Claim Hold

- **A** needs the dilation step (a packing at side $L < 9$ gives 75 pairwise disjoint
  closed unit squares in $[0, 9]^2$), exclusivity of every charge among pairwise
  disjoint closed tiles, a payment of at least $T$ to every closed unit square of the
  board at every position and tilt, and $75T > M$ in exact integers.
  The review checks where the passage from all positions and tilts to finitely many
  boxes is argued and whether each rounding goes the safe way.
- **B** needs a nonnegative measure of the stated mass on every $a \times b$ board with
  $a, b \ge 14$, in which every closed unit square is paid at least a threshold, and the
  reduction of all sizes to finitely many checked boards.
- **C** needs a certificate at every side from 9 upward: side 9 from A, sides 10 to 13
  from the issue 1290 source, and sides from 14 from B with $a = b = k$, where
  $k^2 - 6 > k^2 - 7$.

## Order of Work

1. Custody: `git clone --no-checkout` into a new empty directory, check out the pin,
   list `verification/external/six-deletions/`,
   `papers/six-deletions-from-a-square-grid.*` and `SquarePacking/Finite/SixDeletions*`
   with sizes and digests.
   Nothing is executed.
2. Read prose and data only: the paper or its source, README files, the data files and
   the Lean statements.
   No `.py`, `.cpp`, `.c`, `.h` or `.sh` file of the source is opened.
3. Write the clean-room programs from the prose: an exact recomputation of $M$ and of
   the budget; a branch-and-bound decision of the side-nine payment over positions and
   tilts if the prose fixes the charge system well enough, on as large a part of the
   configuration space as the timebox allows; and a pose probe that evaluates the charge
   system from its definition.
   Self-test them, freeze them.
4. Run them on the data.
   Then read both C++ checkers and the Python drivers in full, and only then replay them
   under `env -i`, without network or credentials.
5. Read `all.py` and what it runs for claim B; run it only after that reading.
6. Lean: statements and hypotheses read; a `sorry` and axiom scan by text; no build
   unless memory is clearly free.
7. Controls, findings freeze, review document.

## Compute

About three hours for the clean-room work.
Any single computation stops at 30 minutes unless it is the box cover of claim A, which
may run to 60 minutes on at most four workers.
At most four compile jobs.

## Not Decided Here

Credit and priority among issues 1290, 1306 and 1309, the evidence class, whether the
rectangle and cube statements are recorded, licence and every other owner question are
listed in the review and decided by nobody in this lane.
No registry, `result-requests.yaml` or `intake-watch.yaml` edit.
