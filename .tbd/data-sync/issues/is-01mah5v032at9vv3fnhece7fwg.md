---
type: is
id: is-01mah5v032at9vv3fnhece7fwg
title: assemble_n1024_lower_bounds labels T-180 reported V0/C1 while results.yaml holds it at V3/C3
kind: bug
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-23T10:06:06.433Z
updated_at: 2026-12-23T10:06:06.433Z
---
`packing/devtools/assemble_n1024_lower_bounds.py` puts Hosono's closed form (T-180) in the reported lane of the n = 325 to 1024 assembly with `"rungs": "V0/C1"` (the `reported_source` block, about line 480), a note that ends "The source replayed its certificate with its own checker; no replay has run here", and a module docstring that says `T-180`, `V0/C1` (line 21). `packing/frontier/results.yaml` has held T-180 at V3/C3 since 20 December 2026 (Wave 3, PR 1353, de Winter's verification under issue 1350 with companion audit T-456), as "the verified general closed-form lower bound for every non-square N >= 49".

So beyond the corpus the assembler still labels T-180 reported at V0/C1 and takes the verified floor from Karakuş's T-083, which is smaller wherever T-180 applies.

Noted by two lanes on 23 December 2026 and left unchanged by both: the triage of issue 1379 (think-pw1d, the entry's notes in packing/campaign/result-requests.yaml) and its stage 4 review (think-82os, finding F5 of docs/project/reviews/review-2026-12-23-cyanseek-1379-contraction-bounds.md, "minor, outside this issue"). Recorded by lane-rec1223b (think-imeh), which changed no code.

To decide and do: whether T-180 moves to the verified lane of the assembly (label, note, docstring, and the verified floor at every non-square count beyond 324 where a(N) exceeds T-083), what that changes in the published n = 325 to 1024 lower-bound rows and their tests, and whether a release record is owed. Not started.
