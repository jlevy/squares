---
type: is
id: is-01m9c5zrg8sx5728mtzwxrqgn9
title: "Phase 2: Refresh stale watch reads and add missing watches for n = 325..1024 sources"
kind: task
status: open
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels: []
dependencies:
  - type: blocks
    target: is-01m9c62jfpmh18408sz33ypxre
  - type: blocks
    target: is-01m9c62xp13c46axpx7nfhtjge
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:16:48.517Z
updated_at: 2026-12-09T01:18:32.127Z
---
Refresh stale watch reads in packing/campaign/intake-watch.yaml and source-coverage.yaml (franciscouzo/square-packing stale since Oct 31, Mishapolk/square-packing-records stale since Oct 31, kingbird-current stale since Oct 5, RobertBarnettProjects stale since Oct 12, chelokot stale since Oct 23) and add missing watch entries for GeiserX/squares-in-squares, amundsk gists (#798, #819), mohsensbu-jpg/square_packing_records_karimi, and evand/square-packing@06d9a45 Frontier dataset.
