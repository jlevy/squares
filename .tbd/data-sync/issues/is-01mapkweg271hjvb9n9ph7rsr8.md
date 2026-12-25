---
type: is
id: is-01mapkweg271hjvb9n9ph7rsr8
title: "PR #1445 A2: overview math-face test passes 0 == 0 == 0 and compares elements with formulas"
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
created_at: 2026-12-25T12:47:46.178Z
updated_at: 2026-12-25T13:58:09.499Z
started_at: 2026-12-25T12:47:54.837Z
closed_at: 2026-12-25T13:58:09.499Z
close_reason: "fixed in c7e0d53bb6: data-independent control test_a_row_headline_of_math_alone_sets_its_math_serif and formula count; 4 mutations fail it. https://github.com/jlevy/squares/pull/1445#issuecomment-8068079993"
resolution: null
duplicate_of: null
---
Medium. packing/tests/test_site_math_faces.py:181-190. Add a data-independent positive control (inject a serif-marked math-alone row headline) and count formulas inside marked headlines. PR #1445, review A: https://github.com/jlevy/squares/pull/1445#pullrequestreview-6507567779
