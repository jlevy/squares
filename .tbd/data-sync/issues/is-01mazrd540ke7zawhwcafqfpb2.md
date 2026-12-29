---
type: is
id: is-01mazrd540ke7zawhwcafqfpb2
title: "Import Hakan Karakus: the leading order of the wasted space W(k+r), uniformly in 0 <= r <= 1 (#1491)"
kind: task
status: in_progress
priority: 2
version: 5
delegate: lane-aq-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T01:59:57.824Z
updated_at: 2026-12-29T10:00:48.900Z
started_at: 2026-12-29T02:00:14.960Z
---
Hakkush-07's sharp asymptotic W(k+r) = 2 min{kr, A(1-r)^(2/5) k^(3/5)} + o(k^(3/5)), A = 10/3^(3/5), and its consequences.

Issue: https://github.com/jlevy/squares/issues/1491, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

lane-aq-1229, 2026-12-29 (29 December intake pass, think-sy2r). Stage 1 to 3 for jlevy/squares#1491 (opened 2026-12-28T23:07:05Z, no comment, no label when read).

Source pinned: Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (committed 2026-12-28T22:39:27Z, "wasted space leading order term and many more important findings", the head when fetched at 02:09Z; one commit past the 5debee2 read on think-kp2d). Retained as packing/resources/web/karakus-1491-1494-2026-12-28/ by devtools.acquire_source (136 files, 3,387,498 bytes; 14 PDFs pinned by digest; the rest of the 2,904-file tree pinned by the commit). Licences: Apache-2.0 Lean and code, CC BY 4.0 papers and docs; de Winter's interpolation witnesses MIT. AI disclosure: ChatGPT for the arguments, Codex for the Lean formalization (and per issue, computations and the issue text). Producer CI run 52400983798 not readable from this session (HTTP 403); not used. Nothing of the source ran.

Claims, each mapped: (1) uniform W(k + r) = 2 min{kr, A(1 - r)^{2/5} k^{3/5}} + o(k^{3/5}), A = 10/3^{3/5} (Row.lean uniform_row_waste, also for <= 4 orientations); (2) fixed-fraction limits 2A(1 - r)^{2/5}, half-integer 7.8405... (Q-006, open on main; sharpens #1117's Omega and Bui T-499 / McClenagan T-500's O); (3) W(k + c k^{-2/5})/k^{3/5} -> 2 min{c, A}, grid count, s(k^2 + 1) - k ~ A k^{-2/5} (overlaps #1493 / A-032 / Q-015); (4) below an integer; (5) limit set [0, 2A]; (6) four orientations needed for the sharp coefficient, three within 3.46% (overlaps #1492, A-045); (7) s(n) = sqrt n + A rho(n)^{2/5} n^{-1/5} + o(n^{-1/5}). Who else holds each value: no other source on main states a constant for any of them. The lane checked the constants are mutually consistent (2A(1 - r)^{2/5} = (10/3)(12 sqrt 2 (1 - r))^{2/5}; A = (10/3) 3^{2/5}).

Registered: T-612 (kind optimality, scope asymptotic W, V0/C0, S5 drafted), evidence E-karakus-1491-sharp-waste-report (reported, proof-assistant-checked), bibliography '[Karakuş sharp waste Lean 2026-12-28]' (credit "Karakus after McClenagan, Daniel", from the issue's credit line; owner's to confirm). Asymptotics page: pending intake A-047; Q-006 notes it. Requests entry #1491 at triage done. Review bead think-5u5y; Lean build think-hxer (about 5 CPU-hours estimated, held above the cap).

Owner decisions (held, not decided): (a) this is the first modern Karakuş asymptotic theorem registered in results.yaml under A3 with asymptotic scope; #1117 (V3/C3 by review), A-031, A-032, A-033, A-045 and A-046 are A-rows only (think-kqi1's design). Confirm or revert. (b) whether T-612 should supersede T-499/T-500 once reviewed. (c) credit wording.

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1491.md (not posted).

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n)) is T-584 and T-613 (the 229 lower bounds) is T-585; T-612 to T-616 are not on main, and #1491 to #1493 are pending intake as A-047, A-048 and A-032, not registered.
