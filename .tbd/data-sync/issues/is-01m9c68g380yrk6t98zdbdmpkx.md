---
type: is
id: is-01m9c68g380yrk6t98zdbdmpkx
title: "Phase 5: Implement direct cairocffi vector PDF and grouped-path SVG pipeline for known-best-1-1024 (137.3 x 97.7 in)"
kind: task
status: open
priority: 2
version: 2
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels: []
dependencies:
  - type: blocks
    target: is-01m9c696amrppsrnkc2fc27mpe
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:21:34.822Z
updated_at: 2026-12-09T01:21:57.586Z
---
Final phase (phased in after Phases 1-4 are working; 1..324 PDF stays active until then): implement direct cairocffi vector PDF export for known-best-1-1024 (32 x 63 triangle, 13,181 x 9,379 units, 137.30 x 97.70 in / 9,886 x 7,034 pt — natively inside PDF 1.7 limit without 80 MB intermediate SVG XML OOM) and compact color-grouped <path> SVG export (~12 MB raw / ~2.2 MB gz), preserving data-date and receipt contracts.
