---
type: is
id: is-01mb0kzgean4q5rbmzk0vry016
title: "Changelog log near its 320,000-byte ceiling: 314,123 bytes at PR 1502's head on 29 December (313,012 that morning), about 51.6 KB grown in six days"
kind: task
status: open
priority: 2
version: 4
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T10:01:50.794Z
updated_at: 2026-12-29T19:59:39.824Z
---
Found by review B of PR 1497 (finding B2, 29 December 2026). tests/test_home_recent.py RECENT_BYTES = 320,000 holds the whole Changelog log; at PR 1497's head it measures 313,012 bytes (main 311,734), 6,988 under the ceiling. Every News entry and result line adds to it, at roughly 8.6 KB a day over the last six days, so the next one or two records PRs (the #1496 intake on think-tqpp first) may fail suite B on the log rather than the News box. The ceiling's own comment says the remedy past it is a shorter line, not a higher number. Decide before it trips: shorten the heaviest lines (math-titled News lines carry most of the KaTeX bytes), cap the log's window, or move the ceiling as a measured choice with the comment's history extended. Measure with pytest -s tests/test_home_recent.py::test_the_home_page_additions_stay_brief.

## Notes

2026-12-29 (coord-1225, PR 1502 round 1, review A's A1): at PR 1502's head 2a5341cc61 the log stood at 316,152 of 320,000 bytes (news box 59,587 of 64,000). PR 1499's News line weighed 2,473 bytes, 2,052 of them its two KaTeX title spans. PR 1502's round 1 gave that item a plain-text title ('Reported exact values at 891 and 1671 (T-586, T-587)'), which brought the log to 314,123 (news box 58,786, home changelog 30,772), and the drafted T-588/T-589 title is plain text too. Each math span in a News title costs about 1 kB of the log; the rule stays that a heavy card is shortened, not its ceiling raised.

2026-12-29 (coord-1225): after PR 1503's stage 7 (lane BD, slice 2) the home page's Changelog log measures 315,592 of its 320,000 ceiling (test_home_recent.py), 4,408 bytes of headroom, up 418 from 315,174; the Changelog window is 32,127 of 64,000. The next deliveries may cross it; the decision stays the owner's.
