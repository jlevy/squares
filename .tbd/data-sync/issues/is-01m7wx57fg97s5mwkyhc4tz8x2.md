---
type: is
id: is-01m7wx57fg97s5mwkyhc4tz8x2
title: "Import #1050: Mira Cult's s(18) = (7+sqrt 7)/2 optimality proof (Mira-Cult/math 78bec6a): retain, replay construction and all certificate groups, register at reviewed rungs"
kind: task
status: in_progress
priority: 1
version: 6
delegate: codex-intake-1119-01a1fb
labels: []
dependencies: []
parent_id: is-01m7khxdfnc5tynb8cjr4z7862
child_order_hints:
  - is-01m84wmf3k2en09cbykc8114dg
hold: null
hold_until: null
created_at: 2026-11-20T16:38:12.208Z
updated_at: 2026-12-13T04:14:25.822Z
started_at: 2026-11-21T13:17:46.371Z
---

## Notes

## 21 November intake handoff

Merged Stage 4 review #1054 independently verifies the six-tilt construction at (7+sqrt(7))/2, its covering lemma, and 187 symmetry cases. It reports a passed producer-code replay for all 428 lower-bound terminals and five refusals. Its independent refuter left all six sampled terminals undecided. Any later optimality registration should say reproduced with the producer's code. Leave the existing n18 verified lower bound, house, and Hämäläinen credit alone until the relevant import is admitted.

The construction-only route needs the pinned original replay/six-tilt18.json at 78bec6aacebf304d942a9225e16c2f18165778ff, SHA-256 bda21ee2ed4382bf4b33201f546449eee37d6ce66c3d87205c80a7b37f780ba0. Main keeps the exact independent receipt and input digest. The eight-tilt transcription is a different artifact. The pinned repository has no stated licence in the review and #1050 was opened by the maintainer. Before copying the file, establish a documented retention basis for this specific certificate or ask for the author's permission. Full optimality registration also needs custody and precise verifier mappings for the actual checker and certificates.

The prior handoff records an automatic permission refusal without the report identifying the exact operation. This continuation used immutable existing records and did not retry it or execute producer programs. The posted #1050 Stage 4 update is recorded on main. The issue remains open.

21 November resumed intake. Retrieved only the pinned 775-byte six-tilt JSON, under the project's recorded factual-data retention policy. Confirmed Git blob 0f4842e1fa016b989c55fa8e98b0b57b00e5915a and SHA-256 bda21ee2ed4382bf4b33201f546449eee37d6ce66c3d87205c80a7b37f780ba0. The existing independent retained checker accepted 18 squares, 72 wall decisions, 153 pairs and 32 control refusals, exactly matching the frozen Stage 4 construction receipt. The existing eight-tilt house stays at the same exact side. The complete proof remains separate, and the producer-code licence and independent lower-bound terminal replay remain open.

2026-12-13 watch read (intake pass think-gvta, lane t1213e): Mira-Cult/math f2954b0 (2026-12-12T14:35:14Z) adds LICENSE.md: MIT for Lean code, CC BY 4.0 for writing and figures, and no licence for other software. So the 18-square proof.md, README, verification.md and packing.svg are now CC BY 4.0, while replay/ (Python, C++, JSON) stays unlicensed. T-383's source-coverage line "carries no open-source licence" is partly stale; think-6ul3 (#1055) and the T-382 kernel are affected the same way. Read recorded at 3f9a6e1 in intake-watch.yaml.
