---
title: "Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and S_d Galois Certificates for n = 83, 84, 86 (#1128) and n = 157 (#1129)"
date: 2026-12-06
status: accepted
reviewer: Gemini family, strong sub-agent tier, medium reasoning (Wave 2 Lane E, r1128-1129-1206; beads think-zd7q and think-kmwe)
reviewer_kind: ai
relation: project
kind: adversarial
verdict: accepted
scope: Exact irreducible minimal side polynomials, symmetric Galois group proofs, and side-field coordinate reconstructions for n = 83 (deg 672), n = 84 (deg 640), n = 86 (deg 258) in issue #1128, and n = 157 (deg 734, T-293) in issue #1129
---
# Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and $S_d$ Galois Certificates for $n = 83, 84, 86$ (#1128) and $n = 157$ (#1129)

- **Date:** 6 December 2026
- **Reviewer:** Gemini family, strong sub-agent tier, medium reasoning (Wave 2 Lane E,
  `r1128-1129-1206`; beads `think-zd7q` and `think-kmwe`)
- **Subject:**
  - GitHub issue #1128 (*Exact side polynomials for 83, 84 and 86*, Joost de Winter, 2
    December 2026), backed by `JoostdeWinter/square-packing` commit
    `fb13a169352a830966c6f1909442771c7cd75d14` and archive
    `attachments/exact-83-84-86.zip` (2,714,275 bytes, SHA-256
    `dc1e456c7e1ecb9e970c24752a7a6e0c443c6f42f922c35680b05c313bb20d19`).
  - GitHub issue #1129 (*Exact degree-734 side for the 157-square packing T-293*, Joost
    de Winter, 2 December 2026), backed by `JoostdeWinter/square-packing` commit
    `443a5d2d090001780cb0eba149bb86e2515856a8` and archive
    `attachments/exact-157-degree-734.zip` (4,779,552 bytes, SHA-256
    `6d7dd304b79fb2291593f54092c66427bed67bcabba92a898a0243a00e5f1f51`).
- **Verdict:** **accepted**, with a sharp epistemic split between #1129 and #1128. For
  #1129 ($n = 157$, degree 734), every load-bearing step from the minimal polynomial
  $P_{157}(W)$ through all five contact equations in $\mathbb{Z}[W]$, the Krawczyk
  unique zero, all 54 coordinate-circuit pivots, all 628 wall inequalities, and all
  12,246 pair inequalities is decided deterministically here by clean-room
  re-implementation, with zero Monte Carlo steps.
  For #1128 ($n = 83, 84, 86$), every packing geometry at its Krawczyk zero $W^*$, every
  active contact, and every polynomial’s primitivity, global real-root index,
  irreducibility over $\mathbb{Q}$, and full symmetric Galois group $S_d$ are decided
  deterministically clean-room here; the upstream multivariate elimination resultants
  linking the contact systems to $P_{83}, P_{84}, P_{86}$ (and the 503-prime
  discriminant identity for $n = 83$) were audited and sampled on fresh primes rather
  than replayed deterministically (F-1). No finding is blocking.
- **Code and receipts:** Clean-room scripts and JSON receipts retained in
  [`packing/resources/web/de-winter-1128-1129-review-2026-12-06/`](../../../packing/resources/web/de-winter-1128-1129-review-2026-12-06/README.md).

## Claims and Provenance

Both issues characterize the exact algebraic endpoints of four already-registered unit
square packings; neither claims a new arrangement or global optimality.

| Case | Standing house | Degree | Claimed root index | Attained side (first 25 digits) | Gap below house ($r_{\text{house}} - \alpha$) |
| --- | --- | --- | --- | --- | --- |
| $n = 83$ | T-101 / T-155 | 672 | 27th of 52 | `9.6347576486310820292600838…` | $9.6347576487 \times 10^{-20}$ |
| $n = 84$ | T-174 | 640 | 5th of 18 | `9.6979347990149213070668408…` | $7.7424288557 \times 10^{-95}$ |
| $n = 86$ | T-174 | 258 | 4th of 20 | `9.8205354074967422098730729…` | $7.8963174848 \times 10^{-95}$ |
| $n = 157$ | T-293 | 734 | 27th of 44 | `12.9933026113432236413372794…` | $1.3493302611 \times 10^{-59}$ |

All provenance checks hold:

- Both commits `fb13a169352a830966c6f1909442771c7cd75d14` and
  `443a5d2d090001780cb0eba149bb86e2515856a8` exist in the cloned upstream repository and
  match `attachments/SHA256SUMS` byte-for-byte.
- Every internal member of both ZIP archives passes its internal `SHA256SUMS` manifest.
- In `exact-83-84-86.zip`, `n83/original.svg` (350,947 bytes) has SHA-256
  `8f3274fa8ddd2c348eda4dc50e4c298438cc95afbd8d94b70bf693e53bb5020c`, identical to the
  Kingbird `square-83.svg` digest pinned in
  [`exact-side-register.json`](../../../packing/frontier/exact-side-register.json).
  Direct parsing of Allen Chang’s Mathematica `s = Root[..., 27]` expression from
  `original.svg` matches all 673 integer coefficients of `n83/side-polynomial.json`
  identically (sign $+1$).
