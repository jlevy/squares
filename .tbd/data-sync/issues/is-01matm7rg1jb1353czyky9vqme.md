---
type: is
id: is-01matm7rg1jb1353czyky9vqme
title: "Import Ender Bailey: s(42) >= 6.95 (raised from 6.94 by comment 8105152090) and s(41) >= 6.90, 45 marks with three and four unused, 3,611 and 37,526 cases closed by two programs (check43 and look42 in C++ integers, a Python and Numba search), ender-bailey/square-packing-results 7780952 and 2f6a42e (#1466)"
kind: task
status: in_progress
priority: 2
version: 7
delegate: coord-1225
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:10:54.593Z
updated_at: 2026-12-30T02:49:26.390Z
started_at: 2026-12-27T02:10:58.637Z
---
Triage (stage 1) of jlevy/squares#1466, entered in packing/campaign/result-requests.yaml with triage pending by lane-r-1227 (under think-sy2r, coord-1225) on 27 December 2026, commit 80625a11e6 on the local branch lane-r-1227. Ender Bailey (ender-bailey, id 280516493) reports s(42) >= 6.94 and s(41) >= 6.90 in the body (pin 7780952924a220e965e23cc7fabf70193699a4f8) and s(42) >= 6.95 in issuecomment-8105152090 of 22:40:00Z on 26 December (pin 2f6a42edcf2ed01d38cdf53ca69198f3494ab9f8), by 45 marks with three and four unused, 3,611 and 37,526 cases, each closed by check43/look42 (C++, integers rounded outwards, adapted from de Winter's s31_chords_dec20 check.cc, the file #1355's review audited) and by src/marks / scripts/finer_marks.py (Python and Numba, floating point with a 1e-8 margin). Claude Opus 5.6 is disclosed (commit trailers and README). The 6.94 result is folded into 6.95 by the same-author pre-stage-4 rule. The head e4e32a3 adds work none of the issue reports (packings above 1024, a Lean check of 72, which #1467 reports); not taken in. Nothing retained, built or run.

Mapping against main 8df48af792: at 42, 6.95 is above T-438's 6.875 and T-468's 6.9 (Kim), below 7; at 41, 6.90 is above T-440's 6.80391 and T-468's 6.85, below 6.92669. s(43) >= 6.95 follows (PROOF.md states the 43-square version): above T-441's 6.94363, below T-530's reported 7.

