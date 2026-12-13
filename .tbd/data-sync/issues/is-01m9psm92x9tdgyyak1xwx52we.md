---
type: is
id: is-01m9psm92x9tdgyyak1xwx52we
title: "Import Joost de Winter: an algebraic configuration at 261 at least 1.8127e-11 below T-351, in the local-minima-22 archive of #1223 (#1223)"
kind: task
status: open
priority: 2
version: 4
delegate: lane-r1223
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
created_at: 2026-12-13T04:12:28.125Z
updated_at: 2026-12-13T10:40:52.350Z
---
Found by the triage of #1223 (lane t1213d, 2026-12-13): JoostdeWinter/square-packing 97eaa74, attachments/local-minima-22.zip (SHA-256 f27e99f8...3860), whose records/geometry-independent.txt reports the 261 configuration feasible; its side lies at least 1.8127e-11 below T-351 (Evan Daniel, #1135), and the README calls it a refinement in the lineage of issue 1135. The issue asks for no frontier change and does not mention it. Owner question: an upper bound, or a restatement under option D (devtools.contraction_margin against T-351)? The acknowledgement on #1223 asks the author. Epic think-gvta.

## Notes

2026-12-13, lane r1223 (blind Stage 4 review of #1223) reported. Review: docs/project/reviews/review-2026-12-13-de-winter-1223-local-minima.md; packet packing/resources/web/de-winter-1223-review-2026-12-13/. Nothing found against the argument; 13 notes; S2 confirmed. Local minimality decided independently at 147, 154, 175, 183, 199, 206, 211, 241, 262, 306; eleven counts rest on the second-order argument (think-3yut); the 206 box is read and replayed (think-k9ui); 304 replayed only (think-usu0). F8: at 261 and 303 the configurations are below the registered best (T-351 by 1.8127e-11; T-278 by 3.4816e-12, only 7.96e-14 at first contact), with valid rational packings (certs/r1223-n261.cert, r1223-n303.cert) and one-to-one measure_identity refinements; within_margin false. The issue claims neither; recording and credit are the owner's decision after the author answers. Owner questions: record 261/303 and credit; V/C rungs for decided vs replayed counts; state the split in the restricted-optimality entry; a separate import for the polynomial claims (ISSUE-polynomials.md); retain inputs under MIT or pin only; accept S2. Reply draft: scratchpad replies/1223-review.md.

2026-12-13 08:19Z (edited 08:32Z): author answered the #1223 review (issuecomment-7668847129): asks to record 261 and 303 as refinements; 261 credit Evan Daniel's arrangement (T-351) refined by Joost de Winter; 303 keep T-278 credits (Daniel, Ozden) with refinement by de Winter, numerical start Alex Chilton's Kaggle notebook fault-line-dp-basin-hopping-lb-22-2620. 127's dropped lift.py edges carry zero load. Only 206 has an explicit neighbourhood. ISSUE-polynomials.md may be filed later. Recording is the owner's decision.
