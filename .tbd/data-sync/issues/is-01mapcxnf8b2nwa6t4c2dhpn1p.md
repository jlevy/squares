---
type: is
id: is-01mapcxnf8b2nwa6t4c2dhpn1p
title: "Import Hakan Karakuş: exact values s(281) = 17 and s(316) = 18, the cases k = 17 and 18 of s(k^2-8) = k, by directional-selector certificates refitted from Vachharajani's side-16 table, checked by a new C++ subdivision with the coverage outside Lean, Hakkush-07/square-packing eded2dc; registration before an audit of the checker (as think-6vw5 asks for #1424), the family statement and credit for the owner (#1447)"
kind: task
status: in_progress
priority: 2
version: 5
delegate: lane-bm-1230
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-25T10:46:06.056Z
updated_at: 2026-12-30T02:45:03.270Z
started_at: 2026-12-30T02:44:12.993Z
---
Triage (stage 1) of jlevy/squares#1447, entered in packing/campaign/result-requests.yaml with triage pending by lane-i-1225 (think-cko6) on 25 December 2026. Hakan Karakuş (Hakkush-07) reports s(281) = 17 and s(316) = 18, the cases k = 17 and 18 of s(k^2 - 8) = k, by directional-selector certificates (line integrals plus point masses) of total mass 280378745800/997920000 = 280.963149150 and 315326047760/997920000 = 315.983293009, refitted from Poojan Vachharajani's side-16 table of #1444 (T-531), with continuous coverage checked by a new C++ subdivision (verify.cpp, adapted from the seven-deletion checker of #1333) and a Lean deduction (Selectors.lean) that takes the mass and the coverage as hypotheses. Pinned at Hakkush-07/square-packing eded2dcbab72b6fbb4a9354e29db55b1489490a9 (the head, 08:42:42Z on 25 December 2026), verification/external/eight-deletions/selectors (17 files, 1,516,225 bytes). Main: 16.97 <= s(281) <= 17 (T-441) and 17.975 <= s(316) <= 18 (T-457), V3/C3 lower lanes, the grid above; no other report of either exact value in result-requests.yaml. Nothing retained, checked or run.

Stages 2 and 3 not taken by this lane: think-6vw5 holds for the owner, for the same author's k = 19 to 21 (#1424), whether exact values resting on a new C verifier with the coverage check outside Lean are registered before that verifier is audited; T-531's registration this pass rested on the kind rule's clause for a proof-assistant proof, which does not reach an external coverage check. The full replay is two subdivisions of 72,095,531 and 75,410,157 nodes (14 min 31 s and 15 min 20 s on the source's CI, up to 12 threads), of the order of CPU-hours, not started.

Open for the owner: registration as reported (kind optimality by epistemics.md, V0/C0 by the predicates, two entries) now, or after a stage 4 review that audits verify.cpp against #1333's reviewed checker and the §5 and §6 estimates the reporter asks to have reviewed; the replay on a validation bead; the family statement s(k^2 - 8) = k for k >= 16, which takes #1399, #1405, #1416, #1424 and #1444 as hypotheses; credit, Hakan Karakuş for the two certificates with Vachharajani's table and de Winter's selector work named, ChatGPT and Codex disclosed; retention (Apache-2.0 for code and Lean, the tables derived from Vachharajani's Apache-2.0 table).

## Notes

lane-i-1225, 2026-12-25: entered #1447 in packing/campaign/result-requests.yaml at triage pending on lane/i (pass branch claude/determined-rubin-yjfy2a), commit 2df4df9090, with the read of the source repository in intake-watch.yaml and the no-public-change record 2026-12-25-triage-1447-1448.yaml; added the intake label at 10:55Z; posted no comment. Stages 2 and 3 not taken; the reasons and the owner's questions are in the entry's notes and this bead's description.

Draft acknowledgement for jlevy/squares#1447, rendered on 2026-12-25 by `check_requests --draft 1447` from a temporary worktree checked out at origin/main 7bbc704904 with this lane's two entries appended, uncommitted. NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(281) = 17 and s(316) = 18, the cases k = 17 and 18 of s(k² − 8) = k: lower bounds equal to the side of the grid with eight cells removed, from selector certificates of mass 280378745800/997920000 = 280.963149150 and 315326047760/997920000 = 315.983293009, each below its count; and, combined with #1444 at k = 16, #1424 at 19 to 21, #1416 at 22, #1405 at 23 and #1399 for k ≥ 24, s(k² − 8) = k for every integer k ≥ 16: Triage is pending. The source is pinned and not retained, and no certificate, proof or program has been checked here. The coverage rests on a new C++ checker adapted from #1333's, outside Lean, and whether values resting on such a checker are registered before it is audited is the question think-6vw5 holds for #1424; the combined statement assumes five reports, of which only #1444's s(248) = 16 is registered. Registration, the family statement and credit are the owner's (think-qpaz).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-25 lane-l-1225b (think-yema, the second slice of the intake pass of 25 December 2026, epic think-sy2r; read against main f259be8078): the sweep after #1445 merged listed #1447's queued result exact-s281-s316 as waiting on jlevy/squares#1333 (closed 20 December), a blocker resolved, because the result had no blocked_on and its not_registered sentence that names think-6vw5 also cites #1333, as the origin of the checker verify.cpp adapts. On lane-l-1225b's branch the result now declares blocked_on: [think-6vw5], the other bead holding the owner's question (decision 20 of pull request 1445: whether values whose coverage rests on a checker outside Lean are registered before that checker is audited), and the #1447 entry's notes say why. The question stays the owner's and open; this bead's description and the draft above are unchanged.

2026-12-30 (lane-bm-1230, think-sy2r): #1447 was closed on 28 December with T-547, s(281) = 17 and s(316) = 18, registered as reported at V0/C0 under owner decision A3 (think-752p), which answered the registration-before-audit question this bead held with think-6vw5, and T-547's unfinished confirmation, an audit of the C++ verifier with full local replays at 281 and 316, is left on this bead. What holds it is the owner: that replay, two subdivisions of 72,095,531 and 75,410,157 nodes priced at CPU-hours, needs a budget, since this pass has no compute cap set, and the family statement for k >= 16 stays the owner's question on #1447's entry.
blocked_on: owner
