---
type: is
id: is-01m8v8q9bp0mpnsgtpzvtw2kst
title: Frontend site table layout step runs 530-901 s hosted against its 900 s limit
kind: bug
status: in_progress
priority: 1
version: 2
delegate: ci-layout
labels:
  - ci
  - website
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-02T11:37:31.253Z
updated_at: 2026-12-02T11:37:36.585Z
started_at: 2026-12-02T11:37:36.585Z
---
The hosted `frontend` job's step "site table layout in Chromium" ran 530-901 s on 2 December 2026 against a 900 s step limit and a 104.74 s tier record (PR 1124 job 143419288549 timed out at 901 s with no assertion printed; PRs 1121-1124 passed at 530-864 s). First reading of the failed log: the parallel functional phase took 721.61 s for 514 tests, the serial forwarders 139.45 s, and the load-budget command was killed at 37 s. Every stack-watchdog dump in that log is a fixture setup inside Python page rendering (site_renders.page / case_records, site_math.prepare, profile_links.link_prose), on each of gw0, gw1 and gw2: each xdist worker and each of the three commands renders the same pages for itself. Related: think-4ogr (open, unclaimed, October's settle cost and the per-worker render duplicate). Lane ci-layout: diagnose with measurements, fix the cause without weakening an assertion or raising the limit.
