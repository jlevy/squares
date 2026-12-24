---
type: is
id: is-01makv44c7fq37geq7rzjvanjd
title: "Blind review of issue 1421: strict lower bounds at seven counts by strip contraction from the 1399 table (de Winter)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-r1421
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-24T10:56:34.695Z
updated_at: 2026-12-24T12:21:35.593Z
started_at: 2026-12-24T10:56:38.673Z
---

## Notes

lane-r1421, 2026-12-24 UTC. Review written; draft PR 1431 (branch claude/review-1421-r1421, head 5be3f41d5d at the time of this note). Bead left open for the coordinator.

Verdict: no defect found; every bound conditional on issue 1399's covering inequality for k >= 26 (reviewed, replayed, unregistered; not re-audited). No registry record, no rung, no owner question decided, result-requests.yaml untouched.

Verified, and how: custody (exact; pin 2236f8f6, both stated digests, table = asa.jp's blob at c393827, 36/36 SHA256SUMS lines); the table as read (exact: deficit, centre, R0, nu <= mu); the hand proof pages 2-9 (by reading, ten unstated steps supplied); the two guards (exact, own intervals); the seven bounds and both general bounds from criterion (2) (exact recomputation, frozen before the source's programs were opened; 26,294 pairs to k = 400). Wall lemma: sampling, 13,199 tiles + 14,000 containment poses, no counterexample; planted control fails 741/946. Not verified as a theorem: the cost table (proved by the source's turn.py only; read, run, sampled at 992,947 poses).

Recomputed k - eM (stated side; margin): 775 27.936340541 (27.936310; 0.00023543); 832 28.948538534 (28.948510; 0.00024905); 891 29.955012778 (29.954990; 0.00030901); 951 30.918426340 (30.918410; 0.00031850); 952 30.959459163 (30.959440; 0.00028022); 1014 31.925383987 (31.925360; 0.00037723); 1015 31.962874405 (31.962850; 0.00029139).

Findings: M1 unregistered input; M2 cost table proved by one program against margins of 2.4e-4 to 3.8e-4; M3 model-family overlap (reviewer Claude Fable 5.2; source's checker and the 1399 producer Claude Opus 5.6). Low: the issue's comparison column is main's at 3 of 7 counts; stated sides rounded down with room; first general bound redundant; tests.py misses a lowered price that check.py refuses; second-check log digits; by-product s(951) > 30.913002 from main's own inequality.

Owner questions (listed in the review): conditional status on 1399; evidence class; credit; order against issue 1402 at 1014/1015; second review from another family; what is recorded (first general bound, by-product at 951).

Cost: about 8 CPU-minutes of review computation, plus local validation (--records, --edit pass).
