---
type: is
id: is-01majfcypa83eg1xx4485zdeqs
title: "News math typography: replace all Unicode and code-formatted fake math in News titles and prose with LaTeX and add validation check"
kind: bug
status: in_progress
priority: 1
version: 2
delegate: gemini-news-editorial-cleanup
labels: []
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-23T22:12:26.441Z
updated_at: 2026-12-23T22:12:27.216Z
started_at: 2026-12-23T22:12:27.216Z
---
Per owner review (2026-12-23): News titles and prose contain partially formatted math mixing LaTeX, Unicode symbols (², √, ≥, ≤, ×, −), plain text ('s(30) = 6'), and inline code backticks ('n = 30'). Convert every mathematical expression in packing/site-changelog.yaml titles, summaries, and details to proper LaTeX ($...$), and add a fast automated check preventing raw Unicode or backticked fake math in News titles/prose.
