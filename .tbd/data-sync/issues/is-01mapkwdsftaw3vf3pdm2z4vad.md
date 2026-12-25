---
type: is
id: is-01mapkwdsftaw3vf3pdm2z4vad
title: "PR #1445 A1: default-homepage poster test renders index.html in its call time"
kind: bug
status: closed
priority: 2
version: 3
delegate: addr-1445-r1
labels: []
dependencies: []
parent_id: is-01mapkwd2j6wswgsq6e3fqndb5
hold: null
hold_until: null
created_at: 2026-12-25T12:47:45.455Z
updated_at: 2026-12-25T13:58:09.053Z
started_at: 2026-12-25T12:47:54.394Z
closed_at: 2026-12-25T13:58:09.048Z
close_reason: "fixed in 673255b11d: module-scoped default_home fixture; call <5 ms, setup 19.16 s local, 27.95 s setup on hosted shard C. https://github.com/jlevy/squares/pull/1445#issuecomment-8068079993"
resolution: null
duplicate_of: null
---
Medium. packing/tests/test_render_poster_n1024.py:1181-1186 calls site_renders.page('index.html') in the test body, against packing/tests/site_renders.py:14-18. 23.25 s hosted, 18.52 s local. Fix: module-scoped fixture. PR #1445, review A: https://github.com/jlevy/squares/pull/1445#pullrequestreview-6507567779
