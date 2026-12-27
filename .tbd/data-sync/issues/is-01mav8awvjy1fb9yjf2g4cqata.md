---
type: is
id: is-01mav8awvjy1fb9yjf2g4cqata
title: "Q-022 states strictness for every non-square n, which s(32) = 6 = 2 s(8) refutes: restore Daniel's s(n) not in Z hypothesis"
kind: bug
status: in_progress
priority: 2
version: 2
delegate: lane-aa-1227
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T08:02:08.882Z
updated_at: 2026-12-27T08:02:09.680Z
---
Found in the triage of jlevy/squares#1470 (lane-z-1227, think-sb7j), confirmed by coord-1225. packing/frontier/open-questions.yaml Q-022's statement, table_bound, popover_prose and current_state say s(q^2 n) < q s(n) for every non-square n and every q >= 2. The record's own T-051 (s(32) = 6) and T-084 (s(8) = 3) refute that at n = 8, q = 2. Daniel's statement, retained as Conjectures.TilingsNeverOptimal (packing/resources/web/evand-fang-ryu-lean-2026-10-18/square-packing/lean/Sqpack/Conjectures.lean:170-174), has the hypothesis NonIntegral n (s(n) not in Z), and Q-022's original statement at c237a2c433 (19 December) had it. c548995874 (25 December, addressing review E of PR 1335's register work) correctly made the eventual part unconditional for non-square n with q >= ceil(1/(s(n) - sqrt n)) (G-008), but also widened the conjecture's own hypothesis to non-square n. Fix: restore s(n) not in Z for the small-q question; keep G-008's unconditional eventual strictness for non-square n. #1470's queued ask (keep the nonintegral-optimum hypothesis) is answered by the fix.
