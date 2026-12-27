---
type: is
id: is-01mawdbz5cq72fncwvcnw3nhgq
title: compare_paper_renders swaps baseline bytes into the working tree, under any concurrent check in that worktree
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T18:49:21.324Z
updated_at: 2026-12-27T18:49:21.324Z
---
Found by the slice's senior review (27 December 2026, suggestion A14). For its third render, devtools.compare_paper_renders replaces each --path in the working tree with its bytes at --baseline and restores it afterwards. A gate run in the same worktree at the same time reads the baseline's files: the reviewer's first packing-validate --records run did, while the coordinator measured the papers, and had to be re-run. Render the third pass from a temporary copy of the inputs (a scratch checkout or an overlay directory) so the working tree never changes; failing that, say so in the module docstring and refuse to start while a lock file shows another run in the worktree.
