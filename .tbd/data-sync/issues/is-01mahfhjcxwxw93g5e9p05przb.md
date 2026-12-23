---
type: is
id: is-01mahfhjcxwxw93g5e9p05przb
title: Stage-4 verification of issue 1385 (exact sides at 30 counts below 325)
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1385
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T12:55:43.261Z
updated_at: 2026-12-23T15:08:46.536Z
started_at: 2026-12-23T12:56:21.113Z
closed_at: 2026-12-23T15:08:46.535Z
close_reason: Review merged in PR 1391
resolution: null
duplicate_of: null
---

## Notes

lane-r1385, 2026-12-23: blind stage 4 review of issue 1385 delivered as draft PR 1391 (branch claude/review-1385-r1385, head 0ff3917732 when opened).

Source pin: JoostdeWinter/square-packing f6ec49eba0703723670319d6638c524e2d33e554, attachments/exact-sides-30.zip, SHA-256 adeb0fed762b70f1116187611df4e6ce9267aa89791064979a03ade65c8cb643.
Freezes: plan and rebuild programs 729ab0b2bd (before the clone); adapters a20188c71f (before any source program was opened); findings in the packet's frozen/findings.txt.
Review: docs/project/reviews/review-2026-12-23-de-winter-1385-exact-sides-30-counts.md. Packet: packing/resources/web/de-winter-1385-review-2026-12-23/. No registry record written; result-requests.yaml not touched.

Result: no blocking finding. All 31 rows: same arrangement as the house witness; one zero of the source's system in its stated box (clean-room Krawczyk test); a contact system rebuilt from the source's configuration gives the same side to 1e-100; the listed side is above the exact side (at most 4.1e-15, at 306). Feasibility proved here at 29 rows; 211 and 308 rest on the source's checker. Formula agrees at 29 rows; 127 and 299 (determinant form) not evaluated. Local minimum: multiplier signs decided here at 21 rows and the stationarity system at 306; the rest read.

Findings: F-1 medium, count 259 (house T-337) has no exact description on main and is not among the 30. F-2 minor, 127 is not the house witness's literal contact pattern. F-3 minor, 306 is the stationary member of a family, house 1.6e-6 along it. F-4 minor, feasibility at 211 and 308 not this lane's proof. F-5 minor, parts of the local-minimum argument read only. F-6 to F-8 notes.

Owner questions: how the exact sides are recorded and at what rung; credit; whether the listed digits change at 306 and 110; a further pass at 211, 308 and the read steps; count 259.

Cost: about 56 CPU-minutes of 180; longest single program 45 CPU-seconds. Controls K1 to K5 pass. packing-validate --records and --edit passed locally. Bead left open for the coordinator.
