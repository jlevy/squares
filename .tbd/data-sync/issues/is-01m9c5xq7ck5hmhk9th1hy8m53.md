---
type: is
id: is-01m9c5xq7ck5hmhk9th1hy8m53
title: "Decide D3: Use OR-18 hosted tar.xz shards for n = 325..1024 rational witnesses and regularized views, and omit committed SVGs above 324"
kind: task
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
labels:
  - decision
dependencies:
  - type: blocks
    target: is-01m9c64gc5z5cratjdtf6kew29
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
review: null
created_at: 2026-12-09T01:15:41.674Z
updated_at: 2026-12-09T21:28:38.779Z
closed_at: 2026-12-09T21:28:38.779Z
close_reason: "Owner decision (2026-12-09): Use pluggable object storage synced to a single new GCS bucket gs://squaremath-org (migrable to another account/bucket/backend via .env/StorageBackend). Implemented sqpack.storage + devtools.sync_storage + tests + docs/project/guides/object-storage.md (commit 23c2b86742), created gs://squaremath-org (project aitradearena, us-central1, UBLA=true, PAP=enforced), passed live end-to-end smoke test, and verified initial partitions corpus/pose-bundles/n-1-324-v1 (2 files, 446,842 B) and baselines/n-325-1024/v1 (66 files, 11,219,961 B)."
resolution: null
duplicate_of: null
---
Question (Open Question 1 in plan-2026-12-08-expand-coverage-to-1024.md): Should rational Witness/v2 files (~350 MB raw / ~61.5 MB gz) and regularized .yaml.gz views (~96 MB gz) for n = 325..1024 be stored in GitHub Release tar.xz shards via sqpack.hosted_data + devtools.hosted_shards, with per-n house/regularized SVGs (~691 MB raw) omitted from Git and generated on demand? Options: (A, Recommended) Host n=325..1024 rational witnesses and regularized views as SHA-256-checked tar.xz shards under OR-18, generate grids procedurally, and render site SVGs / binary pose bundles at build time. (B) Commit witnesses/SVGs to Git (breaches added-blobs.yaml 48 MiB thin pack and SNAPSHOT_MAX_BYTES 512 MiB). Accountable decider: owner (Joshua Levy).
