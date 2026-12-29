---
type: is
id: is-01mb12wq8bs4ngh3qnft4s647v
title: "Intake of #1500: s(1590) = 40 (de Winter, the #1496 checker), so s(k^2 - 10) = k for every k >= 40"
kind: task
status: in_progress
priority: 1
version: 5
delegate: lane-at-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T14:22:28.106Z
updated_at: 2026-12-29T14:22:44.084Z
started_at: 2026-12-29T14:22:43.688Z
---
Issue #1500 by JoostdeWinter, opened 2026-12-29T13:36:52Z: s(1590) = 40, by a cell-and-segment weight table of side 1/24 on the 40 x 40 board (total weight 1589.988 < 1590), checked by a verify.c the author says is identical in its mathematical part to #1496's. With T-587 (s(1671) = 41) and T-555 (asa.jp, k >= 42) it would give s(k^2 - 10) = k for every k >= 40. Files: JoostdeWinter/square-packing tree/main/s1590_proof, added by c94cd76 (13:25:37Z) with a link fix in 07982ab (13:26:50Z). Stages 1-3 (triage, packet, registration as reported under owner decision A3) on a branch from PR 1502's head, opened as its own PR once PR 1502 merges. The audit of verify.c is shared with think-6uza.
