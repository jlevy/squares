---
type: is
id: is-01mahssz4g3ccx549vzh6y5pcw
title: Clarify Figure 3 (c*(k) crossover map) labels, leader lines, and dotted-line legend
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
created_at: 2026-12-23T15:55:04.207Z
updated_at: 2026-12-23T17:42:41.711Z
started_at: 2026-12-23T15:55:04.970Z
closed_at: 2026-12-23T17:42:41.711Z
close_reason: Clarified Figure 3 (cstar_crossover_svg) with a 2-row stroke legend, separated Karakus Omega(k^(3/8)) slope ray, direct leader lines + curve anchor dots for all callouts, and Ryu A-010 label (0 label overlaps) on Layer 3 (bbf063e7); CI green.
resolution: null
duplicate_of: null
---
Improve cstar_crossover_svg() in packing/devtools/render_asymptotics.py so every label is unmistakably linked to its curve (direct placement + explicit leader lines/anchors) and dotted/dashed lines (crossover guides, ineffective Karakuş slope) are clearly explained in a compact legend.
