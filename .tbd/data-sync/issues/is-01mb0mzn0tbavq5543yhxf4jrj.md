---
type: is
id: is-01mb0mzn0tbavq5543yhxf4jrj
title: "Stage 7 for PR 1497: verify the deploy carries PR 1495's News item"
kind: task
status: in_progress
priority: 2
version: 2
delegate: coord-1225
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T10:19:24.058Z
updated_at: 2026-12-29T11:11:11.696Z
started_at: 2026-12-29T11:11:11.695Z
---
Owned follow-up of PR 1497 (review C, finding C3, 29 December 2026). After PR 1497 merges and deploys, per result-import.md's Verify the Published Result, step 6: (1) the deployment receipt, devtools.check_published_site --commit <merge commit>, passes; (2) the live News page carries intake-2026-12-29-de-winter-karakus-reported with the title, date, result_ids and issues as merged; (3) its four reference links (t-580, t-579 and t-585 result pages and the selector packet README) resolve and match the merged record (the result pages show T-579, T-580 and T-585 at the rungs results.yaml gives); (4) the homepage News box leads with it. Record the outcome in the next records change, together with PR 1497's own delivery and S1 coverage omission in site-changelog.yaml. Then close the five answer beads (think-v6py, think-pae0, think-pwx9, think-4qxq, think-p7to) with the check_bead_tree --before-close guard, citing think-ko1d.
