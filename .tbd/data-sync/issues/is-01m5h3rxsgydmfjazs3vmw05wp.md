---
type: is
id: is-01m5h3rxsgydmfjazs3vmw05wp
title: "Import Mishapolk: 122 upper bounds at 105–1568, incl. 105 and 204 in the corpus (#719)"
kind: task
status: open
priority: 1
version: 27
delegate: null
labels:
  - result-import
dependencies: []
child_order_hints:
  - is-01m5h5w2snqz3h2g480xs069kb
  - is-01m5h5w3jq53jn76r07a24jpyx
hold: blocked
hold_until: null
created_at: 2026-10-22T06:11:32.271Z
updated_at: 2026-12-25T06:42:04.032Z
started_at: 2026-10-22T06:11:33.610Z
---
Issue #719 (https://github.com/jlevy/squares/issues/719), opened 2026-10-22T05:30:47Z by Mishapolk (Mikhail Polk; repository Mishapolk/square-packing-records): 122 claimed strict improvements at N in [105, 1568], two in the case corpus (105: 5.18e-12 below the catalogue witness; 204: 1.006e-8 below T-225, the house since #718), 112 beyond the horizon at or below 1024, 8 above 1024 (1061-1568; owner decision D1, think-f2io). Many margins are ~1e-12 (likely re-solves of existing arrangements); several are 1e-4 to 2e-3 (447, 553, 601, 652, 701). Stage 0 owner; stage 1 triage (read-only, priced) first.
blocked_on: none

## Notes

2026-10-22 c-triage-719 (stage 1 triage, read-only, against main 7359fa8b6 and PR #720
at 5286f1b69). The full working files are in the coordinator's scratchpad, triage-719/:
claim-map.md, in-corpus.md, price.md, policy.md and acknowledgement.md, with the data and
scripts beside them.

## Claim Map

**Source.**
- Mishapolk/square-packing-records@12fc46678fa8eefa3f156ff37dfffd84c8f3a580 is public and
  an ancestor of main. The head dc440a88 adds only ISSUE_SUBMISSION_122.md, which equals
  the issue body.
- There is no licence, so custody is derived-only, as for #470, #573 and #593.
- The repository is watched, so its certificates are reports from their first commit:
  1851c2c (2026-10-22T05:29:48Z) for 121 of the 122, and 12fc466 (06:05:07Z) for 447.

**The issue's three versions.**
- 05:30:47Z: 221 counts to 4035, pinned at 1851c2c, credit "Mikhail Polk".
- 05:35:31Z: the same, credit "Mykhailo Polkovskyi".
- 06:05:31Z: 122 counts. 101 withdrawn, and 366 and 447 added. Credit "Mikhail Polk".

**Reconciliation.**
- All 122 SHA-256 digests match, and every header's n is its row.
- Every 16-place print is the binary64 of the exact header side; 76 of them fall below
  it. Compare and record exact sides, rounded up.
- The files are 11.41 MB checked out and 2.23 MB gzipped.

**Verdicts, exact.** Each side was held to every earlier report: main's rows, #720's rows,
every .cert blob and index bound in the Couzo, Daniel and de Winter histories before
1851c2c, and every claim in the committed ledgers.

| Verdict | Rows | Counts |
| --- | ---: | --- |
| New, in the corpus | 2 | 105 (5.183438442e-12 below T-174), 204 (1.006359727e-8 below T-225) |
| New, 325 to 1024 | 111 | All others at or below 1024 except 366 |
| New, above 1024 (D1, think-f2io) | 8 | 1061 to 1568: below #666 and Couzo's 5a299b4 (#715) at all eight |
| Not new | 1 | 366: Couzo 4e4c8ce best/n366.cert (15 October) is 8.19e-2 below, as for #624 |

- 120 of the 121 differ from the least earlier side at 12 places. At 631, #719 is
  2.73e-13 below Couzo's 4e4c8ce and 5a299b4 certificates, and all three print the same
  12 places.
- All 121 are below Göbel's constructions (#613).
- **Supersessions on main:** 42 of #686's rows, 42 of 487b058's, 16 of #715's, 7 of
  #678's, 3 of couzo-certificates-2026-10-14's and 1 of the 8 October reports. If #720
  merges first, #670's rows at 370, 452 and 536 instead.
