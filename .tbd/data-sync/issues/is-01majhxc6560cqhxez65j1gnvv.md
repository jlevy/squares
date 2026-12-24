---
type: is
id: is-01majhxc6560cqhxez65j1gnvv
title: Stage-4 review of issue 1402 (lower bounds at 1012-1015, contraction budgets)
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1402
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T22:56:21.701Z
updated_at: 2026-12-24T00:23:04.030Z
started_at: 2026-12-23T22:56:53.733Z
closed_at: 2026-12-24T00:23:04.030Z
close_reason: Review merged in PR 1408
resolution: null
duplicate_of: null
---

## Notes

lane-r1402, 2026-12-23 UTC. Stage 4 review of issue 1402, draft PR 1408 (branch claude/review-1402-r1402).

SOURCE NOT READ. The issue's material is one GitHub attachment (Tessera_Contraction_Proofs.zip, stated SHA-256 0fb6767b...fdb3c); the session proxy refused it (HTTP 403, one attempt, no other route tried). The review is of the claim as the issue text states it, from main's results.

Verdict: the four bounds (s(1012) > 31.863002, s(1013) > 31.890696, s(1014) > 31.918333, s(1015) > 31.945913) are NOT CHECKED. Nothing contradicts them.

Verified here, exact arithmetic, from T-443 + T-458's inequality + T-462's reserve:
- None of the four follows from main's inequality on its audited domain (exact exclusion by box subdivision at each count; at 1012 the needed x = 0.136998 exceeds the domain's x < 0.130299).
- main's inequality does give s(1013) > 31.890317, s(1014) > 31.918123, s(1015) > 31.945818 (each above everything main states there); nothing at 1012. The claims exceed these by 0.000379, 0.000210, 0.000095.
- The issue's two "fixed-parameter full T-458" figures (31.918073813363, 31.945726213147) are right to 12 places (w = 4, beta = 0.01, reserve 31).
- Claim (d), the uniform comparison of (w, beta) = (8, 0.0061) with (4, 0.0103): holds under main's inequality for every integer k >= 38 (42 is not tight); in T-462's form the constant 13.864 becomes 13.63 on 0 < x <= 0.015(1.0061k - 29.44), k >= 42.
- Consistency: every claim below 32 (grid, every count n..1024), above T-180; 1399 neither implies nor contradicts.
- Standing on main at 1014/1015 is T-462's general statement (31.918016, 31.945689), not T-180 as the issue's table shows; gains over main 0.000317 and 0.000223.

Not checkable without the attachment: the three changed estimates (exact trapezoid integral; inset 10.75 with e <= 0.05; the matched-angle rule and its guard), the four exact margins, replay of the four programs, claim (d) for the source's own modified budget. The review lists what a with-source review must do.

Controls: T-462's six rows and two slacks reproduced as exact fractions; T-458's five rows reproduced; 12 of 12 raised sides rejected; out-of-range parameters rejected. Deviation: control N8 was frozen with the wrong direction (raising sigma lowers the mass); rerun as N8b.

Owner questions (none decided): (1) the material: ask the author for a repository at a commit, or a lane with attachment access; (2) credit "Tessera, after Vachharajani, de Winter, and cyanseek" for a pseudonym; (3) kind and registration, and whether claim (d) is recorded; (4) whether T-458's Sections 2 to 7 are re-audited with the changes; (5) the by-product bounds at 1013..1015 and the 13.63 statement: recorded, and credited to whom; (6) evidence class.

Outside this issue: the case pages for 1014..1016 show T-180 because devtools.assemble_n1024_lower_bounds applies neither T-458 nor T-462 (see also think-d68y).

Cost: under 3 CPU-minutes of review computation; local validation about 28 CPU-minutes (--edit ran at 4 jobs under load, before the lane noticed; --records at 1 job).

Final state, 2026-12-24 00:22 UTC: PR 1408 (draft, label intake), head addb3acd5e3e02fe44f72f7023d6b76ac0eb3b23, contains origin/main 22c8bafe75. Hosted CI on the head: 16 of 16 non-skipped checks success (validate, typecheck, suite-a..d, frontend, geometry, sweeps, measure-verifier, macos-portability, scope, overview, merges-into-base, pages-required, packing-required); no timing failure. Local: packing-validate --edit (exit 0, before the merge of main) and --records (exit 0, after it). Duplicate guard before first and final push: no other review of issue 1402 in open PRs, remote branches or main. Worktree and scratch files removed. Bead left open for the coordinator.
