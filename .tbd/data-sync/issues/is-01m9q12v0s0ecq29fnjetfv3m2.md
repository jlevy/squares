---
type: is
id: is-01m9q12v0s0ecq29fnjetfv3m2
title: "Validate #1227: regenerate the grid rows without localLP.py and check the 290 certificates against them (W2)"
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
created_at: 2026-12-13T06:22:45.273Z
updated_at: 2026-12-15T22:07:39.799Z
closed_at: 2026-12-15T22:07:39.799Z
close_reason: "Closed by independent clean-room W1-W4 verification (PR #1266) and T-397 promotion to V3/C3 (PR #1268)."
resolution: null
duplicate_of: null
---
Held by the stage 4 review of #1227: the 4 grid closures rest on 290 integer certificates checked against rows the source's localLP.py generates. Regenerate the rows from a specification independent of localLP.py and check the certificates (asks the author for a specification, A4). Records #1227; import bead think-uu1r.