- **Earlier publications no row yet holds** are the nearest earlier side at 61 rows, and
  the ledger must transcribe them:
  - 4e4c8ce (think-yfoo): 18 counts, and 105.
  - 5a299b4's held re-certifications (think-fwa9): 19 counts.
  - 5a299b4 certificates no issue claims and no packet retains: 372, 409, 450, 453, 649,
    743, 810, 812, 933, 934, 990, 991 and 997. Each is below main's row by 1.1e-12 to
    6.2e-10, so each is an import of its own, with no bead yet: the sweep's "needs an
    owner" item for franciscouzo/square-packing.
  - 23aff0c root files at 370, 452 and 536.
- **Identity, sampled** (identity-sample.json; decides nothing):
  - Rows under 1e-9 re-certify the earlier packing. At 410, 535 and 631 the pairing is
    one to one, with the largest move about 2e-6.
  - Rows at about 1e-3 and more are mostly different arrangements: 447, 601, 652, 701,
    928, 932, 933, 991, 994, 996, 1061, 1128 and 1568.
- **105 and 204** (in-corpus.md):
  - 105: T-174's arrangement re-solved. One to one, largest move 0.049, turns up to 2.4°.
  - 204: the T-223/T-225 arrangement re-solved, with one square re-oriented 25.6°. Six
    squares moved more than 0.1. It does not pair with his own 13 and 14 October 204.
  - Both pass both maintained exact routes, with 6/6 controls refused, in a triage
    measurement.
  - Proposed: one register entry at V0/C0, pending adoption at both counts, with two
    `regularizations` items (of T-174 and of T-225, identity measured). Draft S2.
  - Adoption lapses 105's grid-slack view and SETTLED[204], and supersedes think-13e9's
    view, which lies 1.0055e-8 above #719 at 204.
- **Unrequested in the release.** LEGAL_VICTORIES.jsonl lists 451 counts.
  - Ten withdrawn rows are still new: 411, 451, 494, 495, 539, 540, 583, 587, 632 and 683,
    by 9.3e-13 to 1.14e-11. Ask the author.
  - Sub-print in-corpus files at 17 counts sit 1.1e-70 to 1.8e-19 below the house. Put
    them to the owner with think-fwa9; by default import none.
  - Three files fail both routes: n-133_breakthrough, n266_fresh and n275. No result; tell
    the author.
  - n204.cert, unclaimed, is 1.48e-11 below the claimed n-204.cert and valid. Ask.

## Price (price.md)

- **105 and 204.**
  - Replay of record: about 1 CPU-min (4.2 CPU-s filtered with controls, measured;
    all-pairs 24 to 59 CPU-s).
  - Review: one tbd-strong-max lane.
  - Adoption with both strong generators: 10 to 50 CPU-min.
- **111 rows at or below 1024.** About 26 CPU-min with six controls each (3 positives
  only), measured at 330, 447, 652 and 997 and modelled as 0.0215·n CPU-s. All-pairs at
  447, 652 and 997: 12 to 31 CPU-min.
- **8 rows above 1024.** About 4.4 CPU-min, measured at 1061 and 1568.
- All of it fits in minutes, so no validation bead is needed for what the issue asks. The
  optional full all-pairs (8 to 20 CPU-h) is recommended to be skipped.
- OR-18: 2.2 MB of derived facts in Git, and no data release.

