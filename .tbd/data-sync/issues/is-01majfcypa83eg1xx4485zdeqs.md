---
type: is
id: is-01majfcypa83eg1xx4485zdeqs
title: "News math typography: replace all Unicode and code-formatted fake math in News titles and prose with LaTeX and add validation check"
kind: bug
status: closed
priority: 1
version: 3
delegate: gemini-news-editorial-cleanup
labels: []
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-23T22:12:26.441Z
updated_at: 2026-12-23T23:29:59.648Z
started_at: 2026-12-23T22:12:27.216Z
closed_at: 2026-12-23T23:29:59.648Z
close_reason: "PR #1403 passed 31/31 hosted CI checks and merged to main (proportional News prose with quiet license footer, full LaTeX math across all News titles/prose, and automated validation guards)"
resolution: null
duplicate_of: null
---
Per owner review (2026-12-23): News titles and prose contain partially formatted math mixing LaTeX, Unicode symbols (², √, ≥, ≤, ×, −), plain text ('s(30) = 6'), and inline code backticks ('n = 30'). Convert every mathematical expression in packing/site-changelog.yaml titles, summaries, and details to proper LaTeX ($...$), and add a fast automated check preventing raw Unicode or backticked fake math in News titles/prose.
