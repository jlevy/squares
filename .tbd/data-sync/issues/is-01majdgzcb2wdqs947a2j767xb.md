---
type: is
id: is-01majdgzcb2wdqs947a2j767xb
title: "Efficiency: fast local pre-push gate for site/renderer PRs (check_site_scripts, check_documentation, check_release_impact, suite_files, HTML byte budgets, and per-test call wall)"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-23T21:39:41.066Z
updated_at: 2026-12-23T21:39:41.066Z
---
Retrospective from PR #1398 (2026-12-23): four separate 15-minute CI round-trips were spent catching checks that each run in <10s locally: (1) check_site_scripts family registration, (2) check_documentation / render_document_map, (3) check_release_impact --baseline-ref origin/main, (4) suite_files check unrecorded shard share and HTML byte budgets (news.html < 700 KB), and (5) per-test wall blowup when news_page() called uncached overview_data.load() (~40s) inside a 15-call loop in test_changelog.py. Action items: (a) make packing-validate work cleanly in linked worktrees (resolve repo root from cwd/git-toplevel rather than symlinked .venv), (b) run all 5 fast static/budget checks in one sub-15s pre-push step without short-circuiting so all failures surface at once, (c) enforce a local per-test wall warning (e.g. >5s) in --edit / targeted pytest runs so accidental O(N) heavy-loader calls fail immediately locally rather than after 15 minutes on hosted CI, and (d) investigate why overview_data.load() takes ~40s uncached.
