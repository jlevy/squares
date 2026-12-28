---
type: is
id: is-01mawav5zdqetdvz675hqv3nh5
title: "Import Joost de Winter: exact rational packings at 460 and 984 below the SquareMath values, refinements of public packings by others (#1474)"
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
created_at: 2026-12-27T18:05:14.092Z
updated_at: 2026-12-28T04:22:57.877Z
started_at: 2026-12-27T18:05:16.782Z
closed_at: 2026-12-28T04:22:57.877Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Stage 1 of jlevy/squares#1474 (opened 15:25:19Z, 27 December 2026), in the course of #1458 and #1459: enter, pin JoostdeWinter/square-packing n460_n984/, and leave the owner's questions open. It is below #1279's 460 and #1422's 984.

## Notes

2026-12-27 (lane-af-1227, under think-sy2r): stage 1 of jlevy/squares#1474 is entered in packing/campaign/result-requests.yaml with triage pending, on local branch lane-af-1227 at d02d97ed9e (not pushed; base 155fb71192, PR 1475's head), with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-af-1227-triage-1472-1474.yaml, which needs the coordinator's compare_paper_renders measurement. Intake label added at 18:14:53Z.
Pin: JoostdeWinter/square-packing at the head 5aa5dddecc7109969c993d0b68827dca4df4d244 by git ls-remote at 18:07:26Z on 27 December; n460_n984/ added by that commit (15:23:57Z, 82 s before the issue; tree 577cc0ff, 16 files, 660,120 bytes, 15 of 15 SHA256SUMS lines match). The second watch read through 5aa5ddd in intake-watch.yaml is this bead's. Two results, n460- and n984-upper-bound, queued on this bead. Exact sides from the certificates' H/D, below the standing witnesses (manifest.json SHA-256 f99bcc1a...e5) by 0.005415985109 and 0.002492649521; each stated bound is the 12-place ceiling. Göbel above both. Each within 1e-12 of a Kaggle score with no public coordinates. #1279 names 460 and 984, #1422 984; this file holds no side of either there, and the issue gives neither. Version 302 of goodpjw2008's dataset (fetched for #1472): credits.csv's lines equal per_n.csv's; per_n gives 21.911601847107146 and 31.820356625148975, 0.000001800948 and 0.000063763348 above the claims, the same at versions 304 and 306. Nothing retained, checked or run; no ledger, measure_identity or contraction_margin.
Owner questions, as the entry's notes give them: the Kaggle scores in the report order (think-oz4f, think-d0nk, think-yvvo); the order at 460 against #1279 and at 984 against #1422 and #1279; credit (the register's credit lines, "most of the credit" theirs); the kind (option D, think-b0w5); the AI statement (two systems); licences (CC BY 4.0 notices, MIT repository) and retention; the path into the partition (think-31o1).
Pricing: 589,206 pairs on main's two exact routes and the #1318 packet's clean-room verifier on the two .pin files, about six CPU-minutes; contraction_margin and measure_identity minutes more; retention about 0.66 MB (0.37 MB without the figures). No tool is missing. Not done here: the brief puts validation outside this slice.
Draft acknowledgement for jlevy/squares#1474, rendered on 2026-12-27 by check_requests.draft(issue, load_register(positions=True), repository) from the lane-af-1227 tree, whose 1474 entry is that of d02d97ed9e (`--draft` refuses off main). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(460) ≤ 21.911600046159, rounded up at 12 places, by an exact rational packing of side 43823200092316728309/(2·10^18) = 21.9116000461583641545 (n460_n984/certificates/n460.pin), stated as 0.005416 below the SquareMath value of 27 December 2026, 0.0000018 below the best public coordinates found, and within 1e-12 of the Kaggle per-puzzle leaderboard's 21.911600046158, whose coordinates are not public; the public packing of 460 by Alessandro Daldossi and his team with a row of nine straight squares moved about 0.04 to the left, then optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointer #1279, which names this count; credit for a refinement of the public packing by Alessandro Daldossi's team; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-ms09).
- s(984) ≤ 31.820292861801, rounded up at 12 places, by an exact rational packing of side 318202928618001019549/10^19 = 31.8202928618001019549 (n460_n984/certificates/n984.pin), stated as 0.002493 below the SquareMath value of 27 December 2026, 0.0000638 below the best public coordinates found, and within 1e-12 of the Kaggle per-puzzle leaderboard's 31.820292861800, whose coordinates are not public; the public packing of 984 credited to jazivxt, after JoeGun, samanyu1808, Sargis Khachatryan, seddiktrk, katsudonchan, akibshaikh07 and goodpjw2008, with a small gap opened between two squares and two neighbours realigned, then optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointers #1422 and #1279, which name this count; credit for a refinement of jazivxt's public packing and of the authors its credit line names; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-ms09).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---
