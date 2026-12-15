---
type: is
id: is-01m9pr6x265sje12v2qt66av6t
title: "Import David Park: s(30) > 7369/1250 = 5.8952, revision 2 of s(30) > 5.8945 (#1226)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-t1213c
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T03:47:41.254Z
updated_at: 2026-12-15T12:00:18.330Z
started_at: 2026-12-13T03:49:09.160Z
closed_at: 2026-12-15T12:00:18.330Z
close_reason: "Settled on main (PR #1244 registered + PR #1256 recorded Stage 7 replies)"
resolution: null
duplicate_of: null
---
Issue 1226 (account davidpark7500-code, 2026-12-12T20:18Z), revised by its comment of 2026-12-13T02:51Z. Source: two GitHub user-attachment zips, Thirty-Squares-Public.zip (stated SHA-256 fd80ed4b...) and Frontier-30-58952.zip. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13 triage (lane t1213c, stage 1, read-only). Issue #1226, davidpark7500-code (David Park, first-time submitter), body 2026-12-12T20:18:12Z; comment issuecomment-7664692116 created 2026-12-13T02:51:48Z, edited 02:52:11Z (read_through set to the edit). No other comments at 03:57Z.

NOT CHECKED: both attachments. curl -L of https://github.com/user-attachments/files/36268721/Thirty-Squares-Public.zip (03:54:43Z) and https://github.com/user-attachments/files/36274550/Frontier-30-58952.zip (03:54:44Z) returned HTTP 403 from this session's network proxy: "This GitHub API path is not available: sessions are bound to their configured repositories." Not retried (policy denial). So no size, no measured SHA-256, the stated fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b is unchecked, and no file in either archive was read. Comment states no digest for Frontier-30-58952.zip. Precedent: #804 (403, 25 Oct), #847 (403, 4 Nov; ack asked for a public commit and a SHA-256), #1116 (HTTP 200, 7 Dec; pinned URL + size + SHA-256 + Content-MD5, digest-only custody in grotex-1116-derived-lower-2026-11-28/acquisition/sources.json since no licence). Issue texts pinned: body 1,944 B LF, SHA-256 e236cab4a9e4516c9f1765ad26c99738a0beec273c230d59c61deecf94c2a8b0; comment 1,177 B, SHA-256 590376e12e14bb92e9259583b8a6131699539945c9d6093fbcfa624cdf3f923e.

Claim map (stated values; exact arithmetic):
- n30-lower-5.8945 (body): s(30) > 5.8945; 477 input rectangles, 3,423 orientation intervals, 34,620,199 nodes; `python3 controls.py`, `python3 verify.py 8`; Python 3.10+, C++17 with __int128. 11789/2000 - 589339001/10^8 = 110999/10^8 = 0.00110999 above T-375 (reported = verified at 30, de Winter small-search, #1060 D, credited de Winter after Hosono, Khalili, Gharabaghi, Ozden, Tokoharu, Levy). The body's "5.89339001 (T-375)" matches main. S3 draft.
- n30-lower-7369-1250-revision-2 (comment): s(30) > 7369/1250 = 5.8952; primary verifier 4,473 intervals, 47,144,767 nodes; alternate geometric verifier 4,484 intervals, 47,248,746 nodes; controls passed; `python3 -B verify.py 5`. 180999/10^8 above T-375, 7/10^4 above 5.8945. S3 draft.
- n30-restricted-rotation-supplement (body): restricted-rotation results in the first archive's fast folder (`python3 -B run_all.py`); content unknown until read. Unscored.
- Upper bound at 30: grid 6. No other open issue states a bound at 30. Report order: 5.8945 (20:18:12Z, 12 Dec) then 7369/1250 (02:51:48Z, 13 Dec), each stronger; the revision supersedes 5.8945 if both stand.

Two keys, not one: the record keys an author's own later raise at a count where it was made, the earlier key keeping its claim (#1042 n161-four-region-follow-up, keyed before that issue's 20 Nov triage; #366 n18-4704; #485 s40-continuous-pose and s40-new-supports; #799 row-2459-v2), matching the runbook's triage table row for a later release that raises an earlier one. The comment withdraws nothing ("improves our previous submission"); the two certificates differ (3,423 vs 4,473 intervals, different archives); only the first archive is said to carry the restricted-rotation results. Stage 3 decides which is current.

Credit: David Park by name (Park in compact credits) per attribution.md; @davidwilliamp (X) and davidpark7500-code (GitHub) are identifiers; "The Frontier Project" (comment signature) is a project, not a person. render_announcement tags an X handle only from a contributor profile with a `twitter` link, a GitHub profile's twitter_username tied to the credited name (--github), or a RECORD_HANDLES quote; none exists, and the GitHub profile was not read. A packing/contributors/people/david-park.md profile citing the issue body (stage 3, owner's call) would let the announcement use @davidwilliamp. AI: ChatGPT developed methods, arguments, verification code and drafts; Park initiated and directed. "Following Joshua's recommendation" (comment): no maintainer comment is on the issue.

Priced plan (blocked on custody):
1. Custody first: the ack asks for the pinned repository the body offers (a commit with both archives or their contents) and the SHA-256 of Frontier-30-58952.zip; or a session that can reach github.com/user-attachments downloads both, pins URL, size, SHA-256 and time, and checks fd80ed4b… .
2. Then read the format. The source states node counts only, no CPU time; T-375's replay at 30 took 446 CPU-s, so a replay is probably minutes to an hour. If the certificate is a rectangle measure with total below 30, this repo's r1185 programs (V-de-winter-1185-review-slit-bnb) decide it over the whole pose space from the measure alone after a conversion to their field format (a small W7 conversion slice); the per-interval structure (3,423 / 4,473 intervals) suggests a checker per angular interval, which r1185 does not need.
3. Mathematical review of the argument (author asks for it), then replay; restricted-rotation results recorded as stated once read.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this report, and welcome. I've recorded the filing as David Park's, with the AI assistance as you describe it (ChatGPT developed the methods, arguments, verification code and drafts, and you initiated and directed the work). It holds three things, each recorded as stated: $s(30) > 5.8945$ for unrestricted rotations from the issue body, with its certificate of 477 input rectangles and 3,423 orientation intervals; your revision 2 of 13 December, $s(30) > 7369/1250 = 5.8952$, with 4,473 and 4,484 angular intervals under its two verifiers; and the supplementary restricted-rotation results in the first archive.

Against the register, 30 holds `T-375` at 5.89339001 as both its reported and its verified lower bound, as you say. 5.8945 is 0.00110999 above it, and 5.8952 is 0.00180999 above it and 0.0007 above 5.8945. No other open report states a bound at 30. The two bounds are recorded separately, in the order you reported them, since they rest on different certificates. If both stand, the revision supersedes the first.

The files are not pinned yet. This session could not download the two attachments, `Thirty-Squares-Public.zip` and `Frontier-30-58952.zip`, because GitHub's user-attachment links are not reachable from here. So the SHA-256 you gave for the first archive has not been checked, and nothing in either archive has been read. You offered a separate pinned repository, and that would help: a public repository holding both archives, or their contents, at a commit, together with the SHA-256 of `Frontier-30-58952.zip`. The record can then pin each file by commit and digest.

Nothing has been checked here yet, and neither bound is in the register. The import is tracked on think-kk7y. Once the files are pinned, a mathematical review of the argument comes first, then a replay of each certificate, including whether a checker this project maintains can decide it without your code. The restricted-rotation results will be recorded as you state them once they are read. I'll follow up here as each step reports.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)

---
_Generated by [Claude Code](https://claude.ai/code)_
