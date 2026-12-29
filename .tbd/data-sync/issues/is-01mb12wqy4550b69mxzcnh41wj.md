---
type: is
id: is-01mb12wqy4550b69mxzcnh41wj
title: "Intake of #1501: s(n)^2 >= min{(k+1)^2, n + 5} for k = 21..31 and 22 raised lower bounds to n = 1000 (de Winter, after Karakus)"
kind: task
status: in_progress
priority: 1
version: 5
delegate: lane-au-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T14:22:28.804Z
updated_at: 2026-12-29T14:22:44.958Z
started_at: 2026-12-29T14:22:44.496Z
---
Issue #1501 by JoostdeWinter, opened 2026-12-29T13:38:03Z: for every k from 6 to 31, a square of side at most sqrt(k^2 + 6) holds at most k^2 unit squares; more strongly s(n)^2 >= min{(k + 1)^2, n + 5} for k^2 < n < (k + 1)^2. Karakus (Five units above the area bound, Corollary 2) proved k = 6..20 and k >= 610; the cases k = 21..31 are new. Of the 24 values Karakus's method leaves open there, 5 rest on earlier lower bounds (#1290, #1325, #1344, #1399, #1405, #1416, #1461, #1494, per PROOF.md) and 19 on new cell-and-segment tables, which also raise 22 lower bounds up to n = 1000. Files: JoostdeWinter/square-packing tree/main/five_units_dec29, added by c94cd76 (13:25:37Z). Stages 1-3 on a branch from PR 1502's head, opened with #1500's slice once PR 1502 merges.
