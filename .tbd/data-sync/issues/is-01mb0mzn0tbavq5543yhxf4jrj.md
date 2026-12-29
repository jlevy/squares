---
type: is
id: is-01mb0mzn0tbavq5543yhxf4jrj
title: "Stage 7 for PR 1497: verify the deploy carries PR 1495's News item"
kind: task
status: in_progress
priority: 2
version: 3
delegate: coord-1225
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T10:19:24.058Z
updated_at: 2026-12-29T11:22:15.652Z
started_at: 2026-12-29T11:11:11.695Z
---
Owned follow-up of PR 1497 (review C, finding C3, 29 December 2026). After PR 1497 merges and deploys, per result-import.md's Verify the Published Result, step 6: (1) the deployment receipt, devtools.check_published_site --commit <merge commit>, passes; (2) the live News page carries intake-2026-12-29-de-winter-karakus-reported with the title, date, result_ids and issues as merged; (3) its four reference links (t-580, t-579 and t-585 result pages and the selector packet README) resolve and match the merged record (the result pages show T-579, T-580 and T-585 at the rungs results.yaml gives); (4) the homepage News box leads with it. Record the outcome in the next records change, together with PR 1497's own delivery and S1 coverage omission in site-changelog.yaml. Then close the five answer beads (think-v6py, think-pae0, think-pwx9, think-4qxq, think-p7to) with the check_bead_tree --before-close guard, citing think-ko1d.

## Notes

2026-12-29 (coord-1225): live check done after Pages deployment 8928181835 of 745fbc471c (success at 10:30:34Z). (1) check_published_site --commit 745fbc471c0e8c5271c38b91d5fc8af348d6df74: 11,474 of 11,474 checks passed (receipt in the coordinator's scratchpad, published-site-745f.txt). (2) news.html carries changelog-entry-intake-2026-12-29-de-winter-karakus-reported with the merged title ('Reported exact values at 41, 58, 93, 217 and 952, with 229 raised lower bounds and 23 verified packings (T-576 to T-585)') and datetime 2026-12-29. (3) Its four references (result/t-580.html, t-579.html, t-585.html and the selector packet README on GitHub) answer 200, and the result pages show V0/C0 as results.yaml gives for T-579, T-580 and T-585; the two profile pages it links answer 200. (4) The homepage News box's first card is this entry. Answer beads: think-v6py, think-pae0, think-4qxq and think-p7to closed after check_bead_tree --before-close; think-pwx9 is held, since intake-watch.yaml on main names it for the read of JoostdeWinter/square-packing through 591f56ddbdb4. Lane AS (think-mpqw) is asked to move that read to 2b8a0ac8 and name think-mpqw; close think-pwx9 once that merges. Still owed: PR 1497's own delivery and S1 coverage omission in site-changelog.yaml, in the next records change (PR 1499 or #1498's PR).
