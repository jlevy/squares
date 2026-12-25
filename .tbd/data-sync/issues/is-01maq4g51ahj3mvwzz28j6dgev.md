---
type: is
id: is-01maq4g51ahj3mvwzz28j6dgev
title: "PR #1451 A4: the T-530/T-531 News item has no license field or packet reference"
kind: bug
status: closed
priority: 3
version: 3
delegate: addr-a-1451
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
hold: null
hold_until: null
created_at: 2026-12-25T17:38:09.066Z
updated_at: 2026-12-25T17:55:17.042Z
started_at: 2026-12-25T17:38:37.865Z
closed_at: 2026-12-25T17:55:17.041Z
close_reason: "fixed in 140275214e (PR 1451): the T-530/T-531 News item has license: Apache-2.0 and a reference to packing/resources/web/vachharajani-s43-s248-s521-lean-2026-12-24/README.md; CHANGELOG.md regenerated; both News test files pass (40 passed), render_changelog --check --announcement-base origin/main exit 0."
resolution: null
duplicate_of: null
---
Review A of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Low. packing/site-changelog.yaml:9-51. Fix: add license: Apache-2.0 and a references entry for packing/resources/web/vachharajani-s43-s248-s521-lean-2026-12-24/README.md, following the T-466 item; re-render CHANGELOG.md; re-run both News test files.
