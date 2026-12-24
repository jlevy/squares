---
type: is
id: is-01makm735xd4frpe2m808q2x7z
title: "Blind review of issue 1416: s(476) = 22 by a finite covering certificate (de Winter)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1416
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-24T08:55:51.740Z
updated_at: 2026-12-24T10:01:25.310Z
started_at: 2026-12-24T08:55:53.026Z
closed_at: 2026-12-24T10:01:25.310Z
close_reason: Review merged in PR 1419
resolution: null
duplicate_of: null
---

## Notes

lane-r1416, 2026-12-24: blind stage 4 review of issue 1416 delivered as draft PR 1419
(https://github.com/jlevy/squares/pull/1419), branch claude/review-1416-r1416, head
29cf9e8c8c1c0bf58be30d6370ee447ca2a4569b, merged with main at 6a8f656e9f. Hosted checks on
the head: 69 runs, 16 success (packing-required and pages-required among them), 53 skipped,
none failing, none pending. Not merged, not marked ready, nothing posted on the issue.

Files: docs/project/reviews/review-2026-12-24-de-winter-1416-s476-exact.md; packet
packing/resources/web/de-winter-1416-review-2026-12-24/ (59 files); one row each in
docs/project/document-map.yaml and SYNOPSIS.md. No registry record, no result-requests row.

Result. The complete run of the unmodified checker reproduces here: one process, gcc 13.3.0
without -march=native and without OpenMP, 11 start columns, 538,222,840 bounds,
237,279,648 accepted boxes, 197,880 skips, open 0, smallest accepted bound 482 ticks,
"PROVED: s(22^2-8) = s(476) = 22", exit 0, 1,162.9 CPU-s; every line equals the author's two
logs apart from the seconds. Table SHA-256 55854bd3...78ed and checker SHA-256
b6b4fd2e...6efc as stated; the checker is byte for byte asa.jp's exact/verify_exact.c at
c3938276, the file the review of issue 1405 audited. Mass 36798468062413/77309411328 =
475.98950025 by three programs outside the checker; c = 8. Controls: corner block zeroed,
column 0, REJECTED: open boxes (4,371 open, 102 CPU-s); three malformed files refused on
reading; mass 476.29 gives c = 7. Nothing contradicts main (standing side 22 at 476 to 484;
T-441 21.957, T-458 21.9568).

Limits. The claim rests on the soundness of the C checker, audited in the review of issue
1405 and not proved; that audit's test does not see a dropped second-order remainder (M2).
The point checks of this review (254,016 upright limits exact, 9,312 exact squares, 400,000
sampled) are weak: all pass on the folder's earlier, invalid table, where this lane's exact
evaluator finds a square of measure 1 - 1.37e-9. Lean for side 22 not replayed (trusted
files equal the 1399 pin; 148 native_decide; about 4.5 CPU-h by the author's receipts; no
toolchain 4.37.1 kept). The faster check (run.py) is reported apart: PASS here, guide
rebuilt byte for byte, crossing lemma sound as read, two of three planted errors detected,
the dropped half-diagonal jump not detected.

Owner questions, none decided: (1) evidence class of an exact C checker with a hand proof
and no complete Lean replay; (2) whether the audit's undetected mutation is closed before
anything is registered on this checker (1416, 1405, the C route of 1399); (3) whether a
Lean replay is wanted for side 22; (4) credit among de Winter, asa.jp, Vachharajani,
GPT-6.3 Astra and Claude Opus 5.6; (5) relation to 1405 and 1399, and whether 476 is an
entry of its own; (6) whether the faster check is recorded; (7) T-441 and T-458 at 476;
(8) whether a reviewer of another system is wanted (reviewer, checker author and auditor
are one model family).

Cost: about 47 CPU-minutes of computation of a budget of 4 hours, plus one
packing-validate --edit (19 CPU-minutes, 71 steps passed).