Owner's questions, not decided: (1) owner decision 20 (think-6vw5): registration of a result resting on search programs outside Lean before they are audited; (2) the replay, 10.6 + 20.9 CPU-hours at 42 and 58 + 90 at 41 by the source, above any cap this pass has; (3) whether a floating-point second program that shares the marks, cases and rules counts as a second check; (4) the relation to T-468's bounds at 41 and 42 by the same 45-mark structure (#1373, held for the owner); (5) the credit "Ender Bailey using Claude Opus 5.6", with de Winter, Bentz, wlo2, Mira Cult and Kim named in the lineage; (6) retention (about 2.5 MB; MIT plus de Winter's MIT notice).

## Notes

lane-r-1227, 2026-12-27: entered #1466 in packing/campaign/result-requests.yaml at triage pending on the local branch lane-r-1227 (from 8df48af792), commit 80625a11e6, with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-r-1227-triage-1461-1466-1468.yaml; read in the author's comment 8105152090 (22:40:00Z on 26 December) as the s(42) >= 6.95 result, the 6.94 one folded; added the intake label at 02:09Z; posted no comment. Stages 2 and 3 not taken; the reasons and the owner's questions are in the entry's notes and this bead's description.

Draft acknowledgement for jlevy/squares#1466, rendered on 2026-12-27 by `check_requests --draft 1466` from main 8df48af792 with lane-r-1227's packing/campaign/result-requests.yaml at b97bc60542 copied in. NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(42) ≥ 6.95 for unit squares rotated freely: 45 marks are placed so that every unit square in the container contains one, each square owns the mark nearest its centre, so three marks are unused, and each of the 3,611 cases up to reflection is closed at side 6.95 by check43/look42.cc, in integers rounded outwards (334,505 steps, 10.6 CPU-hours), and by scripts/finer_marks.py, in floating point with a safety margin (202,476 steps, 20.9 CPU-hours), with the outcomes in results/n042-side-6.95.csv: Triage is pending. The source is pinned and not retained, and no program has been run here. Whether a result resting on search programs outside Lean is registered before they are audited is the owner's question (think-6vw5); the replay, about 31 CPU-hours for both programs by the source's figures, whether a floating-point second program counts as a second check, the relation to Yubin Kim's earlier bound at 42 by 45 marks (T-468) and the credit are the owner's too (think-qnhe).
- s(41) ≥ 6.90 for unit squares rotated freely, by the same 45 marks with four unused: each of the 37,526 cases up to reflection is closed at side 6.90 by check43 (58 CPU-hours) and by src/marks (90 CPU-hours), with the outcomes in results/n041-side-6.90.csv: Triage is pending. The source is pinned and not retained, and no program has been run here. The owner's questions are those of the bound at 42, with a replay of about 148 CPU-hours for both programs by the source's figures, and Yubin Kim's earlier bound at 41 (T-468) (think-6vw5, think-qnhe).
- s(42) ≥ 6.94, the issue's first bound at 42, by the same cases closed at side 6.94 by check43 (26 CPU-hours) and by src/marks (35 CPU-hours): Superseded by the author's own s(42) ≥ 6.95 in the comment of 22:40:00Z on 26 December, before anything was reviewed or run here, so it is folded into that result and gets no replay of its own.

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

lane-ag-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r, coord-1225): ender-bailey/square-packing-results past the e4e32a3 read adds a Lean 4 proof of #1466's earlier value at 42, which this bead owns as #1466's import; no new bead. 4cc37b8 (03:20:25Z on 27 December, "Add the Lean proof that 42 unit squares do not fit in side 6.94") adds lean-42/ and edd788e (03:20:40Z) adds its trees as lean-42/trees-42.tar.xz (38,511,308 bytes; 494 MB and 362 files unpacked, by the README), each authored by Ender Bailey with a Co-Authored-By trailer naming Claude Opus 5.6; lean-42/ is 396 files, 38,967,821 bytes at the head 7c9f40c (Git tree e41a9bbe0129). As lean-42/README.md states it, not checked: Marks.N42.not_packs, `¬ Sq26.Packs 42 (347 / 50)`, and Marks.N42.side_gt, L > 6.94 for any packing of 42 in side L; "This is for 6.94, not 6.95", which still rests on the two programs; the same 45-mark, 3,611-case argument with its own integer checker (MarksCheck/), whose correctness is proved in Lean (Marks/, Board.not_packs, for any count, side and marks), with the marks moved toward the centre by a factor of 0.9995; native_decide used 365 times, so Lean's compiler is trusted as well as the kernel (the correctness proof in Marks/ does not use it); the whole build about 85 processor hours, run once on one computer, and from this folder on a second computer only Marks, Cases.N42.Core and three of the 362 case files (23 of 3,611 cases); nobody outside the project has reviewed it. Credit as stated: the statement, the reduction to cases, the angle grid, the starting regions and the mark check are Michael Lingzhi Li's (packing-26-unit-squares, MIT, Marks/Overlap.lean adapted under LICENSE.Li); marks with lines go back to Joost de Winter's proof for 31; Yubin Kim used 45 marks with three unused for 42; the checker, its proof and the trees were written by Claude Opus 5.6 in Ender Bailey's project. The root README adds a row "s(42) > 6.94, in Lean 4" and drops the formal proof of 42 from its Not done list, keeping 6.95 for 42 and 6.90 for 41 there. Neither #1466 nor any comment on it reports the proof (two comments, the author's of 22:40:00Z on 26 December and the acknowledgement). For stage 1, not decided: whether it is recorded with #1466's results (a formalization of the 6.94 value the issue first reported) and how; its replay, about 85 CPU-hours by the source, above the owner's 40 CPU-hour item cap; and the 38.5 MB archive, which OR-18 keeps out of Git. intake-watch.yaml's read of 7c9f40c names this bead for lean-42/. Read from a clone made without a checkout (`git log`, `git diff --stat`, `git show --name-status`, `git ls-tree -l`, `git show` of the READMEs); nothing retained, built or run.

2026-12-30 (coord-1225 from lane-bm-1230's draft, think-sy2r): #1466 was closed on 28 December with T-553, s(42) >= 6.95 and s(41) >= 6.90 with the 6.94 folded in, registered as reported at V0/C0 under owner decision A3 (think-752p), its audit and case replays left on this bead. What holds it is the owner: the replays are priced in CPU-hours (about 31 at 42 and 148 at 41 for both programs, about 85 for lean-42), which a pass with no compute cap set does not start, and whether a floating-point second program counts as a second check stays the owner's question on #1466's entry.
blocked_on: owner
