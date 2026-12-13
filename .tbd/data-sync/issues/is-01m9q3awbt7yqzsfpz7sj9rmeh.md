---
type: is
id: is-01m9q3awbt7yqzsfpz7sj9rmeh
title: "Validate #1228: independent check of the corner and wall tests and the small-tilt check for k >= 12"
kind: task
status: open
priority: 2
version: 2
labels: []
dependencies:
  - type: blocks
    target: is-01m9pr6xycrcv5aybrn8tzmdrc
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
created_at: 2026-12-13T07:02:05.945Z
updated_at: 2026-12-13T07:02:07.676Z
---
Held by the stage 4 review of #1228: the corner and wall tests (P4, P5) and Section 5's small-tilt check for field8.txt and field16.txt were replayed with the source's coverage.cpp and wall.cpp only. Needs a clean-room branch and bound over the assembled density (about 1,600 rectangles coarse, 21,000 fine, 82 to 84 angular bins) and a per-row first-moment check, written and frozen first; the source's replay took 514 and 966 CPU-s. Subset: the coarse corner test at k = 12. Records #1228; import bead think-rm6v.
