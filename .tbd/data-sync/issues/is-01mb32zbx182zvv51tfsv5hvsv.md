---
type: is
id: is-01mb32zbx182zvv51tfsv5hvsv
title: "Import Joost de Winter: s(720) = 27, so s(k^2-9) = k for every k >= 27, with a chain of 27 unturned squares and no turned square at two empty units or fewer (#1512)"
kind: task
status: open
priority: 2
version: 2
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-30T09:02:23.649Z
updated_at: 2026-12-30T09:03:01.840Z
---
Joost de Winter's report that s(720) = 27, so s(n) = 27 for 720 <= n <= 729 and, with issues 1490, 1496, 1498 and asa.jp's issue 1450, s(k^2 - 9) = k for every k >= 27; with two statements on how the squares lie.

Issue: https://github.com/jlevy/squares/issues/1512, opened 08:32:33Z on 30 December 2026. Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. The blind review and replay are think-jxhi's, separate from this bead.

## Notes

2026-12-30 (lane-rec1230a, records lane under think-35bc and think-pinx): entered in result-requests.yaml at triage pending, read-only. Everything below is stated by the source and not checked here unless it says "on main".

1. Pin (the issue's own). JoostdeWinter/square-packing at 7577cdc91669bc8c8fbb7403019f7b5c915b40e2 (08:27:04Z on 30 December 2026, "Add s(720) = 27, the 5.5 unit result, the counts 1001 to 1015 and two logs", with a Co-Authored-By trailer naming Claude Opus 5.6), the head by git ls-remote at 08:57Z and the only commit that touches s720_proof/ (46 files). Root LICENSE is MIT; s720_proof/LICENSE-asa.txt keeps asa.jp's notice. The same commit is the source of issue 1513 (think-ss8o) and of the comment of 08:32:57Z on issue 1501.

2. Claims, as the issue and s720_proof/README.md state them.
(a) s(720) = 27: the 27 x 27 grid less nine squares above; below, a measure on (0, 27)^2 (side27.txt: densities in units of 2^-32 on cells of side 1/24 and on 1/24 segments of the lines x = j, y = j) of total 445301986169899/618475290624 = 720 - 223079381/618475290624, giving every closed unit square strictly inside weight at least 1; decided by verify.c (asa.jp's method; its core stated byte-identical to the checker of issue 1496) over 3,048,192 starting boxes, 274,908,440 bounds, 138,705,365 accepted leaves, 0 unresolved (replay.log); a second arithmetic path (scalar.log); a clean-extraction run of about 17 minutes; Claude Opus 5.6's repeat on two cores in 10 minutes (repeat.log). "The proof at 27 uses no numerical result from another side."
(b) s(n) = 27 for 720 <= n <= 729, by monotonicity and the grid.
(c) s(k^2 - 9) = k for every k >= 27, taking as premises issues 1490, 1496, 1498 and asa.jp's 1450.
(d) Every packing of 720 unit squares in side 27 has a chain of 27 unturned squares from one wall to the opposite, consecutive squares sharing part of an edge; with 725 or more, chains in both directions (CHAINS.md).
(e) A packing in a rectangle with whole-number sides that leaves at most two units empty has no turned square; with three a turned square is possible in an emptied 2 x 2 corner; for a side above 27 the proof uses asa.jp's covering theorem (ALIGNMENT.md, LONG.md, rectangle/).
Disclosure: "The method and the original checker are by asa.jp. GPT-6.3 Astra did the work under my direction. Claude Opus 5.6 repeated the full check, read the arguments for the two extra results, and tested the weights with a separate program."

3. Against main at 57f524a7e9. 720 is above the 324 case records. Lower bound held: s(720) >= 26.96 (T-550, V0/C0); upper: the grid, 27. s(721) = 27 is T-540's (asa.jp, s(k^2 - 8) = k for k >= 24, V3/C2), so (b) is new only at 720. The family's other cases are all V0/C0 reports: T-548 (asa.jp, issue 1450, k >= 32), T-579 (952, k = 31), T-586 (891, k = 30), T-589 (832, k = 29) and T-588 (775, k = 28); so (c) rests on five unreviewed entries. Nothing on main states (d) or (e).

4. Price, by the source's own figures: the replay is about 10 to 17 minutes on two cores with GCC and OpenMP; it is a source program, so a stage 4 item (think-jxhi), not this bead's.

5. Owed. Stage 2: a packet at the pin (s720_proof/, 46 files, with the root LICENSE). Stage 3 and the questions below. On GitHub: the intake label (the issue had no label when read at 08:56Z) and an acknowledgement reply; this lane posted nothing.

For the owner, not decided: (i) whether s(720) = 27 is registered at V0/C0 before the review returns, as T-579 and T-586 to T-590 were under decision A3; (ii) whether the family statement for k >= 27 is an entry of its own while every other case is V0/C0; (iii) where the chain statement and the no-turned-square statement are held, since neither is a bound on s(n); (iv) the credit: de Winter after asa.jp, with GPT-6.3 Astra doing the work and Claude Opus 5.6's repeat disclosed.

## Notes

2026-12-30 (lane-rec1230a, records lane under think-35bc and think-pinx): entered in result-requests.yaml at triage pending, read-only. Everything below is stated by the source and not checked here unless it says "on main".

1. Pin (the issue's own). JoostdeWinter/square-packing at 7577cdc91669bc8c8fbb7403019f7b5c915b40e2 (08:27:04Z on 30 December 2026, "Add s(720) = 27, the 5.5 unit result, the counts 1001 to 1015 and two logs", with a Co-Authored-By trailer naming Claude Opus 5.6), the head by git ls-remote at 08:57Z and the only commit that touches s720_proof/ (46 files). Root LICENSE is MIT; s720_proof/LICENSE-asa.txt keeps asa.jp's notice. The same commit is the source of issue 1513 (think its import bead) and of the comment of 08:32:57Z on issue 1501.

2. Claims, as the issue and s720_proof/README.md state them.
(a) s(720) = 27: the 27 x 27 grid less nine squares above; below, a measure on (0, 27)^2 (side27.txt: densities in units of 2^-32 on cells of side 1/24 and on 1/24 segments of the lines x = j, y = j) of total 445301986169899/618475290624 = 720 - 223079381/618475290624, giving every closed unit square strictly inside weight at least 1; decided by verify.c (asa.jp's method; its core stated byte-identical to the checker of issue 1496) over 3,048,192 starting boxes, 274,908,440 bounds, 138,705,365 accepted leaves, 0 unresolved (replay.log); a second arithmetic path (scalar.log); a clean-extraction run of about 17 minutes; Claude Opus 5.6's repeat on two cores in 10 minutes (repeat.log). "The proof at 27 uses no numerical result from another side."
(b) s(n) = 27 for 720 <= n <= 729, by monotonicity and the grid.
(c) s(k^2 - 9) = k for every k >= 27, taking as premises issues 1490, 1496, 1498 and asa.jp's 1450.
(d) Every packing of 720 unit squares in side 27 has a chain of 27 unturned squares from one wall to the opposite, consecutive squares sharing part of an edge; with 725 or more, chains in both directions (CHAINS.md).
(e) A packing in a rectangle with whole-number sides that leaves at most two units empty has no turned square; with three a turned square is possible in an emptied 2 x 2 corner; for a side above 27 the proof uses asa.jp's covering theorem (ALIGNMENT.md, LONG.md, rectangle/).
Disclosure: "The method and the original checker are by asa.jp. GPT-6.3 Astra did the work under my direction. Claude Opus 5.6 repeated the full check, read the arguments for the two extra results, and tested the weights with a separate program."

3. Against main at 57f524a7e9. 720 is above the 324 case records. Lower bound held: s(720) >= 26.96 (T-550, V0/C0); upper: the grid, 27. s(721) = 27 is T-540's (asa.jp, s(k^2 - 8) = k for k >= 24, V3/C2), so (b) is new only at 720. The family's other cases are all V0/C0 reports: T-548 (asa.jp, issue 1450, k >= 32), T-579 (952, k = 31), T-586 (891, k = 30), T-589 (832, k = 29) and T-588 (775, k = 28); so (c) rests on five unreviewed entries. Nothing on main states (d) or (e).

4. Price, by the source's own figures: the replay is about 10 to 17 minutes on two cores with GCC and OpenMP; it is a source program, so a stage 4 item (think-jxhi), not this bead's.

5. Owed. Stage 2: a packet at the pin (s720_proof/, 46 files, with the root LICENSE). Stage 3 and the questions below. On GitHub: the intake label (the issue had no label when read at 08:50Z) and an acknowledgement reply; this lane posted nothing.

For the owner, not decided: (i) whether s(720) = 27 is registered at V0/C0 before the review returns, as T-579 and T-586 to T-590 were under decision A3; (ii) whether the family statement for k >= 27 is an entry of its own while every other case is V0/C0; (iii) where the chain statement and the no-turned-square statement are held, since neither is a bound on s(n); (iv) the credit: de Winter after asa.jp, with GPT-6.3 Astra doing the work and Claude Opus 5.6's repeat disclosed.
