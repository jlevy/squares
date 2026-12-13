---
type: is
id: is-01m9qwmqrz96rstst05ap5wbs7
title: Structure poster credits systematically with softschema contract and registry
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: lane-i-softschema-credits
labels: []
dependencies:
  - type: blocks
    target: is-01m9qw15y3tn6hqk30436fkbn5
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-13T14:24:23.314Z
updated_at: 2026-12-13T14:51:30.573Z
started_at: 2026-12-13T14:24:41.028Z
closed_at: 2026-12-13T14:51:30.573Z
close_reason: Created softschema-enforced PosterCredits/v1 contract (poster-credits.schema.yaml + poster-credits.yaml with 77 unique entries across packings/lower_bounds/optimality/formalizations), reusable devtools.poster_credits assembler/validator wired into validate_schemas.py, and 17 passing unit tests (1407 equivalence tests, softschema 0.8.0 valid, 69 suite-file-costs tests, ruff + basedpyright clean).
resolution: null
duplicate_of: null
---
Create a softschema-enforced structured credits contract (packing.squares:PosterCredits/v1: packing/atlas/known-best/poster-credits.schema.yaml + packing/atlas/known-best/poster-credits.yaml) and reusable Python assembler/validator (packing/devtools/poster_credits.py), wired into validate_schemas.py and tested in test_poster_credits.py. Systematically resolve identities via packing/contributors/people/*.md (e.g. chelokot -> Vlasenko), credit-attributions.json, frontier/n-*.md, frontier/results.yaml, and staged 325..1024 records across four categories (packings, lower_bounds, optimality, formalizations) with preserved-precision chronology and horizon_min_n filtering. Leave frozen v0.7.0 credit-attributions.json and 1..100/1..324 posters untouched.
