---
type: is
id: is-01m9pr6t0bw7wjcw994e7266bp
title: "Import Joost de Winter: s(217) > 14.86409, raising T-375 (#1220)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-t1213a
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T03:47:38.123Z
updated_at: 2026-12-13T04:23:45.570Z
started_at: 2026-12-13T03:49:07.079Z
---
Issue 1220 (2026-12-12T07:15Z). attachments/lower-217.zip. Superseded at 217 by #1224. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

## 2026-12-13 (triage, lane t1213a)

- Entered pending in result-requests.yaml (#1220, key n217-lower-1486409-over-100000), commit d2d172980f on branch worktree-agent-a9c77b7c5c6260a23. Nothing registered, executed or reviewed.
- Pin: JoostdeWinter/square-packing 97eaa74bf7f18730136682ca3f39b1ca7aecb27d; attachments/lower-217.zip blob c62e2347439429e77bb247dae6c5ff1bc0915e02, 790,073 bytes, SHA-256 b9f6abbac4b14b22a74a3cc436f76ddb94da604af28e76d0c233fefdefc5fbe6 (matches attachments/SHA256SUMS); added by 6cf4004 (07:10:52Z), 4m40s before the issue. 39 files, 38/38 internal lines match.
- Certificate measure.json.gz (296,985 B, 4c071328...deabe): complete final field, side 1486409/100000, 11,570 rows, total exactly 433999736288924527/2000000000000000 (n minus 263711075473/2*10^15); read in exact arithmetic: rows inside, positive, no points. boundary.json (12 additions, 1,394 intervals), base k100.json.gz (856446f7...c492, T-375's 161 source), repair/parameters.json (5ba4776a...). Integer kernel as T-362's.
- Claim map: one claim. Register at 217: T-375 (both lower lanes) 1486261/100000; gain 37/25000 = 0.00148 exact. Upper 15.
- Order at 217: T-375 < #1220 (07:15:32Z) < #1224 (15:53:39Z, 743259/50000, +109/100000). #1224's source/217.json.gz is this measure.json.gz byte for byte. No other open request at 217.
- Validation: source verify.py, three parts with the integer kernel (base 315, corners 322, boundary 653+741 intervals) plus identity with measure.json.gz; cost stated only as "tens of minutes or longer". Independent route available: measure.json.gz is in r1185's field format (n, L, total_mass, rectangles, points), so V-de-winter-1185-review-slit-bnb can decide it as a whole board (--sigma none); not run by the source. Scale: #1224's r1185 run at 217 (784 cells) stated 4,712.6 CPU-s. Review point: r1185_bnb.c's rounding argument covers coordinates <= 14; this board is 14.86409 (#1224 PROOF.md argues the 1e-14 allowance holds to 15).
- Draft significance S2. Supersession precedents as on think-4zxf. Commit trailer Claude Opus 5.5 vs GPT-6.3 Astra in the issue.
