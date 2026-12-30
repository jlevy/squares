# Hakan Karakuş’s Orientations, Explicit Q-005 Bounds, and Grid Threshold (#1492 and #1493), Blind Stage 4 Verification of 30 December 2026

Clean-room verification programs and receipts for the blind Stage 4 review
[`docs/project/reviews/review-2026-12-30-karakus-1492-1493-orientations-and-grid.md`](../../../../docs/project/reviews/review-2026-12-30-karakus-1492-1493-orientations-and-grid.md)
(lane `lane-r1492-1493-1230`, beads `think-9mpy` and `think-hd1g`).

Subjects: issues [#1492](https://github.com/jlevy/squares/issues/1492) (`A-048`,
subsuming `A-045`, bearing on `Q-005` and `Q-021`) and
[#1493](https://github.com/jlevy/squares/issues/1493) (`A-032`, bearing on `Q-015`),
pinned to
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8)
at commit `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (partially retained in
[`karakus-1491-1494-2026-12-28/`](../karakus-1491-1494-2026-12-28/README.md)). This
packet keeps none of the upstream source files (`OR-18`) and ran no upstream code.

## Programs

- `programs/r1492_1493_static_audit.py`: runs `devtools.lean_closure` on 11 target
  module groups covering `#1492` and `#1493` (up to the 1,411-module union), audits all
  2,420 `#print axioms` guard blocks in `verification/Axioms.lean` and all 48 `#1492` +
  17 `#1493` public declarations in both `Axioms.lean` and `Signatures.lean`, performs a
  comment-stripped directive scan (`set_option`, macros/notations/elaborators,
  `instance`, nonstandard axiom tokens) across all 1,411 modules, verifies independence
  of `1492_q005_explicit`, `1492_core_no_sharp`, and `1493_order_and_gap`, and checks
  byte-for-byte SHA-256 custody of all 136 retained files in
  `karakus-1491-1494-2026-12-28/square-packing/` (with a 1-byte mutation negative
  control).
- `programs/r1492_orientations_checks.py`: clean-room exact `Fraction` and 50-digit
  `mpmath` verification of `#1492` constants and geometry: the Q-005 all-$L$ splice
  ($50^3 \cdot 2 = 250{,}000 < 250{,}047 = 63^3$, negative control $62^3$),
  `Goebel.side_three` ($2000^5 < 13^{15}$), `TwoOrientations.two_orientation_all_sides`
  exact polynomials, `Staircase/Height.lean` IVT sign changes, `quintic_frame` cost
  ($1736 \le 1800$), a 104-tile / 5,356-pair 2D SAT geometry verification of an explicit
  3-orientation `Staircase.Block` upper layer (with nudged-tile overlap negative
  control), `NonintegerOptima` exponents ($10/7 < 3/2$, $1/33$, $422 \times 16 = 6752$),
  `CompressionAngles.three_explicit` and witness margins, and $(32/27)^{1/5} < 1.0346$
  (negative control $1.0345$).
- `programs/r1493_grid_checks.py`: clean-room exact `Fraction`, 50-digit `mpmath`, and
  breakpoint-split 2D Gauss–Legendre quadrature verification of `#1493`: `gridTest ε p`
  exact normalization and four-regime quadrature (upright error $6.66 \times 10^{-16}$,
  near-grid-line off-center gain
  $\ge 12.69\,\varepsilon\theta^2 \ge 4\varepsilon\theta^2$, near-origin mass $> 1$, and
  an exceptional-tile negative control with mass $0.9999968 < 1$), exact four-corner
  Jacobian-1 area matching, `StrictSign` constants ($17/4 > 4$; $808$, $812$, $809$),
  `UniformGap` tangent remainder (with $m = 0$ negative control), the variational
  minimum $\min_{z > 0}(2z + 16\sqrt{2}\,z^{-3/2}) = 2A$ at $z^* = 2 \cdot 3^{2/5}$ with
  $A = 10/3^{3/5}$ to 50 digits, and Gerko’s Remark 29 identity
  $W(x)/(x\varepsilon) = 2 - \varepsilon/x \to 2$.

## Receipts

| File in `receipts/` | Result |
| --- | --- |
| `static-audit-summary.json` | All 11 closure groups (0 escapes, 0 missing), 2,420/2,420 `Axioms.lean` blocks, 48/48 `#1492` and 16/17 `#1493` axiom coverage, 48/48 `#1492` and 15/17 `#1493` signature coverage, 14 `maxHeartbeats` directives (all in `SharpWaste`), 0 macros/notations, 136/136 retained files SHA-256 verified |
| `r1492-math-checks.json` | All `#1492` exact rational, 50-digit `mpmath`, and 5,356-pair SAT geometry checks and negative controls pass |
| `r1493-math-checks.json` | All `#1493` exact rational, 50-digit `mpmath`, and 2D quadrature checks and negative controls pass |
| `closure-*.json.gz` | Full `devtools.lean_closure` receipts for five representative groups, stored as deterministic gzip below |

## Compressed Files

| Path | Origin | Git blob (decompressed) | SHA-256 (decompressed) |
| --- | --- | --- | --- |
| `receipts/closure-1492_q005_explicit.json.gz` | receipt | `e800dc718415f87354e26314afb34ea8e15d8b5c` | `34d243e73888607a2e6b278881ef39583400f347bcccad36c6f6bc55850ed8c9` |
| `receipts/closure-1492_core_no_sharp.json.gz` | receipt | `d11efbbfa9fd901cdef9012922c6509b5aba8290` | `224df1f552bf518773e34bd334bb4ebf467b8d39849b1b943b28a2c5bec77da9` |
| `receipts/closure-1493_order_and_gap.json.gz` | receipt | `731b62596d01517d0be81535d984a1ef859467fc` | `e24ad974217a0ca87fddbf36c3034e401f1e948f7f9286c26a8c67aa9c917567` |
| `receipts/closure-1493_transition_sharp.json.gz` | receipt | `9f00059b5c3325b46f4c39177cf1e3bcbed2e3b4` | `e1bfdbafc18e0853f5a67704858bb412847d1d0c327041da35b4420432384685` |
| `receipts/closure-1492_1493_union_with_gap.json.gz` | receipt | `f53a0efdf54882365cb8c46bd6bee8c1f115771c` | `8ad7ad2ce57e98557c1291016a953f6e7d62e8e5dff0840ac221c2e6b6057dc1` |

## How to Run

From `packing/`, with `$SRC` pointing to a clone of `Hakkush-07/square-packing` checked
out at `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` and
`P=resources/web/karakus-1492-1493-review-2026-12-30`:

```bash
uv run --frozen --all-extras --group dev python $P/programs/r1492_1493_static_audit.py \
  --checkout "$SRC" \
  --retained resources/web/karakus-1491-1494-2026-12-28/square-packing \
  --out-summary $P/receipts/static-audit-summary.json \
  --raw-closures-dir /tmp/r1492-1493-raw-closures
uv run --frozen --all-extras --group dev python $P/programs/r1492_orientations_checks.py \
  --out $P/receipts/r1492-math-checks.json
uv run --frozen --all-extras --group dev python $P/programs/r1493_grid_checks.py \
  --out $P/receipts/r1493-math-checks.json
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
