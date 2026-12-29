---
type: is
id: is-01m9zxkw4w5rt8bxvq33h0x5zd
title: "Import Joost de Winter: upper bound at n = 373, side 19.800019930720 (12-place ceiling), JoostdeWinter/square-packing da4722b, folder n373_dec16; credit, the dataset's licence and retention, kind and the Kaggle tie for the owner (#1302)"
kind: task
status: open
priority: 2
version: 5
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: blocked
hold_until: null
created_at: 2026-12-16T17:15:19.068Z
updated_at: 2026-12-29T22:24:41.334Z
---
Import bead for jlevy/squares issue 1302 (JoostdeWinter, opened 2026-12-16T16:57:20Z, no comment when read), entered in packing/campaign/result-requests.yaml with triage pending by lane-t1302 on branch claude/intake-2026-12-16-triage-1302. Stage 4 blind review: think-zym8 (lane-r1302, branch claude/intake-2026-12-16-review-1302).

Claim as the issue states it: an exactly certified packing of 373 unit squares in a square of side 19.8000199307192932203..., rounded upward at 12 places 19.800019930720; the issue gives the value on squaremath.org/cases/373.html as 19.80369543625592 and the new side as smaller by 0.003675506. It claims feasibility only (the folder README: "No optimality claim is made").

Source as named: folder n373_dec16 of JoostdeWinter/square-packing, linked at tree/main and at no commit. Read at da4722b87cb17e8c2f1f2cb7bebf682a71f50589 (authored and committed 2026-12-16T16:55:20Z, the head, one commit past 9547af0; "Add a packing of 373 squares at side 19.800019930719293"; Git tree of the folder 40a8d47570f194398807954fad0827dddf03bff4), which adds the folder (18 files, 889,381 bytes) and two lines of the root README and changes nothing else. Read with `git show` from a clone made without a checkout; nothing retained, no program run, no certificate checked.

Files: exact/n373.pin (header: count, side numerator, common denominator 10^124; rows x y t with tan(theta/2) = t/D), SquareMath/n373.yaml (Witness/v2, id W-373-refined-astra, rational centre-basis), coordinates/n0373.txt, exact/side.txt, comparison.csv, benchmarks.csv, Kaggle/n373.csv and result.csv, methods/original_blocks.csv and progress.csv, code/ (verify.py, verify_vertices.py, verify_package.py, metric_check.py, replay_kaggle.py; standard library by the README), SquareMath/witness.schema.yaml, README.md, SHA256SUMS. Measured on the blobs at da4722b (SHA-256, bytes), nothing else checked: exact/n373.pin e7b5b3e9cdfbd054569347c83f9638865c075f0ea6c275d6761e5906b835c5f9 111108; SquareMath/n373.yaml 8e492cccbab2e3c75b1ef9564fc4f4f9f89f565cc3a0140b7393004885a11950 362392; coordinates/n0373.txt 1b365e973abc925c14d2f111341ab61527f3daae2462e37bdad010cd8988a92d 307212. The first two equal the folder's SHA256SUMS lines.

Stated by the source, not checked: verify_package.py checks containment and all 69,378 pairs with two integer methods and the three coordinate formats against each other. Construction: two tilted groups whose 84-square blocks started as differently oriented crops of the n = 498 packing in pablodiegoo's Kaggle dataset "Unit square packing: certified bounds", version 12, stated CC0 (methods/original_blocks.csv gives the two crops); then local contact exchanges, linear optimization and nonlinear corrections; coordinates rounded to denominator 10^124 with a small outward margin. benchmarks.csv gives category "Refinement", an earlier certificate of the author at side 19.80002054006474954961... (earlier_source "Square-Packing-Second-Wave.zip/exact/n373.pin", which is in no folder of the repository at this commit and in no issue here), 6.09e-7 above the new side, and a "public_fit" 19.803695435311987 from "publicseed/squares-in-squares-explorer-files.zip/public_frontier_packings.csv". comparison.csv gives the Kaggle per-puzzle leaderboard entry of team Nevska as 19.80001993071929322030883576381734874728555390699624, equal to the new side at all 50 printed decimals, the new side larger than that print by 4.27e-51 ("ahead_of_Kaggle: no"). The issue says Nevska's coordinates are not public and none were used.

