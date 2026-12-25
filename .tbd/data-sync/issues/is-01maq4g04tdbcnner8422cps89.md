---
type: is
id: is-01maq4g04tdbcnner8422cps89
title: "PR #1451 A1: required CI fails because the T-530/T-531 News item displaces three pinned homepage tests"
kind: bug
status: closed
priority: 1
version: 3
delegate: addr-a-1451
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
hold: null
hold_until: null
created_at: 2026-12-25T17:38:04.058Z
updated_at: 2026-12-25T18:13:29.119Z
started_at: 2026-12-25T17:38:34.872Z
closed_at: 2026-12-25T18:13:29.114Z
close_reason: "fixed in 0d7be7f8dc (PR 1451): the three homepage tests expect the T-530/T-531 lead; both News test files pass locally at fc10510b9c (40 passed); suite-b (check run 160220974999) and suite-d (160220974798) succeeded at fc10510b9c in Packing validation run 51825171686."
resolution: null
duplicate_of: null
---
Review A (senior, round 1) of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Blocker. packing/site-changelog.yaml:9-51 adds vachharajani-t530-t531-s43-s248-lean at S5, which leads the homepage News box; packing/tests/test_news_highlights.py:341-345 and :429 and packing/tests/test_changelog_publication.py:248 pin the 23 December items. suite-b and suite-d failed at 7e13895349. Fix: update the three tests (0d7be7f8dc) and confirm suite-b and suite-d green at the pushed head.
