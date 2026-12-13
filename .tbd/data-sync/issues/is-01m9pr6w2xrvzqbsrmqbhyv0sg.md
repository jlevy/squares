---
type: is
id: is-01m9pr6w2xrvzqbsrmqbhyv0sg
title: "Import Joost de Winter: eight strict lower bounds at 53, 55-58, 161, 188 and 217 (#1224)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-t1213a
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T03:47:40.253Z
updated_at: 2026-12-13T04:23:46.906Z
started_at: 2026-12-13T03:49:07.774Z
---
Issue 1224 (2026-12-12T15:53Z). attachments/eight-lower-bounds.zip. Strengthens the same author's #1219, #1220, #1221 and T-362. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

## 2026-12-13 (triage, lane t1213a)

- Entered pending in result-requests.yaml (#1224, eight keys, one per count), commit d2d172980f on branch worktree-agent-a9c77b7c5c6260a23. Nothing registered, executed or reviewed.
- Pin: JoostdeWinter/square-packing 97eaa74bf7f18730136682ca3f39b1ca7aecb27d; attachments/eight-lower-bounds.zip blob 2ca0c06985a2cb7c5bf2020e61050dd91c6bda40, 2,874,872 bytes, SHA-256 93120484bd110a91fc5e7d7829970f88caa0d0cac57e169b577da1730289cfdb (matches attachments/SHA256SUMS); added by 290d24c (2026-12-12T15:52:21Z), 1m18s before the issue. 53 files, 52/52 lines match.
- Fields (final densities, r1185 format; exact read: inside, positive, no points, n - total = 1e-10 at 53/55/56, 1e-7 at 57, 1e-8 at 58, 1e-9 at 161/188/217): 53 9e513c07 (648 rows), 55 0553d35a (433), 56 24024009 (597), 57 ae864667 (621), 58 f900b9a4 (1,006), 161 dc12a8fe (9,288), 188 84c8219a (11,060), 217 74664c46 (12,980).
- Checkers: r1185/{common,decide,cover}.py and r1185_bnb.c are this repo's packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs/ byte for byte (blobs fa47db8d, e898157b, 840438d2, 3fd4c080); source/lift-161/188.json.gz are that packet's K5 receipts (blobs 40b5cfd1, ddb5caec); integer/ is T-362's kernel byte for byte. source/217.json.gz = #1220's measure.json.gz; source/161/188 decompress to T-380's lifted fields.
- Claim map (exact): over T-362 at 53/55/56/57/58: +1727/500000, +17/100000, +9/200000, +1/2000, +1/25000; over T-380 at 161/188: +19/20000, +11/10000; over T-375 at 217: +257/100000. Over pending #1219/#1221/#1220: +1/500 (53), +41/50000 (161), +97/100000 (188), +109/100000 (217). results.csv's confirmed column matches main. Order: third report at 53/161/188/217 (register, then #1219-#1221 at 07:15Z, then this at 15:53:39Z), each stronger; at 55-58 after T-362 alone. No other open request at these counts. Derived consequences (117, 139, 164, 191, 220) are below #1222's pending rows: nothing to add.
- Deciders: 53, 55-58, 217: r1185 (V-de-winter-1185-review-slit-bnb), unchanged, whole board on fields/N.json.gz, --sigma none --levels 8; stated CPU 406.4, 260.2, 373.9, 329.7, 711.0, 4,712.6 s (6,793.8 s, ~1.9 CPU-h). 161, 188 default: T-380 review's K5 decision (lifted fields at 128641284261/10^10 and 346605057/25000000) + the author's integer kernel on the gap stages (1,012 and 1,128 intervals); cost unstated ("substantial CPU time"). 161, 188 --direct: r1185 whole board, no K5 premise; no source run or receipt; ~0.75 CPU-h estimated from the #1185 review's 1,128.5 and 1,477.4 CPU-s at 6 levels. Total independent decision of all eight ~2.6 CPU-h: validation bead, above the pass's minutes rule.
- Review points: (1) the source's whole-board route is this project's own checker, so a replay here repeats the source's implementation (owner's question for confirmation); (2) r1185_bnb.c's rounding argument is for coordinates <= 14, the 217 board is 14.86518 (PROOF.md argues to 15); (3) the source ran 8 levels, the #1185 review 6.
- Draft significance S3. AI named three ways: issue "done by GPT-6.3 Astra"; package ISSUE.md/SOURCES.md "OpenAI Codex (GPT-6)"; commit trailer Claude Opus 5.5. README says no external issue was filed. Supersession precedents as on think-4zxf.