- In `exact-157-degree-734.zip`, `single-side/candidate-S.json` (`num`) matches all 735
  integer coefficients of `side-polynomial.json` identically.

## What This Review Independently Decided

All four clean-room scripts were written and executed from the mathematical definitions
and archive data schemas before inspecting the producer’s Python scripts, using CPython
3.14.7 with `gmpy2 2.3.1`, `mpmath 1.3.0`, `numpy 2.5.2`, and `sympy 1.14.0` (no
`python-flint`). Total wall time across all runs was under 15 minutes.

### 1. Minimal Polynomials, Real-Root Indices, and $S_d$ Galois Groups

`verify_polys_galois_roots.py` and `verify_tight_roots_and_controls.py` checked all four
side polynomials plus the auxiliary $n = 157$ half-angle polynomial $P_u(u)$ (degree
734, 25th of 44 real roots):

| Polynomial | Degree | Height (digits) | Content | Exact real roots | Verified index | Author $S_d$ witness primes | Fresh clean-room $S_d$ witness primes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `n83_side` | 672 | 724 | 1 | 52 | 27 | `1009, 1013, 1019` (odd), `1021, 1033` (433-cycle) | `2011` (odd), `2017, 2027, 2039, 2137` (647-cycle) |
| `n84_side` | 640 | 585 | 1 | 18 | 5 | `1009` (odd), `1013, 1019, 1021, 1031` (409-cycle), `1033` | `2011, 2017, 2027, 2029` (odd), `2039, 2089` (389-cycle) |
| `n86_side` | 258 | 318 | 1 | 20 | 4 | `1013, 1019` (odd), `1021, 1031, 1033, 1039, 1279` (137-cycle) | `2011, 2017, 2039, 2053` (odd), `2111, 2137` (193-cycle) |
| `n157_side` | 734 | 780 | 1 | 44 | 27 | `1009, 1013, 1019, 1031` (odd), `1087` (653-cycle) | `2011` (odd), `2017, 2027, 2081` (449-cycle) |
| `n157_angle_u` | 734 | 169 | 1 | 44 | 25 | `1009, 1013, 1019, 1031` (odd), `1087` (653-cycle) | `2011` (odd), `2017, 2027, 2081` (449-cycle) |

- **Real-root enumeration:** A clean-room exact triangle-inequality root bound
  ($|a_d| B^d > \sum_{k < d} |a_k| B^k$) combined with exact binary-splitting
  Möbius–Descartes subdivision in $\mathbb{Z}[x]$ (`gmpy2`) certified every root
  interval (sign variation 1 and opposite endpoint signs) and every gap (sign variation
  0). Sub-brackets of width $2 \times 10^{-1750}$ (`mpmath.iv` at `dps = 2400`) proved
  opposite endpoint signs, $P'(W) \neq 0$, and strict positivity of $r_{\text{house}} -
  \alpha$ to 30+ digits for all four cases.
- **Irreducibility and Galois proof of $G = S_d$:** For every witness prime $p$ (both
  the author’s primes and our disjoint fresh primes above 2003), clean-room
  $\mathbb{F}_p[x]$ arithmetic verified $p$ prime, $p \nmid a_d$, and
  $\gcd_{\mathbb{F}_p[x]}(P, P') = 1$ (excluding primes dividing the discriminant so
  Dedekind’s theorem applies without ramification).
  Distinct-degree factorization excluded every proper subset sum of factor degrees,
  proving irreducibility over $\mathbb{Q}$ and transitivity of $G$. Each fresh witness
  set contains a prime $\ell$-cycle with $d/2 < \ell \le d - 3$: raising that Frobenius
  permutation to the least common multiple of the remaining shorter cycle lengths yields
  an $\ell$-cycle in $G$. A transitive group of degree $d$ containing a prime cycle of
  length $\ell > d/2$ is primitive (no nontrivial block system has block size or block
  count above $d/2$), Jordan’s theorem implies $A_d \le G$, and the independently
  verified odd permutation ($(d - r) \equiv 1 \pmod 2$) forces $G = S_d$. In particular,
  none of the four sides is expressible by radicals.
- **Field cross-check for $n = 157$:** `n157_side` and `n157_angle_u` exhibit identical
  irreducible factor-degree multisets at every tested unramified prime (for instance,
  `[1, 5, 29, 32, 62, 62, 543]` at $p = 2011$ and `[1, 1, 2, 2, 28, 61, 190, 449]` at
  $p = 2081$), consistent with $\mathbb{Q}(W) = \mathbb{Q}(u)$.

### 2. Exact Packing Geometry, Active Contacts, and Side-Field Coordinates

`verify_geometry_and_algebra.py` independently certified the Krawczyk zero, unit-square
identities, all $4n$ walls, and all $\binom{n}{2}$ unordered pairs for all four
packings:

