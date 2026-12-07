# Stage 4 Review of De Winter’s Exact Sides for Eleven Existing Packings (#1127 Part 1): Programs and Receipts

This directory retains the programs and JSON receipts for Wave 2 Lane F
(`r1127-exact11-1206`, bead `think-rtz9`), the blind Stage 4 mathematical and
computational review of GitHub issue
[#1127](https://github.com/jlevy/squares/issues/1127) Part 1: Joost de Winter’s exact
algebraic realizations for eleven existing designs
($n \in \{55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261\}$) and the finite-neighborhood
local-optimality proof for Ryan Xu’s 261-square layout, pinned at
[JoostdeWinter/square-packing@f077f877](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments)
(`attachments/exact-sides-11.zip`, SHA-256
`2ecae2c34c431be85d6be76af4b7ee2352baab41282390d276ee9319fe0f42ad`).
The review document is
[`docs/project/reviews/review-2026-12-06-de-winter-1127-exact-11.md`](../../../../docs/project/reviews/review-2026-12-06-de-winter-1127-exact-11.md).

Per OR-18, no bulk source archive is duplicated here (`exact-sides-11.zip` is 5.21 MiB
compressed and `235/n235.minpoly.json.gz` alone expands to 10.56 MiB); all inner ZIP
digests and sizes are recorded in `out/archive-inventory.json`.

## Layout

- `programs/`: the six review programs (zero `ruff` and `basedpyright` findings under
  `packing/pyproject.toml`).
- `out/`: the seven JSON verification receipts (`archive-inventory.json`,
  `cleanroom-quadratic-receipt.json`, `cleanroom-local-opt-261-receipt.json`,
  `cleanroom-rational-enclosures-receipt.json`, `cleanroom-krawczyk-receipt.json`,
  `cleanroom-number-fields-receipt.json`, and `maintained-comparisons-receipt.json`).

## Programs

| Program | Imports | What it checks | Receipt |
| --- | --- | --- | --- |
| `cleanroom_quadratic.py` | Python stdlib + PyYAML | Exact $\mathbb{Q}(\sqrt{7})$ and $\mathbb{Q}(\sqrt{337})$ verification of `n234.json`, `n234-witness.yaml`, `n261.minpoly.json`, `n261-exact.yaml`, and exact rational `n261-rational.yaml` (all walls, all pairs, SAT cross-checked by corner projection, 6 self-tests, 10 sharp negative controls) | `out/cleanroom-quadratic-receipt.json` |
| `cleanroom_local_opt_261.py` | `mpmath.iv` + `cleanroom_quadratic.py` | Exact $\mathbb{Q}(\sqrt{337})$ nominal geometry of all four 26-square obstructions at $n = 261$; independent 261-tile anchor-pair census; outward-rounded 200-bit interval proofs (adaptive angle bisection + multilinear vertex theorem) for both elementary (`1/70, 1/200, 1/40, 1/25`) and sharpened (`1/60, 1/136, 1/32, 1/20`) radii; negative controls at radius `0.2`; union and hitting-set combinatorics | `out/cleanroom-local-opt-261-receipt.json` |
| `cleanroom_rational_enclosures.py` | `gmpy2`, `mpmath`, PyYAML | Exact `gmpy2.mpq` verification (zero tolerance, no distance filter) of all six `.cert` files (`n55`, `n71`, `local83`, `n86`, `n206`, `n236`) and `n083.yaml`, sharp negative controls, and exact comparison against `main` | `out/cleanroom-rational-enclosures-receipt.json` |
| `cleanroom_krawczyk_systems.py` | `mpmath.iv`, PyYAML | Outward-rounded 700-bit interval Krawczyk root isolation (with shifted-box negative controls), side comparisons vs `main`, interval geometry checks for all 8 multivariate contact systems (`n55` Lagrange + curvature $d^2S/dt_6^2 > 0$, `n71`, `n86` [both archives], `n206`, `n236`, `attained/84`, `attained/227`) | `out/cleanroom-krawczyk-receipt.json` |
| `cleanroom_number_fields.py` | `gmpy2`, `mpmath.iv`, `sympy`, PyYAML | Chang degree-672 polynomial check at `n = 83` vs `main`’s Kingbird receipt; irreducibility over $\mathbb{Q}$, root isolation, side-polynomial identities, and full exact $\mathbb{Q}[t]/(f)$ geometry replay (all walls, all pairs, exact mod-$f$ zero contacts, sharp controls) at `n = 206` (deg 56) and `n = 235` (deg 83); degree-110 irreducibility and `angle-field-map.json` system check at `n = 236` | `out/cleanroom-number-fields-receipt.json` |
| `maintained_comparisons.py` | `sqpack.witness`, CLI calls to `devtools.contraction_margin` and `devtools.measure_identity` | `sqpack.witness.exact_verify` on all four `Witness/v2` YAML exports (including the 3-defect diagnostic on `n234-witness.yaml`), Option D contraction margins on `main`’s standing houses, and pose-by-pose identity against `main` | `out/maintained-comparisons-receipt.json` |

## How to Run

Unpack `attachments/exact-sides-11.zip` (from `JoostdeWinter/square-packing` commit
`f077f8770257bf3c6e0a313f656aefa1449df6e9`) and its five inner ZIPs into
`/Volumes/spud-ext3/tmp/r1127_exact11/inner/<zip-stem>/`, then run with the repository’s
Python 3.14 interpreter (`packing/.venv/bin/python3 -B`):

```bash
PY=/Users/levy/wrk/github/squares/packing/.venv/bin/python3
R=packing/resources/web/de-winter-1127-exact11-review-2026-12-06
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/cleanroom_quadratic.py"
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/cleanroom_local_opt_261.py"
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/cleanroom_rational_enclosures.py"
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/cleanroom_krawczyk_systems.py"
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/cleanroom_number_fields.py"
TMPDIR=/Volumes/spud-ext3/tmp "$PY" -B "$R/programs/maintained_comparisons.py"
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
