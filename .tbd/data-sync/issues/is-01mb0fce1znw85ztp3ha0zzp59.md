---
type: is
id: is-01mb0fce1znw85ztp3ha0zzp59
title: "Import de Winter: s(891) = 30 and s(1671) = 41 by cell-and-segment weight tables (#1496)"
kind: task
status: closed
priority: 1
version: 7
delegate: lane-ar-1229
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T08:41:31.455Z
updated_at: 2026-12-29T16:04:50.753Z
started_at: 2026-12-29T08:41:37.411Z
closed_at: 2026-12-29T16:04:50.753Z
close_reason: "Import of #1496 done: T-586 and T-587 registered at V0/C0 (PR 1499, merged 6cc935fb86), the final reply posted and #1496 closed at 13:58:59Z, and its record merged with PR 1502 (695291a0c0). Validation stays with think-6uza and think-6y7b."
resolution: null
duplicate_of: null
---
Stages 1 to 6 of packing/campaign/result-import.md for jlevy/squares#1496 (JoostdeWinter, 2026-12-29T07:36:07Z): retain and pin JoostdeWinter/square-packing s891_s1671_proof at a commit, triage, enter the requests record, and register s(891) = 30 and s(1671) = 41 as reported at V0/C0 under owner decision A3, following #1490 (T-579, think-6y7b). Open the review and replay bead. No source program is run; no CPU-hour replay. Coordinator: coord-1225 (think-sy2r).

## Notes

## Stage 1: triage (lane-ar-1229, 29 December 2026)

1. Issue #1496 (JoostdeWinter, 07:36:07Z, label intake, no comment when read at 08:45Z and 09:03Z). It reports s(891) = 30 and s(1671) = 41 by two cell-and-segment weight tables, with s(k^2 - 9) = k for k >= 30 and s(k^2 - 10) = k for k >= 41 derived with #1490 and asa.jp. It links tree/main/s891_s1671_proof and names no commit.
2. Pin: JoostdeWinter/square-packing 1dd41886ad8a6249396958e79bc7ecb7f724f611, committed 07:33:53Z on 29 December, tree bddbe8bc, the head by git ls-remote at 08:46:14Z. It is the only commit that touches s891_s1671_proof/ (33 files) and also adds 2 lines to the root README.md. Read by anonymous git: the REST API answers 403 for that repository in this session, and add_repo gave read access only.
3. Checks, by code written here and run with -I on the retained files; none of the source's programs was run.
   - SHA256SUMS: 31 of 31 lines pass.
   - checks/mass.py: side 30 has mass 61227824286507/68719476736 = 890.982108635 (891 minus 1229485269/68719476736). Side 41 has 344487905059219/206158430208 = 1670.986263873 (1671 minus 2831818349/206158430208). The closed form equals the full-board rebuild. #1490's table.txt is the control, at T-579's mass. Five altered tables are refused on each of the three tables.
   - checks/transcripts.py: the 11 logs agree with the README and the Proof.pdf page-5 totals.
   - checks/checker_diffs.py: verify.c differs from verify31.c by 370 changed lines (95 removed, 275 added), and from asa.jp's squares-k2-minus-8 c393827 by 548. upstream/verify_exact.c is squares-k2-minus-10 8c7ba69 exact/verify_exact.c, byte for byte. k2m9 to verify31.c gives 307 changed lines, which reproduces #1490's figure.
4. Register map: at 891 the record holds T-543's s(891) > 29.954990 (V3/C2), the strongest bound there; T-458, T-462, T-550 and T-584 hold weaker ones. At 1671 no scope held anything; T-543's second general bound gives s(1671) > 40.955177 and T-584 gives >= 40.938978. Counts above 1024 are registered under D1 on think-f2io (T-442, T-443, T-548, T-555), so 1671 needed no stop.
5. Transfer laws:
   - G-006 gives s(n) = 30 for 891..900 and s(n) = 41 for 1671..1681.
   - G-007's border step takes the values down only to s(834) = 29 (held by T-442 and T-443, V3/C3) and s(1592) = 40 (held by T-540, k = 40, V3/C2).
   - Upward it gives s(952) <= 31 and s(1754) <= 42, which the grid already gives. Nothing new.
