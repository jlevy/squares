---
type: is
id: is-01m9ghnv9htkgnemszyzbrj6cf
title: "Import Joost de Winter: s(161) > 128646284261/10000000000 = 12.8646284261 and s(188) > 346612557/25000000 = 13.86450228, extending T-375's density argument (#1185)"
kind: task
status: closed
priority: 2
version: 4
delegate: antigravity-coordinator
labels:
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
review: null
created_at: 2026-12-10T17:58:04.337Z
updated_at: 2026-12-11T02:31:05.169Z
started_at: 2026-12-10T21:36:44.771Z
closed_at: 2026-12-11T02:31:05.169Z
close_reason: "Registered, verified live on squaremath.org, Stage 7 closing reply posted, GitHub issue closed, and watch link cleared on main (PRs #1175/#1189/#1192)."
resolution: null
duplicate_of: null
---
Issue 1185 (JoostdeWinter, 2026-12-10T17:48:16Z). Source JoostdeWinter/square-packing at 90dbab52f0b01a1b2755e321c5c380f7a94368ec, attachments/lower-161-188.zip (1,119,235 bytes, SHA-256 3e1b9791b54ad713376b4528c0a48df89796b302b0d9f2f5ff63fb0e7cd0308e). Triage pending; stage 4 review in its own lane.

## Notes

Stage 4 review, lane r1185 (blind protocol), 2026-12-10. Draft PR 1187, branch claude/intake-2026-12-10-review-1185, head ca4284423a5af7418252bf3e90b0b11f92719ade. Review only: no registry record, claim or register entry touched.

Review: docs/project/reviews/review-2026-12-10-de-winter-1185-n161-n188-lower.md. Packet: packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/ (plan, checker and findings frozen with digests in that order; commits 307cc64388, 21f76b37f3, 05fb467787).

Verdict: sound, no gap found. Both bounds are decided by the lane's clean-room programs from the two shipped field files alone, over the whole pose space, without the source's chain and without T-375: 161 DECIDED on 576 of 576 cells (174,004 leaves, least accepted bound 1.0000000032), 188 DECIDED on 676 of 676 cells (210,303 leaves, least accepted bound 1.0000000005). Density premises decided exactly (totals 160999999999/10^9 and 187999999999/10^9, strips empty, D4-symmetric). Strictness decided: total n - 10^-9 on the closed board of side T2 gives s(n) > T2. The source's own replay passed all nine steps on a copy (replayed only, 3,921 CPU-s). The source's six-step chain is read only.

Exact comparison with the register: 128646284261/10^10 - 64319/5000 = 8284261/10^10; 346612557/25000000 - 138637/10000 = 20057/25000000. Both strictly improve T-375's values.

Findings, all notes: F1 the archive ships no licence file (repository LICENSE is MIT; the Hosono-derived base density travels without licence text); F2 NumPy and SciPy are needed only through search helpers; F3 twelve search modules are absent (not on the replay path); F4 the `opening` values are private endpoints; F5 neither bound is at the limit of its field; F6 the claim can be decided without the chain.

Not to plan (all disclosed in the review and the packet README): the frozen controls program stalled and was replaced by a bounded post-freeze variant; the K3d fitted-patch probe was vacuous on its first run and was rerun; K3a's frozen pass criterion is recorded false (an interior cell stays decided at 99/100 of the mass); K1 found no strip rung that refuses.

CPU: about 4.8 CPU-hours of the lane's 12.

Held for the owner: rungs and which confirming evidence to cite; whether the lane's programs become a registered verifier; significance; credit wording (issue: "Joost de Winter, after Hiroaki Hosono"; the README adds an affiliation); AI-disclosure wording (issue names "OpenAI GPT 6.2 Sol", the archive names none); the licence question in F1.

Hosted CI on that head: all 16 required and non-skipped check runs completed with success (validate, typecheck, suite-a to suite-d, sweeps, geometry, frontend, overview, measure-verifier, macos-portability, scope, merges-into-base, packing-required, pages-required). Local: packing-validate --records and --edit, every run step passed.
