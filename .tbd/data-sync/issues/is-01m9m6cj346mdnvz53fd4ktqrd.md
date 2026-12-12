---
type: is
id: is-01m9m6cj346mdnvz53fd4ktqrd
title: "Import Joost de Winter: rational certificate for s(210) <= 14.971210632446, 2.977e-8 below T-370 (#1214)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-12T03:57:43.396Z
updated_at: 2026-12-12T05:07:39.301Z
---
Issue 1214 (account JoostdeWinter641, 2026-12-12T03:04:10Z; issue 1198 came from the same account, the earlier de Winter issues 1042, 1060, 1127, 1163, 1177 and 1185 from account JoostdeWinter, which owns the source; the confirmation asked for on 1198 has no answer, an open fact for the owner). Source JoostdeWinter/square-packing at 4336db053ee766f2c1e9a74cd157ffd6086234d4 (head of main, MIT, with Evan Daniel's MIT notice for two verifiers), folder n210, 25 files, added by that one commit (2026-12-12T03:02:07Z). n210/rational/n210.cert 98,786 bytes, SHA-256 36f5531767fd32936843854e651a72c6ecc9cf4ea8d78e0d0193c614f87db39e; n210/witnesses/n-210.yaml 151,779 bytes, 5840aec195fa8fe04e7c669d168a337722f687bfc44624e65e43d60d23896a55; n210/algebraic/n210.json 31,259 bytes, 4c93e9ab03996ed7cef5dd80fbe2fe7ae585ffe8271dc7503645fce6d6a52752. Claim: s(210) <= 14.971210632446 from an exact rational packing, 2.977e-8 below T-370 (the house, reported and verified bound), stated as a refinement of a known layout, not a new arrangement; a second, algebraic packing (201 equations of degree at most 5) is stated to lie slightly below the rational side. AI assistance GPT-6.3 Astra. Triage pending; stage 4 review in its own lane (r1214).

## Notes

## 2026-12-12 (blind stage-4 review, lane r1214)

- Review: draft PR 1216, branch claude/intake-2026-12-12-review-1214, head 1586ce4bd2 (hosted checks: 16 success, 41 skipped, none failed; local --records and --edit pass). Review `docs/project/reviews/review-2026-12-12-de-winter-1214-n210-upper.md`, packet `packing/resources/web/de-winter-1214-review-2026-12-12/`. Review only; nothing registered.
- Verdict: bound accepted. s(210) <= S decided in exact rationals by the clean-room checker of lane r1198 (frozen 11 Dec) with two readers frozen before any program of the folder n210 was opened: 210 exact unit squares, walls 0 negative / 0 zero / 840 positive, all 21,945 pairs strict by two methods, on rational/n210.cert and on witnesses/n-210.yaml, which are one packing in the same order. S = 9357006645278140658264704149020039524512279125526253246472620226915451424735649418484317568745267471 / (625 * 10^96); 14.971210632445025053223527 and 14.971210632446 are its ceilings at 24 and 12 places.
- Controls: 62/62 reused and 74/74 new self-tests; 102 control records on the subject, 78 as stated beforehand, 24 probes, none unexpected.
- Register facts (main 336d831e91): T-370 holds 14.9712106622156907 as reported and verified upper bound; exact gap 2.977066564445e-8. devtools.contraction_margin: T-370 margin 1.497e-67 (binding pair 169, 182), gain 1.99e59 margins, within_margin false; new certificate's own margin 1.597e-73. Receipt: out/contraction-n210-T370-vs-issue1214.json.
- Arrangement: T-370's arrangement refined, not new and not a re-certification. devtools.measure_identity pairs it one to one with T-370 under the identity (44 squares moved beyond 1e-3, one beyond 0.1: square 162 by 0.326; largest turn 2.87 degrees). Near contacts (< 1e-9): 508 here, 483 in T-370, 482 shared, 26 gained, 1 lost. Square 111 is axis-parallel here and turned 0.2476 degrees in T-370 (74 turned squares against 75). One to one with T-317 too; not with T-174, T-098, T-056.
- Shape of the certificate: padded, not solved to contact. No wall contact and no touching pair: clearance 1e-74 on all four walls, 503 pairs within a factor 2 of the least margin 1e-74. A regularization pass will find no exact contact.
- The issue's "earlier private certificate" is n210/inputs/previous.cert (sha256 5ae71272...): VALID by the same checker, side ceiling 14.971210662215689510765049, 1.187e-15 below T-370, T-370 with no square moved beyond 2.4e-4. Not claimed by the issue.
- Source checkers: replayed only. compare.py, verify_cert.py, verify_cert2.py (Evan Daniel's, byte-identical to the copies retained under evand-square-packing-2026-10-05), freecheck.py, verify_export.py, export.py all reproduce replay/. inputs/n210.yaml is this repository's W-known-best-n210 byte for byte. The algebraic packing (201 equations) was replayed, not examined; the bound does not rest on it.
- For the owner, undecided: (1) filing account JoostdeWinter641 again; the confirmation asked on 1198 has no answer on either issue; the folder README says "No issue has been filed through this search." while the issue body is its ISSUE.md verbatim. (2) Credit: the issue asks to keep T-370's credits and adds Alex Chilton's Kaggle packing as the start; the 210 record does not name Chilton and no Chilton file at 210 is retained. (3) Option D: refinement of T-370's arrangement, gain far beyond the margin. (4) Whether previous.cert is recorded. (5) Rungs: clean-room decision by a Claude agent on a certificate produced with GPT-6.3 Astra, so two system families. (6) Significance. (7) Retention: root MIT, Evan Daniel's MIT notice, two inputs are this repository's own files, GeiserX archive CC BY 4.0 by the README. The issue cites no side-only value.
- Cost: about 5 CPU-minutes of review compute.
- Page budget: the first head (c38370141c) failed the hosted overview job because the review's SYNOPSIS row, with the bound as mathematics in its title, put synopsis/the-program-at-a-glance.html at 750,022 bytes against the 750,000 ceiling (main: 748,651). The lane shortened the review's title (page now 748,972) and did not touch the ceiling. About 1,000 bytes remain: the import's rows may reach it (think-3d9e).
