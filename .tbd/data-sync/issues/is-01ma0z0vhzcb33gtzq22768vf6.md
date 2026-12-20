---
type: is
id: is-01ma0z0vhzcb33gtzq22768vf6
title: "Import Gold14526: s(28) > 57467/10000 = 5.74670, centre-only stability of Ellsworth's packing with radius 7/16 and an escape barrier, and a near-axis restriction, squares28-574670.zip (#1314)"
kind: task
status: closed
priority: 2
version: 3
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-17T02:59:07.454Z
updated_at: 2026-12-20T21:18:14.099Z
closed_at: 2026-12-20T21:18:14.099Z
close_reason: "Completed in Wave 2C (PR #1346, 51ab45e72a): registered as T-447 (V3/C3) and T-448 (V3/C2), deployed live, issue #1314 closed."
resolution: null
duplicate_of: null
---
Claims, as issue 1314 states them (Gold14526, opened 2026-12-17T01:54:34Z), for 28 independently rotating unit squares with disjoint interiors, boundary contact allowed. (A) The strict lower bound s(28) > 57467/10000 = 5.74670, by the issue 0.00062 above T-422: a measure that changes the supports of 2,938 of the 3,074 input rows of issue 1260's table and keeps all masses, 7,068 distinct rectangles of total mass 27.9999756056808 after completion under the eight symmetries, two checkers covering every pose of a unit square inside [-0.00085, 5.74585]^2. (B) Centre-only stability around David Ellsworth's 2025 packing of side L*: with centres matched bijectively to the reference and every coordinate error at most 7/16, and no initial angular restriction, at side L* + 2h for 0 <= h <= 10^-4 every centre coordinate error is at most 17h and every |tan| of a relative angle modulo a quarter turn at most 22h (16 and 21 for h <= 0.00005); at h = 0 the issue says this strengthens T-423, and it states an escape barrier, a side strictly greater than L* + 0.0002 on any continuous motion from the reference to a different configuration of side at most L*. (C) If at least 25 tiles are parallel to the board its side is at least 5 + 2/sqrt 5; hence at side at most 5.82445 at least four tiles have unsigned tilt from the nearest axis greater than arctan(73/5000).

Files, as the issue names them: squares28-574670.zip (https://github.com/user-attachments/files/36475592/squares28-574670.zip), stated SHA-256 02bf12510e78f57dc7f6cc74910b82fe274e68b2833615809c97be3d125986ad, and inside it lower/rectangles.txt, stated SHA-256 8ea26dbc5911348e3f59a800dc718eb7fb7c1d56ff4c7f7e9c5c4f707482ba8c. Not retrieved: one request for the link on 17 December 2026 was refused by the session's proxy with HTTP 403, and no other route was tried. Neither digest is measured. The issue states no licence. Nothing was unpacked, built, checked or run.

Stated replay: sha256sum -c SHA256SUMS, then lower/rebuild.py, lower/controls.py, lower/verify.py -j 5, lower/cross.py lower/rectangles.txt 850000 -j 4 and stability/verify.py --sanitize, with Python 3.9+ and g++ (C++17, signed 128-bit integers), offline. Stated cost: primary 381,773,435 nodes, 91 s wall and 341 s CPU; secondary 399,258,324 nodes, 162 s wall and 543 s CPU; a full primary replay with undefined-behaviour checks 128 s wall and 617 s CPU; the stability replay about 15 CPU seconds.

Stated lineage and credit: credit name Gold14526; the measure builds on Hiroaki Hosono's rectangle data, Joost de Winter's work and issue 1260; the stability proof on Ellsworth's packing, the contact calculation of issue 1260 and the angular propagation method of issue 1287; Evan Daniel's local result in issue 420 is named. Stated AI assistance: at the author's request, OpenAI ChatGPT/Codex developed the refinements and proof arguments, ran the computations, checked the results and prepared the submission. Stated limits: no improvement to the upper bound, global optimality open, no formalization, no independent confirmation; both lower-bound checkers share the input, the symmetry reduction, the common-region argument and the projected cut-loss formula, and retain the two integer C++ kernels of issue 1260.

The register at n = 28, read on main at b723d2d: open; verified upper bound 5.82444461667406 (Ellsworth 2025, reported 5.82444461667405, degree 6); verified and reported lower bound 35913/6250 = 5.74608 (T-422, V3/C3, S2, Gold14526, issue 1260); T-423 (V3/C3, S2) is the simultaneous-motion local isolation of Ellsworth's packing over five neighbourhoods.

Open, for the project owner, not decided here: credit (the account and the named predecessors); the evidence class of A given two checkers that share input, reduction and kernels; whether B is recorded, and as what beside T-423 (a new entry, a strengthening of it, or evidence on it); whether C, a restricted statement with no bound on s(28), is recorded at all and as what; licence and retention of the archive; how the attachment reaches a review, the proxy having refused it; how the AI statement is recorded. No case label exists for 28. The first-pass blind review from the issue text is think-p926's (lane r1314).

## Notes

First pass of the stage 4 review is on main (PR 1316, lane r1314, think-p926): docs/project/reviews/review-2026-12-17-gold14526-1314-n28-lower-and-stability.md. Made without the archive: A and B asserted, not assessed; C proved by the reviewer by hand, not formalized, not second-read. Nothing registered. Second pass waits on the archive under think-w74h. Recorded in entry 1314 by PR 1317 (think-67tx).
