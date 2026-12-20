---
type: is
id: is-01m9z7vb9q4cebxdkt3sj9pmd6
title: "Import Gold14526: s(18) > 4.815 and s(19) > 4.883 by 21-mark exclusion, squares18-19-verification.zip (#1287)"
kind: task
status: closed
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T10:54:55.287Z
updated_at: 2026-12-20T21:18:13.081Z
closed_at: 2026-12-20T21:18:13.081Z
close_reason: "Completed in Wave 2C (PR #1346, 51ab45e72a): registered as T-445 and T-446 (V3/C3), deployed live, issue #1287 closed."
resolution: null
duplicate_of: null
---
Issue 1287 (account Gold14526, opened 2026-12-16T10:25:51Z, no comments at triage): "s(18) > 4.815 and s(19) > 4.883 by 21-mark exclusion: registration request". Entered in result-requests.yaml at triage by lane rec1216 (pull request 1288). Nothing was downloaded, unpacked, checked or run.

Claims, as the issue states them: two strict lower bounds for freely placed unit squares by one offline checker, s(18) > 963/200 = 4.815 (187 symmetry classes, 425 terminal branches; 185 masks close at 4.820, one at 4.818 and mask 1f7bdf at 4.815) and s(19) > 4883/1000 = 4.883 (35 classes, 68 branches; 34 masks close at 4.885 and mask 1ffbef at 4.883). The method: a D4-symmetric set of 21 marks, each tile assigned its nearest mark in the maximum norm of its own frame, all 1,330 omitted triples or 210 omitted pairs enumerated and reduced by symmetry, centres enclosed by polygons over closed angular intervals, with a scaling argument for the differing test sides. The issue's table gives the case pages' verified lower endpoints as 4 + sqrt 2/2 (T-396) at 18 and 4.827925 (T-403) at 19. It says: "These are weaker than the exact values previously reported for both cases", and that no priority for exact optimality is intended. Upper bounds unchanged.

File, as the issue names it: squares18-19-verification.zip (https://github.com/user-attachments/files/36429093/squares18-19-verification.zip), stated SHA-256 8360aef7cfd49c69493d613766d05ba8231d85812b2c0da52388101761829908 and 186,181 bytes, neither measured. No external input. The issue states no licence.

Stated lineage and credit: credit name Gold14526; adapts Mira Cult's mark assignment and moving-normal method (Mira-Cult/math, notes/geometry/unit-square-packing-18/proof.md); names Bystrov on 18 squares (aixiv.online/abs/2612.04117) and Fitzharding on 19 squares (github.com/ofitzharding/sq19) as the stronger exact reports; upper checks use Gustafsson's layout at Hämäläinen's side and Wainwright's 19-square layout. Stated AI assistance: OpenAI ChatGPT/Codex developed the marks, coverage arguments, solver and plans, ran the computations and prepared the package. Stated limits: no independent review, no formalization; two rational coverage checks feed one C++ implementation of the pairwise exclusions.

Open, for the project owner, not decided here: whether a lower bound weaker than values already reported at the same count is recorded at all (the report-order rule was written for upper bounds, and the issue itself calls both bounds weaker than the exact values reported; at 18 the record has T-383); if recorded, as what kind and with what significance; credit; the evidence class given one shared exclusion implementation; licence and retention of the archive. Not looked up: the register's entries at 18 and 19 and what the case pages show. Case label n-18 added to the issue; none exists for 19. The stage 4 blind review is think-7l26's.
