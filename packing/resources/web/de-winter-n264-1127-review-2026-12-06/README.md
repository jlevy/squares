# Stage 4 Review of de Winter’s 264-Square Certificate (#1127 Part 2): Programs and Receipts

This directory keeps the programs and receipts of lane `r1127-n264-1206`’s stage 4 mathematical
review (bead `think-g2jf`) of Joost de Winter’s exact rational certificate of 264 unit squares,
`n264.cert` and `n264.yaml` inside `attachments/n264-rational.zip` at
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments)
commit `f077f87`:
[`docs/project/reviews/review-2026-12-06-de-winter-1127-n264.md`](../../../../docs/project/reviews/review-2026-12-06-de-winter-1127-n264.md).

Nothing of the source archive is retained here: this directory is review-only. The review pins
the inputs by SHA-256 digest:

| Item | SHA-256 | Bytes |
| --- | --- | ---: |
| `attachments/n264-rational.zip` at `f077f87` (matches `SHA256SUMS` line 10) | `90e447c766008c37a563c2a6ff91ec13b0ac238a8fefb7ff8667addbc76bea6a` | 93,030 |
| `n264.cert` (extracted from archive) | `69a5d9e1fd9ecdb8411304635b65117e41edfed4a336aa1f673538d0025ce45e` | 87,646 |
| `n264.yaml` (extracted from archive) | `bc835328d77233763c25f402995323986d83f6b1dd980a5e1fed9e4f428dbb36` | 139,183 |
| `LICENSE` (repository root at `f077f87`, MIT) | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` | 1,072 |
| T-343’s certificate, uncompressed (`../ozden-s264-upper-bound-2026-11-23/source/n-264-candidate.yaml.gz`) | `e79b705387160903c31dd287575407c6ef8b2b6e89b6374bcd0a2d71b2939e25` | 721,390 |

## Layout

- `programs/`: the review’s three Python scripts (all checked with `ruff` and `basedpyright` at
  zero findings).
- `out/`: the clean-room, independent-comparison, and maintained-route JSON receipts.

## Programs

| Program | Scope | Dependencies | Writes |
| --- | --- | --- | --- |
| `clean_verify_n264.py` | Clean-room exact `Fraction` verifier: strict ASCII reader, unit norm, all 1,056 wall inequalities and all 34,716 pairs by Method A (SAT, no filter) and Method B (Sutherland–Hodgman clipping), `n264.yaml` exact equality, 12 self-tests, and 10 certificate controls | Python standard library only (`-I -B`) | `out/clean-verify-receipt.json` |
| `compare_records.py` | Independent exact rational comparison against T-343 (side, contraction margin, Option D, displacements, orientations, contact graph) and `vitamoon/vitamoon@d8b6574`, plus 11-point exact agreement check against `devtools.contraction_margin` | Python standard library only (`-I -B`) | `out/compare-records-receipt.json` |
| `run_sqpack_routes.py` | Maintained project replay through both `exact_verify` and `independent` routes (GMP backend) on `n264.cert` and 9 sharp positive/negative controls | `packing/` project environment (`devtools`, `sqpack`) | `out/sqpack-routes-sharp-controls.json` |

Four additional receipts were produced directly by maintained repository tools run from
`packing/`:

- `out/sqpack-witness-verify-gmp.json`: `packing-witness verify n264.yaml --rational-backend gmp --json`
- `out/identity-maintained.json`: `devtools.measure_identity` (`n264.cert` against T-343)
- `out/contraction-T343-vs-dewinter.json`: `devtools.contraction_margin` (T-343 against `n264.cert`, both routes)
- `out/contraction-dewinter.json`: `devtools.contraction_margin` (`n264.cert` alone, both routes)

## How to Run

From `packing/` of this repository, with `D` the unpacked directory holding `n264.cert` and
`n264.yaml`, and `R` this directory:

```bash
PY=".venv/bin/python3 -I -B"
T343="resources/web/ozden-s264-upper-bound-2026-11-23/source/n-264-candidate.yaml.gz"
YIM="resources/web/yim-n264-review-2026-12-02/out/check-n264.json"

$PY "$R/programs/clean_verify_n264.py" "$D/n264.cert" "$D/n264.yaml" \
  "$R/out/clean-verify-receipt.json"
.venv/bin/packing-witness verify "$D/n264.yaml" --rational-backend gmp --json \
  > "$R/out/sqpack-witness-verify-gmp.json"
.venv/bin/python3 -m devtools.measure_identity --n 264 \
  "dewinter-f077f87=evand-cert:$D/n264.cert" \
  "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
  --out "$R/out/identity-maintained.json"
.venv/bin/python3 -m devtools.contraction_margin --n 264 \
  "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
  --against "dewinter-f077f87=evand-cert:$D/n264.cert" \
  --out "$R/out/contraction-T343-vs-dewinter.json"
.venv/bin/python3 -m devtools.contraction_margin --n 264 \
  "dewinter-f077f87=evand-cert:$D/n264.cert" \
  --out "$R/out/contraction-dewinter.json"
$PY "$R/programs/compare_records.py" "$D/n264.cert" "$T343" "$YIM" \
  "$R/out/contraction-T343-vs-dewinter.json" \
  "$R/out/contraction-dewinter.json" \
  "$R/out/compare-records-receipt.json"
PYTHONPATH=. .venv/bin/python3 "$R/programs/run_sqpack_routes.py" \
  "$D/n264.cert" "$R/out/sqpack-routes-sharp-controls.json"
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
