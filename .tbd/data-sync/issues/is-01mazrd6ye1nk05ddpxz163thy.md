---
type: is
id: is-01mazrd6ye1nk05ddpxz163thy
title: "Import Hakan Karakus: a lower bound for s(n) at every n >= 36 that dominates T-180, and 229 individual improvements (#1494)"
kind: task
status: closed
priority: 2
version: 7
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T01:59:59.694Z
updated_at: 2026-12-29T11:21:54.117Z
started_at: 2026-12-29T02:00:16.079Z
closed_at: 2026-12-29T11:21:54.117Z
close_reason: "Answered: the import closed its issue on 29 December 2026 (stage 7 of PR 1495, recorded by PR 1497, merged as 745fbc471c and verified live on think-v1wz). The lane that held it (lane-am-1229 or lane-aq-1229) finished with PR 1495's merge, and coord-1225 closes it at handoff. The owner's open items from its notes are carried on think-ko1d; the review and replay stay on their own beads (think-x5cg, think-rojb, think-6y7b, think-t61q, think-qhng, think-mbrl, think-hxer as applicable). check_bead_tree --before-close: no record on main names it and it has no live child."
resolution: null
duplicate_of: null
---
Hakkush-07's three-term general lower bound and 229 improvements from the periodic covers of #1461, at source revision 67b915fc4a47.

Issue: https://github.com/jlevy/squares/issues/1494, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

lane-aq-1229, 2026-12-29 (29 December intake pass, think-sy2r). Stage 1 to 3 for jlevy/squares#1494 (opened 2026-12-29T00:08:34Z, no comment, no label when read).

Source pinned: Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (committed 2026-12-28T22:39:27Z, "wasted space leading order term and many more important findings", the head when fetched at 02:09Z; one commit past the 5debee2 read on think-kp2d). Retained as packing/resources/web/karakus-1491-1494-2026-12-28/ by devtools.acquire_source (136 files, 3,387,498 bytes; 14 PDFs pinned by digest; the rest of the 2,904-file tree pinned by the commit). Licences: Apache-2.0 Lean and code, CC BY 4.0 papers and docs; de Winter's interpolation witnesses MIT. AI disclosure: ChatGPT for the arguments, Codex for the Lean formalization (and per issue, computations and the issue text). Producer CI run 52400983798 not readable from this session (HTTP 403); not used. Nothing of the source ran.

Claims, each mapped: (1) B(n) = min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)} <= s(n) for every n >= 36 (paper a-simple-lower-bound-for-square-packing; dominates Hosono T-180; uses de Winter's 21.1936 cover for 442 <= n <= 446 per the paper, the five-unit and k^{3/8} papers of the same commit, and a 423-pair finite step); (2) 229 weak lower bounds from s(315) to s(1014) by whole-period extension and tapered interpolation of de Winter's #1461 covers (T-550). Who else holds each value: T-180 (Hosono), T-440/T-454 (corollaries), T-543 (1014), T-550 (de Winter, 673 counts), #1290's unregistered values (de Winter), case lanes.

Checked here (exact, retained in packing/resources/web/karakus-1494-1446-intake-2026-12-29/, programs/compare_1494.py, 4.0 s): 229 of 229 proposed values exceed the record's best lower bound at their count; 216 equal the issue's "previous"; the other 13 (445, 531, 579, 844, 903, 1003 to 1006, 1009 to 1011, 1014) exceed a record value smaller than the issue's previous (#1290 unregistered values, T-454's s(628) > 25.174, #1461's whole-period extension). B(n) against T-180's floor over the 950 nonsquares 49..1024: 875 strict (least margin 3.635e-4 at 962), 75 ties, 25 each at (k + 1)^2 - n = 1, 2, 3; none below, as the issue states. B(n) against the record over nonsquares 36..1024: exceeds at 40 counts (442 to 1016, all beyond the case corpus), ties 130, below 792. de Winter's 62 witnesses as vendored match his SHA256SUMS at d195a287 (64 matched, 0 mismatched).

Registered: T-615 (lower-bound, scope the 962 nonsquares 37..1023 within the record horizon, V0/C0, S3 drafted), T-616 (lower-bound, n_values the 229 counts, V0/C0, S4 drafted), evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report, coverage karakus-1494-simple-bound-2026-12-28 and karakus-1494-229-lower-2026-12-28, bibliography '[Karakuş simple lower bound 2026-12-28]' (credit "Karakus after de Winter, Hosono") and '[Karakuş 229 lower bounds 2026-12-28]' (credit "Karakus after de Winter"). Case records unchanged (n-315.md stays at T-535's lanes), as T-550 did. Requests entry #1494 at triage done. Review bead think-t61q; validation think-qhng (clean-room recomputation of the 423 pairs and the 229 values, about 0.5 CPU-hour, claimed by lane-aq-1229 and not run in this pass).

Owner decisions (held): (a) credit for T-616, Karakuş after de Winter or joint, since the values are de Winter's covers extended; (b) whether T-615's scope should run past 1024 (the theorem holds for all n >= 36); (c) the two input papers on think-mbrl, imported or read; (d) case adoption after a replay.

Acknowledgement draft: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ack-1494.md (not posted).

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n)) is T-584 and T-613 (the 229 lower bounds) is T-585; T-612 to T-616 are not on main, and #1491 to #1493 are pending intake as A-047, A-048 and A-032, not registered. 2026-12-29 (coord-1225, review A of PR 1497, finding A3): the owner items above are carried on the open bead think-ko1d, which holds them once this answer bead closes after PR 1497 merges.
