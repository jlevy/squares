---
type: is
id: is-01mazsa78gqatre2y7c34qxfz1
title: "Validate #1489 (de Winter, s(41) = L* = 6.92669309446880...): producer's-code replay of s41_proof at 8acb498 (about 1 CPU-hour) and independent cover, class and algebraic checks"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-an-1229
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:15:50.288Z
updated_at: 2026-12-29T17:54:12.936Z
started_at: 2026-12-29T02:16:11.279Z
---
Replay and independent checks of jlevy/squares#1489, Joost de Winter's candidate computer-assisted proof that s(41) = L* = 6.92669309446880223158..., the known packing optimal (import bead think-pwx9, review bead named below).

## Validation
- Claim: s(41) = L*, 7 - L* the root in (0.073306, 0.073307) of the degree-42 polynomial gpt/S41-Exact-Hard/coefficients.txt; certificate JoostdeWinter/square-packing at 8acb498597456e5b0737f10d877e762ef8a56e73, folder s41_proof/ (Git tree c25d5ac80eeb1d3b1ff52aabe2ecdfc587d3837e, 882 files, 52,518,753 bytes, MIT); checkers: cover.py, cases.py, packing.py, checker/check.cpp with engine.h and simd.h (160 and 320 angle bins), the GPT archive's exceptional programs (joint.cc, replay/check.cpp, diamond/hull.cpp, united/sweep.cc, nine/two/check.cpp, nine/seven/check.cpp and its Python scripts, sympy), gpt/algebra/check.py and rigidity.py.
- Run: preparation first: (i) a hosted data release of the folder (OR-18; 26.9 MB even without the eight large files), its manifest in packing/hosted/; (ii) every program read before it runs (stage 4), by the review bead. Then run.py's three parts as this repository's own sequence from the retained copy (compile checker/check.cpp twice, -DKBINS=320 the second time; cover.py, cases.py, packing.py; exceptional.py's tasks; the 37,489 ordinary trees), never the windows/ binaries, and the --tests suite. Independent parts: (a) the 45-mark cover at radius 0.494301 on side 6.9267 exactly, by adapting programs/rlb_cover.py of packing/resources/web/lower-bounds-1363-1373-review-2026-12-23/ (it decides radius < 1/2 today); (b) an independent count of the classes the 14,177 trees treat; (c) the exact algebraic packing over Q(z). Already done at triage: the record's minimal polynomial under s = 7 - z equals coefficients.txt, one root in the interval, degree 42 (irreducible mod 7), and 37,526 classes by enumeration and Burnside (the import packet's checks/).
- Cost: about 1 CPU-hour for the producer's-code replay by the source's README (16-process laptop 273 s wall, at most 73 CPU-minutes; 2-process cloud Xeon 1,610 s ordinary + 110 s exceptional, about 57 CPU-minutes), plus compilation and about 5 minutes for --tests; (a) to (c) about an hour of work each and minutes of CPU. An independent re-implementation of the ordinary exclusions at side 6.9267 (6.9e-6 above L*) and any second program for the exceptional part are not priced.
- Budget status: runnable against the owner's 40 CPU-hour item cap; held in the pass of 29 December 2026, which has no cap set and runs no source program as delivered.
- Possible subset under the cap: (a) to (c) and the exceptional part alone (about 4 to 15 CPU-minutes by the source's figures).
- Depends on: the review bead's reading of the programs; the hosted data release; an owner's cap for a replay measured in CPU-hours.
- Done when: the receipts are committed in the import packet, an evidence entry records the replay with its verifiers registered in packing/frontier/verifiers.yaml and their relationship_to_generator, and the register entry's unfinished_confirmations lose this item.
- Machine note: x86-64 Linux, g++, AVX2 and FMA (the exceptional programs); CPU-bound and parallel, so not beside a gate.

## Notes

2026-12-29 (coord-1225, from lane AX, lane-ax-1229): The replay can include second_check/check.py on the 21 trees, with second_check/trees.txt as retained (hosted data still needed for the rest). By the README it is a separate program run from the ordinary checker's sources.
