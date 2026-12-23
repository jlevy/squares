---
type: is
id: is-01maht3j78zyfs5vxfc3cssqdy
title: Conform asymptotics figures/callouts to square-corner design system and enforce border/radius tokens in tests
kind: task
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-polish-merge
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
review: null
created_at: 2026-12-23T16:00:18.663Z
updated_at: 2026-12-23T17:42:42.081Z
started_at: 2026-12-23T16:00:19.576Z
closed_at: 2026-12-23T17:42:42.081Z
close_reason: "Defined --site-surface-radius: 0 and --site-surface-border tokens in site.css, removed ad-hoc 0.35rem radii and decorative 3px left callout stripe, documented Borders and corners in paper-design.md, and added cross-stylesheet contract test in test_site_glyphs.py on Layer 3 (bbf063e7); CI green."
resolution: null
duplicate_of: null
---
Remove generic rounded corners and decorative left accent border on .site-asym-figure and .site-asym-callout; derive surface/border/radius from shared design-system CSS variables; document in paper-design.md and add automated CSS contract enforcement so ad-hoc border-radius and decorative callout left borders cannot recur.
