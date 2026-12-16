---
type: is
id: is-01m9zg08ftssbc224se9tgyfsr
title: "Intermittent CI failure: overview check fails with atlas.html 390px dark cls 0.392 (three PR heads on 16 Dec: 1c89a057 on PR 1282, efab60f1 on PR 1294, ba045400 on PR 1296; passes on main and on re-pushed heads)"
kind: bug
status: in_progress
priority: 2
version: 4
delegate: lane-cls
labels: []
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T13:17:24.858Z
updated_at: 2026-12-16T15:07:03.325Z
started_at: 2026-12-16T13:17:27.514Z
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
