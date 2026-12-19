---
type: is
id: is-01m9z4vk5vzbarm0kpwnmmaq62
title: "Import Mira: a third optimal packing of 18 unit squares at side (7 + sqrt 7)/2 with seven tilted squares, and the paper mirror (HexagonMath 2612.02774), Mira-Cult/math 8e38b0f, notes/geometry/unit-square-packing-18 (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T10:02:37.627Z
updated_at: 2026-12-16T10:02:37.627Z
---
Found by the records pass of 16 December 2026 (lane rec1216, think-xyjd) on the watch read of Mira-Cult/math. NOT imported, NOT reviewed, nothing checked, nothing run; the repository was cloned without a checkout and read with git log and git show.

Source: Mira-Cult/math at 8e38b0fd94c6dbbc7c54a19953e12690f7e69f9a, two commits past the 0235cd96 read: 330796c59f5bcf4be1e7d78855b57dd1257b87ea ("Mirror the current Latin-square, rainbow Schur and eighteen-square papers with their supporting files", 2026-12-16T09:44:52Z, author "Mira") and its merge as that repository's pull request 69 (09:46:46Z). 55 files; those of other mathematics (exact Latin-square sampling, rainbow Schur triples) are not this record's.

What bears on the record, under notes/geometry/unit-square-packing-18/ (the source of T-383 and issue 1050, pinned at 78bec6a):
- paper/ (18 files: paper.tex, paper.pdf of 252,627 bytes, and sections): "The optimal packing of eighteen unit squares", which the folder README links as HexagonMath 2612.02774. Its abstract states s(18) = (7 + sqrt 7)/2 as before and adds: "We give two further placements in Q(sqrt 7) with six and seven tilted tiles, respectively."
- replay/seven-tilt18.json (797 bytes, SHA-256 268a57c0b67dc0d7a0d6c74b96a598eaf104b4d4ff49eb506bec136862bd7467 by replay/EXTRA.sha256, not measured here), replay/seven_tilt18.py (its docstring: "An exact third optimal layout") and replay/check_paths.py: a packing of 18 unit squares at side (7 + sqrt 7)/2 with seven tilted and eleven axis-parallel squares, coordinates in Q(sqrt 7). This is the new item. The six-tilt layout is in the record already (result key n18-six-tilt-construction of issue 1050, packet mira-cult-n18-construction-2026-11-20, which pins replay/six-tilt18.json, unchanged here).
- README.md and verification.md: the author line changes from "Mira Cult" to "Mira", a link line to the paper, and one line on the supplementary checks. proof.md and the replay files the review packet pins do not change in these two commits.
- The paper's history table and its section on de Winter's s(20) = 5 cite the Squares Project's register; they state no new bound.

For this bead's owner, with the project owner deciding each question: whether the seven-tilt layout is recorded (as the six-tilt one was, a second realization at the known optimal side, no bound changing) and its file retained under the repository's licence; whether T-383's source gains the paper (HexagonMath 2612.02774) as a citation; how the author's name is written now that the source says "Mira". No issue on jlevy/squares reports it. think-b8tg (the proof.md correction of 14 December) and think-8x11 (T-383's retention, another session's) are separate and were not touched.
