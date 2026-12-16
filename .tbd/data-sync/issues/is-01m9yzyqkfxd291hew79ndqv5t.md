---
type: is
id: is-01m9yzyqkfxd291hew79ndqv5t
title: "Import pointer by Joost de Winter: public Kaggle packings (goodpjw2008 Union and Register, Alex Chilton starter kit) stated below the SquareMath bounds at 183 counts, 304 to 998; scale, credit and licence for the owner (#1279)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T08:36:57.582Z
updated_at: 2026-12-16T11:29:16.902Z
---
Issue 1279 (account JoostdeWinter, opened 2026-12-16T08:16:38Z, no comments at triage): "Pointer: public Kaggle packings beat the current SquareMath bounds at 183 counts". A pointer of the kind of issue 1271, at about 23 times its scale. Entered in result-requests.yaml with triage pending by lane t1278 (think-1mx0). Nothing was fetched from Kaggle, nothing imported, checked or run.

What the issue states (all of it the author's statement, none measured here):
- 183 counts between 304 and 998 where a public packing with downloadable coordinates beats the SquareMath value of 16 December 2026 by more than 1e-8; decreases with median 7e-4 and maximum 0.015. The full list of counts is in the entry's notes.
- Two public Kaggle datasets hold the coordinates: goodpjw2008, "Squares in Squares Union and Register Packings" (submission.csv; per-count credits in per_n.csv), https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings ; Alex Chilton, "Squares in Squares starter kit" (best_current.csv), https://www.kaggle.com/datasets/alexchilton/squares-in-squares-starter-kit . The issue gives no dataset version and no licence for either.
- An attachment public-packings-beating-squaremath.csv, stated SHA-256 6907754b440df166bbb3ce5aab75b8edbab209d455b6ef10d45b201aaba51703, said to list per count the SquareMath value, the public side, the decrease, the collection and the credited authors with links.
- The sides were computed in floating point from the published coordinates (angles in radians): "each layout still needs an exact certificate before registration". No exact file is offered.
- "All credit belongs to the original authors. I ask for no credit."

Attachment: the issue body as the API returns it (markdown and rendered HTML, read 2026-12-16 about 08:45Z) holds three links only: issue 1271 and the two Kaggle dataset pages. There is no attachment URL, so the CSV could not be fetched and its SHA-256 was not measured against the stated one. The per-count sides, collections and credits are therefore not in hand.

Licences: none stated in the issue. For comparison only, the notices de Winter's own folders carry for inputs from the same collections are Apache-2.0 and CC BY-SA 4.0 (n735_n912_n978/credits/ at 52aabe5); which licence each of the two datasets declares was not read.

Overlaps seen from the issue texts alone: 304 is in the list (issue 1277's author asked to credit 304 to samanyu1808's public Kaggle packing; think-1ltd); 973 is in the list (de Winter withdrew his own 973 at 3304698 as a tie with an earlier public packing); 805 and 911 are in the list and issue 1281 offers light refinements of the public layouts there; none of issue 1278's eleven counts and none of issue 1271's eight is in the list.

Open, for the owner, not decided here:
1. Whether to import at this scale at all, and how: 183 layouts each need an exact certificate made here (float coordinates with angles in radians are not a certificate), a stage 4 check, and a place in the n = 325..1024 partition publish (think-31o1 batches 1269, 1270 and 1271); 304 is below 325 and would be a register and house matter. The compute and review budget for 183 counts is not estimated.
2. Credit per count: the per-count credits are said to be in per_n.csv and the missing CSV; who is credited for each count, and how the record names a Kaggle account, is the owner's. The reporter asks none.
3. Retention under the datasets' licences: what, if anything, of the two datasets may be retained in a packet or published in a partition, and under which notice; the licences are not yet read.
4. Source pin: no dataset version is named; Kaggle datasets are versioned and move (1271 named starter kit v193 and Packing Atlas v55).
5. Whether to ask the author to attach the CSV (the reply is the coordinator's).
6. Report order at each count against other open reports was not examined.

## Notes

16 December 2026 (lane t1290, think-l9by): the description names think-1mx0 only as the triage lane that entered issue 1279; that bead is closed and this import never waited on it. What it waits on is the owner's decisions listed in the description (whether and how to import at this scale, credit, licences, the dataset versions to pin), and no bead or pull request stands in its way.
blocked_on: none
