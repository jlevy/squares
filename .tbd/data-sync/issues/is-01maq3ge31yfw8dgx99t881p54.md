---
type: is
id: is-01maq3ge31yfw8dgx99t881p54
title: "Validation: replay de Winter's three lower bounds at 281, 315 and 316 (three_lower_bounds_dec25 at 4d6eee8; #1453 at 315, no issue for 281 and 316), guided mode, about 0.32 CPU-hours by the source; runnable, not run"
kind: task
status: closed
priority: 2
version: 6
delegate: null
labels:
  - validation
  - intake
dependencies: []
parent_id: is-01maq19seaypke07nhwdgj7gy3
review: null
created_at: 2026-12-25T17:20:49.761Z
updated_at: 2026-12-28T04:22:56.126Z
closed_at: 2026-12-28T04:22:56.126Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Stage 4 replay of Joost de Winter's three lower bounds, three_lower_bounds_dec25/ of JoostdeWinter/square-packing at 4d6eee8452be (no issue), retained in packing/resources/web/de-winter-three-lower-bounds-2026-12-25/ and registered as reported under the import bead think-jpdt (epic think-sy2r). The entry's unfinished_confirmations name this bead.

## Validation
- Claim: s(281) > 278171/16384, s(315) > 73467/4096 and s(316) > 147411/8192, by the tables proofs/s281/cover_281.txt, proofs/s315/cover_315.txt and n316/cover_316.txt; source pin JoostdeWinter/square-packing@4d6eee8452be668e85e58aa1da9be3ebe4be094e (folder tree 8cbc77f1, unchanged since 4a6ea01); checkers verify_all.py with verifier/ (281, 315) and n316/verify.py with n316/src/ (316), Python driver plus C branch-and-bound in integer arithmetic, changed copies of Hakan Karakus's eight-deletions verifier at 182e923.
- Run: read the retained programs first (runbook stage 4: a source's checker runs from its retained copy, read before it is run). Copy source/three_lower_bounds_dec25/ out of the repository, fetch the three guide.xz files from the pin and check them against acquisition/upstream-subtree.sha256, then `python3 -B verify_all.py guided --threads 2`, `python3 -B n316/verify.py guided --threads 2`, `python3 -B verifier/run_tests.py` and `python3 -B n316/run_tests.py`, with Python 3.10 or later and gcc with OpenMP and signed 128-bit integers. Optionally `full` in place of `guided`, which reads no guide and builds its own subdivision. Two mutated tables refused by every checker that accepted the original, held by a test.
- Cost: about 0.32 CPU-hours for the guided runs (572.8 s of wall on two threads: 170.1 s, 93.4 s and 309.3 s by evidence/guided_281_315.txt and guided_316.txt; n316/README.md gives 256.0 s on five threads, about 0.326 CPU-hours, for 316), plus seconds for the rejection tests. Basis: the source's logs. A full-mode replay is not priced by the source.
- Budget status: runnable. The pass has no compute cap and the source prices the replay at minutes (runbook, The Compute Cap and the Validation Backlog), but it was not run in stages 2 and 3 by the brief of lane N.
- Possible subset under the cap: not needed.
- Depends on: think-jpdt's registration on main. Not on owner decision 20 for the replay itself; whether a result resting on this changed copy of #1424's unaudited checker stands before an audit is that decision's question (think-6vw5).
- Done when: a replay evidence entry for 281, 315 and 316 (verifiers registered in packing/frontier/verifiers.yaml with the digests that ran), receipts committed under a review packet, and with the stage 4 mathematical review (owed, not started) recorded on the register entry, devtools.check_results re-derives V and C and the unfinished_confirmations item is removed.
- Machine note: about ten minutes on two threads; it can share the machine with a gate. Needs 48 MB of guides fetched over the network from github.com, or none in full mode.

## Notes

2026-12-25 18:50Z (coord-1225, after review B1 of PR 1451): correction to the replay route. verify_all.py checks all 39 SHA256SUMS lines, the three guides among them, before it reads the mode, so on the retained copy `verify_all.py full` stops for want of the guides at 281 and 315. A guide-free replay there runs `python3 -B verifier/verify.py proofs/sN/cover_N.txt --target N full` per count and compares the printed SHA256 with SHA256SUMS by hand; n316/verify.py falls back to full and reads no manifest. A guided replay fetches the guides from the pin first. The packet README says so since b466952a4d.

2026-12-25 19:10Z (coord-1225, after review C1 and C5 of PR 1451): the 18:50Z note is inexact, and this replaces it. verify_all.py parses its mode, then in every mode hashes every file SHA256SUMS lists, so without the guides it stops at the first guide line (n316/guide.xz) before either proof starts. A guide-free replay from the retained copy runs, in the folder: `grep -v 'guide\.xz$' SHA256SUMS | sha256sum -c` (36 lines, the programs among them); then `python3 -B verifier/verify.py proofs/sN/cover_N.txt --target N full` for N = 281 and 315, comparing the printed SHA256 with SHA256SUMS; and `python3 -B n316/verify.py` (full by default when no guide is present; it checks its own table digest and reads no manifest). The packet README says so since the commit after b466952a4d.

2026-12-25 21:21Z (coord-1225), after review C5 of PR 1452: two statements of the description above are not true on main. The bounds are not registered: the stage 3 registration (T-532) was prepared and held at PR 1451 on the owner's question of think-6vw5, so no entry's unfinished_confirmations names this bead yet. And #1453 (JoostdeWinter, 20:35:24Z) now asks for 315. The replay is still runnable and not run; #1453's acknowledgement names it as what will be checked.
