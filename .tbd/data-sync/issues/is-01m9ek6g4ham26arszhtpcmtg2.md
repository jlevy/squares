---
type: is
id: is-01m9ek6g4ham26arszhtpcmtg2
title: "suite-b: two atlas-grid tests sit at the 45 s per-test call ceiling; read atlas enclosing sides without materializing corners"
kind: bug
status: closed
priority: 1
version: 4
delegate: fix45
labels: []
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-09T23:46:09.680Z
updated_at: 2026-12-10T01:14:34.941Z
started_at: 2026-12-09T23:46:14.876Z
closed_at: 2026-12-10T01:14:34.937Z
close_reason: Merged as PR 1180
resolution: null
duplicate_of: null
---
Hosted suite-b fails PRs by runner variance with every assertion passing: tests/test_case_pages.py::test_the_atlas_grid_and_the_frontier_table_open_the_same_record (44.22 s on PR 1179's head, 45.96 s and 48.01 s on PR 1178) and tests/test_site_frontier_split.py::test_full_atlas_and_homepage_preview_both_arrive_with_every_case_shown (47.00 s, 46.24 s on PR 1178) against the 45 s per-test call ceiling. Cause (cProfile): the first overview_sections.atlas_grid() in a process pays atlas_enclosing_sides twice (original and regularized), each loading all 324 witnesses and building a complete frame (every corner materialized and projected) to read one side. Fix: read the side alone and read each house witness once. The ceiling, the tests' assertions and their lane are unchanged.

## Notes

fix45, 2026-12-10: PR 1180 (branch claude/fix-suite-b-per-test-wall, head 5fdae3a81f, draft). Cause measured with cProfile: the first overview_sections.atlas_grid() in a process spent 49.7 of 53.6 profiled seconds in atlas_enclosing_sides, which loaded all 324 house witnesses once per mode and built a complete frame (all corners) for each to read one side. Fix: build_known_best_atlas.side_from_witness reads the side through frame_from_witness with no squares; the regularized mode reuses the house reading for the 230 cases not drawn from a view. No new cache. Local call time 27.85 -> 7.00 s (test_site_frontier_split) and 24.82 -> 6.34 s (test_case_pages). Sides equal for all 324 witnesses and 94 views; grid and preview byte-identical; four papers byte-identical (no-public-change record 2026-12-09-fix45-think-cjiy-atlas-sides.yaml). Ceiling, lane and assertions untouched. Left open for the coordinator.
