---
type: is
id: is-01m9c62xp13c46axpx7nfhtjge
title: "Phase 2: Systematically review and import all 406 n = 325..1024 packings and 5 claim-only entries from evand/square-packing and 11 Kaggle notebooks"
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane10-packings-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c64gc5z5cratjdtf6kew29
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:18:32.127Z
updated_at: 2026-12-09T22:14:13.983Z
started_at: 2026-12-09T21:39:17.783Z
closed_at: 2026-12-09T22:14:13.983Z
close_reason: "Reviewed and imported all 406 non-grid n=325..1024 packings and 5 claim-only entries from evand/square-packing + upstream sources via devtools.assemble_n1024_packings: 700/700 two-route exact verified, median delta +5.88e-12 vs evand (57 strictly improved), 0 monotonicity/lower-bound violations, staged for GCS sync."
resolution: null
duplicate_of: null
---
Systematically review and import all 406 non-grid n = 325..1024 public packings (378 across 11 Kaggle notebooks, 19 franciscouzo, 6 Ellsworth, 3 lightningv08) and 5 claim-only Kaggle counts (605, 762, 819, 877, 1000) from evand/square-packing (06d9a45). Acquire primary upstream exports where available and polish/exact-certify rational Witness/v2 records on both maintained exact routes per DEC-3 (think-xf87), carrying full upstream credits (cr.who, cr.url, cr.date, evand@06d9a45) and keeping unverified Kaggle leaderboard claims strictly separated from verified public packings.