| Case | Krawczyk max radius | Walls: strict / zero / ideal / fail | Pairs: strict / zero / ideal / fail | Min strict pair margin | Verdict |
| --- | --- | --- | --- | --- | --- |
| $n = 83$ | $2.67 \times 10^{-217}$ | 297 / 35 / 0 / 0 (of 332) | 3,209 / 192 / 2 / 0 (of 3,403) | $3.70 \times 10^{-4}$ | **decided** |
| $n = 84$ | $5.34 \times 10^{-218}$ | 304 / 32 / 0 / 0 (of 336) | 3,303 / 178 / 5 / 0 (of 3,486) | $1.00 \times 10^{-6}$ | **decided** |
| $n = 86$ | $7.28 \times 10^{-220}$ | 317 / 27 / 0 / 0 (of 344) | 3,478 / 175 / 2 / 0 (of 3,655) | $5.00 \times 10^{-9}$ | **decided** |
| $n = 157$ | $2.85 \times 10^{-160}$ | 580 / 48 / 0 / 0 (of 628) | 11,838 / 392 / 16 / 0 (of 12,246) | $4.90 \times 10^{-4}$ | **decided** |

- **Cases $n = 83, 84, 86$ (`system-160.json`):** Every denominator excludes zero on the
  Krawczyk box, every square satisfies $c_i^2 + s_i^2 = 1$ identically in
  $\mathbb{Q}[t]$, the side enclosure $W(B)$ lies strictly inside
  `side-polynomial.json`’s isolating interval, and every wall or pair whose interval
  margin straddles zero vanishes either identically in $\mathbb{Q}(t)$ or by exact
  polynomial divisibility by one of the system’s defining relations (0 unresolved, 0
  failures).
