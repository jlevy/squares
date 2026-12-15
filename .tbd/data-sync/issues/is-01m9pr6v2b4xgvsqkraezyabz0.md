---
type: is
id: is-01m9pr6v2b4xgvsqkraezyabz0
title: "Import Joost de Winter: 21 lower bounds derived by deletion and integer borders from confirmed bounds (#1222)"
kind: task
status: closed
priority: 2
version: 9
delegate: intake-2026-12-13
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T03:47:39.211Z
updated_at: 2026-12-15T12:00:22.501Z
started_at: 2026-12-13T03:49:08.114Z
closed_at: 2026-12-15T12:00:22.501Z
close_reason: "Settled on main (PR #1244 registered + PR #1256 recorded Stage 7 replies)"
resolution: null
duplicate_of: null
---
Issue 1222 (2026-12-12T07:17Z). attachments/lower-derived-21.zip. A table closure, not 21 new proofs. #1228 uses its border argument. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13, triage lane t1213b (think-gvta): issue #1222 entered pending in
packing/campaign/result-requests.yaml at worktree commit d6f893c6eb (branch
worktree-agent-ac3a0f7a25047e3d6). Keys: n18-border-from-t367, deletion-from-t375 (13
rows), border-from-t375 (7 rows).

Pin: JoostdeWinter/square-packing at 97eaa74bf7f18730136682ca3f39b1ca7aecb27d (head).
attachments/lower-derived-21.zip was added by 15ea4eb7a8 (06:37:30Z, 40 min 5 s before
the issue) and is unchanged at head: blob 1e1fbf5c1d08d3ab9d779c31a8696d66e8cacd1a,
5,082 bytes, SHA-256 355b90de...5df0, which matches attachments/SHA256SUMS. Members:
README.md (1,334 bytes), derived-lower-bounds.csv (4,130 bytes, faad635b...66dd) and
verify_derived.py (6,713 bytes, 3de935bf...d019, stdlib exact checker with 5 negative
controls). No checksum list or licence inside the zip; the repo's LICENSE is MIT.

Claim map (exact, on this checkout):

- Premises: T-375 at 115, 125, 138, 148, 163, 190, 219, 250, 283 and 318 (strict at 163,
  190, 250, 283 and 318 per T-375's claims-final.csv), and T-367 at 27, s = 5 + sqrt(2)/2
  (non-strict). Each premise equals its case record's verified lower bound.
- Rows: 13 by deletion (116, 126, 127, 139, 149, 150, 164, 191, 220, 251, 284, 319, 320)
  and 8 by a border of width one (18, 117, 140, 165, 192, 221, 252, 285). Every border
  source is n + 2k + 1, and every row equals its premise less the width.
- Against the targets: every row exceeds the verified lower bound by the issue's gain to
  six places. At 18 the gain is 0.0017737 over T-374, at 126 it is 0.0447 over T-365, at
  149 it is 0.0273 over T-179, and at the other 18 counts it runs from 0.0027707 (127) to
  0.1396869 (116) over T-083 and T-084. No equal or stronger verified bound exists at any
  target.
- Every row is below the reported lower bound: T-383 at 18, T-298 at k^2 - 5, T-081 at
  k^2 - 4, and T-180 at 126, 127, 149 and 150, all V0/C1. The rows therefore raise the
  verified lane only, and lower_bound_claims would call each not-an-improvement.
- Not checked: the README's closure claim (1 to 324 under deletion, t-layer borders and
  q-fold tilings moves exactly these 21).

Overlaps: #1228 (later, 21:58:30Z) s(127) > 23/2 supersedes the 127 row in report order
and uses this border argument at 180, 207, 208 and 236 to 238. The bounds of #1219 to
#1221 and #1224 give no further row, and no other open report is at these counts.

Record treatment: the stage 1 table puts a consequence that settles no case under its
parent's scope, and none of these 21 rows settles a case. T-365 (He, #1116, S3, V3/C3) is
the precedent for registering a reported derived table as its own entry. 20 rows descend
from T-375 (de Winter's own entry); the 18 row descends from T-367 (wlo2). Owner/stage 3
choice: one derived entry like T-365, or T-375's scope plus a route of its own for 18.

Priced plan: no certificate replay. The premises are V3/C3, and both rules were proved in
the review of #1116. The decision needs exact arithmetic on the case records, already done
at triage, in seconds. verify_derived.py is the source's checker (under a second). An
exact closure scan has no maintained tool; verify_1116.py's scan_corpus_closure reads
Decimal printed values, so a maintained one would be a W7 slice. Draft significance S2.
Nothing from the source was executed.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this report. I've recorded the filing: 21 lower bounds derived from bounds already on the register, as a table update and not as new proofs, with the original certificates' credits to be kept and GPT-6.3 Astra named as having done the work. It is pinned at `JoostdeWinter/square-packing@97eaa74`: `attachments/lower-derived-21.zip` (5,082 bytes, SHA-256 `355b90de…5df0`), which matches its line in `attachments/SHA256SUMS`, holding `derived-lower-bounds.csv` (4,130 bytes, `faad635b…66dd`), `verify_derived.py` (6,713 bytes, `3de935bf…d019`) and a README.

Against the register, in exact arithmetic: each premise is the verified lower bound held at its count (T-375 at 115, 125, 138, 148, 163, 190, 219, 250, 283 and 318, and T-367's 5 + √2/2 at 27), each border row's source count is n + 2k + 1, and each row equals its premise less the width. Every row is above the verified lower bound at its target by the gain in your table and below the reported lower bound there, so as you say these would move the verified column only. Your strict signs at the rows from 163, 190, 250, 283 and 318 are T-375's own; the CSV writes all 21 as ≥, and the record keeps the issue's signs.

On overlaps: #1228, opened later the same day, states s(127) > 23/2, above this table's 112847/10000 at 127, and uses your border argument for six of its rows. No other open report states a bound at these 21 counts.

Beyond that arithmetic, nothing has been checked here yet. `verify_derived.py` has not been run, the README's statement that a closure over 1–324 moves exactly these 21 counts has not been checked, and the bounds are not in the register. The import is tracked on think-5rod, which also settles whether the rows are held as one derived entry, as #1116's were, or under the entries they come from. I'll follow up here when that is done.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)

---
_Generated by [Claude Code](https://claude.ai/code)_

Stage 4 review (lane r1228, 2026-12-13): ACCEPTED; nine findings all notes. All 21 rows re-derived exactly from main (11 strict, 9 non-strict, equality at 18 from T-367); both rules sound (border = T-365's one-layer step); closure over 1-324 moves exactly these 21; verify_derived.py replayed (21/21, 5/5 controls). Lane proposes S1 (not S2): routine consequences, no reported bound moves (T-156 precedent). Row 127 superseded by #1228 if imported. Review PR #1235. Owner Qs: S1 or S2; rungs; credit ("after" form per T-365); row 127; filing account JoostdeWinter. Draft reply: scratchpad replies/1222-review.md.

2026-12-13 08:30Z: author answered the #1222 review: issue now links 97eaa74; agrees a checker reading premises from the case records would help.
