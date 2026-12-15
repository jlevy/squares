# Blind Stage 4 Review Plan and Controls: Issues #1247 and #1248

Blind Stage 4 mathematical review plan for two submissions by Joost de Winter
(`JoostdeWinter`):

- **Issue #1247** (*Exact polynomials for the sides of the 206, 240 and 292 packings*):
  - $n = 206$ (referencing issue `#1243`, Evan Daniel): degree 508, real root 15 of 28,
    side `14.860133426995764005…`
  - $n = 240$ (referencing issue `#1135`, Evan Daniel, standing house `T-350`): degree
    1,566, real root 35 of 64, side `15.964593587536680095…`
  - $n = 292$ (referencing issue `#1243`, Evan Daniel): degree 59, real root 4 of 7, side
    `17.589053943331050005…`
  - Claimed archive:
    `JoostdeWinter/square-packing:attachments/Squaremath-Polynomials-206-240-292.zip`
- **Issue #1248** (*Exact polynomials for the sides of the 71, 273, 304 and 308
  packings*):
  - $n = 71$ (Thomas Schadt, issue `#1127`): degree 13,708, real root 101 of 148, side
    `8.944071557570315506…`
  - $n = 273$ (Evan Daniel, issue `#1135`, standing house `T-353`): degree 8,544, real
    root 25 of 102, side `16.978119363430111979…`
  - $n = 304$ (Evan Daniel’s `T-273`, exact realization in issue `#1223`): degree 26,910,
    real root 220 of 262, side `17.920944093340242061…`
  - $n = 308$ (Evan Daniel, issue `#1135`, standing house `T-354`): degree 11,576, real
    root 286 of 436, side `17.995554047368946460…`
  - Claimed archives:
    `JoostdeWinter/square-packing:attachments/Squaremath-Polynomials-71-273-304.zip` and
    `JoostdeWinter/square-packing:attachments/Squaremath-Polynomials-308.zip`

Written 2026-12-14 on `main` commit `30d54c2f91`, **before opening any attachment or
cloning `JoostdeWinter/square-packing`**.

## What Was Read Before This Plan

- The lane brief, `AGENTS.md`, `packing/campaign/result-import.md` (Stage 4), and
  Practical Prose guidelines (`common-doc-guidelines.md`, `ai-prose-corrections.md`).
- Prior exact-polynomial Stage 4 reviews as format precedents:
  `review-2026-12-06-de-winter-1128-1129-exact-polys.md`,
  `review-2026-12-08-de-winter-1127-n227-exact-poly.md`, and the plan structure of
  `de-winter-1223-review-2026-12-13/programs/plan.md`.
- GitHub issue bodies and comments for `#1247`, `#1248`, and `#1243` (saved here as
  `issue-1247.json` and `issue-1248.json`).
- Standing local records on `main` (`30d54c2f91`): `packing/frontier/n-071.md`,
  `n-206.md`, `n-240.md`, `n-273.md`, `n-292.md`, `n-304.md`, `n-308.md`,
  `packing/frontier/results.yaml` (`T-273`, `T-350`, `T-353`, `T-354`, `T-363`, `T-378`),
  and `packing/frontier/exact-side-register.json`.

**Not read:** None of the three ZIP archives (`Squaremath-Polynomials-206-240-292.zip`,
`Squaremath-Polynomials-71-273-304.zip`, `Squaremath-Polynomials-308.zip`), no files or
commits in `JoostdeWinter/square-packing`, and no author verification scripts, C++ code,
or logs.

## Hypotheses Required for Acceptance

For each of the seven claimed cases ($n \in \{206, 240, 292, 71, 273, 304, 308\}$):

- **H1. Polynomial integrity and primitivity.** $P_n(W) \in \mathbb{Z}[W]$ has the exact
  claimed degree $d$, content $\gcd_k(|a_k|) = 1$, nonzero leading coefficient, and is
  square-free.
