---
type: is
id: is-01matmqz2p4ctxn5cdmhb0dnfg
title: Import Ender Bailey's upper bounds at 1,130 to 1,416 below the grid's side (ender-bailey/square-packing-results past 50b18cd, no issue)
kind: task
status: open
priority: 2
version: 5
delegate: null
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:19:45.622Z
updated_at: 2026-12-27T18:53:53.751Z
started_at: 2026-12-27T18:53:27.158Z
---
Import of the upper bounds that ender-bailey/square-packing-results adds past the pin of #1467's packet (50b18cdae2e1), read by lane-t-1227 on 27 December 2026 at the head e4e32a3b50491c4c97e8a3d0a6e12cda2799ec07 (01:52:40Z) with `git log` and `git diff --stat` only; no file past the pin was opened beyond the README's table, nothing retained or checked, no program run. No issue reports them.

Commits past the pin: ba9931f (00:05:40Z, "Add packings of 1,130 and 1,198 unit squares below the grid's side"), 00f02b0 (01:03:14Z, 1,268, 1,340 and 1,341), 9dcfaf9 (01:45:06Z, "Correct the earlier sides: credit Hosono's packings, drop 1,196 and 1,197"), 68d913f (01:51:55Z, 1,415 and 1,416), e4e32a3 (01:52:40Z, "Credit Evan Daniel's earlier Lean checkers for packings", adding LICENSE.Evan-Daniel). 17 files and 54,852 lines: a cert.json and an SVG per count, scripts/witness.py and the README; n072/, lean/ and the two earlier licences are unchanged.

The README at the head claims, as stated and not checked: s(1130) <= 33.996683579201, s(1198) <= 34.998677588677, s(1268) <= 35.991083145649, s(1340) <= 36.992850807274, s(1341) <= 36.993564481667, s(1415) <= 37.994977308729 and s(1416) <= 37.995008217157, each below the side k of the k x k grid, with further counts derived by deletion or borders, from Joost de Winter's pinwheel packing of 1,000 squares and crediting Hiroaki Hosono's packings after the correction of 01:45Z.

Stage 1 owes: the pin, the scope check against the record's horizon partitions (these counts lie above 1,024), the report order at each count against the record and the public lists, the credit as the README states it with its AI disclosure, and a price for the replay (exact rational certificates of 1,130 to 1,416 squares; minutes per count on the maintained routes, by the 72's measurement scaled by pairs, about 250 to 390 times the 72's 2,556 pairs). The packet's acquisition record makes the sweep watch the repository; intake-watch.yaml names this bead for the head. The bounds for 41 and 42 in the same repository are #1466's (think-qnhe, lane-r-1227).

## Notes

lane-ag-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r, coord-1225): two more counts of the same series past the e4e32a3 read, owned here; no new bead. 27f4538 (authored and committed by Ender Bailey at 02:49:50Z on 27 December, "Add packings of 1,492 and 1,571 squares", with a Co-Authored-By trailer naming Claude Opus 5.6) adds n1492/ (2 files, 509,660 bytes, Git tree 0366f4467345) and n1571/ (2 files, 537,814 bytes, tree 84e06780eff1), a cert.json and an SVG each, unchanged at the head 7c9f40c, with 13 lines added and 7 removed in the root README. As the README states it, not checked: s(1492) <= 38.996363794764 and s(1571) <= 39.998481921499, below the grid's 39 and 40, from de Winter's pinwheel packing of 1,000 squares as the earlier seven are; two more derived counts, 1,569 (39.996364, by a border on 1,492) and 1,570 (39.998482, from 1,571), so 17 derived counts in all; all nine certificates pass the repository's checker and the Squares Project's independent one, by the README; for 1,492 and 1,571 the sources it compared give nothing below the grid. intake-watch.yaml's read of 7c9f40c names this bead for the two folders. The same pass's other finds at that head are lean-42/ (#1466's, think-qnhe) and lean-general/ (think-els5). Read from a clone made without a checkout; nothing retained, checked or run.
