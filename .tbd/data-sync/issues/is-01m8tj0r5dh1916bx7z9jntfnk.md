---
type: is
id: is-01m8tj0r5dh1916bx7z9jntfnk
title: Stage 4 blind review of issue 1113's 6,257-square packing
kind: task
status: closed
priority: 2
version: 5
delegate: r1113
labels: []
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-02T05:00:44.076Z
updated_at: 2026-12-02T06:49:06.286Z
started_at: 2026-12-02T05:00:52.772Z
closed_at: 2026-12-02T06:49:06.286Z
close_reason: Review merged in PR 1119
resolution: null
duplicate_of: null
---
Lane r1113. Blind stage-4 review of issue 1113 (Alexander Urim, with OpenAI Codex): 6,257 unit squares in a square of exact rational side 80762438441087814445293794/1015177724318994542508641. Branch claude/intake-2026-12-02-review-1113. Deliverables: review doc docs/project/reviews/review-2026-12-02-urim-1113-n6257.md, packet packing/resources/web/urim-n6257-1113-review-2026-12-02/, document-map and SYNOPSIS rows. No registry records. Budget 40 CPU-h, at most 2 workers.

## Notes

Lane r1113, 2 December 2026. Draft PR 1119, branch claude/intake-2026-12-02-review-1113, head 95fc580ea8 (label intake); hosted CI green there (16 succeeded, 41 skipped, none failed). Left open for the coordinator.

Verdict on the bound: accepted. The file issue 1113's generator writes (SHA-256 f8ac0db1...ea50, as stated) is a packing of 6,257 unit squares in side 80762438441087814445293794/1015177724318994542508641: all 19,571,896 pairs decided exactly on two routes, none overlapping, 22,229 touching, 251 wall contacts, least wall clearance 0, least gap between squares that do not touch 3.622101e-9 (6227, 6256). Controls 31 of 31 as stated. The record's maintained filled-end checker decides the row, writes out the same squares in the same order, and both maintained routes pass it with six controls refused.

Verdict on the claim: not a new best. Issue 1019 (de Winter, 17 November, cc20a26, above1000/claimed.csv) claims 6,257 at 522629189907921681355726622/6569409268969785183156881, 9.117270e-10 LOWER; this lane expanded that row with its own program and its frozen checker accepts it. Against Karimi V2.0 the margin is 0.012189881186 as claimed, and no deletion, border or tiling of Karimi's, Couzo's or Polkovskyi's tables does better. Report order against issue 1019 is the intake's and the owner's (think-1tkk, think-llit); nothing recorded here.

Construction: a known family, the filled-end two-band L packing of the record's lemma; Karimi's own layout at 6,257 (K 80, bV 23, bH 9, 71 and 48 rows, 121 and 24 end squares) with new tilts and lifts.

Protocol deviation, disclosed in the review: NOT blind to the source's programs. The issue's body carries generate.py, verify.py and verify_clip.py inline and reading the issue printed them before the plan was frozen. Plan frozen 05:06:22Z (9e47c60), checker 05:17:12Z (ab8ba14), findings 05:35:25Z (e8607d2); the certificate was written out after the checker's freeze. Whether a second, blind review is wanted is the coordinator's.

Findings: F1 major (comparison misses issue 1019), F3 minor (no certificate file or revision), F4 minor (verify_clip.py exits 0 on rejection), F2, F5, F6 notes. Four questions for the author in the review.

Validation at 95fc580: packing-validate --edit 71 steps passed, --records 55 steps passed. CPU under 5 minutes of the 40 CPU-hour cap.
