---
type: is
id: is-01maq19seaypke07nhwdgj7gy3
title: "Import Joost de Winter: s(281) > 278171/16384 = 16.978210, s(315) > 73467/4096 = 17.936279 and s(316) > 147411/8192 = 17.994506 by board weights and a C checker, JoostdeWinter/square-packing three_lower_bounds_dec25 at 4a6ea01 (first in acb23a7); 281 and 316 below #1447's exact claims (#1453 at 315; no issue for 281 and 316)"
kind: task
status: closed
priority: 2
version: 13
delegate: coord-1225
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
child_order_hints:
  - is-01maq3ge31yfw8dgx99t881p54
hold: null
hold_until: null
created_at: 2026-12-25T16:42:14.858Z
updated_at: 2026-12-30T04:33:53.110Z
started_at: 2026-12-25T17:05:41.039Z
closed_at: 2026-12-30T04:33:53.110Z
close_reason: "T-535 (de Winter's lower bounds at 281 and 315) is registered at V3/C3 (#1453). The JoostdeWinter/square-packing read through 4a6ea01 that named this bead was removed by 353ce2852a, merged with PR 1507 (8341927b10), because the read through 8323c89 covers it. check_bead_tree --before-close from main 8341927b10: no record names this bead."
resolution: null
duplicate_of: null
---
A result in a watched repository with no issue, found by the post-merge sweep of 25 December 2026 (main f259be8078) and opened by lane-k-1225b under think-sy2r: the runbook's disposition for it is an import bead and then a packet at the head (Intake Sources, watched repositories; stage 0). Nothing on GitHub reports it; nothing is retained, checked or run.

