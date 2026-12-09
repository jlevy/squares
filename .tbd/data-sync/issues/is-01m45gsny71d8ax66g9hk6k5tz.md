---
type: is
id: is-01m45gsny71d8ax66g9hk6k5tz
title: "Frontend tier: cut the site-table settle cost under the 150 s ceiling and re-take its record"
kind: task
status: in_progress
priority: 2
version: 4
delegate: cil2
labels: []
dependencies: []
hold: null
hold_until: null
created_at: 2026-10-05T07:52:33.478Z
updated_at: 2026-12-09T09:01:41.881Z
started_at: 2026-12-09T07:09:45.133Z
---
The frontend tier misses its 150 s ceiling on slow hosted runners (151-163 s on PR #359 and #362, every test green). Since Oct 4 the wall is the lane running browser floor + liveness + site table layout serially; the table step grew from 24 s (Oct 2) to 44-67 s (Oct 5, 98 tests) through main's site-table commits be33790fe, 577ccf2cd, 9897ae38c, 0788c67c8, ec7cb6fa4. Locally test_site_result_columns.py's module fixture spends ~98 s in setup, ~76 s of it in four settle_math calls (~19 s each, ~1,100 formulas typeset progressively). Options: (A) settle each page once and reach the as-opened and short-lists states without reloading (drops two settles); (B) a test-mode hook that typesets all math at once; (C) a third lane, which needs hosted measurements first. Do not raise the ceiling (OR-17). Re-take the tier record (104.74 s) with an attribution block. Also: suite-a reads 132 s against a 131 s ceiling on slow runners because site_renders.pages() (~25 s) is memoized per xdist worker and paid twice when test_repo_links and test_site_documents land on different workers under --dist=loadfile; a shared on-disk render or co-locating those modules would remove the duplicate.

## Notes

cil2, 2026-12-09: PR 1171 (branch claude/fix-site-table-layout-wall, head 3d194155, draft, all checks green). Cause measured: the step's five test processes each rendered the same pages in Python (hosted stack-watchdog dumps all in site_renders/render_case_pages/overview_data.load; locally 329 CPU-s of renders and 19 overview_data.load calls at 9.4 CPU-s in the parallel phase); settle_math is now only 45 s of wall over 11 calls. Fix: renders shared across the step's processes through SQPACK_SITE_RENDERS (reworked from the think-w5cx worktree, plus a fix for files a render names but did not add), and LineIndex reads id anchors in one pass (load 7.3 -> 3.0 CPU-s). Local parallel-phase CPU 944 -> 772 s before the LineIndex change. Hosted step 760 s on the PR head against 732-885 s before: not yet separable from runner variance. Open: tier record not re-taken; overview_data.load still runs once per page render; ceiling, 900 s kill and a third lane are the owner's.
