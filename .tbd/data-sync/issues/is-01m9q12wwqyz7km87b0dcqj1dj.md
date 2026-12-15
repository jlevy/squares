---
type: is
id: is-01m9q12wwqyz7km87b0dcqj1dj
title: "Validate #1227: check the transposed corner table (W4)"
kind: task
status: closed
priority: 2
version: 3
labels: []
dependencies:
  - type: blocks
    target: is-01m9pr6xgtjdvmgwjmhx8qe4nr
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
review: null
created_at: 2026-12-13T06:22:47.191Z
updated_at: 2026-12-15T22:07:41.149Z
closed_at: 2026-12-15T22:07:41.149Z
close_reason: "Closed by independent clean-room W1-W4 verification (PR #1266) and T-397 promotion to V3/C3 (PR #1268)."
resolution: null
duplicate_of: null
---
Held by the stage 4 review of #1227 for lack of time; cheap. The corner closure's untransposed table and its 38 numeric inequalities were decided in rigorous rational bounds; the transposed case was not (finding F2: the corner table's Y9 bound 0.701 against a measured 0.433). Records #1227; import bead think-uu1r.
