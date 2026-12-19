---
type: is
id: is-01m9zg08ftssbc224se9tgyfsr
title: "Intermittent CI failure: overview check fails with atlas.html 390px dark cls 0.392 (three PR heads on 16 Dec: 1c89a057 on PR 1282, efab60f1 on PR 1294, ba045400 on PR 1296; passes on main and on re-pushed heads)"
kind: bug
status: closed
priority: 2
version: 6
delegate: lane-cls
labels: []
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T13:17:24.858Z
updated_at: 2026-12-16T16:47:36.044Z
started_at: 2026-12-16T13:17:27.514Z
closed_at: 2026-12-16T16:47:36.043Z
close_reason: PR 1300 merged after independent review
resolution: null
duplicate_of: null
---

## Notes

2026-12-16 (lane-cls): diagnosis. Draft PR 1300, branch claude/fix-atlas-cls-flake, head de65ee5f00.

Measured by packing/devtools/check_site_rendering.py (the overview job's `check_site_rendering site --timing-mode report-only`). The harness is right; the page had two real layout shifts, counted only when Chromium paints a frame before the atlas scripts run. The three failing job logs (jobs 153272758738, 153418339372, 153435454228) each carry one shift entry at 119-132 ms with identical sources: .site-atlas-scales re-centred, .site-atlas-ranges (213,334)->(116,401), .site-atlas-legend y 367->434, footer out of the window.

Cause 1: the drawings chooser (overview_sections.atlas_drawing_tabs) arrived `hidden` and overview/atlas-view.js revealed it; at 390 px that wraps the controls onto two more lines (67 px). Cause 2: with a pose bundle the static rows are display:none, so .site-atlas-cells is empty until atlas-canvas.js mounts, and the footer stands in the window until then (0.209 alone at 390 px, 0.061 at 1280 px). Not a dark-mode or site-content dependence: 390 light fails at the same rate locally.

Local rates over 0.1 (pinned Chromium, site built as the job builds it): main 390 dark 30/40, 390 light 22/40, 4x CPU throttle 20/20; failing head efab60f1ff 4/40 dark and 4/40 light (quieter machine); chooser fix alone 6/60 (all 0.209), 30/30 at 4x; both fixes 0/60 dark, 0/60 light, 0/30 at 1280, 0/30 and 0/20 at 4x. Clean rebuild of the branch, job's command five times: atlas.html 0 in 20/20 measurements.

Fix: chooser in the first response, hidden only under @media (scripting: none); .site-atlas-cells min-block-size 100vh until data-atlas-canvas-stage. No JS changed; CLS_LIMIT, pages, settings unchanged; no retries. Two deterministic tests (atlas scripts refused) that fail on main. No-public-change record for the four papers (compare_paper_renders byte-identical).

Left open, not fixed: (a) under 4x throttle only, atlas.html 1280 read 0.147 in 2/40 (article 742->1216 px wide at ~1.9 s), cause not established, never seen hosted; (b) at container load ~8, results.html 1280 light read 0.101 and 0.126 in 2/5 runs of the job's command; (c) test_native_frontier_passes_the_unchanged_http_load_and_nojs_budgets fails here on longestTaskMs on the unmodified efab60f1ff tree too.

PRs 1294 and 1296 need nothing but a fresh CI run; until PR 1300 merges that run can fail the same way.

Hosted CI on de65ee5f00 (16 Dec, 15:05 UTC): overview and pages-required green, atlas.html 0 with no shift entry in all four settings. suite-c red, and packing-required with it, on a wall verdict only: tests/test_render_poster_n1024.py::test_site_posters_three_card_wiring_and_default_invariance 47.05 s against the 45 s per-test ceiling, on a runner that took 851.8 s for a shard recorded at 190.24 s; no test failed. Needs a fresh run; nothing was re-run. The two new tests are skipped on pull requests (their files are not in SITE_LAYOUT_TESTS and the suite shards have no browser), as the existing tests in those files are; they passed locally with SQPACK_REQUIRE_CHROMIUM=1.
2026-12-16 (lane-rev1300, independent review of PR 1300): verdict merge after the three commits pushed; head a60c3b95c6, hosted CI all green (31 success, 28 skipped, 0 failed; overview reads atlas.html 0 with no shift entry in all four settings; suite-c and packing-required green).

Diagnosis confirmed, on my own builds of the 1..1024 site (main at 2c49c014e2 and the branch), with the atlas's scripts delayed 0.4 s so the paint always comes first: main 390 px 0.3924 in 8 of 8 (dark and light), the same four sources as the failing jobs; 1280 px 0.0729. Causes apart: chooser already laid out, the empty tiles' box alone 0.2088 at 390 and 0.0608 at 1280; room reserved, the chooser's reveal alone 0.0188 and 0.0014; both fixes 0. So the empty box is the larger part and the only one over 0.1 alone; the test docstring that called the reveal "most of" the shift is corrected. Racing, unmodified gate procedure: main 390 dark 9 of 30 and light 7 of 20 at 0.3924, 15 of 15 at 4x CPU; branch 0 of 125, and 0 of 150 at 4x, 6x and 8x at 1280. The job's own command three times on the branch build: no failures, atlas.html 0 in 12 of 12.

Regressions looked for and not found: scripting off (chooser not shown, 17 of 17 rows, no reserved box, same as main); meta.json or either shard refused (data-atlas-canvas-failed, rows back, reservation gone); reduced motion, ?atlas=grid, ?size=small, ?max-n=324, ?view=embed, 390 to 2560 px wide and 900 to 1600 high (settled box never under a window, 0 shift); print (same as main once scripts ran); index.html. The two new browser tests: 3 of 3 passes on the branch, 6 of 6 cases fail on main's sources. Nothing in check_site_rendering, its probes or a workflow changed. The no-public-change record is the right kind: the site is never a release candidate, and check_release_impact names only overview_sections.py for the four papers.

Added (942d3074ac): a browser-free guard in tests/test_overview.py, in the quick lane (suite-b), since the two browser tests are skipped on every pull request and ran only after merge in integration-suites; it fails with the template reverted, the stylesheet reverted, or the reservation alone removed. Left for the coordinator or owner, not done: (1) moving the two browser tests onto the frontend job (the fuller guard; about 10 s and 3 s of call time here, the wiring test's fixture 22 s; that job's layout step ran 590 s against its 165 s ceiling on de65ee5f00, so it is a tier decision); (2) pre-existing and unchanged in kind: if the atlas's scripts never run while embed.js does (all three refused, or atlas-canvas.js alone), the static rows stay display:none for good; main shows no tiles there either, the branch shows a window-high empty box instead of nothing. A small follow-up is for atlas-grid.js to set data-atlas-canvas-failed when a pose bundle is declared and SiteAtlasCanvas is missing; (3) a browser without the scripting media feature (Chrome before 120, Safari before 17) with scripting off shows the inert chooser.

Residuals: results.html at 1280 light is pre-existing and separate: under 4x CPU main reads over 0.1 in 8 of 15 and the branch in 7 of 15 (table rows changing height), 0 of 10 unthrottled on both. The author's atlas.html 0.147 at 1280 under 4x did not reproduce in 150 throttled branch runs or 150 on main, so I could not establish its cause or whether it predates the branch.
