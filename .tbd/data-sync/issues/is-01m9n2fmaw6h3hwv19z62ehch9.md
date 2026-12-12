---
type: is
id: is-01m9n2fmaw6h3hwv19z62ehch9
title: "Atlas canvas: mobile/small-width preview arc zoom-out and equal-width gray/black outer frames"
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: lane-d-canvas-arc-frames
labels: []
dependencies:
  - type: blocks
    target: is-01m9n2fnfhz9mbza07vvqppjge
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-12T12:08:44.123Z
updated_at: 2026-12-12T12:32:13.631Z
started_at: 2026-12-12T12:08:57.889Z
closed_at: 2026-12-12T12:32:13.631Z
close_reason: "Completed in atlas-canvas.js: uniform CSS-space frameStrokeWidth for gray reference L-perimeter and black container outline (verified <0.18px optical parity at Retina DPR 2 in Light/Dark), and added one extra XS zoom-out tier (2/3 step) on narrow/mobile viewports (<=768px) at maxN=1024 ramping to ~81.7% of scroll while keeping desktop >=1200px and maxN=324 unchanged. browser floor, check_probes, check_no_embedded_js, and 16/16 Playwright tests passed."
resolution: null
duplicate_of: null
---
