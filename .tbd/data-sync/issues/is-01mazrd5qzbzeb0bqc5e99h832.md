---
type: is
id: is-01mazrd5qzbzeb0bqc5e99h832
title: "Import Hakan Karakus: two orientations suffice for a large optimum exactly when its side is an integer (#1492)"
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
created_at: 2026-12-29T01:59:58.463Z
updated_at: 2026-12-29T10:00:49.684Z
started_at: 2026-12-29T02:00:15.354Z
---
Hakkush-07's results on the number of orientations and inclinations an optimal packing needs, for all sufficiently large n.

Issue: https://github.com/jlevy/squares/issues/1492, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

lane-aq-1229, 2026-12-29 (29 December intake pass, think-sy2r). Stage 1 to 3 for jlevy/squares#1492 (opened 2026-12-28T23:22:39Z, no comment, no label when read).

Source pinned: Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (committed 2026-12-28T22:39:27Z, "wasted space leading order term and many more important findings", the head when fetched at 02:09Z; one commit past the 5debee2 read on think-kp2d). Retained as packing/resources/web/karakus-1491-1494-2026-12-28/ by devtools.acquire_source (136 files, 3,387,498 bytes; 14 PDFs pinned by digest; the rest of the 2,904-file tree pinned by the commit). Licences: Apache-2.0 Lean and code, CC BY 4.0 papers and docs; de Winter's interpolation witnesses MIT. AI disclosure: ChatGPT for the arguments, Codex for the Lean formalization (and per issue, computations and the issue text). Producer CI run 52400983798 not readable from this session (HTTP 403); not used. Nothing of the source ran.

Claims, each mapped: (1) for all large n, s^{(2)}(n) = s(n) iff s(n) is an integer; (2) every large noninteger optimum needs at least three inclinations; (3) sharp orders by orientation count j = 2, 3, >= 4 for W^{(j)}(k + r), the first extra square and strict-compression deletions (k^{1/2}, k^{2/5}, k^{3/8}); (4) four-inclination intervals 18000 k^{3/8} <= m <= c k^{2/5}; (5) W^{(1)}(k + r) = Theta_r(k); (6) fixed-list repacking; (7) W^{(2)}(L) <= 5 L^{2/3}, W(L) <= W^{(3)}(L) <= 1800 L^{3/5} for L >= 2000^5, hence W(L) <= 1800 L^{3/5} for all L > 0 (Q-005, Q-021). Earlier versions: the watch reads of 23 and 24 December hold these modules on think-c2ve (A-045, A-046); the issue restates them at the later pin. The single-tilt cutoff 209 stays open (issue says so). Who else holds each value: Bui T-498 (Good-Squares, fixed tilt), Ryu's ExactCount route (#1117) for two orientations; no other explicit constant on main.

Registered: T-613 (kind case-exclusion as a structure theorem, scope asymptotic general, V0/C0, S4 drafted), evidence E-karakus-1492-orientations-report (reported, derived-structure, proof-assistant-checked), bibliography '[Karakuş orientations Lean 2026-12-28]' (credit "Karakus after McClenagan, Ryu, Daniel"; owner's to confirm). Asymptotics page: pending intake A-048; A-045's status note points to it. Requests entry #1492 at triage done. Review bead think-9mpy; Lean build think-hxer (held).

Owner decisions (held): (a) as think-63jp (a): register modern asymptotic theorems in results.yaml, or keep them as A-rows; (b) whether think-c2ve's hold on A-045/A-046 closes into think-9mpy; (c) the kind (case-exclusion stands in for a structure theorem; no closer kind in the schema); (d) credit wording.

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1492.md (not posted).

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n)) is T-584 and T-613 (the 229 lower bounds) is T-585; T-612 to T-616 are not on main, and #1491 to #1493 are pending intake as A-047, A-048 and A-032, not registered.
