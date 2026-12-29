---
type: is
id: is-01mazrd3bb0p2s8rjyj7ykxtyz
title: "Import the pointer of #1488: 23 shorter public Kaggle packings as exact Witness/v2 files (JoostdeWinter, no credit requested)"
kind: task
status: in_progress
priority: 2
version: 6
delegate: lane-ap-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T01:59:56.010Z
updated_at: 2026-12-29T18:31:44.473Z
started_at: 2026-12-29T02:00:14.207Z
---
JoostdeWinter's archive of exact rational Witness/v2 files for 23 public Kaggle packings by other people, each at least 0.0003 below the record of 28 December 2026; credit belongs to the Kaggle authors.

Issue: https://github.com/jlevy/squares/issues/1488, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

lane-ap-1229, 2026-12-29 (intake pass of 29 December 2026, epic think-sy2r; worktree /home/user/wt-ap, branch lane-ap-1229 from origin/main ac303ae4af). Stages 1 to 3 of jlevy/squares#1488 (JoostdeWinter, opened 20:04:40Z on 28 December 2026, no comment when read).

Claims: 23 public Kaggle packings by others, each at least 0.0003 below the SquareMath value of 28 December and below the side of any earlier issue at its count; 17 from goodpjw2008's Squares in Squares Union and Register Packings v324, six (588, 696, 794, 962, 987, 990) from Emanuele Miranda's Squares in Squares: Verified Packings v4, both CC BY 4.0; no credit requested ("All packing credit belongs to the authors", credits.csv in the archive); a pointer to a shorter 818 (28.993788) in Donutlol720/squaresinsquares with no licence file; packing-witness verify said to pass on all 23 at ac303ae4; "Claude Opus 5.6 made the comparison and the certificates."

Pin. The archive https://github.com/user-attachments/files/36942360/Squares-23.zip answered HTTP 403 from the session's proxy (249-byte refusal; not retried), as #1362's and #1432's did. The primary sources were fetched instead from the Kaggle API (api.kaggle.com/v1/datasets/download/...?datasetVersionNumber=N) on 29 December into new empty directories: goodpjw2008 v324 (dataset created 19:37:01Z 28 December; per_n.csv 376,389 B a2f84f48f3ea9b3abcbe8097bc1449dcfe4a65fc9b15382a7fa0cf957c4f4701; submission.csv 26,330,813 B f01699f1b71962e81e65654bffd00739bd8802aa9029ece72204a956a4d65c69) and Miranda v4 (created 18:17:29Z 28 December; zip 574,250 B 16292dfb6e94abe1bbd02f3558b207c71c6415927d3dd47e0d8a18dc9133f2e6 with packings.csv 1,764,074 B 56044decc8e8a26d8a384b17a7ef3d9e545167368abd861d66c7322f0ac6640b, records.csv and sis_verify.py, read and not run). Kaggle metadata: both CC BY 4.0; later versions exist (326 and 6). per_n.csv at v245, v265, v268 and v275 was also fetched to compare the earlier pointers' versions. Nothing of either source retained (OR-18).

Validation (stage 3 here, the exact routes, cheap): each count's rows read by devtools.upper_bound_reports.kaggle_csv (Miranda's rows given a running id column), decided by devtools.evand_arrangement_reports.run_case on sqpack.witness.exact_verify (GMP) and devtools.check_rational_witness_independent. Result: all 23 accepted on both routes with no failure (6,599,723 pairs in the positive jobs), every 12-place ceiling of the exact side equal to the issue's (362: 19.533036155629 ... 990: 31.888759544718); the duplicate-square and outside-container controls at 362 and 366 and the duplicate-square controls at 530 and 588 refused on both routes. 3,290 CPU-seconds in the recorded jobs, about 66 CPU-minutes for the lane with killed and repeated jobs. Receipts and driver: packing/resources/web/kaggle-1488-review-2026-12-29/ (README, programs/kaggle_exact.py and summarize.py, out/runs/, out/summary.json).

Report order (compared in prose, as December imports do): every count below the standing witness of corpus/n-325-1024/witnesses/v1 (manifest f99bcc1a...0e5, refetched) and below the register's V3 T-565 (542) and T-566 (794, 919, 970); earlier open pointers #1279, #1362, #1422, #1432, #1473 state larger sides at every shared count (bodies, and per_n.csv v245/v265/v268/v275/v324); no later issue states an upper bound at these counts. Ledger takes all 23.

Registered on lane-ap-1229 under owner decision A2 (think-752p): T-581 (17 goodpjw2008 counts) and T-582 (six Miranda counts), V3/C3, S2; evidence E-kaggle-1488-goodpjw2008-v324-upper-report, E-kaggle-1488-goodpjw2008-v324-exact-feasibility, E-kaggle-1488-miranda-v4-upper-report, E-kaggle-1488-miranda-v4-exact-feasibility; coverage kaggle-1488-goodpjw2008-v324-2026-12-28 and kaggle-1488-miranda-v4-2026-12-28; bibliography [goodpjw2008 Union Register v324 2026-12-28] (credit goodpjw2008, per-count lineage in the note) and [Miranda Kaggle verified packings v4 2026-12-28] (credit Emanuele Miranda); requests entry #1488 with results kaggle-17-goodpjw2008-v324, kaggle-6-miranda-v4 and donutlol720-n818 (queued here). Adoption priced on think-m4ot (23 counts x 5 to 25 CPU-min = 1.9 to 9.6 CPU-h, gated on think-31o1 and the credit decision).

