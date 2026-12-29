---
type: is
id: is-01mb0gbbknw8abt4wr71qshkga
title: "Validate de Winter's s(891) = 30 and s(1671) = 41 (#1496), verify.c and side30.txt, side41.txt at 1dd4188: stage 4 audit of verify.c against verify31.c and asa.jp's checker and of SmallTilt.md, AllTilts.md and Arithmetic.md, replay (0.60 to 1.46 CPU-h), then the W7 independent cell-and-segment checker for C3"
kind: task
status: open
priority: 2
version: 5
delegate: coord-1225
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T08:58:24.756Z
updated_at: 2026-12-29T11:14:59.234Z
started_at: 2026-12-29T11:14:57.718Z
---
Validation of Joost de Winter's s(891) = 30 and s(1671) = 41 (jlevy/squares#1496, import bead think-tqpp), two cell-and-segment covering tables decided by verify.c, an adaptation of asa.jp's exact checker by way of verify31.c of #1490, at JoostdeWinter/square-packing 1dd41886ad8a6249396958e79bc7ecb7f724f611, s891_s1671_proof/. Opened by lane-ar-1229 in the intake pass of 29 December 2026 (epic think-sy2r). The register entries this serves list it under `unfinished_confirmations`.

## Validation
- Claim: s(891) = 30 and s(1671) = 41: side30.txt and side41.txt (FINITE K 24 4294967296; quarters of 360 x 360 and 492 x 492 area densities on cells of side 1/24, and 15 and 20 rows of line densities on segments of x = j, nonnegative integers over 2^32; the central line x = 15 of the even board counted once in each direction) have total masses 61227824286507/68719476736 < 891 and 344487905059219/206158430208 < 1671 (recomputed exactly here by the packet's checks/mass.py) and give every closed unit square in (0, K)^2 mass at least 1, decided by verify.c (645 lines, integer only, OpenMP, an optional AVX-512 path and a scalar path) over 3,499,200 and 6,858,432 starting boxes. The argument is in Proof.pdf (pinned by digest), rigorous/CORE-PROOF.md (asa.jp's PROOF.md, byte-identical to #1490's copy), extend/CHECK24.md, extend/SmallTilt.md, extend/AllTilts.md and extend/Arithmetic.md. Retained in packing/resources/web/de-winter-s891-s1671-exact-2026-12-29/.
- Run: (1) Stage 4 review: audit verify.c against verify31.c (95 lines removed, 275 added; it keeps verify31.c's functions, with sharp() in place of edgeNear(), and adds the AVX-512 eight-lane path with its signed-jump bound), and against asa.jp's exact/verify_exact.c (548 changed lines from squares-k2-minus-8 c393827, the checker the #1405 and #1416 reviews audited; 545 from squares-k2-minus-9 fe374ed; 540 from squares-k2-minus-10 8c7ba69, which upstream/verify_exact.c is byte for byte); prove or refute SmallTilt.md, AllTilts.md (both the scalar two-sided estimate and the AVX-512 signed-jump estimate) and Arithmetic.md, CHECK24.md's allowances (281,088 ticks under 2^20) and final half-angle interval, the even board's central line, and the input parser's range checks at d = 2^32. (2) Replay with the source's code after the audit: `gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify` and the same with `-DQ24_SCALAR`, then `./verify side30.txt` and `./verify side41.txt`, comparing the column lines and counts of logs/side30.log, side41.log, scalar30.log and scalar41.log (the AVX-512 path is used only where GCC defines __AVX512DQ__ and __AVX512CD__). Optionally the unmodified upstream checker on both tables, a second program that shares the covering argument and code. (3) Controls: a table with one heavy weight lowered and one with mass at least n must fail; a check that the start boxes cover the whole quarter domain at both sides, the even one included. (4) W7 slice for C3: the maintained independent checker of asa.jp's FINITE cell-and-segment format that think-6y7b (4) owes for T-579; one checker serves both beads if it reads d = 2^32 and an even side.
- Cost: (2) by the source's receipts, 512.33 + 1,656.73 = 2,169 CPU-s on the AVX-512 path and 785.02 + 2,309.17 = 3,094 CPU-s on the scalar path (README, three threads, GCC 14.2.0), so 0.60 CPU-hour for one path and 1.46 for both; the issue gives 9 and 28 minutes of processor time. The upstream checker's runs made 2,990,378,862 and 9,123,315,302 bound evaluations, about 20 times verify.c's, in 15,161 s and 16,438 s elapsed with the thread count unstated; not priced here. (1) reasoning, no CPU. (4) estimated with think-6y7b (4), not measured: one to two working days to write and test, 1 to 10 CPU-hours a side.
- Budget status: no compute cap is set for this pass; (2) and (3) are priced at minutes by the source and gated on (1); (4) gated on a W7 session.
- Possible subset under the cap: (1), (2) on one path, and (3).
- Depends on: none for (1) to (3); (4) is think-6y7b's W7 slice.
- Done when: a review record under docs/project/reviews/ with receipts raises the two entries to V3/C3, the next_rung T-586 and T-587 give (epistemics.md: C3 is a passing machine replay of exact, certificate-bearing evidence, which the weight tables decided in integers are) or records a defect; the W7 checker's receipts raise them to C3.
- Machine note: OpenMP over 15 and 21 start columns; about 9 and 28 CPU-minutes on the AVX-512 path, 13 and 38 on the scalar one; keep the overflow traps on; do not share the machine with a gate.

## One read for #1490 and #1496

The two folders share the method, the 1/24 mesh, the tick scale and asa.jp's rigorous/CORE-PROOF.md, byte for byte. verify.c keeps 370 of verify31.c's 465 lines and the notes CHECK24.md (16 lines removed, 21 added) and tests/ are close; Crossing.md of #1490 is replaced by SmallTilt.md, AllTilts.md and Arithmetic.md. So one review lane can read verify31.c's changes against asa.jp's checker (think-6y7b (1)) and then verify.c's changes against verify31.c, and one independent checker serves T-579 and both entries here. What #1496 adds to that read: the AVX-512 signed-jump bound, the one-sided curvature bounds of the first-order line estimate, the per-edge crossing bound of AllTilts.md, the even side, and d = 2^32 in place of 2^24.

## Notes

Registered on branch lane-ar-1229 (commit 5f87cc30d6, not yet on main) as T-586, s(891) = 30, V0/C0, S5, and T-587, s(1671) = 41, V0/C0, S4. Each entry lists this bead twice under `unfinished_confirmations`.

- Stage 4 audit and replay, C3. Priced from the source's receipts: T-586 at 0.14 CPU-h (AVX-512 path) up to 0.36 (both paths), T-587 at 0.46 up to 1.1. Together that is 0.60 to 1.46 CPU-h.
- Second route, C3, the W7 checker: T-586 at 1 to 10 CPU-h, as think-6y7b estimates for side 31. T-587 at 2 to 18 CPU-h, the same estimate scaled by board area, (41/31)^2 = 1.75. Both are estimates, not measurements.

think-6y7b's W7 consumer list does not yet name T-586 or T-587. It should, so that one checker serves T-579, T-586 and T-587.

2026-12-29 (coord-1225, PR 1499 round 1): (a) Review A, finding A9: "Done when" said V3/C2; the entries' next_rung is V3/C3, and C3 is right for a passing replay of the exact tables, so the description now says so. (b) Scope, review B's B8: on #1490 (comment 8181884983, 10:06:10Z) the author answered the project's question. #1496's verify.c is a further change to verify31.c, so one review does not cover both, and the comment names five new parts: (1) crossings() with a local angular-derivative bound and new rounding rules; (2) prepare() using the partial cancellation of opposite edges, averaged over the motion (factor 1/2); (3) the sharp() estimate in the first tilt interval, to about 1.8 degrees, where verify31.c used the pointwise estimate; (4) one-sided curvature bounds for the line endpoints' remainder terms; (5) the optional AVX-512 path's use of a density jump's sign, which the scalar build leaves out (its logs prove both cases). The arguments are in s891_s1671_proof/extend/ (AllTilts.md, SmallTilt.md, Arithmetic.md). The audit reviews verify31.c's shared idea once (for T-579) and then these five parts. (c) Review A, finding A3: #1498 (think-mpqw, lane-as-1229) reports s(775) = 28 and s(832) = 29 with a verify.c whose mathematical part, from '#include <stdint.h>' to the line before '#ifndef NO_MAIN', the author says is identical to #1496's; lane AS checks that claim. If it holds, this audit and its replay cover the T-588 and T-589 that #1498's PR proposes, at about 10 minutes of one core each by the source, and the family s(k^2 - 9) = k would extend to k >= 28.
