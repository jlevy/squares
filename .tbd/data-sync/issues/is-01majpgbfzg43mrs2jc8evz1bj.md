---
type: is
id: is-01majpgbfzg43mrs2jc8evz1bj
title: suite-c runs at the edge of its 900 s limit and fails by timing on record-only PRs (six failures on 23 Dec)
kind: bug
status: in_progress
priority: 2
version: 2
delegate: lane-ci9wlv
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-24T00:16:37.885Z
updated_at: 2026-12-24T11:29:10.279Z
started_at: 2026-12-24T11:29:10.279Z
---
Hosted `suite-c` (fast behavioral tests, shard C) runs at the edge of its 900 s command limit and fails by timing on record-only branches. Measured job wall on intake PR heads, 23 Dec 2026 (UTC start): e92cc735 978 s pass; d0135a12 686 s pass; aed7b4b2 892 s pass; 8a2a88bb 975 s FAIL (one test over the 45 s ceiling: tests/test_render_poster_n1024.py::test_site_posters_three_card_wiring_and_default_invariance 51.35 s; shard 895.2 s); 3d950eb9 765 s pass; b3b1f4d4 982 s FAIL (shard timed out at 901.1 s); 2e83856a 598 s pass. Earlier the same day: PR 1389 head 911ace71 and PR 1394 head dd493521 timed out at 900 s, PR 1374 failed a 45 s per-test ceiling at 50.18 s. Shards a, b, d ran 465 to 828 s on the same heads. Every failure was on a branch changing only YAML records; each passed on the next real commit; none was re-run. OR-17 (a wall ceiling per gate) and OR-14 apply: shard C needs rebalancing or the ceiling needs headroom. No code changed by the intake session.
