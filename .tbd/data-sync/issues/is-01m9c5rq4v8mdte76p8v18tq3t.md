---
type: is
id: is-01m9c5rq4v8mdte76p8v18tq3t
title: "Phase 1: Optimize sqpack/render/color.py _full_side_contacts with exact spatial bucketing"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane1-color-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c61gq7day5dnedgt65myvc
  - type: blocks
    target: is-01m9c68501jg2jb85nk16b8p2x
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:12:57.750Z
updated_at: 2026-12-09T02:18:03.449Z
started_at: 2026-12-09T01:23:56.357Z
closed_at: 2026-12-09T02:18:03.449Z
close_reason: Implemented exact integer-cell spatial bucketing with sweep-and-prune fallback in sqpack/render/color.py:_full_side_contacts (commit afc9d1ce08). Verified exact across all 324 known-best witnesses, 5/5 new tests in test_color_spatial_bucketing.py, ~53x faster box-pair scan at n=1024, ~2x faster default_drawings.
resolution: null
duplicate_of: null
---
Replace the unbucketed O(n^2) double loop in packing/src/sqpack/render/color.py:_full_side_contacts (L661-688) with provably equivalent exact spatial bucketing over outward-rounded Decimal boxes. Eliminates the 31.47x pair-check cliff across build_known_best_atlas, render_regularized_atlas, and default_drawings (currently 135.8s in --records). Add equivalence regression test over existing packings.
