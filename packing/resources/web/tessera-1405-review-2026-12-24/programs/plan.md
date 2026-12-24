# Plan of the Stage 4 Review of Issue 1405, Frozen Before the Checker’s Source Was Read

**Lane:** `lane-r1405`, bead `think-85jv`, 24 December 2026 UTC. **Subject:** issue 1405
of `jlevy/squares` by `Tessera868`, with the reporter’s one comment, as stored beside
this file (`issue-1405.json`, `issue-1405-comments.json`). **Claim:** $s(521) = 23$, the
case $k = 23$ of $s(k^2 - 8) = k$, by a rational area-and-rail measure of mass
$40277894071985/77309411328 < 521$ with every unit square at least 1, checked by the
exact C checker of `asa20261224/squares-k2-minus-8` at commit
`c393827610a703c1f017c534c4a9905e49971070`, “unmodified”.

## What Was Read Before This Plan

- The issue and its comment, as data.
- `main`’s entry for the issue in `packing/campaign/result-requests.yaml`.
- The review of issue 1399 and its packet, which reviews the Lean proof for $k \ge 24$
  from the same pinned tree and describes the C checker from the outside; the head of
  the review of issue 1402.
- Not read: any file of the pinned tree.
  `PROOF.md`, `exact/verify_exact.c` and `k24_k25/verify_finite_b.c` have not been
  opened by this lane.

## Material

Each attachment URL was tried once, at 01:20:38Z on 24 December 2026: HTTP 403 from this
session’s proxy for both.
No other route is tried.
**So the witness of issue 1405 is not read and cannot be checked here.** Nothing below
is a check of that witness.

What can be examined is the checker the claim rests on, which is public at the pin, and
the claim’s own numbers.

## Order of Work

1. This plan, the controls and the register program are frozen by digest and pushed.
2. The pinned tree is cloned without checkout and written out of Git into a fresh
   directory. `PROOF.md`, the READMEs and the certificate for $k = 24$ are read, the
   certificate as data.
   No program is opened.
3. A clean-room evaluator of the measure of a unit square (`r1405_spot.py`) is written
   from the prose and the data, with its samples and adversarial squares, frozen and
   pushed before `exact/verify_exact.c` or any other program of the source is opened.
   The frozen checker of the 1399 lane (`r1399_measure.py`) may be read for the
   certificate’s format, which the source does not describe in prose; it is this
   project’s program, not the source’s.
4. `exact/verify_exact.c` is read in full against `PROOF.md`, then
   `k24_k25/verify_finite_b.c`. Then it is compiled and the controls are run.
5. Findings are frozen before the review document is written.

## Questions the Audit Must Answer

- **A1, soundness.** Does `PROVED` imply that every closed unit square inside the open
  $K$-square has measure at least 1, for every centre and every angle?
  Each bound function against the section of `PROOF.md` it implements (5.3 area, 5.4 and
  5.5 lines, 5.6 rounding).
- **A2, rounding.** Every rounding must lower the bound on $\mu(Q) - 1$. A division or a
  shift of a negative number that rounds toward zero rounds the wrong way.
- **A3, overflow.** Width of every intermediate with and without the trap flags; what a
  build without the flags would do.
- **A4, symmetry.** The reduction to $(K + 1)/2$ start columns and to tilts in
  $[0°, 45°]$ (or $u \in [0, \tan 22.5°]$): which symmetries of the measure it needs,
  and whether the program checks them on the certificate (the diagonal as well as the
  mirrors), for odd $K$ as well as even.
- **A5, the boundary.** Squares touching the walls; start boxes whose squares leave the
  container (“geometric skip”) and why skipping them is safe; whether a box that is
  partly outside is skipped whole.
- **A6, the rails.** How a square touching a line is charged in the bound (a closed
  square that only touches a line at a corner or along an edge), and Lemma 1’s
  enlargement, which the 1399 review already read (its F5): cite, do not repeat.
- **A7, termination and the verdict.** What an open box does; whether any path prints
  `PROVED` after an open box, after a partial run, or with a mass that proves nothing.
- **A8, the side.** What in `PROOF.md` and in the code depends on $K$: a pattern size,
  an inset, a table dimension, a constant derived for 24 or 25. Whether $K = 23$ is
  inside every stated hypothesis and every check of the code.
  This decides whether the “unmodified” use in issue 1405 is legitimate.
- **A9, what the count line means.** The checker computes the number $c$ of removed
  squares from the mass.
  For the stated mass, $529 - \text{mass} = 8.00399\ldots$, so $c = 8$ and $n = 521$:
  checked by arithmetic in `r1405_register.py`.

## Controls

Listed in `controls-plan.json` with what each must show.
The certificate for $k = 24$ from the pinned tree is the positive case.
Every planted certificate is made by a program of this lane from that file; each run has
a cap of 20 CPU-minutes, an empty environment and no network, and its outcome is
reported exactly, “no output before the cap” included.
The designs are fixed here, before the code is read, so they cannot be fitted to it.
Controls designed after reading the code are allowed and are labelled as such.

## Limits

3 CPU-hours for the lane; 20 CPU-minutes for one computation; one core while the load is
above 3. The lane’s tree stays under 1 GB. No registry record; `result-requests.yaml` is
not touched. No rung is proposed and no owner question is decided.

## Disclosure

The reviewer is Claude Fable 5.2. The pinned tree says that Claude Opus 5.6 wrote the
checker and its proof (review of issue 1399, F9): **one model family**. Issue 1405 names
no model for its own AI agents.
