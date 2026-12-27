---
type: is
id: is-01matm7s2yey900mm35x2b1ev4
title: "Import Jacob Budnitz: s(354) = 19 by a second line-charge certificate on de Winter's 18 December checkers with raised limits, budnitzjacob-design/portfolio df5bb6e; credit and priority against T-442 and T-444 are the owner's (#1468)"
kind: task
status: in_progress
priority: 2
version: 6
assignee: coord-1225
delegate: lane-r-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:10:55.197Z
updated_at: 2026-12-27T18:26:10.281Z
started_at: 2026-12-27T02:10:58.643Z
---
Triage (stage 1) of jlevy/squares#1468, entered in packing/campaign/result-requests.yaml with triage pending by lane-r-1227 (under think-sy2r, coord-1225) on 27 December 2026, commit 80625a11e6 on the local branch lane-r-1227. Jacob Budnitz (budnitzjacob-design, id 274722845) reports a line-charge certificate of s(354) >= 19 (with the grid, s(354) = 19) in budnitzjacob-design/portfolio at df5bb6e5c61c2cc5902334332bb1736ff25d170e, committed 00:16:58Z on 19 December 2026 (the committing machine's date; the push time is not known here, since the activity API was refused), and asks for review, a place in the history of n = 354, and an assessment of credit for the earliest documented certificate, or a dated entry with priority pending. OpenAI Codex is disclosed for the case selection, the weights, the checks and the drafts. Nothing retained, built or run.

Facts: the checkers src/charges.cpp, src/replay.cpp and charge.py are de Winter's lower_bounds_dec18 at 294c1eb0da (#1325, audited by its stage 4 review) with only the board and count limits raised (side 20, 393 tiles) and one comment line; lineproof.py is identical. The certificate charges/354/lines.txt differs from de Winter's dec19 354 certificate behind T-442; the selectors are the same. The register holds s(354) = 19 as T-442 (de Winter, optimality, V3/C3, #1330) and T-444 (Vachharajani, Lean formalization, V0/C1, #1331). Dated commits: Budnitz 00:16:58Z, Vachharajani 9f4b7a5 06:10:13Z, de Winter 8a1b4c4 09:19:45Z, all 19 December; #1330 and #1331 opened 09:46Z and 09:47Z that day; #1468 on 26 December.

Owner's questions, not decided: (1) whether and how the certificate is registered (a simplification entry by the triage table, or otherwise); (2) owner decision 20 (think-6vw5) as it bears here: whether the audit of #1325 covers the checkers with their limits raised, or a review of that change comes first; (3) credit and priority at 354, none of the three commit dates dating a public release; (4) whether a dated entry with priority pending review is made; (5) the credit line with OpenAI Codex named; (6) retention (about 211 KB), with no licence stated for the new weights. Price: the two checks take seconds (5.65 s and 11.27 s by the issue); cheap, not run.

## Notes

lane-r-1227, 2026-12-27: entered #1468 in packing/campaign/result-requests.yaml at triage pending on the local branch lane-r-1227 (from 8df48af792), commit 80625a11e6, with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-r-1227-triage-1461-1466-1468.yaml, the credit and priority request entered as a queued ask on this bead; added the intake label at 02:09Z; posted no comment. Stages 2 and 3 not taken; the reasons and the owner's questions are in the entry's notes and this bead's description.

Draft acknowledgement for jlevy/squares#1468, rendered on 2026-12-27 by `check_requests --draft 1468` from main 8df48af792 with lane-r-1227's packing/campaign/result-requests.yaml at b97bc60542 copied in. NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(354) = 19, the upper bound from the 19 by 19 grid less seven cells and the lower bound by a nonnegative measure on the horizontal and vertical segments of length 1/10 of the side-19 board (charges/354/lines.txt and its transpose), of total mass 353,807,050,660 in units of 10⁻⁹, under which every closed unit square in the board is claimed to receive at least 999,461,168, so that 354 squares would need 2,202,812 more than the board holds; checked by src/charges.cpp (56,700 roots, 6,254,806 nodes) and by src/replay.cpp through lineproof.py --cross (259,200 roots, 13,032,472 nodes), in exact integers, with the geometric reduction a written argument and no Lean proof: Triage is pending. The source is pinned and not retained, and no program has been run here. The record holds s(354) = 19 as T-442 (Joost de Winter, from #1330) and its Lean formalization T-444 (Poojan Vachharajani, from #1331), and this is a further certificate of that value. Its kind, whether it is registered before the checkers are audited at the limits raised here (think-6vw5), the credit and priority the issue asks about, and the licence of the new weights are the owner's (think-lk13).

**What is still queued, and how it will be completed.**

- Credit Jacob Budnitz in the history of n = 354 with the earliest documented certificate of s(354) ≥ 19, or, while priority is unresolved, give it a dated entry with priority marked pending review, keeping T-442 and T-444 (Credit and priority between this certificate and the reports of #1330 and #1331 are the owner's question, and nothing is decided here.)

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

27 December 2026, coord-1225: the intake sweep read this bead as waiting on jlevy/squares#1330, which closed on 20 December; #1330 is T-442's origin, not a wait. The import waits on the owner's question on think-6vw5, as #1468's queued result now says (lane-ag-1227, a86ab2ea33), and on the credit and priority questions above.
blocked_on: think-6vw5
