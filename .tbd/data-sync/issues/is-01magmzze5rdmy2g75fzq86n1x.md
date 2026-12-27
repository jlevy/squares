---
type: is
id: is-01magmzze5rdmy2g75fzq86n1x
title: "Import Hakan Karakus: orientation and tilt results, W_1 ~ L, W_2 ~ L^(2/3), W_j ~ L^(3/5) for j >= 3 away from integers, two-orientation optima, grid compression and tilt counts, in Lean with six new papers (Hakkush-07/square-packing 6e51f3b) (no issue)"
kind: task
status: in_progress
priority: 2
version: 8
delegate: lane-r-1227
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:11:43.812Z
updated_at: 2026-12-27T02:20:40.083Z
started_at: 2026-12-27T01:59:06.217Z
---
Found by the watch read of 23 December 2026 (lane-t1223, think-1h4i), recorded in packing/campaign/intake-watch.yaml. Not imported, nothing retained, nothing checked, nothing run. Whether it is imported or stays a read is the owner's. Three commits past 27aca0c: 0f2f47e, 570d273, 6e51f3b.

## Notes

lane-t1385, 2026-12-23 (under think-yzpv): a second unreported commit exists. Hakkush-07/square-packing head f51bc3f420c87b158e55cb6780f9aebd0e0900e0 (14:39:38Z on 23 December, "non optimality of Göbel packings, and general upper bound construction"), one commit past the 6e51f3b read: 47 files, 6,602 added lines; adds results/goebel-packings.md, papers smaller-squares-for-goebel-packings and upright-squares-and-diamonds, Lean under SquarePacking/Finite/Goebel/ and Finite/Diamonds.lean, verification/external/goebel/ (verify.py, witnesses.json, packing.csv), figures goebel-1102, goebel-1309, goebel-1544. Read by git log and git show --stat only; no file opened, so the counts and sides it states are not known. SixDeletions and SevenDeletions untouched. No issue reports it. Watch read entered in PR 1389; no triage decision made.

2026-12-23 lane-t1385 (think-utri): a third unreported commit exists. Head a7010df7e75c (19:21:00Z on 23 December 2026, "more Göbel construction related results"), one commit past f51bc3f: 23 files, 10 added and 13 changed, 2,341 added lines; adds papers/changing-the-outer-layer-of-a-goebel-square (tex, pdf), SquarePacking/Finite/Goebel/Ring.lean and Ring/ (Construction, Local, Marks, Slice), verification/external/goebel/ring.py and data/centers668.csv (669 lines), docs/assets/goebel-ring.svg; changes results/goebel-packings.md and results/square-packing.md among others. Read by git log and git show --stat only; no file opened, so counts and sides are not known. SixDeletions and SevenDeletions untouched. No issue reports it. Watch read entered on branch claude/intake-records-1223e; no triage decision made.

23 December 2026, lane-t1385 (think-ddr6): a further unreported commit, cf7b2ad312eb8fae8da3c4e85b24ed43398de95e (20:08:33Z, "narrow rectangle"), 25 files (14 added, 11 changed), 2,142 added lines: a paper papers/unit-squares-in-strips-of-width-below-two (tex, pdf), SquarePacking/Finite/Narrow.lean and Narrow/ (Basic, Construction, Layout, Minimum, Parity, Variation, Walk), verification/external/narrow/, docs/assets/narrow-strips.svg; changes results/square-packing.md among others. Read by git log and git show --stat only; no file opened. SixDeletions and SevenDeletions untouched. No issue reports it. By git log it is the third commit past the 6e51f3b of this bead's title (after f51bc3f and a7010df). Watch read entered on branch claude/intake-1399-triage (PR 1401); no triage decision made.

24 December 2026, lane-t1385 (think-usv6): a fourth commit past 6e51f3b, the head e00f2f5c7b7fa3924c8d628f318e2586b1ad5581 (09:57:10Z, "some more new findings"), 124 files (81 added, 43 changed), 24,806 added lines. Unlike the three before it, it touches SixDeletions: Directions.lean and Nine.lean change, Shortened.lean and verification/external/six-deletions/shortened/ are new. Its claims.csv and the diff of results/square-packing.md state 868/125 = 6.944 <= s(43) and 19951/2500 = 7.9804 <= s(58), built on de Winter's line weights and selectors of issue 1330; main holds 6.94363044577 and 7.98035 there (T-441), so by the page's words these are two new lower bounds inside the 324 cases, unchecked here. The page also adds deficiency-coefficient bounds (liminf D(k)/k^(3/8) >= 8.21721907; upper coefficient 64/18^(3/8) citing Hosono's issue 1249), an explicit deletion bound s(k^2 - d) = k whenever 23^3 d^8 <= (2k)^3, twelve steps, a uniform k^2 + m estimate and tilted rows; eight papers, Lean modules under Deficiency/ and Finite/, and verification folders. Read by git log, git diff --stat, one page diff and claims.csv; no paper, proof or program opened. No issue reports it. Watch read entered on branch claude/intake-records-1224e (PR 1420); no triage decision made.

lane-r-1227, 2026-12-27 (claimed under coord-1225's brief, think-sy2r): #1450's comment of 26 December (issuecomment-8085842285, asa20261224/squares-k2-minus-9 at fe374ed) extends s(k^2 - 9) = k to every k >= 32 (s(1015) = 32 and s(1080) = 33 new), read in on #1450's entry at commit b97bc60542 on the local branch lane-r-1227. Karakus's head 5debee2a3b81 (16:47:40+03:00 on 26 December, "reorganization") still states the nine-deletion start at k = 4030 (docs/grid-deficiency.md, docs/verification.md), read by git grep only; no file opened beyond the matches. So the order question this bead holds against #1450 is unchanged, with the range of #1450 now starting at 32. No triage decision made.
