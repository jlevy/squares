---
type: is
id: is-01m9zx7r5m3ygw7qjp6t73y9ba
title: Blind stage-4 review of issue 1302 (s(373) <= 19.800019930720)
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1302
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T17:08:41.779Z
updated_at: 2026-12-16T18:34:08.888Z
started_at: 2026-12-16T17:08:43.124Z
closed_at: 2026-12-16T18:34:08.887Z
close_reason: PR 1303 merged
resolution: null
duplicate_of: null
---

## Notes

lane-r1302, 2026-12-16: review written, draft PR 1303 (branch claude/intake-2026-12-16-review-1302, head 37e75f05ef). Source JoostdeWinter/square-packing at da4722b87cb17e8c2f1f2cb7bebf682a71f50589, folder n373_dec16.
Verdict pass: exact side 19.8000199307192932203088357638173487472855... (denominator 2e124), issue bound 19.800019930720 is its exact 12-place ceiling; standing side 19.8036954362559171; exact margin 0.003675505536623879691...; contraction_margin within_margin false (gain over margin 3.89e6). Routes 1 and 2 agree exactly; K1-K4 refused by both; witness loads as submitted (claim block present); .pin and coordinates file equal the witness.
Frozen: plan e3a417632a, checkers bd6dd6172c, findings 4d8ac17142.
Owner questions listed, none decided: credit (pablodiegoo CC0 dataset for starting blocks), licence, kind (folder calls it a Refinement of an unpublished earlier certificate at 19.80002054006475), Nevska side-only figure and priority, registration path, claim value verified, the earlier certificate.
Local validation: --edit 70 of 71 steps passed; type floor (basedpyright) timed out at 900 s, and exited 247 when rerun alone; hosted CI is the gate.
