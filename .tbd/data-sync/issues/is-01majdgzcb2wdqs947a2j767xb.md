---
type: is
id: is-01majdgzcb2wdqs947a2j767xb
title: "Efficiency: fast local pre-push gate for site/renderer PRs (check_site_scripts, check_documentation, check_release_impact, suite_files, HTML byte budgets, and per-test call wall)"
kind: task
status: closed
priority: 2
version: 4
delegate: gemini-stack-3-prepush
labels: []
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-23T21:39:41.066Z
updated_at: 2026-12-24T14:16:20.806Z
started_at: 2026-12-24T10:06:54.970Z
closed_at: 2026-12-24T14:16:20.806Z
close_reason: "Merged PR #1427 (stack/3-fast-prepush-gate) and PR #1430 (stack/4-historical-timeline) into main at 198425a via gh stack merge 1428 (both 31/31 hosted CI checks green): worktree-safe packing-validate --pre-push tier + check_page_budgets, revised epistemics.md historical timeline policy, asymptotic & historical-tie schema/checker support, T-477..T-529 pre-project historical backfill (529 total results, 1975-2026), and By-Year broken-axis All-Time activity chart."
resolution: null
duplicate_of: null
---
Retrospective from PR #1398 (2026-12-23): four separate 15-minute CI round-trips were spent catching checks that each run in <10s locally: (1) check_site_scripts family registration, (2) check_documentation / render_document_map, (3) check_release_impact --baseline-ref origin/main, (4) suite_files check unrecorded shard share and HTML byte budgets (news.html < 700 KB), and (5) per-test wall blowup when news_page() called uncached overview_data.load() (~40s) inside a 15-call loop in test_changelog.py. Action items: (a) make packing-validate work cleanly in linked worktrees (resolve repo root from cwd/git-toplevel rather than symlinked .venv), (b) run all 5 fast static/budget checks in one sub-15s pre-push step without short-circuiting so all failures surface at once, (c) enforce a local per-test wall warning (e.g. >5s) in --edit / targeted pytest runs so accidental O(N) heavy-loader calls fail immediately locally rather than after 15 minutes on hosted CI, and (d) investigate why overview_data.load() takes ~40s uncached.

## Notes

Guideline & process retrospective (reviewing tbd general-testing-rules & ci-and-gates-rules after PR #1398):
1. Non-short-circuiting fast pre-push tier (<15s): run check_site_scripts, check_documentation, check_release_impact --baseline-ref origin/main, suite_files check, check_colour_tokens, check_no_embedded_js, ruff, basedpyright, biome, tsc in one pass without short-circuiting so all contract misses surface together before pushing.
2. Worktree-safe unified gate: packing-validate must resolve REPO/ROOT from cwd/git-toplevel rather than symlinked .venv; never fall back to ad-hoc hand-picked checks when the unified gate fails to launch.
3. Local duration as a hard defect signal (candidate addition to general-testing-rules): run targeted pytest with --durations=5 during development; treat any unit test >2s (e.g. 3m48s for 5 tests when overview_data.load() took ~40s uncached) as an immediate performance defect to profile before pushing.
4. Caller latency audit: whenever adding a data load to an existing renderer/helper (like news_page()), grep all test callers (test_changelog.py called news_page() 15x in a loop) and stay within its latency class (0.3s mtime-cached results.yaml vs 40s overview_data.load()).
5. Fast single-page HTML byte-budget checks: expose per-page budget assertions (<2s) in the fast tier instead of waiting 7 minutes for Certificate page / overview.
