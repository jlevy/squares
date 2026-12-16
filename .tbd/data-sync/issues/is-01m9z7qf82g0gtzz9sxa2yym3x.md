---
type: is
id: is-01m9z7qf82g0gtzz9sxa2yym3x
title: "Blind stage-4 review of issue 1287 (Gold14526: s(18) and s(19) lower bounds by 21-mark exclusion)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-r1287
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T10:52:48.258Z
updated_at: 2026-12-16T11:25:59.177Z
started_at: 2026-12-16T10:52:49.717Z
---

## Notes

lane-r1287, 2026-12-16 UTC. First pass WITHOUT the certificate: draft PR 1291, branch claude/intake-2026-12-16-review-1287, head a9b7c4f706 when opened.

- Fetch: one unauthenticated GET of the attachment link in the issue body at 11:00:12Z returned HTTP 403 from the session egress proxy ("This GitHub API path is not available: sessions are bound to their configured repositories."). Route stopped: no retry, no other host, no credentials. Nothing of squares18-19-verification.zip was seen; the stated SHA-256 and size are not measured.
- Freezes: plan and controls 31e12035c9; clean-room checkers (r1287_hitting.py exact hitting, r1287_orbits.py, r1287_selftest.py) 7d9ccd3d4d; findings 4d94e2ced8. Packet packing/resources/web/gold14526-1287-review-2026-12-16/. Review docs/project/reviews/review-2026-12-16-gold14526-1287-n18-n19-lower.md.
- Verdict: neither bound assessed (both asserted). Proved by hand from the issue text: injective nearest-mark assignment, symmetry reduction, scaling step and strictness, on three conditions the issue does not state (cap >= every test side; solver contraction no tighter than hitting's; omitted marks assumed only not nearer than the assigned mark). Recomputed exactly: class counts 187 and 35 occur together for exactly two of twelve D4-closed structures of 21 marks (centre, one orbit of 8, three orbits of 4 of mixed kind) and for no proper subgroup.
- Record facts on main: n=18 verified lower 4+sqrt(2)/2 (T-396), reported exact (7+sqrt 7)/2 (T-383, V0/C1); n=19 verified lower 193117/40000 (T-403), reported exact 3+(4/3)sqrt 2 (T-194, V0/C1). 963/200 is 0.10789 above verified and 0.00788 below reported; 4883/1000 is 0.055075 above verified and 0.00262 below reported. Bystrov (aixiv 2612.04117), cited by the issue at 18, is in no file on main.
- Owner questions, none decided: how the archive reaches a review lane; whether these bounds are recorded and at what kind; whether a replay runs (source prices 135.8 s on 7 workers); credit, evidence class, licence; whether intake reads Bystrov; whether a second pass runs.
- Not done: custody, both hitting checks on the subject, class-list transversal, any exclusion, replay, controls K1-K8, PROOF.md and every program. R5 (independent pruner) not written.
- Validation: packing-validate --edit, 71 of 113 steps passed, no failure. Cost about 35 min wall, under 10 CPU-min of lane computation.
