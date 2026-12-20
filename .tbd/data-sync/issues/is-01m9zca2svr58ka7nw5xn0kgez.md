---
type: is
id: is-01m9zca2svr58ka7nw5xn0kgez
title: "Import Viktor Bystrov: Lean formalization of s(18) = (7 + sqrt 7)/2 for arbitrary rotations, ViktorBystrov72/math b8287ded with release asset packing18-lean.tar.xz; credit against T-383, evidence class, case-page effect, licence and retention for the owner (#1293)"
kind: task
status: closed
priority: 2
version: 3
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T12:12:52.411Z
updated_at: 2026-12-20T21:18:14.835Z
closed_at: 2026-12-20T21:18:14.835Z
close_reason: "Imported and registered as T-451 (V0/C1, S5) in Wave 2C (PR #1346) + S5 News in PR #1347; deferred Lean replay (~14-31 CPU-h) tracked in think-x6d4."
resolution: null
duplicate_of: null
---
Import bead for jlevy/squares issue 1293 (ViktorBystrov72, opened 2026-12-16T11:50:35Z), entered in packing/campaign/result-requests.yaml with triage pending by lane-t1293 (think-4wm2). Stage 4 blind review: think-hema (lane-r1293, branch claude/intake-2026-12-16-review-1293).

Claim as the issue states it: for every real L, 18 closed unit squares with pairwise disjoint interiors fit in [0, L]^2 iff L >= (7 + sqrt 7)/2 (Lean theorem ConjectureLab.Pack18.exact_side), presented as a formalization of the argument tracked under issue 1050 / T-383 (Mira Cult).

Source as named: ViktorBystrov72/math at b8287deda6c948f3b35261734ecb865404a672c3 (MIT), tag pack18-lean-v1.0.0, release asset packing18-lean.tar.xz (stated 313,511,944 bytes, stated SHA-256 75d8c52a9f6608ab5080ed9b66fa84eef82dde27687dcec7ac9acd1ab76db045, neither measured; not downloaded); paper aiXiv:2612.04117v1 (CC BY 4.0, not read).

Nothing retained, checked, built or run. Open for the owner, not decided:
1. Credit between the formalizer (Bystrov) and the authors of the informal argument (Mira Cult, T-383), with Hämäläinen (1980 construction) and Evan Daniel (earlier Lean check of the upper bound) as the issue names them.
2. Evidence class of a Lean proof whose build uses 276 prepared certificates shipped only in a 313 MB release asset, proposed by C++ floating-point search and Python rational calculation; and whether "replay it for the verified bound" (stated 13.6 CPU-hours of leanchecker replay excluding compilation, "many hours" first build) fits the 40 CPU-hour item cap.
3. What it does to T-383's status and to the n = 18 case page (the issue says the page lists verified lower bound 4 + sqrt 2/2, T-396); whether it is a new entry or evidence on T-383.
4. Relation to issue 1287 (Gold14526's weaker bound at 18 by the same 21-mark method family; review docs/project/reviews/review-2026-12-16-gold14526-1287-n18-n19-lower.md, finding F5: Bystrov's paper named in no file on main) and to think-x05n (Mira-Cult's seven-tilt layout).
5. Licence and retention: MIT repository, CC BY 4.0 paper, a 313 MB asset that the automatic source archives omit.

## Notes

2026-12-16 (lane-t1302, think-k6tb): the sweep read this bead's description as a wait on think-4wm2, the triage lane that entered issue 1293, which has closed. The bead waits on no bead: its open items are the owner questions listed in the description. The stage 4 review (think-hema) is on main as docs/project/reviews/review-2026-12-16-bystrov-1293-s18-lean.md. The bead had no notes before this line.

blocked_on: none
