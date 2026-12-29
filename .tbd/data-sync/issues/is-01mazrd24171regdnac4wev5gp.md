---
type: is
id: is-01mazrd24171regdnac4wev5gp
title: "Import Joost de Winter: s(93) = 10 and s(217) = 15 by directional-selector tables (#1486)"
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
created_at: 2026-12-29T01:59:54.753Z
updated_at: 2026-12-29T11:21:52.108Z
started_at: 2026-12-29T02:00:12.696Z
closed_at: 2026-12-29T11:21:52.107Z
close_reason: "Answered: the import closed its issue on 29 December 2026 (stage 7 of PR 1495, recorded by PR 1497, merged as 745fbc471c and verified live on think-v1wz). The lane that held it (lane-am-1229 or lane-aq-1229) finished with PR 1495's merge, and coord-1225 closes it at handoff. The owner's open items from its notes are carried on think-ko1d; the review and replay stay on their own beads (think-x5cg, think-rojb, think-6y7b, think-t61q, think-qhng, think-mbrl, think-hxer as applicable). check_bead_tree --before-close: no record on main names it and it has no live child."
resolution: null
duplicate_of: null
---
JoostdeWinter's computer-assisted proofs of s(93) = 10 (k = 10 of s(k^2-7) = k) and s(217) = 15 (k = 15 of s(k^2-8) = k), with the program of #1485.

Issue: https://github.com/jlevy/squares/issues/1486, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

2026-12-29 02:14Z (lane-am-1229, intake pass of 29 December 2026 under think-sy2r, coord-1225): stage 1 triage of jlevy/squares#1486, read-only.

Issue: opened 08:31:45Z on 28 December 2026 by JoostdeWinter; no comment and no label when read at 02:04Z on 29 December (gh api).

1. Pin. JoostdeWinter/square-packing at c1e86ec56c124257a32ed5da6a04dd1cafee2b07, the commit the issue names and the pin of #1485 (think-v6py); s93_s217_proof/ and s58_proof/ are unchanged at the head 591f56ddbdb4. The folder came in ce10ef4 (06:41:26Z on 28 December), with README and SHA256SUMS lines changed by 3b869ec and c1e86ec; no commit carries a Co-Authored-By trailer. s93_s217_proof/ at the pin: 8 files, 7,892,131 bytes (README.md 3,677; LICENSE 1,072, MIT, Joost de Winter; SHA256SUMS 460; data93.txt 301,774; tree93.bin 3,401,781; data217.txt 426,330; tree217.bin 3,757,029; .gitattributes). The program is s58_proof/verify.cpp. All five digests the issue states match the files, and the six SHA256SUMS lines pass. Read from a bare clone and an archive of the folders; nothing built or run.

