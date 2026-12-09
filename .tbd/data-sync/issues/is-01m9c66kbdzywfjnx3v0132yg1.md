---
type: is
id: is-01m9c66kbdzywfjnx3v0132yg1
title: "Phase 3: Run flip_regularization across n = 1..1024 and settle non-grid regularization batches under D6 policy"
kind: task
status: in_progress
priority: 1
version: 4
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
created_at: 2026-12-09T01:20:32.620Z
updated_at: 2026-12-09T21:39:18.182Z
started_at: 2026-12-09T21:39:18.180Z
---
Run flip_regularization across all 1,024 counts (~14s total), settle exact-grid counts as regular-as-published, and settle ~406 non-grid counts in reviewable batches under the owner-approved D6 regularization policy (think-68js), hosting regularized .yaml.gz views in tar.xz shards via sqpack.hosted_data.