Source: JoostdeWinter/square-packing, folder three_lower_bounds_dec25/, first in acb23a7cd5a03835d2dc6358d0fe85ecf13ebe00 (09:30:02Z on 25 December 2026, "Add lower bounds for 281, 315 and 316 squares", 43 files, 4,463 added lines), with 8b5aeb34e5144a4678904f5874d01e4b6aed2753 (09:30:23Z, one SHA256SUMS line) and 4a6ea0134d7c72ff1d7f2255d597e2cd94510a4b (09:38:04Z, "Name the AI model for the bounds of 281 and 315", README.md and SHA256SUMS); unchanged at the head 4d6eee8452be (13:46:23Z), which adds n295_dec25/ (#1449, think-9g32). The folder at 4a6ea01: 42 files, 53,294,303 bytes, of which three guide.xz files are 33,327,784 (n316), 8,195,988 (s281) and 6,577,804 (s315) bytes. Each commit carries a Co-Authored-By trailer naming Claude Opus 5.6.

Claims, as the folder README states them and not checked: s(281) > 278171/16384 = 16.978210 (main: 1697/100 = 16.97, T-441, gain 0.008210), s(315) > 73467/4096 = 17.936279 (main: 1792741787/100000000 = 17.92741787, T-440, gain 0.008861) and s(316) > 147411/8192 = 17.994506 (main: 719/40 = 17.975, T-457, gain 0.019507), each by a board weight on fine cells and on grid lines of spacing slightly below one, proved by a branch-and-bound C checker in integer arithmetic (side 17 with spacing 1 - 42/32768 at 281, side 18 with 1 - 116/32768 at 315 and 1 - 10/32768 at 316), with the note n316/NOTE.md. Logs: evidence/guided_281_315.txt and guided_316.txt, guided mode on two threads, 170.1 s, 93.4 s and 309.3 s, each ending in PASS. Credit as stated: method and checker after Poojan Vachharajani, asa.jp (#1399) and Hakan Karakuş (#1424); 316 produced with GPT-6.3 Astra, 281 and 315 with Gemini Neon from the 316 package; Claude Opus 5.6 repeated the checks and wrote second_check/; all under Joost de Winter. NOTICE.md: the checkers are changed copies of Karakuş's eight-deletions code at 182e923 (Apache-2.0, text CC BY 4.0), asa.jp's squares-k2-minus-8 checker at c393827 (MIT) and de Winter's s476_proof (MIT).

Against the record: all three counts are open in the corpus with the grid above (17, 18, 18). #1447 (Hakan Karakuş, 09:08:55Z, 21 minutes before acb23a7, triage pending on think-qpaz) claims s(281) = 17 and s(316) = 18; these bounds are below those values, so where #1447 is registered they add nothing at 281 and 316. At 315 = 18² - 9 no other open report states a bound; #1450 (k² - 9) starts at k = 34. The report-order rule is for upper bounds and does not decide lower bounds.

Proposed disposition (for the epic, think-sy2r): import, stages 2 and 3 on a later slice: a packet at 4a6ea01 (or the head) with the guides kept as hosted data under OR-18, three lower-bound entries or one entry scoped to 281, 315 and 316, and a stage 4 replay priced at minutes by the source (about 9.5 minutes of wall on two threads in guided mode), runnable with no compute cap. Draft significance S3, as T-441 and T-457 at these counts were, so no project-opened issue (that is for S4 and above); the owner may score otherwise. Questions for the owner, not decided: whether 281 and 316 are registered while #1447's exact values wait (owner decision 20), and the credit with GPT-6.3 Astra, Gemini Neon and Claude Opus 5.6 disclosed.

## Notes

Stages 2 and 3, lane-n-1225b, 25 December 2026, on branch lane-n-1225b (not pushed; the coordinator merges):

- Stage 2, ca9cef8918: packet packing/resources/web/de-winter-three-lower-bounds-2026-12-25/ pinned at the head 4d6eee8452be668e85e58aa1da9be3ebe4be094e (folder tree unchanged since 4a6ea01). 40 of 44 in-scope files retained (5,230,667 bytes); LICENSE pinned as identical to the 2026-10-17 packet's; the three guide.xz files (48,101,576 bytes) pinned by SHA-256 only under OR-18, not hosted: a hosted release is a GitHub mutation this lane may not make, and full mode reads no guide. A hosted copy is owed only if the record comes to rely on the guides. acquire_source --check holds; all 39 SHA256SUMS lines held at retention. Bibliography key [de Winter three lower bounds 2026-12-25], credit "de Winter after Vachharajani, asa.jp, Karakus", lineage independent; licences MIT (de Winter, asa.jp), Apache-2.0 and CC BY 4.0 (Karakus) as in the packet README.
- Stage 3, 59a41e7ef1: T-532 (lower-bound, V0/C0, S3 drafted by lane-n-1225b for the stage 4 review to confirm or change), one entry for 281, 315 and 316 as T-457 was; E-de-winter-three-lower-bounds-report; coverage entry; reported lanes of n-281, n-315, n-316 moved to T-532; verified lanes stay T-441, T-440, T-457 (not superseded; nothing written by hand). AI statement as the source gives it (GPT-6.3 Astra, Gemini Neon, Claude Opus 5.6) via ai_assistance. Generators and tripwires followed; FRONTIER_COUNTS and REPORTED_LANE_SPLIT unchanged (no status moves). No-public-change record 2026-12-25-lane-n-1225b-jpdt-t532.yaml: its compare_paper_renders measurement is owed (coordinator).
- Replay: think-tx37 (validation), about 0.32 CPU-hours by the source's logs, runnable, not run.

Owed and open:
- Stage 4 mathematical review: not started (this lane may not start sub-agents). It should read n316/NOTE.md, the changes for the odd side at 281 and the wider spacing at 315, and the C enclosures against Karakus's 182e923 checker (think-6vw5).
- Owner decision 20 (held unchanged): PR 1445 frames it as "whether a result resting on a coverage checker outside Lean is registered before an audit (think-6vw5, think-qpaz)". This checker is a changed copy of #1424's unaudited one, so the wording can reach T-532. Registered at V0/C0 under the runbook's default for reported lower bounds, as T-468 was at V0/C1. Stage 3 is a separate commit so it can be dropped if the owner rules otherwise.
- At 281 and 316 the bounds are below #1447's claimed s(281) = 17 and s(316) = 18 (think-qpaz); a lower bound below a claimed value conflicts with nothing. Credit with three AI models disclosed follows precedent (T-441, T-457): the statement is recorded and the credit names the person.

2026-12-25 17:45Z (coord-1225): lane-n-1225b did stage 2 (ca9cef8918, the packet packing/resources/web/de-winter-three-lower-bounds-2026-12-25/ at 4d6eee8, guides pinned by digest under OR-18) and prepared stage 3 (59a41e7ef1, T-532 at V0/C0, S3 drafted, with the case files, views, credit groups and receipt). The coordinator takes the retention into PR 1451 and holds the registration: owner decision 20 (think-6vw5, think-qpaz) asks whether a result resting on a coverage checker outside Lean is registered before an audit, and this checker is a changed copy of #1424's unaudited one, so registering it would decide that question in effect; T-440, T-441 and T-457 were registered only after replay and review. Commit 59a41e7ef1 exists only on the local branch lane-n-1225b and may not outlive this container; once the owner answers, redo stage 3 from its description (one entry, reported lanes of n-281/n-315/n-316, credit groups split in credit-attributions.json, the de Winter receipt's classification at 281). The guided replay is priced at about 0.32 CPU-hours on think-tx37 and is runnable.

2026-12-25 18:50Z (coord-1225, after review B1 of PR 1451): correction to the replay route. verify_all.py checks all 39 SHA256SUMS lines, the three guides among them, before it reads the mode, so on the retained copy `verify_all.py full` stops for want of the guides at 281 and 315. A guide-free replay there runs `python3 -B verifier/verify.py proofs/sN/cover_N.txt --target N full` per count and compares the printed SHA256 with SHA256SUMS by hand; n316/verify.py falls back to full and reads no manifest. A guided replay fetches the guides from the pin first. The packet README says so since b466952a4d.

2026-12-25 18:55Z (coord-1225): the held stage 3 commit 59a41e7ef1 existed only in the local lane worktree, which this session removes, and no branch but the PR branch may be pushed. Its hand-written part (evidence.yaml, results.yaml, source-coverage.yaml, n-281/315/316.md, bibliography.yaml, the release record; 31 KB) is kept below as a patch against eae9cf0ff7, so the registration can be re-applied if the owner decides decision 20 for registration. The rest of that commit was generator output (RESULTS.md, INVENTORY.md, STATUS.md, VERIFIERS.md, research tables, site-urls, the T-007 audit, credit-attributions.json) and is rebuilt by the generators. The packet README lines it changed must be re-read against b466952a4d, which corrected the replay route (review B1).

```diff
From 59a41e7ef18a450bc17c9bb771d4ee1081bf4391 Mon Sep 17 00:00:00 2001
From: Claude <noreply@anthropic.com>
Date: Fri, 25 Dec 2026 17:37:09 +0000
Subject: [PATCH] records: register de Winter's three lower bounds at 281, 315
 and 316 as T-532 (V0/C0, no issue)

Stage 3 for think-jpdt, from the packet retained at 4d6eee8: s(281) >
278171/16384, s(315) > 73467/4096 and s(316) > 147411/8192, one entry as
T-457 was, at V0/C0 with S3 drafted for the stage 4 review. Nothing here
has run the checkers or read the argument.

- evidence.yaml: E-de-winter-three-lower-bounds-report, reported,
  exact-algebraic, replay not attempted.
- results.yaml: T-532, with the guided replay (about 0.32 CPU-hours by
  the source's logs) priced as an unfinished confirmation on think-tx37.
- source-coverage.yaml: the folder at 4d6eee8 as a current report.
- n-281, n-315, n-316: the reported lower lane moves to T-532; the
  verified lanes stay T-441's, T-440's and T-457's, so nothing is
  superseded and no status changes.
- bibliography: the AI-assistance statement (GPT-6.3 Astra, Gemini Neon,
  Claude Opus 5.6, as the folder's README states them), written into the
  three case records by devtools.state_ai_assistance.
- Followed by their generators: RESULTS.md, INVENTORY.md, STATUS.md,
  VERIFIERS.md, the research tables, the URL registry (result/t-532.html),
  the T-007 consumer audit, the de Winter lower-bound receipt (the
  reported lane at 281), and credit-attributions.json, where 281, 315 and
  316 leave their shared groups for groups of their own with verified
  credit unchanged and reported credit T-532's source.

At 281 and 316 these bounds are below the exact values #1447 claims,
which wait on owner decision 20; a lower bound below a claimed value
conflicts with nothing. The record's precedent for decision 20 is framed
as a coverage checker outside Lean, which this changed copy of #1424's
checker is, so this commit is kept separate from the retention commit.

A no-public-change record covers results.yaml and source-coverage.yaml
for the four papers; its render comparison is owed.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FVpCQMmCJizJVn6MC1XN2s
---
 packing/frontier/evidence.yaml                | 34 ++++++++
 packing/frontier/n-281.md                     | 40 +++++++--
 packing/frontier/n-315.md                     | 39 ++++++---
 packing/frontier/n-316.md                     | 42 ++++++---
 packing/frontier/results.yaml                 | 86 +++++++++++++++++++
 packing/frontier/source-coverage.yaml         | 33 +++++++
 .../2026-12-25-lane-n-1225b-jpdt-t532.yaml    | 32 +++++++
 packing/resources/bibliography.yaml           | 11 ++-
 8 files changed, 286 insertions(+), 31 deletions(-)
 create mode 100644 packing/release-records/no-public-change/2026-12-25-lane-n-1225b-jpdt-t532.yaml

diff --git a/packing/frontier/evidence.yaml b/packing/frontier/evidence.yaml
index c04509b4c1..0a726f64be 100644
--- a/packing/frontier/evidence.yaml
+++ b/packing/frontier/evidence.yaml
@@ -81102,6 +81102,40 @@ evidence:
       2026; establishes no verified lower bound on s(29), s(41), or s(42). Zero third-party
       bytes retained in Git under OR-18.
     source_reviewed: '2026-12-23'
+  - id: E-de-winter-three-lower-bounds-report
+    claim: lower-bound
+    scope:
+      n_values:
+        - 281
+        - 315
+        - 316
+    assurance: reported
+    reported_method: exact-algebraic
+    performed_by: source-author
+    relationship_to_generator: same-implementation
+    origin: external
+    novelty: previously-published
+    source_key: '[de Winter three lower bounds 2026-12-25]'
+    replay_status: not-attempted
+    verifiers: []
+    limitations: >-
+      JoostdeWinter/square-packing at 4d6eee8 (three_lower_bounds_dec25/, first in acb23a7
+      and last changed in 4a6ea01 on 25 December 2026, MIT; no issue, import bead
+      think-jpdt) reports s(281) > 278171/16384, s(315) > 73467/4096 and s(316) >
+      147411/8192: on a board of side 17 at 281 and 18 at 315 and 316, with grid lines at
+      spacing 1 - 42/32768, 1 - 116/32768 and 1 - 10/32768, a weight on 48 fine cells a
+      unit and on the interior grid lines under which every open unit square inside weighs
+      at least 1 and the board less than n. A Python driver checks the table digests, the
+      masses in integers and every upright square; a branch-and-bound C program, changed
+      from Hakan Karakuş's eight-deletions checker at 182e923 after asa.jp's and de
+      Winter's, covers every position and positive tilt with boxes in integer arithmetic.
+      The source's guided runs on two threads end PASS with no open box in 170.1 s, 93.4 s
+      and 309.3 s. The certificates are the three tables, retained with the programs; the
+      three guide.xz subdivision trees are pinned by digest under OR-18, and full mode
+      reads none. Nothing here has run the checkers or read the argument; at retention all
+      39 lines of the folder's SHA256SUMS held. Held at V0/C0 until a review reads the
+      argument and a replay runs.
+    source_reviewed: '2026-12-25'
   - id: E-n007-bajmoczy-unpublished-claim
     claim: lower-bound
     scope:
diff --git a/packing/frontier/n-281.md b/packing/frontier/n-281.md
index 50f86b25a3..6e497b8c8d 100644
--- a/packing/frontier/n-281.md
+++ b/packing/frontier/n-281.md
@@ -9,7 +9,7 @@ packing:
   n: 281
   reported_status: open
   status: open
-  source_reviewed: '2026-12-19'
+  source_reviewed: '2026-12-25'
   reported_upper_bound:
     value: '17.0'
     exact_form: '17'
@@ -37,20 +37,17 @@ packing:
     evidence:
     - E-basic-grid-upper
   reported_lower_bound:
-    value: '16.97'
-    exact_form: 1697/100
+    value: '16.97821044921875'
+    exact_form: 278171/16384
     kind: counting
     proved_by:
     - de Winter
     proved_year: 2026
-    source_key: '[de Winter k2m7 19-33 and lower bounds 2026-12-19]'
-    note: 'T-441 (V3/C3, S3): Joost de Winter’s issue #1330 Claim B (19 December 2026, JoostdeWinter/square-packing,
-      MIT licence) proves s(281) >= 1697/100 = 16.97, raising both lower lanes by +0.054918 above 16.915082. Confirmed
-      at V3/C3, reproduced with the producer’s audited C++17 verifier across the full 40/40 offline replay (0
-      failures, exact roots and depths, 40,000 UBSan unit tests, 5/5 mutants rejected).'
+    source_key: '[de Winter three lower bounds 2026-12-25]'
+    note: 'T-532 (V0/C0, S3 drafted): Joost de Winter (JoostdeWinter/square-packing, three_lower_bounds_dec25/, MIT, no issue) reports s(281) > 278171/16384 = 16.97821044921875 by a table of weights on fine cells and on grid lines of spacing 1 - 42/32768 on a board of side 17, checked by a branch-and-bound C program in integer arithmetic, +0.00821044921875 above T-441. Nothing here has run the checker or read the argument, so the verified lower bound stays T-441’s (1697/100).'
     scope: Unrestricted unit-square packing with independent rotations and disjoint interiors.
     evidence:
-    - E-de-winter-1330-lower-report
+    - E-de-winter-three-lower-bounds-report
   verified_lower_bound:
     value: '16.97'
     exact_form: 1697/100
@@ -87,6 +84,7 @@ packing:
   - E-de-winter-1246-220-lower-replay
   - E-de-winter-1330-lower-report
   - E-de-winter-1330-lower-replay
+  - E-de-winter-three-lower-bounds-report
   conflicts: []
   blockers: []
   resources:
@@ -130,9 +128,33 @@ packing:
     local: web/de-winter-1330-review-2026-12-19
     url: https://github.com/JoostdeWinter/square-packing/tree/8a1b4c47b2d8bd736dc5dadb55a1b1f123b43673/lower_bounds_dec19
     retrieved: true
+  - key: '[de Winter three lower bounds 2026-12-25]'
+    role: lower-bound-proof
+    local: web/de-winter-three-lower-bounds-2026-12-25
+    url: https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/three_lower_bounds_dec25
+    retrieved: true
 ---
 # `s(281)` — open
 
+**Reported lower bound, 25 December 2026 (T-532, no issue).** Joost de Winter reports
+$s(281) > 278171/16384 = 16.97821044921875$ in `three_lower_bounds_dec25/` of
+`JoostdeWinter/square-packing`, found in that watched repository with no issue
+([packet](../resources/web/de-winter-three-lower-bounds-2026-12-25/README.md)). A table
+of weights, `proofs/s281/cover_281.txt`, on fine cells and on grid lines of spacing
+$1 - 42/32768$ on a board of side 17 is claimed to give every open unit square inside
+weight at least 1 with total mass below 281; a branch-and-bound C program in integer
+arithmetic, changed from Hakan Karakuş’s eight-deletions checker, covers every position
+and tilt, and the source’s guided run ends `PASS` in 170.1 s on two threads.
+It is registered as reported, at `V0/C0`: nothing here has run the checker or read the
+argument, so the reported lane holds $278171/16384$, 0.00821044921875 above T-441 and
+0.02178955078125 below the grid’s 17, and the verified lower bound stays T-441’s. Hakan
+Karakuş’s #1447 claims $s(281) = 17$, which waits on the owner (`think-qpaz`); this
+bound is below that value and contradicts nothing.
+The folder’s README says that the bound for 316 was produced with GPT-6.3 Astra (OpenAI)
+and those for 281 and 315 with Gemini Neon (Google), starting from the package for 316,
+and that Claude Opus 5.6 (Anthropic) repeated the complete checks and wrote its second
+check, all under the direction of Joost de Winter.
+
 **Lower bound raised, 19 December 2026 (T-441, #1330).** Joost de Winter proves
 $s(281) \ge 1697/100 = 16.97$, raising both lower lanes above 16.915082. Confirmed at
 `V3/C3` in the blind Stage 4
diff --git a/packing/frontier/n-315.md b/packing/frontier/n-315.md
index 3f0acd8ca9..017d694b1d 100644
--- a/packing/frontier/n-315.md
+++ b/packing/frontier/n-315.md
@@ -9,7 +9,7 @@ packing:
   n: 315
   reported_status: open
   status: open
-  source_reviewed: '2026-12-19'
+  source_reviewed: '2026-12-25'
   reported_upper_bound:
     value: '18.0'
     exact_form: '18'
@@ -37,21 +37,17 @@ packing:
     evidence:
     - E-basic-grid-upper
   reported_lower_bound:
-    value: '17.92741787'
-    exact_form: 1792741787/100000000
+    value: '17.936279296875'
+    exact_form: 73467/4096
     kind: counting
     proved_by:
     - de Winter
     proved_year: 2026
-    source_key: '[de Winter k2m7 15-18 and lower bounds 2026-12-18]'
-    note: 'T-440 (V3/C3, S4): Joost de Winter’s issue #1325 Claim B (18 December 2026, JoostdeWinter/square-packing,
-      MIT licence) proves s(315) > 1792741787/100000000 = 17.92741787 via direct area-density certificate rb315_17.92741787,
-      raising both lower lanes by +0.043448 above 17.88397. Confirmed at V3/C3, reproduced with the producer’s
-      audited C++17 verifier across the full 209/209 local replay plus clean-room 724-file manifest and frontier
-      comparison checks.'
+    source_key: '[de Winter three lower bounds 2026-12-25]'
+    note: 'T-532 (V0/C0, S3 drafted): Joost de Winter (JoostdeWinter/square-packing, three_lower_bounds_dec25/, MIT, no issue) reports s(315) > 73467/4096 = 17.936279296875 by a table of weights on fine cells and on grid lines of spacing 1 - 116/32768 on a board of side 18, checked by a branch-and-bound C program in integer arithmetic, +0.008861426875 above T-440. Nothing here has run the checker or read the argument, so the verified lower bound stays T-440’s (1792741787/100000000).'
     scope: Unrestricted unit-square packing with independent rotations and disjoint interiors.
     evidence:
-    - E-de-winter-1325-lower-report
+    - E-de-winter-three-lower-bounds-report
   verified_lower_bound:
     value: '17.92741787'
     exact_form: 1792741787/100000000
@@ -88,6 +84,7 @@ packing:
   - E-de-winter-1246-220-lower-replay
   - E-de-winter-1325-lower-report
   - E-de-winter-1325-lower-replay
+  - E-de-winter-three-lower-bounds-report
   conflicts: []
   blockers: []
   resources:
@@ -131,9 +128,31 @@ packing:
     local: web/de-winter-1325-review-2026-12-18
     url: https://github.com/JoostdeWinter/square-packing/tree/294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5/lower_bounds_dec18
     retrieved: true
+  - key: '[de Winter three lower bounds 2026-12-25]'
+    role: lower-bound-proof
+    local: web/de-winter-three-lower-bounds-2026-12-25
+    url: https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/three_lower_bounds_dec25
+    retrieved: true
 ---
 # `s(315)` — open
 
+**Reported lower bound, 25 December 2026 (T-532, no issue).** Joost de Winter reports
+$s(315) > 73467/4096 = 17.936279296875$ in `three_lower_bounds_dec25/` of
+`JoostdeWinter/square-packing`, found in that watched repository with no issue
+([packet](../resources/web/de-winter-three-lower-bounds-2026-12-25/README.md)). A table
+of weights, `proofs/s315/cover_315.txt`, on fine cells and on grid lines of spacing
+$1 - 116/32768$ on a board of side 18 is claimed to give every open unit square inside
+weight at least 1 with total mass below 315; a branch-and-bound C program in integer
+arithmetic, changed from Hakan Karakuş’s eight-deletions checker, covers every position
+and tilt, and the source’s guided run ends `PASS` in 93.4 s on two threads.
+It is registered as reported, at `V0/C0`: nothing here has run the checker or read the
+argument, so the reported lane holds $73467/4096$, 0.008861426875 above T-440 and
+0.063720703125 below the grid’s 18, and the verified lower bound stays T-440’s. The
+folder’s README says that the bound for 316 was produced with GPT-6.3 Astra (OpenAI) and
+those for 281 and 315 with Gemini Neon (Google), starting from the package for 316, and
+that Claude Opus 5.6 (Anthropic) repeated the complete checks and wrote its second
+check, all under the direction of Joost de Winter.
+
 **Lower bound raised, 19 December 2026 (T-440, #1325).** Joost de Winter proves
 $s(315) > 1792741787/100000000 = 17.92741787$ via direct area-density certificate
 `rb315_17.92741787`, raising both lower lanes above 17.88397. Confirmed at `V3/C3` in
diff --git a/packing/frontier/n-316.md b/packing/frontier/n-316.md
index 8e78ceed2d..17d9772b77 100644
--- a/packing/frontier/n-316.md
+++ b/packing/frontier/n-316.md
@@ -9,7 +9,7 @@ packing:
   n: 316
   reported_status: open
   status: open
-  source_reviewed: '2026-12-20'
+  source_reviewed: '2026-12-25'
   reported_upper_bound:
     value: '18.0'
     exact_form: '18'
@@ -37,22 +37,17 @@ packing:
     evidence:
     - E-basic-grid-upper
   reported_lower_bound:
-    value: '17.975'
-    exact_form: 719/40
+    value: '17.9945068359375'
+    exact_form: 147411/8192
     kind: counting
     proved_by:
     - de Winter
     proved_year: 2026
-    source_key: '[de Winter nine lower bounds 2026-12-20]'
-    note: 'T-457 (V3/C3, S3): Joost de Winter’s issue #1351 (20 December 2026, JoostdeWinter/square-packing,
-      MIT licence) proves s(316) > 719/40 = 17.975 via pure 1D line measure with a 183-group weighted incompatible-cell
-      clique cover and Karakuş’s nonintegral-board perturbation, raising both lower lanes by +0.001 above 17.974
-      (gap 0.025 to 18). Confirmed at V3/C3, reproduced with both independent C++17 verifiers (line/main.cpp
-      and line/other.cpp + line/other.z) under optimized and strict fatal UBSan builds alongside clean-room
-      exact Fraction audit and 8/8 UBSan mutants rejected.'
+    source_key: '[de Winter three lower bounds 2026-12-25]'
+    note: 'T-532 (V0/C0, S3 drafted): Joost de Winter (JoostdeWinter/square-packing, three_lower_bounds_dec25/, MIT, no issue) reports s(316) > 147411/8192 = 17.9945068359375 by a table of weights on fine cells and on grid lines of spacing 1 - 10/32768 on a board of side 18, checked by a branch-and-bound C program in integer arithmetic, +0.0195068359375 above T-457. Nothing here has run the checker or read the argument, so the verified lower bound stays T-457’s (719/40).'
     scope: Unrestricted unit-square packing with independent rotations and disjoint interiors.
     evidence:
-    - E-de-winter-1351-lower-report
+    - E-de-winter-three-lower-bounds-report
   verified_lower_bound:
     value: '17.975'
     exact_form: 719/40
@@ -91,6 +86,7 @@ packing:
   - E-de-winter-1330-lower-replay
   - E-de-winter-1351-lower-report
   - E-de-winter-1351-lower-replay
+  - E-de-winter-three-lower-bounds-report
   conflicts: []
   blockers: []
   resources:
@@ -139,9 +135,33 @@ packing:
     local: web/de-winter-1351-review-2026-12-20
     url: https://github.com/JoostdeWinter/square-packing/tree/f3e1105391d6889626bdf975f6d111bbdcd1a269/eight_deletions_dec20
     retrieved: true
+  - key: '[de Winter three lower bounds 2026-12-25]'
+    role: lower-bound-proof
+    local: web/de-winter-three-lower-bounds-2026-12-25
+    url: https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/three_lower_bounds_dec25
+    retrieved: true
 ---
 # `s(316)` — open
 
+**Reported lower bound, 25 December 2026 (T-532, no issue).** Joost de Winter reports
+$s(316) > 147411/8192 = 17.9945068359375$ in `three_lower_bounds_dec25/` of
+`JoostdeWinter/square-packing`, found in that watched repository with no issue
+([packet](../resources/web/de-winter-three-lower-bounds-2026-12-25/README.md)). A table
+of weights, `n316/cover_316.txt`, on fine cells and on grid lines of spacing
+$1 - 10/32768$ on a board of side 18 is claimed to give every open unit square inside
+weight at least 1 with total mass below 316; a branch-and-bound C program in integer
+arithmetic, changed from Hakan Karakuş’s eight-deletions checker, covers every position
+and tilt, and the source’s guided run ends `PASS` in 309.3 s on two threads.
+It is registered as reported, at `V0/C0`: nothing here has run the checker or read the
+argument, so the reported lane holds $147411/8192$, 0.0195068359375 above T-457 and
+0.0054931640625 below the grid’s 18, and the verified lower bound stays T-457’s. Hakan
+Karakuş’s #1447 claims $s(316) = 18$, which waits on the owner (`think-qpaz`); this
+bound is below that value and contradicts nothing.
+The folder’s README says that the bound for 316 was produced with GPT-6.3 Astra (OpenAI)
+and those for 281 and 315 with Gemini Neon (Google), starting from the package for 316,
+and that Claude Opus 5.6 (Anthropic) repeated the complete checks and wrote its second
+check, all under the direction of Joost de Winter.
+
 **Lower bound raised, 20 December 2026 (T-457, #1351).** Joost de Winter proves
 $s(316) > 719/40 = 17.975$ via pure 1D line measure with a 183-group weighted
 incompatible-cell clique cover and Karakuş’s nonintegral-board perturbation, raising
diff --git a/packing/frontier/results.yaml b/packing/frontier/results.yaml
index 9d8fda7fc3..a072a4c080 100644
--- a/packing/frontier/results.yaml
+++ b/packing/frontier/results.yaml
@@ -71120,6 +71120,92 @@ results:
       6,145 evaluations (39 CPU-hours by the source) or a clean-room exact check of the
       table, with a distinct-family review, would advance it toward V3/C3; a human
       oversight record would reach V4/C4.
+  - id: T-532
+    kind: lower-bound
+    registered: '2026-12-25'
+    landed: '2026-12-25'
+    headline: de Winter reports board-weight lower bounds at `n = 281, 315, 316`
+    claim: |
+      Joost de Winter (25 December 2026, JoostdeWinter/square-packing, three_lower_bounds_dec25/, MIT, no issue; GPT-6.3 Astra, Gemini Neon and Claude Opus 5.6 disclosed) reports three strict lower bounds for unrestricted unit-square packing: s(281) > 278171/16384 = 16.97821044921875, s(315) > 73467/4096 = 17.936279296875 and s(316) > 147411/8192 = 17.9945068359375, above T-441's 1697/100 by 0.00821044921875, T-440's 1792741787/100000000 by 0.008861426875 and T-457's 719/40 by 0.0195068359375.
+
+      Each is a weight on fine cells and on grid lines of spacing slightly below one, on a board of side 17 at 281 (spacing 1 - 42/32768) and 18 at 315 and 316 (1 - 116/32768 and 1 - 10/32768), under which every open unit square inside weighs at least 1 and the board less than n. A branch-and-bound C program in integer arithmetic, changed from Hakan Karakuş's eight-deletions checker after asa.jp's and de Winter's, covers every position and tilt, and the source's guided runs end PASS in 170.1 s, 93.4 s and 309.3 s on two threads.
+
+      Nothing here has run the checkers or read the argument; T-532 stands at V0/C0, and the verified lanes stay T-441's, T-440's and T-457's.
+    scope:
+      n_values:
+      - 281
+      - 315
+      - 316
+    verification: V0
+    confirmation: C0
+    significance:
+      score: 3
+      rationale: >-
+        S3, as T-441 and T-457 were at these counts: raises the reported lower lanes of
+        three open counts below 325, 281 = 17² − 8, 315 = 18² − 9 and 316 = 18² − 8, by
+        0.0082, 0.0089 and 0.0195, leaving gaps of 0.0218, 0.0637 and 0.0055 to the grid,
+        and settles none of them.
+      scored: '2026-12-25'
+      by: lane-n-1225b registration for think-jpdt (draft), for the stage 4 review to confirm or change
+    novelty: previously-published
+    attribution:
+      source_keys:
+      - '[de Winter three lower bounds 2026-12-25]'
+      published: '2026-12-25'
+    composition: >-
+      One cited entry, the source's report (E-de-winter-three-lower-bounds-report,
+      reported_method: exact-algebraic), which states the three bounds and sets both
+      rungs. By epistemics.md's predicates, V3 needs a retained certificate with a passing
+      replay and none has run, so V0, declared with the notes; no review has read the
+      argument, so C0.
+    evidence:
+    - E-de-winter-three-lower-bounds-report
+    artifacts:
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/README.md
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/README.md
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/NOTICE.md
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/n316/NOTE.md
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/proofs/s281/cover_281.txt
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/proofs/s315/cover_315.txt
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/n316/cover_316.txt
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/evidence/guided_281_315.txt
+    - packing/resources/web/de-winter-three-lower-bounds-2026-12-25/source/three_lower_bounds_dec25/evidence/guided_316.txt
+    unfinished_confirmations:
+      - what: >-
+          Guided replay of verify_all.py (281, 315) and n316/verify.py (316) from the
+          retained copy of three_lower_bounds_dec25/ at
+          JoostdeWinter/square-packing@4d6eee8, with the three guide.xz files fetched from
+          the pin and checked against the packet's manifest, and the two rejection suites;
+          runnable, the source pricing it at minutes, and not run at intake.
+        rung: C3
+        link: think-tx37
+        estimated_cost:
+          cpu_hours: 0.32
+          basis: >-
+            The source's evidence/guided_281_315.txt and guided_316.txt: 170.1 s, 93.4 s and
+            309.3 s of wall on two threads, 572.8 s in all; n316/README.md gives 256.0 s on
+            five threads for 316, about 0.326 CPU-hours.
+          priced: '2026-12-25'
+    notes: >-
+      Registered on 25 December 2026 for the import bead think-jpdt (Joost de Winter, no
+      issue; found by the sweep in a watched repository) at V0/C0 with S3 drafted, as
+      reported, before any review. One entry for the three bounds of one folder, as T-457
+      registers nine. V0 because no replay has run here and no numerical method or
+      unavailable proof fits; C0 because no review has read the argument.
+
+      Updates the reported_lower_bound of packing/frontier/n-281.md, n-315.md and n-316.md
+      while keeping their verified_lower_bound at T-441 (1697/100), T-440
+      (1792741787/100000000) and T-457 (719/40). At 281 and 316 these bounds are below the
+      exact values s(281) = 17 and s(316) = 18 that #1447 claims, which wait on the owner
+      (think-qpaz); a lower bound below a claimed value contradicts nothing. The replay is
+      think-tx37 under think-jpdt.
+    next_rung: >-
+      A guided replay of the three tables by the source's checkers (about 0.32 CPU-hours
+      by the source) with two mutated tables refused, and the stage 4 review that reads
+      n316/NOTE.md, the changes for an odd side and a wider spacing, and the C enclosures
+      against Karakuş's eight-deletions checker, would lift T-532 to V3/C3; a clean-room
+      checker of the tables, or a full-mode replay that reads no guide, would be a second
+      route; a human oversight record would reach V4/C4.
 
 # Generated by python -m devtools.regularized_drawings from the regularized layer's
 # index (packing/atlas/known-best/regularized/index.json); do not edit by hand.
diff --git a/packing/frontier/source-coverage.yaml b/packing/frontier/source-coverage.yaml
index 5410799bd1..59f12407b3 100644
--- a/packing/frontier/source-coverage.yaml
+++ b/packing/frontier/source-coverage.yaml
@@ -17454,6 +17454,39 @@ sources:
     declared class samples passed with 0 defects; full 5.3 CPU-h replay and explicit
     licence/attribution pending (F1, F2). Keeps verified lane at T-461, T-440, T-438. Zero
     third-party source bytes retained in Git under OR-18.
+- id: de-winter-three-lower-bounds-2026-12-25
+  title: >-
+    Joost de Winter’s board-weight lower bounds at 281, 315 and 316 (no issue)
+  role: source-repository
+  url: https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/three_lower_bounds_dec25
+  local: resources/web/de-winter-three-lower-bounds-2026-12-25/
+  source_key: '[de Winter three lower bounds 2026-12-25]'
+  scope:
+    n_values:
+    - 281
+    - 315
+    - 316
+  reviewed: '2026-12-25'
+  source_date: '2026-12-25'
+  disposition: current-report
+  replay_disposition: case-specific
+  represented_by:
+  - frontier/results.yaml
+  - frontier/n-281.md
+  - frontier/n-315.md
+  - frontier/n-316.md
+  - resources/web/de-winter-three-lower-bounds-2026-12-25/README.md
+  evidence:
+  - E-de-winter-three-lower-bounds-report
+  notes: >-
+    T-532 (V0/C0, S3 drafted, Joost de Winter, no issue; import bead think-jpdt):
+    s(281) > 278171/16384, s(315) > 73467/4096 and s(316) > 147411/8192 at
+    JoostdeWinter/square-packing@4d6eee8 (three_lower_bounds_dec25/, first in acb23a7,
+    last changed in 4a6ea01; MIT, the checkers changed from Hakan Karakuş's Apache-2.0
+    eight-deletions code), by tables of weights checked by a branch-and-bound C program,
+    neither run nor read here. Keeps the verified lane at T-441, T-440 and T-457.
+    Retained: 40 of 44 files; the three guide.xz subdivision trees, 48,101,576 bytes, are
+    pinned by digest under OR-18. The replay is think-tx37.
 selected_overrides:
 - n: 29
   source_id: pingyou-pr622-certificate-2026-10-15
diff --git a/packing/release-records/no-public-change/2026-12-25-lane-n-1225b-jpdt-t532.yaml b/packing/release-records/no-public-change/2026-12-25-lane-n-1225b-jpdt-t532.yaml
new file mode 100644
index 0000000000..0568e397c6
--- /dev/null
+++ b/packing/release-records/no-public-change/2026-12-25-lane-n-1225b-jpdt-t532.yaml
@@ -0,0 +1,32 @@
+components:
+  - paper:n11-lower-bounds-explainer
+  - paper:n11-optimality-review
+  - paper:n11-threshold-bound-review
+  - paper:square-packing-methods-survey
+paths:
+  - packing/frontier/results.yaml
+  - packing/frontier/source-coverage.yaml
+outputs:
+  - papers/n11-lower-bounds-explainer.html
+  - papers/n11-lower-bounds-explainer.md
+  - papers/n11-optimality-review.html
+  - papers/n11-optimality-review.md
+  - papers/n11-threshold-bound-review.html
+  - papers/n11-threshold-bound-review.md
+  - papers/square-packing-methods-survey.html
+  - papers/square-packing-methods-survey.md
+reason: >-
+  Intake lane N of 25 December 2026, second slice (lane-n-1225b, think-jpdt under
+  think-sy2r): Joost de Winter's three_lower_bounds_dec25/ of JoostdeWinter/square-packing
+  is retained at 4d6eee8 (no issue) and registered as reported, T-532 at V0/C0 with S3
+  drafted, for s(281) > 278171/16384, s(315) > 73467/4096 and s(316) > 147411/8192, with
+  its coverage entry. The reported lower lanes of n = 281, 315 and 316 move; no verified
+  bound, status, house or credit holder of a paper's count changes, and T-532 is
+  previously-published, so no novelty count moves. Expected: the optimality review, the
+  threshold-bound review and the methods survey render byte-identical, and the
+  explainer's Markdown and HTML differ from the baseline in one line, its register count,
+  "one of 531 results the framework has registered so far" reading 532. The count follows
+  the site's data and is not a revision of the paper. The measurement is the
+  coordinator's: devtools.compare_paper_renders against eae9cf0ff7, twice from this tree
+  and once with eae9cf0ff7's copies of the two paths above swapped in. No PDF was
+  printed. Every paper keeps its version: v0.4.36, v0.1.11, v0.1.4 and v0.2.7.
diff --git a/packing/resources/bibliography.yaml b/packing/resources/bibliography.yaml
index 991181640d..2a178169e0 100644
--- a/packing/resources/bibliography.yaml
+++ b/packing/resources/bibliography.yaml
@@ -8462,6 +8462,14 @@ sources:
     dated: '2026-12-25'
     lineage: independent
     credit: de Winter after Vachharajani, asa.jp, Karakus
+    ai_assistance:
+      sentence: >-
+        The folder’s README says that the bound for 316 was produced with GPT-6.3 Astra
+        (OpenAI) and those for 281 and 315 with Gemini Neon (Google), starting from the
+        package for 316, and that Claude Opus 5.6 (Anthropic) repeated the complete checks
+        and wrote its second check, all under the direction of Joost de Winter.
+      marker: Gemini Neon
+      anchor: T-532
     note: >-
       JoostdeWinter/square-packing at 4d6eee8452be (three_lower_bounds_dec25/, first in
       acb23a7 and last changed in 4a6ea01 on 25 December 2026; MIT, the checkers changed
@@ -8476,7 +8484,8 @@ sources:
       the checker to Poojan Vachharajani, asa.jp (#1399) and Hakan Karakuş (#1424) and
       says 316 was produced with GPT-6.3 Astra, 281 and 315 with Gemini Neon from the
       package for 316, and that Claude Opus 5.6 repeated the checks and wrote
-      second_check/, all under the direction of Joost de Winter. Retained in
+      second_check/, all under the direction of Joost de Winter. Registered as T-532
+      (V0/C0, S3 drafted; the verified lanes stay T-441, T-440 and T-457). Retained in
       web/de-winter-three-lower-bounds-2026-12-25/ (40 files; the three guide.xz
       subdivision trees, 48,101,576 bytes, pinned by digest under OR-18).
   - key: '[Erdős–Graham 1975]'
-- 
2.43.0
```

2026-12-25 19:10Z (coord-1225, after review C1 and C5 of PR 1451): the 18:50Z note is inexact, and this replaces it. verify_all.py parses its mode, then in every mode hashes every file SHA256SUMS lists, so without the guides it stops at the first guide line (n316/guide.xz) before either proof starts. A guide-free replay from the retained copy runs, in the folder: `grep -v 'guide\.xz$' SHA256SUMS | sha256sum -c` (36 lines, the programs among them); then `python3 -B verifier/verify.py proofs/sN/cover_N.txt --target N full` for N = 281 and 315, comparing the printed SHA256 with SHA256SUMS; and `python3 -B n316/verify.py` (full by default when no guide is present; it checks its own table digest and reads no manifest). The packet README says so since the commit after b466952a4d.

2026-12-25 20:58Z (coord-1225): lane-n-1225b finished at the merge of PR 1451 and its worktree is gone; the coordinator takes the delegate. Issue #1453 (JoostdeWinter, 20:35:24Z) now reports the 315 bound alone, s(315) > 73467/4096 = 17.936279296875 against T-440's 17.92741787, citing this bead and the folder at tree/main (head 4d6eee8452be668e85e58aa1da9be3ebe4be094e by ls-remote at 20:59Z, the packet's pin). It says 281 and 316 are left out because #1447 claims s(281) = 17 and s(316) = 18. Its stage 1 record is entered on PR 1452 with this bead as the answer bead; registration stays held on owner decision 20 (think-6vw5).

2026-12-25 21:21Z (coord-1225), after review C4 and C5 of PR 1452: the ls-remote read in the note above was by 20:58:48Z, as #1453's entry says (20:58Z); this replaces 20:59Z. The title now names #1453 at 315. When stage 3 is redone, the held patch above changes where it says the folder came with no issue: the evidence limitations and the notes and prose of n-281, n-315 and n-316 name #1453 for 315, and the packet README's 'No issue reports the folder' and its Request row, the bibliography note ('no issue, import bead think-jpdt') and packing/resources/README.md's entry are updated to name it. Those files are on main as of PR 1451 and are left unchanged by PR 1452, whose change is records only.

2026-12-27 01:57Z (coord-1225, daily pass): claim renewed by the coordinator of the intake pass, which continues; #1453's registration waits on the owner's question whether a result resting on a coverage checker outside Lean is registered before that checker is audited (think-6vw5). Nothing else changed.

2026-12-27 02:40Z (coord-1225, daily pass): T-532 is now taken by #1467's packing of 72 (lane-t-1227, ae21137787), merged into claude/determined-rubin-yjfy2a for this pass's pull request. This bead's held stage 3 commit, which also calls its entry T-532, takes the next free id when it lands, T-533 or later as main then stands. Nothing else changed.
