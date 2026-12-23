---
type: is
id: is-01magmcg8pxtn9xm3e26db50fk
title: "Blind stage-4 review of issue 1357 (FFMeat: exact minimum and uniqueness at n=28, Lean 4)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1357
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:01:05.686Z
updated_at: 2026-12-23T09:05:41.043Z
started_at: 2026-12-23T05:01:08.605Z
closed_at: 2026-12-23T09:05:41.043Z
close_reason: Review merged in PR 1377
resolution: null
duplicate_of: null
---

## Notes

lane-r1357, 23 December 2026 UTC. Stage 4 blind review of issue 1357 delivered as draft PR 1377 (branch claude/review-1357-r1357, head 6ff5a2a635). The bead stays open: the PR is not merged and the owner questions are undecided.

What was delivered
- docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md
- packing/resources/web/ffmeat-1357-review-2026-12-23/ (plan, controls, programs, Lean files, replay scripts, frozen digests, receipts; no file of the source)
- one row each in docs/project/document-map.yaml and SYNOPSIS.md; no registry record

Freeze commits: plan 62d4af0b1f (before the clone), prose-derived checkers ed8860b356 (before the source's programs), findings 518b766ae6 (before the reviews of issues 1260 and 1314).

Verdict by item
- Pin: verified here. FFMeat/packing-28-unit-squares d0f86062 (root commit), manifest 157 of 157, later head 701037a9 changes four documentation files only; no tag, no licence.
- Statement: verified here in Lean (bridge from the source's type, copied and compared by program, to a statement written before the clone). No restriction, no hypothesis.
- Trust base: three standard axioms plus 27 `decide +native` axioms; no sorry, axiom, native_decide, implemented_by, extern, unsafe (recorded word search).
- Upper side: verified here exactly in Q(t) from this repository's witness; also the source's upper_bound in the kernel.
- Lower side: all 86 modules that need no evaluation rebuilt (one in 31 pieces); the lane's own theorem proves the claim from the 27 Booleans on standard axioms; 9 of 27 evaluations returned true here (Bridge 16 CPU-s, Band11 1,106, Band15 1,374, Band16 754, Band17 1,420, Band18 1,344, Band19 910, Band20 1,406, Medium 790); 18 not run (Band00 to Band10, Band12, Band13, Band14, Focus, Fine, Mixed, Extra). Three early runs stopped unfinished (Band16 602 CPU-s by a wall limit, Band19 189 and Medium 186 by hand), all completed later.
- Controls independent of the source's code: all accepted.
- Relation to main: no contradiction with T-192, T-423, T-440, T-446, T-447, T-448; consequence at 29 by monotonicity.

Cost: about 3.4 CPU-hours of the lane's 4 (stop at 3.5 by the coordinator's rule). A full replay of the evaluations is of the order of 11 to 15 CPU-hours on this machine as loaded, and needs more than 30 CPU-minutes for one computation.

Owner questions (undecided): evidence class of a lower bound resting on 27 compiled evaluations; whether to order the remaining 18 or a second route; credit (Ellsworth for the packing, FFMeat, AI-assistance statement, named lineage); whether uniqueness and stability are recorded; the consequence at 29 and the algebraic upper bound at 28; licence; whether the replay tracked by issue 780 lapses.

Scratch: the lane's tree and worktree are removed at the end; receipts are in the packet.
