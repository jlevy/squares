---
type: is
id: is-01m9qw15y3tn6hqk30436fkbn5
title: Clean 1024 PDF header, swap legend columns, and restore contributor credits
kind: task
status: in_progress
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: coord-pdf-credits
labels: []
dependencies:
  - type: blocks
    target: is-01m9qry8fc7awa7n6jsvs1xb1x
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
created_at: 2026-12-13T14:13:42.440Z
updated_at: 2026-12-13T14:16:50.393Z
started_at: 2026-12-13T14:15:07.594Z
---
On n=1..1024 poster (render_poster_n1024.py): (1) drop 'n = 1 to 1,024' subtitle and '· W × H in' inch dimensions (ensure no PDF emits either), (2) swap the two legend columns so colors/angles/contacts/degree/recent-result are column 1 (left) and O/=/≈/R are column 2 (right), (3) restore full contributor credits by overall type (best packings, lower bounds, optimality proofs, Lean formalizations across 1..1024), and (4) shape the upper-left text block's ragged-right edge (via judicious paragraph order and per-line measure wrapping) to mirror the diagonal slope of the triangle of squares. Rebuild v7, sync to GCS, refresh preview, visually verify, open in Preview, and pass CI on Draft PR #1204.
