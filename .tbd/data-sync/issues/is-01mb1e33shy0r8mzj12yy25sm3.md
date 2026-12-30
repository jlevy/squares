---
type: is
id: is-01mb1e33shy0r8mzj12yy25sm3
title: "Read the 29 December comments on #405, #1357, #1440 and #1488 into the record, owner decisions held"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-az-1229
labels:
  - result-import
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-29T17:38:11.889Z
updated_at: 2026-12-30T02:28:19.543Z
started_at: 2026-12-29T17:38:16.556Z
closed_at: 2026-12-30T02:28:19.543Z
close_reason: "PR 1504 merged as 6bccd857cf on 30 December; stage 7 posted at 02:26-02:28Z after the site check (11,589 of 11,589): the 29 December comments on #405, #1357, #1440 and #1488 are in the record and #405 (8207360490), #1357 (8207361482) and #1440 (8207362389) are answered. #1488's reply waits for the next slice, which reads its 23:17Z comment (version 335, 19 counts); #1488 is labelled blocked:owner-decision."
resolution: null
duplicate_of: null
---
Read four comments of 29 December 2026 into the record, each owner decision held:

- #405 (JoostdeWinter, issuecomment-8183209540, 10:58:37Z, to the owner): asks whether the n = 17 intake hold (think-x4v4, set 13 October 2026 pending T-153) on #358, #367, #375, #400, #405, #413, #494, #495 and #523 can be lifted now that s(17) is settled by T-417 (V3/C3) and Overbeck's Lean proof is T-537 (V3/C3). Lifting the hold is the owner's.
- #1357 (FFMeat, issuecomment-8189079377, 14:39:41Z): v1.2 of the s(28) Lean proof replaces the 27 native evaluations with kernel-checked certificates; `#print axioms` reports only standard axioms; uniqueness and stability still use v1.1. A replay is a Lean build of 9,786 modules (CPU-hours: the owner's).
- #1440 (mohsensbu-jpg, issuecomment-8190411202, 15:25:44Z): a Lean 4 formalization of the n = 5 claims, translated with AI assistance as the comment discloses; the reply waits on the owner's decision on think-52j2.
- #1488 (JoostdeWinter, issuecomment-8187036718, 13:26:49Z): for 818, goodpjw2008's Kaggle dataset version 330 (CC BY 4.0), submission.csv lines 334155-334972, s(818) <= 28.993775260254, in place of the Donutlol720 file; no credit requested (think-pu2m, think-m4ot).

## Notes

2026-12-29 (coord-1225, from lane AZ, lane-az-1229, not yet on main):

lane-az-1229, 2026-12-29 (intake pass of 29 December 2026, epic think-sy2r, coord-1225):
the four comments of 29 December are read into their entries in
packing/campaign/result-requests.yaml on branch lane-az-1229 (f6d0913d41, 1f85361418;
re-pin 8e13d858cb). Not pushed.

- #405 (issuecomment-8183209540): read_through 10:58:37Z, a notes paragraph; `blocked` is
  unchanged. The owner's question goes on think-x4v4.
- #1357 (issuecomment-8189079377): read_through 14:39:41Z. It is mapped as
  kernel-proof-v1-2-2026-12-29 (not registered, queued, bead think-94pq), with a notes
  paragraph. T-465 in packing/frontier/results.yaml gains a dated notes paragraph saying
  v1.2 reports no native evaluation, unreplayed. Nothing is retained.
- #1440 (issuecomment-8190411202): read_through 15:25:44Z. It is mapped as
  n5-lean-formalization-2026-12-29 (not registered, queued, bead think-52j2), with a notes
  paragraph.
- #1488 (issuecomment-8187036718): read_through 13:26:49Z. It is mapped as
  goodpjw2008-v330-n818 (checked here, not registered, queued, bead think-pu2m), with a
  notes paragraph. donutlol720-n818's not_registered says the author asks the v330 packing
  to replace it; it stays queued. The driver and receipt of the 818 check are added to
  packing/resources/web/kaggle-1488-review-2026-12-29/ (programs/check_818.py,
  out/n818-v330.jsonl, a README section).
- No-public-change record:
  packing/release-records/no-public-change/2026-12-29-lane-az-1229-read-405-1357-1440-1488.yaml.
- Validation on 8e13d858cb: `packing-validate --records` 54 of 54 selected steps passed
  (127.8 s wall). check_results passed (592 results). check_release_impact passed (every
  candidate has a disposition). release_records check read 632 records, release_pin
  --check passed (pin 1f85361418f4), check_prose_ceremony passed, check_added_blobs
  passed, and check_requests exited 0 with every id resolving. Seven affected test files
  gave 474 passed and 1 skipped.
- Reply drafts, owed after the merge (stage 7), re-rendered against main:
  /tmp/claude-0/s/284238112650/scratchpad/pass-1229/az-reply-405.md, -1357.md, -1440.md
  and -1488.md. Nothing has been posted.
- think-piw4: #1488's comment was read on the same day as the import reply (08:40:46Z).
  Because of that, `replies_due` does not list the read-based follow-up. The reply is
  still flagged, through the new result's acknowledgement. #405, #1357 and #1440 had their
  last replies on earlier days, so their read-based follow-ups are listed.