- **Case $n = 157$ (`five-equations.json`, `field-from-side.json`,
  `single-side/coordinate-circuit.json.gz`):**
  - On the width-$2 \times 10^{-1750}$ sub-bracket of the 27th real root $W^*$ of
    $P_{157}$, $P'_{157}(W^*)$ excludes zero and all four maps
    $A_j(W^*)/(d_j P'_{157}(W^*))$ evaluate to enclosures of width $\le 4 \times
    10^{-1201}$ strictly inside the Krawczyk uniqueness basin ($\text{target} \pm
    10^{-55}$) of `five-equations.json`.
  - All 54 offset equations in `coordinate-circuit.json.gz` have interval pivots
    strictly excluding zero on the Krawczyk box.
  - Eliminating $W$ linearly via `eq_0` (whose $W$-coefficient strictly excludes zero on
    the Krawczyk box) and solving all 54 offset slots in $\mathbb{Q}(x, y, u, v)$
    decides every active contact algebraically: all 48 touching walls and 392 touching
    pairs vanish identically, and the remaining 16 touching pairs are exactly divisible
    by `eq_1`–`eq_4` (0 unresolved, 0 failures).

### 3. Algebraic Bridges From Contact Systems to Minimal Polynomials

`verify_algebraic_bridges.py` tested the algebraic bridge linking each packing’s contact
system to its univariate minimal polynomial:

- **$n = 157$ (100% deterministic in $\mathbb{Z}[W]$, 364.5 s):** Clearing denominators
  $(d_x P')^{M_0} (d_y P')^{M_1} (d_u P')^{M_2} (d_v P')^{M_3}$ in all five equations of
  `five-equations.json` produces exact integer polynomials $H_0, \ldots, H_4 \in
  \mathbb{Z}[W]$ of degrees 4,399 (`eq_0`, 16,849 bits), 8,796 (`eq_1`, 33,321 bits),
  13,194 (`eq_2`, 50,273 bits), 10,262 (`eq_3`, 38,842 bits), and 8,796 (`eq_4`, 33,219
  bits). For all five equations, Kronecker-packed `gmpy2.t_divmod` proposed an exact
  integer quotient $Q_k(W)$ and exact $\mathbb{Z}[W]$ multiplication verified
  $Q_k(W) \cdot P_{157}(W) = H_k(W)$ coefficient by coefficient.
  Direct ratio checks proved each $A_j(W)$ is not a rational multiple of $P'_{157}(W)$,
  so $x, y, u, v \notin
  \mathbb{Q}$. Because $\operatorname{Gal}(P_{157}/\mathbb{Q}) = S_{734}$ has maximal
  point stabilizer $S_{733}$, $\mathbb{Q}(W)$ has no proper intermediate subfields,
  proving
  $\mathbb{Q}(x) = \mathbb{Q}(y) = \mathbb{Q}(u) = \mathbb{Q}(v) = \mathbb{Q}(W)$.
  Together with the embedding into the Krawczyk basin and the exact geometry decision,
  this closes the entire $n = 157$ claim deterministically with no Monte Carlo step.
- **$n = 84$ (side-link deterministic; upstream elimination audited):** `generator.json`
  (degree 640 in $t_0$) is primitive with an exact sign change at $t_0^*$;
  `side-link.json` encodes $W = N(t_0)/D(t_0)$ ($\deg \le 4$) and vanishes on
  $(t_0^*, W^*)$. Exact $\mathbb{Z}[t_0]$ division proved $P_{\text{gen}}(t_0)$ divides
  $D(t_0)^{640}
  P_{84}(N(t_0)/D(t_0))$ (degree 2,560, quotient degree 1,920, 0.32 s). The upstream
  three-step resultant elimination (`relations` $\to$ `trivariate` $\to$ `bivariate`
  $\to$ `generator`) was audited from the archive logs (~3.5 CPU-min in FLINT) rather
  than re-derived here.
- **$n = 86$ (fresh-prime sampled; upstream elimination audited):** `generator.json`
  (degree 258 in $t_0$) is primitive with an exact sign change at $t_0^*$;
  `side-link.json` (bidegree $(48, 6)$) vanishes on $(t_0^*, W^*)$. Fresh-prime
  Sylvester resultant checks at $p \in \{10007, 10009, 10037\}$ verified that every
  tested mod-$p$ root of $P_{86}(W)$ yields
  $\operatorname{Res}_{t_0}(P_{\text{gen}}, \text{side-link}) \equiv 0
  \pmod p$ while non-roots stay nonzero.
  Full deterministic replay of the bivariate and side-link resultants was not run here.
- **$n = 83$ (cofactor deterministic; discriminant identity sampled and priced):**
  `curve-0.json` ($q(A, W)$, bidegree $(96, 32)$) and $q_A(A, W)$ enclose zero on the
  Krawczyk box. Exact Taylor shift $H(10 + u)$ in $\mathbb{Z}[u]$ proved the degree-2,072
  cofactor $H(W)$ is strictly positive across the entire radius-$10^{-95}$ side interval
  ($H(W) \ge 1.0386 \times 10^{1767}$). Independent recalculation of the Sylvester
  row-sum bound reproduces the author’s 30,637-bit bound (503 primes of 62 bits).
  Clean-room modular Sylvester determinants matched
  $\operatorname{disc}_A(q)(W) \equiv c\,P_{83}(W)
  H(W)^2 \pmod p$ at all 15 non-root test points ($W \in \{13, \ldots, 17\}$ across
  fresh primes $1000003, 1000033, 1000037$) and rejected $P_{83}(W) + 1$ at every point.
  At our measured 0.068 s per Sylvester evaluation in pure Python, a full 503-prime
  $\times$ 6,081-point deterministic replay costs about 57.8 CPU-hours in pure Python
  (versus 348 s in the author’s compiled C/FLINT run).

### 4. Negative Controls

All 12 predeclared adversarial controls passed:

- **Polynomial and Galois controls (`tight_roots_and_controls_receipt.json`):** `2*P`
  rejected as non-primitive; `(x + 1)*P` refused by irreducibility; constant-term
  mutation `a_0 + floor(|a_0|/10^60)` fails root isolation; prime dividing leading
  coefficient refused; repeated-factor polynomial `(x^2 + 3x + 5)^2` refused by
  square-free check; shifted root-free interval refused.
- **Geometry controls (`geometry_and_contacts_receipt.json`):** shrinking $W$ by
  $10^{-30}$ produces 27 wall failures at $n = 86$ and 48 wall failures at $n = 157$;
  duplicating square 0 at $n = 86$ fails pair separation; perturbing $t_0$ by $10^{-50}$
  fails Krawczyk certification.
- **Algebraic-bridge controls (`algebraic_bridges_receipt.json`,
  `n83_discriminant_sample_receipt.json`):** bumping $A_x[0]$ by $+1$ at $n = 157$ fails
  exact $\mathbb{Z}[W]$ divisibility of `eq_0`; non-roots of $P_{86} \bmod p$ give
  nonzero Sylvester resultant; replacing $P_{83}$ by $P_{83} + 1$ fails all 15 non-root
  discriminant checks at $W \in \{13, \ldots, 17\}$.

## Findings

### F-1 (major, for the record): Elimination bridges for $n = 83, 84, 86$ remain sampled here; $n = 157$ is fully deterministic

For #1129 ($n = 157$), no gap remains: every step linking $P_{157}(W)$ to the 157-square
packing is decided deterministically clean-room, unlike `T-246` ($n = 29$), whose
analogous five-equation step remained Monte Carlo.
For #1128 ($n = 83, 84, 86$), this review deterministically decides the packings at
their Krawczyk zeros $W^*$ and deterministically decides $P_{83}, P_{84}, P_{86}$’s
primitivity, real-root indices, irreducibility, and $S_d$ Galois groups, plus
$H_{83} > 0$ and $P_{\text{gen},84} \mid D^{640} P_{84}(N/D)$. However, the upstream
elimination resultants (`relations` to `generator`/`bivariate` for 84 and 86;
`relations` to `curve-0` and the 503-prime discriminant identity for 83) require
`python-flint 0.9.0` (not installed in `packing/.venv`) or a funded pure-Python
multi-modular run (priced at 57.8 CPU-hours for $n = 83$). Under `epistemics.md`’s
composition rule, full polynomial attainment for #1128 therefore stands at **C1 (read +
partial independent confirmation)** until those elimination resultants are replayed
deterministically, while #1129 ($n = 157$) supports **V3/C3, independently
re-implemented clean-room** across every load-bearing component.

### F-2 (major, for the owner): Result kind (`exact-side` vs `upper-bound`) and significance (`S3`)

