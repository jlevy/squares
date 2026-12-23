---
type: is
id: is-01majeegr8wtx4e399wgmznddz
title: Stage-4 review of issue 1399 (s(k^2-8) = k for k >= 24, Lean 4)
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-r1399
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T21:55:49.128Z
updated_at: 2026-12-23T23:21:50.209Z
started_at: 2026-12-23T21:55:55.299Z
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
