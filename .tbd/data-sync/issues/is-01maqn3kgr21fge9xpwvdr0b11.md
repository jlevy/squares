---
type: is
id: is-01maqn3kgr21fge9xpwvdr0b11
title: "Validation: replay de Winter's eight line-weight lower bounds at 52, 53, 54, 56, 73, 88, 89 and 90 (#1454, lower_bounds_dec22_lines at 5ccd72b), verify.py with --cross and the damage tests, about 0.36 CPU-hours by the source; runnable, not run"
kind: task
status: closed
priority: 2
version: 2
labels:
  - validation
  - intake
dependencies: []
parent_id: is-01maqmnp8harpsedfzxdftdkv1
review: null
created_at: 2026-12-25T22:28:23.704Z
updated_at: 2026-12-28T04:22:56.475Z
closed_at: 2026-12-28T04:22:56.475Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Stage 4 replay of Joost de Winter's eight lower bounds by weights on line segments, lower_bounds_dec22_lines/ of JoostdeWinter/square-packing (jlevy/squares#1454), for the import bead think-md5c under the epic think-sy2r (coord-1225). Priced at triage by lane-o-1225b on 25 December 2026 from the source's own figures; not run.

## Validation
- Claim: s(n) >= L at n = 52, 53, 54, 56, 73, 88, 89 and 90, with L = 7.59788518, 7.67599426, 7.73856132, 7.8612148, 8.89284678, 9.72604364, 9.7775365 and 9.82545282 (each exactly the side N/G of its witness, G = 10^9), by the eight witnesses witnesses/<n>.txt: a symmetric weight on horizontal and vertical segments at listed heights and knots, under which every closed unit square in the board at any position and angle is claimed to contain weight at least T, with total weight C < nT (PROOF.md, Sections 1 to 3). Source pin JoostdeWinter/square-packing@5ccd72bb7602c8c6f165a20cb2f28867c75a58fb (the head when read at 22:22:22Z; the folder's Git tree a2c9f357ae2827a4e5b22d8aa26a9353321e3732, unchanged since its only commit 7eb5478c23d8986731f4c5a09404d7e188d54be3). Checkers: verify.py (a Python driver: file digests, exact integer recomputation of C < nT, then compiles and runs the C++17 programs) with src/check.cpp, the main program, written for this package; and with --cross also src/cross.cpp, a second program whose header says its interpolation lemma, box recursion and rounding follow charges.cpp of the 18 December package (#1325) with free heights and knots in place of a regular grid. Neither program is byte- or line-identical to any program the record has replayed: #1325's charges.cpp and replay.cpp were audited and replayed by its Stage 4 review (T-439), and T-440's bounds at these eight counts rest on its area-density checker cover.cpp, not on those.
- Run: read the retained programs first (runbook stage 4: a source's checker runs from its retained copy, read before it is run). Copy source/lower_bounds_dec22_lines/ of the packet out of the repository, then in that folder `python3 -B verify.py --cross` (Python 3.10 or later, g++ with C++17 and 128-bit integers), which must end with COMPLETE, and `python3 -B tests/damage.py` (four damaged certificates refused). A clean-room exact recomputation of each witness's C < nT from PROOF.md Section 2's formula is a W7 slice with no tool yet; the coverage of every position and angle has no first-party checker here.
- Cost: about 0.36 CPU-hours. Basis: the source's README and the issue: verify.py for all eight counts took 47 s of wall on two cores and 83 s of processor time; --cross takes about 10 minutes more on two cores (about 0.33 CPU-hours if both are busy); tests/damage.py is not priced and is taken as seconds.
- Budget status: runnable. The source prices the replay at minutes (runbook, The Compute Cap and the Validation Backlog); not run at triage, by lane O's brief.
- Possible subset under the cap: not needed.
- Depends on: the packet on main (stage 2 of think-md5c). Not on the owner's question of think-6vw5 for the replay itself: whether a result resting on a coverage checker outside Lean is registered before that checker is audited is that question, and a replay with a Stage 4 audit of check.cpp and cross.cpp, read against #1325's audited charges.cpp, would answer the audit half for this source.
- Done when: a replay evidence entry for the eight counts (verifiers registered in packing/frontier/verifiers.yaml with the digests that ran), receipts committed under a review packet, two mutated witnesses refused by both programs, and with the Stage 4 mathematical review recorded on the register entry, devtools.check_results re-derives V and C and any unfinished_confirmations item naming this bead is removed.
- Machine note: about 11 minutes of wall on two cores and no network; it can share the machine with a gate.
