---
type: is
id: is-01mb9r0z684yegktv6y2053qpt
title: "Import Joost de Winter: s(188) = 14 by a directional-selector table, and s(k^2 - 8) = k for every k >= 14 as a consequence, JoostdeWinter/square-packing 1b8f600, s188_proof (#1549)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2027-01-01T23:05:42.855Z
updated_at: 2027-01-01T23:05:42.855Z
---
Joost de Winter's report that s(188) = 14: 188 unit squares do not fit in a square of side below 14, by a directional-selector table of 8,995 rows (total weight 187.732904 rounded up, every tilted unit square in the 14 x 14 board claiming at least 0.998579572, so 188 squares would claim at least 187.732959), with the 14 x 14 grid less eight cells as the upper bound; and, as a consequence the issue states from this case and ten other reports, s(k^2 - 8) = k for every k >= 14.

Issue: https://github.com/jlevy/squares/issues/1549, opened 22:24:40Z on 1 January 2027. Source, as the issue pins it: https://github.com/JoostdeWinter/square-packing at commit 1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa, folder s188_proof (MIT by the folder's LICENSE); the head by git ls-remote at 23:04Z. The argument and the checking program are those of s58_proof (PROOF.md and verify.cpp, whose blobs are unchanged from the commit c1e86ec that the packet de-winter-s58-s93-s217-selectors-2026-12-28 retains); only data188.txt and tree188.bin are new. Read from a blobless clone without a checkout; nothing built or run, everything stated and not checked.

Main at f2d21db0b5 holds s(188) > 139523/10000 = 13.9523 (T-457, issue 1351, V3/C3) in both lower lanes of the case record and the grid's 14 above, reported and verified; T-550 (issue 1461, V0/C0) covers 188 and its source states 13.96228 there, the figure the issue gives as the earlier bound. The other cases the family statement names: 217 (T-578, V0/C0), 248 (T-531, V0/C0), 281 and 316 (T-547, V0/C0), 353, 392 and 433 (T-546, V0/C0), 476 (T-541, V3/C2), 521 (T-542, V3/C2; T-545, a formalization, V0/C0) and every k >= 24 (T-540, V3/C2).

Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. Entered in result-requests.yaml at triage pending by a records lane, read-only. The stage 4 review runs separately. Open for the owner, not decided here: whether s(188) = 14 is registered before the review returns, the class and the rung; whether the family statement for k >= 14 is an entry of its own or a sentence on existing entries; and the credit (the issue: "The work was done by Claude Opus 5.6. Directional selectors were developed further by Hakan Karakuş (#1333) and Poojan Vachharajani (#1444), and the README credits them.").
