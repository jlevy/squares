---
type: is
id: is-01m9pr6xycrcv5aybrn8tzmdrc
title: "Import Hakan Karakus: s(k^2+k-5) > k+1/2 for every k >= 6, s(37) > 13/2, and 39 improved entries (#1228)"
kind: task
status: closed
priority: 2
version: 8
delegate: intake-2026-12-13
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
review: null
created_at: 2026-12-13T03:47:42.156Z
updated_at: 2026-12-15T12:00:20.406Z
started_at: 2026-12-13T03:49:08.472Z
closed_at: 2026-12-15T12:00:20.406Z
close_reason: "Settled on main (PR #1244 registered + PR #1256 recorded Stage 7 replies)"
resolution: null
duplicate_of: null
---
Issue 1228 (account Hakkush-07, 2026-12-12T21:58Z). Source Hakkush-07/square-packing at f87a04859c27c63857464c8253254f3d59316ed0 (paper, verifier, Lean statements). Related open beads: think-nxp7, think-s786. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13, triage lane t1213b (think-gvta): issue #1228 entered pending in
packing/campaign/result-requests.yaml at worktree commit d6f893c6eb (branch
worktree-agent-ac3a0f7a25047e3d6), with a watch read of Hakkush-07/square-packing
through f87a048 pointed here.

Keys:

- From the issue: n37-strict, finite-strict-bounds (14 measures: 42, 50, 51, 65, 66, 67,
  74, 83, 84, 85, 93, 104, 105, 127), half-integer-theorem, half-integer-gain,
  deletion-entries (14) and border-entries (6).
- From the release only, sourced to blob URLs at f87a048: half-integer-rectangles,
  seven-sixteenths-and-w9.9, grid-threshold, slicing-estimate and goebel-thirteen-tiles.

Pin: f87a04859c27c63857464c8253254f3d59316ed0, the head, 52 min 56 s before the issue. The
source has no checksum list; 56 files are pinned by blob, bytes and SHA-256 in the
entry's notes (paper tex/pdf, 15 measures, field8, field16, survey.csv, coverage.cpp,
wall.cpp, finite/geometry/periodic/verify.py, verify.sh, inputs.txt, Export.lean, README,
PROVENANCE, 16 Finite Lean modules, Signatures/Axioms/Imports.lean and the lake files).
The code is Apache-2.0 and the papers CC BY 4.0. licenses/ holds Hosono's MIT notice, de
Winter's licence (identical to his repo's) and this repo's LICENSE (byte-identical).

Header check (own script, -I, copies): all 15 measures name the count and the paper's
frame. Each stated total equals the exact sum of its rows and is below n (by 1e-7 to
1.0009e-5), and the row counts equal the paper's orbit counts. Frame differs from L at
42, 65, 67, 83 and 105 (a centred board, per PROVENANCE). Coverage is not checked.

Register (exact): all 39 counted entries lie above both lower lanes and below the verified
upper bounds.

- 13 single bounds: T-375 is raised at 37, 50, 65, 66, 67, 74, 83, 84, 85 and 104 and
  T-362 at 93. At 42, T-090 (verified) and T-388 (reported) are raised. At 127, T-083 and
  T-084 are raised by 0.2181 and T-180 by 0.1283.
- 51 and 105 are below T-375.
- The 26 further entries raise the verified lane by 0.00315 to 0.1996 and the reported
  lane (T-180, T-375 or T-388) by 0.00315 to 0.1147.
- Uncounted verified-only consequences by deletion: 155, 181, 209, 239, 271 and 305.
- The 32 survey inputs are all at or below the verified lane and come from V3/C3 entries.
- Theorem cases to 324: k = 6 to 17, so n = 37, 51, 67, 85, 105, 127, 151, 177, 205, 235,
  267 and 301.

Overlaps: #1222 (earlier) holds s(127) >= 112847/10000; this issue supersedes it there. The
border entries use #1222's argument. #1223 names 127, 154, 206, 236, 267, 270, 303 and
304 (eight counts, not six), but its statements are about upper-bound local minimality
and do not compete. think-nxp7 (7390ca3) and think-s786 (79e7a2e) are separate subjects.
f87a048 refactors their modules and manuscripts, so one packet at f87a048 could serve all
three.

Priced plan:

1. Source replay: verify.sh (Python 3.10+, C++17 with __int128 and UBSan; g++ 13.3 is
   here). Run finite --n 37 first, then the full set. Estimate: well under 1 CPU-hour,
   since the README says "several minutes" on 2 workers.
