# Universal Lower Bounds for $n = 325\ldots1024$ and Exact-Form Parity Audit Against `evand/square-packing`

**Date:** 2026-12-08

**Author:** Lane 8 (`gemini-lane8-lowerbounds-agid01m9`), bead `think-g2yj`

**Status:** Complete.
Every count, polynomial verdict, residual, and cross-check below comes from running
[`assemble_n1024_lower_bounds.py`](../../../packing/devtools/assemble_n1024_lower_bounds.py)
against the live frontier records (`packing/frontier/n-*.md`),
[`exact-side-register.json`](../../../packing/frontier/exact-side-register.json), the 34
retained exact rational intervals of Hosono’s `T-180` closed form, and the local
`evand/square-packing` checkout (snapshot of 5 December 2026 under
`attic/evand-square-packing`).

## Overview

Widening the case corpus from $n = 324$ to $n = 1024$ adds 700 counts ($k = 19\ldots32$)
that need `SquarePackingCase/v2`-compatible lower-bound payloads and optimality
statuses. Separately, the source inventory
([`research-2026-12-08-n1024-source-inventory.md`](research-2026-12-08-n1024-source-inventory.md))
flagged eight counts at $n \le 324$ (88, 106, 126, 152, 177, 266, 267, and 301) where
`evand/square-packing` holds an exact algebraic minimal polynomial for the same packing
side that our frontier case record currently stores only as a rational ceiling (or with
null algebraic metadata).

Reproduce every table in this report from `packing/` with:

```bash
.venv/bin/python3 -m devtools.assemble_n1024_lower_bounds \
  --evand-root ../attic/evand-square-packing --summary
```

All claims below separate verified evidence from un-replayed reports:

- **Verified in repository (`V3/C3`):** the four infinite exact families $k^2$ (trivial
  area bound), $k^2 - 1$ (`T-084`, Karakuş 2026 Corollary 1.2), $k^2 - 2$ (`T-086`,
  chelokot’s Lean compensation proof replayed here without Nagamochi’s Lemma 1, which
  Karakuş refuted in `T-085`), and $k^2 - 3$ (`T-064`, Evan Daniel’s `Valid7` cover and
  Lean reduction); Karakuş’s general strip floor (`T-083`, Corollary 6.2); and the five
  exact algebraic sides already replayed under `T-193` (88, 126, 266, 267, and 301) and
  held as `staged-house` entries in `exact-side-register.json`.
- **Reported but not replayed in full (`V0/C1` or `V0/C0`):** the infinite exact
  families $k^2 - 4$ (`T-081`, Evan Daniel `ValidTilt9`, `V0/C1`) and $k^2 - 5$
  (`T-298`, Khalili and Gharabaghi `Valid11` and Tight-Tile, `V0/C1`); Hiroaki Hosono’s
  34-interval closed form (`T-180`, `V0/C1`); and the three high-degree exact-form
  candidates at 106, 152, and 177 (`T-121`, `T-122`, `T-123`, `V0/C0`).

## Universal Lower Bounds and Exact-Family Table for $n = 325\ldots1024$

Across the 700 counts in $n = 325\ldots1024$ ($k = \lceil\sqrt{n}\rceil$ from 19 to 32,
14 full bands), every count falls into one of seven universal lower-bound classes:

