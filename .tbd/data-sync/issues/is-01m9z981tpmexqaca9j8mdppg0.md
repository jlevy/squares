---
type: is
id: is-01m9z981tpmexqaca9j8mdppg0
title: "Blind stage-4 review of issue 1290 (de Winter: s(k^2 - 6) = k for 10 <= k <= 31 and 796 raised lower bounds, folder lower_bounds_dec16)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1290
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T11:19:20.150Z
updated_at: 2026-12-16T17:05:48.785Z
started_at: 2026-12-16T11:19:21.902Z
closed_at: 2026-12-16T17:05:48.783Z
close_reason: PR 1296 merged
resolution: null
duplicate_of: null
---

## Notes

2026-12-16, lane-r1290 (blind stage 4 review of issue 1290). Left open for the coordinator.

Deliverables: draft PR 1296, branch claude/intake-2026-12-16-review-1290, head ba045400ccf2c57f71b967b1ca2beb72cc17cc82. Review at docs/project/reviews/review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md; packet at packing/resources/web/de-winter-1290-review-2026-12-16/ (programs, receipts, frozen digests; none of the source's files); one row each in document-map.yaml and SYNOPSIS.md. No registry, result-requests.yaml or intake-watch.yaml row touched; nothing registered.

Source read at commit 9547af042c557afe7f5e7bd24967bef62097a892 of JoostdeWinter/square-packing (the issue pins nothing).

Verdict by claim class:
- n = 94: proved in the text and computationally verified here. Reduction re-derived by hand; clean-room checker accepts the certificate (10,125 roots, 1,721,293 leaves, margin 6,983,424) and agrees with the author's check.py on controls to the unit. No formal proof.
- The other 20 exact values (115 and k = 12..31): reduction proved in the text, mass arithmetic verified here, tilted-pose geometry verified by the author's program only (read in full, replayed offline, PASS).
- s(75) >= 8.987: budget verified here (margin 1,505,084), coverage by the author's program only; correctly non-strict.
- 795 strict lower bounds: s(106) > 10.58833855 and s(326) > 18.19873847 decided here by the first-party clean room; n = 19 premises exact, decision undecided at the 30-minute cap; the rest asserted with the author's logs. The folder's full replay was not run (124 program files, 118 unread).
- Tables: verified over all 817 rows against main at 2c49c014e2.

Contradiction check: 817 claimed lower bounds against 2,003 upper bounds on main: none above; equality only at the 21 exact rows; tightest gaps 0.013 at 75 and 0.0170 at 954.

Findings, none blocking: F1 major (class B almost entirely unverified here); F2 major (20 exact values on one author program for geometry); F3 note (selector lemma new and load-bearing); F4 note (zero slack); F5 minor (no pin, NUMBER placeholder); F6 minor (three statements of the AI system); F7 minor (stale README sentence); F8 note (56 baseline rows above main's display); F9 note (overlap with open reports at 19 and 38); F10 note (margin positive at k = 32, 33); F11 note (sample misses chord, core, grid, strict: 103 rows).

Held for the owner (with think-0dwa): how 817 bounds are recorded; evidence class per tier; whether more is required first; credit and AI-system disclosure; licence and retention; whether s94_proof is its own report; the non-strict bound at 75; counts above 324; the 56 counts of F8; the 21 case pages; significance, kind and order against the overlapping reports.

Validation: packing-validate --edit "71 of 113 STEPS PASSED (a named tier; this is not the full gate)", exit 0; --records "55 of 113 STEPS PASSED (a named tier; this is not the full gate)", exit 0.

Cost: about 1 h 45 min wall, under 4 CPU-hours of 40; one computation stopped at the 30-minute cap.

Hosted CI on head ba045400cc: 14 checks succeeded (validate, typecheck, suite-a to suite-d, frontend, sweeps, geometry, measure-verifier, macos-portability, scope, merges-into-base, packing-required). overview failed on one browser measurement, "atlas.html 390px dark: cls 0.392 exceeds 0.1", and pages-required failed with it; the same job passed on main at 2c49c014e2 and failed with the same value on the draft for the review of issue 1286. Not re-run by the lane. The PR stays a draft; merge, ready-for-review and any issue comment are the coordinator's.
