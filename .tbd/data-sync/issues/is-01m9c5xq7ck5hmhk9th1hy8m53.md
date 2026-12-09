---
type: is
id: is-01m9c5xq7ck5hmhk9th1hy8m53
title: "Decide D3: Use OR-18 hosted tar.xz shards for n = 325..1024 rational witnesses and regularized views, and omit committed SVGs above 324"
kind: task
status: open
priority: 1
version: 2
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels:
  - decision
dependencies:
  - type: blocks
    target: is-01m9c64gc5z5cratjdtf6kew29
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
created_at: 2026-12-09T01:15:41.674Z
updated_at: 2026-12-09T01:19:24.017Z
---
Question (Open Question 1 in plan-2026-12-08-expand-coverage-to-1024.md): Should rational Witness/v2 files (~350 MB raw / ~61.5 MB gz) and regularized .yaml.gz views (~96 MB gz) for n = 325..1024 be stored in GitHub Release tar.xz shards via sqpack.hosted_data + devtools.hosted_shards, with per-n house/regularized SVGs (~691 MB raw) omitted from Git and generated on demand? Options: (A, Recommended) Host n=325..1024 rational witnesses and regularized views as SHA-256-checked tar.xz shards under OR-18, generate grids procedurally, and render site SVGs / binary pose bundles at build time. (B) Commit witnesses/SVGs to Git (breaches added-blobs.yaml 48 MiB thin pack and SNAPSHOT_MAX_BYTES 512 MiB). Accountable decider: owner (Joshua Levy).
