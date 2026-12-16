---
type: is
id: is-01m9yxy89y1aa2nbmm1hwj64ta
title: "Import Joost de Winter: six upper bounds below the houses at n = 127, 232, 271, 304, 306 and 308, folder under325_dec16 at 15f6f77 (#1277)"
kind: task
status: open
priority: 2
version: 4
labels:
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T08:01:44.766Z
updated_at: 2026-12-16T10:03:07.488Z
---
Issue 1277 (account JoostdeWinter, opened 2026-12-16T07:10:05Z, no comments at triage): "Smaller certified upper bounds for n = 127, 232, 271, 304, 306 and 308". Source JoostdeWinter/square-packing at 15f6f778e136d1398b9eceb394fc1aceb8857836 (committed 2026-12-16T07:09:22Z, one commit past 56662d3), folder under325_dec16, 148 files, plus two lines of the root README.md; root LICENSE is MIT, the folder also carries Evan Daniel's MIT notice, this project's licence, and CC BY 4.0, CC BY-SA 4.0 and Apache-2.0 texts for inputs (credits/SOURCES.md). The head moved to 5a3ea6f (n = 735, 912, 973, 978) at 07:58:30Z; this bead does not cover that commit.

Claims, as the issue states them (12-place ceilings; nothing checked here): s(127) <= 11.798204264379, s(232) <= 15.758852775263, s(271) <= 16.945502780446, s(304) <= 17.920671785176, s(306) <= 17.962897893543, s(308) <= 17.993248956824, each stated to beat the house witness even after that witness is contracted to first contact. Files per count: certificates/N.cert ("n L" then x y t rows) and witnesses/nN.yaml (Witness/v2). SHA-256 (measured on the blobs at 15f6f77, equal to the folder's SHA256SUMS): 127.cert 90a25b8073c1adf6bb2ff1117c0a9acd298bd20e1dc8dba86554f53df0bfd3f0; 232.cert 8c346786a1e2b5f4a394b8d8479bad570812262273a6a0ca00a8a89f9d81a587; 271.cert 5640303ceedd49428284e1a20539fa4e6b392bea1a9d1e0beba8af00e36fa827; 304.cert b1947be06183b7f6193ef38b1489f1b226b11c47f518743497637d7510dcacfd; 306.cert bf1e3f6bbd60e7839ddc99bc241a43544f86f7c561949b13a3c187119903f81b; 308.cert 4fa59f3364e4b0afccfa3ae2153fc9f2e72f69a6449e3087ee1f54931a2bec40; n127.yaml 7f24d97326b7fec50ce51908c7e6667a130d6fad120cce31b0ec8a482a1151a6; n232.yaml cd3990e91188ef99c9d4041b32962c6c37131d523edc51bb9b725c537fa1d9d5; n271.yaml af7dd2136b924ce2310cdc1677fb0d54147871bdf2d3ab5ed0dd66f785772b9a; n304.yaml 60fb564912213511c0c47ad9c23e893d376388f475d4e76833c56d25876d95ba; n306.yaml ca9c547a16e21c27c0c7cbf54bbd14c1bce54079169252e3372e04367950157d; n308.yaml dec1bcf82c8345b5b7a70ba677179d5b599a492ea91657e9340db43984bbe3be.

Record facts at main 22987ee03e: the six files under priorcheck/ are byte-identical (same Git blob) to packing/witnesses/known-best/n-127, 232, 271, 304, 306 and 308.yaml, and the issue's "current bound" column is their sides. Register entries carrying those sides: 127 T-330 (T-369 enclosure), 232 T-340 (T-307), 271 T-406, 304 T-273 with T-369, 306 T-408, 308 T-409. T-415 (304) and T-416 (308) are side polynomials of earlier packings. Open work at 127 in think-zqot.

Triage pending (entered in result-requests.yaml by lane t1277, bead think-1clz). Stage 4 blind review runs in its own lane, think-592o. Nothing is retained, replayed, verified or registered by the triage.

Open, for the owner or the import, not decided here:
1. Credit. The issue says "GPT-6.3 Astra did the work" and asks to keep the listed earlier credits; the folder's REVIEW.md and credits/SOURCES.md propose the credit "GPT 6.3 Astra" for the search, rearrangements and certificates. Who is credited, and how the model is named, is the owner's.
2. Kind per count: new arrangement, refinement, or re-certification (option D, think-b0w5: measured on exact sides with devtools.contraction_margin against the predecessor at first contact). The issue asserts first-contact gains at all six; 306's stated gain is 6.7e-8. Not measured here.
3. Kaggle priority. The issue says its sides at 127, 232 and 308 match unpublished Kaggle team scores (prapproved, Nevska, P = NP) to within 3e-14, and that teams report smaller sides at 271, 304 and 306 with no public coordinates. Whether and how the record notes this.
4. Retention and licence: inputs under CC BY-SA 4.0 (prvsiyan's compilation, the 303 donor patch at 304), CC BY 4.0 and Apache-2.0; Kaggle-derived material; what a packet may retain.
5. Report order: whether any other open report states an upper bound at these six counts (several-reports-at-one-count ledger) was not examined.
6. Significance, rungs, and adoption as house (regularization owed with any adoption) are the import's.

## Notes

## 2026-12-16 (triage, lane t1277)

- Author's comment of 08:04:11Z (issuecomment-7763547129), read into the entry (read_through moved): the 304 packing ties one samanyu1808 published on Kaggle on 15 December (notebook sis-submit v2, 18:11 UTC, side 17.920671785993; listed in goodpjw2008's Union and Register dataset from version 179, 18:59 UTC); this request's side is shorter by about 8e-10; he asks to credit 304 to samanyu1808 and remove it from the request. 127, 232, 271 and 308 stand; he offers to drop 306 (gain 6.7e-8) "if that is simpler".
- Source head 3304698 (08:08:02Z) deletes the 304 certificate, witness, method folder and rows from under325_dec16 (127 files remain); the five other certificates and witnesses are unchanged from 15f6f77, which still holds the 304 files. The same two later commits add n735_n912_n978/, owned by think-8f45.
- Added to the open questions, undecided: (7) 304: whether anything is recorded, for whom (the author's 8e-10 refinement, samanyu1808's public packing, or neither), and from which source; samanyu1808's Kaggle files were not fetched. (8) 306: keep or drop, given the author leaves it to the project and option D's measure is not yet taken.
- The entry keeps all six result keys queued under this bead; the keys for 304 and 306 say what the comment asks. Issue labelled `intake`; no case label exists for these counts.

## 2026-12-16 (records pass, lane rec1216)

the sweep read this bead's description as a wait on think-1clz, the triage lane, which closed when pull request 1280 merged. The triage entry is on main. The stage 4 review of issue 1277 is also on main (pull request 1282, docs/project/reviews/review-2026-12-16-de-winter-1277-six-upper-bounds.md): all six witnesses at 15f6f778 accepted by two exact routes, each side below the register's verified bound and below the standing house at first contact. Nothing is retained or registered yet. Open for the project owner, from that review: the dispositions at 304 and 306, credit at 304, 306 and 308 and for the finder, the CC BY-SA 4.0 statement on the 304 layout, and registration and significance. The import itself has no bead or pull request in its way.
blocked_on: none
