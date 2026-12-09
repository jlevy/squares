---
type: is
id: is-01m9c602pz6h348d7b4sqvnz4s
title: "Phase 2: Assemble and exact-verify Tier A/B baselines (grids, Goebel, Friedman off-centre, 18 L-border recipes, 17 monotonicity gaps)"
kind: task
status: closed
priority: 1
version: 5
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane7-baselines-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c62jfpmh18408sz33ypxre
  - type: blocks
    target: is-01m9c64gc5z5cratjdtf6kew29
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:16:58.973Z
updated_at: 2026-12-09T02:58:16.981Z
started_at: 2026-12-09T02:19:03.098Z
closed_at: 2026-12-09T02:58:16.981Z
close_reason: Built devtools.assemble_n1024_baselines + 10 verification tests (commit 9ba0758ece). Exact-verified 9/9 Friedman off-centre Q(sqrt(2)) packings (5 strict BH/Goebel improvements at n=367,368,626,848,849), 47/47 Goebel constructions (27/27 goebel_only), 18/18 L-border recipes on both Q routes (0 drift), and 17/17 monotonicity deletions on both Q routes, with --export-witnesses-dir staging 65 schema-validated Witness/v2 files outside Git.
resolution: null
duplicate_of: null
---
Assemble and verify all in-repo / analytical n = 325..1024 baselines: (1) exact grids; (2) 28 Goebel-only constructions (goebel_construction.py); (3) Friedman off-centre exact Q(sqrt(2)) witnesses via packing/cases/gobel_offcentre/packing.py (immediately beating our current frontier at n = 368, 626 Kingbird record, and 849); (4) materialize explicit exact witnesses for all 18 L-border recipes in current beyond_horizon_claims via construction_checker; (5) tighten the 17 monotonicity-gap counts where no better packing arrives.
