---
type: is
id: is-01map3621hj3k0q9mbh5x0ry07
title: "Validation: replay T-531, s(248) = 16 in Lean 4 (#1444), 6,145 native_decide evaluations, 39 CPU-hours recorded; held, no cap"
kind: task
status: open
priority: 2
version: 1
labels:
  - validation
  - intake
dependencies: []
parent_id: is-01manyjzb2wk1pme0933x7xyf0
created_at: 2026-12-25T07:55:55.313Z
updated_at: 2026-12-25T07:55:55.313Z
---
Replay of T-531, Poojan Vachharajani's s(248) = 16 in Lean 4 (jlevy/squares#1444), held: this pass has no compute cap, and the source prices its build at 39 CPU-hours, within the owner's standing 40 CPU-hour item cap but measured in CPU-hours.

## Validation
- Claim: s(248) = 16, H248c0.isOptimal_248 : SqPack.IsOptimal 248 16, the case k = 16 of s(k^2 - 8) = k, at pj-mathematician/square-packing-proofs f086496c8a744ba3d31d08ccfaab34cf351f7640 (tag v1.5.1), s248/; retained in packing/resources/web/vachharajani-s43-s248-s521-lean-2026-12-24/ (the table Table.dat, the checker and soundness modules, the lists, receipts and rebuild script; the 6,144 leaf and 96 join modules pinned by the commit and s248/MANIFEST.sha256). Checker: Lean v4.36.0 kernel with Mathlib fc4f59e5, and Lean's compiler for the 6,145 decide +native evaluations through the shared library built from the eight C files of CFILES.sha256.
- Run: a statement audit of H248c0/Head.lean and SqPack/Basic.lean (blob 07c24328); `sha256sum -c MANIFEST.sha256` and `bash tools/rebuild.sh` in s248/ at the pin (last line `VERDICT H248c0.isOptimal_248: PROVED`, axioms compared with EXPECTED.txt). Independent route without Lean's compiler: a clean-room exact checker of Table.dat's weights (mass 247484159600/997920000 < 248, every unit square inside the open square of side 16 weighted at least 1), as the review of #1261 did for s(190).
- Cost: 39 CPU-hours by the source's receipts/times_*.txt (24 minutes on 192 virtual processors; 37.6 for the leaves, 8 to 99 seconds each; largest native run 257 MB), plus fetching Lean v4.36.0 and the compiled Mathlib (about 7.3 GB).
- Budget status: held (no compute cap set for the 2026-12-25 pass); runnable once the owner sets a cap of at least 40 CPU-hours or approves it.
- Possible subset under the cap: the whole build is 39 CPU-hours; a statement audit and a clean-room table checker first, both expected in minutes to hours.
- Depends on: the owner's cap or approval; a distinct-family reviewer if F9 of the #1375 review applies again.
- Done when: a replay receipt with the axiom report of isOptimal_248 equal to EXPECTED.txt is retained, cited by a replayed-here evidence entry on T-531, and the entry's unfinished_confirmations item is removed.
- Machine note: 64-bit Linux, a writable /tmp for /tmp/t1o_nat/libTan.so, network for the first stage; parallel over leaves; not to share a machine with a gate.
