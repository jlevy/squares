---
type: is
id: is-01m9c5y639k2zabzgv3xrsahf7
title: "Decide D6: Large-n regularization policy for n > 324 (flip + regularize_grid_slack/3 + regularize_axis_components/2 vs evand-regularize)"
kind: task
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels:
  - decision
dependencies:
  - type: blocks
    target: is-01m9c66kbdzywfjnx3v0132yg1
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
review: null
created_at: 2026-12-09T01:15:56.904Z
updated_at: 2026-12-09T08:35:46.076Z
closed_at: 2026-12-09T08:35:46.076Z
close_reason: "Owner decision (2026-12-09): 'All regularization should be strict and consistent for all values of n' and 'We should apply our consistent rules everywhere, including on new ones from Evan Daniel.' Zero exemptions or relaxed tiers for n > 324: every count in 1..1024 must pass full strong regularization, flip regularization, and default_drawings --check-state zero-pending before landing on main rendered lists."
resolution: null
duplicate_of: null
---
Question (Open Question 2 in plan-2026-12-08-expand-coverage-to-1024.md): How should docs/project/policies/regularization-policy.md govern the ~406 non-grid counts in n = 325..1024? Options: (A, Recommended) Amend regularization-policy.md so flip_regularization (all 1,024 counts, ~14s) plus regularize_grid_slack/3 and regularize_axis_components/2 form the required strong pass above n = 324, with evand-regularize optional/capped above a size threshold (since evand-regularize 80-digit KKT Newton solves scale ~O(n^2.5-3) to hundreds-1000+ CPU-hours). (B) Require full evand-regularize runs for every n <= 1024. Accountable decider: owner (Joshua Levy).
