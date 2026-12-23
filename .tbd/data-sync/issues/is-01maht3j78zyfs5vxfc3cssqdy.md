---
type: is
id: is-01maht3j78zyfs5vxfc3cssqdy
title: Conform asymptotics figures/callouts to square-corner design system and enforce border/radius tokens in tests
kind: task
status: in_progress
priority: 1
version: 2
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-polish-merge
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
created_at: 2026-12-23T16:00:18.663Z
updated_at: 2026-12-23T16:00:19.577Z
started_at: 2026-12-23T16:00:19.576Z
---
Remove generic rounded corners and decorative left accent border on .site-asym-figure and .site-asym-callout; derive surface/border/radius from shared design-system CSS variables; document in paper-design.md and add automated CSS contract enforcement so ad-hoc border-radius and decorative callout left borders cannot recur.
