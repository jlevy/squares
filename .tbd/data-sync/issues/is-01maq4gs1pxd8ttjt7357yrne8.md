---
type: is
id: is-01maq4gs1pxd8ttjt7357yrne8
title: "import_changelog: a REST fetch path, or document --metadata built from gh api, since gh pr view is refused in sessions (PR #1451 A9)"
kind: task
status: open
priority: 3
version: 1
labels:
  - result-import
dependencies: []
parent_id: is-01maq32ztv8p7x1n6qd3ff84kk
created_at: 2026-12-25T17:38:29.558Z
updated_at: 2026-12-25T17:38:29.558Z
---
From review A of PR 1451 (https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639), suggestion A9. devtools.import_changelog --pr runs gh pr view (packing/devtools/import_changelog.py:285-301), which GraphQL refusal blocks in remote sessions, so PR 1451's delivery row for PR 1445 was copied by hand and skipped _delivery and verify_main_delivery. Either give the tool a REST fetch path (gh api repos/jlevy/squares/pulls/N, mapping merged_at, base.ref, merge_commit_sha, labels, body and state onto the FIELDS shape), or document in packing/campaign/result-import.md, Announce a Significant Result, how to build the --metadata array from gh api so those checks still run.
