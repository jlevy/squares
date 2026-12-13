---
type: is
id: is-01m9pr6xgtjdvmgwjmhx8qe4nr
title: "Import Joost de Winter: s(20) = 5, candidate computer-assisted optimality proof (#1227)"
kind: task
status: in_progress
priority: 2
version: 9
delegate: intake-2026-12-13
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T03:47:41.722Z
updated_at: 2026-12-13T10:57:31.549Z
started_at: 2026-12-13T03:49:09.502Z
---
Issue 1227 (2026-12-12T20:19Z). JoostdeWinter/square-packing tree 97eaa74 s20_proof. Extends the s(20) > 99/20 of think-6ul3 (#1055). Optimality claim: significance S4/S5 candidate; case label n-20 added. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13T04:00Z, lane t1213d (stage 1 triage of #1227). Entered pending in result-requests.yaml at b336103975 on worktree-agent-a8dd02a077fc26044; nothing executed or reviewed.

Pin: JoostdeWinter/square-packing 97eaa74bf7f18730136682ca3f39b1ca7aecb27d (head of main at the read, the commit the issue links), folder s20_proof, Git tree 0bc54a39f56fb08a91be34ed982533b8af37cec4, 149 files, 5,380,521 bytes. c0fa786 (20:17:17Z, Co-Authored-By Claude Opus 5.5) added it; 97eaa74 (20:18:00Z) only renames GPT-6.2 Astra to GPT-6.3 in the root README; issue 20:19:15Z. SHA256SUMS (blob 71855d6c, 16,042 bytes, SHA-256 11903e8c...e4f1): 148 lines, all match the pinned blobs (re-hashed from Git objects; all 149 extracted files equal their blobs). Key files: SquareMath-s20-proof.pdf 7d2a2932 / 320,154 / fd5b8101...f24f; README.md ee233a24 / 9,063 / f7c946f6...e52e; reproduce.py 19b12785 / 7,882 / 23ba4942...5b34; quick.py 8aaca992 / 3,847 / 6690e115...a405; results/decisions.json ea6c6c53 / 65,120 / 769bbb00...351b; src/ tree 6a948ff7 (25 files) + tests/changes.cpp = 136,574 bytes, 3,038 lines of C++; enclosures/ tree 09af516c, 65 files, 4,378,643 bytes (never read by the full replay; size matters for OR-18 at retention). Licence: repository MIT (Joost de Winter 2026); no notice in the folder; PDF names no author.

Claim map: one claim, s(20) = 5 (lower half: no packing of 20 unit squares, independent rotations, in side < 5; upper half: grid). Register at main 0c7c343063: upper 5 (E-basic-grid-upper), lower T-374 = 491274373/100000000 (de Winter #1042, V3/C3). Gain 8725627/100000000 = 0.08725627; closes n = 20, the k = 5 member of s(k^2-5) = k (T-298 k >= 7, T-382 k = 6, both V0/C1). Open lower reports at 20, unregistered: #1055 99/20 (2026-11-20T19:58:09Z, think-6ul3), 99951/20000 (comment 7058955337, 2026-11-21T06:59:02Z, think-guls). Order 99/20 < 99951/20000 < 5, each stronger than the last; #1227 supersedes both if it holds. T-381 (restricted, V3/C3, S2, dad9c3f): one-axis and small-equal-tilt parts follow from s(20) >= 5; common-orientation part excludes the closed board at 5 and does not.

Mira-Cult: README says no dependency on Mira-Cult/math. Checked: no s20 blob equals any of the 20 Mira-Cult blobs pinned in packing/resources/web/de-winter-n20-1055-preparation-2026-11-21/acquisition/upstream-blobs.json; lines of >= 30 non-space chars shared with those 20 files: 7, all boilerplate. 7 s20 files are byte-identical to non-Mira members of #1055's n20-proof-499755.zip (src/endpoint_chords.inc, src/depth.cpp, data/racks{6,14,50,500}.txt, data/moves.txt). The 53,361 / 6,787 partition is #1055's side-five screen's. Structural derivation from Mira's kernel: for the review.

Validation plan (no cap set for this pass; the source prices the replay at minutes, so it can run in the pass at stage 4):
- Producer replay: `python3 -Bu reproduce.py OUT --jobs 4` (Python >= 3.10 with assertions, GNU C++17, no network), then `quick.py --dense`, `controls.py`, `grid_digest.py`, the UBSan tests (src/test.cpp, tests/changes.cpp), optional `compare.py`. Cost: issue 13.5 min on 2 cores (~27 CPU-min); README 292.6 s at 8 workers on 9 logical CPUs (<= 39 CPU-min). ~0.5 CPU-h; here (4 cores, g++ 13.3.0, CPython 3.14.7) an estimated 7-10 min wall. Reproduced with the producer's code only.
- Blind stage 4 review (tbd-strong-max, own worktree, own code): PDF, Geometry.md, Paths.md, grid/Proof.md, corner/Proof.md; trust point the C++ geometric reductions (screens at 32/64 bins, refinement, stripe, combine, turns, cap, squeeze, tighten). Reviewer family: the source used GPT-6.3 Astra (proof) and Claude (replay/audit); a third family (as T-367's Gemini review) is independent of both.
- Clean-room parts: (a) the two 22-mark covers and 141 auxiliary cover uses: candidate first-party sqpack.cover (Bentz-lemma cell certifier), after checking its closed-tile/positive-clearance hypothesis at side 5 (W7 slice if it needs extending); (b) orbit census 53,361 -> 6,787 {1:3, 2:11, 4:212, 8:6561}: trivial; (c) 8,400 bijections, screens to 594 and 88, endpoint to 47/62, and the 16 geometric closures (tighten 5, fine-path 4, coordinate 2, partition 2, cap 2, squeeze 1): C++ only, no checker here, large W7 slice (cf. T-382/T-383, whose kernels were never re-implemented; T-383's clean-room refuter decided 0/6 sampled cases); (d) 41 path, 4 grid (290 integer certificates), 1 corner closures: cheap exact-rational re-derivation. r1185 (slit densities) does not apply.
- Rungs by precedent: one accepted blind review -> V0/C1 S5 as T-382/T-383; plus replay reproduced with the producer's code -> V3/C3 as T-367; V4/C4 needs a second accepted adversarial review by a distinct reviewer and a human oversight record. S5 registration owes a News item; stage 6 paper once confirmed.
Draft significance: S5 (T-382, T-383, T-384, T-367); S4 alternative (T-052 s(21) = 5 was S4).

think-6ul3 (proposal, bead not edited): the sweep reads its description sentence on "the relation to the #1039/#1042 rows at 20 (think-fv42)" as a wait; #1039 closed 2026-12-09 and think-fv42 closed (T-374 registered), so that wait is over. Its real blocker, recorded on the #1055 entry, is the Mira-Cult/math@78bec6a licence, which T-383's unfinished confirmation assigns to think-8x11. The bead is also stalled (delegate codex-intake-1119-01a1fb, last update 2026-11-21). Proposed: do not resume the 99/20 replay now; give it a new owner, `hold: blocked` and a notes line `blocked_on: think-uu1r, think-8x11`, so it waits on #1227's review and the licence; if #1227 is accepted, 99/20 and 99951/20000 become superseded earlier reports and the owner decides whether they are registered as history or closed as superseded; if it is not, think-6ul3 resumes on the licence path as before.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this submission. I've recorded the filing: a candidate computer-assisted proof that $s(20) = 5$, that twenty unit squares, each free to rotate, do not fit in any square of side less than five, with GPT-6.3 Astra (OpenAI) for the proof and software under your direction and Claude (Anthropic) for the replay and audit, as disclosed. It is pinned at `JoostdeWinter/square-packing@97eaa74`, folder `s20_proof` (149 files): `SquareMath-s20-proof.pdf` (320,154 bytes, SHA-256 `fd5b8101…f24f`), `reproduce.py` (`23ba4942…5b34`), `quick.py` (`6690e115…a405`), `results/decisions.json` (`769bbb00…351b`) and the C++ sources under `src/`. All 148 lines of the folder's `SHA256SUMS` match.

Against the register, 20 holds 5 from the grid as its upper bound and $491274373/100000000 = 4.91274373$ (T-374, from your #1042) as its lower bound, so the claim would close the case. The unrestricted lower bounds of #1055, $99/20$ and $99951/20000$, are not in the register: they rest on Mira Cult's exclusion code, whose licence is still open. Your README says this proof does not depend on Mira-Cult/math, and in pinning it I found none of its files among the 20 Mira-Cult files that the #1055 archive embeds.

What will be checked: the full replay from the raw point sets with `reproduce.py` (you price it at 13.5 minutes on two cores), `quick.py --dense` and the controls, and a mathematical review that starts from the PDF and treats the C++ geometric reductions as the point to examine, as you suggest. The covers, the orbit count and the analytic closures (the path inequality, the 290 integer certificates and the corner case) can also be checked independently of your code; for now the two screens and the remaining geometric closures can only be reproduced with it.

Nothing has been checked or run here yet, and the result is not in the register. The import is tracked on think-uu1r; a mathematical review comes first, and I'll follow up here when it reports.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)

---
_Generated by [Claude Code](https://claude.ai/code)_

Stage 4 review (lane r1227, 2026-12-13): NOT DECIDED, held; no finding blocking; F7 major (contacts::forbid, matching.inc, refinement.inc: ~3,000 lines of C++ carry the screens, enclosures and 16 closures with no independent check). Decided independently: base cover, orbit census, 58/58 path steps (on supplied enclosures), corner numeric inequalities. Full source replay passes (998.9 s at 2 jobs), byte-identical regeneration. S5 confirmed. Validation beads: think-ck36 (W1, independent propagation/screens), think-65z0 (W2, grid rows without localLP.py), think-4wb2 (W3, full-angle covers), think-xja2 (W4, transposed corner table, cheap). Review PR #1233. Owner questions: O1 wait for W1 before registration (recommended); O2 a reviewer of another model family for the C++ (F8: producer audit and review both Claude); O3 provenance of src/ enough? Draft follow-up reply: scratchpad replies/1227-review.md (post after #1233 merges and deploys).

2026-12-13 08:14Z: author answered A1-A4 of the #1227 review with attachments/SquareMath-s20-1227-supplement.zip at c55e2ef (SHA-256 1aba315c...e97b, 25 entries); submitted proof unchanged; author-side checks sharing the original propagation and branching logic; W1 left open. Pinned in result-requests.yaml, not retained or run.

2026-12-13 10:52Z (edited 10:53Z), NOT YET IN THE RECORD: author comment on #1227 (issuecomment-7670875689) reports author-side work on W1-W4 (OpenAI Codex): JoostdeWinter/square-packing a01a436 (10:51:20Z) adds s20_w1_review/ (127 files, 50,417 lines): alternative elimination certificates for all 8,400 assignments (8,363 + 26 + 11 sets) with pilot.py for mask pair 2097119_3145725 (13 assignments), not reproducing the 62 branches / 65 enclosures; quick.py regenerates 76,606 inequalities for the four new grid systems with 289 integer combinations (290 -> 289 because row 1608's lower half now closes geometrically); covers.py checks the base cover and 28 displaced variants; corner.py checks assignment 26 (row 6431) in both orientations. Author leaves W1 open and ASKS: would an independent check of the assignment enumeration and these alternative eliminations meet W1's objective, or is a direct comparison with the original 62 branches and 65 enclosures preferred? That answer is the reviewer's/owner's. The next intake pass records the comment (read_through) and the a01a436 watch read.
