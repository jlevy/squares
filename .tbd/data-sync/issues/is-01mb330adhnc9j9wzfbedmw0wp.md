---
type: is
id: is-01mb330adhnc9j9wzfbedmw0wp
title: "Import Joost de Winter: more than 5.5 units empty above k^2 squares for k = 7..31, so side sqrt(k^2+6.5) holds k^2, and 26 raised lower bounds from 50 to 969 (#1513)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-30T09:02:54.896Z
updated_at: 2026-12-30T09:02:54.896Z
---
Joost de Winter's report that for 7 <= k <= 31 a square of side at least k and below k + 1 holding more than k^2 unit squares leaves more than 5 1/2 units empty, so a square of side up to sqrt(k^2 + 6.5) holds exactly k^2; with 21 new weight tables and 26 raised lower bounds.

Issue: https://github.com/jlevy/squares/issues/1513, opened 08:33:39Z on 30 December 2026. Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. The blind review and replay are think-o5i2's, separate from this bead. It extends issue 1501 (T-591, T-592), whose validation is think-cq12's.

## Notes

2026-12-30 (lane-rec1230a, records lane under think-35bc and think-pinx): entered in result-requests.yaml at triage pending, read-only. Everything below is stated by the source and not checked here unless it says "on main".

1. Pin (the issue's own). JoostdeWinter/square-packing at 7577cdc91669bc8c8fbb7403019f7b5c915b40e2 (08:27:04Z on 30 December 2026, with a Co-Authored-By trailer naming Claude Opus 5.6), the head by git ls-remote at 08:57Z and the only commit that touches five_and_a_half_dec30/ (288 files: 22 area tables, 10 periodic covers, 62 earlier profiles under historical/, 97 logs, the engine, a copy of issue 1344's 731 proof under prior731/, Karakuş's two interpolation modules under taper/). Root LICENSE is MIT; the README says project data are included under CC BY 4.0 with the original notices in baseline/ and engine/. The same commit is the source of issue 1512 (think-scef).

2. Claims, as the issue, README.md and PROOF.md state them.
(a) Theorem 1: P(L) = k^2 for k <= L <= sqrt(k^2 + 13/2), 7 <= k <= 31. For k = 7 and 21 to 31 by twelve area tables giving s(k^2 + 1) > B with B^2 > k^2 + 13/2 (50 at 7.45; 442, 677 and 962 new; eight tables of issue 1501); for k = 8 by issue 1325 (s(65) > 8.42350067); for 9 to 20 by issues 1325 and 1344 (s(n)^2 > n + 49/8). The issue body also names issue 1290 for 8 to 20.
(b) Theorem 2: for 7 <= k <= 31 and k <= L < k + 1, if n > k^2 squares fit at side L then L^2 - n > 11/2; so for each of the 950 nonsquares from 50 to 1,023, s(n) = k + 1 or s(n)^2 > n + 11/2. Issue 1501 had 5 for 6 <= k <= 31; row 6 "retains its earlier status".
(c) 26 raised lower bounds (improvements.csv), by 0.0014 to 0.0124: strict at 50 (7.45), 442 (21.1544), 627 (25.1497), 677 (26.1248), 787 (28.1515), 844 (29.1463), 902 (30.1249), 903 (30.1415), 962 (31.1048), 963 (31.1209), 964 (31.1369), from eleven new area tables; weak at 487 (22.1976), 488 (22.219), 531 (23.1638), 579 (24.1775), 581 (24.219), 679 (26.1638), 732 (27.1572), 733 (27.1763), 734 (27.1976), 845 (29.1636), 848 (29.219), 904 (30.158), 905 (30.175), 965 (31.153), 969 (31.219), from ten new periodic covers of sides 21.153 to 21.219 extended by 1 to 10 whole periods.
(d) P(k + 0.1048) = k^2 for 1 <= k <= 31, from the table at 962 by border steps.
The proof also uses the 15-period extensions at 1,001 to 1,015 (above1000.csv), the ones the comment of 30 December on issue 1501 reports. Disclosure: "The proof builds on my earlier tables and on Hakan Karakuş's work in #1494. GPT-6.3 Astra did the work under my direction. Claude Opus 5.6 repeated the check of the 21 new tables, rebuilt the deductions with separate code, and tested the tables with another separate program." The README adds: "The earlier theorems that the proof cites were not repeated."

3. Against main at 57f524a7e9, by a scratch program of this lane (not committed; it reads the record as checks/record_1501.py of the packet de-winter-five-units-2026-12-29 does, with T-591 and T-592 counted in, closed under G-006 and G-007; the retain stage should redo it in the new packet's checks/).
- All 26 values of (c) exceed the largest lower bound main holds at their counts, by the gains improvements.csv states. Main holds: at 50, 7.43759551448 (T-440, V3/C3, the case record's verified lane: 50 is the one count inside the 324 case records); at 627, 25.145 (T-454 at 731 by two border steps, V3/C3); at 442, 531, 677, 787, 844, 902, 903, 962, 963, 964 and 965, T-592's values (V0/C0: 21.149, 23.1559, 26.1202, 28.1473, 29.1424, 30.117, 30.1375, 31.1, 31.117, 31.13, 31.145); at 579, 581, 679, 733, 845, 905 and 969, T-585's (V0/C0); at 487, 488, 732, 734, 848 and 904, T-550's (V0/C0).
- So 11 of the 26 supersede a value of T-592 one day old, and half of T-592's 22 counts are raised again.
- (b) against T-591 (5 units, rows 21 to 31, V0/C0): main's lower bounds give s(n) >= k + 1 or s(n)^2 > n + 11/2 at every nonsquare of rows 7 to 31 except 27: 50; the 23 counts 442, 488, 531, 579, 581, 627, 677, 679, 732, 733, 734, 787, 844, 845, 902, 903, 904, 905, 962, 963, 964, 965 and 969; and 1002, 1008 and 1013. The first 24 are exactly the rows of the source's update-counts.csv; the last three are where the 15-period extensions are needed (beyond T-550's scope, which ends at 1,000). Rows 8 to 20 hold on main already, most counts through V0/C0 entries (T-550 at 209 of them).
- Issue 1434: pending.csv accounts for all 457 of its entries and claims no new credit; of the 19 counts that issue was narrowed to, this one raises seven again (442, 627, 677, 902, 962, 963, 964).

4. Price, by the source's own figures: `check.py --mode update` on the 21 new tables, 16 minutes on two cores; the family and "everything" modes "can take hours". A source program, so stage 4 (think-o5i2), not this bead's.

5. Owed. Stage 2: a packet at the pin. Stage 3 and the questions below. On GitHub: the intake label (no label when read at 08:56Z) and an acknowledgement reply; this lane posted nothing.

For the owner, not decided: (i) whether the 26 bounds and the 5 1/2 statement are registered at V0/C0 before review under decision A3, as T-591 and T-592 were; (ii) whether a registered 5 1/2 statement covers rows 7 to 31 or only the rows it is new in (7 and 21 to 31), the same question as T-591's rows 6 to 20, still open; (iii) how T-591 and T-592 are marked once superseded in part; (iv) the count 50, where a registered and verified bound would move a case record's verified lane; (v) whether the six or fifteen sides above 1,000 enter with this import or with issue 1501's (think-cq12); (vi) the credit: de Winter, building on Karakuş's issue 1494 and his retained profiles, with GPT-6.3 Astra doing the work and Claude Opus 5.6's repeat disclosed.
