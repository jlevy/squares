---
type: is
id: is-01mazrd6bgpn69btjfdq0bgxt6
title: "Import Hakan Karakus: adding floor(sqrt k) squares to a k x k grid costs asymptotically what one does, a proposed answer to Q-015 (#1493)"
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
created_at: 2026-12-29T01:59:59.087Z
updated_at: 2026-12-29T10:00:50.462Z
started_at: 2026-12-29T02:00:15.720Z
---
Hakkush-07's follow-up to #1245 for the separate review of finding F5, with unconditional Lean proofs of both bounds of A-032.

Issue: https://github.com/jlevy/squares/issues/1493, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

lane-aq-1229, 2026-12-29 (29 December intake pass, think-sy2r). Stage 1 to 3 for jlevy/squares#1493 (opened 2026-12-28T23:32:19Z, no comment, no label when read).

Source pinned: Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (committed 2026-12-28T22:39:27Z, "wasted space leading order term and many more important findings", the head when fetched at 02:09Z; one commit past the 5debee2 read on think-kp2d). Retained as packing/resources/web/karakus-1491-1494-2026-12-28/ by devtools.acquire_source (136 files, 3,387,498 bytes; 14 PDFs pinned by digest; the rest of the 2,904-file tree pinned by the commit). Licences: Apache-2.0 Lean and code, CC BY 4.0 papers and docs; de Winter's interpolation witnesses MIT. AI disclosure: ChatGPT for the arguments, Codex for the Lean formalization (and per issue, computations and the issue text). Producer CI run 52400983798 not readable from this session (HTTP 403); not used. Nothing of the source ran.

Claims, each mapped: (1) delta_k = s(k^2 + 1) - k = Theta(k^{-2/5}), both bounds unconditional (answers Q-015; A-032 held 8be3389's version with a conditional upper bound, A-045 an unconditional upper claim at 6e51f3b4); (2) P(k + t) = k^2 for 0 <= t < c k^{-2/5} and all k >= 1; (3) waste >= c_0 eps^{-3/2} beyond the grid; (4) s(k^2 + m) - k = Theta(k^{-2/5} + m/k) uniformly for 1 <= m <= k (A-046 reported the same at e00f2f5c); (5) s(k^2 + m) = sqrt(k^2 + m) + Theta_eta(k^{-2/5}) for 1 <= m <= (2 - eta)k; (6) coefficient A for m = o(k) (shared with #1491). Who else holds each value: Daniel's #1245 (A-031, reviewed, Omega(k^{-1/2}) <= delta_k <= O(k^{-2/5})), Bui T-499, McClenagan T-500. The issue is the follow-up finding F5 of docs/project/reviews/review-2026-12-14-evand-1245-above-integer-lean.md asks for separate review; the issue vendors Daniel's #1245 statements (Apache-2.0).

Registered: T-614 (kind optimality, scope asymptotic delta_n, V0/C0, S4 drafted), evidence E-karakus-1493-above-integer-report, bibliography '[Karakuş first extra square Lean 2026-12-28]' (credit "Karakus after Daniel, McClenagan"; owner's to confirm). A-032's status note names #1493, T-614 and think-hd1g; Q-015 notes it. Requests entry #1493 at triage done; #1245's entry unchanged. Review bead think-hd1g (the F5 review); Lean build think-hxer (held).

Owner decisions (held): (a) as think-63jp (a); (b) whether think-unl7 (A-032's hold) closes into think-hd1g; (c) whether Q-015 moves from pending_review once think-hd1g reports; (d) credit wording.

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1493.md (not posted).

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n)) is T-584 and T-613 (the 229 lower bounds) is T-585; T-612 to T-616 are not on main, and #1491 to #1493 are pending intake as A-047, A-048 and A-032, not registered.
