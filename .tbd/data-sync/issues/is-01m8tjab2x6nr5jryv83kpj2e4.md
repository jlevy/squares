---
type: is
id: is-01m8tjab2x6nr5jryv83kpj2e4
title: "Import Hakan Karakuş: asymptotic lower bounds W(k+1/2) = Omega(k^(3/5)) and c*(k) = Omega(k^(3/8)), formalized in Lean (issue 1117)"
kind: task
status: closed
priority: 2
version: 3
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-02T05:05:58.364Z
updated_at: 2026-12-07T06:00:16.487Z
closed_at: 2026-12-07T06:00:16.487Z
close_reason: "PR #1145 merged & deployed, Stage 7 reply posted & #1117 closed, S5 News landed in PR #1147, intake-watch handed to think-8n5b."
resolution: null
duplicate_of: null
---
Stage 1-2 triage of jlevy/squares issue 1117 (Hakkush-07, opened 2026-11-30, no comments). Facts only; no verdict.

**Kind.** Two asymptotic lower bounds, with manuscripts and Lean formalizations.

**Claim map.**
1. Wasted space at half-integer sides: W(k + 1/2) = Omega(k^(3/5)). With the upper bounds of Bui and McClenagan the issue states W(k + 1/2) = Theta(k^(3/5)). Lean declaration SquarePacking.WastedSpace.halfInteger_three_fifths.
2. Deficiency: with c*(k) = max{c >= 0 : s(k^2 - c) = k}, c*(k) = Omega(k^(3/8)), which the issue says matches Ryu's reported upper bound of order k^(3/8). Lean declaration SquarePacking.Deficiency.cStar_three_eighths.
The matching upper bounds are not formalized in the source, by the issue.

**Source pin.** Hakkush-07/square-packing at 258736fca644fadeb8b562fccb0b3fea76d844e6 ("add c*(k) result", 2026-11-29). The head on 2026-12-02 was 56e7e0f37158f4ea6fb0d35c1437c653e3aaf4e7, two commits later: 07ca718 "add s(k^2-1)=k paper and formalization" and 56e7e0f "add cube packing results". The issue mentions neither.

**Licence.** Apache-2.0 for the Lean source, scripts and build configuration (LICENSE); CC BY 4.0 for the manuscripts, README, proof overview and figures (LICENSE-CC-BY-4.0), by the README at the pin.

**Registered results it refines or depends on.**
- packing/frontier/asymptotic-waste-bounds.yaml holds the W(x) bounds (upper O(x^(3/5)) by Bui and by McClenagan; lower Roth-Vaughan) and the deficiency bounds. Its `open_problem` says the growth rate is unknown even at half-integer sides and that the exponent of c*(k) is reported to lie in [1/3, 3/8]; Ryu's logarithmic, quarter-power and cube-root lower bounds and the k^(3/8) upper bound are recorded there as reported.
- The register already holds results from Hakan Karakuş's arXiv preprint 2609.37410 (T-083 to T-085).
- No finite count's bound is claimed.

**What stage 3-4 needs.**
- Retain: the repository at the pin (manuscripts under papers/, the Lean project, verification/, .github workflows, lake-manifest.json, lean-toolchain).
- Replay: the Lean build, the axiom audit and the separate kernel replay the issue says passed in GitHub Actions at the pin. The issue states no cost.
- Review: that the two Lean statements say what the claims say (definitions of W, of packing and of c*), the axioms used, and a mathematical review of both manuscripts (geometric rigidity, phase transport and Fourier estimates, shared by the two proofs).
- Estimated compute: not stated; one Lean build with its pinned dependencies.
- The two later commits (s(k^2 - 1) = k; cube packing) are claims the request does not mention; stage 1 makes a claim in scope an import of its own.

**Owner questions visible at triage (not decided here).**
- Scope: do asymptotic theorems enter the result register as entries, or only packing/frontier/asymptotic-waste-bounds.yaml, and at what significance?
- Whether the pin moves to the head, and whether the head's two further results are imported.
- Who reviews two analytic manuscripts, and whether a Lean build decides the rungs without one.

Request entry: packing/campaign/result-requests.yaml, issue 1117, triage pending.

## Notes

2 December 2026, lane tri1202. Stage 1 triage recorded: the request entry for issue 1117 is in draft pull request 1118 (branch claude/intake-2026-12-02-triage, eb3400bb2f) with triage pending. Nothing is retained, replayed or registered yet. An acknowledgement is drafted, not posted, for the coordinator. Next: stage 2 retention at the pin named above.
