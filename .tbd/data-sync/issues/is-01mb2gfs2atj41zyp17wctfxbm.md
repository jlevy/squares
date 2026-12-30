---
type: is
id: is-01mb2gfs2atj41zyp17wctfxbm
title: check_requests.frontier_positions reads T-593 to T-601 as current where the register states supersession above n = 324 (review B of PR 1507, B7)
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-30T03:39:18.474Z
updated_at: 2026-12-30T03:39:18.474Z
---
devtools/check_requests.py's frontier_positions() (lines 299-323) returns `current` for every one of T-593 to T-601, including T-594, whose own claim says it is superseded at 636 by T-561. The replies posted on 30 December on #1270, #1278, #1281 and #1362 state supersessions (T-594 at 636; T-596 at 707 and 999; T-597 at 911; T-601 at 14 of its 43 counts), so their recorded items carry no position, and an adoption or a further supersession at those counts makes no reply due on the closed #1270 and #1362. A later check_requests --draft for these issues would state "current" for T-594. Found by review B of PR 1507 (finding B7).

Fix: derive positions above n = 324 from the register's stated supersessions and the n = 325 to 1024 partition, with tests. Then record `superseded` for T-594 and `superseded in part` for T-596, T-597 and T-601 in those replies' items.

Done when: frontier_positions agrees with the register for T-593 to T-601, and the four replies' items record their positions with check_requests --report showing no reply due.
