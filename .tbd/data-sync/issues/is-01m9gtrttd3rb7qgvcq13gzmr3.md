---
type: is
id: is-01m9gtrttd3rb7qgvcq13gzmr3
title: "Intake triage 2026-12-10: record the two replies on #1185, fix stale not_registered wording on #1177 and #1185, watch read of main"
kind: task
status: in_progress
priority: 2
version: 3
delegate: t1210e
labels: []
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-10T20:36:59.341Z
updated_at: 2026-12-10T21:07:15.846Z
started_at: 2026-12-10T20:37:02.881Z
---

## Notes

Lane t1210e, 10 Dec 2026: PR 1188 (draft, label intake), head 30c319cdfd. Records the two replies on issue 1185, fixes stale not_registered wording on 1185 and 1177, watch read of main at 1da06d1427, no-public-change record. Local --records and --edit pass; check_requests --github 0 differences. Hosted CI: frontend failed in its Chromium install step (apt could not locate font packages on the runner; no test ran), so packing-required failed; every other non-skipped check succeeded. Not re-run. Left open for the coordinator.