6. Price: by the source's receipts, 512.33 + 1,656.73 CPU-s on the AVX-512 path and 785.02 + 2,309.17 on the scalar path. That is 0.60 CPU-h for one path and 1.46 for both. No compute cap is set for this pass.
7. Disposition: register both at V0/C0 under A3, after T-579. Validation is on think-6uza.

## Stages 2 and 3 (branch lane-ar-1229, from main dcbc2b22db; not pushed)

- 918f240ec5 retain: packet de-winter-s891-s1671-exact-2026-12-29, PACKET_MATCHES_ITS_CONTRACT. It retains 27 files (3,889,134 bytes) and pins Proof.pdf by digest. LICENSE, CORE-PROOF.md, LICENSE-asa.txt and replay.cmd are pinned as identical to the s952 packet's copies. Also in this commit: the bibliography key '[de Winter s891 s1671 exact 2026-12-29]' with 3 census spans (unresolved), requests entry #1496 at triage pending, the watch read through 1dd4188, and a no-public-change record (all four papers byte-identical).
- 5f87cc30d6 register: T-586 (s(891) = 30, V0/C0, S5) and T-587 (s(1671) = 41, V0/C0, S4), two evidence entries, one coverage entry, #1496 at triage done, regenerated views. Its no-public-change record covers the explainer's register count moving from 585 to 587; the other three papers are byte-identical.
- 397f11dd14: the re-pin of DATA_REVISION to 5f87cc30; release_pin --check passes.
- Validation: packing-validate --records is green but for one step, "documentation and release impact agree". In that step render_changelog fails on six News items owed on main for PR 1495 (T-576 to T-580 at S5, T-585 at S4). That debt is the pass's stage 7 follow-up; this branch does not settle it. T-586 and T-587 are reported as owed after the merge.
- pytest: 832 passed and 74 skipped over the eleven register, request and status files. The site set had 695 passed, 100 skipped and 3 failed. All three failures are results.html at 1,955,316 bytes against its 1,950,000 budget: main is 1,949,553 at 585 results, and RESULTS_ROOM_THROUGH is 583.

## Results page budget, settled at coord-1225's request

- e365cec4e9 site: the results.html ceiling moves from 1,950,000 to 2,000,000 (HARD_HTML_LIMIT) as a measured choice under think-k8vt's intake step. It is changed in tests/test_overview.py PAGE_CEILINGS and devtools/site_urls.py PAGE_BUDGET_EXCEPTIONS, both with a dated clause, and RESULTS_ROOM_THROUGH moves from 583 to 596.
- Measured: 1,955,316 bytes at 587 results, P90 row 4,761. T-586's and T-587's rows (2,878 and 2,885 bytes) are the whole 5,763-byte difference from main's 1,949,553, so the seven-day term is 0. That leaves 44,684 bytes, 9 rows, with 1,835 to spare; projected 1,998,165.
- No-public-change record 2026-12-29-lane-ar-1229-results-page-ceiling: all four papers byte-identical. release_pin --check still passes on 5f87cc30d68e.
- Tests: tests/test_overview.py, tests/test_site_urls.py and the result-page budget test, 542 passed. The three that failed before pass now.
- The lightening is think-onf6.

## Open for the coordinator or owner

- News for PR 1495 (six items) is carried by PR 1497. Merge main into this branch after PR 1497 merges; until then this branch's records tier fails one step.
- The S5 and S4 scores are drafted, and so are the News entry and the announcement for the PR description.
- think-6y7b: T-586 and T-587 were added to its W7 consumers as a note. The bead stays claimed by lane-am-1229.
- The reply is drafted at pass-1229/ack-1496.md, not posted. After the merge, regenerate it with check_requests --draft 1496 and compare.
