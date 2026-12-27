---
type: is
id: is-01matkzhex7m4xafe8tna7kerp
title: "Import Joost de Winter: upper bounds at 378, 412, 413 and 547 by two tilted bands in an L, JoostdeWinter/square-packing n378 and n412_n413_n547 (#1458)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-q-1227
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:06:25.244Z
updated_at: 2026-12-27T02:25:00.692Z
started_at: 2026-12-27T02:06:30.179Z
---
Issue #1458 (JoostdeWinter, 09:43:17Z on 26 December 2026) reports exact rational packings of 378, 412, 413 and 547 squares, each below the SquareMath value of 26 December 2026 and the shortest public coordinates the author found, each above a Kaggle per-puzzle score with no public coordinates. Source: JoostdeWinter/square-packing, folders n378 (e8ce991) and n412_n413_n547 (7708421). Stage 1 (triage) by lane-q-1227 under think-sy2r (coord-1225, the intake pass of 27 December 2026). Import bead and answer bead.

## Notes

2026-12-27 (lane-q-1227, under think-sy2r): stage 1 of jlevy/squares#1458 is entered in packing/campaign/result-requests.yaml with triage pending, on local branch lane-q-1227 at 8bba7d53c7 (not pushed), with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-q-1227-triage-1458-1460.yaml, which needs the coordinator's compare_paper_renders measurement. Pin: JoostdeWinter/square-packing at the head d195a28736859a7d4ecf3ee71029f51f2d2808e1 by git ls-remote at 01:59:53Z on 27 December; n378/ added by e8ce991 (tree 134f5c1d, 12 files, 269,977 bytes, 11 of 11 SHA256SUMS lines match) and n412_n413_n547/ by 7708421 (tree 4efdf8b9, 20 files, 740,950 bytes, 19 of 19 match), both unchanged to the head. The watch read through d195a28 in intake-watch.yaml is this bead's. Four results, n378-upper-bound, n412-upper-bound, n413-upper-bound and n547-upper-bound, queued on this bead. Exact sides from the certificates' H/D, below the standing witnesses of the n = 325 to 1024 partition (manifest.json SHA-256 f99bcc1a...e5) by 0.002916619409, 0.000320889498, 0.003576409424 and 0.002457015408; each stated bound is the 12-place ceiling. Göbel above all four. Each is above a Kaggle score with no public coordinates (by 0.002846, 0.002788, 0.000016 and 0.000669). At 413, #1362's verified 20.816847316330239 (PR 1392) came first; this claim is 0.003440740138 below it. #1279 names 378 and 547, #1422 378 and 413; this file holds no side of either there. Nothing retained, checked or run; no ledger run; measure_identity and contraction_margin not run.
Owner questions, as the entry's notes give them: how the Kaggle scores without public coordinates count in the report order (the question think-oz4f, think-d0nk and think-yvvo hold; PR 1457's owner list, item 21); credit and the kind of each result, given the issue's "No public packing served as a starting point" and the READMEs' centre matches with the public packing of the same count (305 of 378, 324 of 412, 334 of 413, 507 of 547 within 0.1); the licence (MIT by the repository, no folder notice) and retention; the order at 413 against #1362 and at 378, 413 and 547 against the pointers #1279 and #1422; and the path into the partition (think-31o1).
Pricing: 390,328 pairs on main's two exact routes and the #1318 packet's clean-room verifier on the four .pin files, a few CPU-minutes; contraction_margin and measure_identity minutes more; retention about 1.0 MB (0.52 MB without the figures). No tool is missing. Routine and cheap once the owner's questions are answered; not done here, as the brief puts validation outside this slice.
Draft acknowledgement for jlevy/squares#1458, rendered on 2026-12-27 by check_requests.draft(issue, load_register(positions=True), repository) from the lane-q-1227 tree at 08349a8b2e, whose 1458 entry is that of 8bba7d53c7 (`--draft` refuses off main). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(378) ≤ 19.919205982213, rounded up at 12 places, by an exact rational packing of side 1991920598221286908825/10^20 = 19.91920598221286908825 (n378/n378.pin), stated as 0.002916 below the SquareMath value of 26 December 2026, below the shortest public coordinates found, 19.920122130205 (alexchilton, shared by Seddik turki), and above the Kaggle per-puzzle leaderboard's 19.916359953596, whose coordinates are not public; two bands of tilted squares in an L, found by a search that pictures of public packings suggested: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointers #1279 and #1422, which name this count; credit and the kind of the result, for a packing the issue says started from no public packing, and the folder's README says 305 of its 378 centres lie within 0.1 of a centre of the public packing of 378; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-1img).
- s(412) ≤ 20.793383094244, rounded up at 12 places, by an exact rational packing of side 2079338309424365149881/10^20 = 20.79338309424365149881 (n412_n413_n547/certificates/n412.pin), stated as 0.000320 below the SquareMath value of 26 December 2026, below the shortest public coordinates found, 20.793703983221 (JoeGun and jazivxt), and above the Kaggle per-puzzle leaderboard's 20.790594816949, whose coordinates are not public; two bands of tilted squares in an L, set up with the tilt angles and row lengths of the public packings of 374, 415 and 456: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates; credit and the kind of the result, for a packing the issue says started from no public packing, and the folder's README says 324 of its 412 centres lie within 0.1 of a centre of the public packing of 412; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-1img).
- s(413) ≤ 20.813406576193, rounded up at 12 places, by an exact rational packing of side 2081340657619241341081/10^20 = 20.81340657619241341081 (n412_n413_n547/certificates/n413.pin), stated as 0.003576 below the SquareMath value of 26 December 2026, below the shortest public coordinates found, 20.815945998861 (JoeGun and jazivxt), and about 0.000016 above the Kaggle per-puzzle leaderboard's 20.813390559534, whose coordinates are not public; two bands of tilted squares in an L, set up with the tilt angles and row lengths of the public packings of 374, 415 and 456: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier reports at this count, #1362 and #1422; credit and the kind of the result, for a packing the issue says started from no public packing, and the folder's README says 334 of its 413 centres lie within 0.1 of a centre of the public packing of 413; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-1img).
- s(547) ≤ 23.855274835657, rounded up at 12 places, by an exact rational packing of side 2385527483565649120579/10^20 = 23.85527483565649120579 (n412_n413_n547/certificates/n547.pin), stated as 0.002457 below the SquareMath value of 26 December 2026, below the shortest public coordinates found, 23.857705685729 (samanyu1808), and above the Kaggle per-puzzle leaderboard's 23.854605714637, whose coordinates are not public; two bands of tilted squares in an L, set up with the tilt angles and row lengths of the public packings of 374, 415 and 456: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates and against the earlier pointer #1279, which names this count; credit and the kind of the result, for a packing the issue says started from no public packing, and the folder's README says 507 of its 547 centres lie within 0.1 of a centre of the public packing of 547; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-1img).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---