| Family | Counts | `status` | `reported_status` | Verified Floor | Verified Rungs | Reported Floor | Reported Rungs |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| $k^2$ | 14 | `proved` | `proved` | $k$ (`trivial-k2`, area) | `V3/C3` | $k$ (`trivial-k2`, area) | `V3/C3` |
| $k^2 - 1$ | 14 | `proved` | `proved` | $k$ (`T-084`, Karakuş Cor. 1.2) | `V3/C3` | $k$ (`T-084`, Karakuş Cor. 1.2) | `V3/C3` |
| $k^2 - 2$ | 14 | `proved` | `proved` | $k$ (`T-086`, chelokot Lean; avoids Nagamochi’s Lemma 1 refuted by Karakuş) | `V3/C3` | $k$ (`T-086`, chelokot Lean; avoids Nagamochi’s Lemma 1 refuted by Karakuş) | `V3/C3` |
| $k^2 - 3$ | 14 | `proved` | `proved` | $k$ (`T-064`, Evan Daniel `Valid7`) | `V3/C3` | $k$ (`T-064`, Evan Daniel `Valid7`) | `V3/C3` |
| $k^2 - 4$ | 14 | `open` | `proved` | `T-083` (Karakuş Cor. 6.2) | `V3/C3` | $k$ (`T-081`, Evan Daniel `ValidTilt9`) | `V0/C1` |
| $k^2 - 5$ | 14 | `open` | `proved` | `T-083` (Karakuş Cor. 6.2) | `V3/C3` | $k$ (`T-298`, Khalili and Gharabaghi `Valid11`) | `V0/C1` |
| General ($c \ge 6$) | 616 | `open` | `open` | `T-083` ($1/2 + \sqrt{n - \lfloor\sqrt{n}\rfloor + 1/4}$) | `V3/C3` | $\max(\text{T-083}, \text{T-180}) = \text{T-180}$ (Hosono 34 intervals) | `V0/C1` |
| **Total** | **700** | **56 proved, 644 open** | **84 proved, 616 open** | **56 exact, 644 `T-083`** |  | **84 exact, 616 `T-180`** |  |

### Properties of the Assembled $n = 325\ldots1024$ Lower Bounds

- **Exact `T-180` evaluation from retained intervals:** `assemble_n1024_lower_bounds.py`
  evaluates Hosono’s `T-180` closed form at 80-digit decimal precision directly from the
  34 exact rational intervals in
  `packing/resources/web/wand125-closed-form-2026-10-14/square-packing/problems/closed-form/intervals.json.gz`.
  Across all 686 non-square counts in $325\ldots1024$, `T-180` strictly exceeds `T-083`
  on 672 counts (every non-square count except the 14 $k^2 - 1$ counts where both equal
  $k$) and reaches the grid ceiling $k$ on exactly 42 counts ($k^2 - 1$, $k^2 - 2$, and
  $k^2 - 3$, where Karakuş’s `T-084`, chelokot’s `T-086` independent of Nagamochi’s
  Lemma 1, and `T-064` already verify $s(n) = k$). On all 616 general open counts,
  `T-180` strictly beats `T-083` and spans 30 of the 34 intervals (most frequently
  interval 6 with 111 counts, interval 33 with 101, interval 32 with 74, and interval 27
  with 63).
- **Schema conformance:** Every generated `verified_lower_bound` and
  `reported_lower_bound` object across all 700 counts validates cleanly against
  `$defs/verifiedLower` and `$defs/reportedLower` in
  [`square-packing-case.schema.yaml`](../../../packing/frontier/square-packing-case.schema.yaml).
  Unlike historical $n \le 324$ records, the new $n = 325\ldots1024$ payloads cite
  `T-084` and `T-086` directly on both lanes at $k^2 - 1$ and $k^2 - 2$, introducing
  zero new `T-007` (Nagamochi 2005, Lemma 1 refuted by Karakuş) citations.
- **Note on Friedman DS7 Theorem 9:** Trevor Green’s unrecovered private-communication
  bound (`E-green-ds7-theorem9-reported-lower`, retained on the reported lane at 19
  counts in $170\ldots293$ with a `source-evidence` blocker) would numerically exceed
  `T-180` on 56 counts in $325\ldots1024$ ($k^2 + 1$ through $k^2 + 4$ for
  $k = 18\ldots31$). Because the source proof has never been recovered, the universal
  assembly keeps `reported_lower_bound` strictly on the retained `max(T-083, T-180)` and
  $k^2 - 0\ldots5$ rules.

### Cross-Check Against Live $n = 49\ldots324$ Records and Upper-Bound Consistency

Running `cross_check_frontier` across all 276 live frontier records in
`packing/frontier/n-049.md` through `n-324.md` produces **0 disagreements**:

- **Verified lane (276 counts):** 173 counts match the assembled universal strings
  (`value`, `exact_form`, and `status`) byte for byte (`trivial-k2`: 12, `T-084`: 11,
  `T-086`: 11, `T-064`: 9, `T-083`: 130). The remaining 103 counts carry strictly
  stronger case-specific verified lower-bound overrides (de Winter `#1060`: 85; de
  Winter `#1134`: 8; Greff `#610`: 2; $n = 60, 61$ `zmx2`: 2; $n = 77, 78$ `zmx2`: 2;
  Greff `#594`: 1; He `#1116` at $n = 126$: 1; $n = 59$ `zmx2`: 1; Hosono linear at
  $n = 149$: 1), and every override sits at or above the universal floor.
