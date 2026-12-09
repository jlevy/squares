---
type: is
id: is-01m9ek6g4ham26arszhtpcmtg2
title: "suite-b: two atlas-grid tests sit at the 45 s per-test call ceiling; read atlas enclosing sides without materializing corners"
kind: bug
status: in_progress
priority: 1
version: 2
delegate: fix45
labels: []
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-09T23:46:09.680Z
updated_at: 2026-12-09T23:46:14.876Z
started_at: 2026-12-09T23:46:14.876Z
---
Hosted suite-b fails PRs by runner variance with every assertion passing: tests/test_case_pages.py::test_the_atlas_grid_and_the_frontier_table_open_the_same_record (44.22 s on PR 1179's head, 45.96 s and 48.01 s on PR 1178) and tests/test_site_frontier_split.py::test_full_atlas_and_homepage_preview_both_arrive_with_every_case_shown (47.00 s, 46.24 s on PR 1178) against the 45 s per-test call ceiling. Cause (cProfile): the first overview_sections.atlas_grid() in a process pays atlas_enclosing_sides twice (original and regularized), each loading all 324 witnesses and building a complete frame (every corner materialized and projected) to read one side. Fix: read the side alone and read each house witness once. The ceiling, the tests' assertions and their lane are unchanged.
