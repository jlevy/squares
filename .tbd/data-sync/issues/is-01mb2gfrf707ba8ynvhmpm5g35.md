---
type: is
id: is-01mb2gfrf707ba8ynvhmpm5g35
title: One devtools command for checking a Kaggle submission against the register, replacing the packets' copied check programs (review A of PR 1507, A2)
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-30T03:39:17.862Z
updated_at: 2026-12-30T03:39:17.862Z
---
The Kaggle check programs are copied packet to packet: check_v335.py and summarize.py in packing/resources/web/kaggle-1488-v335-review-2026-12-30/ are a third copy of the 29 December packet's. They reuse the maintained adapter (devtools.upper_bound_reports.kaggle_csv) and both exact routes, but compare with the register through a regex over claims, with no test (OR-1). Found by review A of PR 1507 (finding A2).

Build one devtools command that reads a Kaggle submission (and its per_n.csv where present), computes each count's exact side through the maintained adapter, decides counts on both exact routes with controls, and compares with the register's structured sides rather than its claim text, with tests. The 14 undecided counts of #1488's version 335 (think-xow8) are decided with it, if the owner asks for them (think-pu2m).

Done when: the command and its tests are on main, and the next Kaggle packet calls it instead of carrying its own programs.