- **Reported lane (276 counts):** 158 counts match the assembled universal values,
  `reported_status`, and (for `T-180`, `T-064`, `T-081`, `T-298`) 30-place rational
  `exact_form` byte for byte (`trivial-k2`: 12, `T-084`: 11, `T-086`: 11, `T-064`: 10,
  `T-081`: 9, `T-298`: 8, `T-180`: 97). The remaining 118 counts carry strictly stronger
  case-specific overrides (de Winter `#1060`: 85; Green DS7 Theorem 9: 19; de Winter
  `#1134`: 8; case-specific exact covers at 59, 60, 61, 76, 77, and 95: 6).
- **Zero lower-above-upper contradictions ($325\ldots1024$):** Checking all 700
  assembled counts against trivial grids, Göbel’s three families, Friedman’s off-centre
  family, all 369 current `beyond_horizon_claims` rows, and both `evand/square-packing`
  public packings and unverified Kaggle leaderboard claims yields **0
  `verified_lower_bound > upper_bound` contradictions**, **0 `reported_lower_bound >
  upper_bound` contradictions**, and **0 claim contradictions**. The tightest open gaps
  in $325\ldots1024$ are $0.047655095400$ on the verified lane ($n = 1020$, trivial
  grid) and $0.043172742797$ on the reported lane ($n = 1018$, trivial grid).

## Independent Audit of the Eight `evand` Exact-Form Candidates ($n \le 324$)

### Verification Methodology

For each of the eight counts (88, 106, 126, 152, 177, 266, 267, and 301),
`audit_evand_exact_forms` loads the candidate polynomial $P(s) \in \mathbb{Z}[s]$ and
rational interval $[a, b]$ from `evand/square-packing` (`search/exact/cur/results.json`
for 88, 126, 266, 267, and 301; `search/exact/exact_forms.json` for 106, 152, and 177)
and the repository’s certified rational upper bound $s_{\mathrm{cert}} \in \mathbb{Q}$
from `packing/frontier/n-NNN.md`, then performs five independent mathematical checks:

1. **Normalization and irreducibility:** Confirms $\gcd(c_0, \ldots, c_d) = 1$
   (primitive), $c_d > 0$ (leading-positive), and irreducibility of $P(s)$ over
   $\mathbb{Z}$ via `sympy.Poly(P, s, domain=ZZ).is_irreducible` (hence irreducible over
   $\mathbb{Q}$ by Gauss’s lemma, proving $P$ is the minimal polynomial of its roots).
2. **Exact root isolation:** Verifies via exact integer
   Descartes/Vincent-Collins-Akritas sign-variation counting
   (`exact_side_register.isolates`) that $P$ has non-zero endpoint values and exactly
   one real root $s^{\ast}$ in `evand`’s published interval $(a, b)$, and independently
   isolates the same unique root in a symmetric rational bracket around
   $s_{\mathrm{cert}}$ of half-width $\delta = 10^{-12}$.
3. **100-digit root enclosure and Newton refinement:** Bisects $(a, b)$ in exact
   rational arithmetic (`exact_sides.enclosure`) to width $< 10^{-110}$, then runs
   Newton iterations in `mpmath` at dynamic working precision
   `work_dps = max(200, height + deg * (digits(s) + 1) + 160)` (200 to 346 decimal
   digits, preventing cancellation on degree-41, 63-digit-height polynomials) to confirm
   the root lies inside the exact enclosure and evaluate $\lvert P(s^{\ast})\rvert$.
4. **Exact soundness check ($s_{\mathrm{cert}} \ge s^{\ast}$):** Compares
   $s_{\mathrm{cert}}$ against $s^{\ast}$ both by exact algebraic sign
   (`exact_sides.compare`) and by computing the signed residual
   $s_{\mathrm{cert}} - s^{\ast}$ to 100 digits.
   Because every $s_{\mathrm{cert}}$ is an outward-rounded rational upper bound for the
   same packing basin and $s^{\ast}$ is irrational ($\deg \ge 2$), soundness requires
   strict inequality $s_{\mathrm{cert}} > s^{\ast}$.
