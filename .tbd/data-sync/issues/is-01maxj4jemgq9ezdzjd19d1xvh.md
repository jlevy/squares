---
type: is
id: is-01maxj4jemgq9ezdzjd19d1xvh
title: "test_a_transcriber_that_is_missing_fails_or_hangs: the 0.2 s timeout also bounds the 'false' case's spawn, which fails on a loaded runner"
kind: bug
status: closed
priority: 2
version: 3
delegate: coord-1225
labels:
  - intake
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-28T05:31:56.244Z
updated_at: 2026-12-28T06:54:58.546Z
started_at: 2026-12-28T05:37:08.799Z
closed_at: 2026-12-28T06:54:58.544Z
close_reason: "Fixed by PR 1484 (merged as ac303ae4ae, 06:55Z on 28 December 2026). Corrected diagnosis (reviews A1 and B1 of PR 1484): the 0.2 s bound did not cover the spawn of false. Popen returns only after exec, and the clock runs from then until the test reads the exit, so a stall of false, or of the test reading its exit, past 0.2 s refused the failing case as a hang. The missing case fails in the spawn, before any clock starts. The non-hang cases now get 10 s, under the 12 s per-test threshold, and the hang case keeps 0.2 s. Follow-ups: think-hp16 (four tests bound elapsed wall at 1 to 3 s) and think-pwit (the typecheck job has no timeout-minutes)."
resolution: null
duplicate_of: null
---
`packing/tests/test_intake_sweep.py::test_a_transcriber_that_is_missing_fails_or_hangs_is_a_typed_refusal`
sets `capture_kingbird_catalogue.TRANSCRIBE_TIMEOUT_SECONDS` to 0.2 for all three of
its cases, not only the hang case. In the `("false",)` case the 0.2 s then bounds a
process spawn and exit, and on a loaded runner `subprocess.run` raises `TimeoutExpired`
before `false` exits, so the tool reports "the transcriber took longer than 0.2s" and
the test's `match="exited 1"` fails.

Seen on PR 1483's suite-a (job 161516432640, 05:29Z on 28 December 2026): 1 failed,
4834 passed, with the shard at 600.1 s against a recorded 180.84 s (3.32x). The PR's
diff is three YAML records; the same shard passed on PR 1481's head at 04:32Z.

Fix: give the 0.2 s timeout to the hang case alone (a timeout parameter per case, or a
generous one such as 30 s for the missing and failing cases), so the failing case's
outcome no longer depends on spawn latency. The hang case keeps its 0.2 s bound against
a 5 s sleep. Review per tbd before merge.
