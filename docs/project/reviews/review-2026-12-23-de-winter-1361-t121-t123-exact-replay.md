# Exact Algebraic Geometry Replay for T-121, T-122 and T-123 ($n = 106, 152, 177$) and Quadratic-Form Audit (#1361): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** GitHub issue
[#1361](https://github.com/jlevy/squares/issues/1361) (“Pointer: an exact replay of the
packing geometry for T-121, T-122 and T-123 (n = 106, 152, 177)”, filed
2026-12-21T10:01:39Z by Joost de Winter, `@JoostdeWinter`, with attachment
`SquareMath-419-Replay.zip`). All packing and exact algebraic form credits belong to
Francisco Couzo (packing finder) and Evan Daniel (exact optima and algebraic
realizations from [#419](https://github.com/jlevy/squares/issues/419)); issue #1361
supplies a self-contained computational replay addressing the missing geometric evidence
flagged in the
[8 December 2026 exact-form parity audit](../research/research-2026-12-08-evand-exact-form-parity.md),
plus a secondary comparison of 41 quadratic forms from #419 against the standing
frontier.

**Reviewed at:** `jlevy/squares` `main` commit
`50611d022ddbb274ae1bc9d7872b6ed7a1bee0ad` (identical on all 48 tracked frontier,
catalogue, and checker paths to the archive’s pinned commit
`08087d53720f8e91101497bdc3f36a83ca5ba06f`).

**Verdict: accepted at $n = 106, 152, 177$ (`T-121`, `T-122`, `T-123`) for finite
feasibility and exact algebraic side identity.** Every geometric, algebraic, binding,
custody, and adversarial mutant check passed across all three independent verification
routes: Evan Daniel’s unchanged `verify_exact.py`, this repository’s unchanged
`devtools.check_algebraic_witness_independent` on converted centre-basis witnesses, and
the archive’s integer dyadic checker `fast.py`, backed by independent SymPy polynomial,
Sturm-isolation, conversion-rebinding, and 110-digit rational-enclosure checks.
No blocking findings were discovered; five non-blocking findings (`F1` through `F5`) are
recorded below. `T-121`, `T-122`, and `T-123` now meet all requirements to advance from
`V0/C0` to `V3/C3` (`S2` unchanged) and enter
[`exact-side-register.json`](../../../packing/frontier/exact-side-register.json).
`T-120` ($n = 102$, degree 8) was also verified as a feasible algebraic configuration,
strictly superseded by `T-193` ($1.34598 \times 10^{-3}$ smaller).
On the secondary 41-quadratic comparison against `main` (`50611d022d`), all 41 packings
pass `fast.py` and SymPy irreducibility and isolation checks; exactly 27 strictly beat
the standing rational ceilings (by $4.51 \times 10^{-36}$ at $n = 53$ up to
$7.23 \times 10^{-15}$ at $n = 150$) and match the reported radical forms verbatim,
while 14 are superseded by smaller packings.

**Reviewer:** blind Stage 4 verification subagent (Gemini, distinct system family from
the OpenAI tools cited in issue #1361 and from the Anthropic assistant cited on Evan
Daniel’s #419/#375 source), operating read-only on `jlevy/squares` under CPython 3.14.7.
This review writes no frontier or registry files and is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Authors

Joost de Winter, Evan Daniel, and Francisco Couzo: all three high-degree algebraic
packing certificates from #419 (`T-121` at $n = 106$, `T-122` at $n = 152$, `T-123` at
$n = 177$) were replayed locally in full across all three routes, audited line by line
for mathematical soundness, rebound independently in SymPy over $\mathbb{Q}[t]/(f)$,
compared pose-for-pose against the standing `T-098` rational certificates, and tested
against 15 archive controls plus 37 independent reviewer mutant executions across 6
mutation classes.

| Result | $n$ | Deg ($f$, $P$) | Pairs | Standing Rational Side Minus Exact Side $S^{\ast}$ | Rel. Gap | Route 1 (`verify_exact`) | Route 2 (`check_algebraic_witness_independent`) | Route 3 (`fast.py`) | Recommended Rungs |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| `T-121` | 106 | 32, 32 | 5,565 | $+1.08229080442 \times 10^{-19}$ | $1.0 \times 10^{-20}$ | `VALID` (512 eq, 2,508 gt, 5,234 disc) | pass (324 tested, 5,241 sweep, 232 touch) | pass (290 axis, 5,275 disc) | `V3/C3` (`S2`) |
| `T-122` | 152 | 40, 40 | 11,476 | $+1.28307188011 \times 10^{-19}$ | $1.0 \times 10^{-20}$ | `VALID` (856 eq, 3,584 gt, 10,974 disc) | pass (491 tested, 10,985 sweep, 398 touch) | pass (443 axis, 11,033 disc) | `V3/C3` (`S2`) |
| `T-123` | 177 | 32, 32 | 15,576 | $+1.38229797342 \times 10^{-19}$ | $1.0 \times 10^{-20}$ | `VALID` (1,042 eq, 4,118 gt, 14,994 disc) | pass (572 tested, 15,004 sweep, 493 touch) | pass (531 axis, 15,045 disc) | `V3/C3` (`S2`) |
| `T-120` | 102 | 8, 8 | 5,151 | $-1.34598374447 \times 10^{-3}$ | $-1.27 \times 10^{-4}$ | `VALID` (306 eq, 2,614 gt, 4,829 disc) | not converted | pass (251 axis, 4,900 disc) | superseded by `T-193` |

Things for the authors to note:

- **No licence notice on the newly authored scripts (`F1`).** `LICENSE-Daniel.txt` (MIT)
  covers Evan Daniel’s 47 upstream files and `LICENSE-Squares.txt` (MIT / CC BY 4.0)
  covers the Squares Project files, but no licence file or header covers the 9 new
  Python scripts and 3 prose notes written for this replay.
  Adding an explicit MIT header or `LICENSE` file would clarify reuse; it does not block
  `T-121`..`T-123` promotion because the upstream algebraic witnesses and the project’s
  independent checker are already MIT-licensed.
- **AI-disclosure discrepancy (`F2`).** Issue #1361 states “GPT-6.3 Astra did the work.”
  whereas `README.md` states “Codex prepared the review and new scripts.”
  and `REPLY.md` states “OpenAI Codex”.
  Both statements are recorded verbatim here without inference.
- **Converted `Witness/v2` metadata (`F3`).** As `METHOD.md` notes,
  `witnesses/{106,152,177}.json.gz` omit the full publication-schema envelope fields
  (such as `claim` metadata); they load and pass
  `devtools.check_algebraic_witness_independent` cleanly, and regenerating them with
  `convert.py` reproduces byte-identical decompressed JSON payloads.

## Custody, Licensing, and Attribution

`SquareMath-419-Replay.zip` was fetched from
`https://github.com/user-attachments/files/36643322/SquareMath-419-Replay.zip` into
external scratch storage and audited before running any script:

- **Archive digest:** 2,870,240 bytes, SHA-256
  `f19e300238b33ed26c33ec48239b155fb9612125fd11b77ad0cbc82ee7cbfe65`.
- **Internal manifest:** 83 extracted files in total (82 payload files plus
  `SHA256SUMS`); 82 of 82 entries in `SHA256SUMS` match their extracted bytes with 0
  mismatches. Every individual file’s byte length and SHA-256 digest is recorded in
  `custody.json`.
- **Upstream `evand/square-packing` custody:** All 47 Git blob SHA-1 digests in
  `source-blobs.json` (45 `data/*.gz` archives, `verify_exact.py`, and
  `exact_forms.json`) match both local bytes and upstream GitHub trees at both pinned
  commits:
  - `f58a01774a733b232a88576470332185d8d11641` (`s12/search/exact`): 47 of 47 blobs
    matched, 0 mismatches.
  - `6bbae379d23bd4a1d893f33fb254489eeb2cc3c0` (`search/exact`): 47 of 47 blobs matched,
    0 mismatches.
- **`jlevy/squares` custody:** All 48 Git blob SHA-1 digests in `squares-blobs.json` (45
  `packing/frontier/n-*.md` case files, `check_algebraic_witness_independent.py`,
  `sqpack/yamlio.py`, and `reported-catalogue.json`) match local Git history at both
  `08087d53720f8e91101497bdc3f36a83ca5ba06f` (the archive pin) and
  `50611d022ddbb274ae1bc9d7872b6ed7a1bee0ad` (live `main` HEAD), with 0 diffs between
  the two commits on any of those 48 paths (`F4`).
- **Byte-for-byte checker and catalogue equality:** `independent.py`,
  `sqpack/yamlio.py`, `register.json`, and `verify_exact.py` in the zip are
  byte-for-byte identical to the repository’s copies at
  `packing/devtools/check_algebraic_witness_independent.py`,
  `packing/src/sqpack/yamlio.py`,
  `packing/resources/web/evand-exact-and-local-reports-2026-10-07/reported-catalogue.json`,
  and
  `packing/resources/web/evand-exact-and-local-reports-2026-10-12/source/search/exact/verify_exact.py`
  (SHA-256 `a0f38ca87c13c7e1b1d6ca99d69adea47df6008a645e3b4dbb79e8e0af35bab4`).
- **Licensing and credit:** `LICENSE-Daniel.txt` preserves Evan Daniel’s MIT licence
  (`Copyright (c) 2026 Evan Daniel`). `LICENSE-Squares.txt` preserves Joshua Levy’s MIT
  (code) and CC BY 4.0 (data/prose) terms.
  No licence accompanies the 9 new replay scripts or 3 prose files authored for Joost de
  Winter (`F1`). Issue #1361 and `README.md` properly keep all packing and exact-form
  credits with Francisco Couzo and Evan Daniel.

## Mathematical Audit of All Three Verification Routes

### Route 1: Evan Daniel’s `verify_exact.py`

`verify_exact.py` (323 lines, Python standard library `fractions.Fraction` only) was
previously audited line by line in the
[16 October 2026 Stage 4 review of T-193](review-2026-10-16-evand-exact-sides-639.md)
and verified here as byte-identical to that audited copy.
It narrows `t_interval` with 200 outward-rounded bisections at scale $2^{-400}$,
evaluates all coordinates and separating-line margins with outward-rounded rational
intervals, proves touching incidences as exact zero remainders in $\mathbb{Q}[t]/(f)$
with strictly positive denominators $\prod(1 + u^2)$, checks $P(S) \equiv 0 \pmod f$,
encloses $S(t^{\ast}) \in [S_a, S_b]$, and certifies strict monotonicity of $P$ on
$[S_a, S_b]$. As noted in `RE-5` of the `T-193` review, its side and root checks use
`assert`, so it must always run without `-O`; our replay ran
`python3 -I verify_exact.py` (assertions enabled, `PYTHONOPTIMIZE` ignored).

### Route 2: Project’s `devtools.check_algebraic_witness_independent`

This repository’s maintained independent checker
([`check_algebraic_witness_independent.py`](../../../packing/devtools/check_algebraic_witness_independent.py))
shares no arithmetic, root-isolation, or geometry code with `verify_exact.py` or
`fast.py`. It isolates the unique real root of the field polynomial via a square-free
Sturm sequence, refines the root interval by 160 exact rational bisections, encloses
field elements using exact rational mean-value bounds (falling back to polynomial `gcd`
after 400 bisections), checks exact unit-vector and orthogonality identities
($c^2 + s^2 = 1$) for every square, verifies all $4n$ corner coordinates lie in
$[0, S]^2$, sweeps exact centre boxes with reach $3/2 > \sqrt{2}$, and decides every
remaining pair via exact separating-axis projections over the four edge normals.
Because `check_algebraic_witness_independent` operates directly on the field side
$S \in K$ without reading $P(s)$, binding $S$ to the minimal polynomial $P$ and binding
the converted `(center, basis)` poses to Daniel’s `(x, y, u, m)` poses are verified
separately (below).

### Route 3: Archive’s Integer Checker `fast.py`

We audited all 209 lines of `fast.py` adversarially before trusting its outputs:

1. **Outward-rounded dyadic arithmetic (`B = 384`, `M = 1 << 384`).** In
   `multbox(a, b, c, d)`, `min(t) >> B` computes $\lfloor \min(t) / 2^{384} \rfloor$ and
   `-((-max(t)) >> B)` computes $\lceil \max(t) / 2^{384} \rceil$. In `box(p, a, b)`,
   all denominators `d` remain strictly positive (`lcm` of `Fraction.denominator`,
   positive products, and `fac = f[-1] // g > 0` because `isolate` requires
   `poly[-1] > 0`); `x*M // d` rounds down and `hi -= (-x*M) // d` adds
   $\lceil x M / d \rceil$. Every dyadic enclosure is rigorously outward-rounded.
2. **Root isolation (`isolate`).** `isolate` maps $[a, b]$ outward onto $[x/M, y/M]$ and
   bounds $P'$ over $[x/M, y/M]$ via interval Horner.
   When unshifted Horner straddles zero, lines 94–103 construct the exact shifted
   polynomial $Q(z) = M^{\deg P'} P'((x+z)/M)$ in powers of $z \in [0, y-x]$ and require
   $\lvert Q(0)\rvert > \sum_{i \ge 1} \lvert Q_i\rvert (y-x)^i$. Combined with exact
   endpoint sign checks
   $\operatorname{sg} \cdot P(a) < 0 < \operatorname{sg} \cdot P(b)$, this proves $P$ is
   strictly monotone on $[x/M, y/M] \supseteq [a, b]$ with a unique simple root inside
   $(a, b)$, then bisects exactly to width $1/M$.
3. **Side-root binding.** `verify` requires $0 < a \le S.l/M \le S.r/M \le b$ and
   reduces $P(S) \equiv 0 \pmod f$ using exact integer polynomial arithmetic with common
   positive denominators (`mul` scales the vector and denominator together by
   `f[-1] // gcd(z, f[-1]) > 0`). Since $P$ has a unique root $s^{\ast}$ in $[a, b]$ and
   $S(t^{\ast}) \in [a, b]$ satisfies $P(S(t^{\ast})) = 0$, $S(t^{\ast}) = s^{\ast}$
   identically.
4. **Unnormalized geometry (`enough`, wall check, `axis`).** For half-angle parameter
   $u \in K$, $A = 1 - u^2$, $C = 2u$, and $h = 1 + u^2 > 0$ satisfy $A^2 + C^2 = h^2$,
   avoiding field inversion.
   Because a square is invariant under $90^{\circ}$ quarter turns, omitting `m`
   preserves the square geometrically (while `binding.py` and our SymPy audit check
   `m % 4` when binding the converted basis vectors).
   Containment $g \ge (\lvert A\rvert + \lvert C\rvert)/(2h)$ for
   $g \in \{x, y, S-x, S-y\}$ multiplies through by $2h > 0$ to
   $2gh \ge \lvert A\rvert + \lvert C\rvert$. For non-overlap, disjoint circumdiscs hold
   whenever `dx*dx + dy*dy >= 2*M*M` using strictly conservative lower bounds
   `dx = max(x.l - X.r, X.l - x.r, 0)` and `dy`. Otherwise `axis` tests
   $(2\,\text{proj} - h) k \ge \lvert AD + CE\rvert + \lvert CD - AE\rvert$ where `proj`
   is negated if `proj.r < 0`; in every branch
   $\text{proj} \le \lvert \text{proj}\rvert$ and $h, k > 0$, so `enough` is strictly
   sufficient. Inside `enough`, `all((base + u + v).ok() ...)` accepts only when `l >= 0`
   or the exact remainder mod $f$ is identically zero.
   No binary floating-point operation enters any decision.

## Local Replay Results and Timings

All replays ran locally under the repository’s CPython 3.14.7 environment on an
untouched working copy in external scratch space:

| Run | Command / Module | Scope | Wall Time | Result | Agreement with Archive Receipts |
| --- | --- | --- | ---: | --- | --- |
| Route 1 (source) | `python3 -I verify_exact.py data/102.gz data/106.gz data/152.gz data/177.gz` | 4 highlighted counts | 84.96 s (53.21 s user) | 4 / 4 `VALID`, exit 0 | Character-for-character identical to `receipts/producer.log` |
| Route 2 (project) | `devtools.check_algebraic_witness_independent` (from repo `packing/`) | `witnesses/{106,152,177}.json.gz` | 221.98 s total (76.65 s, 82.56 s, 62.77 s) | 3 / 3 `verification_passed: true` | All counts (`pairs_tested`, `pairs_separated_by_sweep`, `touching_pairs`, `root_bisections: 160`, `gcd_decisions: 0`) match `receipts/project-{106,152,177}.json` |
| Route 3 (full) | `python3 replay.py` (`compare`, `binding`, `controls`) | All 45 forms, 939,200 pairs, 15 controls | 13.437 s (8.445 s process) | `PASS`, exit 0 | Regenerated `comparison.csv` byte-identical to archive |
| Route 3 (focused) | `python3 fast.py 106 152 177` | `T-121`, `T-122`, `T-123` | 5.162 s (1.94 s user) | 3 / 3 `PASS` | Matches `receipts/fast.log` pair splits |
| Irreducibility | `python3 algebra.py` | All 45 field & side polynomials | 0.64 s (0.43 s user) | 45 / 45 `PASS` | Output identical to `receipts/algebra.log` |
| Snapshot audit | `python3 frontier.py <repo>` | 48 blobs & 45 `current.json` rows | < 1 s | `PASS` at `08087d5372` | 0 diffs to `main` `50611d022d` |
| Conversion regen | `python3 convert.py` | `witnesses/{106,152,177}.json.gz` | 5.77 s (2.78 s user) | 3 / 3 regenerated | Decompressed JSON payloads byte-identical (3,716,723 B, 378,274 B, 1,599,365 B; gzip OS byte 3 vs 255 only) |

## Independent Algebraic, Binding, Gap, and Lineage Audits

Independently of the archive’s scripts, our review script (`reviewer_audit.py`, 23.10 s
wall) verified every algebraic and relational claim directly against `data/*.gz`,
`witnesses/{106,152,177}.json.gz`, `reported-catalogue.json`, the live
`packing/frontier/n-*.md` records at `50611d022d`, and the standing `T-098` rational
certificates:

1. **Strict polynomial minimality and isolation (all 45 counts):** For all 45 field
   polynomials $f(t)$ and all 45 side polynomials $P(s)$, SymPy `factor_list` over
   $\mathbb{Z}$ confirmed content $1$ (primitive), positive leading coefficient, exactly
   one irreducible factor of multiplicity $1$ and full degree (ruling out perfect
   powers), squarefreeness ($\deg \gcd(P, P') = 0$), nonzero endpoint evaluations, and
   Sturm root count equal to $1$ on each stated open interval.
   Over $\mathbb{Q}[t]/(f)$, SymPy confirmed $P(S) = 0 \pmod f$ at all 45 counts, and
   110-digit exact rational bisection confirmed $S(t^{\ast})$ lies inside `S.interval`
   and matches the unique root of $P$. For `102`, `106`, `152`, and `177`, `S.poly` and
   `S.interval` match `reported-catalogue.json` (`new_form_claims`) verbatim.
2. **Independent conversion binding (`n = 106, 152, 177`):** Using SymPy polynomial
   reduction modulo $f$, every square in `witnesses/{106,152,177}.json.gz` was verified
   to match `data/{106,152,177}.gz` on index, centre $(x, y)$, side $S$, field
   polynomial $f$ (descending), and `t_interval`, and across all distinct frame
   encodings (12 at $n = 106$, 6 at $n = 152$, 9 at $n = 177$) satisfied
   $(1 + u^2) c_w \equiv c_{\text{rot}} \pmod f$,
   $(1 + u^2) s_w \equiv s_{\text{rot}} \pmod f$, and $c_w^2 + s_w^2 \equiv 1 \pmod f$.
3. **Exact side prefixes, heights, and gaps against standing `main` (`50611d022d`):**

| $n$ | Result | Deg | Height ($P$, $f$) | Leading Coeff ($P$) | 40-Digit Exact Side Prefix $S^{\ast}$ | Standing Side Minus $S^{\ast}$ | Max Centre Disp. vs `T-098` Cert | Max Centre Disp. vs Atlas `known-best` |
| ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 106 | `T-121` | 32 | 35, 21 | `2401` | `10.8229080441328475550862078628886723275248` | $+1.08229080442 \times 10^{-19}$ | $2.512 \times 10^{-15}$ | $4.365 \times 10^{-4}$ |
| 152 | `T-122` | 40 | 52, 13 | `3603000625` | `12.8307188009766099548655164554012486973366` | $+1.28307188011 \times 10^{-19}$ | $9.930 \times 10^{-16}$ | $3.005 \times 10^{-6}$ |
| 177 | `T-123` | 32 | 40, 11 | `2401` | `13.8229797341694486000936530989389194393475` | $+1.38229797342 \times 10^{-19}$ | $2.047 \times 10^{-14}$ | $1.414 \times 10^{-4}$ |

4. **Pose lineage settled cleanly:** Comparing the 120-digit evaluated algebraic centres
   directly against the retained `T-098` exact rational certificates
   (`packing/resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-{106,152,177}.cert`)
   under optimal Hungarian pairing yields maximum Euclidean centre displacements of
   $2.51 \times 10^{-15}$ ($n = 106$), $9.93 \times 10^{-16}$ ($n = 152$), and
   $2.05 \times 10^{-14}$ ($n = 177$) — confirming that `T-121`, `T-122`, and `T-123`
   are the exact algebraic realizations of the standing `T-098` packings (Francisco
   Couzo’s configurations refined to exact optima by Evan Daniel, previously rounded
   outward by $1 + 10^{-20}$).

## Negative Controls and Independent Adversarial Mutants

1. **Archive negative controls (`controls.py`):** All 15 controls (5 per count at
   $n = 106, 152, 177$: wall shift $-10^{-50}$, pair overlap $+10^{-50}$, side shift
   $+10^{-50}$ inside `S.interval`, side polynomial constant term $+1$, and missing
   square) were replayed and rejected at their exact expected checks inside `replay.py`.
2. **Independent reviewer mutants (`mutants_receipt.json`, 988.99 s wall):** Because
   `controls.py` exercises `fast.py` only, we constructed 6 sharp adversarial mutation
   classes (`M1`–`M6`) and executed **37 targeted mutant checks across all three
   verification routes** (`fast.py`: 15/15 rejected; `verify_exact.py`: 15/15 rejected;
   `devtools.check_algebraic_witness_independent`: 7/7 rejected):

| Mutant | Perturbation | Counts Tested | `fast.py` Rejection | `verify_exact.py` Rejection | `check_algebraic_witness_independent` Rejection |
| --- | --- | --- | --- | --- | --- |
| `M1` | Subtract $10^{-40}$ from constant term of $S \in K$ | 106, 152, 177 | 3/3 (`P(S) nonzero`) | 3/3 (`p(S) != 0 mod f`) | 1/1 at $n = 177$ (`20 squares leave the container`) |
| `M2` | Shift square 0 $x$ by $-10^{-40}$ (left wall) | 106, 152, 177 | 3/3 (`wall 0`) | 3/3 (`square 0: corner outside the box`) | 1/1 at $n = 106$ (`1 squares leave the container: 1`) |
| `M3` | Shift square 0 $x$ by $+10^{-40}$ (pair overlap) | 106, 152, 177 | 3/3 (`pair 0 1` / `pair 0 41` / `pair 0 1`) | 3/3 (`no separating line proved`) | 1/1 at $n = 152$ (`1 overlapping pairs: squares 1 and 42 overlap`) |
| `M4` | Increment constant term of $P(s)$ (+1, source) and $f(t)$ (+1, witness) | 106, 152, 177 | 3/3 (`root not bracketed`) | 3/3 (`p(S) != 0 mod f`) | 3/3 (`the isolating interval holds no single root`) |
| `M5` | Add $10^{-40}$ to square 0 angle parameter $u$ | 106, 152, 177 | 3/3 (`wall 0`) | 3/3 (`square 0: corner outside the box`) | n/a (half-angle source format) |
| `M6` | Add $10^{-40}$ to square 1 basis $c$ in `Witness/v2` | 106 | n/a (witness format) | n/a (witness format) | 1/1 at $n = 106$ (`first/second axis is not a unit vector; 1 squares leave the container`) |

Every executed mutation — including $10^{-40}$ perturbations completely invisible to
binary64 arithmetic — was cleanly refused.

## Secondary Audit: The 41 Quadratic Forms from #419 Against `main` (`50611d022d`)

Our independent audit compared all 41 quadratic-side packings from Evan Daniel’s #419
request directly against the live frontier records at
`50611d022ddbb274ae1bc9d7872b6ed7a1bee0ad` (which are unchanged from `08087d5372` on all
45 audited counts):

- **All 41 configurations are feasible and algebraically certified by Route 3
  (`fast.py`) plus SymPy:** Every field polynomial ($n = 53$ has degree 4; the other 40
  have degree 2) and every side polynomial (all 41 degree 2) is primitive,
  leading-positive, irreducible over $\mathbb{Q}$, squarefree, and uniquely isolated
  with $P(S) = 0 \pmod f$, and all 41 packings pass `fast.py`.
- **27 strictly beat the standing verified rational side on `main`:**
  `53, 101, 104, 122, 124, 125, 145, 148, 149, 150, 151, 170, 173, 174, 197, 200, 201, 203, 226, 231, 233, 257, 265, 290, 291, 294, 296`.
  - Gaps range from $+4.50579 \times 10^{-36}$ at $n = 53$
    ($\frac{13}{2} + \frac{1}{2}\sqrt{7}$) up to $+7.23159 \times 10^{-15}$ at $n = 150$
    ($5 + \frac{11}{2}\sqrt{2}$), confirming issue #1361’s “at most 7.2e-15” headline
    (exact maximum $7.23159071202 \times 10^{-15}$).
  - At all 27 counts, the closed-form quadratic radical already recorded on the reported
    upper-bound lane in `packing/frontier/n-*.md` was symbolically verified to be the
    exact root $S^{\ast}$ of $P(s)$ in its stated interval.
- **14 are superseded by smaller verified packings on `main`:**
  `109, 147, 176, 202, 204, 227, 229, 232, 234, 260, 262, 264, 298, 299` (with deficits
  ranging from $-4.58 \times 10^{-4}$ at $n = 109$ to $-2.92 \times 10^{-2}$ at
  $n = 299$).
- **Scope note (`F5`):** In `SquareMath-419-Replay.zip`, the 41 quadratic packings were
  checked by `fast.py` and `algebra.py`, not converted to `Witness/v2` or run through
  `devtools.check_algebraic_witness_independent`. Adopting the 27 tighter quadratic
  exact forms into case records and `exact-side-register.json` belongs to the exact-side
  adoption track (`think-ot5c` / [#811](https://github.com/jlevy/squares/issues/811)),
  where pinning Evan Daniel’s MIT archives and running `verify_exact.py` or
  `devtools.check_algebraic_witness_independent` will complete second-route coverage.

## Findings

All five findings are non-blocking:

- **F1 (minor — licence gap on newly authored replay scripts):**
  `SquareMath-419-Replay.zip` includes `LICENSE-Daniel.txt` (MIT) and
  `LICENSE-Squares.txt` (MIT / CC BY 4.0) but no licence file or header covering the 9
  newly authored Python scripts (`fast.py`, `replay.py`, `compare.py`, `binding.py`,
  `controls.py`, `algebra.py`, `convert.py`, `project.py`, `frontier.py`) or 3 prose
  notes. Non-blocking for `T-121`..`T-123` because the mathematical certificates are Evan
  Daniel’s MIT-licensed upstream archives and the two primary routes (`verify_exact.py`
  and `devtools.check_algebraic_witness_independent`) are already MIT-licensed.
- **F2 (minor — AI-disclosure discrepancy):** Issue #1361 states “GPT-6.3 Astra did the
  work.” while `README.md` states “Codex prepared the review and new scripts.”
  and `REPLY.md` states “AI assistance was used for the implementation, execution and
  preparation of this replay with OpenAI Codex.”
  Recorded verbatim without inference.
- **F3 (note — minimal `Witness/v2` envelope):** `witnesses/{106,152,177}.json.gz` omit
  full publication-schema fields (`claim`/provenance), as `METHOD.md` discloses.
  They are valid inputs to `devtools.check_algebraic_witness_independent` and rebind
  identically to Evan Daniel’s archives.
- **F4 (note — snapshot currency):** The archive pins `jlevy/squares` at `08087d5372`;
  verified against `main` `50611d022d` with zero diff across all 48 referenced
  repository files.
- **F5 (note — secondary 41-quadratic route depth):** Only `T-121`, `T-122`, and `T-123`
  received full three-route exact verification in the archive (`verify_exact.py`,
  `devtools.check_algebraic_witness_independent`, and `fast.py`); the 41 quadratic forms
  were verified in the archive via `fast.py` + `algebra.py` only.

## Rungs and Proposed Record Changes

This review changes no repository files; the records lane may apply the following
promotions:

- **`T-121` ($n = 106$), `T-122` ($n = 152$), `T-123` ($n = 177$):** Promote from
  `V0/C0` to **`V3/C3`** (`S2` unchanged).
  Clear `unfinished_confirmations` (the exact source geometry is now acquired, bound to
  `T-098` to within $2.05 \times 10^{-14}$, and independently verified across three
  exact algebraic routes plus SymPy minimality and 37 adversarial mutants).
  Keep packing and algebraic-form attribution with Francisco Couzo and Evan Daniel, and
  credit Joost de Winter / issue #1361 for the replay pointer and third-route check.
- **`exact-side-register.json`:** Admit `n = 106` (degree 32), `n = 152` (degree 40),
  and `n = 177` (degree 32) as `staged-house` entries alongside the five `T-193` staged
  houses (`88, 126, 266, 267, 301`), closing the exact-form parity gap documented in
  [research-2026-12-08-evand-exact-form-parity.md](../research/research-2026-12-08-evand-exact-form-parity.md)
  for bead `think-ot5c` / [#811](https://github.com/jlevy/squares/issues/811).
- **`T-120` ($n = 102$):** Optional promotion to `V3/C3` as a verified *superseded*
  configuration (`S2`; `T-193` holds the house $1.34598 \times 10^{-3}$ lower), or leave
  superseded with a pointer to this review.
- **27 tighter quadratic forms:** Track under `think-ot5c` /
  [#811](https://github.com/jlevy/squares/issues/811) for exact-side adoption rather
  than opening a separate result entry for #1361, since all 27 come from Evan Daniel’s
  #419 catalogue.
- **`V4/C4` is not supported:** This is an AI review with no human oversight record, and
  no Lean kernel replay was performed.

## Trust Boundaries and What This Review Does Not Establish

| Route | Arithmetic and Algebra | Shares with the Others |
| --- | --- | --- |
| `verify_exact.py` (Evan Daniel, MIT) | Outward-rounded `Fraction` intervals at $2^{-400}$ + lazy fractions over $\mathbb{Q}[t]/(f)$; corner-to-side-line separation | Separating-axis geometry, CPython 3.14.7 |
| `devtools.check_algebraic_witness_independent` (project, MIT) | Square-free Sturm isolation, 160-bit exact bisection, exact rational mean-value enclosures, polynomial `gcd`, unit-basis `Witness/v2` SAT | Separating-axis geometry, CPython 3.14.7 |
| `fast.py` (archive) | Outward-rounded integer dyadic boxes at $2^{384}$, shifted-derivative isolation, unnormalized axes $(A, C, h)$ without inversion, lazy common-denominator reduction mod $f$ | Separating-axis geometry, CPython 3.14.7 |
| Independent SymPy audit (`reviewer_audit.py`) | `factor_list` irreducibility, squarefreeness, Sturm counts, exact $P(S) \equiv 0 \pmod f$, 110-digit rational bisection, SymPy conversion binding | SymPy 1.14.0, mpmath, CPython 3.14.7 |

This review establishes **finite packing feasibility and exact algebraic side identity
only** ($s(106) \le \alpha_{106}$, $s(152) \le \alpha_{152}$,
$s(177) \le \alpha_{177}$). It proves no global optimality, no local minimality, no
rigidity (all three standing configurations are already recorded as `not-rigid`), no
lower bound, and no Lean formalization.

## Companion OR-18 Staged Receipts

Compact, path-hygienic JSON receipts accompanying this review (containing zero
third-party source or witness bytes and zero local filesystem paths):

- `SUMMARY.json`: verdicts, recommended rungs, gaps, and findings index.
- `custody.json`: zip and 83-file SHA-256 manifest, upstream Git blob audits
  (`evand/square-packing` and `jlevy/squares`), licence and AI-disclosure audit.
- `replay_receipts.json`: full timings and outputs for all three routes, conversion
  binding, SymPy polynomial audit, `T-098` pose lineage, and 41-quadratic comparison vs
  `main` (`50611d022d`).
- `mutants_receipt.json`: 15 archive `controls.py` rejections and 37 independent
  reviewer mutant rejections (`M1`–`M6`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