5. **Register and evidential-tier cross-check:** Matches each polynomial text verbatim
   against
   [`exact-side-register.json`](../../../packing/frontier/exact-side-register.json),
   [`results.yaml`](../../../packing/frontier/results.yaml), and the retained
   `reported-catalogue.json`
   (`packing/resources/web/evand-exact-and-local-reports-2026-10-07/`).

### Complete Audit Results for All Eight Counts

All eight candidate polynomials pass every algebraic, isolation, residual, and soundness
check. Every count exhibits $s_{\mathrm{cert}} > s^{\ast}$ with relative gap
$(s_{\mathrm{cert}} - s^{\ast}) / s^{\ast} = 1.0 \times 10^{-20}$ (matching Evan
Daniel’s standard $1 + 10^{-20}$ outward rational dilation rounded at 30 decimal
places):

| $n$ | Source File | Deg | Height | Prim / LC+ / Irred / Iso | `work_dps` | $\lvert P(s^{\ast})\rvert$ | Exact Gap $s_{\mathrm{cert}} - s^{\ast}$ | Rel. Gap | Repo Register / Evidential Tier |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 88 | `cur/results.json` | 7 | 7 | Y / Y / Y / Y | 200 | `1.199e-193` | `+9.88245103051e-20` | `1.0e-20` | `staged-house` (`T-193`, `V3/C3`, `think-ot5c`) |
| 106 | `exact_forms.json` | 32 | 35 | Y / Y / Y / Y | 291 | `6.847e-250` | `+1.08229080442e-19` | `1.0e-20` | Reported only (`T-121`, `V0/C0`, not in register) |
| 126 | `cur/results.json` | 2 | 3 | Y / Y / Y / Y | 200 | `2.09e-199` | `+1.17426406872e-19` | `1.0e-20` | `staged-house` (`T-193`, `V3/C3`, `think-ot5c`) |
| 152 | `exact_forms.json` | 40 | 52 | Y / Y / Y / Y | 332 | `3.289e-270` | `+1.28307188011e-19` | `1.0e-20` | Reported only (`T-122`, `V0/C0`, not in register) |
| 177 | `exact_forms.json` | 32 | 40 | Y / Y / Y / Y | 296 | `5.394e-251` | `+1.38229797342e-19` | `1.0e-20` | Reported only (`T-123`, `V0/C0`, not in register) |
| 266 | `cur/results.json` | 32 | 43 | Y / Y / Y / Y | 299 | `1.011e-251` | `+1.68230287509e-19` | `1.0e-20` | `staged-house` (`T-193`, `V3/C3`, `think-ot5c`) |
| 267 | `cur/results.json` | 41 | 63 | Y / Y / Y / Y | 346 | `4.588e-275` | `+1.68388152700e-19` | `1.0e-20` | `staged-house` (`T-193`, `V3/C3`, `think-ot5c`) |
| 301 | `cur/results.json` | 4 | 6 | Y / Y / Y / Y | 200 | `8.562e-196` | `+1.78466671929e-19` | `1.0e-20` | `staged-house` (`T-193`, `V3/C3`, `think-ot5c`) |

Selected exact 40-digit root prefixes (each rigorously enclosed to 100 decimal places in
the JSON output) and canonical `SquarePackingCase/v2` forms:

- **$n = 88$ (degree 7):**
  $s^{\ast} = 9.8824510304812468193284571556918969668693\ldots$, minimal polynomial
  $s^{7}-50s^{6}+934s^{5}-7232s^{4}+3189s^{3}+301350s^{2}-1756847s+3164362$.
- **$n = 106$ (degree 32):**
  $s^{\ast} = 10.8229080441328475550862078628886723275248\ldots$, leading coefficient
  2401, constant term `13989907516788220921545557126236897`. Polynomial and interval
  match `reported-catalogue.json` (`T-121`) identically.
- **$n = 126$ (degree 2):** $s^{\ast} = (15 + 6\sqrt{2})/2$, numerically
  $11.7426406871192851464050661726290942357090\ldots$, minimal polynomial
  $4s^{2}-60s+153$.
