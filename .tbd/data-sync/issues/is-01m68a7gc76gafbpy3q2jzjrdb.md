---
type: is
id: is-01m68a7gc76gafbpy3q2jzjrdb
title: check_requests.replies_due takes a comment read on the day of the last reply as answered, so a comment posted after that reply owes nothing (#804, 26 October)
kind: bug
status: open
priority: 2
version: 3
labels: []
dependencies: []
created_at: 2026-10-31T06:26:53.447Z
updated_at: 2026-12-29T18:50:35.804Z
---
replies_due (packing/devtools/check_requests.py, about lines 779-797) compares the day of read_through with the date of the last reply: 'Reply dates are days, so a comment read on the day of the last reply is taken as answered by it.' On #804 the follow-up was posted at 2026-10-26T10:29:17Z and Hyukdong Kim commented at 11:50:22Z the same day, asking which public copy we prefer; once PR #833 read the comment in, neither check_requests --report nor the intake sweep listed a reply due (review A of #833, finding A1). The comparison should use the last reply's created_at, which the record does not hold (replies carry date only): record a time on each reply (or read it from GitHub in the reporting modes) and compare read_through with it. Found 31 October 2026 by review A of #833; #833 works around it for #804 by marking the 26 October follow-up's licence statement outdated (think-8r92). Done when a comment after the last reply on the same day makes a reply due, with a test.

## Notes

2026-12-25 (addr-a-1451, under think-810u, from review A of PR 1451, A6): a second instance. On #1357 the final reply was posted at 06:45:58Z and the author commented at 15:34:09Z the same day (issuecomment-8070015533); after the comment was read in, `check_requests --report` listed no reply due. The follow-up is scheduled by hand for after PR 1451 merges (stage 7), and the gap is also noted on think-k64d.

2026-12-29 (coord-1225, from lane AY, lane-ay-1229, not yet on main; held for slice 3 until results.html is lightened, think-onf6):

2026-12-29 (lane-ay-1229, think-hcun): checked against the nine issues, and it hid no
reply here.
Eight of the nine have `read_through` on the day of their last reply (#1270, #1271,
#1278, #1281, #1302, #1332, #1358, #1362).
In every one, `read_through` is that reply's own timestamp, and GitHub shows no comment
after it (REST, 29 December): #1270 23:57:12Z, #1271 23:40:36Z, #1278 08:40:44Z, #1281
03:11:54Z, #1302 15:00:06Z, #1332 15:51:46Z, #1358 17:00:59Z, #1362 17:01:01Z.
So the same-day rule did not treat an unanswered comment as answered.
#1269's comment of 29 December 10:58:19Z came after its last reply of 15 December, so
moving `read_through` made a follow-up due, which the same-day rule could not hide.
All nine are reply-due on the new T-ids in any case.
