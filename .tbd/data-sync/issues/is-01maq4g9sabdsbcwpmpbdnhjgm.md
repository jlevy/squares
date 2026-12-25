---
type: is
id: is-01maq4g9sabdsbcwpmpbdnhjgm
title: "PR #1451 A7: the in-place edit of #1314's follow-up carries no visible note"
kind: bug
status: closed
priority: 3
version: 3
delegate: addr-a-1451
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
hold: null
hold_until: null
created_at: 2026-12-25T17:38:13.930Z
updated_at: 2026-12-25T17:55:18.286Z
started_at: 2026-12-25T17:38:40.901Z
closed_at: 2026-12-25T17:55:18.286Z
close_reason: "fixed (PR 1451): issuecomment-8071352068 edited at 2026-12-25T17:40:51Z to add the visible line '(Edited 25 December 2026, 17:04Z: names the bead that owns T-448's validation, think-785i. Nothing else changed.)' above its footer, nothing else changed; #1314's notes say so in 808ba2525d. check_requests --github shows only draft PR 1437's four differences."
resolution: null
duplicate_of: null
---
Review A of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Low. packing/campaign/result-requests.yaml:51592-51603; precedents at :3367, :8159, :9356, :10466. Fix: add a visible edit line to issuecomment-8071352068 before its footer and say so in #1314's note.
