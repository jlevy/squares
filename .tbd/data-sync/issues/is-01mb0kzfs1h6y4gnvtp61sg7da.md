---
type: is
id: is-01mb0kzfs1h6y4gnvtp61sg7da
title: "Five results.yaml significance.by values are cut short by an unquoted ' #' (T-244, T-530, T-531, T-584, T-585)"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T10:01:50.113Z
updated_at: 2026-12-29T10:01:50.113Z
---
Found by review B of PR 1497 (29 December 2026), verified on main at dcbc2b22db. In YAML a ' #' outside quotes starts a comment, so these unquoted significance.by values lose their tail: T-244 reads 'think-9vai triage (draft), adopted by the' (source text continues '#804 import (c-import-804-1025)'); T-530 and T-531 read 'lane-g-1225 registration for' (source: '#1444 (draft, think-6r7x), for the stage 4 review to confirm or change'); T-584 and T-585 read 'lane-aq-1229 registration for' (source: '#1494 (V0/C0 under owner decision A3), for the stage 4 review (think-t61q) to confirm or change'). Lines on main: 35460, 71015, 71089, 75970 and the next T-585 entry. Fix: quote the five values so they parse whole, re-render, and add a register check that refuses a plain scalar containing ' #' in results.yaml (a lint over the raw text, since the parsed value has already lost it). T-586 and T-587 on lane-ar-1229 are quoted and unaffected.
