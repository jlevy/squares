---
type: is
id: is-01map05eh7wemrm3mentxev84b
title: "Record fixes from the 2026-12-25 pass: 1143's replay owner, T-468's stale next_rung (1373), T-394's licence note (1226)"
kind: task
status: open
priority: 2
version: 5
delegate: lane-h-1225
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-25T07:03:09.607Z
updated_at: 2026-12-25T09:37:08.648Z
started_at: 2026-12-25T09:02:46.230Z
---
Found by lane B of the 2026-12-25 intake pass (think-v1z3); each kept an issue open or needs a record edit:

1. Issue 1143: its one result is not registered and its Lean replay has no owning bead. Name a validation bead on the result, then re-render and close the issue with its final comment after that change merges.
2. Issue 1373: T-468's `next_rung` and `unfinished_confirmations` still say the full 5.3 CPU-h replay remains, while T-468's claim text, the 1388 addendum and the reply of 23 December say it ran in full. Reconcile T-468, then the issue still waits on the owner's question (does one engine's replay suffice at 41/42) and the author's licence/attribution answer.
3. T-394's register notes still say stage 7 asks for a licence; the author confirmed MIT on 14 December (issue 1226) and asked that it be recorded alongside T-394.

Also from lane C (think-omsn), each holding a follow-up unposted:

4. Issues 1042 and 1060: T-387's and T-388's `next_rung` still say C3 would need "a complete replay of T-180 (about 5,000 CPU-hours, held over compute policy)", but T-180 has been V3/C3 since 20 December (1350, full replay in 1.51 CPU-hours). Fix both fields on main, then post the follow-ups.
5. Issue 1055: the author closed it as superseded by 1227 (T-397, V3/C3 on main), but the draft says registration remains open on think-6ul3 and never names T-397; the entry's note leaves the reply owed to think-6ul3, think-guls and the owner. Reconcile the entry, then post.
6. Issue 678: the only change is six evidence ids; whether naming ids alone warrants a follow-up is the question think-93nb put to the owner on 17 November (precedent: the owner's choice on 238).

## Notes

Items 1-5 done by lane H (lane-h-1225) in 72ed3abbeb on PR jlevy/squares#1445; think-x9o2 owns #1143's replay. Item 6 (#678) waits on the owner. Still stale, found by lane H and outside its brief: T-387 and T-388 claim and composition text and the E-de-winter-1042 and 1060 evidence notes still describe T-180 as about 5,000 CPU-h and unreplayed; the E-yubin-kim-1373 entries still say the replay is pending; the asymptotic-waste-bounds.yaml row does not name think-x9o2. Follow-ups for 1042, 1060, 1055 and 1143 post after the merge; whether to close 1373 is the owner's call.
