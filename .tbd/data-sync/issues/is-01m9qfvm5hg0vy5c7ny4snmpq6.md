---
type: is
id: is-01m9qfvm5hg0vy5c7ny4snmpq6
title: check_requests --draft omits 'reported, external' evidence entries, so their follow-up stays due
kind: bug
status: in_progress
priority: 3
version: 2
delegate: lane-w1-hygiene
labels: []
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T10:40:57.521Z
updated_at: 2026-12-13T14:08:30.914Z
started_at: 2026-12-13T14:08:30.913Z
---
On 13 Dec 2026 the follow-ups posted on #1194 and #1198 from check_requests --draft named T-389/T-390 and the replayed evidence entries but not E-n209-evand-1194-exact-report or E-de-winter-1198-upper-report (reported, external: open, recorded). replies_due still lists each as 'no reply has named it', so the sweep will keep asking for a reply the draft cannot produce. Either the draft should name reported entries, or replies_due should not require them.
