---
type: is
id: is-01m9c66kbdzywfjnx3v0132yg1
title: "Phase 3: Run flip_regularization across n = 1..1024 and settle non-grid regularization batches under D6 policy"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane11-watches-reg-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c68501jg2jb85nk16b8p2x
  - type: blocks
    target: is-01m9c68g380yrk6t98zdbdmpkx
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:20:32.620Z
updated_at: 2026-12-10T03:07:48.427Z
started_at: 2026-12-09T21:39:18.180Z
closed_at: 2026-12-10T03:07:48.427Z
close_reason: "Completed strict strong regularization + exact two-route GMP verification + D4 flip regularization across all 700 counts n=325..1024 (pending=0, exempt=0, regularization-owed=0, zero unsettled wall-timeout fallbacks): 376 strictly regularized (94.7% of non-grid packings), 303 regular-as-published (294 canonical grids + 9 already-regular), 21 decided-no-better; uneven_axis 92,593->33,241 (-64.1%), near_axis 21,111->4,346 (-79.4%), house_total 1,226,806->1,490,893 (+264,087 contacts); 700/700 flip-regularized (500 identity, 200 turned). Also added exact 2D spatial index to regularize_axis_components.py (8.3x faster at n=800, commit 67d8c4564b)."
resolution: null
duplicate_of: null
---
Run flip_regularization across all 1,024 counts (~14s total), settle exact-grid counts as regular-as-published, and settle ~406 non-grid counts in reviewable batches under the owner-approved D6 regularization policy (think-68js), hosting regularized .yaml.gz views in tar.xz shards via sqpack.hosted_data.
