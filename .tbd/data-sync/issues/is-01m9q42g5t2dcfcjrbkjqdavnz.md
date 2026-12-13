---
type: is
id: is-01m9q42g5t2dcfcjrbkjqdavnz
title: "Validate #1223: clean-room interval check of the 206 explicit neighbourhood (H7)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-w1-val1228
labels:
  - result-import
dependencies:
  - type: blocks
    target: is-01m9pr6vk1q6d61d41zy4vjanp
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T07:14:59.898Z
updated_at: 2026-12-13T14:08:33.257Z
started_at: 2026-12-13T14:08:33.255Z
---
From the r1223 review, F7. Claim: every packing with centres within 1e-9 and tilts within 1e-11 of the configuration at 206 has L >= L*. Run: a clean-room interval version of n206/UNRESTRICTED206.md sections 1-4 (the guard, the chain sections, the affine bounds, the 61x61 sign certificate). Cost: minutes (unrestricted206.py runs in 1 s user; estimate). Budget status: gated on decision; depends on a code slice. Done when an independent receipt certifies the box. Standard library, one worker.
