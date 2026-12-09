---
type: is
id: is-01m9c64gc5z5cratjdtf6kew29
title: "Phase 3: Stage OR-18 hosted tar.xz witness shards for n = 325..1024 via devtools.hosted_shards"
kind: task
status: open
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels: []
dependencies:
  - type: blocks
    target: is-01m9c65naqp7py56jn4skmemzz
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:19:24.017Z
updated_at: 2026-12-09T21:28:39.194Z
---
Package exact rational Witness/v2 files for non-grid n = 325..1024 into SHA-256-checked tar.xz shards (packing/hosted/known-best-325-1024-v1.yaml) via devtools.hosted_shards and devtools.hosted_data, keeping bulk witnesses and per-n house/regularized SVGs out of Git per OR-18 and D3 (think-0hky). Wire witness reader support for hosted shards and procedural exact grids.

## Notes

Updated per think-0hky resolution: stage n = 325..1024 witnesses, strict regularized views, and pose bundles into immutable receipted partitions in gs://squaremath-org/squaremath/ via devtools.sync_storage (sqpack.storage pluggable backend), keeping Git free of bulk blobs.
