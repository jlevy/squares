---
type: is
id: is-01m9c68g380yrk6t98zdbdmpkx
title: "Phase 5: Implement direct cairocffi vector PDF and grouped-path SVG pipeline for known-best-1-1024 (137.3 x 97.7 in)"
kind: task
status: closed
priority: 2
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane15-poster-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c696amrppsrnkc2fc27mpe
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:21:34.822Z
updated_at: 2026-12-09T23:16:44.585Z
started_at: 2026-12-09T22:20:20.311Z
closed_at: 2026-12-09T23:16:44.585Z
close_reason: Implemented direct cairocffi vector PDF (137.3 x 97.7 in, 9.73 MB in 11.96s at 160 MB RSS), color-grouped <path> SVG (11.49 MB raw / 1.67 MB gz, 37.1x compression), and quantized <1 MB PNG poster engine in packing/devtools/render_poster_n1024.py (commit 33ab3c6fbf, 7/7 pytest); active 1..324 print PDF remains untouched until Phase 5 integration.
resolution: null
duplicate_of: null
---
Final phase (phased in after Phases 1-4 are working; 1..324 PDF stays active until then): implement direct cairocffi vector PDF export for known-best-1-1024 (32 x 63 triangle, 13,181 x 9,379 units, 137.30 x 97.70 in / 9,886 x 7,034 pt — natively inside PDF 1.7 limit without 80 MB intermediate SVG XML OOM) and compact color-grouped <path> SVG export (~12 MB raw / ~2.2 MB gz), preserving data-date and receipt contracts.
