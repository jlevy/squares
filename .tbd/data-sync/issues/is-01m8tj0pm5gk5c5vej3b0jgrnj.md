---
type: is
id: is-01m8tj0pm5gk5c5vej3b0jgrnj
title: Stage 4 blind review of issue 1114's s(26) certificate
kind: task
status: in_progress
priority: 1
version: 4
delegate: r1114
labels: []
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-02T05:00:42.501Z
updated_at: 2026-12-02T06:53:59.594Z
started_at: 2026-12-02T05:00:48.530Z
---
Blind stage 4 mathematical review (lane r1114) of issue 1114: Michael Lingzhi Li's claim s(26) = (7 + 3 sqrt 2)/2 and the strict lower bounds 28/5, 279/50, 1113/200. Branch claude/intake-2026-12-02-review-1114. Protocol: plan and controls frozen before the source's proof code is read; clean-room checkers frozen before the source's programs are opened; then replay, controls, Lean; findings frozen; review doc docs/project/reviews/review-2026-12-02-li-1114-n26.md and packet packing/resources/web/li-n26-1114-review-2026-12-02/. No registry records. Cap 40 CPU-hours, two workers, single computation up to 2 hours.

## Notes

Lane r1114, branch claude/intake-2026-12-02-review-1114 (worktree scratchpad/wt-r1114).
- 05:11:09Z plan frozen (commit d5279213cb). 06:04:08Z clean-room checkers frozen (commit 9bfcc7c5d0). 06:53Z plan amendment 1 (stratum S limit 60 min).
- Source pins: 62c2534 (issue) and 00d2fe1 (tag replay-complete-2026-11-27); checker and engine code identical between them.
- Decided by own programs so far: tables complete on four boards (C3); four packings exact (C1); mark property covered on four boards (C2, six controls uncovered); r1114_check agrees with the source's 18 test certificates and 44 synthetic cases; core lemma re-derived, no counterexample in the search; leaf statements verified on all 1,764 published leaf domains (f2, h1) and on 2,591 leaves in the Lean data files of f1 (1,674 of f1's 1,902 table leaves); cover of all 51 side cases recomputed (967,680 signatures for (10,12,13,19)).
- Running: sample replay of production certificates on board 28107/5000 (window 06:32:40Z to 08:32:40Z, two workers). Then: Lean build, lower-board windows.
- Findings so far: tree certificates and f1's leaf-domain files are not published; the certificates of the 51 side cases cannot be regenerated from the release as documented; the base grid of the trees is published only as a digest.
