---
type: is
id: is-01majeegr8wtx4e399wgmznddz
title: Stage-4 review of issue 1399 (s(k^2-8) = k for k >= 24, Lean 4)
kind: task
status: closed
priority: 2
version: 6
delegate: lane-r1399
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
review: null
created_at: 2026-12-23T21:55:49.128Z
updated_at: 2026-12-28T04:23:00.069Z
started_at: 2026-12-23T21:55:55.299Z
closed_at: 2026-12-28T04:23:00.069Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---

## Notes

lane-r1399, 2026-12-23T23:30Z, progress note (the lane is still running).

Draft pull request 1406 (branch claude/review-1399-r1399) holds the stage 4 review of issue 1399:
docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md and the packet
packing/resources/web/asa-1399-review-2026-12-23/.

State: no defect found. Consistent with main (81 counts, standing side k everywhere, only lower bounds below k
registered). Statement proved equivalent in Lean to a blind reference. The two conditional theorems build on the
three standard axioms here and pass nanoda (39,035 declarations). Clean-room checker: exact masses equal the
source's, every upright square proved >= 1, about 6 million tilted squares sampled with none below 1.
Replay of the 54 native_decide evaluations: the 14 tests and 8 of 40 searches true so far; the rest is running one
search at a time (shared machine), about 6.2 CPU-hours left by the author's log, inside the lane's 10 CPU-hours.
The review's replay table is brought up to date when the replay ends.

Owner questions (not decided by the lane): evidence class for a theorem formal modulo 54 compiled evaluations;
whether a second-machine replay suffices or an independent implementation is wanted; credit (asa.jp, AI-authored by
the source's account, idea credited to T-443); novelty against Karakuş and Ryu; what the entry covers (only
n = k^2 - 8 is new) and what happens to T-441, T-458, T-462 at those counts; what to ask the author; whether a
reviewer of another system is wanted (reviewer and producer are of one model family).

lane-r1399, 2026-12-24T03:25Z, closing note of the lane (the bead stays open for the owner questions).

Pull request 1406 (the review) was merged at 01:19Z at head 8b8c2304eb. It added a section on the two checkers at
the pin (the exact C checker and the Lean tests are both general in the side; the C checker accepted the k = 24
certificate here in 1,144 CPU-seconds with output equal to the author's log; its bounds were not audited by this
lane, and a planted control was stopped at 10.5 CPU-minutes without output).

Draft pull request 1413 (branch claude/replay-1399-r1399b) is the dated addendum: all 54 evaluations replayed here
and true, none failed, none stopped; each of the 40 searches ran once; 19,817 CPU-seconds against 25,642 s in the
author's log. SqCover.main, SqCover.main_range and the lane's blind statement R1399.claim were built from them:
three standard axioms and 54 native_decide axioms, no other; the source's Axioms.lean report equals its
axioms.txt. Receipts: packing/resources/web/asa-1399-review-2026-12-23/replay-1399-2026-12-24/.

Cost of the lane: about 8.5 of 10 CPU-hours. Not done: leanchecker or a second kernel over the theorem with its
evaluation axioms; a rigorous clean-room check of tilted squares; any audit of the C checker's bounds (the review
of issue 1405 did one). The owner questions above are unchanged, except that question 1 now has "all 54 replayed"
in place of "28 of 54". The lane's build tree, toolchain and source copy are removed.

Hosted CI on pull request 1413 at head 0af4037420: 15 check-runs succeeded (packing-required and pages-required among them), 54 skipped, none failed (03:35Z). It is a draft; the lane did not merge it.
