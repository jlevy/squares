---
type: is
id: is-01mb0pyzbkf5n5ef5c43q01m7y
title: "Intake of #1498: s(775) = 28 and s(832) = 29 (de Winter, the #1496 checker), so s(k^2 - 9) = k for every k >= 28"
kind: task
status: in_progress
priority: 1
version: 2
delegate: lane-as-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T10:53:59.027Z
updated_at: 2026-12-29T10:54:06.429Z
started_at: 2026-12-29T10:54:06.429Z
---
Issue #1498 by JoostdeWinter, opened 2026-12-29T09:59:52Z: two exact values by cell-and-segment weight tables of side 1/24 (totals 774.966427 at side 28 and 831.925000 at side 29; 3,048,192 and 3,499,200 starting boxes, 0 unresolved), checked by a verify.c the author says is identical in its mathematical part to #1496's (from '#include <stdint.h>' to the line before '#ifndef NO_MAIN'). Files: JoostdeWinter/square-packing tree/main/s775_s832_proof. Builds on PR 1499 (T-586, T-587, #1496); stages 1-3 (triage, packet, registration as reported under owner decision A3) on a branch from PR 1499's head, opened as its own PR once PR 1499 merges. The audit of verify.c is shared with think-6uza.
