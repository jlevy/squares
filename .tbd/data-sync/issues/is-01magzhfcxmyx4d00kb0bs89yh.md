---
type: is
id: is-01magzhfcxmyx4d00kb0bs89yh
title: "Blind stage-4 review of issue 1379 (cyanseek: six strict lower bounds incl. s(832), wider contraction range for k^2-d)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1379
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T08:16:02.973Z
updated_at: 2026-12-23T09:31:26.094Z
started_at: 2026-12-23T08:16:23.601Z
closed_at: 2026-12-23T09:31:26.094Z
close_reason: Review merged in PR 1383
resolution: null
duplicate_of: null
---

## Notes

lane-r1379, 2026-12-23: blind stage 4 review of issue 1379 done; draft PR 1383 (branch claude/review-1379-r1379, head 8acc25b8a3 when opened). No registry record; result-requests.yaml untouched.

Order: plan+controls frozen and pushed (3515556f40) before any file of cyanseek/square-contraction-bounds was opened; checkers r1379_board.py and r1379_theorem.py with receipts frozen and pushed (41fd871db3) before proof.md, bounds.csv or the two programs were read; findings frozen (c60b8abb85) before the prose; finding F7 added afterwards as an addendum with its own digests.

Verdict: given T-443 (V3/C3) and the Section 7 inequality audited for T-458 (V3/C2), both claims follow by exact rational arithmetic, verified here. Inputs not re-audited. No blocking finding.
- Six bounds: verified here. All six rows of bounds.csv meet every hypothesis; exact margins x1e9 = 3069, 1708, 3233, 2171, 3749, 1670; each decimal is its rational witness. All six need the line reserve 31.06575 (fail with the note's 31); the reserve is confirmed from the board (J(29) = 1213506207533991391/39062500000000000).
- General statement (k >= 32, w = 4, beta = 0.0103): verified here as T1 = C - (k - 13.864)M > 0 and T2 = M^2 - D >= 0, both affine; T1(32) = 0.002183 (reserve 31), slope 0.3189; T2(32) = 1.9387, slope 0.2879; guard slack 6027/31250000 at e = 0.015.
- Rows a (13.92, r = 5, k >= 32) and b (13.99, r = 2, k >= 42): verified here; 14,760 and 37,067 pairs to k = 400.
- Controls: T-458's quadratic (three exact fractions of the 1352 receipt), table (147, 124, 70, 292, 177) and range reproduced; nine negative controls rejected.

Findings (notes): F7 row b exceeds T-180's a(N) only to d of about 0.31k (22,430 of 37,067 pairs to k = 400); row a everywhere. F1 reserve 31.06575 needed. F2 claims at the reach of the inequality; gains over T-458 3.7e-6 to 2.0e-5. F3 at 832 the issue's previous is an unreplayed row of 1290's table; against main (T-180) the gain is 0.0377. F6 the input is the inequality, which T-458's record does not state. F4, F5 minor.

Standing on main: 832 T-180 a(832) = 28.896296516031...; 833, 891, 892, 952, 953 T-458; upper bounds 29, 29, 30, 30, 31, 31 (integer grid).

For the owner, not decided: credit for the three-name line; evidence class; whether the general statement is recorded as a family and with what scope (F7); whether the five small gains are recorded; which baseline is stated at 832; whether the input inequality is stated on the record.

Cost: about 17 CPU-minutes. packing-validate --edit passed locally (71 of 71, type floor 379.5 s over its 240 s ceiling under load, reported not failed).

Final state, 2026-12-23: main was merged into the branch once more after two other reviews landed (rows of both sides kept; render_document_map --check passes). PR 1383 head 40e298f2b2fe1b28fb50250be0cc55838f9dfaa0; hosted CI green on that head (16 of 16 non-skipped checks, among them validate, typecheck, suite-a to suite-d, frontend, merges-into-base, packing-required, pages-required). Main then moved again with the triage of this issue (pull request 1381, disjoint files; merge-tree clean). Draft, not marked ready, not merged; no issue comment posted. Worktree removed.
