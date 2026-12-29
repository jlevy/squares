---
type: is
id: is-01mb0cqj3qm4xzqk4v1bs7gpqa
title: "suite_files: a project subcommand that predicts shard walls from hosted reports"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T07:55:10.327Z
updated_at: 2026-12-29T07:55:10.327Z
---
OR-1: three rounds of PR 1495 (reviews C, D and H) justified partition re-records with one-off projection scripts, and review H found the method biased. Re-summing per-file test-seconds from four runners averages out runner speed, so it favours whichever partition did not run; it reversed on run 52474172782. It also read a truncated report: the 7fed87a790 timeout cut off three test_site_head.py tests. Proposal: `python -m devtools.suite_files project RECORD REPORT...` that (1) refuses truncated or failed reports, (2) fits a per-runner speed factor from each shard's own measured total, (3) simulates --dist=loadfile per worker to give a wall, not test-seconds (review H's simulation matched 15 complete draws to within 4 s per worker), and (4) prints each shard's projected wall on a typical and a slow runner beside the 900 s timeout. Review H's scripts: /tmp/claude-0/s/284238112650/scratchpad/H-scripts/ (session scratch; may not survive). Related: think-0i21, think-mvyk.
