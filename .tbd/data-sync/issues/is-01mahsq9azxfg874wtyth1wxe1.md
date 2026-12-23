---
type: is
id: is-01mahsq9azxfg874wtyth1wxe1
title: Tighten wrapping behavior and line-height for site chips on Asymptotic Frontier
kind: task
status: in_progress
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-polish-merge
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
created_at: 2026-12-23T15:53:36.350Z
updated_at: 2026-12-23T15:56:50.393Z
started_at: 2026-12-23T15:53:37.895Z
---
Render long Theme labels in Sections 3b/4 as clean regular text (not chips); keep short chips single-line (white-space: nowrap); allow wrapping only on long chips (e.g. Effective in principle, Ineffective constant) using the site's tight --paper-heading-leading (1.15) line-height.
