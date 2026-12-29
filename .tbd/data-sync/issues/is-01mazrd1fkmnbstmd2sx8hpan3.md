---
type: is
id: is-01mazrd1fkmnbstmd2sx8hpan3
title: "Import Joost de Winter: s(58) = 8 by a directional-selector table with per-piece shifts (#1485)"
kind: task
status: closed
priority: 2
version: 8
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T01:59:54.099Z
updated_at: 2026-12-29T11:21:51.205Z
started_at: 2026-12-29T02:00:12.325Z
closed_at: 2026-12-29T11:21:51.205Z
close_reason: "Answered: the import closed its issue on 29 December 2026 (stage 7 of PR 1495, recorded by PR 1497, merged as 745fbc471c and verified live on think-v1wz). The lane that held it (lane-am-1229 or lane-aq-1229) finished with PR 1495's merge, and coord-1225 closes it at handoff. The owner's open items from its notes are carried on think-ko1d; the review and replay stay on their own beads (think-x5cg, think-rojb, think-6y7b, think-t61q, think-qhng, think-mbrl, think-hxer as applicable). check_bead_tree --before-close: no record on main names it and it has no live child."
resolution: null
duplicate_of: null
---
JoostdeWinter's computer-assisted proof that s(58) = 8, the last open case of s(k^2-6) = k (k >= 6), folder s58_proof of JoostdeWinter/square-packing.

Issue: https://github.com/jlevy/squares/issues/1485, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

2026-12-29 02:14Z (lane-am-1229, intake pass of 29 December 2026 under think-sy2r, coord-1225): stage 1 triage of jlevy/squares#1485, read-only.

Issue: opened 08:31:28Z on 28 December 2026 by JoostdeWinter; no comment and no label when read at 02:04Z on 29 December (gh api).

1. Pin. JoostdeWinter/square-packing at c1e86ec56c124257a32ed5da6a04dd1cafee2b07 (08:30:34Z on 28 December 2026, "Update the readme files of the proofs for 58, 93 and 217"), the commit the issue names; the folder s58_proof/ is unchanged at the head 591f56ddbdb4 (git diff empty). It is the last of four commits that build the folder: ce10ef4 (06:41:26Z, adds s58_proof/ and s93_s217_proof/, 28 files), 3b869ec (08:15:10Z, corrects Step 5 and clarifies Steps 4, 6 and 7 of PROOF.md), fa7d921 (08:26:09Z, one sentence of README.md and a comment of search/find_tree.cpp) and c1e86ec. None carries a Co-Authored-By trailer. s58_proof/ at the pin: 19 files, 1,363,647 bytes (PROOF.md 16,370; PROOF.pdf 103,577; README.md 6,042; LICENSE 1,072, MIT, Joost de Winter; SHA256SUMS 1,383; data58.txt 48,160; tree58.bin 977,506; verify.cpp 24,164; figures/ 2; search/ 3; tests/ 5). The three digests the issue states match the files (verify.cpp e35ae52f…, data58.txt 2d57a0ef…, tree58.bin 0b8e38aa…), and all 17 lines of SHA256SUMS pass. Read from a bare clone (git ls-remote at 02:05Z: head 591f56ddbdb416f62257b5b25cbd105a5f668aa9) and an archive of the folder; nothing built or run.

2. Claims. (a) s(58) = 8 for freely rotated unit squares with contact allowed: the 8 x 8 grid less six squares above; below, a table of 843 rows of weights on directional selectors (a point (X, h) on a piece [a, b] of a line, with a shift f given by its values at 14 vectors and linear between neighbouring directions), extended by the 8 symmetries of the board, of total weight M = 57.876430 (rounded up; the program prints 57.876429343), with every tilted closed unit square in the open board (0, 8)^2 claiming at least theta = 0.998015276, so 58 theta = 57.884886 > M (quotient M/theta = 57.991526518 < 58); Lemma 1 (two disjoint tiles never claim one selector, by a separating line) carries the count. The decision is verify.cpp (360 lines, int64 and int128): 8,453 starting boxes refined by tree58.bin to 1,959,237 boxes, each bounded at its 8 corners by Lemma 3 (concavity in each variable), 0 failed, 18 s on one core (g++ 13 and clang 18), 222 s with overflow traps. (b) As a consequence with other reports, s(k^2 - 6) = k for every k >= 6 (k = 6, T-464; 7, T-530; 9, T-424; 10, T-425; 11 to 31, T-426 with T-421 at 190; k >= 24 by s(k^2 - 8) = k, T-540). (c) Supporting tests stated, not part of the proof: tests/packings.py (best known packings of 50 to 55 squares), pairs.py (60,000 random touching pairs), random_tiles.py (least claim found 0.998293), boxes.cpp (20,000 more directions; 200,000 random positions all in boxes; 6,000 random boxes; 40 one-row-dropped tables and a threshold 0.0005 higher all fail). "Not done: no Lean proof, and no person has reviewed the argument yet." Credit: Joost de Winter; "Claude Opus 5.6 (Anthropic) did the work: the free selectors, the search, the check and the text"; selectors used before in #1290 and lower_bounds_dec18, on whole lines by Hakan Karakuş (#1333), two shifts by Poojan Vachharajani (#1444).

