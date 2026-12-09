---
type: is
id: is-01m9c63bpk7p793wyrghvyprsg
title: "Phase 4: Implement Canvas 2D tiled/LOD atlas renderer with 60fps scroll-follow, Grid/Triangle FLIP, and case-popover integration"
kind: task
status: in_progress
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane6-canvas-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c64ygrp3dyj16h4gtd74fm
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
created_at: 2026-12-09T01:18:46.481Z
updated_at: 2026-12-09T02:19:02.615Z
started_at: 2026-12-09T02:19:02.601Z
---
Build the viewport-sized DPR-aware Canvas 2D tiled/LOD atlas renderer (atlas-canvas.js / strict TS module under browser floor + Node tests) consuming poses-1-324.bin / poses-325-1024.bin and meta.json. Implement 2^(1/4)-stepped LOD offscreen tile cache with octave supersampling, LRU memory cap, time-sliced raster pump, 60fps scroll-following sticky stage (preserving curve/spanAt/zoomAlong/followLeft/sideways with calibrated 32-row runway), Grid<->Triangle and S/M/L/XL and Row/Fixed/Global and Regularized/Original animations, O(1) hit-testing into case-popover.js, ARIA roving keyboard navigation, and static HTML/no-JS fallback.
