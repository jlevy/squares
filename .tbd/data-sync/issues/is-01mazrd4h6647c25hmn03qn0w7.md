---
type: is
id: is-01mazrd4h6647c25hmn03qn0w7
title: "Import Joost de Winter: s(952) = 31, so s(k^2-9) = k for every k >= 31, by a weighted cell-and-segment table (#1490)"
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
created_at: 2026-12-29T01:59:57.221Z
updated_at: 2026-12-29T11:21:53.021Z
started_at: 2026-12-29T02:00:13.073Z
closed_at: 2026-12-29T11:21:53.021Z
close_reason: "Answered: the import closed its issue on 29 December 2026 (stage 7 of PR 1495, recorded by PR 1497, merged as 745fbc471c and verified live on think-v1wz). The lane that held it (lane-am-1229 or lane-aq-1229) finished with PR 1495's merge, and coord-1225 closes it at handoff. The owner's open items from its notes are carried on think-ko1d; the review and replay stay on their own beads (think-x5cg, think-rojb, think-6y7b, think-t61q, think-qhng, think-mbrl, think-hxer as applicable). check_bead_tree --before-close: no record on main names it and it has no live child."
resolution: null
duplicate_of: null
---
JoostdeWinter's computer-assisted proof that s(952) = 31 (total weight 2299914148327/2415919104 < 952), which with asa.jp's #1450 gives s(k^2-9) = k for k >= 31.

Issue: https://github.com/jlevy/squares/issues/1490, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

2026-12-29 02:14Z (lane-am-1229, intake pass of 29 December 2026 under think-sy2r, coord-1225): stage 1 triage of jlevy/squares#1490, read-only.

Issue: opened 21:50:11Z on 28 December 2026 by JoostdeWinter; no comment and no label when read at 02:04Z on 29 December (gh api). It links tree/main/s952_proof, a branch and no commit.

