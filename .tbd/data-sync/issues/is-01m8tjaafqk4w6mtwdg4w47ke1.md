---
type: is
id: is-01m8tjaafqk4w6mtwdg4w47ke1
title: "Import Jiahao He (Grotex): derived lower bounds at n = 110-112 and 122-126 (issue 1116)"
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
created_at: 2026-12-02T05:05:57.751Z
updated_at: 2026-12-07T16:26:09.358Z
closed_at: 2026-12-07T16:26:09.358Z
close_reason: "Settled on main: T-365 (#1116, Grotex/He 8 derived lower bounds, V3/C3, S3) merged in PR #1156, deployed live, #1116 closed, receipt recorded in PR #1158."
resolution: null
duplicate_of: null
---
Stage 1-2 triage of jlevy/squares issue 1116 (Grotex, opened 2026-11-28, no comments). Facts only; no verdict.

**Kind.** Derived lower bounds at eight counts, from registered results by two deductions; no new certificate.

**Claim map.**
1. s(n) >= 1700799526134255846599/159999384348528500000 (about 10.6300379408) for n = 110, 111, 112, by monotonicity from T-327's value. The issue attributes the value to s(109); T-327 proves it at 108 and gives 109 by monotonicity.
2. s(122) >= 281/25 = 11.24, by the contrapositive of the L extension: with sqrt(122) > 11 and an upper bound below 12 at 122 (the issue cites the Kingbird catalogue), floor(s(122)) = 11, so s(145) = s(122 + 2*11 + 1) <= s(122) + 1; with T-179's s(145) >= 306/25, s(122) >= 281/25.
3. s(n) >= 281/25 for n = 123, 124, 125, 126, by monotonicity from claim 2.

**Source pin.** The issue body (SHA-256 of the body as the REST API returned it on 2026-12-02: 5e3b8b2883644b78098df9998c88f90c5296053fa8c98ef845f2ffe114595d10) and one attachment, sm_lower_improvements.csv (github.com/user-attachments/files/35559717). The attachment was not read: the download returned 403 from this session. No repository.

**Licence.** None stated.

**Registered results it depends on.**
- T-327 (de Winter, issue 1018): s(108) and s(109) >= the value above, verified.
- T-179 (Hosono): s(n) >= 306/25 for n = 145 to 149, replayed.
- What the case records hold now, for the comparison stage 3 owes: at 110 the reported lower bound is a(110) = 10.6 from T-180 (reported, not replayed here) and the verified one is Karakus's 10.512492; at 111 and 112 T-180's reported a(111) = 10.654002... and a(112) = 10.711734... are above the claimed value; at 122 the reported bound is Green's 11.22928087555 from DS7 (proof not recovered); at 126 T-180's reported a(126) = 11.313323... is above 281/25.
- Open issue 1060 (de Winter) reports lower bounds at 166 counts from 26 to 318, unregistered; whether it covers these eight is for stage 3.

**What stage 3-4 needs.**
- Retain: the issue body and the attachment, once it can be downloaded.
- Check: the arithmetic 306/25 - 1 = 281/25; the two premises of claim 2 (a retained upper bound below 12 at 122, and the L-extension lemma s(n + 2k + 1) <= s(n) + 1 with k = floor(s(n))) against what the record already proves or cites; each count's present reported and verified lower bounds.
- Estimated compute: none.

**Owner questions visible at triage (not decided here).**
- Stage 1's table maps a consequence such as monotonicity to the parent's `scope` unless it settles a case. Are claims 1 and 3 recorded at all, as scope of T-327 and of a 122 entry, and with what credit?
- Report order and derived bounds: at 111, 112 and 126 a reported (unverified) T-180 value is already higher, while the verified value is lower. Which comparison governs?
- Is claim 2 (the L-extension contrapositive at 122) an entry of its own, and does the lemma it uses need a proof retained here?
- Licence: none stated.

Request entry: packing/campaign/result-requests.yaml, issue 1116, triage pending.

## Notes

2 December 2026, lane tri1202. Stage 1 triage recorded: the request entry for issue 1116 is in draft pull request 1118 (branch claude/intake-2026-12-02-triage, eb3400bb2f) with triage pending. Nothing is retained, replayed or registered yet. An acknowledgement is drafted, not posted, for the coordinator. Next: stage 2 retention at the pin named above.
