---
type: is
id: is-01m9y184cdfb1hr9zdhpyde1ad
title: "Publish batched n=325..1024 GCS partition bump (witnesses/v2..posters/v13) for #1269, #1270, #1271"
kind: task
status: open
priority: 2
version: 11
labels:
  - intake
  - storage
dependencies: []
created_at: 2026-12-15T23:40:19.724Z
updated_at: 2026-12-29T23:14:42.471Z
---
Batch all 26 Stage-4-accepted (V3/C3) n>324 upper bounds into one create-only GCS partition bump (witnesses/v2..posters/v13) + Git pin PR: #1269 (497, 592), #1270 (636 below Goebel), #1271 (328, 335, 374, 379, 423, 737, 908, 971), #1278 (343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000 at @4d837b77; inject claim blocks on 8 pinwheels; check Kaggle licence notes on 735/912/978), #1302 (373 at @da4722b8), and #1318 (544, 581, 902 at @94b9193c; check licence notes on 581/902). Requires root .env GCP_CREDENTIALS_BASE64 for devtools.sync_storage push, plus updating hardcoded GCS_WITNESS_CUSTODY_URI in packing/devtools/render_n1024_cases.py:72 and packing/storage/published-partitions.yaml.

## Notes

Newly arrived issue #1395 (Joost de Winter, 14 counts n=342..999 in fourteen_packings_dec23, MIT) labeled intake and acknowledged (#issuecomment-8001306891); ready for Stage 4 dual-route verification before joining the batched n=325..1024 GCS partition publish.

2026-12-27 (Wave 6 / think-752p, owner decision A2): Register all Stage-4-verified n = 325..1,024 upper bounds in results.yaml now (unverified Kaggle scores do not block; note in prose); GCS partition publish remains tracked here.

2026-12-29 (coord-1225, from lane AY, lane-ay-1229, not yet on main; held for slice 3 until results.html is lightened, think-onf6):

2026-12-29 (lane-ay-1229, think-hcun): A2 registrations of the nine issues of de Winter's
comment of 29 December on #1269: T-593 (#1269), T-594 (#1270), T-595 (#1271), T-596
(#1278, eight of eleven), T-597 (#1281), T-598 (#1302), T-599 (#1332), T-600 (#1358),
T-601 (#1362), all V3/C3, on branch lane-ay-1229.
This bead still owns adoption into the n = 325 to 1024 partition and its publish for
those counts.
At the counts where the register now holds a shorter packing, the shorter one is what
the partition would adopt: 636 (T-561), 707 (T-564), 911 (T-561), 999 (T-565), and at
#1362's 334, 413, 602, 605, 762, 795, 801, 802, 861, 912, 929, 970, 975 and 987.
#1278's 735, 912 and 978 are withdrawn from the joint upload at the author's request.
The requests record no longer queues any result of these nine issues on this bead.
#1281's and #1332's review receipts and their second-route program are outside Git
(OR-18), so a publish that replays them needs the witnesses again: from the issues'
attachments for #1281 and from JoostdeWinter/square-packing at d0c696d3 for #1332.

2026-12-29 (coord-1225, review G of PR 1504, G6): correction: T-593 to T-601 register 71 distinct counts, not 68 (2 + 1 + 8 + 8 + 3 + 1 + 2 + 3 + 43); the earlier notes here saying 68 are wrong. Slice 3 is on PR 1504 (head 10e8d03bee), reviewed in round 5 (F senior, G correctness).
