---
type: is
id: is-01m9qw15y3tn6hqk30436fkbn5
title: Clean 1024 PDF header, swap legend columns, and restore contributor credits
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: coord-pdf-credits
labels: []
dependencies:
  - type: blocks
    target: is-01m9qry8fc7awa7n6jsvs1xb1x
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-13T14:13:42.440Z
updated_at: 2026-12-13T15:03:19.118Z
started_at: 2026-12-13T14:15:07.594Z
closed_at: 2026-12-13T15:03:19.118Z
close_reason: Dropped range subtitle and inch dimensions from render_poster_n1024.py (verified absent across all PDFs), swapped legend columns (colors/angles/contacts/deg/recent on left, O/=/≈/R on right), wired softschema PosterCredits/v1 categorized credits (77 entries), and implemented balanced diagonal-contour ragged-right wrapping mirroring the triangle. Rebuilt v7, pushed & verified posters/n-1-1024/v7 in GCS, refreshed preview, and opened v7 PDF in Preview.
resolution: null
duplicate_of: null
---
On n=1..1024 poster (render_poster_n1024.py): (1) drop 'n = 1 to 1,024' subtitle and '· W × H in' inch dimensions (ensure no PDF emits either), (2) swap the two legend columns so colors/angles/contacts/degree/recent-result are column 1 (left) and O/=/≈/R are column 2 (right), (3) restore full contributor credits by overall type (best packings, lower bounds, optimality proofs, Lean formalizations across 1..1024), and (4) shape the upper-left text block's ragged-right edge (via judicious paragraph order and per-line measure wrapping) to mirror the diagonal slope of the triangle of squares. Rebuild v7, sync to GCS, refresh preview, visually verify, open in Preview, and pass CI on Draft PR #1204.
