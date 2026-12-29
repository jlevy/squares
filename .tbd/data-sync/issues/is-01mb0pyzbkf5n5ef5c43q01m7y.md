---
type: is
id: is-01mb0pyzbkf5n5ef5c43q01m7y
title: "Intake of #1498: s(775) = 28 and s(832) = 29 (de Winter, the #1496 checker), so s(k^2 - 9) = k for every k >= 28"
kind: task
status: in_progress
priority: 1
version: 3
delegate: lane-as-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T10:53:59.027Z
updated_at: 2026-12-29T12:02:50.726Z
started_at: 2026-12-29T10:54:06.429Z
---
Issue #1498 by JoostdeWinter, opened 2026-12-29T09:59:52Z: two exact values by cell-and-segment weight tables of side 1/24 (totals 774.966427 at side 28 and 831.925000 at side 29; 3,048,192 and 3,499,200 starting boxes, 0 unresolved), checked by a verify.c the author says is identical in its mathematical part to #1496's (from '#include <stdint.h>' to the line before '#ifndef NO_MAIN'). Files: JoostdeWinter/square-packing tree/main/s775_s832_proof. Builds on PR 1499 (T-586, T-587, #1496); stages 1-3 (triage, packet, registration as reported under owner decision A3) on a branch from PR 1499's head, opened as its own PR once PR 1499 merges. The audit of verify.c is shared with think-6uza.

## Notes

lane-as-1229, 2026-12-29 (intake pass of 29 December 2026, epic think-sy2r, coord-1225): stages 1 to 3 of jlevy/squares#1498 on branch lane-as-1229 from be2af2aa34 (PR 1499's head), worktree /home/user/wt-1498. Nothing of the source was built or run; every check below is a program this lane wrote, run with -I on the retained files.

Issue. Opened 2026-12-29T09:59:52Z by JoostdeWinter; no comment and the intake label when read at 10:54Z, 11:09Z and 11:23Z. Asks to register s(775) = 28 and s(832) = 29 and says the family s(k^2 - 9) = k then holds for every k >= 28 with #1496, #1490 and T-548.

