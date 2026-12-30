---
type: is
id: is-01mb12wq8bs4ngh3qnft4s647v
title: "Intake of #1500: s(1590) = 40 (de Winter, the #1496 checker), so s(k^2 - 10) = k for every k >= 40"
kind: task
status: closed
priority: 1
version: 9
delegate: lane-at-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T14:22:28.106Z
updated_at: 2026-12-30T02:28:19.939Z
started_at: 2026-12-29T14:22:43.688Z
closed_at: 2026-12-30T02:28:19.939Z
close_reason: "PR 1504 merged as 6bccd857cf on 30 December; stage 7 posted at 02:26-02:28Z after the site check (11,589 of 11,589): the #1500 and #1501 replies and closes of 29 December are recorded in the requests record by this PR (lane BD)."
resolution: null
duplicate_of: null
---
Issue #1500 by JoostdeWinter, opened 2026-12-29T13:36:52Z: s(1590) = 40, by a cell-and-segment weight table of side 1/24 on the 40 x 40 board (total weight 1589.988 < 1590), checked by a verify.c the author says is identical in its mathematical part to #1496's. With T-587 (s(1671) = 41) and T-555 (asa.jp, k >= 42) it would give s(k^2 - 10) = k for every k >= 40. Files: JoostdeWinter/square-packing tree/main/s1590_proof, added by c94cd76 (13:25:37Z) with a link fix in 07982ab (13:26:50Z). Stages 1-3 (triage, packet, registration as reported under owner decision A3) on a branch from PR 1502's head, opened as its own PR once PR 1502 merges. The audit of verify.c is shared with think-6uza.

## Notes

Stage 1 (triage), lane-at-1229, 2026-12-29 14:45Z.