1. Pin (this lane's). JoostdeWinter/square-packing at 591f56ddbdb416f62257b5b25cbd105a5f668aa9 (21:41:15Z on 28 December 2026, committed 21:41:24Z, "Add a candidate proof that 952 unit squares need side 31", with a Co-Authored-By trailer naming Claude Opus 5.6), the head by git ls-remote at 02:05Z on 29 December and the only commit that touches s952_proof/ (18 files, 2,070 added lines, two of them in the root README). The folder: 17 files, 1,242,595 bytes: README.md 6,997; SHA256SUMS 1,329; SquareMath-952-Exact.pdf 63,769 and .tex 11,290; extend/CHECK24.md 9,718 and Crossing.md 8,992; logs/diagnostics.log 355 and full.log 1,682; replay.cmd 182; replay.py 5,113; rigorous/CORE-PROOF.md 39,284 (byte-identical to PROOF.md of asa20261224/squares-k2-minus-9 at fe374ed, by cmp) and LICENSE-asa.txt 1,063 (MIT, asa.jp); table.txt 1,051,244; tests/probe.c 1,088, run_tests.py 3,918 and vertical.py 2,691; verify31.c 33,880. All 16 SHA256SUMS lines pass. The folder has no LICENSE of its own; the root LICENSE (1,072 bytes, MIT, Joost de Winter, since 9bf5d9b of 17 October 2026, the same blob as s58_proof/LICENSE) covers it, and verify31.c and rigorous/LICENSE-asa.txt carry asa.jp's MIT notice for the adapted checker. Read from a bare clone; nothing built or run.

2. Claims. (a) s(952) = 31, the case k = 31 of s(k^2 - 9) = k: the 31 x 31 grid less nine squares above; below, a table of nonnegative integer weights with denominator 2^24 on cells of side 1/24 (138,384 area coefficients) and on segments of the lines x = j and y = j (5,580 line coefficients) in the open square (0, 31)^2, extended by the board's symmetries, of total weight 2299914148327/2415919104 = 951.98309... (952 less 40838681/2415919104, checked here by integer arithmetic), giving every closed unit square in the square weight at least 1; decided by verify31.c over 3,981,312 starting boxes (16 start columns), 493,135,696 bound evaluations, 154,583,528 accepted boxes, 650,626 excluded by symmetry, 0 unresolved, smallest accepted bound 87,006 ticks of 1/(576 x 2^44); 499 s and 495 s elapsed on nine threads (1,923 CPU-s), and a second run on one core by Claude Opus 5.6 in 1,347 s with the same counts. (b) With asa.jp's #1450 (s(k^2 - 9) = k for k >= 32): s(k^2 - 9) = k for every k >= 31, and s(n) = 31 for 952 <= n <= 961. (c) New against asa.jp's method: the 1/24 mesh and a sharper estimate of the density change along a moving edge (extend/Crossing.md, used on tilt intervals after the first; CHECK24.md gives the other changes and the integer allowances, 281,088 ticks under the uniform 2^20). verify31.c is a modified copy of asa.jp's exact/verify_exact.c at fe374ed (384 lines to 465; diff 307 changed lines: q = 24, the crossings() estimate, SLACK 4 x 2^12 to 2^20 ticks, paired-line constants 3u to 6u, first_tilt). Tests stated (floating point, not part of the proof): 180,961 searches for a lightest square (least mass 1 + 7.9e-6), 20,000 random boxes where the bound never exceeded a sampled mass, tests/run_tests.py. Credit: "GPT-6.3 Astra did the work under my direction. The method, the starting table for side 32 and the original program are by asa.jp"; Claude Opus 5.6 repeated the run and wrote a separate test program; no claim of priority for the general method.

3. Against the register (main ac303ae4af). 952 is above the 324 cases, so no case record. Lower bounds held: s(952) > 30.959440 (T-543, the same author, #1421, V3/C2) and s(952) >= 30.96 (T-550, #1461, V0/C0); the issue names only the first. Upper: the grid, 31. The family: T-548 (asa.jp, #1450, V0/C0) reports s(k^2 - 9) = k for every k >= 32 (scope 1015, 1080, 1147, 1216, 1287, 1360), unreviewed and its replay held on think-o9hf. No other report of s(952) = 31. The report-order ledger is for upper bounds. Kind optimality, scope 952; the range 953 to 960 follows by monotonicity above the horizon, and the family k >= 31 rests on T-548 at V0/C0, so neither is an entry of its own here.

4. Price. Replay with the source's code: verify31.c on table.txt, 1,347 CPU-s on one core and 1,923 CPU-s on nine threads by the source (0.37 to 0.53 CPU-hour), under the lane's cap but a source program, so a stage 4 review item: it needs an audit of the diff against asa.jp's checker and of Crossing.md's estimate first, since neither the 24 December audit of asa.jp's verify_exact.c (#1405, #1416 reviews, T-541, T-542 at V3/C2) nor any review here covers the new crossings() bound, and with controls (a table with one weight lowered, a mass over 952) it reaches V3/C2 as T-541 did. Without the source's code: nothing maintained decides a cell-and-segment table over all tilts (the #1399, #1405 and #1416 reviews replayed asa.jp's own C and Lean and checked mass and upright squares clean-room). A maintained independent checker of asa.jp's FINITE format is a W7 slice whose consumers include T-541, T-542, T-546, T-550 and this result: exact mass, the mass of a closed unit square from its intersection with cells and segments, and a rigorous bound over boxes of (x, y, angle) by its own method and subdivision, with controls. Estimate: one to two working days to write and test, 1 to 10 CPU-hours to run at side 31 (estimate, not measured). Owned by the validation bead this lane opens.

5. Disposition: stages 2 and 3 in this pass under the runbook's stage 3 and A3 (think-752p), as T-546 and T-550 were registered: a packet at 591f56d and an entry at V0/C0, with the review, replay and W7 checker in the validation bead. For the owner: registration before the audit, the family statement for k >= 31 (resting on T-548), the credit (Joost de Winter, with GPT-6.3 Astra doing the work, asa.jp's method, side-32 table and checker named, and Claude Opus 5.6's runs disclosed).

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1490.md.
## Stages 2 and 3, 2026-12-29 (lane-am-1229, branch lane-am-1229 in /home/user/wt-am, not pushed)

Registered immediately at V0/C0 under owner decision A3 of 27 December (think-752p) and stage 3 of result-import.md, in a separate commit so the coordinator can drop the registration and keep the packet. Registration before any audit is held for the owner to confirm, as T-546 to T-550 were.
- Commits on lane-am-1229: 599bc52232 (stage 1 records), 0445769382 (packets), 15c416aed7 (registration, droppable). Validation: packing-validate --records exit 0 (54 of 112 steps, the records tier), 528 affected tests passed (48 skipped), check_release_impact clean with two no-public-change records (2026-12-29-lane-am-1229-de-winter-packets, 2026-12-29-lane-am-1229-register-t576-t579).
- Packet: packing/resources/web/de-winter-s952-exact-2026-12-28/, by devtools.acquire_source at 591f56ddbdb416f62257b5b25cbd105a5f668aa9 (this lane's pin; the issue links tree/main), git tree 5695030d230916626ffe38141b4f1c73cbe54c74; scope the root LICENSE and s952_proof/, 18 files, 17 retained (1,179,898 bytes), SquareMath-952-Exact.pdf pinned by digest. acquire_source --check: PACKET_MATCHES_ITS_CONTRACT.
- Record: T-579 (s(952) = 31, optimality, V0/C0, S5, landed 2026-12-29), evidence E-de-winter-1490-s952-report, bibliography key [de Winter s952 exact 2026-12-28] (credit "de Winter after asa.jp", provisional, owner's), source-coverage de-winter-1490-s952-exact-2026-12-28, requests entry #1490 at triage done. Beyond the case corpus (1..324), so no case record. T-543 (30.959440, V3/C2) and T-550 (30.96, V0/C0) unchanged. unfinished_confirmations: C2 on think-6y7b (0.37 to 0.53 CPU-h by the source's receipts), C3 on think-6y7b (1 to 10 CPU-h estimated).
- Ack draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1490.md (names T-579 at V0/C0).

2026-12-29 (coord-1225, review A of PR 1497, finding A3): the owner items above are carried on the open bead think-ko1d, which holds them once this answer bead closes after PR 1497 merges.
