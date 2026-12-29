---
type: is
id: is-01mb0v04ana7cvk8zt3pt4ghdk
title: "Decide whether unreviewed reported evidence entries carry external_review: not-reviewed (249 lack it)"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T12:04:31.189Z
updated_at: 2026-12-29T12:04:31.189Z
---
Review A of PR 1499 (A10, a suggestion) found that the two new evidence entries E-de-winter-1496-s891-report and E-de-winter-1496-s1671-report have no external_review, so INVENTORY's "read by nobody here" count stays at 14 although the packet says nothing here has read the argument. 249 reported external entries are written the same way, T-579's E-de-winter-1490 entry among them, so PR 1499 follows the convention rather than changing it alone.

Decide: should a reported external entry that nobody here has reviewed carry external_review: {state: not-reviewed, date: ...}, and if so, backfill the 249 and make the evidence schema or check_registry require it? Related: think-wcex records reviews that did happen.

Done when the convention is decided and written in epistemics.md or the evidence schema, and the register follows it.