Pin: JoostdeWinter/square-packing 07982abaf876930b0223a467ea08da125f794533 (tree 49295c0a7b), committed 13:26:50Z, head and main by git ls-remote at 14:27Z. git log -- s1590_proof gives two commits: c94cd7679b (13:25:37Z) adds s1590_proof/ with five_units_dec29/ (#1501, lane AU) and two root README paragraphs; 07982ab changes one link in s1590_proof/README.md (#1450 -> asa.jp's k^2-10 repository, "(T-555)"). The issue links tree/main and names no commit; the pin is this lane's. No comment and no label on #1500 at 14:27Z and 14:40Z; read_through is created_at, 13:36:52Z.

Claim map (every claim the folder makes):
1. s(1590) = 40 (k = 40 of s(k^2-10) = k), by side40.txt (FINITE 40 24 2^32) of mass 54631577338267/34359738368 = 1590 - 406666853/34359738368 and verify.c over 6,220,800 starting boxes, 0 unresolved. NEW: register T-590, optimality, V0/C0 under A3. No register entry holds 1590; the record's lower bounds there: G-001/T-083 39.885911, T-180 a(1590) = 39.913203, T-584 sqrt 1595 = 39.937451 (V0/C0), T-458 > 39.942943, T-462 > 39.943118 (row) / 39.943178 (inequality), T-543 > 39.952153 (k>=30 row) and > 39.953074 (k>=32 row, the largest, V3/C2), T-395 with G-006 > 39.500301. T-550's range ends at 1000; no case record (corpus <= 324).
2. s(n) = 40 for 1590 <= n <= 1600 by monotonicity: consequence, not registered apart. Only 1590 is new: 1591 T-548 (k>=32, V0/C0), 1592 T-540 (V3/C2), 1593 T-443 (V3/C3), 1594 T-427 (V3/C3), 1595 T-298 (V0/C1) and T-427 by monotonicity, 1596 T-081 (V0/C1) and T-427, 1597 T-064, 1598 T-086, 1599 T-084, 1600 area; T-540 with G-006 and the grid alone gives 1592..1600.
3. s(k^2 - 10) = k for every k >= 40, with T-587 (k = 41, V0/C0) and T-555 (k >= 42, V0/C1): would follow; not registered apart, as T-587 did for k >= 41.
4. The checker's identity with #1496's: checked here (below).
5. Claude Opus 5.6's floating-point search (lowest mass 1 + 2.00e-5 in 18,092 searches) and 21-minute single-core repeat: supporting, not part of the proof, no log.
G-006/G-007: the border step from s(1590) = 40 goes down to s(1513) = 39 (T-540), s(1438) = 38 (T-427), s(1365) = 37 (T-081; T-427 by monotonicity), s(1294) = 36 (T-086), s(1225) = 35 (area) and stops; up only to s(1671) <= 41, which the grid gives. Nothing new.

Checked at triage (packet checks/, run with -I on retained files; no source program run): mass.py rebuilds the board and finds the stated total exactly, < 1590, d = 2^32, all entries unsigned in [0, 16d], quarter symmetric; controls #1496 (41, 30), #1498 (28, 29), #1490 (31) give their recorded totals; nine altered copies refused. transcripts.py: search-replay.log's deficit line and c = 10, columns 0..19 once each, 0 open, the README's totals (476,948,018 bounds, 241,358,891 accepted, min 24,376 ticks), PROVED line; rows in whole wall-clock seconds (2,341 at the last), shell timing real 39m1.588s, user 47m1.626s, sys 0m11.703s; six altered logs fail; replay.py's two digests hold. checker_diffs.py: lines 42..598 of verify.c equal #1496's lines 42..598 and #1498's 46..602 byte for byte; outside, against #1496 two statements of main (side 40; deficit floor == 10), header comment identical; against #1498 32 removed + 7 added lines, the same two statements plus no attribution-line read and no guided build. Changes.md: the logged run used a more permissive input guard than the packaged checker.

Validation price: stage 4 is think-6uza's audit of #1496's checker plus the two statements, and a replay of side40.txt with the source's packaged program: 0.35 to 0.83 CPU-h by the source's statements (README's 21-min repeat; log's 2,833 CPU-s; issue's 20 to 50 min), not measured. Second route: think-6y7b's independent checker, 1.7 to 16.6 CPU-h by area scaling from side 31. Nothing here decides the covering without the source's code; the mass and the format are decided.

Acknowledgement: drafted as the import reply (this PR registers T-590), not posted.

Stages 2 and 3, lane-at-1229, 2026-12-29 15:35Z, committed locally on branch lane-at-1229 (base 2a5341cc61, PR 1502's head); nothing pushed or posted.
- e0f939505c retain: packet packing/resources/web/de-winter-s1590-exact-2026-12-29 at 07982ab (15 pinned, 8 retained, 2,392,981 bytes; 7 pinned-only, identical to s952's and s891-s1671's copies), checks/ (mass, transcripts, checker_diffs, neighbours), bibliography key [de Winter s1590 exact 2026-12-29], census spans, #1500 at triage pending, no-public-change record (all four papers byte-identical).
- 85d34a2392 register: T-590 (optimality, V0/C0 under A3, S4 as T-587; novelty previously-published), E-de-winter-1500-s1590-report, source coverage de-winter-1500-s1590-exact-2026-12-29, #1500 at triage done with validation [think-6uza], regenerated views; no-public-change record (only the explainer's register count, 589 -> 590).
- 63b16a903e release: re-pin DATA_REVISION to 85d34a23 (release_pin --check passes).
Validation: packing-validate --records 54/54 steps (116 s and 147 s); the 17-file pytest set 1630 passed (998 s); acquire_source --check PACKET_MATCHES_ITS_CONTRACT; check_added_blobs --base 2a5341cc61 --head HEAD PASS; check_release_impact --baseline-ref 2a5341cc61 every candidate disposed.
Stage 4 owed on think-6uza: read verify.c's two statements beyond #1496's audit; replay side40.txt with the packaged checker (no log of it exists: Changes.md says the logged run used a more permissive input guard). Drafts (not posted): pass-1229/ack-1500.md, pass-1229/news-1500-t590.yaml.

2026-12-29 (coord-1225, from lane BD, lane-bb-1229, slice 2, not yet on main): Stage 7 recorded (01dc475e97). #1500's entry in packing/campaign/result-requests.yaml is now closed, dated 2026-12-29. It records the final reply, issuecomment-8197537149 (jlevy, 19:37:31Z), which states T-590 at V0/C0, recorded and current, and names think-6uza and think-6y7b. read_through moves to that reply. The notes add the deploy (Pages deployment 8939997066, success 19:22:28Z; check_published_site --commit e73b9c946a 11,525 of 11,525; t-590.html 200 at V0/C0) and the close (completed, 19:37:32Z). They also add what the reply adds: it asks nothing; the 21-minute one-core repetition has no log in the folder; and s(k² − 10) = k for k ≥ 40 is not registered as a result of its own. `check_requests --report` now shows #1500 closed with no reply due. T-590's News item (intake-2026-12-29-de-winter-s1590, S4, PR 1503) is in 341047b65d.
