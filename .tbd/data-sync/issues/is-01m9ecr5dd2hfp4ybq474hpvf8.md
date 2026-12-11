---
type: is
id: is-01m9ecr5dd2hfp4ybq474hpvf8
title: "Import Joost de Winter: s(31) > 11956481/2000000 = 5.9782405, a wall-crossing extension of T-366 (#1177)"
kind: task
status: closed
priority: 2
version: 6
delegate: r1177
labels:
  - result-import
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-09T21:53:28.493Z
updated_at: 2026-12-11T02:31:03.215Z
started_at: 2026-12-09T21:53:30.380Z
closed_at: 2026-12-11T02:31:03.215Z
close_reason: "Registered, verified live on squaremath.org, Stage 7 closing reply posted, GitHub issue closed, and watch link cleared on main (PRs #1175/#1189/#1192)."
resolution: null
duplicate_of: null
---

## Notes

2026-12-09 lane r1177 (blind stage 4 review): draft PR 1179 on claude/intake-2026-12-09-review-1177, head 5c8d04a413 at filing. Review only, no registry record.
Verdict: mathematically sound, no gap found. Wall-crossing unit squares decided in full by a clean-room branch and bound (12,785 angle intervals, exact cover, 213 CPU-s); the source's 4,988 jobs: premises recomputed exactly, cover exact per wall, receipt digest reproduced from recompiled sources; kernel bounds sampled (384 exact poses). Rests on T-366 for squares inside the old board (not re-decided).
Findings: none blocking or major; three minor about the package (verify.py cannot pass: SHA256SUMS names an absent ISSUE.md; two unlisted prebuilt executables that the checker runs without recompiling; intervals published as count and digest only); four notes.
Cost: about 0.7 CPU-hours. Source pinned at JoostdeWinter/square-packing db4638ed, archive SHA-256 c5288abb...8769. Licence: repository MIT; archive carries wlo2 and Hosono licence files, none of its own.
Owner questions (not decided by the lane): report order against pending issue 1132 (s(31) = 6); rungs for a derived claim on T-366; S2 or S3; credit and AI-disclosure wording (issue and README differ); whether to ask the author to repair the package before import; whether the retained 4,988-row list suffices; optional full sqverify-fast run at the new side.
Review: docs/project/reviews/review-2026-12-09-de-winter-1177-n31-lower.md. Packet: packing/resources/web/de-winter-n31-1177-review-2026-12-09/.
Hosted CI on head 5c8d04a413: all 16 non-skipped checks success (2026-12-09); PR 1179 draft, mergeable clean. Worktree removed; bead left open for the coordinator.
