---
type: is
id: is-01m9y184cdfb1hr9zdhpyde1ad
title: "Publish batched n=325..1024 GCS partition bump (witnesses/v2..posters/v13) for #1269, #1270, #1271"
kind: task
status: open
priority: 2
version: 7
labels:
  - intake
  - storage
dependencies: []
created_at: 2026-12-15T23:40:19.724Z
updated_at: 2026-12-23T16:01:08.405Z
---
Batch all 26 Stage-4-accepted (V3/C3) n>324 upper bounds into one create-only GCS partition bump (witnesses/v2..posters/v13) + Git pin PR: #1269 (497, 592), #1270 (636 below Goebel), #1271 (328, 335, 374, 379, 423, 737, 908, 971), #1278 (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000 at @4d837b77; inject claim blocks on 8 pinwheels; check Kaggle licence notes on 735/912/978), #1302 (373 at @da4722b8), and #1318 (544, 581, 902 at @94b9193c; check licence notes on 581/902). Requires root .env GCP_CREDENTIALS_BASE64 for devtools.sync_storage push, plus updating hardcoded GCS_WITNESS_CUSTODY_URI in packing/devtools/render_n1024_cases.py:72 and packing/storage/published-partitions.yaml.

## Notes

Added issue #1390 (cubres/prvsiyan, 5 counts n=603,654,707,762,819, verified V3/C3 in PR #1393 review-2026-12-23-cubres-1390-upper-bounds-five-counts.md; 762 improves #1369 and 707 improves #1278) to the batched n=325..1024 GCS partition publish queue.
