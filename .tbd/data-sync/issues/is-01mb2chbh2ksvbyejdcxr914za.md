---
type: is
id: is-01mb2chbh2ksvbyejdcxr914za
title: "Read #1488's comment 8203103345 (version 335 of goodpjw2008's dataset, shorter sides at 19 counts): check the 19 exactly as the 818 packing was, registration held for the owner (think-pu2m, A2)"
kind: task
status: in_progress
priority: 2
version: 4
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-30T02:30:15.842Z
updated_at: 2026-12-30T03:18:46.014Z
started_at: 2026-12-30T02:30:20.734Z
---

## Notes

2026-12-30 (coord-1225, from lane-bl-1230's proposal; the work is on draft PR 1507, head 7bd814c602, not merged):

lane-bl-1230, 2026-12-30 (intake pass of 30 December 2026, epic think-sy2r, coord-1225):
Joost de Winter's comment on #1488 of 29 December (issuecomment-8203103345, 23:17:20Z) is
read into #1488's entry, and the coordinator's #1489 reply (issuecomment-8207380592,
02:28:07Z) into #1489's.

- Pins. goodpjw2008's Squares in Squares Union and Register Packings, version 335
  (created 2026-12-29T17:24:46.21Z by the Kaggle metadata; CC BY 4.0; latest version
  336 when read at 02:34:34Z on 30 December). submission.csv 26,342,855 bytes, SHA-256
  759d5905428f72042486d0e31bb60d90c33b9e1e8964bf38f34e0625c2460944, equal to the
  comment's; per_n.csv 387,162 bytes, SHA-256
  9433f0d52a68d6be25e09810442ff5719d19180a4c27410eb02e0d041f9953b0. Fetched at 02:34:43Z
  from api.kaggle.com/v1/datasets/download/...?datasetVersionNumber=335 into new empty
  directories. Nothing of either is retained (OR-18).
- Readings. All 19 counts read through devtools.upper_bound_reports.kaggle_csv; each
  count's rows are contiguous lines of the file. The 12-place ceiling of the exact side
  equals the comment's at 13 counts and is one unit in the twelfth place below it at 303,
  754, 851, 856, 909 and 962, never above.
- Decisions. Under the brief's cap of about 30 CPU-minutes, 303, 366, 627, 730 and 754
  (the five smallest) were decided on both maintained routes (sqpack.witness.exact_verify
  with GMP, devtools.check_rational_witness_independent, via
  devtools.evand_arrangement_reports.run_case), each with the duplicate-square and
  outside-container controls: all five accepted on both, all ten controls refused on
  both, 1,575.1 CPU-seconds in 15 jobs. Not run: 785, 786, 809, 842, 851, 856, 874, 877,
  901, 909, 917, 962, 966 and 990, about 9,990 CPU-seconds (2.8 CPU-hours) for their 42
  jobs at the measured rate, about 3,330 CPU-seconds for their positives alone.
- Packet: packing/resources/web/kaggle-1488-v335-review-2026-12-30/ (README.md,
  programs/check_v335.py, programs/summarize.py, out/runs/n<N>.jsonl for all 19,
  out/summary.json with per_n.csv's credit, origin and improved_here columns and L_ours).
- Record: #1488 gains goodpjw2008-v335-19-counts (not registered, queued, bead
  think-pu2m), read_through 2026-12-29T23:17:20Z, think-xow8 in beads, the blocked reason
  extended to the 19 counts, and two notes paragraphs. #1489 gains its follow-up reply
  (T-580 V0/C0 recorded current; think-sqlc, think-rojb), read_through
  2026-12-30T02:28:07Z, and two notes paragraphs (de Winter's comment 8203080573 and the
  reply). The issue stays closed.
- No-public-change record:
  packing/release-records/no-public-change/2026-12-30-lane-bl-1230-read-1488-v335-1489-reply.yaml.
- Reply draft for #1488 (both comments, 818 and the 19), not posted:
  /tmp/claude-0/s/284238112650/scratchpad/pass-1230/bl-reply-1488.md.
- Close once the coordinator has merged the branch and the #1488 reply is posted and
  recorded; the owner's decisions stay on think-pu2m.