- **Result kind:** Recommend **`exact-side`** for both #1128 and #1129, matching
  `T-246`. Both issues explicitly disclaim new layouts or bound improvements; the
  algebraic roots sit $9.6 \times 10^{-20}$ ($n = 83$), $7.7 \times 10^{-95}$
  ($n = 84$), $7.9 \times
  10^{-95}$ ($n = 86$), and $1.35 \times 10^{-59}$ ($n = 157$) below the standing
  rational houses (`T-101`/`T-155`, `T-174`, `T-293`), reflecting outward rational
  rounding of the same configurations.
  For $n = 157$ (and at the Krawczyk zeros of $n = 83, 84, 86$), the exact packing at
  the algebraic side is now deterministically decided, so the owner has the option under
  `epistemics.md#result-kinds` to also register an algebraic upper bound; keeping
  `exact-side` avoids displacing rational house witnesses for rounding deltas.
- **Significance:** Recommend **`S3`** (*a substantive case result or machine audit*)
  for both #1128 and #1129 rather than `S2`. Together they establish the exact minimal
  polynomials, global real-root indices, and non-solvable full symmetric Galois groups
  $S_{672}, S_{640}, S_{258}, S_{734}$ for four open-case record packings; resolve the
  previously unmeasured irreducibility and root-count questions on Allen Chang’s
  degree-672 $n = 83$ polynomial; and, at $n = 157$, provide the first completely
  deterministic (zero-Monte-Carlo) high-degree side-field reconstruction of all unit
  squares in $\mathbb{Q}(W)$. They do not establish a new bound family or move an
  optimality value, so `S4` does not apply.

### F-3 (minor, for retention): OR-18 archive sizes and third-party SVG licensing

- **OR-18 bulk data:** `exact-83-84-86.zip` (2.59 MiB compressed, 5.1 MiB unpacked;
  `cofactor-square-root.json.gz` is 1.41 MB) and `exact-157-degree-734.zip` (4.56 MiB
  compressed, 9.8 MiB unpacked; `independent-elimination/planes.json` is 4.29 MB) total
  7.15 MiB compressed (~14.9 MiB unpacked).
  Under OR-18, neither ZIP nor the bulk JSON dumps should be committed into Git; pin
  both archives by upstream commit and SHA-256 (or a hosted release manifest) and retain
  only the compact clean-room review scripts, receipts, and README in Git.
- **Licensing:** Upstream `LICENSE` is MIT (`Copyright (c) 2026 Joost de Winter`).
  Neither ZIP includes an inner MIT `LICENSE` file for de Winter’s own files
  (`exact-157-degree-734.zip` commendably bundles `source-licenses/Evan-Daniel-MIT.txt`
  and `source-licenses/Squares-Project.txt`). However, `exact-83-84-86.zip`
  redistributes `n83/original.svg` (David Ellsworth’s Kingbird drawing), which is
  third-party material not covered by MIT. Do not copy `original.svg` into Git under
  MIT; rely on the already-pinned Kingbird digest in `exact-side-register.json`.

### F-4 (minor, for the author): Git commit trailer mismatch and Python 3.14 syntax warning

- Commits `fb13a16` and `443a5d2` carry `Co-Authored-By: Claude …` trailers, whereas
  issues #1128 and #1129 credit OpenAI’s GPT 6.2 Astra and `SquareMath-submission.md`
  credits OpenAI assistance / OpenAI Codex.
  Clarifying which system family generated the verification scripts helps record
  `overlaps_producer` accurately in `verifiers.yaml`.
- In `exact-83-84-86.zip`, `n83/regular.py:24` contains `1if` without separating
  whitespace, emitting `SyntaxWarning: invalid decimal literal` under Python 3.14
  (visible in `n83/regular.log`).

### N-1 (note): Free-square rational offsets and integer cofactor roots

- In $n = 157$, four offset slots (`29, 30, 31, 32`) are pinned to explicit 90-digit
  decimal rationals in `coordinate-circuit.json.gz`, corresponding to the four free
  squares already noted in `packing/frontier/n-157.md`. All constraints involving them
  are strictly separated (minimum strict pair margin $4.90 \times 10^{-4}$), so their
  rational placement in $\mathbb{Q} \subset \mathbb{Q}(W)$ is valid and chosen rather
  than contact-forced.
- At $n = 83$, negative-control testing revealed that $W = 11$ and $W = 12$ are exact
  integer roots of the degree-2,072 cofactor $H(W)$, so modular checks of
  $\operatorname{disc}_A(q)(W) = c\,P_{83}(W) H(W)^2$ must test points outside
  $\{11, 12\}$ to stay sensitive to mutations of $P_{83}$.

## Questions for the Author

1. Which AI system family authored the verification scripts in `exact-83-84-86.zip` and
   `exact-157-degree-734.zip` versus the packaging commits `fb13a16` and `443a5d2`
   (F-4)?
2. For $n = 83$, would you consider publishing explicit single-field rational maps
   $A(W), B(W), U(W) \in \mathbb{Q}(W)$ (as in `exact-157-degree-734.zip`), which would
   allow direct deterministic $\mathbb{Z}[W]$ verification without replaying the
   503-prime discriminant resultant (F-1)?

