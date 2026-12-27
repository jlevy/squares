---
type: is
id: is-01matmqz2p4ctxn5cdmhb0dnfg
title: Import Ender Bailey's upper bounds at 1,130 to 1,416 below the grid's side (ender-bailey/square-packing-results past 50b18cd, no issue)
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T02:19:45.622Z
updated_at: 2026-12-27T02:19:45.622Z
---
Import of the upper bounds that ender-bailey/square-packing-results adds past the pin of #1467's packet (50b18cdae2e1), read by lane-t-1227 on 27 December 2026 at the head e4e32a3b50491c4c97e8a3d0a6e12cda2799ec07 (01:52:40Z) with `git log` and `git diff --stat` only; no file past the pin was opened beyond the README's table, nothing retained or checked, no program run. No issue reports them.

Commits past the pin: ba9931f (00:05:40Z, "Add packings of 1,130 and 1,198 unit squares below the grid's side"), 00f02b0 (01:03:14Z, 1,268, 1,340 and 1,341), 9dcfaf9 (01:45:06Z, "Correct the earlier sides: credit Hosono's packings, drop 1,196 and 1,197"), 68d913f (01:51:55Z, 1,415 and 1,416), e4e32a3 (01:52:40Z, "Credit Evan Daniel's earlier Lean checkers for packings", adding LICENSE.Evan-Daniel). 17 files and 54,852 lines: a cert.json and an SVG per count, scripts/witness.py and the README; n072/, lean/ and the two earlier licences are unchanged.

The README at the head claims, as stated and not checked: s(1130) <= 33.996683579201, s(1198) <= 34.998677588677, s(1268) <= 35.991083145649, s(1340) <= 36.992850807274, s(1341) <= 36.993564481667, s(1415) <= 37.994977308729 and s(1416) <= 37.995008217157, each below the side k of the k x k grid, with further counts derived by deletion or borders, from Joost de Winter's pinwheel packing of 1,000 squares and crediting Hiroaki Hosono's packings after the correction of 01:45Z.

Stage 1 owes: the pin, the scope check against the record's horizon partitions (these counts lie above 1,024), the report order at each count against the record and the public lists, the credit as the README states it with its AI disclosure, and a price for the replay (exact rational certificates of 1,130 to 1,416 squares; minutes per count on the maintained routes, by the 72's measurement scaled by pairs, about 250 to 390 times the 72's 2,556 pairs). The packet's acquisition record makes the sweep watch the repository; intake-watch.yaml names this bead for the head. The bounds for 41 and 42 in the same repository are #1466's (think-qnhe, lane-r-1227).
