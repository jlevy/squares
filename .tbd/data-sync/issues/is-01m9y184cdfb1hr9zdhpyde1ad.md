---
type: is
id: is-01m9y184cdfb1hr9zdhpyde1ad
title: "Publish batched n=325..1024 GCS partition bump (witnesses/v2..posters/v13) for #1269, #1270, #1271"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - storage
dependencies: []
created_at: 2026-12-15T23:40:19.724Z
updated_at: 2026-12-15T23:40:19.724Z
---
Batch all 11 Stage-4-accepted n>324 upper bounds into one create-only GCS partition bump + Git pin PR: #1269 (n=497, 592), #1270 (n=636 below Goebel's 13+9*sqrt(2)), and #1271 (n=328, 335, 374, 379, 423, 737, 908, 971). Steps: (1) pull corpus/n-325-1024/witnesses/v1 and splice all 11 exact verified witnesses into witnesses/v2; (2) regularize changed counts via regularize_n1024_batch --refine-from v3 into regularized/v4; (3) rebuild pose-bundles/n-1-1024-v5, frontier-records/v5 (updating hardcoded GCS_WITNESS_CUSTODY_URI in packing/devtools/render_n1024_cases.py:72), and posters/n-1-1024/v13; (4) push via devtools.sync_storage push (requires root .env GCP_CREDENTIALS_BASE64); (5) update packing/storage/published-partitions.yaml and docs/project/guides/object-storage.md, verify live deploy, and close #1269, #1270, #1271.
