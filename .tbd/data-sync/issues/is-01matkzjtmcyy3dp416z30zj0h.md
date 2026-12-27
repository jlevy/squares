---
type: is
id: is-01matkzjtmcyy3dp416z30zj0h
title: "Import Joost de Winter's pointer: public Kaggle packings by others at 414, 644, 806 and 871, goodpjw2008's Union Register versions 293 and 296 (#1460)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-q-1227
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:06:26.644Z
updated_at: 2026-12-27T02:25:02.810Z
started_at: 2026-12-27T02:06:30.199Z
---
Issue #1460 (JoostdeWinter, 09:53:40Z on 26 December 2026) points to public packings by other people at 414, 644, 806 and 871, in submission.csv of goodpjw2008's Squares in Squares Union and Register Packings on Kaggle (CC BY 4.0), version 293 for 414, 806 and 871 and version 296 for 644, each stated as below the SquareMath value of 26 December 2026 and below the side of an open issue (#1422, #1395, #1369, #1432). No credit is requested. Stage 1 (triage) by lane-q-1227 under think-sy2r (coord-1225, the intake pass of 27 December 2026). #1432 is carried by draft PR jlevy/squares#1437 and is not touched here. Import bead and answer bead.

## Notes

2026-12-27 (lane-q-1227, under think-sy2r): stage 1 of jlevy/squares#1460 is entered in packing/campaign/result-requests.yaml with triage pending, in the form of the pointers #1362 and #1422, on local branch lane-q-1227 at 8bba7d53c7 (not pushed), with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-q-1227-triage-1458-1460.yaml, which needs the coordinator's compare_paper_renders measurement. One result, public-packings-414-644-806-871, queued on this bead. Pin: the Kaggle API answered anonymously at 02:05Z on 27 December; dataset goodpjw2008/squares-in-squares-union-register-packings, CC BY 4.0, at version 303 (last updated 2026-12-26T23:31:06Z). Version 293 zip: 7,922,981 bytes, SHA-256 f4b4c18b6b4218f00fc7eee69bf89c4f7c3f3dd952cda0369db17cd276e9860f (submission.csv 270f144e...4a5ef4, per_n.csv 5977ed09...8c274). Version 296 zip: 8,010,111 bytes, SHA-256 b4ddf02a97aef3dc869f2d80c62414cc5373927141b2bc26f8f2fecb1ba235b1 (submission.csv fc4b54d1...6f023e, per_n.csv 9cbb1b06...824). Downloaded as untrusted data to a scratch directory and read with the standard library under -I; nothing extracted, run or retained. per_n.csv's L_ours rounds up to each stated side; at version 296, 871 is already 5.36e-7 shorter than the version 293 figure the issue cites. Below the standing witnesses by 0.008798620785, 0.006099576068, 0.006878837694 and 0.001614401063; Göbel above all four. Against open entries: 644 is 0.000041456472 below #1395's (verified, PR 1396); 806 is 0.000461096975 below #1369's (verified, PR 1376); 414 against #1422 (no side held) and 871 against #1432 (not in this file; carried by draft PR jlevy/squares#1437 and not touched) by the issue's figures only. #1279 names 644, 806 and 871. No side computed from submission.csv; no packing checked.
Owner questions, as the entry's notes give them: whether and how a pointer to other people's public packings with no certificate enters the n = 325 to 1024 partition, with #1279 (think-224f), #1362 and #1422 (think-dil7); credit per author by per_n.csv's credit lines; the CC BY 4.0 licence and retention; which dataset version is pinned at each count (version 296 holds a shorter 871); the order against #1395, #1369, #1422, #1432 and the Kaggle scores; and whether the record makes the exact certificates itself.
Pricing: devtools.upper_bound_reports.kaggle_csv (the kaggle-csv adapter) reads each count's rows into a rational pose at its exact extent; the two exact routes then decide it over 995,837 pairs, minutes of CPU; a pose that overlaps when read exactly needs a certificate neither source offers. measure_identity reads the same rows. The four counts' rows are about 0.2 MB of the 53 MB of the two submission.csv files. This makes pinning and checking cheap once the owner answers how pointers enter the partition; not done here.
Draft acknowledgement for jlevy/squares#1460, rendered on 2026-12-27 by check_requests.draft(issue, load_register(positions=True), repository) from the lane-q-1227 tree at 08349a8b2e, whose 1460 entry is that of 8bba7d53c7 (`--draft` refuses off main). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- Public packings by other people in submission.csv of goodpjw2008's Squares in Squares Union and Register Packings (CC BY 4.0), version 293 at 414, 806 and 871 and version 296 at 644, with sides, rounded up, of 20.831865428315 at 414, 25.839971611117 at 644, 28.840751509037 at 806 and 29.925376623284 at 871, stated as below the SquareMath values of 26 December 2026 by 0.008799, 0.006100, 0.006879 and 0.001614, below the sides of #1422 at 414, #1395 at 644, #1369 at 806 and #1432 at 871 by 0.007217, 0.000041, 0.000461 and 0.000132, and within 0.000001 of the best Kaggle score at each: Triage is pending. The issue is a pointer to other people's packings and offers no certificate. The two dataset versions it names were fetched here, and their per_n.csv states the four sides in floating point; no packing has been checked and nothing is retained. Credit for each author by the dataset's credit lines, the licence and retention, which dataset version is pinned, how a pointer to other people's public packings enters the n = 325 to 1024 partition, and the order against #1395, #1369, #1422 and #1432 and the Kaggle scores are the owner's (think-4600).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---
