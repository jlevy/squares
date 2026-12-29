---
type: is
id: is-01mb1320efpc9b8y9kjf3jx6st
title: "Validate #1501's five-units tables, their checker and PROOF.md's case split (k = 21..31)"
kind: task
status: open
priority: 2
version: 3
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T14:25:21.359Z
updated_at: 2026-12-29T14:25:30.614Z
---
Validation owed by #1501's registration (think-r58e): JoostdeWinter/square-packing five_units_dec29/ at 07982ab. A read of the source's table checker (check.py and its C++ program, run by the source with --mode all-new) against the checkers this project has audited, then a replay of the 19 new cell-and-segment tables with controls (about 25 minutes of one core by the issue), and a check of PROOF.md's case split: for k = 21..31, each n with k^2 < n < (k + 1)^2 that Karakus's Corollary 2 leaves open is settled either by an earlier registered lower bound (from #1290, #1325, #1344, #1399, #1405, #1416, #1461 or #1494, at the rungs those entries hold) or by one of the new tables. Done when the entries that #1501 adds reach the rung the owner sets, or the owner closes it.
