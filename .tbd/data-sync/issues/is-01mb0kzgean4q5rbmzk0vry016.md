---
type: is
id: is-01mb0kzgean4q5rbmzk0vry016
title: "Changelog log near its 320,000-byte ceiling: 313,012 bytes on 29 December, about 51.6 KB grown in six days"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T10:01:50.794Z
updated_at: 2026-12-29T10:01:50.794Z
---
Found by review B of PR 1497 (finding B2, 29 December 2026). tests/test_home_recent.py RECENT_BYTES = 320,000 holds the whole Changelog log; at PR 1497's head it measures 313,012 bytes (main 311,734), 6,988 under the ceiling. Every News entry and result line adds to it, at roughly 8.6 KB a day over the last six days, so the next one or two records PRs (the #1496 intake on think-tqpp first) may fail suite B on the log rather than the News box. The ceiling's own comment says the remedy past it is a shorter line, not a higher number. Decide before it trips: shorten the heaviest lines (math-titled News lines carry most of the KaTeX bytes), cap the log's window, or move the ceiling as a measured choice with the comment's history extended. Measure with pytest -s tests/test_home_recent.py::test_the_home_page_additions_stay_brief.
