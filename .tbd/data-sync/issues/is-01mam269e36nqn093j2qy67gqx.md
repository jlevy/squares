---
type: is
id: is-01mam269e36nqn093j2qy67gqx
title: "Case pages 325 to 1024 take their lower bounds from devtools.assemble_n1024_lower_bounds, which knows deficits 0 to 5, T-083 and T-180 only: registered exact values of T-426 (k^2-6) and T-442/T-443 (k^2-7) at 27 counts show as open, and the lower bounds of T-441, T-454, T-458 and T-462 are not shown (#1435)"
kind: bug
status: open
priority: 2
version: 4
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-24T13:00:05.442Z
updated_at: 2026-12-30T06:45:09.049Z
---

## Notes

26 December (think-23sr): T-395 (Karakuş, V3/C3) also belongs in this list. s(k^2 + k - 5) > k + 1/2 for every k >= 6, sharper for k >= 16, beats the assembled bound at 56 counts from 325 to 1024, 44 of them not covered by T-441, T-454, T-458 or T-462. Its scope n_values stop at 304, so a scan by n_values alone misses it. PR #1336 names all five on frontier.html, and its test derives the list from results.yaml.

30 December (coord-agy-1230, #1435 comment 8203667129): Joost de Winter attached SquareMath-192.zip flagging 192 stale case pages (Upper.csv: 106 rows behind registered V3/C3 packings; Lower.csv: 100 rows behind registered V3/C3 lower bounds T-454; Exact.csv: 11 open s(k^2 - 8) = k cases for k = 22..32 behind registered V3/C2 exact values T-540..T-542), plus three automation suggestions for syncing case pages with results.yaml. All items tracked here.