## Proposed Record Changes

For the records lane; this review assigns no new `T-NNN` identifiers and edits no files
on `main`.

- **Issue #1129 ($n = 157$):** Register as `kind: exact-side`, significance `S3`,
  **V3/C3, independently re-implemented clean-room** (citing the clean-room scripts and
  receipts in `de-winter-1128-1129-review-2026-12-06/` once registered in
  `verifiers.yaml` and `evidence.yaml`), keeping packing credit with Joost de Winter
  after Samanyu-dev (T-293). Add $n = 157$ to `exact-side-register.json`.
- **Issue #1128 ($n = 83, 84, 86$):** Register as `kind: exact-side`, significance `S3`,
  standing at **C1** on the full polynomial-attainment claim until the `python-flint`
  elimination resultants for $n = 83, 84, 86$ are replayed deterministically (queue that
  FLINT replay in `unfinished_confirmations`, priced at ~10 CPU-minutes in FLINT across
  all three cases), while citing the clean-room geometry, polynomial, root-index, and
  $S_d$ Galois decisions as component evidence on `n-083.md`, `n-084.md`, and
  `n-086.md`. Update `exact-side-register.json` at $n = 83$ (`irreducible: verified`,
  Galois group $S_{672}$, exact root index 27 of 52) and add $n = 84$ and $n = 86$.

## What This Review Does Not Establish

This review does not re-derive the multivariate elimination resultants from the contact
equations to `curve-0.json` ($n = 83$) or `trivariate`/`bivariate`/`generator` ($n = 84,
86$), nor does it replay all 503 primes of the $n = 83$ discriminant identity.
It establishes no lower bound and no global optimality for any of the four counts.

## Independence and Disclosure

- **Clean-room boundary:** All four verification programs
  (`verify_polys_galois_roots.py`, `verify_tight_roots_and_controls.py`,
  `verify_geometry_and_algebra.py`, `verify_algebraic_bridges.py`) were designed,
  written, and executed from the archive READMEs, data JSON schemas, and mathematical
  definitions without reading any producer Python verification script.
  Producer `.log` and `.txt` receipts were read only after the clean-room runs were
  underway to audit attribution, timing, and completeness.
- **Authorship overlap:** This reviewer belongs to the Gemini system family.
  The issues credit OpenAI’s GPT 6.2 Astra / Codex and the upstream commit trailers name
  Claude; under either attribution, `overlaps_producer` is `none`.
- **Trust boundary:** The clean-room decisions trust CPython 3.14.7, `gmpy2 2.3.1` (GMP
  integer arithmetic and `t_divmod`), `mpmath 1.3.0` (`mpmath.iv` interval arithmetic),
  `numpy 2.5.2` (bounded `int64` convolution and matrix-vector products with explicit
  overflow guards), and `sympy 1.14.0` (`sympy.polys.fields.field` exact
  rational-function cancellation for active contacts).
  No `python-flint` code ran.

## Addendum (20 December 2026): Deterministic `python-flint` Replay Closing F-1 for #1128 (`T-359`, `T-360`, `T-361`)

- **Date:** 20 December 2026
- **Scope:** Full deterministic `python-flint 0.9.0` confirmation replay of the
  multivariate elimination bridges, the 503-prime modular discriminant identity for
  $n = 83$, exact real-root and registered house-witness checks, fresh disjoint Galois
  witness primes, and seven adversarial mutant controls for GitHub issue #1128 (`T-359`
  at $n = 83$, `T-360` at $n = 84$, `T-361` at $n = 86$).
- **Verdict:** **F-1 closed.** All 22 deterministic `python-flint` verification steps
  passed from the pinned source archive in 367.693 s wall time (413.60 s CPU, 6.89
  CPU-minutes) with zero Monte Carlo steps, and 7/7 negative controls were rejected.
  Together with the 6 December 2026 clean-room geometry, polynomial, root-index, and
  Galois decisions above, `T-359`, `T-360`, and `T-361` now earn **V3/C3** (confirmed,
  reproduced deterministically with the producer’s audited `python-flint` code alongside
  the clean-room component checks), allowing issue #1128 to close.
- **Receipts:** `SUMMARY.json`, `replay_receipts.json`, and `mutants_receipt.json`
  retained in
  `packing/resources/web/de-winter-1128-1129-review-2026-12-06/out/flint-replay-2026-12-20/`.

### Provenance and Environment

- **Upstream pin:** `JoostdeWinter/square-packing` commit
  `fb13a169352a830966c6f1909442771c7cd75d14`, archive `attachments/exact-83-84-86.zip`
  (2,714,275 bytes, SHA-256
  `dc1e456c7e1ecb9e970c24752a7a6e0c443c6f42f922c35680b05c313bb20d19`).
