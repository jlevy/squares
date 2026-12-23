---
type: is
id: is-01magmchcx46a52ncpmgme52ew
title: Blind stage-4 review of issues 1363 and 1373 (lower bounds at n=29, 41, 42)
kind: task
status: closed
priority: 2
version: 5
delegate: lane-rlb
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:01:06.845Z
updated_at: 2026-12-23T08:17:03.942Z
started_at: 2026-12-23T05:01:09.437Z
closed_at: 2026-12-23T08:17:03.942Z
close_reason: Review merged in PR 1378
resolution: null
duplicate_of: null
---

## Notes

lane-rlb, 2026-12-23: blind stage 4 review of issues 1363 and 1373 delivered as draft PR 1378
(branch claude/review-1363-1373-rlb, head 57b0abf928 after a merge of main; hosted CI green on that head).

Freezes: plan 82d7e06315 (before either repository was fetched), checkers 264e6d95c4 (before
any source program was opened), findings df9f6efc93, review prose fbdf415c75.

Verdicts of the lane:
- A (1363, s(29) > 5849/1000): verified here. The source's verify.py --compare in full (1,255
  of 1,255, ledger byte-identical) and this lane's own engine in full (1,255 of 1,255).
- B29, B41, B42 (1373: 589/100, 137/20, 69/10): not confirmed, sampled only, no defect found.
  Cover exact and complete for all three. Exclusion: 321 of 20,535, 293 of 37,526 by both
  engines; 301 of 3,611 by the source's engine and 107 of those by this lane's (194 not
  reached under the 25-minute cap on a loaded host).

Findings: F1 no complete replay of 1373 (about 5 CPU-hours with the source's engine); F2
mark_prover.cpp of 1373 restates exclude.cpp of 1363 (MIT) under a "clean-room" header, no
attribution, and the 1373 repository has no licence; F3 to F7 minor.

Owner questions: order and credit of the two reports at n = 29; whether a complete replay of
1373 is authorised; licence and attribution of 1373; credit strings.

Cost: about 56 CPU-minutes of the 4 CPU-hour allowance. No registry record written.
Bead left open for the coordinator.
