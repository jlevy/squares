---
type: is
id: is-01m9c60sg9jyg0wtqqey32w0er
title: "Phase 2: Assemble universal lower bounds and exact-family statuses for n = 325..1024 and close evand <=324 metadata parity"
kind: task
status: closed
priority: 1
version: 4
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane8-lowerbounds-agid01m9
labels: []
dependencies:
  - type: blocks
    target: is-01m9c65naqp7py56jn4skmemzz
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:17:22.291Z
updated_at: 2026-12-09T02:48:06.149Z
started_at: 2026-12-09T02:19:03.523Z
closed_at: 2026-12-09T02:48:06.149Z
close_reason: Built devtools.assemble_n1024_lower_bounds (10 tests passing) and published docs/project/research/research-2026-12-08-evand-exact-form-parity.md (commit b4a26398b5). Verified all 700 SquarePackingCase/v2 lower-bound payloads (0 disagreements across n=49..324, 0 upper-bound contradictions) and 100-digit SymPy/mpmath irreducibility + soundness audit of all 8 evand exact-form candidates (88, 106, 126, 152, 177, 266, 267, 301).
resolution: null
duplicate_of: null
---
Map verified and reported lower bounds and exact-value statuses across all 700 counts in n = 325..1024: k^2 (14, trivial V3/C3), k^2-1 (14, T-084 V3/C3), k^2-2 (14, T-086 V3/C3), k^2-3 (14, T-064 V3/C3), k^2-4 (14, T-081 V0/C1), k^2-5 (14, T-298 V0/C1), universal verified Karakus Cor. 6.2 (T-083 V3/C3) and reported Hosono (T-180 V0/C1) across all 616 remaining non-squares. Also close minor n <= 324 exact-form metadata gaps surfaced by evand (n = 106, 152, 177, plus algebraic-degree parity on n = 88, 126, 266, 267, 301).
