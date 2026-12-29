---
type: is
id: is-01mb01q6451tqb8qg5h2fthxhf
title: "Records tier: catch register-pinned test drift before hosted CI (frontier corpus step, pinned-count tests)"
kind: task
status: open
priority: 3
version: 1
labels:
  - validation
dependencies: []
created_at: 2026-12-29T04:42:43.717Z
updated_at: 2026-12-29T04:42:43.717Z
---
Review A of PR 1495 (finding A7): the 29 December intake pass passed packing-validate --records 54 of 54 in every lane and at integration, yet hosted CI failed 12 tests and 13 page budgets, all pins that move with the register: test_result_status's superseded set and T-044's mark, test_recent_results's no-standing count, test_frontier_page's n = 58 example, test_case_pages's record ceilings, test_site_result_columns's longest list, test_overview's source cards, test_audit_ds7_lower_bounds's identity table, the de Winter lower-bound receipt, and site_urls's page budgets. The records tier skips the 0.7 s 'frontier corpus' step and runs none of those tests. Either add the step and a fast selection of the register-pinned tests to --records (within OR-13 and OR-17's ceilings), or name them in result-import.md as what an intake lane runs before handing back. Measure the selection's wall first.
