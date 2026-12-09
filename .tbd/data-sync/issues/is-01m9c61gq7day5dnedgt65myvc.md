---
type: is
id: is-01m9c61gq7day5dnedgt65myvc
title: "Phase 4: Build devtools.build_atlas_pose_bundle emitting split quantized binary pose shards (1..324 and 325..1024) and meta.json"
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane5-posebundle-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c63bpk7p793wyrghvyprsg
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:17:46.085Z
updated_at: 2026-12-09T02:18:05.591Z
started_at: 2026-12-09T01:50:03.268Z
closed_at: 2026-12-09T02:18:05.591Z
close_reason: Built devtools.build_atlas_pose_bundle + 30 tests (commit c97cd47d72) emitting byte-deterministic SQPB v1 binary pose shards (poses-1-324.bin 174 KiB gz, poses-325-1024.bin 1.12 MiB gz) and meta.json with verified procedural two-tone grids, flip-regularization, Regularized/Original switching, and --preview-evand 1024-scale benchmark support.
resolution: null
duplicate_of: null
---
Build a deterministic generator (packing/devtools/build_atlas_pose_bundle.py + tests) emitting compact quantized binary pose shards (atlas/poses-1-324.bin and atlas/poses-325-1024.bin) plus atlas/meta.json. Omit trivial grid squares (synthesized in JS from (n, k)), pre-index colors from sqpack/render/color.py (light/dark palette), carry offsets for both Regularized and Original views, and verify byte determinism via --check.
