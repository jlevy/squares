---
type: is
id: is-01m9hktqdz8j6z7kc8ntx8yfe7
title: "Intake triage 2026-12-11: enter #1194 (exact degree-8 side of T-347 at n = 209) pending, watch reads"
kind: task
status: in_progress
priority: 2
version: 3
delegate: t1211b
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-11T03:54:55.807Z
updated_at: 2026-12-11T04:02:31.623Z
started_at: 2026-12-11T03:54:59.295Z
---

## Notes

2026-12-11 lane t1211b: draft PR 1195 (claude/intake-2026-12-11-triage-1194), head 12646c8ac6. Issue 1194 entered triage pending under think-9u52, one result key n209-t347-degree-8-exact-side holding the exact side and the symmetric configuration (as #1163's keys do); label intake added to the issue and the PR (no n-209 label exists). Pin: evand/square-packing 412e53061de276471314532b26aeb777939f2f20 (head of main, MIT): s209_1204_sym.minpoly.json blob 6dcb5333, 100,544 bytes, SHA-256 18c86ffe...279c; verify_exact.py blob 28bf5471, 10,735 bytes, a0f38ca8...bab4; verify_sym.py blob d73b41ba, 4,406 bytes, c4869f52...7779; all match the issue. Register: 209 holds T-347's rational side, algebraic_degree 1, no minimal polynomial; that side is 1.49413124e-19 to 1.49413324e-19 above the issue's interval (1.0000007e-20 relative). Watch reads: evand/square-packing 412e5306 (bead think-9u52; three commits past 06d9a45, two packer tooling), jlevy/squares 0f10fd8e. No-public-change record 2026-12-11-triage-1194.yaml. Nothing executed or reviewed. Owner questions, undecided: whether the 1.5e-19 smaller side of the same arrangement changes the bound at 209 or enters as an exact-side entry beside T-347; whether the symmetry is recorded apart. Acknowledgement draft: scratchpad ack1211/1194.md, not posted.
