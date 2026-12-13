---
type: is
id: is-01m9q42fmrntfpmd2ey79wny2b
title: "Validate #1223: second-order local minimality at eleven counts (127,130,210,236,260,261,267,270,298,303,307)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
dependencies:
  - type: blocks
    target: is-01m9pr6vk1q6d61d41zy4vjanp
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
created_at: 2026-12-13T07:14:59.352Z
updated_at: 2026-12-13T07:15:01.072Z
---
From the r1223 review (docs/project/reviews/review-2026-12-13-de-winter-1223-local-minima.md, F2). Claim: local minimality under independent motion at 127, 130, 210, 236, 260, 261, 267, 270, 298, 303 and 307. Source: #1223's local-minima-22.zip at JoostdeWinter/square-packing 97eaa74b, SHA-256 f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860. Run: a W7 slice extending programs/r1223_foc.py of packing/resources/web/de-winter-1223-review-2026-12-13/ with an interval second-order test on the critical cone of the certified stress, contacts free to open; one run per count. Cost: under 0.5 CPU-hour once written (estimate from the lane's receipts; kernels of dimension at most 4). Budget status: gated on decision. Done when receipts decide or refuse each count and are named in unfinished_confirmations. Machine: standard library, 1-2 workers; not beside a type-floor run.