- **$n = 152$ (degree 40):**
  $s^{\ast} = 12.8307188009766099548655164554012486973365\ldots$, leading coefficient
  3603000625, height 52 digits.
  Polynomial and interval match `reported-catalogue.json` (`T-122`) identically.
- **$n = 177$ (degree 32):**
  $s^{\ast} = 13.8229797341694486000936530989389194393475\ldots$, leading coefficient
  2401, height 40 digits.
  Polynomial and interval match `reported-catalogue.json` (`T-123`) identically.
- **$n = 266$ (degree 32):**
  $s^{\ast} = 16.8230287507564759705405534237454448702252\ldots$, leading coefficient
  2401, height 43 digits.
  Note that `exact_forms.json` still prints the superseded Kingbird packing
  ($16.82306208283780464$, also degree 32), whereas `cur/results.json` holds the active
  `T-193` polynomial.
- **$n = 267$ (degree 41):**
  $s^{\ast} = 16.8388152699482622602660931895036575396753\ldots$, leading coefficient
  2229025112064, height 63 digits.
  Again `exact_forms.json` holds the superseded degree-4 Kingbird side
  ($16.84666719284348978$), whereas `cur/results.json` holds the active `T-193`
  polynomial.
- **$n = 301$ (degree 4):**
  $s^{\ast} = 17.8466671928434897829433145909582979088797\ldots$, minimal polynomial
  $4s^{4}-272s^{3}+6924s^{2}-78184s+330337$.

### Evidential Split and Promotion Requirements

The eight counts fall into two distinct evidential categories:

1. **Five verified staged houses (88, 126, 266, 267, and 301; `T-193`, `V3/C3`):** All
   five polynomials in `evand`’s `search/exact/cur/results.json` match the entries
   already decided and stored in
   [`exact-side-register.json`](../../../packing/frontier/exact-side-register.json)
   verbatim (`subject: staged-house`, `irreducible: decided`, `interval.basis: decided`,
   `house.relation: below`). Their full algebraic packing certificates were replayed
   under `E-evand-639-verify-exact-replay` and accepted by the review of 16 October 2026
   (`review-2026-10-16-evand-exact-sides-639.md`). Their `packing/frontier/n-NNN.md`
   files currently keep the rational houses (`algebraic_degree: 1` at 88, 126, 266, and
   267; `null` at 301) only because algebraic-side case adoption is staged under bead
   `think-ot5c`. No new mathematical verification is needed for these five counts;
   finishing `think-ot5c` closes parity automatically.
2. **Three reported-only exact forms (106, 152, and 177; `T-121`, `T-122`, `T-123`,
   `V0/C0`):** None of these three appears in `exact-side-register.json`. Our SymPy and
   100-digit `mpmath` audit verifies the algebraic side $s^{\ast}$ itself (primitivity,
   irreducibility over $\mathbb{Q}$, unique isolation, 100-digit enclosure, and strict
   ordering $s_{\mathrm{cert}} > s^{\ast}$), which rules out polynomial corruption,
   reducible factors, or outward-rounding contradictions.
   It does **not** verify that a feasible packing of $n$ unit squares exists at side
   $s^{\ast}$, because a minimal polynomial alone carries no packing geometry or
   KKT/resultant derivation.
   Promoting 106, 152, and 177 from reported (`V0/C0`) to verified (`V3/C3`) and
   admitting them to `exact-side-register.json` requires:
   - acquiring and pinning the upstream algebraic witness archives
     (`search/exact/minpoly/data/n-{106,152,177}.minpoly.json.gz`, each containing the
     field polynomial $f(t)$, root interval, exact side
     $S \in K = \mathbb{Q}[t]/(f(t))$, and all $n$ square poses over $K$) into a
     retained source packet;
   - replaying full exact algebraic feasibility over $K$ (verifying that $f$ is
     irreducible, $S$ matches the isolated root $s^{\ast}$ of $P(s)$, every square lies
     inside $[0, S]^2$, and every pair is disjoint via exact separating axes over $K$)
     on both the source checker (`verify_exact.py`) and an independent maintained
     checker (`devtools.check_algebraic_witness_independent` / `sqpack.field`), plus
     sharp negative controls; and
   - completing Stage 4 review so `T-121..T-123` can advance to `V3/C3` and enter
     `exact-side-register.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
