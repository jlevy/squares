---
type: is
id: is-01maw8r190qbycfrnq6frvp9j7
title: Run the contributor census test in the records tier (OR-13)
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T17:28:33.823Z
updated_at: 2026-12-27T17:28:33.823Z
---
jlevy/squares#1475's first CI run went red in suite-d on tests/test_contributor_occurrences.py::test_census_retains_prerequisite_roles_and_pending_pdf_scope (7 unreviewed credit spans from a new register entry and bibliography key), which packing-validate --records passed locally: the records tier only schema-checks packing/contributors/occurrences.yaml, and the census runs only in pytest. The test takes about 3.4 s, so by OR-13 (every fast check runs where it is cheapest to catch) it, or a census step that exits nonzero on unreviewed spans, belongs in the records tier, which every registry change runs before a push. Raised by the senior review of PR 1475.
