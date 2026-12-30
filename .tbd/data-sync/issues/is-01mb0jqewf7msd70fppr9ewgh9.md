---
type: is
id: is-01mb0jqewf7msd70fppr9ewgh9
title: "Lighten results.html before it reaches HARD_HTML_LIMIT: at 2,000,000 bytes the ceiling has room for about 9 more rows after T-587"
kind: task
status: closed
priority: 1
version: 10
delegate: lane-bc-1229
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T09:39:58.479Z
updated_at: 2026-12-30T02:28:20.332Z
started_at: 2026-12-29T09:55:52.909Z
closed_at: 2026-12-30T02:28:20.332Z
close_reason: "PR 1504 merged as 6bccd857cf on 30 December; stage 7 posted at 02:26-02:28Z after the site check (11,589 of 11,589): results.html lightened (bare meter bars filled by site.css, ceiling 1,900,000), with measure_results_page and its probe; review F's fixes in 84853dda89. 1,838,594 bytes at 10e8d03bee with 13 and 36 rows of room. CLS tracking is think-bjh1."
resolution: null
duplicate_of: null
---
On 29 December 2026 the results page measured 1,955,316 bytes at 587 results (T-586 and T-587 on lane-ar-1229, #1496), past its 1,950,000 ceiling (tests/test_overview.py PAGE_CEILINGS and RESULTS_ROOM_THROUGH = 583; devtools/site_urls.py PAGE_BUDGET_EXCEPTIONS). The intake moves the ceiling to 2,000,000, which is devtools/site_urls.py HARD_HTML_LIMIT, as a measured choice under the documented step (think-k8vt), leaving room for 9 rows through 596 results at the P90 row of 4,761 bytes measured that day (1,998,165 projected). No later intake can move it again: the next must lighten the table, as think-v1qe did on 13 December (1,999,898 to 1,325,724 bytes) and Wave 6 PR 3 did on 28 December (deduplicating the rubric tooltips, 2,024,975 to 1,897,831). Measure the heaviest per-row parts first (prepared KaTeX in both tables, per-row attributes) and re-measure the page's timing.

## Notes

2026-12-29 (coord-1225), after review C of PR 1499 (C3): the room test now enforces its count. tests/test_overview.py's test_the_results_page_has_room_through_its_room_count asserts len(found) <= RESULTS_ROOM_THROUGH = 596 (review A, A2, fixed at 7ace313b60), so the register's 597th result turns frontend red, and its message says the ceiling, HARD_HTML_LIMIT = 2,000,000, does not move. PR 1499 takes the register to 587 results and #1498's PR (lane-as-1229, T-588 and T-589) to 589, which leaves 7 rows: one ordinary intake pass can use them. Raised to P1, since the next pass past 596 cannot merge until this lands; the lightening has to come first, and the count moves only with a re-measure of the page, its timing included.
Correction (coord-1225, after review D of PR 1499, D1): the room test runs in hosted CI's suite-b job, not frontend, so the 597th result turns suite-b red, and with it packing-required.

2026-12-29 (coord-1225): measured with devtools.check_page_budgets --pages results.html: 1,977,483 bytes at 592 results (PR 1503's head 81e84ea84b, 22,517 headroom); 2,004,306 at 601 results with lane AY's T-593 to T-601 (#1269's nine under A2) merged, 4,306 over HARD_HTML_LIMIT. Lane AY's registrations are held until this lands. Claimed for lane BC (lane-bc-1229, /home/user/wt-1229-bc at ce88244eb7, which holds AY's merge), to lighten the rows and re-measure bytes and timing; it becomes slice 3 with AY's registrations, under review-and-merge-prs.

2026-12-29 (coord-1225, from lane BC, lane-bc-1229, slice 3, not yet on main): lightened on branch lane-bc-1229, commit ac4a4fda55 (local, not pushed). Measured first with the new `devtools.measure_results_page bytes`, which reads the page as hosted CI's overview job writes it (`render_overview.results_page` plus `decorate_github_links`; the decoration adds 0 bytes to results.html, so `check_page_budgets` does not under-measure this page the way think-yfb2 found for news.html). At 601 results the heaviest repeated parts were prepared KaTeX (396,730 bytes, 364 rows), the significance meter's five classed bars (225,418 bytes, 375 a row, every row), credit cells (135,520) and semantic MathML (109,490). The bars became five bare `<i></i>` that site.css fills from the meter's `data-level` (`overview_sections.SIGNIFICANCE_BAR`): 2,004,306 to 1,837,786 bytes (-166,520), P90 row 4,736 to 4,460, gzip 137,296 to 133,088. Ceiling tightened to 1,900,000, room through 614 (13 rows), 36 rows (through 637) to HARD_HTML_LIMIT. Timing re-measured with `devtools.measure_results_page load` (check_site_rendering, measure_site_pages load, Chromium counters, and a new interaction probe for three sorts and two filters), baseline and candidate alternately twice: no change outside the shared host's noise.