Pin. JoostdeWinter/square-packing at 2b8a0ac8d28a4c70e0114b2bccb360b3d5e08ad4 (09:48:23Z, "Add proofs of s(775) = 28 and s(832) = 29", Co-Authored-By Claude Opus 5.6), the head by git ls-remote at 10:55Z and again at 11:23Z, the only commit touching s775_s832_proof/; read from a bare clone (GitHub's REST API refused the repository; anonymous git read works). 41 files in scope (LICENSE + folder), 39 retained (2,509,735 bytes), SquareMath-775-832.pdf pinned by digest, LICENSE pinned identical to de-winter-s952-exact-2026-12-28's copy. All 39 SHA256SUMS lines pass. acquire_source --check: PACKET_MATCHES_ITS_CONTRACT.

Checks (packet checks/, programs written here, run with -I). mass.py: both boards rebuilt from quarter and line tables; d = 2^32, every entry unsigned; side 28 mass 479297586320905/618475290624 = 774.966427256, n - mass = 20763912695/618475290624; side 29 mass 128631264080093/154618822656 = 831.925000272, n - mass = 11596369699/154618822656; A, L, Z and the closed form agree with SquareMath-775-832.pdf page 2; #1496's side30.txt and #1490's table.txt reproduce T-586's and T-579's masses; nine altered tables refused for each side. transcripts.py: starting boxes 3,048,192 and 3,499,200; ten full-run logs PASS (each start column once, 0 open, totals = README/Replay.md, every column row = reference.py, last-row wall within 1 s of the prose); the two upstream logs are partial runs of one column each (side 28 col 13, side 29 col 14), as Replay.md says. The logs hold whole wall-clock seconds (time(NULL) - t0); CPU seconds appear only in README.md and Replay.md. checker_diffs.py: verify.c lines 46-602 equal #1496's verify.c lines 42-598 byte for byte (557 lines, 34,809 bytes, sha256 11edeab8...), control detected; outside the range the ordinary build differs in two statement runs (accepted sides 28/29 for 30/41; deficit floor c != 9 for c < (N == 30 ? 9 : 10), plus the read of the '# GPT-6.3 Astra' attribution line); the guided build (Q24_GUIDED, guidance.h) adds 7 runs; GNU diff 39 changed lines (header comment 12, main 27).

Register. T-588 s(775) = 28 and T-589 s(832) = 29, kind optimality, V0/C0 under A3, S5 each (T-586's reasoning: extends T-548's S5 family), credit "de Winter after asa.jp"; evidence E-de-winter-1498-s775-report and E-de-winter-1498-s832-report; coverage de-winter-1498-s775-s832-exact-2026-12-29; #1498 at triage done, validation think-6uza. Bounds held before: at 775 G-001 27.854158, T-180 27.892290 (V3/C3), T-584 sqrt 780 = 27.928480 (V0/C0), T-543 27.936310 (V3/C2), T-550 27.96 (V0/C0, its bounds.csv); at 832 G-001 28.859301, T-180 28.896296, T-584 sqrt 837 = 28.930952, T-462 28.9340142 (V3/C2), T-543 28.948510, T-550 28.96. No exact value at either count. 776..784 and 833..841 all already exact by family statements (T-540; T-442/T-443; T-426/T-427; T-298; T-081; T-064; T-086; T-084; area). G-007 down from 775 gives only k^2 + 46 for 23..26 and from 832 only k^2 + 48 for 24..27, all held; up only the grid bounds. Family s(k^2 - 9) = k for k >= 28 would rest on T-588, T-589, T-586, T-579, T-548 (all V0/C0); not registered apart.

Watch. Per the coordinator's addition, the JoostdeWinter/square-packing read that named think-pwx9 at 591f56d now reads through 2b8a0ac with no bead (the file's header: a bead only while a packet does not yet retain what the commits hold; all five folders are retained, s41_proof by de-winter-1489-s41-exact-2026-12-28 on main), naming 1dd4188 (#1496) and 2b8a0ac (#1498); the 2b8a0ac entry the retain commit appended is folded into it. Lane AR's 1dd4188 read (on PR 1499) is now redundant and is left for the coordinator.

Commits on lane-as-1229 (not pushed): 6060d5850f (retain: packet, bibliography key, census spans, resources README, requests entry at triage pending, watch read, packet release record); 073ab6951b (register: T-588, T-589, evidence, coverage, requests at triage done, the watch read moved to 2b8a0ac with no bead, regenerated RESULTS/INVENTORY/VERIFIERS/T-007 audit/URL registry, register release record); c5e82133b8 (release: re-pin DATA_REVISION to 073ab695, release.py alone).

Release. devtools.compare_paper_renders against be2af2aa34 with /usr/bin/google-chrome: the requests-only change leaves all four papers byte-identical; the registration leaves three byte-identical and changes only the explainer's register count, 587 to 589, one line in its .md and .html (also measured one path at a time: only results.yaml moves it). Records 2026-12-29-lane-as-1229-de-winter-s775-s832-packet.yaml and 2026-12-29-lane-as-1229-register-t588-t589.yaml; check_release_impact --baseline-ref be2af2aa34: every candidate has a reviewed disposition; release_pin --check: the pin is the last data commit, 073ab6951bd5.

Validation at c5e82133b8. packing-validate --records: 54 of 54, exit 0 (a first run failed check_prose_ceremony on T-588's notes paragraph of 854 characters, fixed by splitting both entries' notes by topic). The fifteen named test files: 1,535 passed in 735 s at -n 4. No byte budget failed; no ceiling moved.

Drafts (not posted): /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1498.md, news-1498-t588-t589.yaml, announcement-1498.md.

Owed elsewhere: think-6uza needs a note (not written here, as briefed) that #1498's identity claim holds over the 557-line range, that main adds two statements to read, and that the replay of side28.txt and side29.txt is owed at 0.19 to 0.46 and 0.23 to 0.53 CPU-hours by the source's README. Open for the owner: registration before audit under A3; S5 for both; the family statement for k >= 28, resting on V0 parts; credit "de Winter after asa.jp".
