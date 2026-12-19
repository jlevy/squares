---
type: is
id: is-01m9ykyyszft7stffjkrrn7yfy
title: "Import Evan Daniel: explicit constants just above an integer, s(k^2+m) - k >= (1/2600) m^(1/3) k^(-2/3) and W(k+1/2) >= sqrt(k)/28000, in Lean (evand/square-packing c314477, ExplicitCoarse) (no issue)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T05:07:22.047Z
updated_at: 2026-12-16T05:20:11.432Z
---
Found by lane w1216a on the watch read of 2026-12-16 (sweep of 04:55Z, think-lg43). NOT imported, NOT reviewed, nothing checked, nothing run: this bead only gives the item an owner. No issue reports it: jlevy/squares#1245 names dcf08a68, three commits earlier, and its twelve exported theorems.

Source: evand/square-packing commit c314477a52cbc0a42d7afdb3a4dde0682a2ec8a7 ("lean-above-int: add explicit-constant zero-compactness module (ExplicitCoarse)", committed 2026-12-14T07:33:04Z), the head on 2026-12-16; 6 files. Author Evan Daniel. MIT licence. The source's TODO.md at this commit still calls the module "committed locally on main"; it is on the public main branch.

The claim as the source states it (lean-above-int/README.md, notes/above-integer-lower-bounds-2026-12-13.md Theorem 4, root README.md), marked there as Lean-verified with explicit constants and no compactness argument:
1. AboveInt.angularEnergy_le_explicit_sq: A(P) <= 235,300,000 E(P)^2 for every packing P in [0, a] x [0, b], a, b >= 0 (angular energy against uncovered area).
2. AboveInt.minimumSide_extra_explicit_coarse: s(k^2 + m) - k >= (1/2600) m^(1/3) k^(-2/3) for all k >= 1 and 1 <= m <= k.
3. AboveInt.minimumWaste_halfInteger_explicit_sqrt: W(k + 1/2) >= (1/28000) sqrt(k) for every k >= 1, which the source calls an explicit Roth-Vaughan lower bound.
The source reports lake build AboveInt (6,121 jobs, no warnings, no sorry) and standard axioms on all 15 exports; none of that was run here. The record has #1245's statements ([Daniel above-integer Lean 2026-12-14] in asymptotic-waste-bounds.yaml, V0/C1, replay bead think-qtj2 at dcf08a68) with existential constants, c m^(1/3) k^(-2/3) among them; the explicit constants and the explicit half-integer waste bound are new to it. Karakus's 8be3389 (import bead beside this one) states the stronger exponent k^(-2/5) with an existential constant.

File pins at c314477 (path, git blob, SHA-256):
- lean-above-int/AboveInt/ExplicitCoarse.lean (2,646 lines) e699825b01acf549e91b2add66f0c6334a404a8d fa0b351ec71b0177066a924e556437c7642d3d7bd60fbd6d96c8f024421595e7
- lean-above-int/AboveInt.lean e6cf36accb0470c89cca73857f7847fc5a660a43 275e328425a93868a13ea04ae701404f306208749405459cd00d9016a266a02d
- lean-above-int/README.md f60cb9302e7c1532e29396913934c16425bf11ef 1716f04a00b7c7d3f4e2a2c1bf5c95968a911072d20829a20bd9b889837c3e8a
- notes/above-integer-lower-bounds-2026-12-13.md 0dfd2872d67a7a88c0d0b9fde16e4c623b3b998c 6250e89ef77450acf0b33dd527d91a1ec36f39511b48833bf3eed6e9080fccdd

Owner questions: do explicit constants earn a row or an annotation in asymptotic-waste-bounds.yaml; does think-qtj2's replay move its pin from dcf08a68 to c314477 so one build covers both; and is the explicit W(k + 1/2) bound compared with T-395's W(k + 1/2) >= 25/4 anywhere on the site.

blocked_on: none
