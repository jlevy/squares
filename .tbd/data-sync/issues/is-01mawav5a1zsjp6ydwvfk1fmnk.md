---
type: is
id: is-01mawav5a1zsjp6ydwvfk1fmnk
title: "Import Joost de Winter: exact rational packings at 412, 591, 654 and 746 below the SquareMath values, refinements of #1458's 412 and of public packings by others (#1472)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-af-1227
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-27T18:05:13.408Z
updated_at: 2026-12-28T04:22:58.231Z
started_at: 2026-12-27T18:05:16.339Z
closed_at: 2026-12-28T04:22:58.231Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Stage 1 of jlevy/squares#1472 (opened 08:36:53Z, 27 December 2026), in the course of #1458 and #1459 (think-1img, think-hrj5): enter, pin JoostdeWinter/square-packing n412_n591_n654_n746/, and leave the owner's questions open. The 412 replaces #1458's.

## Notes

2026-12-27 (lane-af-1227, under think-sy2r): stage 1 of jlevy/squares#1472 is entered in packing/campaign/result-requests.yaml with triage pending, on local branch lane-af-1227 at d02d97ed9e (not pushed; base 155fb71192, PR 1475's head), with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-af-1227-triage-1472-1474.yaml, which needs the coordinator's compare_paper_renders measurement. #1458's entry (think-1img) gains one notes paragraph: #1472 says its 412 "replaces the longer one in #1458"; not entered as an ask, n412-upper-bound unchanged. Intake label added at 18:14:51Z.
Pin: JoostdeWinter/square-packing at the head 5aa5dddecc7109969c993d0b68827dca4df4d244 by git ls-remote at 18:07:26Z on 27 December; n412_n591_n654_n746/ added by 31bfabe (08:38:00Z, 67 s after the issue; tree 939f48e6, 24 files, 1,064,326 bytes, 23 of 23 SHA256SUMS lines match), unchanged to the head; n412_n413_n547/ unchanged (tree 4efdf8b9). The watch read through 5aa5ddd in intake-watch.yaml is this bead's. Four results, n412-, n591-, n654- and n746-upper-bound, queued on this bead. Exact sides from the certificates' H/D, below the standing witnesses of the partition (manifest.json SHA-256 f99bcc1a...e5) by 0.000592024773, 0.006232678025, 0.001387654041 and 0.007861814372; each stated bound is the 12-place ceiling. Göbel above all four. Kaggle: level within 1e-10 at 591, 654, 746; shorter at 412. At 412 this is 0.000271135274 below #1458's 412 (not checked); at 654, 0.000018061683 below #1390's verified 25.986122340960 (PR 1393); #1279 names 591, 654, 746. Version 302 of goodpjw2008's dataset fetched (SHA-256 7ea60ea0...7d7f): credits.csv's lines equal per_n.csv's at 591, 654, 746; at version 304, 412 is 20.793383088172558 (Ali Karbala's merge), 6.07e-9 below #1458's. Nothing retained, checked or run; no ledger, measure_identity or contraction_margin.
Owner questions, as the entry's notes give them: the Kaggle scores in the report order (think-oz4f, think-d0nk, think-yvvo); at 412 whether #1458's packing stays an earlier step or this replaces it, and whether a refinement of his own packing is a new result; the order at 654 against #1390 and at 591, 654, 746 against #1279; credit (the register's credit lines, "nearly all of the credit" theirs at 591, 654, 746); the kind (option D, think-b0w5); the AI statement (two systems; README's listed author at 412); licences (CC BY 4.0 notices, MIT repository) and retention; the path into the partition (think-31o1).
Pricing: 750,427 pairs on main's two exact routes and the #1318 packet's clean-room verifier on the four .pin files, about seven CPU-minutes; contraction_margin and measure_identity minutes more; retention about 1.1 MB (0.57 MB without the figures). No tool is missing. Not done here: the brief puts validation outside this slice.
Draft acknowledgement for jlevy/squares#1472, rendered on 2026-12-27 by check_requests.draft(issue, load_register(positions=True), repository) from the lane-af-1227 tree, whose 1472 entry is that of d02d97ed9e (`--draft` refuses off main). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(412) ≤ 20.793111958969, rounded up at 12 places, by an exact rational packing of side 207931119589689226659/10^19 = 20.7931119589689226659 (n412_n591_n654_n746/certificates/n412.pin), stated as 0.000592 below the SquareMath value of 27 December 2026, 0.0002711 below the best public coordinates found, and above the Kaggle per-puzzle leaderboard's 20.790594816949, whose coordinates are not public; the author's 412 of #1458 with some contacts changed, then optimized again, which the issue says replaces that one: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the author's earlier 412 of #1458 (think-1img), which this one replaces by the issue's words; whether it is a new result or a restatement of the #1458 packing it changes; credit; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-nwng).
- s(591) ≤ 24.788663281588, rounded up at 12 places, by an exact rational packing of side 247886632815870362167/10^19 = 24.7886632815870362167 (n412_n591_n654_n746/certificates/n591.pin), stated as 0.006233 below the SquareMath value of 27 December 2026, 0.0000373 below the best public coordinates found, and within 1e-10 of the Kaggle per-puzzle leaderboard's 24.788663281587, whose coordinates are not public; prvsiyan's public packing of 591, after work by Areeb Ali and jazivxt, with some contacts changed, then optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointer #1279, which names this count; credit for a refinement of prvsiyan's public packing and of the authors its credit line names; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-nwng).
- s(654) ≤ 25.986104279277, rounded up at 12 places, by an exact rational packing of side 259861042792766505059/10^19 = 25.9861042792766505059 (n412_n591_n654_n746/certificates/n654.pin), stated as 0.001388 below the SquareMath value of 27 December 2026, 0.0000181 below the best public coordinates found, and equal at 12 places to the Kaggle per-puzzle leaderboard's 25.986104279277, whose coordinates are not public; the public packing of 654 in goodpjw2008's register, found with Ross Wade's hopper after work by samanyu1808, jazivxt, prvsiyan and seddiktrk, with some contacts changed, then optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against #1390's packing at this count, which a stage 4 review on main checked exactly, against the earlier pointer #1279, which names the count, and against a Kaggle score without public coordinates; credit for a refinement of the register's public packing and of the authors its credit line names; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-nwng).
- s(746) ≤ 27.781828985531, rounded up at 12 places, by an exact rational packing of side 138909144927653444021/(5·10^18) = 27.7818289855306888042 (n412_n591_n654_n746/certificates/n746.pin), stated as 0.007862 below the SquareMath value of 27 December 2026, 0.0000029 below the best public coordinates found, and equal at 12 places to the Kaggle per-puzzle leaderboard's 27.781828985531, whose coordinates are not public; prvsiyan's public packing of 746, after work by Kaliden Aiarys and Malyshev Danil, with some contacts changed, then optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointer #1279, which names this count; credit for a refinement of prvsiyan's public packing and of the authors its credit line names; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-nwng).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---
