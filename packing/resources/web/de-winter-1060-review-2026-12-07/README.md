# Stage 4 Review Packet: De Winter’s 95 Active Non-`T-180` Lower Bounds (#1060)

This packet retains the frozen clean-room premise verifier, execution receipt, and digest
manifest supporting
[review-2026-12-07-de-winter-1060-lower.md](../../../../docs/project/reviews/review-2026-12-07-de-winter-1060-lower.md)
(bead `think-uz7g`, registered as `T-375`, `V3/C3`, `S4`).

## Retained Files

| File | Role | SHA-256 |
| --- | --- | --- |
| [`frozen/verify_b2_premises.py.txt`](frozen/verify_b2_premises.py.txt) | Frozen stdlib-only Python 3.14 clean-room verifier covering all 95 active counts, 86,256 parallel-chord boxes, `n = 279` Abel summation, `T-266` binding at `n = 94`, dependency contamination guards, and 12 mutated negative controls | `729851233b8a363b89e2a10daeab17714abc3935baf9b43f896bd647163f0451` |
| [`out/b2-clean-room-receipt.json`](out/b2-clean-room-receipt.json) | Complete machine receipt (`95/95` PASS, `12/12` clean-room controls refused in `12.75 s`) | `f70267bd23bd310cfdb839bedb3c48c2561f000cb9096597cd38a686d0b28ab2` |
| [`SHA256SUMS`](SHA256SUMS) | SHA-256 digest list for the retained frozen program and receipt | — |

## External Inputs (`OR-18`)

The four upstream ZIP archives of
[issue #1060](https://github.com/jlevy/squares/issues/1060) (`lower-bounds-{A,B,C,D}.zip`,
57,826,763 bytes total, MIT licence) remain external and digest-pinned in
[`../de-winter-1060-1063-2026-11-21/acquisition.json`](../de-winter-1060-1063-2026-11-21/acquisition.json).
Complete producer-code replay and replay negative-control receipts (`97/97` counts PASS,
`34/34` controls refused) live in
[`../de-winter-1060-1063-2026-11-21/receipts/`](../de-winter-1060-1063-2026-11-21/receipts/b2-all-summary.json).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
