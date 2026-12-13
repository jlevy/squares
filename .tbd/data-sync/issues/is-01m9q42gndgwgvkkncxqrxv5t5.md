---
type: is
id: is-01m9q42gndgwgvkkncxqrxv5t5
title: "Validate #1223 at 304: decide the polynomial relations, then configuration, packing and first order"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-w1-val1228
labels:
  - result-import
dependencies:
  - type: blocks
    target: is-01m9pr6vk1q6d61d41zy4vjanp
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T07:15:00.397Z
updated_at: 2026-12-13T15:07:59.143Z
started_at: 2026-12-13T14:08:33.630Z
closed_at: 2026-12-13T15:07:59.143Z
close_reason: "Settled in PR #1239 (b8b2816887): n=304 polynomial syzygies, Krawczyk root, packing, and first-order KKT local minimality all certified clean-room (39.83s CPU), 6/6 negative controls refused."
resolution: null
duplicate_of: null
---
From the r1223 review, F3. 304 was replayed only: its two redundant relations (rows 14 and 19) are polynomial and the lane's reader accepts only linear ones. Run: a reader that decides those relations exactly, then the lane's geometry and first-order programs. Cost: minutes (estimate: relations304 inside check.py takes 8 s for all 22; first-order runs <= 4 min per count). Budget status: gated on decision; depends on a code slice. Done when receipts for H1, H2 and first order exist at 304.