Tools as stated: the issue says "GPT-6.3 Astra did the work"; the README says GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter; the commit carries a "Co-Authored-By: Claude Opus 5.5" trailer (the same three-way statement the review of issue 1290 records as its finding F6).

Licence: the repository's LICENSE is MIT (Joost de Winter, 2026). The folder has no licence or notice file of its own. The dataset's CC0 status is the source's statement; the dataset was not opened.

Open for the owner, not decided:
1. Credit. The issue asks to credit pablodiegoo's dataset for the starting blocks. Who the finder is (Joost de Winter, with which AI statement), and how the dataset, its n = 498 packing and that packing's own finder, whom the issue does not name, are credited.
2. The dataset's licence and retention. CC0 is stated and not verified; the dataset is not in the record (it is named only in NOTICE files of three retained packets); whether its n = 498 packing or the two crops are retained, and from where; the dataset is hosted on Kaggle, which this triage did not open.
3. Kind under the exact-sides rule. Whether this is a new arrangement, a refinement or a re-certification, and against which predecessor option D (think-b0w5) is measured: the standing packing at 373 in the n = 325 to 1024 corpus (not looked up; the issue's 19.80369543625592 is the author's reading of the site), or the author's own earlier certificate at 19.80002054..., which was never reported here. devtools.contraction_margin was not run.
4. The Kaggle tie. A team reports the same side to 50 printed decimals without public coordinates; the new side exceeds that print by 4.27e-51. Whether and how the comparison is recorded, whether report order or priority is affected by a side-only leaderboard entry, and whether the agreement says anything about the packing's origin. The leaderboard was not read here.
5. Whether 373 joins the batched n = 325 to 1024 partition publish (think-31o1) once reviewed; no case file exists above 324.
6. Report order at 373. No open report at this count is in result-requests.yaml; the one earlier mention is in the entry for issue 715 (Couzo's row at 19.823062082838, recorded beyond the n <= 324 corpus). The report-order ledger was not run.

Not done by the triage: nothing retained, replayed, verified or registered.

blocked_on: none

## Notes

2026-12-25 lane-d-1225 (think-x8t4, stalled-bead dispositions of the intake pass of 25 December 2026, epic think-sy2r; read against main 7bbc704904): Stage 1 triage of #1302 recorded (triage done in result-requests.yaml): pin da4722b8, the one claim, the map to the n = 325 to 1024 corpus partition, report order (#715's 19.823062082838 is earlier and larger) and price. The queued result now names think-31o1, whose batched partition publish lists 373 at da4722b8. Waits on the owner, since 16 December 2026, for credit and the request to credit pablodiegoo's dataset, the dataset's licence and the retention of the starting blocks, the kind of the result (option D's measurement, not run), the Kaggle tie, the witness's claim value and the author's unpublished earlier certificate. Checked today: no answer from the owner on GitHub (no comment but the project's own since then) or in the record. Listed in lane d's owner-decision list for the coordinator. Nothing here runs until then.

2026-12-29 (coord-1225, from lane AY, lane-ay-1229, not yet on main; held for slice 3 until results.html is lightened, think-onf6):

2026-12-29 (lane-ay-1229, think-hcun): #1302's 373 is registered as T-598 (V3/C3) under
A2. Its claim states, as the issue asks, that the 84-square blocks started as crops of
pablodiegoo's CC0 dataset's 498-square packing. Its notes record the Kaggle tie under
A2, with no leaderboard read.
The requests entry is recorded closed (closeable by the rule: no block, nothing queued),
as #1390 was with think-157g's questions open.
Still open here for the owner and not decided by A2: (1) the credit line, meaning the
finder's statement and how the dataset and its 498-square packing's finder are credited;
(2) the dataset's licence and retention; (3) the kind under the exact-sides rule; (6)
report order at 373.
If the owner wants #1302 held for these, the coordinator should reopen the record entry
with `blocked: owner-decision` before posting.

2026-12-29 (coord-1225, lane BG, lane-bc-1229 63f7ef1738, slice 3, not yet on main): #1302's entry stays open with blocked: owner-decision naming this bead's four decisions (the credit line, the dataset's licence and retention, the kind under the exact-sides rule, report order at 373), in place of lane AY's recorded close; the label goes on #1302 after slice 3 merges. The reply draft (ay-reply-1302.md) lists them under Still open.
