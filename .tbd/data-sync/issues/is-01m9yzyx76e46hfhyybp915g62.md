---
type: is
id: is-01m9yzyx76e46hfhyybp915g62
title: "Import Joost de Winter: light refinements of public Kaggle layouts at n = 805, 911 and 980 (28.829178404440, 30.661201381834, 31.770534967040), attachment not on the issue (#1281)"
kind: task
status: open
priority: 2
version: 6
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T08:37:03.334Z
updated_at: 2026-12-30T00:30:54.565Z
---
Issue 1281 (account JoostdeWinter, opened 2026-12-16T08:23:30Z, no comments at triage): "Pointer: public Kaggle packings beat the current SquareMath bounds at 183 counts, with light refinements at 805, 911 and 980". Found by the sweep of lane t1278 (think-1mx0) at about 08:40Z; it was not in that lane's brief. Entered in result-requests.yaml with triage pending. Nothing fetched, checked or run.

What the issue states (the author's statement, none measured here): the title repeats issue 1279's, but the body reports only three "light refinements, no credit requested" of public layouts, as Witness/v2 files with an exact standard-library checker (check.py) in an attachment three-refinements.zip, stated SHA-256 afacc03b2d90239d2ec65b76843f517e72605d28088318d18247893219e698c0:
- 805: SquareMath 28.835944354344, best public side 28.829189665147, refinement 28.829178404440 (below SquareMath by 0.006765949904); Kaggle best of 15 December 28.828932263392 (Tyler Vigen), shorter by 0.000246.
- 911: SquareMath 30.670390516856, best public 30.661218524283, refinement 30.661201381834 (below by 0.009189135022); Kaggle best 30.660912561523 (Cats and boxes), shorter by 0.000289.
- 980: SquareMath 31.770537093938, best public 31.770537094002, refinement 31.770534967040 (below by 0.000002126898); Kaggle best 31.770534967777 (Cats and boxes), longer by 7e-10.
It says nearly all the gain at 805 and 911 comes from the public layouts, that Kaggle teams report shorter sides there without public coordinates, that 980 ties the best Kaggle score, and that all credit belongs to the original authors "as listed in the per-count credits of goodpjw2008's dataset".

Attachment: the issue body as the API returns it (markdown and rendered HTML, read about 08:45Z) holds no link at all, so three-refinements.zip could not be fetched and its SHA-256 was not measured. The source repository JoostdeWinter/square-packing at 52aabe5 has no folder for these three counts.

Relation to issue 1279 (think-224f): 805 and 911 are in its list of 183; 980 is not (the public side there is stated 6.4e-11 above SquareMath).

Open, for the owner or the import, not decided here: whether these three ride with issue 1279's import or with the 1271-style batch (think-31o1); credit per count (the reporter asks none; the per-count credits are in a Kaggle file not read); kind per count (the author calls them light refinements; option D's measure against the predecessor at first contact is not taken, and at 980 the predecessor would be the standing packing, at 805 and 911 a public layout not yet in the record); licence and retention of Kaggle-derived layouts; whether to ask the author for the attachment; report order at these counts.

## Notes

2026-12-16 (lane-t1309, think-00q5): the author's comment on issue 1281 of 20:26:29Z (issuecomment-7784677023) is read into the entry as a note, read_through moved; no result key added. It is an update pointer, "no credit requested", to other people's public Kaggle layouts below the SquareMath values at 17 counts: 804 (new, in no list of issues 1271, 1278, 1279 or 1281) and 16 counts already in issue 1279's list of 183 where the public side improved (401, 461, 577, 603, 627, 647, 696, 748, 749, 751, 754, 866, 871, 965, 973, 984). Sources as named: goodpjw2008 dataset v191 (8 counts), Alex Chilton dataset v195 (4), seddiktrk dataset v14, "adaptation of prvsiyan, CC BY-SA 4.0" (749), and an avazaku Kaggle notebook (754, 804, 866, 871); the last two are sources no entry named before. Sides and decreases are in the entry's note. Nothing fetched, no side compared with main. For the owner, not decided: whether these 17 pointers ride with issue 1279's import (think-224f) or this bead, credit per count, licences, versions to pin.

2026-12-29 (coord-1225, from lane AY, lane-ay-1229, not yet on main; held for slice 3 until results.html is lightened, think-onf6):

2026-12-29 (lane-ay-1229, think-hcun): #1281's three counts are registered as T-597
(V3/C3) under A2. 805 and 911 come from SquareMath-1281-805-911-980.zip and 980 from
three-refinements.2.zip, the smaller side at each count, as the review and its Pass 2
addendum decided.
At 911 T-561 holds a shorter side, so T-597 is superseded there.
The per-count credits are stated as goodpjw2008's per_n.csv, as the author gives them.
Kind per count is not decided here.
The review's receipts and Route 2 program are outside Git, so T-597 names only
V-sqpack-verify as a verifier and the review's Controls table as its control record.
The requests entry is recorded closed.

2026-12-29 (coord-1225, lane BG, lane-bc-1229 63f7ef1738, slice 3, not yet on main): #1281's entry stays open with blocked: owner-decision naming the kind of each of T-597's three results (this bead), in place of lane AY's recorded close; the label blocked:owner-decision goes on #1281 after slice 3 merges. The reply draft (ay-reply-1281.md) says the issue stays open for that decision.

2026-12-29 (coord-1225): #1281's entry: after review G of PR 1504 (G1), lane BH (f9c6cb745a) widened the block from the kind alone to every question still open here: the kind of each of the three results, the per-count credit strings (T-597 gives them as goodpjw2008's per_n.csv), the licence and retention of the Kaggle-derived layouts (the author says they keep their original terms) and report order at the three counts. The earlier note that the block names the kind is superseded. The reply draft (ay-reply-1281.md) lists the same.

2026-12-30 (coord-1225): correction to the note above. Review H of PR 1504 (H3) found the widened block still left out one question this bead holds: whether the 17 public-layout pointers of 16 December (comment 7784677023) ride with #1279's import (think-224f) or with #1281. The block now names it too (e51bdda57d), so it names every question open here: the kinds, the per-count credit strings, the licence and retention of the layouts, report order, and the 17 pointers.
