---
type: is
id: is-01mawfpebh78afv17zs1qveax4
title: "Owner question: may a feasibility evidence entry list a verifier that the generator ran and the replay did not (T-533, T-341)"
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T19:30:01.713Z
updated_at: 2026-12-27T19:30:01.713Z
---
Question 4 of the stage 4 review of T-533 (finding F7), on jlevy/squares#1475. V-check-half-angle-area was listed on T-533's exact-feasibility entry, though the replay did not run it; only the producing run's report records it. Lane AH dropped it from T-533's entry, which leaves T-341's entry, which still lists it, unlike T-533's. Should a feasibility entry list a decision the generator made and the replay did not, and should T-341's entry be brought in line either way? Nothing is decided here.
