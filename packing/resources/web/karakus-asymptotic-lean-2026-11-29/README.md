# Karakuş’s Asymptotic Lower Bounds in Lean, Pinned 2026-11-29

This packet retains Hakan Karakuş’s (Hakkush-07) Lean 4 formalizations and manuscripts for
two asymptotic lower bounds reported in
[jlevy/squares#1117](https://github.com/jlevy/squares/issues/1117) (bead `think-rdf4`):

- $W(k + \tfrac{1}{2}) = \Omega(k^{3/5})$ (`SquarePacking.WastedSpace.halfInteger_three_fifths`,
  for every $k \in \mathbb{N}$), raising Roth and Vaughan’s half-integer lower exponent from
  $1/2$ to $3/5$, matching the unformalized upper bounds $W(x) = O(x^{3/5})$ of Bui (2025)
  and McClenagan (2026) and settling all three of Chung and Graham’s challenges; and
- $c^*(k) = \Omega(k^{3/8})$ (`SquarePacking.Deficiency.cStar_three_eighths`, for all
  sufficiently large $k$), where $c^*(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$, matching
  Sungjoon Ryu’s reported unrefereed upper bound $c^*(k) = O(k^{3/8})$.

Its bibliography key is **[Karakuş half-integer and deficiency 2026]**, and both theorems are
recorded in `packing/frontier/asymptotic-waste-bounds.yaml` (`lower_bounds`). Neither settles
any finite count $n \le 324$, so neither enters `packing/frontier/results.yaml` (`think-kqi1`).
The blind stage 4 review
([`docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md`](../../../../docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md),
programs and receipts in [`../karakus-1117-review-2026-12-02/`](../karakus-1117-review-2026-12-02/README.md))
built all 94 modules from this pin under Lean 4.36.0 + Mathlib `fc4f59e5`, confirmed the three
standard axioms (`propext`, `Classical.choice`, `Quot.sound`), ran `verification/Axioms.lean`
and `verification/replay.sh`, verified independent bridge theorems (`Bridge.lean` and
`BridgeConverse.lean`), and refused four mutated controls.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/Hakkush-07/square-packing> |
| Revision | `258736fca644fadeb8b562fccb0b3fea76d844e6`, tree `726919feacba1330207df3def236c3431ae70bf9`: “add c*(k) result” |
| Committed | 2026-11-29T14:51:15Z (17:51:15 `+03:00`), by Hakan Karakuş (`Hakkush-07`) |
| Licence | Apache-2.0 for Lean source, scripts and build configuration (`LICENSE`); CC BY 4.0 for manuscripts, README, proof overview and figures (`LICENSE-CC-BY-4.0`) |
| Retrieved | 2026-12-07T03:48Z, full clone checked out at the pin |
| Pinned subtree | 114 files, 4,289,145 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 112 files, 1,958,914 bytes, byte-identical under [`square-packing/`](square-packing/) |
| Pinned only | 2 decorative README animated GIFs (`docs/assets/packing-sweep.gif`, 2,009,062 bytes; `docs/assets/shrinking-square.gif`, 321,169 bytes) |

## Credit and AI Assistance, as the Source States Them

`square-packing/README.md` attributes both manuscripts and the Lean formalization to Hakan
Karakuş and states: “ChatGPT assisted in developing the mathematical argument. Codex assisted
with the Lean formalization.” Neither manuscript is peer-reviewed; `papers/citations.bib`
lists both as unpublished manuscripts.

## What Is Retained

Retained byte-identical at their upstream paths under `square-packing/`:

- **the Lean 4 development**: `SquarePacking.lean`, all 93 modules under `SquarePacking/`
  (`Geometry/`, `Transport/`, `Fourier/`, `WastedSpace/`, `Deficiency/`),
  `verification/Axioms.lean`, `verification/replay.sh`, `lean-toolchain`, `lakefile.toml`,
  `lake-manifest.json`, and `.github/workflows/verify.yml`;
- **the manuscripts and overview**: `papers/the-cost-of-half-a-unit-in-square-packing.tex`
  and `.pdf`, `papers/the-cost-of-shrinking-a-perfectly-tiled-square.tex` and `.pdf`,
  `papers/citations.bib`, `docs/wasted-space.md`, and `docs/assets/four-copy-seam.png`; and
- **metadata and licences**: `README.md`, `CITATION.cff`, `.gitignore`, `LICENSE`
  (Apache-2.0), and `LICENSE-CC-BY-4.0` (CC BY 4.0).

[`acquisition/sources.json`](acquisition/sources.json) records every file. From `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source karakus-asymptotic-lean-2026-11-29 --check`
re-derives the packet against its declaration without a checkout.

**The import closure.** [`receipts/lean-closure.json`](receipts/lean-closure.json) (SHA-256
`8cfa6df80f1dab935c388afcb1200bcbddec4018b2d7fc29c19689745b90f5b7`, matching the digest frozen
by the 2 December stage 4 review) records the complete import closure of
`SquarePacking.WastedSpace` and `SquarePacking.Deficiency`: 93 project modules (15,899 lines),
`Mathlib` the only external import (121 import lines), nothing missing, and zero occurrences
of all twelve kernel-escape tokens (`sorry`, `axiom`, `native_decide`, `ofReduceBool`,
`implemented_by`, `@[extern`, `debug.skipKernelTC`, `unsafe`, `+native`, `native := true`,
`reduceBool`/`reduceNat`, `trustCompiler`). Build pins: `leanprover/lean4:v4.36.0` and
Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (tag `v4.36.0`).

## Stage 4 Build and Review Receipts

The blind stage 4 review of 2 December 2026 (`think-xmjq`) reproduced the Lean build, axiom
audit, independent packing bridge, and controls from this exact pin (each of the 114 files in
`acquisition/upstream-subtree.sha256` matches `karakus-1117-review-2026-12-02/programs/source-files.sha256`
byte for byte). Its report and receipts live at
[`docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md`](../../../../docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md)
and [`../karakus-1117-review-2026-12-02/`](../karakus-1117-review-2026-12-02/README.md).
