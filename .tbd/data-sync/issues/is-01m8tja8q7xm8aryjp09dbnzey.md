---
type: is
id: is-01m8tja8q7xm8aryjp09dbnzey
title: "Import Alexander Urim: packing of 6,257 unit squares, side about 79.554975 (issue 1113)"
kind: task
status: closed
priority: 2
version: 4
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-02T05:05:55.942Z
updated_at: 2026-12-20T21:18:12.017Z
closed_at: 2026-12-20T21:18:12.017Z
close_reason: "Completed in Wave 3 (PR #1353, c8098d0627): dual-route exact GMP verified, MIT confirmed (#7362309365), recorded not_registered (beaten by #1019 by 9.12e-10 and n > 1024 policy), issue #1113 closed."
resolution: null
duplicate_of: null
---
Stage 1-2 triage of jlevy/squares issue 1113 (alurim, opened 2026-11-26, no comments). Facts only; no verdict.

**Kind.** Upper bound (a feasible packing), one count beyond the 324 horizon: 6,257 unit squares in a square of exact rational side 80762438441087814445293794/1015177724318994542508641, about 79.554974962896.

**Claim map.**
- One claim: the packing above. Layout by the issue: a 57 x 71 axis-aligned grid, 1,633 squares in the right tilted band, 432 in the top tilted band, 145 axis-aligned squares across the four band ends.
- The issue's comparator is Mohsen Karimi's filled-end V2.0 side at 6,257, 6834552194/85896641 = 79.5671648440827855 (issue 847; mohsensbu-jpg/square_packing_records_karimi at ad8b094be0785ed47fd90f5b965bc84c077d5bb1, filled_records.csv); the claimed difference is about 0.01218988118633. It also says it compared the published Couzo and Polkovskyi tables and the 26 November Kaggle per-puzzle data. Optimality is not claimed.

**Source pin.** The issue body itself: generate.py, verify.py and verify_clip.py are inline, and the issue names "this issue revision" as the source to pin. There is no repository. SHA-256 of the body as the REST API returned it on 2026-12-02: a6c65e3b27a31cb7daf3eeb564b56764bd38ff7b7b852d5f22eb8372b94e57dc. The regenerated certificate's SHA-256 by the issue: f8ac0db13f7e767dd3ffcf104c10a76ff569b6625ec92d25d55da64cf277ea50 (not regenerated in this lane).

**Licence.** None stated for the inline programs or the certificate.

**Registered results it refines or depends on.**
- Karimi's V2.0 set, issue 847, is the comparator the issue names; the entry that holds the 6,257 row is to be looked up at stage 3.
- Lineage the issue names: Sungjoon Ryu's L-shaped bands, Evan Daniel's axis-aligned end filling as Kevin Fang describes it, Karimi's independent band parameters.

**What stage 3-4 needs.**
- Retain: the issue body at a recorded revision, the three programs extracted byte for byte, and the regenerated 6257.cert with its digest.
- Replay: by the issue, both checkers accept in exact rational arithmetic, each deciding containment and 5,912 pairs whose bounding boxes overlap; the separating-axis checker runs in under two seconds and the clipping checker in about 2.2 seconds. Controls: duplicate-square and undersized-container, both rejected by both, by the issue.
- A check that owes nothing to the source's code, and the comparison with the retained Karimi row.
- Estimated compute: seconds.
- The stage 4 blind review is think-ihl4 (another lane's).

**Owner questions visible at triage (not decided here).**
- How a single count beyond the horizon is recorded (a dated beyond-horizon row, or a register entry).
- Licence: the source is inline in an issue with none stated.
- Credit as given: "Alexander Urim, with OpenAI Codex assistance".
- A source that is an editable issue body: which revision counts if the body is edited later.

Request entry: packing/campaign/result-requests.yaml, issue 1113, triage pending.

## Notes

2 December 2026, lane tri1202. Stage 1 triage recorded: the request entry for issue 1113 is in draft pull request 1118 (branch claude/intake-2026-12-02-triage, eb3400bb2f) with triage pending. Nothing is retained, replayed or registered yet. An acknowledgement is drafted, not posted, for the coordinator. Next: stage 2 retention at the pin named above.

2 Dec 2026, coordinator: stage 4 review merged (PR 1119, bead think-ihl4). Certificate ACCEPTED exactly (side 80762438441087814445293794/1015177724318994542508641, both routes, 31/31 controls). It is NOT the best report at 6,257: issue 1019 (de Winter, 17 Nov, nine days earlier) claims a side 9.117270e-10 lower there, and the review decided that row too. Import therefore waits on the report-order ledger with issue 1019 (think-1tkk / think-llit, owned by the other session) and on the owner's answer on how a single beyond-horizon count is recorded. Review was not blind to the source programs (inline in the issue body); disclosed in the review. Reply owed after the ledger: a report-order verdict comment, with the review's four questions for the author.
