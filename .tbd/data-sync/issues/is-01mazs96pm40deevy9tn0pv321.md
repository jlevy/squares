---
type: is
id: is-01mazs96pm40deevy9tn0pv321
title: "Validate de Winter's directional-selector tables: s(58) = 8 (#1485), s(93) = 10 and s(217) = 15 (#1486), verify.cpp at c1e86ec: stage 4 audit and replay (about 0.15 CPU-h, 1.6 more with overflow traps), then a W7 independent selector-table checker for C3"
kind: task
status: in_progress
priority: 2
version: 4
delegate: lane-am-1229
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:15:16.948Z
updated_at: 2026-12-29T17:54:11.182Z
started_at: 2026-12-29T02:15:24.234Z
---
Validation of Joost de Winter's three directional-selector tables, s(58) = 8 (jlevy/squares#1485, import bead think-v6py) and s(93) = 10 and s(217) = 15 (jlevy/squares#1486, import bead think-pae0), all decided by one program, s58_proof/verify.cpp, at JoostdeWinter/square-packing c1e86ec56c124257a32ed5da6a04dd1cafee2b07. Opened by lane-am-1229 in the intake pass of 29 December 2026 (epic think-sy2r). The register entries this serves list it under `unfinished_confirmations`.

## Validation
- Claim: s(58) = 8, s(93) = 10 and s(217) = 15, each lower bound by a table of nonnegative weights on directional selectors (data58.txt, 843 rows, M = 57.876430 < 58 x 0.998015276; data93.txt, 5,227 rows, M = 92.896720 < 93 x 0.998902; data217.txt, 7,462 rows, M = 216.507803 < 217 x 0.997851638) and a subdivision of positions and angles (tree58.bin, tree93.bin, tree217.bin), decided by verify.cpp (C++17, 360 lines, int64 and int128), with the argument in s58_proof/PROOF.md (Steps 1 to 7; Lemma 1 separation, Lemma 2 the 18 directions, Lemma 3 corner minimum of a function concave in each variable, the curvature corrections, Step 6 near-axis tiles, the rounding allowances). Retained in packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/ (trees pinned by digest).
- Run: (1) Stage 4 review: hand audit of PROOF.md Steps 1 to 7 against verify.cpp line by line (PROOF.md maps steps to lines), in particular the curvature bounds c of Step 5, the three line cases of Step 6, the overflow argument, and the claim that floating point affects only the square-root guess, the cut slopes and the printing. (2) Replay with the source's code after the audit: build verify.cpp with g++ and clang, and with -fsanitize=signed-integer-overflow,shift trapping; run `./verify data58.txt tree58.bin 1`, then data93/tree93 and data217/tree217 from s93_s217_proof/; compare the printed M, theta, box counts (1,959,237; 6,825,024; 7,524,164) and the PROVED line with the source's. (3) Controls: one-row-dropped tables and a raised theta must fail; the exact M recomputed from each table by an independent reader; and at n = 93 the consistency control with T-549: asa.jp's dual witness at (k, c) = (10, 7) (limits/ of asa20261224/squares-k2-minus-9 at fe374ed) must claim some selector of data93.txt above total weight 1, or one of the two claims is wrong. (4) W7 slice for C3: a maintained independent checker of directional-selector tables (packing/devtools or packing/cases), consumers T-576 to T-578, T-547 (#1447) and T-531's shifted rows (#1444): read the table format, compute M exactly, derive a tile's claim from the definition by Lemma 2's directions without verify.cpp's formulas, bound the claim over boxes of (x, y, t) by its own rigorous method (outward-rounded interval or exact rational arithmetic with explicit Lipschitz or curvature bounds) and its own subdivision, and refuse the controls of (3).
- Cost: (2) 18 + 293 + 202 = 513 CPU-s by the source's receipts (README tables, one Linux core), about 1.6 CPU-hours more for the overflow-trap builds of 93 and 217 (estimate from the 58 ratio, 222 s to 18 s); (1) reasoning, no CPU; (4) about one working day to write and test, and an estimated 1 to 10 CPU-hours to run at 93 and 217 (a plainer bound than the source's corner bound needs more boxes), under 0.5 CPU-hour at 58; estimates, not measured.
- Budget status: (1) and (2) runnable with no compute cap set, (2) within the one-CPU-hour item cap without the trap builds; (4) gated on a W7 session.
- Possible subset under the cap: the audit, the plain replay of all three tables and the 58 trap build (about 0.2 CPU-hour), the controls, and the exact masses; the 93 and 217 trap builds after.
- Depends on: none for (1) to (3); (4) is its own slice.
- Done when: a review record under docs/project/reviews/ with receipts in a review packet raises T-576, T-577 and T-578 to V3/C2 (reproduced with the producer's code) or records a defect; the W7 checker's receipts raise them to C3.
- Machine note: verify.cpp is multithreaded; one core is enough for 58, and 93 and 217 take about five minutes each on one core; the trap builds should not share the machine with a gate.

## Notes

2026-12-29 (lane-am-1229, commits 0445769382 and 15c416aed7 on branch lane-am-1229, not pushed): T-576, T-577 and T-578 list this bead under unfinished_confirmations (C2 replay, C3 W7 checker); packet packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/ retains the tables and verify.cpp at c1e86ec, with the three trees pinned by digest (fetch them at the pin for the replay). Nothing run yet.

2026-12-29 (coord-1225, from lane AX, lane-ax-1229): #1485: 3b869ec changes PROOF.md, PROOF.pdf, READMEs and SHA256SUMS only. verify.cpp, data58.txt and tree58.bin keep one blob from 3b869ec^ to 8323c89. Read and not run, verify.cpp's three corrections (lines 118, 119-121, 143) subtract c*delta^2/8 with PROOF.md's c. The review should read the new Step 5 (g(t) - c(t - m)^2/2) against those lines. #1486: the author reports T-549's reconciliation (177 unshifted rows max 0.9953; 3,743 of the 5,050 shifted rows above 1, max 1.160 at row 2064) using asa.jp's packing_k10.txt, which is NOT retained here. The row counts and row 2064 were checked here (checks/rows93.py). The consistency control (recomputing those totals) stays on this bead and needs packing_k10.txt from asa20261224/squares-k2-minus-9 retained first.