3. Against the register (main ac303ae4af). n = 58 is open: lower lanes 159607/20000 = 7.98035 (T-441, V3/C3, #1330, the same author), upper lanes 8 (the grid). No other report of s(58) = 8 in result-requests.yaml, the register or intake-watch.yaml. Hakan Karakuş's 19951/2500 = 7.9804 (Hakkush-07/square-packing e00f2f5, 24 December, read under think-c2ve, not registered) is the only other open lower bound at 58. The report-order ledger is for upper bounds, so it decides nothing here. Kind optimality (epistemics.md, Result Kinds). A new entry, scope n = 58; monotonicity adds no count (s(59) to s(64) = 8 are held). The family statement (b) is a consequence resting on T-530 (V0/C0) among others; the record holds no family entry for it.

4. Price. Replay with the source's code: verify.cpp on data58.txt and tree58.bin, 18 CPU-s by the source (222 CPU-s with overflow traps), after a hand audit of PROOF.md Steps 1 to 7 and verify.cpp; with controls (one-row-dropped table, raised threshold), that is V3/C2 as T-541 and T-542 were, a stage 4 review item, not run in an intake lane (the pass's rule: no source program runs as delivered). Without the source's code: nothing maintained decides it. No module under packing/devtools, packing/sqpack or packing/cases reads a directional-selector table, and frontier/verifiers.yaml names none; the precedents were decided by review-lane programs (#1290's r1290_s94_check.cpp for its D4 charge system, #1333's cleanroom_1333.py, #1330's producer replay), none for this per-piece-shift format, and T-547's selector certificates (#1447) stand at V0/C0 with their checker unaudited (think-qpaz). A maintained independent checker is a W7 slice (consumers T-547, T-531's shifted rows and this table and #1486's two): read the table, compute M exactly, derive a tile's claim from the definition by Lemma 2's directions, and bound the claim over boxes of (x, y, t) by its own rigorous method and subdivision, with controls. Estimate: about one working day to write and test; under 0.5 CPU-hour to run at 58 (estimate, not measured). Owned by the validation bead this lane opens for #1485 and #1486.

5. Disposition: stages 2 and 3 in this pass, as the runbook's stage 3 and owner decision A3 of 27 December (think-752p: register un-audited C and Lean claims at V0/C0 or V0/C1) give, as T-547 was registered: a packet at c1e86ec, and the result registered as reported at V0/C0 with the review, replay and W7 checker in the validation bead. For the owner, not decided here: whether a result resting on an unaudited C++ checker is registered before the audit (A3 says yes; the earlier framing of think-qpaz and think-6vw5 was audit first), the family statement s(k^2 - 6) = k for k >= 6 as an entry of its own, and the credit (Joost de Winter, with Claude Opus 5.6 disclosed as doing the work).

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1485.md.
## Stages 2 and 3, 2026-12-29 (lane-am-1229, branch lane-am-1229 in /home/user/wt-am, not pushed)

Registered immediately at V0/C0 under owner decision A3 of 27 December (think-752p) and stage 3 of result-import.md, in a separate commit so the coordinator can drop the registration and keep the packet. Registration before any audit is held for the owner to confirm, as T-546 to T-550 were.
- Commits on lane-am-1229: 599bc52232 (stage 1 records), 0445769382 (packets), 15c416aed7 (registration, droppable). Validation: packing-validate --records exit 0 (54 of 112 steps, the records tier), 528 affected tests passed (48 skipped), check_release_impact clean with two no-public-change records (2026-12-29-lane-am-1229-de-winter-packets, 2026-12-29-lane-am-1229-register-t576-t579).
- Packet: packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/ (shared with think-pae0), by devtools.acquire_source at c1e86ec56c124257a32ed5da6a04dd1cafee2b07, git tree 936eda4290cf; 27 files in the manifest, 23 retained (1,015,885 bytes; data93.txt and data217.txt as deterministic gzip), pinned only: tree58.bin, tree93.bin, tree217.bin (OR-18; a wrong tree fails the check) and s58_proof/PROOF.pdf. acquire_source --check: PACKET_MATCHES_ITS_CONTRACT. check_added_blobs --base origin/main --staged: PASS, 1,855,767 bytes as a thin pack.
- Record: T-576 (s(58) = 8, optimality, V0/C0, S5, landed 2026-12-29), evidence E-de-winter-1485-s58-report, bibliography key [de Winter selectors 58 93 217 2026-12-28] (credit "de Winter after Karakus, Vachharajani", provisional, owner's), source-coverage de-winter-1485-1486-selectors-2026-12-28, n-058.md reported lane to 8 (reported_status proved, status open, verified lane T-441 unchanged), requests entry #1485 at triage done, watch read of JoostdeWinter/square-packing through 591f56d. unfinished_confirmations: C2 on think-x5cg (0.005 to 0.07 CPU-h by the source's receipts), C3 on think-x5cg (W7 checker, about 0.5 CPU-h estimated).
- Ack draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1485.md (names T-576 at V0/C0).

2026-12-29 (coord-1225, review A of PR 1497, finding A3): the owner items above are carried on the open bead think-ko1d, which holds them once this answer bead closes after PR 1497 merges.
