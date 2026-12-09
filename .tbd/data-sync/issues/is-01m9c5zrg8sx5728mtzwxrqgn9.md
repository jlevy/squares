---
type: is
id: is-01m9c5zrg8sx5728mtzwxrqgn9
title: "Phase 2: Refresh stale watch reads and add missing watches for n = 325..1024 sources"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane11-watches-reg-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c62jfpmh18408sz33ypxre
  - type: blocks
    target: is-01m9c62xp13c46axpx7nfhtjge
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:16:48.517Z
updated_at: 2026-12-09T22:06:34.732Z
started_at: 2026-12-09T21:39:16.927Z
closed_at: 2026-12-09T22:06:34.732Z
close_reason: Refreshed intake-watch.yaml with dated 2026-12-09 reads for franciscouzo, Mishapolk, GeiserX, karimi, and evand/square-packing (commit committed on squares_coverage_n1024; validate_schemas and 95 test_intake_sweep tests passing).
resolution: null
duplicate_of: null
---
Refresh stale watch reads in packing/campaign/intake-watch.yaml and source-coverage.yaml (franciscouzo/square-packing stale since Oct 31, Mishapolk/square-packing-records stale since Oct 31, kingbird-current stale since Oct 5, RobertBarnettProjects stale since Oct 12, chelokot stale since Oct 23) and add missing watch entries for GeiserX/squares-in-squares, amundsk gists (#798, #819), mohsensbu-jpg/square_packing_records_karimi, and evand/square-packing@06d9a45 Frontier dataset.
