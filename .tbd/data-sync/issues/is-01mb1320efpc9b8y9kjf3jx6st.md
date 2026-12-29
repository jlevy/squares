---
type: is
id: is-01mb1320efpc9b8y9kjf3jx6st
title: "Validate #1501's five-unit statement (T-591) and 22 lower bounds (T-592): a read of #1290's area engine, replay of the 19 area tables with controls, and PROOF.md's case split for k = 21..31"
kind: task
status: open
priority: 2
version: 11
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T14:25:21.359Z
updated_at: 2026-12-29T19:59:38.319Z
---
Validation owed by #1501's registration (import bead think-r58e) of T-591, de Winter's five-unit statement s(n)^2 >= min{(k + 1)^2, n + 5}, strict where s(n) < k + 1, for the 572 nonsquares 442 to 1023 (21 <= k <= 31), and T-592, 22 strict lower bounds from s(442) > 21.149 to s(965) > 31.145, both V0/C0 under A3 (registered on lane-au-1229, not yet on main). Source: JoostdeWinter/square-packing five_units_dec29/ at c94cd7679ba1e71d93152e3f64fc8ed097516d4b (13:25:37Z), the only commit touching the folder (it is unchanged at 07982ab). Retained in packing/resources/web/de-winter-five-units-2026-12-29/, with SquarePacking.pdf.

## Validation
- Claim: the 19 new tables are #1290-format area tables (densities in integers over S = 1e9 and D = 1e10), not cell-and-segment tables; each total is below n by about 1.02e-6 to 1.05e-6 (rebuilt exactly here by the packet's checks/mass.py), and the source's checker decides that every unit square of the board has mass at least 1. PROOF.md's case split settles each of the 572 counts by an earlier bound or a new table.
- Run: (1) A read of the checker. Its 14 engine files are byte-identical to #1290's copies at 9547af04 or T-550's at d195a287, and the periodic verify.py is T-550's: #1290's area engine as compiled, accelerated/check.cpp with split.cpp, spatial.h and group.h (1,200 lines), with proofcheck.py's centre windows and angle roots. No review here has read that engine: the #1290 review (docs/project/reviews/review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md, Source Code Audit) read six other program files of the same folder in full (s94_proof/check.py, analytical/eighteen/, eleven/ and shifted/), none of them under accelerated/. The engine shares nothing of substance with the audited cell-and-segment checkers. (2) Replay of the 19 tables with that engine (`check.py --mode all-new` and its C++ program, read before it is built), comparing logs/; controls: a table with one heavy density lowered and one with total at least n must fail. (3) The case split: check family.csv and PROOF.md's ledger against the register. By lane AU's count, Karakus's method leaves 24 counts without the strict form: the 19 new tables; 578 and 843, whose #1290 values are unregistered and which the new tables settle; and 1002, 1008 and 1013, which rest on family.csv's 15-period extensions of #1461's covers beyond T-550's registered scope (it ends at 1000), so only the weak form holds there by the record (T-584's sqrt(n + 5)) until those extensions are checked. (4) A second route: the #1246 clean-room checker reads this format.
- Cost: (2) about 25 minutes of one core by the issue and the README (at most 158 s a table); the logs hold 4,812 s of wall time on two threads, 449 s at most (903), and state no CPU time. (4) about 6.5 CPU-hours, estimated, not measured. (1) and (3) are reading.
- Budget status: no compute cap is set for this pass; (2) is gated on (1).
- Depends on: none for (1) to (3).
- Done when: a review record under docs/project/reviews/ with receipts raises T-591 and T-592 to the rung the owner sets (C3 for a passing replay of the exact tables), or records a defect; or the owner closes it.
- Open for the owner (not decided here): whether the six 15-period extensions at 1001, 1002, 1007, 1008, 1012 and 1013, which exceed the record by 0.016 to 0.029 and which improvements.csv does not claim, should be registered.

## Notes

2026-12-29 (coord-1225): description rewritten from lane AU's stage 3 report (lane-au-1229, think-r58e's notes). The pin is c94cd76, not 07982ab (the folder is the same at both); the tables are #1290-format area tables, not cell-and-segment; the checker is #1290's area engine, not one of the audited checkers; 578 and 843 rest on new tables, not on registered #1290 bounds, and 1002, 1008 and 1013 rest on unregistered extensions of #1461's covers; the price is the issue's 25 CPU-minutes, the logs' 4,812 wall-seconds, and the #1246 clean room's estimated 6.5 CPU-hours.

2026-12-29 (coord-1225): corrected the description's account of the engine's review. The #1290 review read six of that folder's program files in full (its Source Code Audit), but none under accelerated/, the engine #1501 runs, so lane AU's account stands; the description now names both.

2026-12-29 (coord-1225, PR 1503 round 1): review C's C8 recomputed the three covers' totals (16.7614, 16.857, 16.933 in #1461's periodic format; C, S and P equal prices.csv at all 16 rows; 15-period masses 1002 - 0.324245, 1008 - 0.285378, 1013 - 0.400289; all six covers period 1 between c and N - c). Its receipts are not retained, so T-591's open item keeps its wording; what remains after C8 is that the 15-period boards still give every unit square mass at least 1, which rests on #1461's PROOF.md and verify.py, unread. C6: the six extensions now have the not_registered key fifteen-period-extensions-1001-to-1013. C1: the record's verified entries settle all 390 counts 37 to 440 in the strict form (checks/rows_6_to_20.py), so rows 6 to 20 are left unregistered; whether T-591's registered scope should cover them too is the owner's question.

2026-12-29 (coord-1225, from lane BD, lane-bb-1229, slice 2, not yet on main): The final reply of #1501 names this bead for four things: the read of the area engine, the replay of the 19 tables with controls, the independent confirmation by the clean room of #1246's review (about 6.5 processor-hours), and the totals of the three covers that family.csv extends to 1002, 1008 and 1013. Two decisions are the owner's, as the reply says: whether T-591's registered scope takes in rows 6 to 20, and whether to register the 15-period extensions' sides at 1001, 1002, 1007, 1008, 1012 and 1013. If the author answers either question, read the answer into #1501's entry as a follow-up comment.
