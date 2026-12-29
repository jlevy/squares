---
type: is
id: is-01mazs97rdyrj6t6jq4d0w2994
title: "Validate de Winter's s(952) = 31 (#1490), verify31.c and table.txt at 591f56d: stage 4 audit of the diff against asa.jp's checker and of Crossing.md, replay (0.37 to 0.53 CPU-h), then a W7 independent cell-and-segment checker for C3"
kind: task
status: open
priority: 2
version: 12
delegate: coord-1225
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:15:18.029Z
updated_at: 2026-12-29T16:38:36.164Z
started_at: 2026-12-29T02:15:24.953Z
---
Validation of Joost de Winter's s(952) = 31 (jlevy/squares#1490, import bead think-4qxq), a cell-and-segment covering table decided by verify31.c, an adaptation of asa.jp's exact checker, at JoostdeWinter/square-packing 591f56ddbdb416f62257b5b25cbd105a5f668aa9, s952_proof/. Opened by lane-am-1229 in the intake pass of 29 December 2026 (epic think-sy2r). The register entry this serves lists it under `unfinished_confirmations`.

## Validation
- Claim: s(952) = 31: table.txt (FINITE 31 24 16777216; 138,384 area and 5,580 line coefficients, nonnegative integers over 2^24) has total mass 2299914148327/2415919104 < 952 and gives every closed unit square in (0, 31)^2 mass at least 1, decided by verify31.c (465 lines, integer only, OpenMP) over 3,981,312 starting boxes, with the argument in SquareMath-952-Exact.tex, rigorous/CORE-PROOF.md (asa.jp's PROOF.md, byte-identical), extend/CHECK24.md and extend/Crossing.md. Retained in packing/resources/web/de-winter-s952-exact-2026-12-28/.
- Run: (1) Stage 4 review: audit the diff of verify31.c against asa.jp's exact/verify_exact.c at asa20261224/squares-k2-minus-9 fe374ed (307 changed lines: q = 24, the crossings() estimate and the W term, SLACK 2^20 ticks, paired-line constants 6u, first_tilt), prove or refute Crossing.md's integrated bound for the density change along a moving edge and CHECK24.md's allowances (281,088 ticks under 2^20) and final half-angle interval; the unchanged parts rest on the 24 December audit of asa.jp's checker (reviews of #1405 and #1416), whose version against fe374ed's should be confirmed. (2) Replay with the source's code after the audit: `gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify31.c -o verify31` and `./verify31 table.txt`, comparing the 16 column lines and the counts of logs/full.log (493,135,696 bounds, 154,583,528 accepted, 650,626 special, 0 open, minimum 87,006 ticks); exact mass by an independent reader. (3) Controls: a table with one heavy weight lowered and one with mass at least 952 must fail; a check that the start boxes cover the whole quarter domain. (4) W7 slice for C3: a maintained independent checker of asa.jp's FINITE cell-and-segment format, consumers T-579, T-586, T-587, T-588, T-589 and T-590 (de Winter's s(891), s(1671), s(775), s(832) and s(1590), whose tables use d = 2^32 and, at sides 30, 28 and 40, an even side; think-6uza (4) waits on this checker) and T-541, T-542, T-546 and T-550: exact mass, the mass of a closed unit square from its intersection with cells and segments, a rigorous bound over boxes of (x, y, angle) by its own method and subdivision, and the controls of (3).
- Cost: (2) 1,347 CPU-s on one core (Claude Opus 5.6's run) and 1,923 CPU-s on nine threads (the source's second run), so 0.37 to 0.53 CPU-hour by the source's receipts; (1) reasoning, no CPU; (4) one to two working days to write and test and an estimated 1 to 10 CPU-hours to run at side 31; estimates, not measured.
- Budget status: (1) and (2) runnable with no compute cap set (under one CPU-hour); (4) gated on a W7 session.
- Possible subset under the cap: (1), (2) and (3) together.
- Depends on: none for (1) to (3); (4) is its own slice.
- Done when: a review record under docs/project/reviews/ with receipts raises T-579 to V3/C3, the next_rung T-579 gives (auditing verify31.c's changes and replaying table.txt with controls; epistemics.md: C3 is a passing machine replay of exact, certificate-bearing evidence), or records a defect; the W7 checker of the cell-and-segment format adds a second route. (Corrected 2026-12-29 by coord-1225 after reviews A, A9, and C, C3 of PR 1499: this line said V3/C2.)
- Machine note: OpenMP over 16 start columns; about 22 minutes on one core, 8 minutes on nine threads; keep the overflow traps on; do not share the machine with a gate.

## Notes

2026-12-29 (lane-am-1229, commits 0445769382 and 15c416aed7 on branch lane-am-1229, not pushed): T-579 lists this bead under unfinished_confirmations (C2 replay, C3 W7 checker); packet packing/resources/web/de-winter-s952-exact-2026-12-28/ retains table.txt, verify31.c and the notes at 591f56d. Nothing run yet.

2026-12-29 (lane-ar-1229, appended at coord-1225's request; the bead stays claimed by lane-am-1229): the W7 slice (4) gains two consumers, T-586 (s(891) = 30) and T-587 (s(1671) = 41), registered for #1496 on branch lane-ar-1229 at 5f87cc30d6, not yet on main. Their validation bead is think-6uza, which names this slice for its C3 second route. Consumers of (4) are now T-579, T-541, T-542, T-546, T-550, T-586 and T-587. To serve the #1496 tables the checker must also read d = 2^32 (side30.txt, side41.txt; table.txt uses 2^24) and an even side, K = 30, where the central line x = 15 is counted once in each direction. Its run is estimated at 1 to 10 CPU-hours at side 30 and 2 to 18 at side 41, by board area from this bead's side-31 estimate; not measured. Packet: packing/resources/web/de-winter-s891-s1671-exact-2026-12-29/ (pin 1dd41886ad8a).

2026-12-29 (coord-1225, review A of PR 1499, finding A9; appended only, the bead is lane-am-1229's): "Done when" says the review raises T-579 to V3/C2 "reproduced with the producer's code". The register's next_rung for T-579, T-586 and T-587 is V3/C3, and epistemics.md gives C3 for a passing machine replay of exact, certificate-bearing evidence, which the weight tables decided in integers are. The holder should correct "Done when" to V3/C3. #1498 (think-mpqw) may add T-588 and T-589 to slice (4)'s consumers, if its PR registers them.
2026-12-29 (coord-1225): lane-am-1229 finished with PR 1495's merge, so this bead went back to the coordinator (delegate coord-1225, open) when its "Done when" was corrected to V3/C3 after reviews A (A9) and C (C3) of PR 1499.

2026-12-29 (coord-1225, PR 1502 round 1, review A's A4): the W7 consumer list in (4) now names T-586 and T-587 (#1496, on main since PR 1499) and T-588 and T-589 (#1498, registered on PR 1502), whose validation think-6uza owns. The checker must read d = 2^32 and an even side (30 and 28) to serve them.

2026-12-29 (coord-1225): T-590, de Winter's s(1590) = 40 (#1500, side40.txt, FINITE 40 24 2^32), added to the consumer list; registered on lane-at-1229 and integrated on lane-av-1229 for the next intake PR. #1501's T-591 and T-592 rest on #1290-format area tables, not this format, so they are not consumers (their validation is think-cq12).