- **Internal integrity and licence:** Every member of the archive passed its internal
  `SHA256SUMS` manifest.
  Root `LICENSE` (1,072 bytes, SHA-256
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`) is MIT;
  third-party `n83/original.svg` (SHA-256
  `8f3274fa8ddd2c348eda4dc50e4c298438cc95afbd8d94b70bf693e53bb5020c`, matching
  `exact-side-register.json`) remains out of Git under OR-18 and licence policy.
- **Execution environment:** CPython 3.14.7 with `python-flint 0.9.0` on macOS arm64
  (10-core Apple M1 Pro).
  All modular discriminant checks ran through `python-flint`’s own `nmod_poly` API
  (`PURE_PYTHON=1`, `PRIME_BITS=62`, `JOBS=8`), without compiling or trusting the
  optional C kernel `n83/residue_kernel.c`.

### Line-by-Line Script Audit

All 15 Python/C files under `n83/` and all 6 scripts under `n84_n86/verify/` were
audited line by line prior to execution.
Every load-bearing algebraic step is exact:

- **Multivariate elimination and factor selection (`n83/curve.py`,
  `n84_n86/verify/degrees.py`):** Resultants lie in the elimination ideal of the input
  relations, so every simultaneous real solution in the Krawczyk box must annihilate at
  least one irreducible integer factor of the resultant.
  At $n = 83$, `Res_C(F1.n, F2.n)` splits into one factor depending on $(A, B, W)$ plus
  $(A - 1)^2$, $(A + 1)^2$, and $(A^2 + 1)^2$ (with $A \pm 1 \neq 0$ certified on the
  box by `regular.py` and $A^2 + 1 \ge 1$), and `Res_B(sel, F3.n)` is irreducible of
  bidegree $(96, 32)$. At $n = 84$ and $n = 86$, `selected_factor` asserts that exactly
  one irreducible factor of each intermediate resultant encloses zero on the Arb
  Krawczyk box, and `verify_stored_terms` confirms exact coefficient equality (up to
  sign) against `trivariate.json`, `bivariate.json`, `generator.json`, and
  `side-link.json`.
- **Univariate side resultant and specialization (`n84_n86/verify/degrees.py`):**
  `side_eliminant` computes $\operatorname{Res}_{t_0}(\text{generator}, \text{link})$ by
  exact integer evaluation at $S = 0, 1, \ldots, \deg(\text{generator}) \cdot
  \deg_S(\text{link})$ with exact degree-drop correction
  $\operatorname{lc}(\text{generator})^{d_x - \deg g}$ (matching expansion of the
  leading $d_x - \deg g$ diagonal pivots of the Sylvester matrix), exact Newton
  forward-difference interpolation, an out-of-sample check at $S = -13$, and exact
  factorization over $\mathbb{Z}[S]$.
- **503-prime discriminant identity (`n83/verify_discriminant.py`, `n83/moddisc.py`):**
  Because $n = 96$ has even $n(n - 1)/2 = 4,560$,
  $q_{96}(W) \operatorname{disc}_A(q)(W) = \operatorname{Res}_A(q, q_A)(W)$ holds with
  sign $+1$, and $\deg_W \operatorname{disc}_A(q) \le 190 \times 32 = 6,080$, so
  $N = 6,081$ consecutive points determine the reduction mod $p$ uniquely via exact
  Newton forward-difference interpolation (`interp`, valid since
  $p > 2^{61} \gg 6,080$). When $q_{96}(x) \equiv 0 \pmod p$ and $\deg t = 95$, dividing
  column 1 of the Sylvester matrix by $q_{96}$ and expanding along the first two columns
  produces sign $(-1)^{96} \cdot (-1) \cdot (-1)^{95 \cdot 94 / 2} = +1$ times
  $a_{95}^2 \operatorname{disc}_A(t)$, matching line 24 identically; degree drops below
  95 give zero. By submultiplicativity of the polynomial $\ell_1$-norm,
  $L^{95} L_1^{96} + \|q_{96} \cdot c P_{83} H_{83}^2\|_1$ (30,637 bits) upper-bounds
  every coefficient of $q_{96} (\operatorname{disc}_A(q) - c P_{83} H_{83}^2)$. Checking
  503 distinct 62-bit primes (`2305843009213693967` through `2305843009213716647`,
  product bit-length 30,684) forces that discrepancy polynomial to be identically zero
  in $\mathbb{Z}[W]$, and because $q_{96} \neq 0$ in the integral domain
  $\mathbb{Z}[W]$, $\operatorname{disc}_A(q)(W) = c P_{83}(W) H_{83}(W)^2$ identically.
- **Side-field reconstruction and Galois certification (`single_root.py`, `galois.py`,
  `real_index.py`):** In `single_root.py`, each Euclidean remainder step certifies via
  Arb intervals that the leading divisor coefficient excludes zero, so the degree
  sequence in $\mathbb{Q}(t_0)[x]$ is exact and terminates in a certified linear
  expression for each remaining angle; equality of degrees $[\mathbb{Q}(t_0):\mathbb{Q}]
  = [\mathbb{Q}(W):\mathbb{Q}]$ implies $\mathbb{Q}(t_0) = \mathbb{Q}(W)$. `galois.py`
  and `real_index.py` match the exact Frobenius/Jordan and Möbius–Descartes arguments
  verified clean-room on 6 December.

### Complete Deterministic Replay Results

| Result | $n$ | Degree | Steps passed | Key bridge replayed | Wall time (s) | CPU time (s) | New rung |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `T-359` | 83 | 672 | 12/12 | `curve.py` (`curve-0.json` exact SHA-256 match) and 503-prime `verify_discriminant.py` (102.111 s wall, 238.50 s CPU) | 165.155 | 262.96 | **V3/C3** |
| `T-360` | 84 | 640 | 5/5 | `degrees.py 84 --full` (trivariate, bivariate, generator, side-link, side eliminant: 149.580 s wall, 118.06 s CPU) and `single_root.py 84` | 153.481 | 121.21 | **V3/C3** |
| `T-361` | 86 | 258 | 5/5 | `degrees.py 86 --full` (bivariate, generator, side-link, degree-1,548 side eliminant factoring into 258 and 1,290: 46.436 s wall, 27.92 s CPU) and `single_root.py 86` | 49.057 | 29.43 | **V3/C3** |
| **Total** |  |  | **22/22** |  | **367.693** | **413.60** | **All V3/C3** |

Additional deterministic checks verified in `replay_receipts.json` and
`mutants_receipt.json`:

- **Regenerated $n = 83$ curve equality:** Removing `n83/curve-0.json` before running
  `curve.py` regenerated all 3,201 terms with identical SHA-256 digest
  `323f20611dbaedb5fbd329b3b5788e2595c3826b1b8d893b94e11985fbc71387` and exact
  coefficient equality.
- **Registered house witness comparison:** For all three counts, Newton-tightened Arb
  root enclosures match the archive polynomials and sit strictly below the exact
  rational house sides recorded in `packing/frontier/n-083.md`, `n-084.md`, and
  `n-086.md` (gaps $9.63475764867 \times 10^{-20}$, $7.74242885572 \times 10^{-95}$, and
  $7.89631748476 \times 10^{-95}$).
- **Exact real-root indices and fresh disjoint Galois primes ($\ge 3001$):** Replayed
  root indices match 27 of 52 ($n = 83$), 5 of 18 ($n = 84$), and 4 of 20 ($n = 86$).
  Independent modular factorizations at fresh primes $\ge 3001$ (disjoint from both the
  author’s `1009`–`1279` set and the 6 December `2011`–`2137` set) re-proved
  irreducibility and full symmetric Galois groups:
  - $n = 83$ ($S_{672}$): irreducibility at `3001, 3011, 3019, 3023, 3067`; odd
    permutation at `3011`; prime 587-cycle at `3467`.
  - $n = 84$ ($S_{640}$): irreducibility at `3001, 3011, 3019`; odd permutation at
    `3019`; prime 563-cycle at `3023`.
  - $n = 86$ ($S_{258}$): irreducibility at `3001, 3011`; odd permutation at `3011`;
    prime 191-cycle at `3137`.

### Negative and Mutant Controls (7/7 Rejected)

| ID | Case | Mutation tested | Outcome | Mechanism |
| --- | --- | --- | --- | --- |
| `M1` | $n = 83$ (`T-359`) | Perturb $P_{83}[0]$ by $+1$ in modular discriminant check | Rejected (0.25 s) | `delta != rhs` at first 62-bit prime `2305843009213693967` |
| `M2` | $n = 83$ (`T-359`) | Perturb cofactor $H_{83}[0]$ by $+1$ in modular discriminant check | Rejected (0.24 s) | `delta != rhs` at first 62-bit prime `2305843009213693967` |
| `M3` | $n = 83$ (`T-359`) | Evaluate `cert_nonzero(H_83)` at exact integer cofactor root $W = 11$ | Rejected (4.50 s) | `AssertionError: insufficient shift or precision for cofactor` |
| `M4` | $n = 84$ (`T-360`) | Perturb $P_{84}[0]$ by $+1$ and run `degrees.py 84 --full` | Rejected (154.00 s) | Root shifts by about $10^{-585} \ll 10^{-70}$ (passing interval root checks) and is caught specifically by full resultant recomputation (`AssertionError: Recomputed minimal polynomial differs from the stored polynomial.`) |
| `M5` | $n = 86$ (`T-361`) | Drop 3rd witness equation from `86/system-160.json` | Rejected (0.16 s) | `AssertionError: existence test failed` in `verify_fast` |
| `M6` | $n = 86$ (`T-361`) | Replace $P_{86}(W)$ by reducible $(W + 1) P_{86}(W)$ (preserving root $W^*$) | Rejected (8.69 s) | Rejected by both `degrees.py` (`AssertionError`) and `galois.py` (`AssertionError: proper rational factor degrees not all excluded`) |
| `M7` | $n = 84$ (`T-360`) | Shift isolating interval center by $+10^{-50}$ | Rejected (1.07 s) | `AssertionError` in `degrees.py` enclosure check |

### Record Disposition

With F-1 resolved deterministically across all three counts, `T-359`, `T-360`, and
`T-361` advance from **V3/C1** to **V3/C3**, their `next_rung` notes clear the pending
FLINT replay obligation (leaving only independent clean-room re-implementation of the
elimination bridges or a proof-assistant formalization plus human oversight for higher
rungs), and GitHub issue #1128 can be closed once the record update and review receipts
land on `main`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
