---
type: is
id: is-01maq7xt7s79myrdj4jzskvpkn
title: "reachable_tests: treat Python retained under packing/resources/web/*/source/ as data, so a packet-retention PR is not sent to the whole suite (PR #1451 review B4)"
kind: task
status: open
priority: 3
version: 2
labels: []
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
created_at: 2026-12-25T18:38:02.488Z
updated_at: 2026-12-25T18:59:38.928Z
---
Review B of PR 1451 (B4): devtools.reachable_tests answers 'everything' for any diff that retains a .py file in a source packet (here packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/n316/audit.py is 'Python outside the mapped roots'). Those files are excluded from Ruff and BasedPyright (resources in extend-exclude) and nothing imports them. Map them as retained data, or as reachable only from the acquisition tests, so a retention PR's local cycle stays short (OR-14).

## Notes

Deferred from review B4 of PR 1451: waits on an efficiency block (OR-12) that takes up the local test selector; it changes no record and costs only local cycle time, since hosted CI runs the full suite.
