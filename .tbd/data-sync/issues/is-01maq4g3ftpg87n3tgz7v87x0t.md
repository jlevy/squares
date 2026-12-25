---
type: is
id: is-01maq4g3ftpg87n3tgz7v87x0t
title: "PR #1451 A3: #1449 not_registered cites owner decisions 21 and 17 by number, which the acknowledgement would post"
kind: bug
status: closed
priority: 2
version: 3
delegate: addr-a-1451
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
hold: null
hold_until: null
created_at: 2026-12-25T17:38:07.482Z
updated_at: 2026-12-25T17:55:16.653Z
started_at: 2026-12-25T17:38:36.797Z
closed_at: 2026-12-25T17:55:16.653Z
close_reason: "fixed in 808ba2525d (PR 1451): #1449 not_registered states both owner questions in words, beads kept; the two note mentions read 'decision N of the owner's list on pull request 1451'; check_requests --draft 1449 re-rendered into think-9g32's notes; #1450's not_registered already states its questions in words (draft unchanged, think-o9hf untouched)."
resolution: null
duplicate_of: null
---
Review A of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Medium. packing/campaign/result-requests.yaml:59728-59733 (#1449 not_registered) and the notes at :59746 and :59809. Fix: state both questions in words keeping the beads, anchor the note mentions to the owner's list on pull request 1451, re-render check_requests --draft 1449 into think-9g32's notes; check #1450 (think-o9hf) for the same problem.
