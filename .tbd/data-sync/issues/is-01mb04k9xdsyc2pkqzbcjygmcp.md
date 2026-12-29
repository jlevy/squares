---
type: is
id: is-01mb04k9xdsyc2pkqzbcjygmcp
title: Standing view skips a result's counts beyond the case corpus when its scope also includes corpus counts
kind: bug
status: open
priority: 2
version: 2
labels:
  - site
dependencies: []
created_at: 2026-12-29T05:33:02.253Z
updated_at: 2026-12-29T06:13:42.964Z
---
Review C of PR 1495 (finding C2). devtools.render_recent_results.standing reads only a result's corpus counts (n <= 324) once its scope includes any. A result whose scope straddles the horizon is therefore judged only inside the corpus. T-584 (Karakuş's general lower bound B(n), scope the 962 nonsquares 37..1023) reads 'superseded': at every corpus count, 37 to 324, the record holds an equal or stronger lower bound (equal at 60). Yet at 30 counts from 442 to 1013, beyond the corpus (35 before review D of PR 1495 found G-007's border step unread), B(n) is the record's best lower bound, as packing/resources/web/karakus-1494-1446-intake-2026-12-29/out/compare-1494.json shows. T-540 and T-543, whose scopes lie wholly beyond 324, read 'current best'. T-584 is the only superseded result with counts beyond 324. Decide how a straddling scope is read, for example 'current best' when it holds the best bound at any count it covers, corpus or beyond. Then re-derive every mark the change moves and update test_result_status's expected sets.