**Proposed pull requests.**
- **PR-1, records(#719), stages 1 to 3.** Stacked on #720 (github-stacked-prs granted),
  which provides devtools.beyond_horizon_replay (#719 becomes a Release declaration), or
  after #720 merges. It carries:
  - the packet mishapolk-issue719-2026-10-22 and a ledger directory;
  - replays V-A and V-B;
  - the 111 rows and the 105/204 entry;
  - the requests record entry.
- **PR-2, stage 4 at 105 and 204.** Review, V3/C3, adoption and regularization; close
  think-13e9.
- **PR-3, on D1 = A.** The eight rows above 1024, with #666's and #715's.

## Owner and Author Questions

- **Owner.**
  - D1 (think-f2io) now also covers #719's 8 rows.
  - The in-corpus sub-print files (P4b) join think-fwa9's question.
  - If the owner sets a print floor for refinements, 631 falls under it (P1). Otherwise the
    rows carry 16 places.
- **Author** (acknowledgement.md):
  - the credit name: the record uses Mykhailo Polkovskyi, and the issue says Mikhail Polk;
  - per-row lineage, and the re-oriented square at 204;
  - the ten withdrawn rows;
  - n204.cert or n-204.cert;
  - the sub-print files;
  - a licence.

**Proposed child beads.**
1. "Validate Mishapolk #719 at 105 and 204: stage 4 replay and review, then adopt and
   regularize", labelled validation and result-import, with stage 4's block:
   - Claim: s(105) <= 674331486483935962030285457609/62500000000000000000000000000 and
     s(204) <= 882663895519250432/59604644775390625, Mishapolk/square-packing-records@12fc4667
     certificates/n-105.cert and n-204.cert; sqpack.verify and
     check_rational_witness_independent.
   - Run: filtered two-route replay with six controls, the all-pairs kernel's three jobs,
     two mutated certificates refused; the tbd-strong-max review; select_houses,
     adopt_houses, both strong generators at 105 and 204.
   - Cost: about 1 CPU-min of replay (measured), plus 10 to 50 CPU-min of regularization
     (receipts' 5 to 25 CPU-min a count).
   - Budget status: runnable; minutes.
   - Depends on: PR-1 registering the entry.
   - Done when: the entry is at V3/C3 with the review mapped; 105 and 204 are adopted and
     decided by both generators; think-13e9 is closed as superseded.
   - Machine note: shares the host at nice.
2. "Import Mishapolk #719: eight rows above 1024 (D1)", with blocked_on: think-f2io.
3. Under think-cyal or think-yfoo, not #719's: "Import Couzo's 5a299b4 certificates at 13
   counts no issue claims" (372, 409, 450, 453, 649, 743, 810, 812, 933, 934, 990, 991 and
   997).

<!-- Coordinator: blocked_on below is none because PR-1 can stack on #720 under the
github-stacked-prs grant. If you choose to wait for #720 to merge instead, replace it
with `blocked_on: jlevy/squares#720`. The rows above 1024 wait on think-f2io in child bead
2, not here. -->

2026-10-22 coord-intake-1021b: deferred from #720 review B (https://github.com/jlevy/squares/pull/720#issuecomment-6335921422) to this import, which is where they bite: B1 (Medium) beyond_horizon_replay.coverage_problems (:826-830) still requires each planned row to match exactly, including the 8 current #670 rows; #719 prints below #670 at 370, 452 and 536, so this import will fail --records with "the register's row is not the plan's": make coverage_problems accept a successor outside the walk (consistent with chain_problems), with a test. B2 (Low) the register notes for #678 and #715 (source-coverage.yaml:6127-6129, :7612-7616) still give the old supersession counts (57 + 2, 29; now 11 + 0 and 21): this import rewrites those sources' dated sentences; correct them then. B4 (suggestion) chain_problems prints "names X, not X" when the successor is right but the disposition is wrong: clarify the message.

2026-10-22 08:30 coord-intake-1021b: #720 merged (0281e7763). This import's records PR also carries the record edits for the four replies posted after #720 (scratchpad replies/0122d.md: apply0122d.py and the new comments.yaml beside upper-bounds-backlog-20261022). It waits on the snapshot prune PR (think-t1lk child) landing first.

2026-10-22 09:50 c-lane-719-import (WIP): branch claude/intake-2026-10-22 pushed at 650184e26 (not yet merged with main d660905ec, #578): b93126ed8 the replies after #720 and comments.yaml; 5e272e29b the packet mishapolk-issue719-2026-10-22 (derived facts, filtered replay 112/112 verified, 672 controls refused) and beyond_horizon_replay's fifth Release, walks, awaiting reports, B1 and B4; 405adf21f the ledger upper-bounds-issue719-20261022 (121 recorded, 366 not); f2f5cfac2 certify 105/204 and the all-pairs sample; 650184e26 111 rows, T-229 at 105 and 204 (V0/C0, regularizations of T-174 and T-225, measured), B2, the #719 requests entry. Next: check --replay (running), merge origin/main (#578, site v0.9.0), wait for the prune PR (think-t1lk child), re-pin, papers' record, cut v0.9.1, stamp_landed, validation, draft PR.

2026-10-22 c-lane-719-import (state at f9cee4736, pushed to claude/intake-2026-10-22, draft PR https://github.com/jlevy/squares/pull/722): stages 2-3, the replay and the release are done: main 76496462b (#721) merged at 449f65bb9, DATA_REVISION 6610be93, explainer v0.4.17 (count 229), three papers kept (68 files byte-identical twice), site v0.9.1 cut (PUBLICATION_REVISION ed8be61f), release_pin --check and check_release_impact pass; a read of Mishapolk/square-packing-records through dc440a88 in intake-watch.yaml (f9cee4736) clears the sweep. Recorded: the packet mishapolk-issue719-2026-10-22 (derived-only, 114 facts, 173 files bound to blobs, 8 above 1024 pinned by digest); beyond_horizon_replay's #719 Release (112 verified, 672 controls refused, check --replay OK; all-pairs sample at 447, 652 and 997 agrees); the ledger upper-bounds-issue719-20261022 (6 reports, 239 claims, 210 recorded); 111 rows 330-997, all current, superseding #686 42, couzo-verified-bounds-2026-10-14 39, #715 16, #678 7, couzo-certificates-2026-10-14 3, #670 3, couzo-extended-range-reports-2026-10-08 1; 366 not recorded (4e4c8ce 8.19e-2 below); 631 recorded on the exact comparison (2.73e-13 below 4e4c8ce and #715's held 5a299b4; same 12-place print), at '25.6568542495182812'; T-229 at 105 and 204 (V0/C0, pending adoption, draft S2, regularizations of T-174 and T-225, identity measured; stage 4 on think-4h23); B1, B2, B4; the replies after #720 and #719's requests entry (check_requests --github 0 differences); the merge of main d660905ec (#578) with census joins resolved. --source-bytes at f9cee4736: 262,309,736 of 267,386,880 (5,077,144 under). Next: hosted CI on #722 and the local reachable_tests run; then the coordinator's senior review and merge gate, and the acknowledgement (triage-719/acknowledgement.md, refreshed: name T-229 only once on main). Last pushed SHA f9cee4736.
blocked_on: jlevy/squares#722

2026-10-22 c-triage-1022b (read-only; coordinator scratchpad triage-1022b/couzo-residue-plan.md).

**What changes in #719's records after the Couzo history records PR.**

- `beyond_horizon_replay.WALKS[ISSUE_719].awaiting` names `4e4c8ce` (`think-yfoo`), and
  `23aff0c` and `5a299b4` (`think-tmwt`). Once the residue PR records their rows, each
  becomes a `later` source.
- These stay `Awaiting`, now on `think-fwa9`:
  - #715's 30;
  - `5a299b4`'s sub-print re-certifications at 366 and 372;
  - `23aff0c`'s deletion bound at 447 (D6).
- The walk's verdicts for #719's rows do not change.
- At 9 counts #686's rows become superseded by `5a299b4` before #719 (453, 649, 810, 812,
  933, 934, 990, 991, 997). If #719's reply on #686 says otherwise, `think-9vjn` owes a
  follow-up.

2026-10-22 c-lane-719-import: #722 head e0c612d87 (pushed, ls-remote confirmed). Since f9cee4736: results.html's ceiling moved to 1,300,000 as think-v1qe's measured choice (81762770a, reason with hosted and local timing at e0c612d87; RESULTS_ROOM_THROUGH 238; the lightening stays with think-v1qe), the three papers' record extended to site_urls.py (5a3adc744), and review A round 1 (comment 6342695333) addressed: A1 test_profile_records (81762770a, 00b9e5e7f); A2 least side per commit and count in ledger_sources, gather refuses two transcribed claims at a count, ledger re-gathered: 8 steps changed, no verdict (00b9e5e7f); A3 the issue's 11:35:16Z credit edit (Mykhailo Polkovskyi) in the requests entry (read through 11:35:16Z, name ask dropped), packet README, custody record and bibliography (1eaa8624c), T-229's claim and the source-coverage note left for stage 4 (think-4h23 note); A4 366 and 447 dated 06:05:31Z (00b9e5e7f); A5 B1 needs the successor's own later smaller row, mutant killed (00b9e5e7f); A6 custody claims only what is pinned, n105.cert named (1eaa8624c); A7 docstrings, A8 #715's 19 ties noted (00b9e5e7f). No DATA_REVISION re-pin (6610be93 stays). The reply draft (scratchpad triage-719/acknowledgement.md) now confirms the credit name instead of asking.

2026-10-22 c-lane-719-import: #727 (squaremath.org; site v0.9.1, explainer v0.4.17) merged into #722 at 5d2ee4a10 with main's release accounting; re-taken on top: DATA_REVISION 6610be93 (a9b8d8092), explainer v0.4.18 (f39b60022), three papers kept at v0.1.9/v0.1.2/v0.2.5 (7ff5b1292, 68 files byte-identical twice), site v0.9.2 (a287ece85, PUBLICATION_REVISION 7ff5b129). The branch adds no site URL, so the domain change needs nothing. Records tier 52/52; 657 site/overview/profile/release tests pass; --source-bytes 262,349,326 (5,037,554 under). Last pushed SHA a287ece85.

2026-10-22 coord-intake-1021b: #719 import reply posted 2026-10-22T20:03:44Z after the deploy of #722 (cacdafc1f) was verified on squaremath.org (5466/5466): https://github.com/jlevy/squares/issues/719#issuecomment-6350110834 (body scratchpad/replies/0122e-719-reply.md). Record patch replies/0122e-requests.patch rides #725. Mishapolk opened #732 (5,468 certificates at 814fbe9) at 19:55Z: think-0gp6.

2026-10-22 c-triage-1022d (read-only; triage-732/README.md §§1 and 3).

- At `814fbe9`, 31 of #719's 122 counts state a lower side: 7.49e-13 to 0.0819, all at or
  below 1024, the largest at 366. At the other 91 the side is unchanged.
- #732's import supersedes 29 of #719's rows, or 30 if 499 is recorded rather than held.
- 539, withdrawn by #719's 06:05 edit, is claimed again in #732's manifest. It is
  recorded there, dated `1851c2c`.
- 366's new side is 1.24e-18 above Couzo's `4e4c8ce` certificate, so it is still not
  recorded.

2026-10-23 c-lane-sweep-1023a (sweep of 00:10Z, Blocked imports). The last blocked_on line, jlevy/squares#722, resolved when #722 merged on 22 October; #725 (T-229 at V3/C3, adopted at 105 and 204) merged at 2026-10-23T00:23:18Z as e929137a8, with the five reply records of 3d43e15da (check_requests --github: no missing reply left on #670, #678, #686, #715 or #719).

Mishapolk's comment of 2026-10-22T20:15:57Z (issuecomment-6350348588) answers the import reply's five questions; read into #719's entry (read_through) by claude/intake-bookkeeping-2026-10-23:
- 105: refined from PingYou Ltd's certificate of Couzo's refinement of Xu's packing (T-174), as T-229 records. No change.
- 204: started from "Couzo #678 / Evan Daniel (T-225)"; the 25.64-degree turn is a deliberate release in a continuous SQP/Newton relaxation. T-229's claim text still says "The source states no method and no lineage per count": an evidence update for the next records PR. Still open: which 204 file the solve began from (#719 pairs with T-223 under the identity and with T-225 under a half turn, triage-719/in-corpus.md); it decides whether Daniel stays an antecedent at 204.
- The 69 rows below the preceding report by < 1e-9: quenches of the predecessor reports' arrangements, so refinements. The ledger's "210 that no source classifies" changes for them (classification only, no verdict); their per-row credit is the owner's D5 (think-f2io).
- 447: a new arrangement, as recorded.
- The ten withdrawn rows: claimed again as part of #732 (think-0gp6).
- 204: claims the lower n204.cert (1.48e-11 below n-204.cert): requests result n204-lower, queued on think-h01y.
- The 34 in-corpus files beyond the twelfth place: left to the maintainers, not claimed; the class is the owner's question on think-fwa9.
- Licence: MIT at 17cc220, which the comment says covers every certificate; this packet stays derived-only at 12fc466.

The stage 4 follow-up is redrafted for those answers: scratchpad replies/stage4-1022/719-reply-v2.md (not posted). It can be posted once #725's Pages deployment is checked; nothing blocks it. The close waits on think-h01y (the lower 204 side) and think-9vr8 (the rows above 1024, on think-f2io).
blocked_on: think-h01y, think-9vr8

2026-10-23 c-lane-sweep-1023a (later). The stage 4 follow-up (719-reply-v2) was posted by the coordinator at 2026-10-23T00:47:08Z (issuecomment-6354655328) after #725's Pages deployment (Certificate page run 39877818964); #739 records it (b211998a8: follow-up, T-229 for n105 and n204 at V3/C3 confirmed, n204-lower and n447 acknowledged), and check_requests now owes no reply on #719. #739's head is 58c1db9af. The close still waits on think-h01y and think-9vr8.

2026-10-23 04:05Z coord-intake-1021b: Mishapolk answered on #719 (issuecomment-6355484781, 01:52:40Z): (1) sqpack.verify was imported as a module in a batch harness (not the CLI); Daniel verify_cert.py and verify_cert2.py were the copies in Couzo 6b7391d; (2) the 204 SQP solve started from Couzo #678 n204.cert in Couzo frame, not from T-225 (consistent with the review: pairs with Couzo frame without the half turn). Record changes owed in the next #719 records PR (with n204-lower): T-229 204 lineage/credit drops Evan Daniel regularization as an antecedent at 204 and the stale sentence that the source states no lineage; read_through to 01:52:40Z; a follow-up reply on #719 saying what changed. #742 (rows PR) left this comment unread.

2026-10-23 coord-intake-1023: ownership transferred from coord-intake-1021b (interrupted session; the owner asked this session to resume the pass, epic think-ezt8). The next #719 records PR (claude/awesome-hamilton-gr597e) carries T-229's 204 lineage correction from issuecomment-6355484781 with think-h01y's lower 204 side.

2026-10-23 c-lane-719-records-1023 (branch claude/intake-2026-10-23). T-229's lineage at 204 corrected from issuecomment-6355484781 (answer 2: started from Couzo #678 in Couzo's frame; Daniel's regularization dropped as an antecedent; the regularization item at 204 now names T-223, 60 beyond 1e-3, at most 0.237; the stale "source states no lineage" sentence replaced by the author's lineage) in 991b2ebc5; answer 1 recorded in T-229's notes, its report atom and both packet READMEs; answer 3 (publish the checkers) covered by #732's ask, marked done in 6ed6f8073 by #732's import reply (issuecomment-6360316595). #719 read_through 2026-10-23T01:52:40Z. Asks 1 and 2 (the review's questions: which program wrote n204.cert; whether the licence covers the removed blob) queued on this bead. The four replies posted after #742 (#732 6360316121 and 6360316595, #715 6360316942, #719 6360317345) recorded in 6ed6f8073; check_requests --github: 0 differences; a reply is due on #719 for T-231 (V3/C3, confirmed).

The #719 follow-up reply, drafted for the coordinator to post after the records PR merges and its deployment is checked (file: /tmp/claude-0/-home-user-squares/f8504540-2b5a-5f78-8968-eb4ffa4c4b64/scratchpad/lane-719/719-reply-v3.md):

@Mishapolk, thank you for the answers of 23 October on the verifier runs and the 204 seed. As [our follow-up this morning](https://github.com/jlevy/squares/issues/719#issuecomment-6360317345) said, this reply takes them up with the import of the lower 204 file you claimed on 22 October.

**T-229's lineage at 204 is corrected.** You wrote that the continuous SQP optimization at 204 started from Francisco Couzo's #678 certificate, in Couzo's own frame, and not from Evan Daniel's regularized view (T-225). The measurements agree: the packing pairs one to one with #678's under the identity, and with T-225's only under a half turn of the box. T-229 now credits Couzo's packing (#670, #675, #678) re-solved by you, at 204 as at 105, and no longer names Daniel's regularization as an antecedent. Its regularization item at 204 names T-223, #678's entry, measured one to one: 60 squares move beyond 1e-3 and 7 beyond a tenth, at most 0.237. The record no longer says that the source states no lineage. It gives yours: at 105, from PingYou Ltd's certificate of Couzo's refinement of Xu's packing (T-174), unchanged; at 204, from Couzo's #678 certificate. [The case record at 204](https://squaremath.org/cases/204.html) follows. Your account of how `sqpack/verify.py` ran (imported as a module in a batch harness) and which copies of Daniel's `verify_cert.py` and `verify_cert2.py` you used (Couzo's, at `6b7391d`) is recorded with T-229's evidence and in both packets.

**The lower 204 file is registered, confirmed and adopted.** `certificates/n204.cert` at `Mishapolk/square-packing-records@12fc4667` is [T-231](https://squaremath.org/result/t-231.html): s(204) <= 14808642830513087197802415708703/10^30 = 14.808642830513087197802415708703, 1.4809e-11 below T-229. It is credited as T-229 is at 204: Couzo's packing, re-solved by you, dated 22 October 2026, the commit that first published both 204 files.

- **Custody.** The packet `mishapolk-n204-2026-10-22` retains the file under the grant in your comment of 22 October. Your tree no longer holds it: `3285fac` dropped the path, and `certificates/0000-0999/n204.cert` now holds `n-204.cert`'s bytes. So the packet cites `12fc4667` and the file's digest.
- **Replay.** Both of this repository's maintained exact routes accepted it. One is `sqpack`'s exact verifier, the module you imported, so that replay shares your named checker's components. The other is the independent rational corner checker. Every wall clears by exactly 5e-21 and every pair by about 1e-20. The duplicate-square and outside-container controls were refused, and sharp controls were accepted at exact contact and refused 1e-30 past it at every wall and at the least-gap pairs.
- **Review.** The stage 4 review of 23 October decided the certificate again on a clean-room checker of its own, in integers and in rationals. It found no blocking defect, so T-231 is at V3/C3: confirmed, independently re-implemented. It scores S2.
- **Adoption.** By the house rule T-231 replaced T-229 as the house best packing at 204, in the adoption pass of 24 October. T-229 stays registered and retained as history. 105 is unchanged.
- **Regularization.** Both strong generators ran on the new witness at 204. Evan Daniel's regularizer solved it to its own side, digit for digit, so no view lies below it. Grid-slack's half-degree view is drawn, with the figures it had on T-229's witness: 6 light, 34 uneven and 6 near-axis squares.

**Report order.** Both 204 files first appear in `1851c2c`, a minute before #719 opened. This record keeps one claim of a report a count, the least side its commit states there. So the report-order ledger for #719 now walks your 204 claim at `n204.cert`'s side, with `n-204.cert` beside it. T-229 stands as registered and adopted on `n-204.cert`, the file the issue named, before you claimed the lower one. T-231, yours and from the same commit, supersedes it at 204.

**What the review measured, and three questions.** The two 204 files are one solved packing at two paddings: `n-204.cert` is `n204.cert` dilated by 1 + 1e-12, to within 2.9e-15. The side of `n204.cert`, and the 119 rows that Evan Daniel's exact solver (`exactsolve.py`, MIT) determines, equal that solver's output for T-229's arrangement, row for row. The other 85 rows are the solver's free squares and frozen flat variables. Your comments do not mention the solver, so the record states it as a measured method (a method credit to Daniel, not an antecedent of the packing) until you say otherwise:

1. Which program wrote `certificates/n204.cert`, and from which input? Was it Daniel's solver, at which revision, run on the optimization result that `n-204.cert` also comes from?
2. Do you confirm that the MIT licence of `17cc220` and your grant on this issue cover `certificates/n204.cert` at `12fc4667` (blob `4117e9d`), which your tree no longer holds?
3. Which of the two 204 files did you write first, and why does `n-204.cert` carry the larger padding?

**Publishing the review checkers.** Your third point of 23 October asks for the review checkers, acceptance harnesses and stage 4 scripts to be published. You made the same suggestion on #732, and [our import reply there](https://github.com/jlevy/squares/issues/732#issuecomment-6360316595) answers it: the checkers are public in this repository, with the command for each. For this result the maintained routes are `sqpack.verify` and `devtools.check_rational_witness_independent`, driven by `devtools.upper_bound_reports`, and the review's own checker and controls are kept with [the packet](https://github.com/jlevy/squares/blob/main/packing/resources/web/mishapolk-n204-2026-10-22/README.md), under `review/review-2026-10-23/`.

**On `main`.** [The packet](https://github.com/jlevy/squares/blob/main/packing/resources/web/mishapolk-n204-2026-10-22/README.md), [the review](https://github.com/jlevy/squares/blob/main/docs/project/reviews/review-2026-10-23-mishapolk-n204.md), [the ledger of 22 October for issue 719](https://github.com/jlevy/squares/blob/main/packing/campaign/issue-intake/upper-bounds-issue719-20261022/README.md), [the requests record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml).

This issue stays open while the three questions above, the eight rows above 1024 and per-row credit beyond the corpus, a question the owner has open, are pending. We will reply here when each reaches `main`.

---
_Generated by [Claude Code](https://claude.ai/code)_

2026-10-24 c-stage7-753-1024 (stage 7 for #753): after #753 merged (5f5294d82, 2026-10-24T01:03:07Z) and its Pages run 40047992794 succeeded with verify-deployment (completed 01:15:56Z; squaremath.org home, result/t-231.html, result/t-229.html and cases/204.html all serve v0.9.2-527ba8, main's release.PUBLICATION_EDITION at DATA_REVISION 527ba876), the #719 follow-up for T-231 was posted at 2026-10-24T01:25:17Z: https://github.com/jlevy/squares/issues/719#issuecomment-6378136960 (body /tmp/claude-0/-home-user-squares/f8504540-2b5a-5f78-8968-eb4ffa4c4b64/scratchpad/stage7-753/719-reply-v4.md, edited from lane-719/719-reply-v3.md). It reports T-231 for n204-lower at V3/C3 (confirmed) and T-229's corrected 204 lineage, and puts the review's three questions to the author. It states the 204 lineage only back to Couzo's #678 certificate, so think-t5hc's chain through T-186 needs no correction of it. The issue stays open. Record patch (not committed; #719 replies + a notes paragraph; check_requests gate rc 0, --report "Reply due: no" for #719, --github no #719 difference): /tmp/claude-0/-home-user-squares/f8504540-2b5a-5f78-8968-eb4ffa4c4b64/scratchpad/stage7-753/requests.patch, against origin/main 5f5294d82 (result-requests.yaml blob 7bd083f2a).

2026-10-31 bold-ritchie-l6 (stalled-bead triage of the 31 October intake pass, think-ztcy): Waits on the author: #719's two questions of 24 October (the lineage and the licence of certificates/n204.cert, under awaiting_author) have no answer by 31 October, and after 7 November they fall due for a chase, withdraw or keep-waiting decision. The eight rows above 1024 are think-9vr8's.

2026-11-02 bold-ritchie-l21 (think-n20n, intake pass think-3guf, stalled-bead waits): Waits on the author's answers to #719's two questions of 24 October (the lineage and licence of certificates/n204.cert, under awaiting_author; the chase-or-withdraw decision falls due after 7 November and the sweep lists it on its own), on the owner's D5 on think-f2io, and on #719's eight rows above 1024 (think-9vr8, itself held on think-llit and think-f2io). Not done: #719 stays open for all three. Held (`hold: blocked`), and the claim of coord-intake-1023, an ended session of an earlier lane or coordinator, released (status open, no delegate), so the bead names no one acting on it while it waits; the sweep had read the lapsed claim as stalled every two days since 2 November.
blocked_on: think-f2io, think-9vr8

2026-11-02 bold-ritchie-l21 (think-n20n, addressing review A of #877, A4): the author's wait goes on the blocked_on line too. #719's two questions of 24 October (the lineage and licence of certificates/n204.cert) still await Mishapolk under awaiting_author, so this bead does not wait only on beads, and the sweep reads its own silence again: seven days without an update, besides AWAITED_DAYS for the questions themselves. This line replaces the one in the note above.
blocked_on: think-f2io, think-9vr8, jlevy/squares#719 (the author's answers)

2026-11-17 w5-audit-1117r (think-uz0m, the stalled-bead audit of the 17 November intake pass, think-p02d; read against main f9ddfeeef): (c) waits on the author and the owner. #719's two questions of 24 October (the lineage and licence of certificates/n204.cert) are awaited 24 days, past the 14 at which stage 0 asks for a decision: chase, withdraw with a note, or keep waiting. Since 16 November the house at 204 is T-306 (#1001), so the answer can no longer change 204's house, only the credit of #719's T-229/T-231 entries there; recommended to the coordinator: one chase on #719, then withdraw with a note if unanswered. #719's eight rows above 1024 (think-9vr8) now wait only on think-llit's R1; per-row credit at 1061, 1413 and 1489 stays on D5 (think-f2io). The blocked_on line of 2 November stands.

2026-12-25 lane-d-1225 (think-x8t4, stalled-bead dispositions of the intake pass of 25 December 2026, epic think-sy2r; read against main 7bbc704904): Waits on the author: #719's two questions of 24 October 2026 (the review of T-231 of 23 October, RF-1 and RF-3: which program wrote certificates/n204.cert and from which input, and whether the MIT licence of 17cc220 and the grant on the issue cover n204.cert at 12fc4667). Checked on GitHub today: no comment on #719 since the project's follow-up of 24 October 07:02Z, so none from Mishapolk in 62 days, and no chase was posted. Since 16 November the house at 204 is T-306, so the answers bear only on the credit and retention basis of #719's T-229/T-231 entries there. Proposed to the coordinator: one chase on #719, then withdraw both with a note after 14 more days unanswered. The blocked_on line of 2 November stands; #719's eight rows above 1024 (think-9vr8) wait on think-llit's R1.
