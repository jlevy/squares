---
type: is
id: is-01mb0jqewf7msd70fppr9ewgh9
title: "Lighten results.html before it reaches HARD_HTML_LIMIT: at 2,000,000 bytes the ceiling has room for about 9 more rows after T-587"
kind: task
status: in_progress
priority: 2
version: 3
delegate: coord-1225
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T09:39:58.479Z
updated_at: 2026-12-29T09:55:53.676Z
started_at: 2026-12-29T09:55:52.909Z
---
On 29 December 2026 the results page measured 1,955,316 bytes at 587 results (T-586 and T-587 on lane-ar-1229, #1496), past its 1,950,000 ceiling (tests/test_overview.py PAGE_CEILINGS and RESULTS_ROOM_THROUGH = 583; devtools/site_urls.py PAGE_BUDGET_EXCEPTIONS). The intake moves the ceiling to 2,000,000, which is devtools/site_urls.py HARD_HTML_LIMIT, as a measured choice under the documented step (think-k8vt), leaving room for 9 rows through 596 results at the P90 row of 4,761 bytes measured that day (1,998,165 projected). No later intake can move it again: the next must lighten the table, as think-v1qe did on 13 December (1,999,898 to 1,325,724 bytes) and Wave 6 PR 3 did on 28 December (deduplicating the rubric tooltips, 2,024,975 to 1,897,831). Measure the heaviest per-row parts first (prepared KaTeX in both tables, per-row attributes) and re-measure the page's timing.
