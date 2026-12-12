---
type: is
id: is-01m9hktpype0jc005eknp198b0
title: "Import Evan Daniel: exact degree-8 algebraic side S* of T-347 at n = 209 and an exactly four-fold symmetric configuration in a degree-8 field (#1194)"
kind: task
status: closed
priority: 2
version: 4
delegate: antigravity-coordinator
labels:
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
review: null
created_at: 2026-12-11T03:54:55.318Z
updated_at: 2026-12-12T01:28:37.871Z
started_at: 2026-12-11T10:02:57.836Z
closed_at: 2026-12-12T01:28:37.871Z
close_reason: "Settled: T-389 merged (#1203), live on squaremath.org, Stage 7 reply posted (#1194 closed), and watch hold cleared (#1212)."
resolution: null
duplicate_of: null
---
Issue 1194 (evand, 2026-12-11T03:17:25Z). Source evand/square-packing at 412e53061de276471314532b26aeb777939f2f20: search/packer/candidates/s209_1204_sym.minpoly.json (100,544 bytes, SHA-256 18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c), search/exact/verify_exact.py (10,735 bytes, a0f38ca87c13c7e1b1d6ca99d69adea47df6008a645e3b4dbb79e8e0af35bab4), search/exact/verify_sym.py (4,406 bytes, c4869f522ca803e0d9c660c21e624d7b9bdc9dc8aee323e7e98497d782007779). MIT. Same packing as T-347 (issue 1135); no new bound family. Triage pending; stage 4 review in its own lane.

## Notes

## Stage 4 blind review, lane r1194 (11 December 2026)

Draft PR 1196, branch claude/intake-2026-12-11-review-1194 (review only; no record touched).
Review: docs/project/reviews/review-2026-12-11-evand-1194-n209-exact.md.
Packet: packing/resources/web/evand-1194-review-2026-12-11/ (plan, controls, programs, receipts, three digest files).

Verdict: mathematically sound, no gap found. Decided clean-room in exact arithmetic, checker frozen before any source program was read:
- f and p irreducible (each irreducible mod 3); p is the minimal polynomial of S.in_K; S* is the 2nd of 4 real roots of p and the only one in S.interval; t* the 3rd of 4 real roots of f. The 41 decimals are the truncation.
- R - S* = 1.494132244130133609e-19 > 0 (R = T-347's side); R/S* - 1 = 1e-20 + 2.813e-32.
- Galois group S_8 for f and p (not claimed by the issue).
- Feasibility: 836 wall conditions (56 touching, 780 strict), 21,736 pairs (576 touching, 21,160 strict), nothing overlapping; 2,948 corner-on-side and 112 corner-on-wall incidences, equal as sets to the file's 3,060 equations. The source's counts 1,236 / 4,860 / 21,048 rebuilt exactly.
- Quarter turn exact in K: 52 orbits of four and the centre square (index 179); permutation equals the file's.
- Identity: equals the source's regularized view within 2.05e-19 and the project's within 5.12e-19, same 576 contacts and 56 wall contacts; against T-347's own certificate 153 squares agree (6e-31 after dilation by R/S*), 56 are displaced by 8.8e-4 to 0.0794, 13 of them (the solver report's free squares) turned by up to 0.227 degrees.
- 97 tilted / 112 axis-parallel, tilt -17.873275533647834197...; largest denominator 16.
- The 464 contact equalities have rank 419 of 419 without the quarter-turn rows; twelve squares can still translate alone by 1e-30 (not rigid).
- Controls: 68/68 self-tests, 26/26 controls as expected. Source's verify_exact.py and verify_sym.py replayed only: both print the issue's lines.

Findings: six notes (F1 configuration is the regularized view; F2 S* is 1.83e-34 below T-347 shrunk to first contact, margin 1.49413224413013178e-19 by devtools.contraction_margin; F3 "no rattler left" is about coordinates, not motion; F4 base form runs/exact-cur/s209_1210/cand.minpoly.json not in the commit; F5 the issue names no AI assistance and the commit names Claude Fable 5.2, this reviewer's model; F6 one rounded decimal).

Owner questions (not decided): record kind (exact-side as T-376 to T-378?) and which configuration it names; whether option D's test applies, given S* < L' by 1.83e-34; whether a same-model reviewer supports C3 or a second review by another family is wanted; whether S_8 and the full-rank statement enter the record; whether n-209's algebraic_degree / minimal_polynomial change; whether the lane's checker becomes a registered verifier.

Cost: about 2 CPU-minutes of review compute; licence MIT (source repository), nothing of the source retained.
