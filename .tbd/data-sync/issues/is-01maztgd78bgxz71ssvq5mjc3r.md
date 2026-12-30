---
type: is
id: is-01maztgd78bgxz71ssvq5mjc3r
title: "Adopt #1488's 23 public Kaggle packings (T-581, T-582) into the n = 325..1024 partition and regularize them"
kind: task
status: in_progress
priority: 2
version: 6
delegate: coord-1225
labels:
  - intake
  - validation
  - regularization
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:36:41.576Z
updated_at: 2026-12-30T03:18:48.919Z
started_at: 2026-12-29T02:36:49.333Z
---
Adoption of the 23 public Kaggle packings that jlevy/squares#1488 points to, registered by lane-ap-1229 on 29 December 2026 as T-581 (17 counts, goodpjw2008's Union and Register dataset, version 324) and T-582 (6 counts, Emanuele Miranda's Verified Packings, version 4), both V3/C3, into the published n = 325 to 1024 partition, with the regularization that a new witness owes (packing/campaign/result-import.md, Adopt a House, Then Regularize It). Import bead: think-pu2m. Not run in the pass of 29 December 2026: the brief prices it and leaves it.

## Validation
- Claim: T-581 at 362, 366, 530, 539, 542, 577, 578, 627, 786, 795, 816, 842, 852, 859, 901, 919 and 970, and T-582 at 588, 696, 794, 962, 987 and 990, each below the standing witness of corpus/n-325-1024/witnesses/v1 (manifest SHA-256 f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5) and below the register's V3 bounds T-565 (542) and T-566 (794, 919, 970). Certificates: the canonical rational reading by devtools.upper_bound_reports.kaggle_csv of submission.csv (SHA-256 f01699f1b71962e81e65654bffd00739bd8802aa9029ece72204a956a4d65c69) and packings.csv (SHA-256 56044decc8e8a26d8a384b17a7ef3d9e545167368abd861d66c7322f0ac6640b, in the version 4 zip 16292dfb6e94abe1bbd02f3558b207c71c6415927d3dd47e0d8a18dc9133f2e6), receipts in packing/resources/web/kaggle-1488-review-2026-12-29/. Checkers: both maintained exact routes, already passed on all 23.
- Run: (1) build each count's witness from the pinned rows with the same adapter; (2) both strong generators on each count, regularize_grid_slack at 0.5, 1 and 5 degrees and regularize_evand run, then regularize_select; (3) the create-only partition bump of think-31o1 (witnesses, regularized and posters), with the Git pin in packing/storage/published-partitions.yaml.
- Cost: regularization 5 to 25 CPU-minutes a count by the runbook's basis, 1.9 to 9.6 CPU-hours for 23 counts; that basis was measured at counts up to 324, and these have 362 to 990 squares, so take the upper end (an estimate, not a sample run here). The exact decisions here took 23 s (362) to about 200 s (859) a count on both routes.
- Budget status: gated on decision. Under the owner's 40 CPU-hour item cap, but the partition bump needs the owner's GCP credentials (think-31o1) and the per-count credit wording is the owner's.
- Possible subset under the cap: the regularization runs alone, before the bump, at the counts the owner names.
- Depends on: think-31o1 (the batched partition bump); the owner's credit decision for the per-count lines of per_n.csv and for Miranda's lineage; the order of this batch against the queued pointers #1279, #1358, #1362, #1422, #1432 and #1473 at the same counts, which state larger sides.
- Done when: each count's witness in the new partition is the T-581 or T-582 packing, its regularized view is selected or settled decided-no-better with receipts retained, and the register and requests record name the new partition.
- Machine note: the runs are single-process and can share the machine with a gate; the bump needs network to GCS and the owner's credentials.

2026-12-29 (coord-1225, integration): renumbered T-600 and T-601 to T-581 and T-582 so the register stays contiguous.

## Notes

2026-12-29 (coord-1225, from lane AZ, lane-az-1229, not yet on main):

2026-12-29 lane-az-1229 (think-eihn): if the owner registers #1488's 818 packing at
version 330 (think-pu2m), 818 joins this batch. That is one count more, 5 to 25
CPU-minutes of regularization by the runbook's basis, under the same think-31o1 bump.
Nothing changes until then.

2026-12-30 (coord-1225, from lane-bl-1230's proposal; the work is on draft PR 1507, head 7bd814c602, not merged):

2026-12-30 lane-bl-1230 (think-xow8): if the owner registers version 335's packings, 18
of the 19 counts are in the n = 325 to 1024 partition and would move its standing
witnesses (303 is a case-corpus count, house T-401). At 877 the partition's witness is
still the integer grid (side 30), T-601 not adopted. Adoption waits on the owner's
answer on think-pu2m.
