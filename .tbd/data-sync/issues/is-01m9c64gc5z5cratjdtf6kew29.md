---
type: is
id: is-01m9c64gc5z5cratjdtf6kew29
title: "Phase 3: Stage OR-18 hosted tar.xz witness shards for n = 325..1024 via devtools.hosted_shards"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-coord-n1024-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c65naqp7py56jn4skmemzz
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:19:24.017Z
updated_at: 2026-12-10T03:11:38.359Z
started_at: 2026-12-09T22:14:14.382Z
closed_at: 2026-12-10T03:11:38.359Z
close_reason: "Synced and verified all bulk n=325..1024 artifacts as immutable receipted partitions in gs://squaremath-org/squaremath/ (witnesses/v1: 701 files 75.57 MB, regularized/v1: 1,078 files 24.91 MB, pose-bundles/n-1-1024-v1: 3 files 4.99 MB verified --full, frontier-records/v1: 700 files 3.12 MB, posters/n-1-1024/v1: 4 files 21.62 MB verified --full, plus baselines/v1 and pose-bundles/n-1-324-v1), keeping Git free of bulk blobs per OR-18 and logging every partition in docs/project/guides/object-storage.md."
resolution: null
duplicate_of: null
---
Package exact rational Witness/v2 files for non-grid n = 325..1024 into SHA-256-checked tar.xz shards (packing/hosted/known-best-325-1024-v1.yaml) via devtools.hosted_shards and devtools.hosted_data, keeping bulk witnesses and per-n house/regularized SVGs out of Git per OR-18 and D3 (think-0hky). Wire witness reader support for hosted shards and procedural exact grids.

## Notes

Updated per think-0hky resolution: stage n = 325..1024 witnesses, strict regularized views, and pose bundles into immutable receipted partitions in gs://squaremath-org/squaremath/ via devtools.sync_storage (sqpack.storage pluggable backend), keeping Git free of bulk blobs.
