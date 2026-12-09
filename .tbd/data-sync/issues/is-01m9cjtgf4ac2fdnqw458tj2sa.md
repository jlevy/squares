---
type: is
id: is-01m9cjtgf4ac2fdnqw458tj2sa
title: "Main red after PR 1167: regularized-views times out at 900 s and slow-lane at 1800 s on 0e29dfc6d7"
kind: bug
status: closed
priority: 2
version: 7
delegate: m1167
labels: []
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-09T05:01:07.940Z
updated_at: 2026-12-09T10:44:04.285Z
started_at: 2026-12-09T05:01:14.645Z
closed_at: 2026-12-09T10:44:04.278Z
close_reason: "PR 1169 merged (3d56c71ecb): atlas independent check on GMP. slow-lane kill stays with think-m2th; hosted regularized-views reading to follow from the first main run."
resolution: null
duplicate_of: null
---

## Notes

2026-12-09 lane m1167: not caused by the merge at 0e29dfc6d7. regularized-views read 511-904 s over the 31 post-merge runs of 2-9 Dec, 8 killed at 900 s (also at d0fc46e2b8 and ae40b12825); slow-lane has failed on every sampled main run since 21 Nov (last green 552741cee2), which is think-m2th, held for the owner.

Cause of the regularized-views wall: the independent rational checker tests every pair on fractions.Fraction; at n=260 it is 92% of a drawn view's decision and 77% of a record. Draft PR 1169 (branch claude/fix-main-regularized-views-wall, head 235b7f841e) has the atlas paths ask for the checker's existing GMP backend, with tests holding the verdict equal. Same shared four-cpu host, 4 workers, --verify-atlas: 1,514 s wall / 6,019 s summed before, 597 s / 2,359 s after, layer identical.

Not done: slow-lane was not run locally (2 CPU-hours; cause already recorded in think-m2th). The hosted post-merge reading of PR 1169 only exists after a merge, since the job is skipped on pull requests.

2026-12-09 lane m1167, review round on PR 1169 (head a85d8e5767): release record now states the render comparison (compare_paper_renders against origin/main, four papers, three renders each, byte-identical, 55/43/43/43 files, confirmed twice here); the contract catalogue gains an overlap of 10^-400 and a wide-rational square 10^-400 through and inside the wall, on both backends; wording reduced to what was measured (record's own check at n=260 measured here: 41.9 to 14.7 cpu-seconds; 8 of 31 push-event runs killed, 10 of 38 with scheduled runs).

2026-12-09 lane m1167: merged origin/main (0185768733) into the PR 1169 branch with a merge commit; head be45ff904c. The merge touched no atlas, witness or devtools file. compare_paper_renders against the new main: four papers byte-identical (55/43/43/43). Edit tier and the touched tests (106) pass locally; the type floor needed a second run alone because the shared host was at load 11.
