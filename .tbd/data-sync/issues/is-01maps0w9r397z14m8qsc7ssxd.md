---
type: is
id: is-01maps0w9r397z14m8qsc7ssxd
title: "PR #1445 C2: A2's control enters the writer below result_row"
kind: bug
status: closed
priority: 2
version: 3
delegate: addr-1445-r2
labels: []
dependencies: []
parent_id: is-01maps0v3gn1d7jt3rtfxpht1y
hold: null
hold_until: null
created_at: 2026-12-25T14:17:34.264Z
updated_at: 2026-12-25T15:01:15.006Z
started_at: 2026-12-25T14:17:36.487Z
closed_at: 2026-12-25T15:01:15.005Z
close_reason: "fixed in 01ac808659: control written through result_row from T-018; 5 scratch mutations fail it. https://github.com/jlevy/squares/pull/1445#issuecomment-8069352068"
resolution: null
duplicate_of: null
---
Low (suggestion). packing/tests/test_site_math_faces.py:296-300; build the title through link_prose(tex_bounds(summary)) from a fixed one-bound register summary (e.g. T-018), as result_row does (overview_sections.py:777-786). PR #1445, review C: https://github.com/jlevy/squares/pull/1445#pullrequestreview-6508353194
