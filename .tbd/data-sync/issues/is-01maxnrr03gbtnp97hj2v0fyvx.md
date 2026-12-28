---
type: is
id: is-01maxnrr03gbtnp97hj2v0fyvx
title: The typecheck CI job has no timeout-minutes and fell back to 360 minutes (OR-17)
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-28T06:35:23.011Z
updated_at: 2026-12-28T06:35:23.011Z
---
Found by review A of PR 1484. The `typecheck` job in
.github/workflows/packing-validation.yml has no `timeout-minutes`, so it falls back to
GitHub's default of 360 minutes. On PR 1484's head 4f6cb20150 (job 161534685074) it
stayed in step 2, "Check out the repository", from 06:02:01Z until at least 06:34Z,
where PR 1481's typecheck took about 3.5 minutes. OR-17 gives every routine gate a wall
ceiling. Set a `timeout-minutes` from the job's measured wall, and check the workflow's
other jobs for the same gap. Review per tbd before merge.
