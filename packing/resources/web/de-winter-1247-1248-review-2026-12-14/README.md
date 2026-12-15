# Clean-Room Stage 4 Review Packet: Issues #1247 and #1248

Retained clean-room verification scripts, blind plan, pre-declared negative controls,
synthetic self-test receipt, and frozen JSON receipts for:

- **Issue #1247** (`n = 206, 240, 292`):
  [`review-2026-12-14-de-winter-1247-exact-polys.md`](../../../../docs/project/reviews/review-2026-12-14-de-winter-1247-exact-polys.md)
- **Issue #1248** (`n = 71, 273, 304, 308`):
  [`review-2026-12-14-de-winter-1248-exact-polys.md`](../../../../docs/project/reviews/review-2026-12-14-de-winter-1248-exact-polys.md)

Upstream pins (external custody under OR-18; bulk ZIPs and `.bin` polynomials are not
committed to Git):

- `JoostdeWinter/square-packing@284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` —
  `attachments/Squaremath-Polynomials-206-240-292.zip` (1,428,131 B, SHA-256
  `c35ae45d64ea780258a22a03061e5f78973c4e0a0ebd52961aba0e257c301e2a`)
- `JoostdeWinter/square-packing@6c6d0e4d48a3622b5ea145673d4ff31032bf1574` —
  `attachments/Squaremath-Polynomials-71-273-304.zip` (67,631,812 B, SHA-256
  `99e2e65e91b8892ab5900430f2fc1a103782cc7c0c9f6ebcbdd532556b9d645e`) and
  `attachments/Squaremath-Polynomials-308.zip` (56,400,246 B, SHA-256
  `4c5246960944feb52ee2695db70e524270403c9045cb172b615f94aab1aef46e`)

## Programs

All programs were written in Python 3.14 (`python-flint==0.9.0`, `gmpy2`, `mpmath`,
`numpy`, `PyYAML` in an isolated scratch venv) strictly from mathematical definitions,
READMEs/`PROOF.md`, and raw JSON/binary schemas before reading any author `.py` or
`.cpp` code.

| File | Role | What it read |
| --- | --- | --- |
| `programs/plan.md` | Blind Stage 4 plan (frozen in Commit 1 `626f97460c`) | GitHub issues `#1247`, `#1248`, `#1243`, local `main` records only |
| `programs/controls-plan.json` | 12 pre-declared adversarial negative controls (`C01`–`C12`) | Frozen before opening archives |
| `programs/cleanroom_poly_galois.py` | Binary `.bin` decoder, exact content/primitivity, $\mathbb{F}_p[x]$ factorization, Dedekind/block-orbit/Jordan $S_d$ certifier, deterministic Rabin irreducibility test, `arb_poly` root isolation, exact Möbius–Descartes & rigorous Bernstein-ball global real-root counters, binary-splitting $\mathbb{Z}[S]$ quadratic side bridge ($n = 240$), and $n = 304$ modular/algebraic bridge checker | Raw JSON/bin/txt polynomial data only |
| `programs/cleanroom_geometry.py` | Outward-rounded `mpmath.iv` Krawczyk certifier (non-stationary, stationary 41×41 with independent Lagrange multipliers, and 5-variable `system.json`), zero-tolerance wall & pair geometry checker (compiled-C `flint.fmpq_mpoly` for $n = 71$), and $D_4$ pose comparison vs `packing/witnesses/known-best/n-*.yaml` | Raw contact JSONs and `main` witness YAMLs only |
| `programs/cleanroom_selftest.py` | 6 synthetic pre-flight self-tests (zero archive data) | Hand-constructed synthetic inputs only |
| `programs/cleanroom_controls.py` | Runs all 12 pre-declared negative controls (`C01`–`C12`) | Mutated archive inputs |
| `programs/cleanroom_run_all.py` | Per-case CLI runner writing `out/receipt-*.json` | Raw archive data + `main` witness YAMLs |

## How to Run

Unpack the three upstream ZIPs under `/Volumes/spud-ext3/tmp/review-1247-1248/unpacked/`
(each into `<ArchiveName>/<ArchiveName>/`), create a Python 3.14 scratch venv with
`python-flint==0.9.0 gmpy2 mpmath numpy pyyaml`, and run from `programs/`:

```bash
"$VENV/bin/python3" cleanroom_selftest.py
"$VENV/bin/python3" cleanroom_run_all.py 292 206 240 273 308 71 304 controls
```

## Frozen Receipts and Timing

| Receipt | Outcome | CPU time (user+sys) | Wall time (shared host) |
| --- | --- | ---: | ---: |
| `frozen/selftest-receipt.json` | 6/6 synthetic self-tests PASS | 0.2 s | 0.2 s |
| `out/receipt-n292.json`, `out/receipt-n206.json`, `out/receipt-controls.json` | `n=292` (deg 59, $S_{59}$, 4/7), `n=206` (deg 508, $S_{508}$, 15/28, 41×41 stationary), 12/12 controls PASS | 5.6 s | 47.7 s |
| `out/receipt-n240.json` | `n=240` (deg 1,566, $S_{1566}$, 35/64, exact $\mathbb{Z}[S]$ bridge, `T-350` match) PASS | 59.0 s | 297.9 s |
| `out/receipt-n273.json` | `n=273` (deg 8,544, $S_{8544}$, 28,800 dp iso, `T-353` match) PASS | 114.8 s | 447.9 s |
| `out/receipt-n304.json` | `n=304` (deg 26,910 mod `469762049` Rabin irred, `38/5` residue, $X$-bridge, 47-var geom, `T-273` match) PASS | 120.1 s | 443.8 s |
| `out/receipt-n308.json` | `n=308` (deg 11,576, $S_{11576}$, 41,600 dp iso, `T-354` match; NOT `#1243`) PASS | 225.5 s | 729.8 s |
| `out/receipt-n71.json` | `n=71` (deg 13,708, $S_{13708}$ incl. fresh `p=100109`, 37,600 dp iso, `fmpq_mpoly` geom, `n-071` match) PASS | 202.8 s | 912.5 s |
| **Total clean-room suite** | **7/7 cases + 12/12 controls + 6/6 self-tests PASS** | **728.0 s (~12.1 CPU-min)** | **~24 min parallel** |

Post-freeze author checks (after Commit 3 `40a060815d`): `polynomial.py` checks passed
on all 6 stored integer polynomials (`292, 206, 240, 71, 273, 308`),
`n206-292/verify.py` replayed both full elimination proofs in 4.57 CPU-s (`34.1 s`
wall), and 64/64 author `.py` files passed Python 3.14
`py_compile -W error::SyntaxWarning` with zero warnings.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
