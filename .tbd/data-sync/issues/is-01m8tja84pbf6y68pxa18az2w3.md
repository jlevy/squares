---
type: is
id: is-01m8tja84pbf6y68pxa18az2w3
title: "Import wlo2: s(31) >= 2989/500, Hosono's mixed_n31_L59775 dilated with an enlarged core (issue 1112)"
kind: task
status: closed
priority: 2
version: 5
delegate: antigravity-coordinator
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
review: null
created_at: 2026-12-02T05:05:55.349Z
updated_at: 2026-12-11T02:31:01.264Z
started_at: 2026-12-09T10:56:29.716Z
closed_at: 2026-12-11T02:31:01.264Z
close_reason: "Registered, verified live on squaremath.org, Stage 7 closing reply posted, GitHub issue closed, and watch link cleared on main (PRs #1175/#1189/#1192)."
resolution: null
duplicate_of: null
---
Stage 1-2 triage of jlevy/squares issue 1112 (wlo2, opened 2026-11-26, no comments). Facts only; no verdict.

**Kind.** Lower bound, one count: s(31) >= 2989/500 = 5.978, by a Format M rectangle-measure certificate.

**Claim map.**
- One claim: s(31) >= 2989/500. Hosono's mixed_n31_L59775 dilated by 11956/11955, every mass unchanged, total mass 3099999/100000, 536 rectangle orbits (4,244 rectangles). Core 99993/100000, net step 1/14300, 5,925 directions (indices 0..5924), last tangent 1481/3575.
- Nothing above 5.978 is claimed (the issue says probes pass at 5.9785 and fail at 5.9786, neither run on a full net).

**Source pin.** wlo2/s31-lower-bound-5978 at e637aa6afdc1a645b2c850655fce5752f63303c4, which was the head on 2026-12-02 (git ls-remote). The first commit 45cfa7386c77a169dff5bfddd9c3e77a126f0167 holds the same certificate by the issue; e637aa6 changes the README credit text. candidate.json.gz SHA-256 d5b8d54ac0eeab94926e7c6296fbaf8a86b113ebf7bb19e5b480b534576e52d7 (as the issue states; not yet recomputed here). Upstream measure: wand125/square-packing at 23e31862345c532d17ad2c896677a3a8d8821aa4.

**Licence.** LICENSE.md at the pin: MIT for the certificate data (Hosono's notice kept in source/HOSONO-LICENSE) and for tools/; CC BY 4.0 for receipts, records and write-ups.

**Registered results it refines or depends on.**
- T-232: s(31) >= 2391/400, the same Hosono measure on the 2,073-direction net, the verified lower bound at 31. The claim is 1/2000 above it.
- T-262 and T-266 (Ozden, n = 94): the dilation move with core B_old * lambda. T-327 (de Winter, n = 108): a core larger than the dilated one. The issue names all three as lineage.
- Issue 890 reported that the plain dilation is refused at n = 31.
- Open, unregistered n = 31 reports the issue itself names: issue 1039 (5.977500696489), the issue 1042 supplement (59777257/10000000) and issue 1060 (149447/25000 = 5.97788), all de Winter's.

**What stage 3-4 needs.**
- Retain: the whole repository at the pin (candidate, source/, tools/, verify/ per-direction records and receipts, controls/, audit/, wallscan/, SHA256SUMS).
- Recompute from the retained bytes: digests, the dilation row by row against T-232's retained candidate (devtools.audit_dilated_measure is the precedent), total mass, the net premises B(1+D) < 1 and the last tangent.
- Replay: maintained sqverify-fast over all 5,925 directions. The source's cost is 35,574 CPU-s (about 9.9 CPU-hours), 3,956 s wall on 9 threads of an Apple M4, 2,235,226,568 nodes, built with rustc 1.94.0 rather than the crate's pinned 1.98.0.
- Controls: the source ran the 99/100 mass mutant at four directions only. T-232's precedent is a whole-net mutant control, which the source did not run; its cost is not stated (at most another net-sized run).
- Review: the argument is T-232's with a different core and net; a clean-room sample as at T-232.
- Estimated compute: about 10 CPU-hours for the replay, under the 40 CPU-hour item cap; a whole-net control would add to it.

**Owner questions visible at triage (not decided here).**
- Report order among lower bounds at 31: three earlier open de Winter reports are weaker and unregistered; this one is later and stronger. Which of them are recorded?
- Credit: the issue suggests "wlo2 after Hosono, Tokoharu, Ozden and Levy, with de Winter's T-327 noted as the first use of the larger core". The credit name is a handle.
- The issue was posted by an AI agent from the author's account, as it says.

Request entry: packing/campaign/result-requests.yaml, issue 1112, triage pending.

## Notes

2026-12-09 (antigravity-coordinator): All work complete. PR #1175 promoted T-366 (s(31) >= 2989/500 = 5.978) to V3/C3 via full 5,925-direction sqverify-fast replay + whole-net negative controls and deployed live on squaremath.org; Stage 7 closing reply posted (#issuecomment-7552837684), GitHub issue #1112 closed, and closing receipt merged in PR #1176 (ea16b91ba3). Held from tbd close solely by the 1-line bead: think-cmzb pointer on wlo2/s31-lower-bound-5978 in packing/campaign/intake-watch.yaml; drop that line in the next watch-cleanup PR and close.