2. Claims. (a) s(93) = 10, the case k = 10 of s(k^2 - 7) = k: the 10 x 10 grid less seven squares above; below, a directional-selector table of 5,227 rows of total weight M = 92.896720 (rounded up), every tilted unit square in (0, 10)^2 claiming at least theta = 0.998902, so 93 theta = 92.897886 > M; verify.cpp, 6,825,024 boxes, 0 failed, 293 s on one core. (b) s(217) = 15, the case k = 15 of s(k^2 - 8) = k: the 15 x 15 grid less eight squares; a table of 7,462 rows, M = 216.507803, theta = 0.997851638, 217 theta = 216.533805; 7,524,164 boxes, 0 failed, 202 s on one core. (c) As consequences with other reports: s(k^2 - 7) = k for every k >= 10 (11 to 14, T-437; 15 to 18, #1325; 19 to 33, T-442; k >= 22, T-443) and s(k^2 - 8) = k for every k >= 15 (16, T-531; 17 and 18, T-547; 19 to 21, T-546; 22, T-541; 23, T-542 and T-545; k >= 24, T-540). Tests stated: claims of the best known packings of 84 to 90 and of 205, 210 and 211 squares computed by separate code. "Not done: no Lean proof, and no person has reviewed the argument yet." Credit as for #1485: Joost de Winter, Claude Opus 5.6 (Anthropic) did the work.

3. Against the register (main ac303ae4af). n = 93: open, lower lanes 399/40 = 9.975 (T-438, Karakuş, V3/C3), upper 10. n = 217: open, lower lanes 14.96 (T-441, the same author, V3/C3), upper 15; T-550 (the same author, #1461, V0/C0, not adopted) reports 14.96975. No other report of s(93) = 10 or s(217) = 15 in result-requests.yaml, the register or intake-watch.yaml. Two exact values, so two entries (the runbook's table: each exact value has its own), kind optimality; monotonicity adds no count (s(94) and s(218) to s(225) are held). One relation the review must settle: T-549 (asa.jp, #1450, V0/C0) reports that at (k, c) = (10, 7), n = 93, no nonnegative measure on the open 10 x 10 container giving every closed unit square at least 1 has mass below 93. A selector table is not such a measure (a point is one selector among many, so the selector bound is at least as strong as the point-measure bound), so the two claims do not contradict in form; but if both hold, asa.jp's dual witness at (10, 7), a weighted family of unit squares covering no point above weight 1, must claim some selector of this table above weight 1. That is a cheap consistency control for the review.

4. Price. Replay with the source's code: verify.cpp on the two tables, 293 + 202 = 495 CPU-s by the source, about 1.6 CPU-hours with overflow traps (estimate from the 58 ratio, 222 s to 18 s), after the hand audit of PROOF.md and verify.cpp that #1485 needs: V3/C2, a stage 4 review item. Without the source's code: nothing maintained decides a selector table (see think-v6py's triage); the W7 independent checker serves all three tables. Estimate: 1 to 10 CPU-hours to run at 93 and 217 with a plainer bound than the source's (the source's corner bound needs 6.8 and 7.5 million boxes); not measured.

5. Disposition: as #1485, stages 2 and 3 in this pass under the runbook's stage 3 and A3 (think-752p), one packet with #1485's at c1e86ec, two entries at V0/C0, the review, replay and W7 checker in the validation bead shared with #1485. For the owner: registration before the audit, the two family statements as entries, and the credit.

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1486.md.
## Stages 2 and 3, 2026-12-29 (lane-am-1229, branch lane-am-1229 in /home/user/wt-am, not pushed)

Registered immediately at V0/C0 under owner decision A3 of 27 December (think-752p) and stage 3 of result-import.md, in a separate commit so the coordinator can drop the registration and keep the packet. Registration before any audit is held for the owner to confirm, as T-546 to T-550 were.
- Commits on lane-am-1229: 599bc52232 (stage 1 records), 0445769382 (packets), 15c416aed7 (registration, droppable). Validation: packing-validate --records exit 0 (54 of 112 steps, the records tier), 528 affected tests passed (48 skipped), check_release_impact clean with two no-public-change records (2026-12-29-lane-am-1229-de-winter-packets, 2026-12-29-lane-am-1229-register-t576-t579).
- Packet: packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/ (shared with think-v6py), at c1e86ec56c124257a32ed5da6a04dd1cafee2b07; data93.txt and data217.txt retained as gzip, tree93.bin and tree217.bin pinned by digest (OR-18). acquire_source --check: PACKET_MATCHES_ITS_CONTRACT.
- Record: T-577 (s(93) = 10) and T-578 (s(217) = 15), optimality, V0/C0, S5, landed 2026-12-29; evidence E-de-winter-1486-s93-report and E-de-winter-1486-s217-report; n-093.md and n-217.md reported lanes to 10 and 15 (verified lanes T-438 and T-441 unchanged); requests entry #1486 at triage done. unfinished_confirmations: C2 on think-x5cg (0.08 to 1.0 and 0.06 to 0.7 CPU-h), C3 on think-x5cg (1 to 10 CPU-h estimated). T-577's claim names the T-549 consistency control at (k, c) = (10, 7).
- Ack draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1486.md (names T-577 and T-578 at V0/C0).

2026-12-29 (coord-1225, review A of PR 1497, finding A3): the owner items above are carried on the open bead think-ko1d, which holds them once this answer bead closes after PR 1497 merges.
