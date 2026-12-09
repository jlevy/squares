---
type: is
id: is-01m9c5tf73z8xek9yz42z446ad
title: "Phase 1: Build devtools.audit_n1024_sources and publish n = 1..1024 source and evand inventory"
kind: task
status: closed
priority: 1
version: 7
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane4-audit-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c5zrg8sx5728mtzwxrqgn9
  - type: blocks
    target: is-01m9c602pz6h348d7b4sqvnz4s
  - type: blocks
    target: is-01m9c60sg9jyg0wtqqey32w0er
  - type: blocks
    target: is-01m9c62xp13c46axpx7nfhtjge
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:13:55.167Z
updated_at: 2026-12-09T02:18:05.069Z
started_at: 2026-12-09T01:24:47.752Z
closed_at: 2026-12-09T02:18:05.069Z
close_reason: Built devtools.audit_n1024_sources (23 tests passing) and published docs/project/research/research-2026-12-08-n1024-source-inventory.md registered in document-map.yaml, README.md, SYNOPSIS.md, and t007-consumer-audit.json (commit afc9d1ce08).
resolution: null
duplicate_of: null
---
Build a maintained OR-1 auditing tool (packing/devtools/audit_n1024_sources.py + tests) that cross-tabulates every count n = 1..1024 across frontier/n-*.md, source-coverage.yaml beyond_horizon_claims, classical constructions (grid, goebel_construction, gobel_offcentre Friedman off-centre), evand/square-packing (frontier.json, frontier.bin, index.json, search/exact/, lower_bounds.json), and universal lower bounds (T-083, T-084, T-086, T-064, T-081, T-298, T-180). Generate and retain the structured n = 1..1024 source-inventory report under docs/project/research/.
