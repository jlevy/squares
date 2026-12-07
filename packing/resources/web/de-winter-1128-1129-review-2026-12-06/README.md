# Clean-Room Review Packet: Joost de Winter’s Exact Side Polynomials (#1128, #1129)

This packet retains the clean-room verification programs and JSON receipts produced during
the 6 December 2026 Stage 4 mathematical review
([`review-2026-12-06-de-winter-1128-1129-exact-polys.md`](../../../../docs/project/reviews/review-2026-12-06-de-winter-1128-1129-exact-polys.md))
of GitHub issues #1128 ($n = 83, 84, 86$) and #1129 ($n = 157$, T-293).

## Pinned Upstream Inputs (Not Committed Under OR-18)

The two upstream ZIP archives total 7.15 MiB compressed (~14.9 MiB unpacked) and are
pinned by commit and SHA-256 rather than committed into Git under OR-18:

| Archive | Upstream commit (`JoostdeWinter/square-packing`) | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `attachments/exact-83-84-86.zip` | `fb13a169352a830966c6f1909442771c7cd75d14` | 2,714,275 | `dc1e456c7e1ecb9e970c24752a7a6e0c443c6f42f922c35680b05c313bb20d19` |
| `attachments/exact-157-degree-734.zip` | `443a5d2d090001780cb0eba149bb86e2515856a8` | 4,779,552 | `6d7dd304b79fb2291593f54092c66427bed67bcabba92a898a0243a00e5f1f51` |

Root upstream license: MIT (`Copyright (c) 2026 Joost de Winter`). Note that
`exact-83-84-86.zip` bundles `n83/original.svg` (David Ellsworth’s Kingbird drawing,
SHA-256 `8f3274fa8ddd2c348eda4dc50e4c298438cc95afbd8d94b70bf693e53bb5020c`, already pinned
in `packing/frontier/exact-side-register.json`), which is third-party material not under
MIT.

## Programs

All four programs were written clean-room from the mathematical definitions and archive
JSON schemas without reading any producer Python code. Each passes `ruff check` and
`basedpyright` at zero findings under Python 3.14.7 (`packing/.venv/bin/python3`).

| Program | What it decides | Output receipt | Runtime |
| --- | --- | --- | --- |
| [`programs/verify_polys_galois_roots.py`](programs/verify_polys_galois_roots.py) | Archive SHA-256 provenance, direct parse of Allen Chang’s `n83/original.svg` `Root[...]` polynomial, primitivity, exact global real-root count and index via binary-splitting Möbius–Descartes (`gmpy2`), irreducibility over $\mathbb{Q}$, and $G = S_d$ via both author primes and disjoint fresh primes (`> 2003`) for all four side polynomials plus `n157_angle_u` | [`out/polys_galois_roots_receipt.json`](out/polys_galois_roots_receipt.json) | 360.0 s |
| [`programs/verify_tight_roots_and_controls.py`](programs/verify_tight_roots_and_controls.py) | Width-$2 \times 10^{-1750}$ sub-bracket (`mpmath.iv` at `dps = 2400`) proving opposite endpoint signs, $P'(W) \neq 0$, and strict positivity of $r_{\text{house}} - \alpha$ to 30+ digits for `n = 83, 84, 86, 157`, plus all six polynomial/Galois negative controls | [`out/tight_roots_and_controls_receipt.json`](out/tight_roots_and_controls_receipt.json) | 7.4 s |
| [`programs/verify_geometry_and_algebra.py`](programs/verify_geometry_and_algebra.py) | Krawczyk uniqueness, unit-square identities, all $4n$ wall inequalities, all $\binom{n}{2}$ unordered pair inequalities, and exact algebraic contact identities in $\mathbb{Q}(t)$ / $\mathbb{Q}(x,y,u,v)$ for all four packings, plus `n = 157` side-field embedding into the Krawczyk basin, all 54 coordinate-circuit pivots, and four geometry negative controls | [`out/geometry_and_contacts_receipt.json`](out/geometry_and_contacts_receipt.json) | 125.9 s |
| [`programs/verify_algebraic_bridges.py`](programs/verify_algebraic_bridges.py) | Deterministic exact $\mathbb{Z}[W]$ divisibility $Q_k P_{157} = H_k$ for all five equations of `n = 157` (`five-equations.json` at `field-from-side.json`) and nonrationality of $x, y, u, v \in \mathbb{Q}(W)$; deterministic exact $\mathbb{Z}[t_0]$ divisibility $P_{\text{gen},84} \mid D^{640} P_{84}(N/D)$ for `n = 84`; fresh-prime Sylvester resultant checks for `n = 86`; exact Taylor-shifted positivity $H_{83}(W) > 0$, Sylvester bit-bound check (30,637 bits), fresh-prime discriminant checks (`--n83-only` on non-root points $W = 13\ldots 17$), and negative controls | [`out/algebraic_bridges_receipt.json`](out/algebraic_bridges_receipt.json), [`out/n83_discriminant_sample_receipt.json`](out/n83_discriminant_sample_receipt.json) | 367.3 s (full), 1.4 s (`--n83-only`) |

## Replay Commands

Extract the two pinned archives into `/Volumes/spud-ext3/tmp/joost-1128-1129-extract/{zip1128,zip1129}`
(or adjust `EXTRACT_ROOT` and `SOURCE_REPO` at the top of each script) and run with the
project’s Python 3.14 interpreter:

```bash
export TMPDIR=/Volumes/spud-ext3/tmp
PY=/Users/levy/wrk/github/squares/packing/.venv/bin/python3
$PY programs/verify_polys_galois_roots.py
$PY programs/verify_tight_roots_and_controls.py
$PY programs/verify_geometry_and_algebra.py
$PY programs/verify_algebraic_bridges.py
$PY programs/verify_algebraic_bridges.py --n83-only
```

## Registration Note

These programs and receipts are staged by the review lane and are not yet registered in
`packing/frontier/verifiers.yaml` or `packing/frontier/evidence.yaml`. The records lane
owns verifier registration, evidence entries, and any register updates.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
