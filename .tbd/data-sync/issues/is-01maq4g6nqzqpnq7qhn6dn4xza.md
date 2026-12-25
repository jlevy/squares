---
type: is
id: is-01maq4g6nqzqpnq7qhn6dn4xza
title: "PR #1451 A5: FFMeat's News item reads License MIT while its rationale and details say licence clarification is pending"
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
created_at: 2026-12-25T17:38:10.743Z
updated_at: 2026-12-25T17:55:17.469Z
started_at: 2026-12-25T17:38:39.100Z
closed_at: 2026-12-25T17:55:17.469Z
close_reason: "fixed in 140275214e and 808ba2525d (PR 1451): FFMeat's item drops the pending-licence clauses from rationale and details and appends 'On 25 December 2026 FFMeat added the MIT licence at c3952fcc (issue 1357).'; T-465's claim reads 'answering F4'; RESULTS.md and CHANGELOG.md regenerated; #1357's notes record the change."
resolution: null
duplicate_of: null
---
Review A of PR 1451, https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639, severity Low. packing/site-changelog.yaml:115, :142-143, :144; packing/frontier/results.yaml:68150 (per F4). Fix: append a dated sentence to details (MIT licence added at c3952fcc on 25 December 2026, issue 1357), drop the pending licence clauses, and write answering F4 in T-465's claim; regenerate views.
