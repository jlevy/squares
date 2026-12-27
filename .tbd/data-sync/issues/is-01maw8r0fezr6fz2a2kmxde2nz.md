---
type: is
id: is-01maw8r0fezr6fz2a2kmxde2nz
title: contraction_margin prints gain_over_margin with false precision
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T17:28:33.005Z
updated_at: 2026-12-27T17:28:33.005Z
---
Pre-existing, found as note B8 by the correctness review of jlevy/squares#1475 (27 December 2026): devtools.contraction_margin prints gain_over_margin to more digits than its inputs support (for T-533 at 72 the ratio is about 5.86e25). Round the printed ratio to the precision its inputs carry, or print it in scientific form with a stated number of significant figures; the receipts' exact rationals are unaffected.
