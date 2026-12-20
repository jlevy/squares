---
type: is
id: is-01m9y184cdfb1hr9zdhpyde1ad
title: "Publish batched n=325..1024 GCS partition bump (witnesses/v2..posters/v13) for #1269, #1270, #1271"
kind: task
status: open
priority: 2
version: 5
labels:
  - intake
  - storage
dependencies: []
created_at: 2026-12-15T23:40:19.724Z
updated_at: 2026-12-20T21:18:42.244Z
---
Batch all 26 Stage-4-accepted (V3/C3) n>324 upper bounds into one create-only GCS partition bump (witnesses/v2..posters/v13) + Git pin PR: #1269 (497, 592), #1270 (636 below Goebel), #1271 (328, 335, 374, 379, 423, 737, 908, 971), #1278 (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000 at @4d837b77; inject claim blocks on 8 pinwheels; check Kaggle licence notes on 735/912/978), #1302 (373 at @da4722b8), and #1318 (544, 581, 902 at @94b9193c; check licence notes on 581/902). Requires root .env GCP_CREDENTIALS_BASE64 for devtools.sync_storage push, plus updating hardcoded GCS_WITNESS_CUSTODY_URI in packing/devtools/render_n1024_cases.py:72 and packing/storage/published-partitions.yaml.

## Notes

2026-12-20 #1281 pass-2 verified R1+R2 GMP (MIT confirmed by JoostdeWinter; SquareMath-1281-805-911-980.zip SHA-256 9ccb8a6a...; SquareMath-1281-credits.txt SHA-256 26c12abb...): use tighter pass-2 for n=805 (28.829039919205) and n=911 (30.661173443856), keep tighter pass-1 for n=980 (31.770534967040 vs pass-2 31.770534967350); F1 & F2 closed.
2026-12-20 also ready for this batch: #1332 (n=678 <= 26.523859950518, n=731 <= 27.523850947699, verified V3/C3). Total ready across 8 open issues (#1269, #1270, #1271, #1278, #1281, #1302, #1318, #1332): 31 verified counts + regenerated 1024 PDF, blocked solely on GCP_CREDENTIALS_BASE64 in root .env.
