---
type: is
id: is-01m8tja9wvgc3jp4en4fdy6ehr
title: "Import zengxiaohan66-ui: n = 18 case exclusion, 16 axis-parallel squares and two tilts of at least 36 degrees give L >= 603/125 (issue 1115)"
kind: task
status: closed
priority: 2
version: 10
delegate: lane-pr1124-1206
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
child_order_hints:
  - is-01m8v072q2p8mb1kzen78z8wxr
hold: null
hold_until: null
created_at: 2026-12-02T05:05:57.147Z
updated_at: 2026-12-09T05:02:49.321Z
started_at: 2026-12-02T09:05:11.017Z
closed_at: 2026-12-09T05:02:49.321Z
close_reason: PR 1124 merged 2026-12-07 (T-345 on main); stage-7 reply posted 7 Dec and recorded by the reply-receipts PR 1140. Licence follow-up stays on think-4m4e.
resolution: null
duplicate_of: null
---
Stage 1-2 triage of jlevy/squares issue 1115 (zengxiaohan66-ui, opened 2026-11-27, no comments). Facts only; no verdict.

**Kind.** Conditional lower bound (a case exclusion) at n = 18, by a written proof with an exact arithmetic checker.

**Claim map.**
- One claim: for 18 unit squares with pairwise disjoint interiors in a square of side L, if 16 are axis-parallel and each of the other two has reduced tilt in [36 deg, 45 deg], then L >= 603/125 = 4.824. The two tilts may differ; boundary contact is allowed.
- It is a statement about one family of configurations, not a bound on s(18). The issue notes that the family needs a larger side than the known construction at (7 + sqrt 7)/2.

**Source pin.** zengxiaohan66-ui/square-packing-18-case-exclusion at 096d5e4aa92c365dabb3c4efbfbc0aa8972573b6 ("Publish v0.2 proof and verifier"), the head on 2026-12-02. Files at the pin: README.md, SHA256SUMS, proof.md, proof.pdf, n18-proof-geometry.pdf and .png, replay.txt, verify.py.

**Licence.** No licence file at the pin, and README.md states none.

**Registered results it refines or depends on.**
- The case record at 18: best known packing s(18) <= 4.82287566, verified lower bound s(18) >= 941/200 = 4.705 (T-102, V3/C3).
- Issue 1050, Mira Cult's computer-assisted proof of s(18) = (7 + sqrt 7)/2, with its review; the issue says that manuscript addresses unrestricted orientations at a different threshold.
- The claim depends on no registered result, by the issue; it uses the classical point method.

**What stage 3-4 needs.**
- Retain: the eight files at the pin.
- Replay: `python verify.py` with assertions enabled, which by the issue checks the exact rational inequalities over the full side interval and enumerates the unordered gap pairs. The issue states no cost; replay.txt at the pin is the source's own run.
- Review: the geometric argument in proof.md (the 4 x 4 point assignment, the row and column orders, the nine gaps, the neighbour inequalities) is not checked by the script and needs a mathematical review.
- Estimated compute: not stated; a single Python script.

**Owner questions visible at triage (not decided here).**
- Whether a case exclusion for a restricted family is registered, and as what kind.
- How it relates to the issue 1050 intake at 18.
- Licence: none in the source.
- Credit: the name given is the handle `zengxiaohan66-ui`.

Label n-18 added to the issue. Request entry: packing/campaign/result-requests.yaml, issue 1115, triage pending.

## Notes

2026-12-07: PR #1124 (T-345) merged to main at 617b9d36b1 and deployed to squaremath.org (Pages run 47720480368 succeeded; check_published_site passed 6621/6621 HTTP/content checks, live site advanced to bdd69cf792). Stage 7 reply posted at https://github.com/jlevy/squares/issues/1115#issuecomment-7468024253 (record under replies in next result-requests.yaml PR; issue stays open at V3/C1 pending owner decision on closeability).
