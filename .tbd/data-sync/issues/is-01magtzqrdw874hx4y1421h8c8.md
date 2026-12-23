---
type: is
id: is-01magtzqrdw874hx4y1421h8c8
title: "Blind stage-4 review of issue 1375 (Vachharajani: s(38) = 6 + sqrt 2/2, s(317), s(477), s(k^2-5)=k for k>=9, Lean 4 v1.4.0)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1375
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T06:56:27.405Z
updated_at: 2026-12-23T09:33:58.252Z
started_at: 2026-12-23T06:56:58.991Z
closed_at: 2026-12-23T09:33:58.251Z
close_reason: Review merged in PR 1382
resolution: null
duplicate_of: null
---

## Notes

lane-r1375, 2026-12-23. Blind stage-4 review of issue 1375 delivered as draft PR 1382 (branch claude/review-1375-r1375, head 59009a89a9, merged with main at 0fcbce8013; hosted CI green on that head, 16 checks. The earlier head 400d466a4c was red on one check only: suite-c timed out at 900 s past 99% with no test failed; not re-run, the merge of the moved main gave the new head). Nothing registered; no registry file touched. Bead left open for the owner's decisions.

Review: docs/project/reviews/review-2026-12-23-vachharajani-1375-s38-and-families-lean.md
Packet: packing/resources/web/vachharajani-1375-review-2026-12-23/

Verdict per claim (no defect found in anything read or checked):
1. s(38) = 6 + sqrt(2)/2. Not kernel-only: 12,031 native_decide evaluations. Verified here: statement fidelity (Basic.lean one blob across this pin and the 1306 and 1331 pins), the packing exactly over Q(sqrt 2) (Goebel's, equal to the register's witness after one slide), the 45-mark cover by a clean-room exact program, the case counts (45,379,620 sets, 11,349,632 orbits), and the passage from evaluations to theorem (own conditional theorem type-checks on the three standard axioms against all 141 library modules, built here). NOT replayed: any evaluation. They are searches with no stored certificate; the cheapest needs the 37 core-hour stock first. Author's run joined across machines; ~2,950 core-hours.
2. s(317) = 18, s(477) = 22: read, not replayed. Already proved on main (T-439, T-442, T-443).
3. s(k^2-5) = k, k >= 9: the reduction from k^2-6 builds here on three standard axioms; its hypothesis (author's v1.1.1) not built; main holds k^2-6 at V3/C3 from T-424..T-427.
4. s(k^2-7) = k, k >= 22 in Lean: transfer unchanged since v1.3.0 by diff; deficit_of_cover_and_prices builds from the pin; R50Price (>5 GiB) and R27TileMirrors (>4 GiB) stopped on memory, so Atlas51.cover is by reading; small turns and 100 bands (546 CPU-hours) not attempted.

Findings: F1 major open (no evaluation replayed; searches, not certificates; run joined across machines). Minor: F2 stock and 21 exception lists made at build time, not pinned; F3 issue names lower bound 6.580002039 (T-449), main holds 6.580066127955 (T-441); F4 "sample 20 in minutes" needs the 37 core-hour stock first. Notes F5-F10 in the review.

Owner questions (undecided here): (1) evidence class of s(38) and whether n = 38 may be closed; (2) whether unreplayed native_decide evaluations are acceptable and what replay to ask for; (3) credit and priority for claims 2-4 against T-439, T-442, T-298, T-443; (4) credit for the method of claim 1; (5) what claims 2-4 become on the register (formalization pattern of T-428, T-444); (6) the author's request to close issues 1306 and 1331; (7) whether a reviewer of another system is wanted (reviewer and lead producer are the same model); (8) nine literal cells and four rectangle theorems of claim 4 not examined.

Cost: about 50 CPU-minutes of a 2-hour budget (37 Lean). packing-validate --edit and --records pass on the branch.
