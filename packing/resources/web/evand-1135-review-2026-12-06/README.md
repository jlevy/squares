# Stage 4 Review of Evan Daniel’s Eight Certificates (#1135): Programs and Receipts

This directory retains the programs and JSON receipts for lane `r1135-1206`’s Stage 4
mathematical and computational review of GitHub issue
[#1135](https://github.com/jlevy/squares/issues/1135) (bead `think-kfx0`): Evan Daniel’s
eight primary certificates (`sNNN_1204.cert`) and eight regularized display views
(`sNNN_1204_regularized.cert`) at $n \in \{209, 229, 234, 240, 261, 271, 273, 308\}$,
pinned at
[evand/square-packing@e4fa0bc3](https://github.com/evand/square-packing/tree/e4fa0bc3cf12b7a3212a53608415cac8f541c0d8/search/packer/candidates).
The review document is
[`docs/project/reviews/review-2026-12-06-evand-1135-eight.md`](../../../../docs/project/reviews/review-2026-12-06-evand-1135-eight.md).

No upstream source files are duplicated here; this directory is review-only and pins all
sixteen certificates and the MIT `LICENSE` by SHA-256 digest in
`out/cleanroom-receipt.json`.

## Layout

- `programs/`: the three review programs (zero `ruff` and `basedpyright` findings under
  `packing/pyproject.toml`).
- `out/`: the top-level receipts (`cleanroom-receipt.json`, `maintained-receipt.json`,
  `contraction-n271-T219-vs-1135.json`, `house-comparison.json`) and per-count
  `subreceipts/` written by `devtools.measure_identity` and
  `devtools.contraction_margin`.

## Programs

| Program | Imports | What it checks | Receipt |
| --- | --- | --- | --- |
| `cleanroom_verify.py` | Python standard library only (`fractions.Fraction`) | 18 analytical and parser self-tests; MIT `LICENSE` and all 16 SHA-256 digests; exact unit-norm, wall-containment, and pairwise SAT (Method A) + Sutherland–Hodgman clipping (Method B) across all 517,408 pairs; 7 sharp and gross controls per file (112 total) | `out/cleanroom-receipt.json` |
| `maintained_verify.py` | `devtools.evand_exact_certificates`, `devtools.upper_bound_sharp_controls` | Both maintained exact routes (`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent`, GMP backend) and 7 maintained sharp and gross controls per file (112 control pairs, 224 route verdicts) across all 16 certificates | `out/maintained-receipt.json` |
| `compare_houses.py` | `devtools.evand_exact_certificates`, `sqpack.yamlio`, plus CLI calls to `devtools.measure_identity` and `devtools.contraction_margin` | Exact comparisons against `main` (`da68599e60`) houses, exact algebraic refutation of `n-234.md`’s `(29 + sqrt(7))/2` conjecture, `n = 261` open-contact gap, `n = 308` rigid regularized view and prior-side discrepancy, and `n = 271` Couzo/SQUISH lineage | `out/house-comparison.json`, `out/subreceipts/*.json` |

## How to Run

From `packing/` with the project interpreter (`.venv/bin/python3`, Python 3.14.7), where
`SRC` is a checkout of `evand/square-packing` at
`e4fa0bc3cf12b7a3212a53608415cac8f541c0d8` and `R` is this directory:

```bash
.venv/bin/python3 -I -B "$R/programs/cleanroom_verify.py" \
  --source-dir "$SRC" --out "$R/out/cleanroom-receipt.json" --workers 4

PYTHONPATH=. .venv/bin/python3 "$R/programs/maintained_verify.py" \
  --source-dir "$SRC" --out "$R/out/maintained-receipt.json" --workers 4

.venv/bin/python3 -m devtools.contraction_margin --n 271 \
  'T-219=packet:evand-n271-2026-10-17' \
  --against "evand-1135=evand-cert:$SRC/search/packer/candidates/s271_1204.cert" \
  --out "$R/out/contraction-n271-T219-vs-1135.json"

PYTHONPATH=. .venv/bin/python3 "$R/programs/compare_houses.py" \
  --source-dir "$SRC" --packing-dir . --out-dir "$R/out"
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
