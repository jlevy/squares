---
type: is
id: is-01mahsq9azxfg874wtyth1wxe1
title: Tighten wrapping behavior and line-height for site chips on Asymptotic Frontier
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-polish-merge
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
review: null
created_at: 2026-12-23T15:53:36.350Z
updated_at: 2026-12-23T17:42:41.340Z
started_at: 2026-12-23T15:53:37.895Z
closed_at: 2026-12-23T17:42:41.340Z
close_reason: Rendered Theme column as regular text (.site-asym-theme), kept short chips single-line with no mid-word splits, and restricted long-chip wrapping to --paper-heading-leading (1.15) with test_overview.py leading contract updated on Layer 3 (bbf063e7); CI green.
resolution: null
duplicate_of: null
---
Render long Theme labels in Sections 3b/4 as clean regular text (not chips); keep short chips single-line (white-space: nowrap); allow wrapping only on long chips (e.g. Effective in principle, Ineffective constant) using the site's tight --paper-heading-leading (1.15) line-height.
