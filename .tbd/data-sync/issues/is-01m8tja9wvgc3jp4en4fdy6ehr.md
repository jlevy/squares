---
type: is
id: is-01m8tja9wvgc3jp4en4fdy6ehr
title: "Import zengxiaohan66-ui: n = 18 case exclusion, 16 axis-parallel squares and two tilts of at least 36 degrees give L >= 603/125 (issue 1115)"
kind: task
status: in_progress
priority: 2
version: 8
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
updated_at: 2026-12-06T21:17:45.726Z
started_at: 2026-12-02T09:05:11.017Z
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

## Notes

2 December 2026, lane tri1202. Stage 1 triage recorded: the request entry for issue 1115 is in draft pull request 1118 (branch claude/intake-2026-12-02-triage, eb3400bb2f) with triage pending. Nothing is retained, replayed or registered yet. An acknowledgement is drafted, not posted, for the coordinator. Next: stage 2 retention at the pin named above.


The parent of this bead is:
---
type: is
id: is-01m8thvyv7bhpcbrajgg1n4wbx
title: "Intake pass 2026-12-02: new reports #1112-#1117 (s(31) dilation, 6,257-square packing, s(26) exact value, n=18 case exclusion, monotone lower bounds 110-126, asymptotic Lean bounds)"
kind: epic
status: in_progress
priority: PNaN
version: 16
delegate: bold-ritchie-coord1202
labels: []
dependencies: []
child_order_hints:
  - is-01m8tj0pm5gk5c5vej3b0jgrnj
  - is-01m8tj0r5dh1916bx7z9jntfnk
  - is-01m8tj7qhpnxbzg37bby6kzpwp
  - is-01m8tja84pbf6y68pxa18az2w3
  - is-01m8tja8q7xm8aryjp09dbnzey
  - is-01m8tja9a6pf753eb1pvf6drvv
  - is-01m8tja9wvgc3jp4en4fdy6ehr
  - is-01m8tjaafqk4w6mtwdg4w47ke1
  - is-01m8tjab2x6nr5jryv83kpj2e4
  - is-01m8tmjz2016wvced8n8hdx4cn
  - is-01m8trnsnjdeg7635ywzka4xt0
  - is-01m8tt7qh26qpnej7y6f9p1twr
  - is-01m8v02n6yqq46a7mff2e7syre
hold: null
hold_until: null
created_at: 2026-12-02T04:58:07.079Z
updated_at: 2026-12-02T09:06:26.654Z
started_at: 2026-12-02T04:59:30.756Z
---


2 December 2026, lane i1115. Stages 2 and 3 with the stage 4 exit are in draft pull request 1124 (branch claude/intake-2026-12-02-import-1115). The source is retained at 096d5e4a in packing/resources/web/zengxiaohan66-ui-n18-case-exclusion-2026-11-27 (eight files, under the presumption for a submitted source; licence follow-up think-4m4e). The claim is registered as T-345, kind case-exclusion, scope n = 18, V3/C1 (a published proof with its proof block; the merged review of #1122 as the read), draft S2, credited to the handle. The review's programs and the replay of verify.py are seven programs in verifiers.yaml and four evidence entries, cited by n-018.md and not by T-345, so they set no rung. No bound, house or witness at 18 changes. The request entry is triaged and maps T-345; the acknowledgement of 2 December is recorded. The stage 7 reply is drafted at scratchpad/fu1202/1115.md, not posted. Open for the coordinator or owner: the licence presumption for this author; S2 has no reviewing lane's confirmation; check_requests says the issue is not closeable while T-345 is below C3 with no validation bead, and nothing further is planned or priced; evidence.yaml's last_reviewed was left at 2026-11-23 because five deferrals of 31 October and 1 November lapse once it moves.


The parent of this bead is:
---
type: is
id: is-01m8thvyv7bhpcbrajgg1n4wbx
title: "Intake pass 2026-12-02: new reports #1112-#1117 (s(31) dilation, 6,257-square packing, s(26) exact value, n=18 case exclusion, monotone lower bounds 110-126, asymptotic Lean bounds)"
kind: epic
status: in_progress
priority: P1
version: 17
delegate: bold-ritchie-coord1202
labels: []
dependencies: []
child_order_hints:
  - is-01m8tj0pm5gk5c5vej3b0jgrnj
  - is-01m8tj0r5dh1916bx7z9jntfnk
  - is-01m8tj7qhpnxbzg37bby6kzpwp
  - is-01m8tja84pbf6y68pxa18az2w3
  - is-01m8tja8q7xm8aryjp09dbnzey
  - is-01m8tja9a6pf753eb1pvf6drvv
  - is-01m8tja9wvgc3jp4en4fdy6ehr
  - is-01m8tjaafqk4w6mtwdg4w47ke1
  - is-01m8tjab2x6nr5jryv83kpj2e4
  - is-01m8tmjz2016wvced8n8hdx4cn
  - is-01m8trnsnjdeg7635ywzka4xt0
  - is-01m8tt7qh26qpnej7y6f9p1twr
  - is-01m8v02n6yqq46a7mff2e7syre
  - is-01m8v5f2zw9s22prjrxsvd96v7
hold: null
hold_until: null
created_at: 2026-12-02T04:58:07.079Z
updated_at: 2026-12-02T10:41:07.130Z
started_at: 2026-12-02T04:59:30.756Z
---


Hosted CI on fa86dae0 (pull request 1124): green except font-loading (webkit), a browser timing check on the paper page that passed on the branch first head; not re-run by this lane.
