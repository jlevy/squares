---
title: "Stage 4 Review: Joost de Winter’s Exact Degree-480 Minimal Side Polynomial and S_480 Galois Certificate for n = 227 (T-225, #1127 Follow-Up)"
date: 2026-12-08
status: accepted
reviewer: Gemini family, blind clean-room Stage 4 review sub-agent
reviewer_kind: ai
relation: project
kind: adversarial
verdict: accepted
scope: Exact primitive irreducible degree-480 minimal side polynomial P_227(W), global real-root index (33rd of 50), symmetric Galois group S_480, side-field coordinate equality Q(x,y,z) = Q(W), and full zero-tolerance geometry (227 squares, 908 wall inequalities, 25,651 pairs) for the registered T-225 packing (n = 227) in issue #1127 comment 7530091215
---
# Stage 4 Review: Joost de Winter’s Exact Degree-480 Minimal Side Polynomial and $S_{480}$ Galois Certificate for $n = 227$ (`T-225`, #1127 Follow-Up)

- **Date:** 8 December 2026
- **Reviewer:** Gemini family (AI review), blind clean-room Stage 4 review sub-agent.
  This review is not a human oversight record.
- **Subject:** GitHub issue [#1127](https://github.com/jlevy/squares/issues/1127)
  follow-up comment
  [#7530091215](https://github.com/jlevy/squares/issues/1127#issuecomment-7530091215)
  (Joost de Winter, 8 December 2026), backed by `JoostdeWinter/square-packing` commit
  `ea30ecbcba55d850a79e73ada272201b958922dc` and archive
  `attachments/exact-227-polynomial.zip` (193,286 bytes compressed / 541,183 bytes
  unpacked across 21 files; SHA-256
  `cb1b45685b2be1baaa7646089b7857b5d639ee928acacb8cc532577135145100`).
- **Reviewed at:** `main` commit `0e29dfc6d7760c4d25e23c0514f65238605860dc`; upstream
  pin `ea30ecbcba55d850a79e73ada272201b958922dc`.
- **Verdict:** **accepted (`V3/C3`, `S3`) with minor custody/attribution notes (F-1,
  F-2).** Every load-bearing step linking the exact degree-480 minimal polynomial
  $P_{227}(W)$ through the 3-variable contact system $(F_0, F_1, F_2)$, exact
  $z$-elimination to plane curves $T(x, y)$ and $H(x, y)$, the exact integer
  $x$-resultant $\operatorname{Res}_x(T, H)(y)$ (degree 1,596, reconstructed
  deterministically via Hadamard–Cauchy + NTT + CRT across 43 60-bit primes), the exact
  side bridge $P_y(y) \mid D(y)^{480} P_{227}(N(y)/D(y))$, coordinate-field equality
  $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$, irreducibility, global real-root
  ordinal (33rd of 50), full symmetric Galois group $S_{480}$, and all 908 wall
  inequalities and 25,651 pair inequalities is decided deterministically here by
  clean-room Python 3.14 re-implementation with zero Monte Carlo steps and zero sampled
  elimination bridges.
  All 12 predeclared adversarial negative controls were rejected.
  No finding is blocking.

## Claims and Provenance

This follow-up resolves the open univariate minimal polynomial left unresolved by
`T-363` (issue #1127 Part 1, reviewed in
[`review-2026-12-06-de-winter-1127-exact-11.md`](review-2026-12-06-de-winter-1127-exact-11.md))
for the already-registered `T-225` 227-square packing (found by Joost de Winter, refined
by Francisco Couzo in #672, regularized by Evan Daniel for `T-225`). It claims neither a
new layout nor global optimality.

| Quantity | Value |
| --- | --- |
| Standing house | `T-225` (`7781812826162574542396221861851/500000000000000000000000000000`) |
| Minimal polynomial degree | 480 (primitive, content 1, max coefficient 616 digits) |
| Global real-root ordinal | 33rd of 50 real roots, isolated in $(249/16, 997/64)$ |
| Galois group over $\mathbb{Q}$ | $S_{480}$ (non-solvable; side not expressible by radicals) |
| Attained algebraic side $W^*$ | `15.563625652325149084636807467177986214563930598561062461166309874…` |
| Raw gap below `T-225` ($r_{\text{house}} - W^*$) | $1.5563625652401378544 \times 10^{-19}$ |
| Uniformly contracted rebox gap ($r_{\text{tight}} - W^*$) | $1.4334983720485373843 \times 10^{-34}$ (first contact: witness IDs `(170, 181)`) |
| $D_4$ pose match against `T-225` | 1:1 identity (`exact_index_match = true`); non-free max move $3.08 \times 10^{-18}$, max turn $3.87 \times 10^{-34\,\circ}$ |

Custody and provenance checks:

- Upstream commit `ea30ecbcba55d850a79e73ada272201b958922dc` exists in
  `JoostdeWinter/square-packing` and yields `attachments/exact-227-polynomial.zip`
  (193,286 bytes, SHA-256
  `cb1b45685b2be1baaa7646089b7857b5d639ee928acacb8cc532577135145100`). Note that the
  commit did not update upstream `attachments/SHA256SUMS` or `attachments/README.md`
  (F-1).
- All 21 inner members pass `shasum -a 256 -c SHA256SUMS` byte for byte.
- Decompressed `source-rational-pose.yaml.gz` has SHA-256
  `d4d26167cdb854fab9fd21fb265a368655ed1f30c2ff80a39d06873bbfae2d07`, matching
  `packing/witnesses/known-best/n-227.yaml` on `main`
  (`0e29dfc6d7760c4d25e23c0514f65238605860dc`), the pinned revision
  `da68599e606044f77396d2b26534a6d213e749e5`, and `comparison.json`’s `witness_sha256`
  byte for byte.
- Upstream root `LICENSE` is MIT (`Copyright (c) 2026 Joost de Winter`), and inner
  `Evan-Daniel-MIT.txt` is MIT (`Copyright (c) 2026 Evan Daniel`). No copyleft or
  third-party non-MIT material appears in the archive.

## What This Review Independently Decided

`verify_1127_n227_cleanroom.py` (SHA-256
`8ffa9a9f6b8a95837dff2391387b938178e1b7fc1a18abf1f9422b483f258781`) was written and
executed strictly from the archive `README.md`, raw JSON data schemas, and mathematical
definitions before reading any producer Python script or `replay.log`, using CPython
3.14.7 (`packing/.venv/bin/python3`) with `gmpy2 2.3.1`, `mpmath 1.3.0`, `numpy 2.5.2`,
and `sympy 1.14.0` (no `python-flint`, zero imports from `sqpack` or `devtools`). Six
pre-flight synthetic self-tests (Kronecker multiplication and exact division, global
Möbius–Descartes root isolation, finite-field DDF on $x^5 - x - 1$, radix-2 NTT
round-trip, Euclidean resultant vs Gaussian Sylvester determinant including zero-leading
fallback, and Barrett reduction) passed before reading archive data.

### 1. Minimal Polynomials, Real-Root Ordinal, and $S_{480}$ Galois Group

Both `n227-side.json` ($P_W(W)$, degree 480, height 616 digits) and `n227-angle.json`
($P_y(y)$, degree 480, height 197 digits) were certified primitive ($\gcd = 1$) and
square-free (unramified mod $p$):

| Polynomial | Degree | Height (digits) | Content | Exact real roots | Verified index | Author $S_{480}$ primes | Fresh clean-room $S_{480}$ primes |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `n227-side` ($P_W$) | 480 | 616 | 1 | 50 | 33 | `1009, 1013, 1019` (odd), `1031`, `1303` (409-cycle) | `2027, 2069`, `2081` (odd), `2089` (293-cycle) |
| `n227-angle` ($P_y$) | 480 | 197 | 1 | unique in box | — | `1009, 1013, 1019` (odd), `1031`, `1303` (409-cycle) | `2027, 2069`, `2081` (odd), `2089` (293-cycle) |

- **Exact global real-root enumeration (75.7 s):** An exact integer triangle-inequality
  bound $B = 16384$ (seeded by Fujiwara’s estimate and certified via
  $\lvert a_{480}\rvert B^{480} > \sum_{k < 480} \lvert a_k\rvert B^k$) combined with
  exact binary-splitting Möbius–Descartes subdivision in $\mathbb{Z}[W]$ (`gmpy2`)
  globally isolated all **50** real roots of $P_W(W)$ and certified every complementary
  gap root-free (sign variation 0). All 50 intervals in `real-side.json` were verified
  disjoint, ordered, opposite-sign, and enclosing the corresponding globally isolated
  roots. Safeguarded high-precision Newton proposal plus exact integer sign evaluation
  refined the 33rd real root $W^*$ to width $\le 2 \times 10^{-260}$ strictly inside
  $(249/16, 997/64)$ and strictly inside `n227-side.json`’s `center ± 1e-143`. Order-4
  centered Taylor enclosures in `mpmath.iv` (`dps = 1800`, avoiding naive Horner
  cancellation on the 616-digit degree-480 derivative) proved $P_W'(W) \neq 0$ across
  the entire `n227-side.json` box and $P_y'(y) \neq 0$ across the entire
  `n227-angle.json` box.
- **Irreducibility and $G = S_{480}$:** Using clean-room Barrett-reduced Frobenius
  matrices over $\mathbb{F}_p[x]$ (with explicit `int64` overflow guards), every witness
  prime $p$ was verified prime, not dividing the leading coefficient, and square-free
  ($\gcd_{\mathbb{F}_p}(P, P') = 1$). Both the author’s prime set
  (`1009, 1013, 1019, 1031, 1303`) and our disjoint fresh clean-room set
  (`2027, 2069, 2081, 2089`) intersect to subset-sum bitset $\{0, 480\}$, proving
  irreducibility over $\mathbb{Q}$ and transitivity of $G \le S_{480}$. On the fresh
  set, `p = 2089` factors into degrees `[2, 3, 11, 85, 86, 293]`, giving a prime
  $293$-cycle ($240 < 293 \le 477$) upon raising to $\operatorname{lcm}(2, 3, 11, 85,
  86)$ (analogous to the author’s 409-cycle at `p = 1303`). Transitivity plus a prime
  cycle $> d/2$ forces primitivity; Jordan’s theorem implies $A_{480} \le G$; and the
  verified odd Frobenius permutation at `p = 2081` (degrees `[2, 13, 66, 108, 291]`,
  parity $(480 - 5) \equiv 1 \pmod 2$; author witness `p = 1009`) forces $G = S_{480}$.
  Both $P_W$ and $P_y$ produced identical irreducible factor-degree multisets at all 9
  tested unramified primes.

### 2. Krawczyk Certification and Full Zero-Tolerance Geometry

At `mpmath.iv` working precision `dps = 260` (~860 bits), the 3×3 outward-rounded
Krawczyk operator on `coordinates.json`’s contact system $(F_0, F_1, F_2)$ at `t` with
input radius $10^{-145}$ certified strict interior containment $K(B) \subset
\operatorname{int}(B)$ with contraction factor $\|I - Y J(B)\|_\infty = 4.73 \times
10^{-141} < 1$ and contracted max radius **$4.02 \times 10^{-186}$**, proving a unique
simple zero $(x^*, y^*, z^*) \in K(B)$. The certified $y$-interval lies strictly inside
`n227-angle.json`’s box (overlapping our refined root of $P_y$), and the side rational
function $W(y) = (10y^2 + 28y - 16)/(y^2 + 2y - 1)$ has denominator strictly excluding
zero on $K(B)$ and encloses $W^*$ to width $1.19 \times 10^{-258}$ strictly inside
`n227-side.json`’s box and overlapping our refined 33rd root of $P_W$.

Full zero-tolerance geometry verification (no distance filter, 133.0 s):

| Check | Total | Strict interval | Identically zero in $\mathbb{Q}(x,y,z)$ | Divisible by $F_k$ | Failures | Min strict margin |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Unit orientations ($\cos^2 + \sin^2 = 1$) | 6 distinct | 6 ($1 + u^2 > 0$) | 6 | 0 | 0 | — |
| Wall inequalities ($4n$) | 908 | 851 | 57 | 0 | 0 | $1.000 \times 10^{-4}$ |
| Unordered pairs ($\binom{n}{2}$) | 25,651 | 24,945 coord + 33 edge | 671 | 2 | 0 | $1.000 \times 10^{-8}$ |

Every rational coordinate denominator across all 227 squares strictly excludes zero on
$K(B)$, and all 57 touching walls and 673 touching pairs (671 identically zero in
$\mathbb{Q}(x, y, z)$ plus 2 divisible by the defining contact equations) are decided
algebraically with zero unresolved margins and zero failures.

### 3. 100% Deterministic Algebraic Bridge and Coordinate-Field Equality

Unlike `#1128` ($n = 83, 84, 86$), where upstream elimination resultants remained
sampled in pure Python, every elimination step for $n = 227$ was replayed **100%
deterministically** in clean-room Python 3.14 without `python-flint`:

1. **Exact $z$-elimination in $\mathbb{Z}[x, y, z]$ (4.84 s):** Pseudo-dividing $F_0$
   (degrees $(6, 6, 4)$) and $F_2$ (degrees $(7, 14, 5)$) by $F_1$ (degrees $(2, 8, 2)$)
   in $z$ produced linear remainders $R = R_1(x, y) z + R_0(x, y)$ and
   $S = S_1(x, y) z + S_0(x, y)$ after removing $xy$-contents $g_0, g_2$, with exact
   identities $\operatorname{lc}_z(F_1)^3 F_0 = Q_0 F_1 + g_0 R$ and
   $\operatorname{lc}_z(F_1)^4 F_2 = Q_2 F_1 + g_2 S$ verified coefficient by
   coefficient. Outward-rounded `mpmath.iv` certified that $\operatorname{lc}_z(F_1)$,
   $g_0$, $g_2$, and $R_1$ all strictly exclude zero on $K(B)$. Eliminating $z$ gave
   $T_{\text{raw}} = \operatorname{Res}_z(F_1, R)$ and
   $H_{\text{raw}} = \operatorname{Res}_z(R, S)$, whose exact factorizations
   $4 \operatorname{lc}_z(F_1)^3 T(x, y) = T_{\text{raw}}$ and
   $-2 \operatorname{lc}_z(F_1)^3 H(x, y) = H_{\text{raw}}$ were verified by exact
   multiplication, proving $T(x^*, y^*) = 0$ and $H(x^*, y^*) = 0$ for primitive plane
   curves $T(x, y)$ of bidegree $(20, 36)$ and $H(x, y)$ of bidegree $(21, 44)$.
2. **Exact integer $x$-resultant $\operatorname{Res}_x(T, H)(y) \in \mathbb{Z}[y]$
   (62.93 s NTT/CRT + 19.80 s exact division):** The Sylvester matrix in $x$ has size
   $41 \times 41$ and formal $y$-degree bound $21 \cdot 36 + 20 \cdot 44 = 1636$. Exact
   integer Hadamard–Cauchy bounding on $\lvert y\rvert = 1$ via row $\ell^1$ norms
   certified a 2,558-bit coefficient bound (matching the archive’s bound to the bit).
   Across **43** distinct 60-bit primes $p \equiv 1 \pmod{2048}$ (modulus product 2,581
   bits $> 2 B_{\text{coeff}} + 1$), clean-room radix-2 NTT ($N = 2048$) and Euclidean
   resultants (with exact $41 \times 41$ Gaussian elimination fallback on the 86
   singular-leading evaluations at $y = \pm 1$) verified all 411 upper NTT slots zero
   modulo every prime and reconstructed $\operatorname{Res}_x(T, H)(y)$ over
   $\mathbb{Z}[y]$ via balanced CRT: exact degree **1,596**, max coefficient height
   **1,686 bits** (matching `replay.log` identically).
   Exact integer multiplication verified
   $P_y(y) \cdot Q_y(y) = \operatorname{Res}_x(T, H)(y)$ ($\deg Q_y = 1116$), and
   order-4 centered Taylor evaluation (`dps = 2000`) proved
   $\lvert Q_y(y)\rvert \ge 2.21 \times 10^{102} > 0$ across the entire
   `n227-angle.json` box, deterministically proving $P_y(y^*) = 0$.
3. **Exact side bridge $P_y(y) \to P_W(W)$ and field equality
   $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$ (13.99 s):** Exact binary splitting in
   $\mathbb{Z}[y]$ built $G(y) = D(y)^{480} P_W(N(y)/D(y))$ (degree 960), and exact
   Kronecker multiplication verified $P_y(y) \cdot Q_W(y) = G(y)$ ($\deg Q_W = 480$).
   Combined with $P_y(y^*) = 0$, $D(y^*) \neq 0$, and irreducibility of both degree-480
   polynomials $P_y$ and $P_W$, this deterministically proves both $P_W(W^*) = 0$ and
   $\mathbb{Q}(W^*) = \mathbb{Q}(y^*)$. Finally, exact $\mathbb{F}_p$-rank computation
   on the $41 \times 41$ Sylvester matrix
   $\operatorname{Sylv}_x(T(\cdot, y_0), H(\cdot, y_0))$ certified rank **40** (nullity
   1. with $P_y(y_0) \equiv 0 \pmod p$ and nonzero leading $x$-coefficients at both the
      author’s witness `(p = 1013, y_0 = 762)` and a fresh clean-room prime
      `(p = 2003, y_0 = 1808)`. Because $P_y$ is primitive and irreducible over
      $\mathbb{Q}$, the nonvanishing $40 \times 40$ minor modulo $p$ cannot be divisible
      by $P_y(y)$, forcing
      $\operatorname{rank}_{\mathbb{Q}(y^*)}(\operatorname{Sylv}_x) \ge
   40$ and hence nullity $= 1$, so $\deg \gcd_{\mathbb{Q}(y^*)[x]}(T(\cdot, y^*),
   H(\cdot, y^*)) = 1$ and $x^* \in \mathbb{Q}(y^*) = \mathbb{Q}(W^*)$. Since
      $R_1(x^*, y^*) \neq 0$, $z^* = -R_0(x^*, y^*)/R_1(x^*, y^*) \in \mathbb{Q}(W^*)$,
      and all 227 square centers and rotation vectors (including the two rational free
      squares) lie in $\mathbb{Q}(W^*)$.

### 4. Adversarial Negative Controls

All **12/12** predeclared mutant/negative controls were rejected
(`cleanroom-1127-n227-receipt.json`, 321.9 s):

| Control | Mutation | Rejection result |
| --- | --- | --- |
| C01 | Non-primitive $2 P_W$ | Rejected (content $= 2 \neq 1$) |
| C02 | Reducible $(W + 1) P_W$ | Rejected by irreducibility DDF check |
| C03 | Constant-term bump $a_0 + \lfloor \lvert a_0\rvert / 10^{60}\rfloor$ | Rejected by both root isolation and exact side-bridge divisibility |
| C04 | Wrong root indices (32nd and 34th real roots) | Rejected (neither encloses $W(K(B))$) |
| C05 | Ramified prime $p = 2 \mid a_{480}$, repeated factor $(x^2+3x+5)^2$, prime set lacking Jordan cycle | All 3 rejected |
| C06 | Krawczyk center shifted by $+10^{-50}$ | Rejected by Krawczyk certification |
| C07 | Container side shrunk by $10^{-30}$ | Rejected (29 wall failures) |
| C08 | Wall-contact square 0 pushed $10^{-30}$ past right wall | Rejected (1 wall failure) |
| C09 | Contact pair `(0, 1)` pushed $10^{-30}$ inward; duplicate square `0 -> 1` | Both rejected (1 pair failure each) |
| C10 | Reversed tilt sense ($\sin\theta \mapsto -\sin\theta$ on tilted squares) | Rejected (70 pair failures) |
| C11 | Corrupted $P_y + 1$ in resultant bridge | Rejected by exact $\mathbb{Z}[y]$ division of $\operatorname{Res}_x(T, H)$ |
| C12 | Non-root $y_0 = 763 \pmod{1013}$ in Sylvester nullity check | Rejected ($P_y(y_0) \not\equiv 0$ and rank $= 41$) |

### 5. Post-Freeze Comparison Against `T-225`

After freezing `verify_1127_n227_cleanroom.py` and `cleanroom-1127-n227-receipt.json`,
`compare_1127_n227_t225.py` (0.64 s) independently verified:

- **Exact witness identity:** `source-rational-pose.yaml.gz` matches
  `packing/witnesses/known-best/n-227.yaml` byte for byte (`d4d26167…`).
- **Bijective $D_4$ correspondence:** Under the identity $D_4$ element (`d4_op = 0`),
  every square index $i \in \{0, \ldots, 226\}$ pairs 1-to-1 with witness ID $i + 1$
  (`exact_index_match = true`). Across the 225 non-free squares, max center displacement
  is **$3.0793 \times 10^{-18}$** and max angular turn is **$3.8732 \times
  10^{-34\,\circ}$**. The only larger moves are the two unconstrained rational rattler
  squares: 0-based index `57` (witness ID `58`, upright, center move `0.00025`, turn
  `0°`) and index `71` (witness ID `72`, rational half-angle tangent
  `-18103994352849062639/50000000000000000000`, center move `0.00020`, turn `0.01146°`),
  consistent with `n-227.md`’s `rigidity: not-rigid` record.
- **Exact gaps below `T-225`:** Raw gap $r_{\text{house}} - W^* = 1.5563625652401378544
  \times 10^{-19}$. Independently applying `comparison.json`’s exact rational
  contraction scale `scale` to `T-225`’s exact rational centers keeps all 25,651 pairs
  non-overlapping, makes witness IDs `(170, 181)` (0-based `(169, 180)`) the unique
  exact touching pair (margin $0$), reproduces `comparison.json`’s `tight_side`
  identically as an exact rational fraction, and leaves residual gap $r_{\text{tight}} -
  W^* = 1.4334983720485373843 \times 10^{-34}$ within `comparison.json`’s claimed
  bounds.
- **Post-freeze audit of producer scripts:** `python3 -W error::SyntaxWarning -m
  py_compile` across all extracted producer `.py` files passed cleanly with zero
  warnings. Every numerical invariant in `replay.log` (`673` symbolic pairs, resultant
  degree `1596`, `2558`-bit bound, `1686`-bit max coefficient) matched our clean-room
  receipt identically.

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F-1 | minor (author) | `upstream-repo/attachments/SHA256SUMS`, `attachments/README.md` | Commit `ea30ecbcba55d850a79e73ada272201b958922dc` added `exact-227-polynomial.zip` without updating `attachments/SHA256SUMS` or `attachments/README.md`; all 21 inner members pass the archive’s internal `SHA256SUMS`. |
| F-2 | minor (author) | Commit `ea30ecbc` vs issue comment #7530091215 | Commit `ea30ecbc` carries `Co-Authored-By: Claude Opus 5.5`, whereas comment #7530091215 and `README.md` credit OpenAI Codex for the algebra and verification. Under either attribution, `overlaps_producer` for this Gemini review is `none`. |
| F-3 | note (owner) | Registration & epistemic rung | Recommend registering as **`kind: exact-side`**, epistemic rung **`V3/C3` (independently re-implemented clean-room)**, significance **`S3`** (matching `#1129`, $n = 157$). Resolves `T-363`’s unresolved univariate degree for `T-225` without replacing `T-225`’s rational house or altering layout credit (Joost de Winter, Francisco Couzo, Evan Daniel). Add $n = 227$ to `packing/frontier/exact-side-register.json`. |
| F-4 | note (retention) | OR-18 & licences | `exact-227-polynomial.zip` is compact (193,286 B compressed / 541,183 B unpacked), with clean MIT licensing (`LICENSE` for de Winter, `Evan-Daniel-MIT.txt` for Daniel; no inner copy of de Winter’s MIT notice inside the ZIP). Under OR-18, pin the ZIP by commit and SHA-256 in external custody and commit only the compact clean-room review scripts, JSON receipts, and README into Git. |

## What I Ran

All runs used CPython 3.14.7 (`packing/.venv/bin/python3`) on macOS with `TMPDIR` on
external storage.

| Program | Receipt | Outcome | Wall time |
| --- | --- | --- | ---: |
| `verify_1127_n227_cleanroom.py` (`8ffa9a9f…`) | `cleanroom-1127-n227-receipt.json` (`40301b7c…`) | 6/6 self-tests; $P_W, P_y$ primitive deg 480; 50 real roots isolated, 33rd in $(249/16, 997/64)$; $S_{480}$ proved on author + 4 fresh primes (`2027, 2069, 2081, 2089`); Krawczyk radius $4.02 \times 10^{-186}$; 908 walls (57 zero, 0 fail) & 25,651 pairs (671 zero + 2 ideal, 0 fail); deterministic $z$-elim + 43-prime NTT/CRT $\operatorname{Res}_x$ (deg 1,596) + exact $P_y \mid G$ side bridge + Sylvester nullity 1 at `(1013, 762)` and `(2003, 1808)`; 12/12 negative controls rejected | 796.1 s |
| `compare_1127_n227_t225.py` (`b7e56742…`) | `comparison-1127-n227-t225-receipt.json` (`e77e4866…`) | Byte-for-byte `T-225` witness SHA-256 match; 1:1 identity $D_4$ pose match (non-free max move $3.08 \times 10^{-18}$, turn $3.87 \times 10^{-34\,\circ}$); raw gap $1.5564 \times 10^{-19}$; exact rational contraction verified (pair `(170, 181)`, tight gap $1.4335 \times 10^{-34}$) | 0.64 s |

## Independence and Disclosure

- **Clean-room boundary:** `verify_1127_n227_cleanroom.py` was written, executed, and
  frozen solely from `README.md`, raw JSON data schemas, and mathematical definitions
  without reading any producer Python script, `replay.log`, or
  `packing/frontier/n-227.md`. `packing/frontier/n-227.md`,
  `packing/witnesses/known-best/n-227.yaml`, and `replay.log` were inspected only after
  freezing the clean-room verifier and receipt.
- **Authorship overlap:** This reviewer belongs to the Gemini system family; upstream
  credits OpenAI Codex (issue comment and README) and Claude Opus 5.5 (commit trailer).
  Under either attribution, `overlaps_producer` is `none`.
- **Trust boundary:** CPython 3.14.7, `gmpy2 2.3.1`, `mpmath 1.3.0` (`mpmath.iv`),
  `numpy 2.5.2` (overflow-guarded `int64` Frobenius matrix-vector products), `sympy
  1.14.0` (exact multivariate polynomial arithmetic and contact ideal divisibility), and
  PyYAML (post-freeze comparison script only).
  No `python-flint` code ran.
  This is an exact computational verification, not a proof-assistant formalization or
  human oversight record.

## Verdict

**Accepted (`V3/C3`, `S3`) with minor custody/attribution notes (F-1, F-2).** Every
claim of Joost de Winter’s 8 December 2026 follow-up on issue #1127 for `T-225`
($n = 227$) — primitive irreducible degree-480 minimal polynomial $P_{227}(W)$, 33rd of
50 real roots in $(249/16, 997/64)$, full symmetric Galois group $S_{480}$, full
coordinate-field equality $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$, all 908 wall
inequalities, all 25,651 pair inequalities, and exact pose and contraction
correspondence with `T-225` — is independently verified deterministically in clean-room
Python 3.14 with zero Monte Carlo steps and 12/12 sharp negative controls rejected.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