Open for the owner, not decided: (1) the credit at each of the 17 goodpjw2008 counts, which per_n.csv gives as a chain from the layout's first author through later improvements to goodpjw2008's hopper and polish, and names beside handles where it gives them (Penguin (penguin069), JoeGun (jonathan1506), Akib Shaikh (akibshaikh07), Sargis Khachatryan (avazaku) and others); whether the bibliography credit should list them rather than the dataset's author; (2) Miranda's lineage from public layouts his notebooks credit (notebooks not read); (3) what CC BY 4.0 lets the record retain (rows or derived facts); (4) the order of this batch against the queued pointers #1279, #1358, #1362, #1422, #1432, #1473 for the partition bump; (5) whether to fetch and import the 818 packing from a repository without a licence file (T-335 precedent at 109 on the owner's word); (6) whether a review record is wanted before the reply. Ack drafted at /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1488.md, not posted; it follows the merge (stage 7). Labels (intake) are the coordinator's.

2026-12-29 (coord-1225, integration): ids renumbered so the register stays contiguous after the lanes merged: T-600 is now T-581, T-601 is now T-582. The ids above are the integrated ones.

2026-12-29 (coord-1225, stage 7 of PR 1495, for lane-ap-1229, which has ended): the acknowledgement was posted at 08:40:46Z (issuecomment-8179766073) after the verified deploy of dcbc2b22db, as result-import.md's stage 7 has a reply follow the merge; it waits on no review record, so item (6) is settled for this reply. It names items (1) to (5) as the owner's and open. The issue stays open.

2026-12-29 (coord-1225, from lane AZ, lane-az-1229, not yet on main):

2026-12-29 lane-az-1229 (think-eihn): Joost de Winter's comment of 29 December (13:26:49Z,
issuecomment-8187036718) points, for 818, to goodpjw2008's dataset at version 330 in place
of the Donutlol720 file. He asks no credit, says the credits are in per_n.csv, and
discloses: "GPT-6.3 Astra made an exact rational version, and Claude Opus 5.6 checked it
with separate code."

The fetch and check:

- Fetched from the Kaggle API at 17:43Z on 29 December, each file into a new empty
  directory: submission.csv at version 330 (26,328,650 bytes, SHA-256
  83c21673e5b36249e60c2ec0cd2e335c9d96963c3b05248ba23c4aeb2b782526) and per_n.csv at
  version 330 (384,582 bytes, SHA-256
  3888cd99ad29d71f90ae2e9745526bb67d5c1c22aec595709a6344a72d7a81d3).
- The dataset metadata (read 17:42:55Z) gives CC BY 4.0, and gives version 330 as created
  at 08:35:56Z. It lists versions up to 335, and version 334's note (15:24:29Z) names 818
  among counts taken from jazivxt's file of 14:19. That version was not fetched; the pin
  is the comment's version 330.
- Lines 334155 to 334972 are exactly the file's 818 rows.
- This lane's own driver (packet programs/check_818.py, run with -I) read them through
  devtools.upper_bound_reports.kaggle_csv. It decided them with
  devtools.evand_arrangement_reports.run_case on sqpack.witness.exact_verify (GMP) and
  devtools.check_rational_witness_independent, as T-581's counts were. Both routes
  accepted, with 0 failures and 334,153 pairs, at a 12-place ceiling of 28.993775260254,
  equal to the comment's. The duplicate-square and outside-container controls were
  refused on both routes. The three jobs took 652 CPU-seconds, and the receipt is
  out/n818-v330.jsonl.
- The side is below GeiserX's standing witness at 818 (28.995452477293878) and below
  Donutlol720's 28.993788.
- The credit at 818 in per_n.csv at version 330 is a chain: Areeb Ali (5 December, the
  earliest file the dataset holds), goodpjw2008's hopper and polish, alessandro daldossi
  (20 December), akibshaikh07 (22 December), jazivxt (29 December 07:29 UTC), and a
  contact polish at version 367 of the dataset's notebook numbering. The origin column
  gives jazivxt, and improved_here is 0.

**Questions for the owner.**

1. Does owner decision A2 (think-752p), under which T-581 and T-582 were registered,
   cover registering this checked packing as a new upper bound at 818? The precedent
   registered under that decision, not without one, so this lane did not register it.
2. If so, what is the credit line at 818?
3. The author asks that the v330 packing replace his Donutlol720 pointer. May
   donutlol720-n818 be set not queued, retiring item (5) of this bead's list?
4. The order against the queued pointers, as before.
