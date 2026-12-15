---
title: "Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and S_d Galois Certificates for n = 71, 273, 304, and 308 (#1248)"
date: 2026-12-14
status: accepted
reviewer: Gemini family, strong sub-agent tier, medium reasoning
reviewer_kind: ai
relation: project
kind: adversarial
verdict: accepted
scope: Exact primitive irreducible minimal side polynomials, full symmetric Galois groups S_d, high-precision root isolation, and zero-tolerance contact-system packings for n = 71 (deg 13,708, Schadt / #1127), n = 273 (deg 8,544, T-353 / #1135), n = 304 (deg 26,910, T-273 / #1223), and n = 308 (deg 11,576, earlier layout T-354 / #1135, not #1243) in issue #1248
---
# Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and $S_d$ Galois Certificates for $n = 71, 273, 304$, and $308$ (#1248)

- **Date:** 14 December 2026
- **Reviewer:** Gemini family, strong sub-agent tier, medium reasoning (blind Stage 4
  review; not a human oversight record)
- **Subject:** GitHub issue [#1248](https://github.com/jlevy/squares/issues/1248)
  (*Exact polynomials for the sides of the 71, 273, 304 and 308 packings*, Joost de
  Winter, 14 December 2026), backed by `JoostdeWinter/square-packing` commit
  `6c6d0e4d48a3622b5ea145673d4ff31032bf1574` and two archives:
  - `attachments/Squaremath-Polynomials-71-273-304.zip` (67,631,812 bytes; SHA-256
    `99e2e65e91b8892ab5900430f2fc1a103782cc7c0c9f6ebcbdd532556b9d645e`)
  - `attachments/Squaremath-Polynomials-308.zip` (56,400,246 bytes; SHA-256
    `4c5246960944feb52ee2695db70e524270403c9045cb172b615f94aab1aef46e`)
- **Reviewed at:** `main` commit `30d54c2f91`; upstream pin
  `6c6d0e4d48a3622b5ea145673d4ff31032bf1574`.
- **Verdict:** **accepted at `C1` (`kind: exact-side`, significance `S3`)** with no
  blocking mathematical defects and a clearly delineated epistemic boundary (F-1).
  Across all three stored integer polynomials ($n = 71$, degree 13,708; $n = 273$,
  degree 8,544; $n = 308$, degree 11,576), our blind clean-room suite independently
  decided primitivity, degree, positive leading sign (including $n = 71$’s exact
  factored leading coefficient), irreducibility over $\mathbb{Q}$, full symmetric Galois
  group $S_d$ on **both** author primes and disjoint fresh clean-room primes, identical
  side/angular Frobenius degree multisets ($n = 273, 308$), unique simple root isolation
  in the 28,800–41,600-decimal cells, Krawczyk unique contact zeros, full zero-tolerance
  geometry (all $4n$ walls and all $\binom{n}{2}$ pairs), and bijective $D_4$ pose
  identity against `main`’s standing witnesses (`n-071`, `T-353`, `T-354`). For
  $n = 304$ (degree 26,910, shipped as a compact formula without an expanded integer
  `.bin`), our clean-room suite independently decided the 47-equation Krawczyk zero, all
  1,216 walls and 46,056 pairs, $D_4$ identity vs `T-273`, the exact 7-variable
  $X$-elimination identity in `reduced304.json`/`Xnew.json`, the exact mod-`469762049`
  residue agreement with `example-38-over-5.txt` (`12744203`), and deterministic Rabin
  irreducibility of the degree-26,792 cofactor mod `469762049`. Crucially, **$n = 308$
  characterizes Evan Daniel’s earlier `T-354` (`#1135`) layout (`17.995554…`), NOT
  `#1243`’s newer smaller packing (`17.993415893337`, $2.14 \times
  10^{-3}$ smaller)** (F-2). Upstream multi-modular C++/GMP elimination bridges and
  global real-root counts at these four huge degrees require a funded Linux x86-64
  GCC/GMP/AVX2 validation replay (~1–1.5 CPU-hours total) to raise from `C1` to `V3/C2`.
- **Code and receipts:** Clean-room plans, checkers, controls, and frozen JSON receipts
  are retained in
  [`packing/resources/web/de-winter-1247-1248-review-2026-12-14/`](../../../packing/resources/web/de-winter-1247-1248-review-2026-12-14/README.md).

## Summary for the Author

Thank you for this remarkable set of high-degree exact certificates.
Our blind clean-room checks independently confirmed every stored polynomial, Galois
group (using fresh disjoint primes alongside yours), high-precision root isolation cell,
Krawczyk contact solution, zero-tolerance packing geometry, and $D_4$ pose match against
the standing house witnesses on `main` (`n-071`, `T-353`, `T-273`, `T-354`), with zero
errors and 12/12 negative controls rejected.
We especially appreciated the transparent disclosure in `n308-earlier/README.md` that
the degree-11,576 polynomial applies to Evan Daniel’s earlier `#1135` (`T-354`)
arrangement rather than his newer `#1243` packing.

Four non-blocking items are noted below:

1. **Full elimination and global root-count replay queued for Linux x86-64 (F-1):** The
   upstream multi-modular C++/GMP elimination stages (`n71/norm.cpp`,
   `n273/{stage1,stage2,push}.cpp`, `n304/{z,bi,side}.cpp`,
   `n308-earlier/{bivar,push}.cpp`) and the four global real-root counts were audited
   and priced (~1–1.5 CPU-hours total on Linux x86-64 with GCC, GMP, and AVX2) rather
   than replayed in this macOS ARM64 review lane.
2. **Historical `n = 308` configuration vs `#1243` (F-2):** Verified quantitatively via
   control `C12` ($W^*_{308} - 17.993415893337 = +2.138154 \times 10^{-3}$;
   $r_{\text{T-354}} - W^*_{308} = 1.7996 \times 10^{-19}$). The records lane should
   track it as `subject: configuration` for `T-354` so it remains accurate once `#1243`
   supersedes `T-354` as the `n = 308` house.
3. **C++ portability (`#include <bits/stdc++.h>` and AVX2, F-3):** Eight `.cpp` files in
   `#1248` use the non-standard GCC header `<bits/stdc++.h>` (failing under Apple Clang,
   whereas `n273/crt.cpp` and `n304/crt.cpp` already use clean standard C++17 headers),
   and `n71/norm.cpp` + `n71/modular.py:54` require x86-64 `-mavx2` (`<immintrin.h>`).
4. **Custody and OR-18 (F-4, F-5):** Commit `6c6d0e4d` did not append the two ZIPs
   (118.29 MiB combined) to upstream `attachments/SHA256SUMS`, and `centered304.bin`
   lives in a separate unbundled expansion (`Squaremath-Polynomial-304.zip`). All
   internal `SHA256SUMS` manifests inside both shipped ZIPs pass byte for byte.

## Claims and Provenance

| Case | Reference layout on `main` | Degree | Height (bits / digits) | Claimed real root | Attained side $W^*$ (first 30 decimals) | Standing house relation |
| --- | --- | ---: | --- | --- | --- | --- |
| $n = 71$ | Thomas Schadt (`n-071`, `#1127`) | 13,708 | 28,550 / 8,595 (in $T - 6$); 42,011 ordinary | 101 of 148 | `8.944071557570315506565203868717…` | Matches `n-071` (`#1127` exact system, 2 rattlers) |
| $n = 273$ | `T-353` (Evan Daniel, `#1135`) | 8,544 | 33,889 / 10,202 | 25 of 102 | `16.978119363430111979727269660340…` | $1.6978119363 \times 10^{-19}$ below `T-353` |
| $n = 304$ | `T-273` (Evan Daniel; `#1223` exact) | 26,910 | 110,598 ordinary (unexpanded in ZIP) | 220 of 262 | `17.920944093340242061018812711569…` | Matches `T-273` (`#1223` exact system) |
| $n = 308$ | `T-354` (Evan Daniel, `#1135`, earlier) | 11,576 | 47,731 / 14,369 | 286 of 436 | `17.995554047368946460901150304503…` | $1.7995554047 \times 10^{-19}$ below `T-354`; **$+2.138 \times 10^{-3}$ above `#1243`** |

Provenance and custody checks:

- Commit `6c6d0e4d48a3622b5ea145673d4ff31032bf1574` (14 December 2026, authored by Joost
  de Winter) adds `Squaremath-Polynomials-71-273-304.zip` (67,631,812 bytes, SHA-256
  `99e2e65e91b8892ab5900430f2fc1a103782cc7c0c9f6ebcbdd532556b9d645e`) and
  `Squaremath-Polynomials-308.zip` (56,400,246 bytes, SHA-256
  `4c5246960944feb52ee2695db70e524270403c9045cb172b615f94aab1aef46e`).
- Every internal member of both ZIPs passes its `SHA256SUMS` manifest (root and per-case
  directories `n71/`, `n273/`, `n304/`, `n308-earlier/`).
- Upstream root `LICENSE` and all four inner `LICENSE` files are MIT
  (`Copyright (c) 2026 Joost de Winter`), with zero non-MIT third-party material
  bundled.
- Issue `#1248` credits GPT 6.3 Astra, READMEs credit OpenAI assistance, and commit
  `6c6d0e4d` carries no conflicting trailer.
  All 64 author `.py` files pass Python 3.14 `py_compile -W error::SyntaxWarning` with
  zero warnings.

## What This Review Independently Decided

All clean-room checks ran from frozen commit `9de34f4bf5` (plus the compiled-C
`flint.fmpq_mpoly` acceleration in `cleanroom_geometry.py` for `n = 71`, frozen in
commit `40a060815d` before inspecting any author `.py` or `.cpp` file).

### 1. Minimal Polynomials, High-Precision Root Isolation, and $S_d$ Galois Groups

| Case | Deg | Content | Author $S_d$ primes | Fresh disjoint clean-room $S_d$ primes | Isolated prime cycle (fresh) | Root isolation cell (`arb_poly`) |
| --- | ---: | ---: | --- | --- | --- | --- |
| $n = 71$ (`centered71.bin`, $T - 6$) | 13,708 | 1 | `638648321, 639778817` | `100019, 100043, 100049, 100057, 100069, 100103, 100109` | `12,973` (`p=100049`), `10,069` (`p=100043`), `2` (`p=100019`) | **certified** (37,600 dp, 181,105 bits, 35.3 s) |
| $n = 273$ (`polynomial273.bin`) | 8,544 | 1 | `469762049, 636977153, 635437057` | `100019, 100043, 100049, 100057, 100069` | `8,387` (`p=100057`, $> d/2$) | **certified** (28,800 dp, 165,686 bits, 7.2 s) |
| $n = 308$ (`polynomial308.bin`) | 11,576 | 1 | `636272641, 636239873` | `100019, 100043, 100049, 100057, 100069` | `577` (`p=100069`), `439` (`p=100057`), `103` (`p=100043`) | **certified** (41,600 dp, 235,607 bits, 16.7 s) |
| $n = 304$ (`side304-mod-469762049.txt`) | 26,910 | mod $p$ | `469762049` (verified), `1004535809`, `167772161` (`group.json`) | Deterministic Rabin test on deg-26,792 cofactor mod `469762049` | `53` (`p=469762049`, verified), `503` (`group.json`) | Unexpanded in ZIP (see F-1) |

- **Exact leading coefficient at $n = 71$:** `centered71.bin`’s leading coefficient
  equals
  $2^{748} \cdot 3^5 \cdot 5^{26} \cdot 7^4 \cdot 11 \cdot 17 \cdot 31^4 \cdot 41^4$
  identically (`leading_coeff_exact_check: true`), matching `n71/README.md`.
- **Irreducibility, primitivity, and $S_d$:** For $n = 71$, $273$, and $308$, both the
  author prime sets and our disjoint fresh prime sets above `100019` intersect to
  subset- sum bitset $\{0, d\}$, exclude every proper divisor $b \mid d$ via the
  block-orbit necessary condition (10 proper divisors for 13,708; 22 for 8,544; 6 for
  11,576), exhibit an isolated prime cycle $\ell \le d - 3$, and contain an odd
  Frobenius permutation, forcing $G = S_d$ by Dedekind’s and Jordan’s theorems.
- **Side/angular field agreement ($n = 273, 308$):** `angular273.bin` (deg 8,544, height
  7,618 bits, primitive) and `angular308.bin` (deg 11,576, height 8,382 bits, primitive)
  matched the irreducible factor-degree multisets of `polynomial273.bin` and
  `polynomial308.bin` identically at every author prime and every tested fresh prime.
- **Modular verification and algebraic bridge at $n = 304$:**
  - `side304-mod-469762049.txt` (descending mod `469762049`, exact degree 26,910,
    square- free) factored cleanly via small-degree DDF into `[3, 12, 50, 53]` (matching
    `small-factors.txt`), and our clean-room deterministic Rabin irreducibility test
    ($x^{p^m} \equiv x \pmod g$ and $\gcd(g, x^{p^{m/q}} - x) = 1$ for $q \in \{2, 17,
    197\}$ via `flint.nmod_poly.compose_mod`) certified the degree-**26,792** cofactor
    irreducible over $\mathbb{F}_{469762049}$, reproducing `[3, 12, 50, 53, 26792]`.
  - Evaluating `side304-mod-469762049.txt` at $L = 38/5$ and scaling by $5^{26910}$
    yielded **`12744203`**, matching `example-38-over-5.txt` (222,008-bit integer)
    modulo `469762049` to the exact residue.
  - Exact 7-variable sparse polynomial arithmetic over $\mathbb{Z}[A, B, C, D, E, F, X]$
    verified the $X$-elimination identity $2R = (D - D^5)W + A(A^2 + 1)(N - B_0 X)$
    between `reduced304.json` and `Xnew.json` coefficient by coefficient
    (`x_bridge_identity_exact: true`).
  - Abstract group certification on `group.json` excluded all 46 proper divisors of
    26,910 and certified $S_{26910}$ conditional on the reductions at `1004535809` and
    `167772161`.

### 2. Contact-System Krawczyk Certification, Zero-Tolerance Geometry, and Pose Identity

| Case | Contact system | Krawczyk max radius | Walls: strict / zero / fail | Pairs: strict / zero / fail | Min strict pair margin | $D_4$ pose match vs `main` witness |
| --- | --- | --- | --- | --- | --- | --- |
| $n = 71$ | `system.json` (5 vars, `fmpq_mpoly`) | $7.19 \times 10^{-177}$ | 254 / 30 / 0 (of 284) | 2,315 / 170 / 0 (of 2,485) | $1.90 \times 10^{-5}$ | `n-071.yaml`: `d4_op=0`, bijective (2 rattlers moved $1.41 \times 10^{-4}$) |
| $n = 273$ | `packing273.json` (26 centered vars) | $9.20 \times 10^{-178}$ | 1,031 / 61 / 0 (of 1,092) | 36,458 / 670 / 0 (of 37,128) | $6.16 \times 10^{-4}$ | `n-273.yaml` (`T-353`): `d4_op=0`, max move $2.51 \times 10^{-15}$, max turn $1.42 \times 10^{-14\,\circ}$ |
| $n = 304$ | `n304.json` (47 vars) | $3.18 \times 10^{-177}$ | 1,163 / 53 / 0 (of 1,216) | 45,400 / 656 / 0 (of 46,056) | $1.24 \times 10^{-94}$ | `n-304.yaml` (`T-273`): `d4_op=0`, max move $5.02 \times 10^{-15}$, max turn $1.08 \times 10^{-19\,\circ}$ |
| $n = 308$ | `packing308.json` (26 centered vars) | $1.06 \times 10^{-177}$ | 1,164 / 68 / 0 (of 1,232) | 46,360 / 918 / 0 (of 47,278) | $3.13 \times 10^{-4}$ | `n-308.yaml` (`T-354`): `d4_op=0`, max move $2.51 \times 10^{-15}$, max turn $1.42 \times 10^{-14\,\circ}$ |

For $n = 71$, compiled-C `flint.fmpq_mpoly` exact rational-function arithmetic decided
every one of the 30 touching walls and 170 touching pairs in
$\mathbb{Q}(t_0, \ldots, t_4)$ (either identically zero or divisible by one of the five
defining relations) with zero unresolved margins.
Post-freeze replay of the author’s `polynomial.py 71 check`, `polynomial.py 273 check`,
and `polynomial.py 308 check` all printed `PASS`.

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F-1 | major (record) | Upstream elimination bridges & global root counts (`n71`, `n273`, `n304`, `n308-earlier`) | **Full polynomial attainment stands at `C1` pending Linux/GCC+GMP replay.** This review deterministically decided every stored polynomial’s primitivity, irreducibility, fresh-prime $S_d$ Galois group, high-precision root isolation, Krawczyk zero, full zero-tolerance geometry, and $D_4$ pose identity (plus $n = 304$’s mod-`469762049` Rabin irreducibility, `38/5` residue, and 7-variable $X$-bridge). Upstream multi-modular C++ elimination bridges (~45 CPU-min for `n273`, ~11–20 CPU-min for `n308-earlier`, several CPU-min for `n71` with AVX2, ~5.5–30 CPU-min for `n304` `formula` + `group`/`full`) and the four global real-root counts (`101/148`, `25/102`, `220/262`, `286/436`) were not replayed within this macOS ARM64 review lane’s budget. Queue a ~1–1.5 CPU-hour Linux x86-64 validation bead to raise to `V3/C2`. |
| F-2 | major (record) | `n308-earlier/` vs `#1243` | **`n = 308` characterizes `T-354` (`#1135`), NOT `#1243`’s new packing.** Control `C12` confirmed $W^*_{308} = 17.995554047368946460\ldots$ sits $1.80 \times 10^{-19}$ below `T-354` and $2.138 \times 10^{-3}$ **above** `#1243`’s new `17.993415893337` bound. `n308-earlier/README.md` discloses this transparently. Register in `exact-side-register.json` as `subject: configuration` pointing to `T-354` (paralleling `T-193` at $n = 292$) so it stays accurate after `#1243` moves the `n = 308` house. |
| F-3 | minor (author) | `n71/norm.cpp:2-3`, `n71/modular.py:54`, `n273/{stage1,stage2,push}.cpp:1`, `n304/{bi,side,z}.cpp:1`, `n308-earlier/{bivar,push}.cpp:1` | **GCC-only `<bits/stdc++.h>` and x86-64 AVX2 requirement.** Eight `.cpp` files include non-standard `<bits/stdc++.h>` (failing under Apple Clang, unlike `n273/crt.cpp` and `n304/crt.cpp`), and `n71/norm.cpp` requires `-mavx2` (`<immintrin.h>`). Replacing `<bits/stdc++.h>` with standard C++17 headers and adding a portable scalar fallback in `n71/norm.cpp` would enable macOS/ARM64 replay. |
| F-4 | minor (author) | `upstream/attachments/SHA256SUMS`, `n304/README.md` | **Top-level `attachments/SHA256SUMS` omission and unbundled `centered304.bin`.** Commit `6c6d0e4d` did not add either ZIP to `attachments/SHA256SUMS`, and `polynomial.py 304 check` references a separate `Squaremath-Polynomial-304/centered304.bin` not present in the repo. All internal `SHA256SUMS` manifests inside both shipped ZIPs pass 100%. |
| F-5 | note (retention) | OR-18 & licensing | The two ZIPs total **118.29 MiB** compressed (64.50 MiB + 53.79 MiB; `polynomial308.bin` alone is 50.3 MB). Per OR-18, never commit the ZIPs or `.bin` files to Git; pin by upstream commit `6c6d0e4d` and SHA-256 (or hosted data release). Licensing is clean MIT throughout. |

## Questions for the Author

1. Would you consider replacing `#include <bits/stdc++.h>` across the eight `.cpp` files
   with standard C++17 headers (matching `crt.cpp`) and adding a scalar fallback beside
   AVX2 in `n71/norm.cpp` so verification runs on ARM64 / Clang as well as x86-64 GCC?
2. Is `Squaremath-Polynomial-304.zip` (`centered304.bin`) hosted at a permanent URL with
   a SHA-256 digest that our records lane can pin alongside `6c6d0e4d`?
3. Would you append both `#1248` ZIPs to upstream `attachments/SHA256SUMS`?

## Proposed Record Changes

For the records lane (this review edits no frontier or register files):

- Register `#1248` as **`kind: exact-side`**, significance **`S3`**, standing at
  **`C1`** on the full polynomial-attainment claims across $n = 71, 273, 304, 308$ while
  citing this review’s clean-room component receipts (polynomial, fresh-prime $S_d$,
  high-precision root isolation, Krawczyk, zero-tolerance geometry, and $D_4$ pose
  identity) on `n-071.md`, `n-273.md`, `n-304.md`, and `n-308.md`.
- Queue a Linux x86-64 GCC+GMP+AVX2 validation bead in `unfinished_confirmations`
  (priced at ~1–1.5 CPU-hours across all four counts) to replay the upstream elimination
  bridges and global real-root counts (`V3/C2`).
- In `exact-side-register.json`: update $n = 71$ (Schadt / `#1127`, degree 13,708,
  $S_{13708}$, replacing the earlier degree upper bound 41,984), add $n = 273$ (`T-353`,
  degree 8,544, $S_{8544}$), add $n = 304$ (`T-273` / `#1223`, degree 26,910,
  $S_{26910}$, replacing the earlier degree upper bound 121,776), and add $n = 308$
  explicitly as `subject: configuration` referencing **`T-354` (`#1135`)** (not
  `#1243`).

## What This Review Does Not Establish

This review does not replay the multi-modular C++/GMP elimination resultants from the
contact systems to `centered71.bin`, `angular273.bin`/`polynomial273.bin`,
`angular308.bin`/`polynomial308.bin`, or $Q_{304}(C)$ at primes other than `469762049`;
it does not replay the global real-root counts (`101/148`, `25/102`, `220/262`,
`286/436`) or $n = 304$’s 156-disk isolation proof; and it establishes no lower bound,
unrestricted local minimality, or global optimality.

## Independence and Disclosure

- **Clean-room boundary:** All five clean-room programs (`cleanroom_poly_galois.py`,
  `cleanroom_geometry.py`, `cleanroom_controls.py`, `cleanroom_selftest.py`,
  `cleanroom_run_all.py`) were designed, self-tested, executed, and frozen
  (`40a060815d`) strictly from mathematical definitions, READMEs/`PROOF.md`, and raw
  JSON/binary data schemas before inspecting any author `.py` or `.cpp` code.
- **Authorship overlap:** This reviewer belongs to the Gemini system family; upstream
  credits OpenAI’s GPT 6.3 Astra / OpenAI assistance (`overlaps_producer: none`).
- **Trust boundary:** CPython 3.14.7, `python-flint 0.9.0` (FLINT/Arb including
  `fmpq_mpoly`, `nmod_poly`, `arb_poly`), `gmpy2 2.3.2`, `mpmath 1.3.0` (`mpmath.iv`),
  `numpy 2.5.5` (proposer only), and `PyYAML 6.0.4`. This is an exact computational
  verification, not a proof-assistant formalization or human oversight record.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
