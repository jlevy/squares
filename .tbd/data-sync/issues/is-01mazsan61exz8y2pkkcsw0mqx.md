---
type: is
id: is-01mazsan61exz8y2pkkcsw0mqx
title: "Blind stage-4 review of #1489 (de Winter, s(41) = L* by 45 marks, 37,526 classes and a two-grid exceptional reduction; s41_proof at 8acb498)"
kind: task
status: open
priority: 2
version: 3
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T02:16:04.545Z
updated_at: 2026-12-29T21:54:22.671Z
---
Blind stage-4 mathematical review of jlevy/squares#1489 (Joost de Winter, candidate computer-assisted proof that s(41) = L* = 6.92669309446880223158..., the known packing optimal), JoostdeWinter/square-packing at 8acb498597456e5b0737f10d877e762ef8a56e73, folder s41_proof/; import bead think-pwx9, validation bead think-rojb. By campaign/result-import.md, stage 4: a sub-agent at tbd-strong-max, maximum reasoning, in a worktree of its own, reading the source as data and running only code it writes; written to be shared with the author; no T-NNN that is not on main.

Scope, from the triage on think-pwx9:
- the ownership lemma (nearest mark in each square's own L-infinity distance) and its premise, the cover of radius 0.494301 on side 6.9267 that cover.py checks in floating point (TINY = 1e-10, angle intervals halved), and the step from the board of 6.9267 to every side below L*;
- case completeness: 148,995 sets in 37,526 classes under the mark set's 4 symmetries, the 14,177 trees of trees.txt, cases.py and the 37 classes of exceptional.txt;
- the ordinary checker checker/check.cpp, engine.h and simd.h against ARGUMENT.md: lemmas 1 and 2, the two kinds of pair bound, the lowering of S by 0.0003, interpolation of A(e), polygon cutting (section 4), single-precision rounding with SLACK = 0.000133 and the 200-cut freeze (section 5), and whether it has a defect like the edge screen the GPT archive (gpt/S41-Exact-Hard/README.md and PROOF.md) found in its predecessor;
- the exceptional part (GPT's programs only, no second program anywhere): the two-grid pairing argument (AUDIT.md, census.py, 99 orientations, 1,268 orbits), joint.cc's geometry and its arithmetic, the ten binary trees, the 777 rational combinations (uuu/), the diamond and added reductions, the common enclosure at 6.9266935 (united/), the four final branches and the exact rigidity argument at the root (PROOF.md, endpoint.py, coregrid/PROOF.md, ANGLES.md), and the nine single cases (nine/);
- the upper half and the degree: gpt/algebra and UPPER.md (the repair of squares 2 and 35), and the identity with the record's minimal polynomial, which the triage checked;
- trust boundaries: compilers, -march=native and -ffp-contract=off, AVX2 and FMA, Python assertions, sympy; what the two halves share; the disclosed AI authorship (Claude Opus 5.6, Gemini Neon, GPT-6.3 Astra under Joost de Winter's direction) and that no person has reviewed it.
Also confirm or change the draft significance score of the register entry.

## Notes

2026-12-29 (coord-1225, from lane AX, lane-ax-1229): Add to scope: s41_proof/second_check/ at 79b8aca (packet de-winter-1489-s41-second-check-2026-12-29). Its check.py builds the ordinary checker with HALF = 6.9266931/2 (D is double) and KBINS = 320, and runs it on 21 of the 37 exceptional cases (trees.txt). The board is about 5.5e-9 above L* = 6.92669309446880. The checker pads each wall by 1e-6 before rounding it to float (engine.h line 373), which looks like it errs outward. A board above L* only helps, since a case impossible on it is impossible on every smaller side. The review should still confirm that every allowance errs outward, and should decide whether "separately written" holds: the checker is separate from gpt/ but is the same one that decides the 37,489 ordinary cases. The other 16 cases and the exact side rest on gpt/ alone.

2026-12-29 (coord-1225, PR 1504 review D, D2, nit): T-580's next rung (packing/frontier/results.yaml, PR 1504 at 9ebd44495b) names `gpt/` on the public result page, but T-580's claim never introduces it; the claim calls those programs "a second set of programs". Carry the fix with the next change to T-580: name them as the claim does, or introduce `gpt/` in the claim.
