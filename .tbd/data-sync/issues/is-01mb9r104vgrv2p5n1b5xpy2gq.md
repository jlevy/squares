---
type: is
id: is-01mb9r104vgrv2p5n1b5xpy2gq
title: "Import Joost de Winter: 15 raised lower bounds at n = 37, 39, 50, 51, 65 to 70 and 82 to 86 by selector tables on boards of side a multiple of 1/1024, JoostdeWinter/square-packing 1b8f600, lower_bounds_jan01 (#1550)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2027-01-01T23:05:43.835Z
updated_at: 2027-01-01T23:05:43.835Z
---
Joost de Winter's report of 15 raised lower bounds, each an exact fraction with denominator 1024: s(37) >= 6688/1024, s(39) >= 6840/1024, s(50) >= 7656/1024, s(51) >= 7740/1024, s(65) >= 8648/1024, s(66) >= 8712/1024, s(67) >= 8780/1024, s(68) >= 8836/1024, s(69) >= 8904/1024, s(70) >= 8960/1024, s(82) >= 9632/1024, s(83) >= 9700/1024, s(84) >= 9752/1024, s(85) >= 9808/1024 and s(86) >= 9864/1024, by directional-selector tables on boards whose side is not a whole number.

Issue: https://github.com/jlevy/squares/issues/1550, opened 22:24:58Z on 1 January 2027. Source, as the issue pins it: https://github.com/JoostdeWinter/square-packing at commit 1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa, folder lower_bounds_jan01 (MIT by the folder's LICENSE); the head by git ls-remote at 23:04Z. Its verify.cpp is the program of s58_proof with three changes the README lists (the side a fraction with denominator 1024, starting boxes that follow the table's lines more closely, and the unit of the sums 2^-50 in place of 2^-52): 37 lines added and 26 removed against the verify.cpp that the packet de-winter-s58-s93-s217-selectors-2026-12-28 retains. Read from a blobless clone without a checkout; nothing built or run, everything stated and not checked.

Main at f2d21db0b5 holds T-440's strict bound (issue 1325, V3/C3) in both lower lanes at all 15 counts; each claim exceeds it, by 0.0158256141 at 39 to 0.0389669855 at 50, and is below the verified upper bound. The one other open report at any of the counts is issue 1513's s(50) > 7.45, queued and below this issue's 7.4765625.

Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. Entered in result-requests.yaml at triage pending by a records lane, read-only. The stage 4 review runs separately. Open for the owner, not decided here: whether the bounds are registered before the review returns, the class and the rung; report order at 50 against issue 1513; and the credit (the issue: "The work was done by Claude Opus 5.6. Manish Goregaokar used tables of this kind for sides that are not whole numbers, for 55 and 57 squares (#1526, #1537).").
