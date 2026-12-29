---
type: is
id: is-01mb00t06nnvbzbpgk6jaqhxz2
title: "Results table: T-585's 149-value n cell takes 30 lines at 1440 and 19 on a phone; decide whether long scattered lists of counts are summarized"
kind: task
status: open
priority: 3
version: 1
labels:
  - site
dependencies: []
created_at: 2026-12-29T04:26:47.380Z
updated_at: 2026-12-29T04:26:47.380Z
---
PR 1495 (intake of 29 December 2026) registered T-585, Karakuş's 229 lower bounds at scattered counts from 315 to 1014 (#1494). Its n cell on results.html holds 149 boxes (counts and ranges), three times T-261's 49, the previous longest. Hosted CI measured 30 lines at 1440 px, 37 at 1280 and 19 on a phone; the pins in packing/tests/test_site_result_columns.py moved to those measurements, as they did for T-261 on 31 October 2026. Nothing was clipped or split. The question for a design pass: should an n cell past some length show a summary (for example '229 counts, 315 to 1014') with the full list on the result page, the way the scope history lives on result/t-585.html? That is a site design change, not an intake change, and wants its own reviewed PR.
