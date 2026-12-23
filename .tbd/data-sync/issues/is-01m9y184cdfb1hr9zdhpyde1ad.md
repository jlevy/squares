---
type: is
id: is-01m9y184cdfb1hr9zdhpyde1ad
title: "Publish batched n=325..1024 GCS partition bump (witnesses/v2..posters/v13) for #1269, #1270, #1271"
kind: task
status: open
priority: 2
version: 6
labels:
  - intake
  - storage
dependencies: []
created_at: 2026-12-15T23:40:19.724Z
updated_at: 2026-12-23T12:52:38.420Z
---
Batch all 26 Stage-4-accepted (V3/C3) n>324 upper bounds into one create-only GCS partition bump (witnesses/v2..posters/v13) + Git pin PR: #1269 (497, 592), #1270 (636 below Goebel), #1271 (328, 335, 374, 379, 423, 737, 908, 971), #1278 (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000 at @4d837b77; inject claim blocks on 8 pinwheels; check Kaggle licence notes on 735/912/978), #1302 (373 at @da4722b8), and #1318 (544, 581, 902 at @94b9193c; check licence notes on 581/902). Requires root .env GCP_CREDENTIALS_BASE64 for devtools.sync_storage push, plus updating hardcoded GCS_WITNESS_CUSTODY_URI in packing/devtools/render_n1024_cases.py:72 and packing/storage/published-partitions.yaml.

## Notes

2026-12-20 #1281 pass-2 verified R1+R2 GMP (MIT confirmed by JoostdeWinter; SquareMath-1281-805-911-980.zip SHA-256 9ccb8a6a...; SquareMath-1281-credits.txt SHA-256 26c12abb...): use tighter pass-2 for n=805 (28.829039919205) and n=911 (30.661173443856), keep tighter pass-1 for n=980 (31.770534967040 vs pass-2 31.770534967350); F1 & F2 closed.
2026-12-20 also ready: #1332 (n=678, 731, verified V3/C3).
2026-12-23 also dual-route verified V3/C3:
  - 27 counts in review-2026-12-23-upper-bounds-1359-to-1372.md (#1359, #1365, #1366, #1367, #1369 by cubres/prvsiyan [note 636 beats #1270, 911 beats #1281, 912 beats #1278], #1370, #1371; #1365 735 beats #1278).
  - 46 Kaggle counts in review-2026-12-23-de-winter-1358-1362-kaggle-46-upper-bounds.md (#1358 3 counts + #1362 43 counts; 42 net-new bests, 978 beats #1278; 762/801/861/912 superseded in side by #1367/#1369).
Total queued across 17 verified issues (#1269-#1332, #1358-#1371): ~100 net-new verified n=325..1024 upper bounds + regenerated 1024 PDF, blocked solely on GCP_CREDENTIALS_BASE64 in root .env.
