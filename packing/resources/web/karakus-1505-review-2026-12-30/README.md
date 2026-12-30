# Stage 4 Review Packet: Karakuş #1505 Limiting Grid Deficiency (2026-12-30)

Clean-room verification scripts and receipts for the blind Stage 4 mathematical and
Lean-statement review of
[jlevy/squares#1505](https://github.com/jlevy/squares/issues/1505) (Hakan Karakuş, A-049
and A-050, bead `think-is5b`) pinned at
`Hakkush-07/square-packing@fb098468dd0c894b28db1ca261bce46affb1d104`.

Review document:
[`docs/project/reviews/review-2026-12-30-karakus-1505-limiting-deficiency.md`](../../../../docs/project/reviews/review-2026-12-30-karakus-1505-limiting-deficiency.md).

## Contents

- `programs/r1505_math_checks.py`: standard-library clean-room checker for every
  numerical constant ($64/18^{3/8}$, Hosono’s $64(\sqrt{2}/6)^{3/4}$, $21 < C_* < 22$,
  $9/32768$, $3/4096$, $c_{\rm open}^2 = 108/3125$, `18000` upper-bound rounding, and
  `Thresholds/Numerical.lean` outward roundings), every power-of-$E$ and power-of-$k$
  exponent in §§1–13, sawtooth gap prices (O2)–(O5) and clipping/absorption,
  staggered-contact inequality (W11), Lean’s `WallPrice.priced_jump` coefficients, sharp
  open-list inequality (O16), four-wall optimization (O23), and AM–GM uniqueness, plus
  negative controls.
- `programs/r1505_static_audit.py`: standard-library static auditor verifying
  byte-for-byte SHA-256 custody of the 26 files retained under
  `packing/resources/web/karakus-1505-2026-12-29/square-packing/` against the pinned
  commit `fb098468dd0c`, summarizing the `devtools.lean_closure` runs, checking
  `verification/Axioms.lean` and `verification/Signatures.lean` coverage, checking
  `verification/Imports.lean` forbidden-dependency rules, and scanning all 1,168 closure
  modules for subtle Lean constructs.
- `receipts/math-checks.json`: output of `r1505_math_checks.py`.
- `receipts/static-audit.json`: output of `r1505_static_audit.py`.
- `receipts/lean-closure-sharplimit.json.gz`: compressed `devtools.lean_closure` receipt
  for `SquarePacking.Deficiency.SharpLimit` and `SquarePacking.Deficiency.WallSequence`
  (1,168 modules, 128,118 lines, 0 kernel-escape tokens).
- `receipts/lean-closure-wallsequence.json.gz`: compressed `devtools.lean_closure`
  receipt for `SquarePacking.Deficiency.WallSequence` alone (1,149 modules, 125,708
  lines, 0 kernel-escape tokens).

No third-party source code is copied into this packet.
No upstream script or Lean build was executed here.

## Reproduction

From `packing/` (using Python 3.14 via `uv run`):

```bash
uv run --frozen --all-extras --group dev python \
  resources/web/karakus-1505-review-2026-12-30/programs/r1505_math_checks.py \
  resources/web/karakus-1505-review-2026-12-30/receipts/math-checks.json
```

To reproduce the static closure and audit receipts against a fresh clone of
`https://github.com/Hakkush-07/square-packing` at
`fb098468dd0c894b28db1ca261bce46affb1d104` in `/tmp/r1505-src`:

```bash
uv run --frozen --all-extras --group dev python -m devtools.lean_closure /tmp/r1505-src \
  --commit fb098468dd0c894b28db1ca261bce46affb1d104 \
  --source-url https://github.com/Hakkush-07/square-packing \
  SquarePacking.Deficiency.SharpLimit SquarePacking.Deficiency.WallSequence \
  --json /tmp/r1505-closure-both.json

uv run --frozen --all-extras --group dev python -m devtools.lean_closure /tmp/r1505-src \
  --commit fb098468dd0c894b28db1ca261bce46affb1d104 \
  --source-url https://github.com/Hakkush-07/square-packing \
  SquarePacking.Deficiency.WallSequence \
  --json /tmp/r1505-closure-wallseq.json

uv run --frozen --all-extras --group dev python \
  resources/web/karakus-1505-review-2026-12-30/programs/r1505_static_audit.py \
  /tmp/r1505-src \
  resources/web/karakus-1505-2026-12-29/square-packing \
  /tmp/r1505-closure-both.json \
  /tmp/r1505-closure-wallseq.json \
  resources/web/karakus-1505-review-2026-12-30/receipts/static-audit.json
```

## Compressed Files

| Stored file | Origin | Git blob (decompressed) | SHA-256 (decompressed) |
| --- | --- | --- | --- |
| `receipts/lean-closure-sharplimit.json.gz` | receipt | `5a174aefbd6524bf49b985de6199628d131a5a5c` | `899e05a03926cf1f29d6d47198a5c52547cd2b8712d2296565965f0526188049` |
| `receipts/lean-closure-wallsequence.json.gz` | receipt | `24670261f1a91b1260e2fb004dc9f410c1e780e1` | `dc71c691e3896e8fb29514e4c668b243acb3a4a688d600a73a91e23bae1741b6` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
