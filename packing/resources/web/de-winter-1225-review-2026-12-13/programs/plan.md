# Lane r1224 Plan for Issue #1225: $s(38) > 329/50$ and $s(38) > 131577/20000$

Written 2026-12-13 about 04:40 UTC, before any program of the package was opened.
Lane r1224 reviews issues #1224 and #1225 together, because both rest on the same
checker. The full plan, what was read before it, the questions and the controls are in
[`../../de-winter-1224-review-2026-12-13/programs/plan.md`](../../de-winter-1224-review-2026-12-13/programs/plan.md)
and `controls-plan.json` beside it. This lane's programs live in that packet.

## Subject

`attachments/SquareMath-s38-6.58.zip` of `JoostdeWinter/square-packing` at
`97eaa74bf7f18730136682ca3f39b1ca7aecb27d` (blob
`d0e86adaa960811856c742a02128b02d41aa44ad`, 1,259,238 bytes, SHA-256
`c29fa4b54c77ddd6ef582d5da0db40a2cba9858efceec24b1d2cddef5b604547`), added by commit
`f64ace07b675fbc87002afc855fa177bb4d727c4`. All 26 lines of `MANIFEST.sha256` match.

| Certificate | File | Rows | Side | Declared total | Source's r1185 run |
| --- | --- | ---: | --- | --- | --- |
| main | `field.json.gz` (SHA-256 `6ab4be37…ffd3`) | 664 | `329/50` | $38 - 10^{-9}$ | 144 cells, 125,102 leaves, 79,577,305 boxes, least accepted bound $1 + 2.4585 \times 10^{-12}$, 686.9 CPU-s, `--lowest 0` |
| baseline | `baseline/field.json.gz` (SHA-256 `8f4cecc0…a3b3`) | 701 | `131577/20000` | $38 - 10^{-9}$ | 144 cells, 112,105 leaves, 59,562,151 boxes, least accepted bound $1 + 2.619 \times 10^{-11}$, 1,311.1 CPU-s, `--lowest 0` |

## What Is Specific to This Issue

- **R1.** Both fields replayed with this repository's r1185, `--sigma none --levels 8
  --lowest 40 --workers 2`, about 33 CPU-minutes by the source's figures.
- **The thin margin.** The least accepted box bound of the main run is
  $1 + 2.46 \times 10^{-12}$. Before the replay, the plan's reading is that this is the
  stopping rule of the branch and bound (a box is accepted as soon as its bound reaches
  1) and not the margin of the field, which S1 measures as the least exact unit-square
  capture found. A1 compares the bound's rounding allowances with the margin: the
  deflation of sums, about $(N + 64) \cdot 2^{-52}$ relative for $N$ rectangles, is
  itself of order $10^{-12}$ here, and the inward allowance $10^{-14}$ on offsets.
- **The predecessor at 6.5780777**, which the issue's gain is measured from, is in
  `predecessor.json.gz` and in no record here; the review states the gains over T-375
  (`65779/10000`) exactly.
- **METHOD.md** is reviewed with PROOF.md of #1224; `fast/` is outside the claim and is
  read only.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
