---
type: is
id: is-01map05chc9a4wdqhmpdfqbzsa
title: "check_requests --draft defects seen in the 2026-12-25 pass: repeated corrections, empty draft, C2 wording, closeable with an unowned replay"
kind: bug
status: open
priority: 2
version: 3
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-25T07:03:07.564Z
updated_at: 2026-12-25T17:04:42.460Z
---
Found by lane B of the 2026-12-25 intake pass (think-v1z3) while posting 27 replies from `check_requests --draft`:

1. `corrections()` repeats a correction line once per result that maps to the same register entry (seen on 1116, 1185, 1222, 1224, 1228); `_still_queued` already lists such an entry once. The posted texts were hand-trimmed to one line each.
2. `--draft` for an entry with no results (1126, a duplicate of 1127) renders nothing but a RESULTS.md link.
3. For V3/C2 (T-464) the draft says "replayed, short of confirmation", while the site, using `result_status`, labels C2 "confirmed". One vocabulary should win.
4. `closeable` ignores a not-registered result whose replay has no owning bead (1143): the issue reads closeable while its draft says the Lean replay "remains queued".

Also seen by lane C (think-omsn):

5. When a follow-up is due because an author's comment was read into the record (666, 1055, 1253), the draft does not address that comment.
6. The repeated correction line of item 1 also appears on 446 (T-233 four times) and 1042 (T-374 twice).

## Notes

2026-12-25 (coord-1225, found by lane-m-1225b): a further gap. On a closed issue `check_requests --draft` never names a validation bead (`_still_queued` adds "Owned by ..." only when the issue is open and closeable), while `replies_due` still asks a reply on a closed issue to name the bead owning what remains of its validation. So no unedited draft can clear that reason. Seen on #1314 (think-785i, T-448): its follow-up of 16:40:40Z was edited at 17:04:08Z to add "Owned by `think-785i`." by hand. Either the draft should name the bead on closed issues too, or replies_due should not ask for it there. No code changed.