- **H2. Irreducibility over $\mathbb{Q}$.** $P_n(W)$ is irreducible in $\mathbb{Q}[W]$,
  established independently by clean-room Dedekind subset-sum exclusion on fresh
  unramified primes ($p \nmid a_d$ and $\gcd_{\mathbb{F}_p[W]}(P_n, P_n') = 1$) and/or
  independent FLINT factorization in a scratch venv.
- **H3. Global real-root count, ordinal, and side agreement.** The exact total number of
  real roots of $P_n(W)$ equals the claimed count; the claimed ordinal root $W^*$ is
  isolated in a certified rational/interval bracket with opposite endpoint signs and
  $P_n'(W) \neq 0$ throughout; and $W^*$ agrees with the claimed decimal expansion and
  sits in the expected exact relation to the referenced packing’s side:
  - `#1247` $n = 206, 292$: matches Evan Daniel’s open `#1243` packings (strictly below
    the `#1243` rational upper bounds, and strictly below `main`’s standing houses).
  - `#1247` $n = 240$: matches Evan Daniel’s registered `T-350` (`#1135`) packing.
  - `#1248` $n = 71$: matches Thomas Schadt’s standing house (`Kingbird` / `#1127`).
  - `#1248` $n = 273$: matches Evan Daniel’s registered `T-353` (`#1135`) packing.
  - `#1248` $n = 304$: matches Evan Daniel’s registered `T-273` (`#1223` exact
    realization).
  - `#1248` $n = 308$: matches Evan Daniel’s registered `T-354` (`#1135`) packing — and
    explicitly does **not** match `#1243`’s newer smaller packing (`17.993415893337`).
- **H4. Full symmetric Galois group $G = S_d$.** Independently certified on fresh
  unramified primes disjoint from any author witness primes (as well as cross-checking
  the author’s primes) via Dedekind’s theorem and Jordan’s theorem: transitivity (from
  H2), a prime cycle of length $\ell$ with $d/2 < \ell \le d - 3$ (forcing primitivity
  and $A_d \le G$ by Jordan’s theorem, or a verified transposition plus $(d-1)$-cycle),
  and an odd Frobenius permutation $(d - r) \equiv 1 \pmod 2$ (forcing $G = S_d$).
- **H5. Contact system, packing feasibility, and algebraic bridge.** Where the archive
  retains a contact system, coordinate reconstruction, or elimination bridge:
  - Krawczyk unique zero certification and zero-tolerance geometry check ($4n$ walls,
    $\binom{n}{2}$ pairs, unit-square orientations, pose identity against the referenced
    packing).
  - Algebraic bridge from the contact system to $P_n(W)$: replayed deterministically in
    clean-room code where compute fits within seconds to a few minutes; otherwise
    independently sampled at fresh unramified primes / non-root evaluation points, with
    exact timing and cost pricing for full deterministic replay, and with any epistemic
    gap recorded transparently (as in `review-2026-12-06-de-winter-1128-1129-exact-polys.md`
    F-1).
- **H6. Provenance, custody, licensing, and cross-issue dependencies.** Upstream commit
  pin, archive and inner `SHA256SUMS` verification, OR-18 archive sizes, licence audit,
  AI-authorship disclosure, and cross-issue dependency mapping (`#1243` for `#1247`’s
  `206` and `292`; `#1135` vs `#1243` for `#1248`’s `308`).

## Planned Clean-Room Verification Suite

All clean-room checkers will be written strictly from mathematical definitions and
archive data schemas (README/JSON/raw data formats only — never reading author Python or
C++ verification code until after findings are frozen).

1. **Polynomial, real-root, irreducibility, and $S_d$ Galois verifier** (in Python 3.14
   using `gmpy2`, `mpmath`, and `python-flint==0.9.0` installed solely in an isolated
   scratch venv under `/Volumes/spud-ext3/tmp/review-1247-1248/venv-flint/` for fast
   high-degree $\mathbb{F}_p[W]$ factorization and real-root isolation up to degree
   26,910, cross-checked against independent `gmpy2`/`mpmath` exact integer evaluation
   and Descartes/Sturm checks on smaller degrees).
2. **Contact-system, Krawczyk, zero-tolerance geometry, and algebraic-bridge verifier**
   (adapted to whatever exact coordinate / contact-system / elimination data schemas the
   archives carry, written before reading any author `.py` or `.cpp` code).
3. **Adversarial negative-control runner** testing all 12 pre-declared controls `C01`–
   `C12` in `controls-plan.json`.

## Pre-Declared Negative Controls

See `controls-plan.json` for machine-readable specifications of `C01`–`C12`:

- **C01:** Non-primitive scaling $2 P_n(W)$ refused (content $\neq 1$).
- **C02:** Reducible product $(W + 1) P_n(W)$ refused by irreducibility checker.
- **C03:** Prime dividing leading coefficient $a_d$ refused as bad reduction.
- **C04:** Non-square-free polynomial $(W^2 + 3W + 5)^2$ refused by $\gcd(P, P')$.
- **C05:** Prime set lacking an odd permutation or lacking a Jordan prime cycle
  $\ell \in (d/2, d - 3]$ refused by $S_d$ Galois checker.
- **C06:** Constant-term mutation $a_0 \mapsto a_0 + 1$ (or scaled shift) refused by
  root bracket and/or algebraic bridge.
- **C07:** Wrong real-root ordinal (adjacent root $k \pm 1$) or shifted root-free
  interval refused.
- **C08:** Container side shrunk by $10^{-30}$ refused by wall-inequality checker.
- **C09:** Duplicated square (`0 -> 1`) or contact pair pushed $10^{-30}$ inward refused
  by pair-separation checker.
- **C10:** Krawczyk center perturbed by $10^{-30}$ (or $10^{-50}$) refused by Krawczyk
  certification.
- **C11:** Corrupted polynomial $P_n + 1$ refused by algebraic bridge / resultant /
  modular evaluation check.
- **C12:** Cross-issue mismatch check comparing `#1248`’s $n = 308$ root against
  `#1243`’s new side (`17.993415893337`) detects that `#1248` exceeds `#1243` by
  $> 2 \times 10^{-3}$ and belongs to `T-354` (`#1135`).

## Order of Work and Compute Budget

1. **Commit 1 (this commit):** Freeze `plan.md`, `controls-plan.json`,
   `issue-1247.json`, `issue-1248.json`, and `frozen/plan-frozen-digests.txt` before
   opening any attachment or upstream repository.
2. **Commit 2:** Clone `JoostdeWinter/square-packing` into scratch storage, inspect
   manifest/README/data schemas ONLY (never author `.py`/`.cpp` verification code), write
   and self-test clean-room checkers and controls, and freeze checker sources + self-test
   receipt.
3. **Commit 3:** Execute clean-room checkers and all negative controls on all seven
   cases, write receipts and `frozen/findings.txt`, and freeze digests before reading
   author code.
4. **Commit 4:** Audit author verification scripts, logs, commit metadata, and licences;
   compare against clean-room findings; write the final Stage 4 review documents for
   `#1247` and `#1248`, packet `README.md`, `docs/project/document-map.yaml`, and
   `SYNOPSIS.md`.

Compute budget: target seconds to a few minutes per polynomial (~15–20 minutes total
wall time across all seven cases). Any elimination sub-check priced beyond a few minutes
is sampled on fresh primes and priced explicitly rather than consuming CPU-hours.
