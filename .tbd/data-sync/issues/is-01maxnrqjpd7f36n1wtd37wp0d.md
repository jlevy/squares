---
type: is
id: is-01maxnrqjpd7f36n1wtd37wp0d
title: Four tests bound elapsed wall at 1 to 3 s, which a stalled CI runner can cross
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-28T06:35:22.580Z
updated_at: 2026-12-28T06:35:22.580Z
---
Found by review A of PR 1484 (think-0coc's fix). No other test in packing/tests puts a
sub-second subprocess timeout on a case meant to complete. Four tests do put tight upper
bounds on elapsed wall, which can fail on the same runner stalls that failed PR 1483's
suite-a (shards at 2.7x to 4.3x their recorded wall):

- packing/tests/test_negative_controls.py:2930 (< 1.0 s)
- packing/tests/test_check_published_site.py:2309 (< 1.0 s)
- packing/tests/test_validation_timing.py:47 (< 3 s)
- packing/tests/test_validation_cli.py:498 (1 to 3 s)

Read each: where the bound is what the test proves, keep it and widen it so that a
stalled runner cannot cross it while it still separates the behaviours. Where the
bound only guards against a hang, move it to a timeout. Review per tbd before merge.
