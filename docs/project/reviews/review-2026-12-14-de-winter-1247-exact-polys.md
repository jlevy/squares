---
title: "Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and S_d Galois Certificates for n = 206, 240, and 292 (#1247)"
date: 2026-12-14
status: accepted
reviewer: Gemini family, strong sub-agent tier, medium reasoning
reviewer_kind: ai
relation: project
kind: adversarial
verdict: accepted
scope: Exact primitive irreducible minimal side polynomials, full symmetric Galois groups S_d, global real-root ordinals, and zero-tolerance contact-system packings for n = 206 (deg 508, #1243), n = 240 (deg 1,566, T-350 / #1135), and n = 292 (deg 59, #1243) in issue #1247
---
# Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and $S_d$ Galois Certificates for $n = 206, 240$, and $292$ (#1247)

- **Date:** 14 December 2026
- **Reviewer:** Gemini family, strong sub-agent tier, medium reasoning (blind Stage 4
  review; not a human oversight record)
- **Subject:** GitHub issue [#1247](https://github.com/jlevy/squares/issues/1247)
  (*Exact polynomials for the sides of the 206, 240 and 292 packings*, Joost de Winter,
  14 December 2026), backed by `JoostdeWinter/square-packing` commit
  `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` and archive
  `attachments/Squaremath-Polynomials-206-240-292.zip` (1,428,131 bytes; SHA-256
  `c35ae45d64ea780258a22a03061e5f78973c4e0a0ebd52961aba0e257c301e2a`).
- **Reviewed at:** `main` commit `30d54c2f91`; upstream pin
  `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604`.
- **Verdict:** **accepted** (`kind: exact-side`, significance **`S3`**), with no
  blocking defects. For all three counts, every polynomial’s primitivity, degree,
  positive leading sign, irreducibility over $\mathbb{Q}$, full symmetric Galois group
  $S_d$ (on both author primes and disjoint fresh clean-room primes), unique simple root
  isolation in the width- $10^{-36}$ cell, global real-root count and ordinal, Krawczyk
  unique contact zero (including an independent 41×41 stationary Krawczyk check at
  $n = 206$), and full zero-tolerance geometry (all $4n$ walls and all $\binom{n}{2}$
  pairs) are independently decided clean-room here.
  For $n = 240$, the exact $\mathbb{Z}[S]$ quadratic side bridge from `angular240.json`
  to `polynomial240.json` is also deterministically decided clean-room across all 1,567
  coefficients, and $D_4$ pose identity matches standing house `T-350`. Post-freeze
  replay of `n206-292/verify.py` deterministically confirmed the full elimination
  bridges for $n = 206$ and $n = 292$ (`V3/C2` for the full elimination chain, gated on
  `#1243` for case registration); for $n = 240$, the upstream multi-modular C++
  elimination (`n240/norm.cpp`, ~70 CPU-s under Linux GCC) did not compile on Apple
  Clang due to `#include <bits/stdc++.h>` (F-1, F-3), leaving full attainment at `C1`
  until replayed on Linux/GCC.
- **Code and receipts:** Clean-room plans, checkers, controls, and frozen JSON receipts
  are retained in
  [`packing/resources/web/de-winter-1247-1248-review-2026-12-14/`](../../../packing/resources/web/de-winter-1247-1248-review-2026-12-14/README.md).

## Summary for the Author

Thank you for this clean, well-structured submission.
Our blind clean-room verification independently confirmed every mathematical claim
across all three counts — $n = 292$ (degree 59, 4th of 7 real roots, $S_{59}$),
$n = 206$ (degree 508, 15th of 28 real roots, $S_{508}$), and $n = 240$ (degree 1,566,
35th of 64 real roots, $S_{1566}$) — with zero geometric overlaps, zero wall failures,
and 12/12 adversarial negative controls rejected.
After freezing our blind findings, we also replayed `polynomial.py` on all three counts
and `n206-292/verify.py` (which reproduced all 60 coefficients for $n = 292$ and all 509
coefficients for $n = 206$ in 4.45 CPU-seconds).

Three non-blocking items are noted below:

1. **Cross-issue dependency on `#1243` (F-2):** $n = 206$ and $n = 292$ characterize
   Evan Daniel’s open `#1243` packings (`14.860133426996` and `17.589053943332`), which
   are not yet registered on `main`. Registration of `#1247`’s $n = 206$ and $n = 292$
   entries should wait for or accompany `#1243`’s intake, whereas $n = 240$ directly
   characterizes the registered `T-350` house (`#1135`).
2. **GCC-only header in `n240/norm.cpp` (F-3):** `n240/norm.cpp:1` uses
   `#include <bits/stdc++.h>`, which fails to compile under Apple Clang on macOS;
   replacing it with standard C++17 headers would allow full out-of-the-box replay on
   macOS and BSD as well as Linux.
3. **Top-level `attachments/SHA256SUMS` omission (F-4):** Commit `284c9ff0` added the
   ZIP without appending its digest to `attachments/SHA256SUMS`; all internal
   `SHA256SUMS` manifests inside the archive pass byte for byte.

## Claims and Provenance

Issue `#1247` characterizes the exact limiting algebraic sides of three unit-square
arrangements by Evan Daniel.
It claims no new layouts, no unrestricted local minimality, and no global optimality.

| Case | Reference layout | Degree | Height (bits / digits) | Real root | Attained side $W^*$ (first 30 decimals) | Gap below reference side |
| --- | --- | ---: | --- | --- | --- | --- |
| $n = 292$ | Evan Daniel (`#1243`, open) | 59 | 274 / 83 | 4 of 7 (0 neg) | `17.589053943331050005530975714193…` | $9.500 \times 10^{-13}$ below `#1243` 12-place ceiling |
| $n = 206$ | Evan Daniel (`#1243`, open) | 508 | 2,099 / 632 | 15 of 28 (0 neg) | `14.860133426995764005913525781309…` | $2.360 \times 10^{-13}$ below `#1243` 12-place ceiling |
| $n = 240$ | `T-350` (Evan Daniel, `#1135`) | 1,566 | 5,876 / 1,769 | 35 of 64 (1 neg) | `15.964593587536680095989067850472…` | $1.5964593588 \times 10^{-19}$ below `T-350` exact rational |

Provenance and custody checks:

- Commit `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` (14 December 2026, authored by Joost
  de Winter) adds `attachments/Squaremath-Polynomials-206-240-292.zip` (1,428,131 bytes,
  SHA-256 `c35ae45d64ea780258a22a03061e5f78973c4e0a0ebd52961aba0e257c301e2a`).
- Every internal member of the archive passes `shasum -a 256 -c SHA256SUMS` at root,
  `n206-292/`, and `n240/`.
- Upstream root `LICENSE`, `n206-292/LICENSE`, and `n240/LICENSE` are all MIT
  (`Copyright (c) 2026 Joost de Winter`), with no non-MIT third-party files bundled.
- Authorship attribution is consistent: the issue credits GPT 6.3 Astra, the READMEs
  credit OpenAI assistance, and commit `284c9ff0` carries no conflicting co-author
  trailer.
- All 64 author `.py` files across the `#1247` and `#1248` archives pass
  `python3 -W error::SyntaxWarning -m py_compile` under Python 3.14.7 with zero
  warnings.

## What This Review Independently Decided

The clean-room verification suite (`cleanroom_poly_galois.py`, `cleanroom_geometry.py`,
`cleanroom_controls.py`, `cleanroom_run_all.py`) was planned, implemented, self-tested
(6/6 synthetic tests passing), and frozen (commits `626f97460c` and `9de34f4bf5`) before
reading any author `.py` or `.cpp` file.
Findings and JSON receipts were frozen in commit `40a060815d` before inspecting author
verification code.
All runs used CPython 3.14.7 with `python-flint 0.9.0`, `gmpy2 2.3.2`,
`mpmath 1.3.0`, `numpy 2.5.5`, and `PyYAML 6.0.4` in an isolated external scratch
environment.

### 1. Minimal Polynomials, Global Real-Root Ordinals, and $S_d$ Galois Groups

| Polynomial | Deg | Content | Exact real roots | Verified ordinal | Author $S_d$ primes | Fresh disjoint clean-room $S_d$ primes |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `polynomial292.json` | 59 | 1 | 7 (0 neg) | 4 | `11, 17, 29, 73` | `2011, 2017, 2027, 2029, 2039, 2053, 2063` |
| `polynomial206.json` | 508 | 1 | 28 (0 neg) | 15 | `11, 19, 23` | `2011, 2017, 2027, 2029` |
| `polynomial240.json` | 1,566 | 1 | 64 (1 neg) | 35 | `636977153, 636952577, 636866561` | `2011, 2017, 2027` |
| `angular240.json` | 1,566 | 1 | — | — | matches side identically at all 3 | matches side identically at all 3 |

- **Irreducibility and $G = S_d$:** Every author prime and every fresh clean-room prime
  was verified prime, not dividing the leading coefficient, and square-free
  ($\gcd_{\mathbb{F}_p}(P, P') = 1$). On both the author sets and the disjoint fresh
  sets, the subset-sum intersection bitset equals $\{0, d\}$ (proving irreducibility
  over $\mathbb{Q}$ and transitivity), every proper divisor $b \mid d$ fails the
  block-orbit necessary condition at some witness prime (proving primitivity: 0 proper
  divisors for 59, 4 for 508, 14 for 1,566), an isolated prime cycle $\ell \le d - 3$
  appears (fresh witnesses: 41- and 43-cycles for $n = 292$; 173-cycle at $p = 2011$ for
  $n = 206$; 229- and 277-cycles at $p = 2011, 2017$ for $n = 240$), giving $A_d \le G$
  by Jordan’s theorem, and an odd Frobenius permutation ($(d - r) \equiv 1 \pmod 2$)
  forces $G = S_d$.
- **Unique root isolation:** Using `flint.arb_poly` after an exact FLINT integer Taylor
  shift to the nearest integer ($c = 15$ for $n = 206$, $c = 16$ for $n = 240$, avoiding
  naive Horner wrapping on $15^{508}$ and $16^{1566}$), opposite endpoint signs and a
  strictly nonzero derivative across the full width-$10^{-36}$ cell were certified for
  all three polynomials (`0.008 s`, `0.010 s`, and `0.401 s`).
- **Global real-root enumeration:** Clean-room exact four-sector Möbius–Descartes
  subdivision isolated all 7 real roots (ordinal 4, 0 negative) for $n = 292$
  (`0.219 s`) and all 28 real roots (ordinal 15, 0 negative) for $n = 206$ (`13.027 s`).
  Clean-room rigorous bounded-precision Bernstein-ball subdivision (working precision
  $d + 256$ bits, 680 nodes) isolated all 64 real roots (ordinal 35, 1 negative) for
  $n = 240$.

### 2. Contact-System Krawczyk Certification, Zero-Tolerance Geometry, and Algebraic Bridges

| Case | Active system | Krawczyk max radius | Walls: strict / zero / fail | Pairs: strict / zero / fail | Min strict pair margin | Bridge status |
| --- | --- | --- | --- | --- | --- | --- |
| $n = 292$ | 20 contacts (20 vars) | $5.03 \times 10^{-177}$ | 1,117 / 51 / 0 (of 1,168) | 41,954 / 532 / 0 (of 42,486) | $3.08 \times 10^{-6}$ | Author `verify.py` replayed (60/60 coeffs, 2.31 s) |
| $n = 206$ | 20 contacts + 21 stationarity (41 vars) | $2.06 \times 10^{-177}$ | 780 / 44 / 0 (of 824) | 20,639 / 476 / 0 (of 21,115) | $8.79 \times 10^{-8}$ | Author `verify.py` replayed (509/509 coeffs, 31.51 s) |
| $n = 240$ | 18 centered contacts (18 vars) | $7.37 \times 10^{-178}$ | 901 / 59 / 0 (of 960) | 28,116 / 564 / 0 (of 28,680) | $3.05 \times 10^{-8}$ | $\mathbb{Z}[S]$ angular-to-side bridge 100% clean-room (1,567/1,567 coeffs, 4.74 s); `norm.cpp` audited only |

- **Stationary Krawczyk at $n = 206$:** Our clean-room verifier derived its own Lagrange
  multipliers for the uncleared geometric contact equations (invariant under positive
  denominator scaling) and certified strict Krawczyk contraction
  ($\lVert I - Y J(B)\rVert_\infty = 4.84 \times 10^{-123}$) on the 41×41 stationary
  system, confirming a unique simple stationary zero with side
  `14.8601334269957640059135257813096697370499045 ± 1.74e-179` strictly inside the
  isolating interval of `polynomial206.json`.
- **Exact $\mathbb{Z}[S]$ side bridge at $n = 240$:** Binary-splitting reduction of
  $U_{240}(A)$ modulo $(S - 6)A^2 + (2S - 20)A + (18 - S)$ in `flint.fmpz_poly` computed
  $\operatorname{Res}_A(p_0, U_{240}) \in \mathbb{Z}[S]$ exactly in 4.74 s; removing
  integer content reproduced every single one of the 1,567 coefficients of
  `polynomial240.json`.
- **Pose correspondence against `T-350` ($n = 240$):** Comparing our Krawczyk packing
  against `packing/witnesses/known-best/n-240.yaml` under $D_4$ gave a bijective
  identity match (`d4_op = 0`, max center displacement $2.12 \times 10^{-15}$, max
  angular difference $1.42 \times 10^{-14\,\circ}$, zero squares moved past $10^{-4}$),
  with exact side gap $r_{\text{T-350}} - W^* = 1.5964593588 \times 10^{-19}$.

### 3. Adversarial Negative Controls

All **12/12** pre-declared controls (`C01`–`C12`, `out/receipt-controls.json`) passed:
`2*P_292` refused (content 2), `(W+1)*P_292` refused (reducible), `p=2 | a_59` refused
(bad reduction), `(W^2+3W+5)^2` refused (not square-free), even-only primes on `P_292`
refused (`no_odd_permutation`), constant-term bump refused by isolation, shifted
root-free interval refused, side shrunk by $10^{-30}$ produced 27 wall failures at
$n = 292$, duplicated square `0 -> 1` produced 2 pair failures, Krawczyk center
perturbed by $10^{-30}$ failed Krawczyk, `P_240 + 1` failed the exact $\mathbb{Z}[S]$
quadratic side bridge, and `C12` flagged the `#1248`/`#1243` $n = 308$ distinction.

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F-1 | major (record) | `n240/norm.cpp`, `n206-292/verify.py` | **Epistemic boundary for elimination bridges.** For $n = 206$ and $n = 292$, post-freeze replay of `n206-292/verify.py` deterministically confirmed the full contact-to-polynomial elimination (`V3/C2` on the complete chain, plus clean-room independent verification of every polynomial, Galois, global real-root, Krawczyk, and geometry component). For $n = 240$, the angular-to-side $\mathbb{Z}[S]$ bridge is 100% clean-room decided, but the upstream contact-to-angular multi-modular norm (`n240/norm.cpp`, ~70 CPU-s under Linux GCC) did not run on macOS Clang (F-3), holding full attainment at `C1` until replayed on Linux/GCC. |
| F-2 | major (record) | `#1247` vs `#1243` | **Cross-issue dependency on `#1243` for $n = 206$ and $n = 292$.** Both packings are Evan Daniel’s open `#1243` candidates (`14.860133426996` and `17.589053943332`), not `main`’s standing houses (PingYou `#574` at `14.860158…` and `T-323` at `17.590016…`). Do not attach their `exact-side-register.json` entries to the older houses; gate their house linkage on `#1243`’s Stage 4/5 intake. $n = 240$ has no blocker and maps directly to `T-350`. |
| F-3 | minor (author) | `n240/norm.cpp:1` | **Non-standard GCC header `#include <bits/stdc++.h>`.** Fails to compile under Apple Clang (`g++` on macOS). Replacing it with standard C++17 headers (`<algorithm>`, `<cstdint>`, `<iostream>`, `<vector>`, etc.) restores cross-platform compilation. |
| F-4 | minor (author) | `upstream/attachments/SHA256SUMS` | **Archive digest omitted from top-level `attachments/SHA256SUMS`.** Commit `284c9ff0` did not update `attachments/SHA256SUMS`; all internal `SHA256SUMS` files inside the ZIP pass 100%. |
| F-5 | note (retention) | OR-18 & licensing | `Squaremath-Polynomials-206-240-292.zip` is 1.36 MiB compressed (MIT throughout); per OR-18, pin by upstream commit `284c9ff0` and SHA-256 rather than committing bulk polynomial JSONs to Git. |

## Questions for the Author

1. Would you consider replacing `#include <bits/stdc++.h>` in `n240/norm.cpp:1` with
   standard C++17 headers so `n240/verify.py` compiles cleanly under Clang as well as
   GCC?
2. Would you also append `Squaremath-Polynomials-206-240-292.zip` to upstream
   `attachments/SHA256SUMS`?

## Proposed Record Changes

For the records lane (this review edits no frontier or register files):

- Register `#1247` as **`kind: exact-side`**, significance **`S3`**, keeping layout
  credit with Evan Daniel (and lineage credit per `#1243` / `#1135`) and
  exact-polynomial credit with Joost de Winter.
- **$n = 240$ (`T-350`):** Register immediately at **`C1`** on full polynomial
  attainment with clean-room component evidence for polynomial, $S_{1566}$, 35th-of-64
  real root, exact $\mathbb{Z}[S]$ side bridge, Krawczyk, and geometry; queue a ~70
  CPU-s Linux/GCC replay of `n240/verify.py` in `unfinished_confirmations` to raise to
  `V3/C2` (or clean- room port for `V3/C3`).
- **$n = 206$ and $n = 292$ (`#1243`):** Register at **`V3/C2`** (complete deterministic
  source replay of `n206-292/verify.py` + clean-room confirmation of every component)
  once `#1243`’s parent packings land (or as `subject: configuration` entries
  referencing `#1243`).

## What This Review Does Not Establish

This review does not independently re-implement the multivariate contact-to-angular
elimination step (`n206-292/verify.py` was replayed from source; `n240/norm.cpp` was
audited only), does not verify pose correspondence of $n = 206$ and $n = 292$ against
unregistered `#1243` raw candidate files over the network, and establishes no lower
bound, unrestricted local minimality, or global optimality.

## Independence and Disclosure

- **Clean-room boundary:** `cleanroom_poly_galois.py`, `cleanroom_geometry.py`,
  `cleanroom_controls.py`, `cleanroom_selftest.py`, and `cleanroom_run_all.py` were
  written, self-tested, executed, and frozen (`40a060815d`) strictly from mathematical
  definitions, READMEs, and raw JSON data schemas before reading any author `.py` or
  `.cpp` code. Author code audit and fast replays (`polynomial.py`, `n206-292/verify.py`)
  ran only after Commit 3 froze the blind findings.
- **Authorship overlap:** This reviewer belongs to the Gemini system family; the
  submission credits OpenAI’s GPT 6.3 Astra / OpenAI assistance
  (`overlaps_producer: none`).
- **Trust boundary:** CPython 3.14.7, `python-flint 0.9.0` (FLINT/Arb), `gmpy2 2.3.2`,
  `mpmath 1.3.0` (`mpmath.iv`), `numpy 2.5.5` (proposer only), and `PyYAML 6.0.4`. This
  is an exact computational verification, not a proof-assistant formalization or human
  oversight record.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