2. Lean: v4.36.0 plus the Mathlib cache. Build SquarePacking.Finite, check Export.lean
   against inputs.txt, then Axioms.lean and Signatures.lean. Estimate 1 to 2 CPU-hours,
   which needs releases.lean-lang.org and cache.mathlib.org. The coverage facts enter as
   hypotheses (BoardCertificate, SmallBoards, HalfIntegerField, FineField, WallEnvelope,
   Certificates and CitedBounds).
3. Independent check: the 15 measures through the r1185 clean-room checker
   (V-de-winter-1185-review-slit-bnb), adapted for a concentric board in a frame of
   another side with no slit. Estimate 1 to 3 CPU-hours.
4. The periodic part (field8 for k >= 12; field16 plus the envelope for k >= 16; wall.cpp's
   first-moment argument) has no checker here. It needs either a W7 clean-room
   periodic-wall checker or a review plus a replay on the source's code.
5. The deletion and border entries are arithmetic and were done at triage.

Draft significance S4, which would owe News on registration.

Register action by the stage 1 table: the theorem with an unbounded parameter is one entry
whose scope is k = 6 to 17, and that scope covers the deletion and border entries. The
other finite bounds form one entry, or join the theorem's. 51 and 105 stay in the packet.

Owner questions:

- Where the finite W statements go: rectangles, the grid threshold and W(9.9).
- Whether the Goebel thirteen-tile obstruction (65 and 82) is an import of its own.

Nothing from the source was executed.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this report. I've recorded the filing: s(37) > 13/2, and s(k² + k − 5) > k + 1/2 for every k ≥ 6, with the 39 entries you count against the survey, credited to Hakan Karakuş building on Hiroaki Hosono and Joost de Winter, with ChatGPT and Codex assistance as disclosed. It is pinned at `Hakkush-07/square-packing@f87a048`. The repository carries no checksum list, so the record pins each file itself: the paper (`how-little-can-half-a-unit-cost.pdf`, 285,522 bytes, SHA-256 `00d209b4…3a00`), the fifteen measures under `data/finite/` (`37.txt`, 73,955 bytes, `55943c6c…bf15`), `field8.txt` (`94e261d4…48f9`), `field16.txt` (`0d51d5ce…9ed7`), `coverage.cpp` (`d85431b6…38aa`), `wall.cpp` (`9c503803…14a5`), the Python checkers, the `SquarePacking/Finite` modules and `verification/Signatures.lean` (`2fe43f37…265b`).

Against the register, all 39 entries lie above both the verified and the reported lower bounds held on our side and below the verified upper bounds. At 51 and 105 the measures give 15/2 and 21/2, below the standing bounds, as you say. The fifteen measure headers agree with the paper's table in count, frame side, orbit count and total mass, and each total is below n. Deletion from the same bounds would also raise the verified column at 155, 181, 209, 239, 271 and 305, which the issue does not list. The 32 survey inputs are each at or below the verified bound held now.

On overlaps: #1222, opened earlier the same day, states s(127) ≥ 112847/10000. Yours is later and stronger, and both are recorded in that order. #1223 names eight of your counts (127, 154, 206, 236, 267, 270, 303 and 304) in a claim about upper-bound packings, which does not compete. The same commit also states the rectangle bounds, the grid threshold for 6 ≤ x < 10, W(9.9) ≥ 6.01 and the Göbel thirteen-tile obstruction. The issue does not mention them, so the record lists them for the maintainer to decide how each is held.

Nothing has been run here yet: neither `verify.sh` nor the Lean build, and coverage has not been checked. Nothing is in the register. The import is tracked on think-rm6v. A review comes first, and I'll follow up here when it reports.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)

---
_Generated by [Claude Code](https://claude.ai/code)_

Stage 4 review (lane r1228, 2026-12-13): sound, no gap; thirteen findings all notes; S4 confirmed. Decided clean-room: s(37) > 13/2 and s(67) > 17/2 (r1185); exact checks of array facts, savings, envelope, integrality; argument (Theorem 6 too) worked by hand. Replayed only: thirteen measures (think-tjm1), k >= 12 corner/wall/small-tilt (think-t4at); Lean read only, hosts denied (think-iie2). F5: WallGains (Clamping.lean:29) is a hand argument, no program checks it. F8: six consequences 155 (25/2 + 1/1386 after freeze), 181, 209, 239, 271, 305 not in the issue. F12: 53 files enumerated vs 56 in bead. Review PR #1235. Owner Qs: rungs; record the six consequences; #1222 row 127 supersession; credit (PROVENANCE.md also names Tokoharu and Joshua Levy); the three validation blocks. Draft reply: scratchpad replies/1228-review.md. News owed at import (S4).
