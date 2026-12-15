# Blind Stage 4 Review Plan — Issue #1253 (DrTorkal, s(17) = L and Six-Ball of Optima)

**Date:** 2026-12-15 UTC.
**Worktree branch:** `claude/intake-2026-12-15-review-1253` (base `b7722c1bcd`).
**Subject:** GitHub issue [#1253](https://github.com/jlevy/squares/issues/1253), submitted by
DrTorkal (pseudonym), requesting review and registration of a candidate proof of `s(17) = L`
(proposed simplification of `T-153`) and three companion claims (**C**, **D**, **G**).
**Archive pinned in issue (NOT YET DOWNLOADED):**
- File: `DrTorkal-s17-submission.zip`
- Declared SHA-256: `03638301510bde0e510347405dfdab6f906c418787c36148c692ef9496280314`
- Declared Git bundle commit: `a4f58d0e69674085e8bf45e6e01d1c2432b54863`

## Blindness Boundary

At the time this plan and `controls-plan.json` are frozen:
- Only the text and comments of GitHub issue #1253 (`programs/issue-1253.json`) and this
  repository's own existing documentation (`packing/campaign/result-import.md`,
  `packing/frontier/n-017.md`, `docs/project/guides/n17-optimality-explainer.md`,
  `docs/project/reviews/review-2026-12-13-de-winter-1227-s20-optimality.md`) have been read.
- `DrTorkal-s17-submission.zip` has NOT been downloaded, unpacked, or inspected.
- Commit 2 (`checkers`) will freeze clean-room verification programs and their synthetic
  self-test receipts BEFORE `DrTorkal-s17-submission.zip` is downloaded.
- Commit 3 (`findings`) will download and verify the archive, execute our clean-room checkers
  and negative/tamper controls on the submission's claims/data, replay the producer's pipeline
  in isolation, audit every hand proof and every C++/Python checker line-by-line, and freeze
  `frozen/findings.txt` + `out/*`.

## Claims to Audit Separately

1. **Main claim (`s(17) = L`):** Seventeen closed unit squares with independent rotations and
   disjoint interiors fit in `[0, S]^2` iff `S >= L`, where `L` is Bidwell's 1998 side, the
   unique root in `(4.67, 4.68)` of the degree-18 polynomial `P(s)` in `packing/frontier/n-017.md`.
   Proposed simplification of `T-153` via a 23-cell cover at `4.676`, polygon exclusions
   (667 six-center nodes, 8,206 masks, 8,205 exclusions, 19 empty + 3 captured leaves of the
   last mask, 125 competing signed normals across 19 pairs), and a sharp analytic four-angle
   concavity step.
2. **Claim C (closed six-ball of optima):** Exact necessary and sufficient description of all
   optimal packings at `S = L`, including the corner lift when a vertex slips past its
   neighbor; modulo relabeling and the 8 container symmetries (`D_4`), with orientations modulo
   `pi/2`, the entire optimal packing space is homeomorphic to a closed 6-ball (`D^6`).
   Checked by 164 strict inequalities, 102 covering rectangles, 25 pairs + 15 walls written
   arguments, and 16 motion examples.
3. **Claim D (`560(S - L)` tilt stability / component separation):** For `L <= S <= 4.676`,
   after symmetry and labeling, each of the 7 steep tilts differs from its endpoint value by
   at most `560(S - L)` radians, so distinct labeled components at `S = L` cannot be joined
   while opening the container only to `4.676`.
4. **Claim G (`Gal(P/Q) = S_{18}`):** Bidwell's degree-18 side polynomial `P(s)` has Galois
   group `S_{18}` over `Q`, ruling out radical expressions for `L`.
5. **Out-of-scope comment note:** Comment 1 on #1253 by Joost de Winter links a separate
   `n = 10` reconfiguration note (`JoostdeWinter/square-packing/tree/main/ten_squares`). This
   is explicitly out of scope for DrTorkal's `n = 17` claims and will be noted separately so it
   is never conflated with #1253's `n = 17` verdicts.

## Planned Clean-Room Verification Programs (Commit 2)

1. `programs/cleanroom_galois_s18.py`:
   - Exact pure-Python (stdlib only) + optional `python-flint` cross-check for Bidwell's
     degree-18 polynomial `P(s)` (from `packing/frontier/n-017.md`):
     - Exact irreducibility over `Q`, exact root isolation in `(4.67, 4.68)` via Sturm / sign
       changes, exact comparison with the repository's H-255 system `F(t,b)=G(t,b)=0`,
       `L=(6+4t)/(1+2t-t^2)` via exact resultant elimination.
     - Exact Dedekind/Frobenius proof that `Gal(P/Q) = S_{18}` using pure-Python `F_p[x]`
       distinct-degree factorization: find unramified primes (`p nmid lc(P)`, `gcd(P, P') = 1
       mod p`) yielding an 18-cycle (transitivity + irreducibility), a `(1, 17)` cycle type
       (2-transitivity, hence primitivity), and a `(2, odd...)` cycle type (exact transposition
       upon powering by the odd LCM; Jordan's elementary theorem then forces `G = S_{18}`).
2. `programs/cleanroom_geometry.py`:
   - Pure Python 3.14 stdlib (`fractions.Fraction`, `math.isqrt`), zero external imports:
     - Exact rational & outward-rounded rational interval arithmetic (`Iv`) with certified
       `sqrt`, `sin`, `cos`, `tan`, `atan` via alternating Taylor series with remainder bounds.
     - Exact SAT verifier for 17-square packings (exact rational, rational-interval, and
       number-field polynomial coordinates mod `P(s)` or `Q(t)`): checks `c^2 + s^2 = 1`,
       68 wall inequalities, and 136 pair SAT separations with exact contact/strict/overlap
       classification.
     - Exact 2D convex polygon engine (CCW hull, half-plane clipping, signed area, diameter,
       vertical strip-sweep cover verifier for `[1/2, U - 1/2]^2`, exact depth-width wall
       capacity-1 checker, and SAT normal-separation checker).
3. `programs/cleanroom_selftest.py`:
   - Runs all 12 pre-registered synthetic self-tests and negative controls (`K01`–`K12`) from
     `programs/controls-plan.json` and writes `frozen/selftest-receipt.json`.

## Audit Checklist for Commit 3 (Once Archive Is Downloaded)

1. **Custody, integrity, licence, and attribution:**
   - Verify ZIP SHA-256 against `03638301510bde0e510347405dfdab6f906c418787c36148c692ef9496280314`.
   - Recover Git repo from bundle offline; verify commit `a4f58d0e69674085e8bf45e6e01d1c2432b54863`.
   - Verify internal SHA-256 manifest, licence, credits, pseudonym (`DrTorkal`), and AI
     disclosure (GPT-6.3 Astra with zero human audit).
2. **Independent clean-room verification (before trusting producer scripts):**
   - Run `cleanroom_galois_s18.py` on Claim G and compare with `exact_side.py`'s polynomial.
   - Verify exact upper witness and all 16 motion examples with `cleanroom_geometry.py`.
   - Verify the 23-cell cover at `4.676` (exact coverage of `[1/2, 4.676 - 1/2]^2` AND exact
     capacity <= 1 of every cell, plus symmetry/orbit counting for the 8,206 masks!).
   - Independently check sampled/key exclusion inequalities, the 125 competing signed normals,
     the four-angle concavity argument, the 164 strict inequalities, and the 102 covering
     rectangles, plus negative/tamper controls on the submission's data.
3. **Line-by-line code & mathematical proof audit (adversarial!):**
   - Remember: GPT-6.3 Astra wrote everything with zero human audit. Hunt aggressively for:
     - Subtle boundary/equality/tie-breaking bugs in the 23-cell cover, mask enumeration, or
       `D_4` symmetry reduction.
     - Floating-point, integer overflow, rounding direction (outer vs inner polygon), sign,
       or off-by-one bugs in the C++ polygon kernel and Python interval arithmetic.
     - Hidden gaps, unproved edge cases, missing sign conditions, or circularity in the sharp
       final analytic four-angle concavity step.
     - Hidden gaps in Claim C: completeness of the 25 pairs + 15 walls written arguments,
       whether the corner lift really stays feasible up to the claimed boundary, whether any
       other free/coupled motion exists (e.g. square swaps, alternative lifts, boundary
       degeneracies), and whether the quotient by relabeling and `D_4` really is homeomorphic
       to `D^6` (no self-identifications, no pinched boundary, no second connected component,
       exact verification of `D_4` stabilizer / orientation modulo `pi/2`!).
     - Hidden gaps in Claim D: exact derivation of the constant `560`, whether it holds on
       the entire interval `[L, 4.676]` (not just infinitesimally or on one leaf!), whether
       all 3 captured leaves and 19 empty leaves are accounted for, and whether the component
       separation claim truly follows.
4. **Isolated offline replay of producer checks:**
   - Run `check_files.py`, `upper/check.py --controls`, `motions.py`, `exact_side.py`, and
     `verify.py` in an isolated scratch copy under `/Volumes/spud-ext3/tmp/review-1253/`,
     recording exact exit codes, outputs, wall time, and CPU time, and verifying tamper
     refusal.

## Pre-Registered Adversarial Questions

- **Q1 (23-cell cover):** How does a 23-cell cover achieve capacity <= 1 for every cell at
  `U = 4.676` (whereas this repository's `exp-247` used 24 cells)? Are any cells non-convex,
  overlapping, or relying on a conditional/six-center capacity lemma?
- **Q2 (Mask count 8,206):** `C(23, 17) = 100,947`; `100,947 / 8 ≈ 12,618`. Why are there
  only 8,206 masks? Is there an exact symmetry quotient, a pre-filter (e.g., six-center
  constraints), or a missing case?
- **Q3 (Sharp analytic final step):** Does the four-angle concavity step genuinely prove
  global optimality `S >= L` with equality characterisation over ALL three captured leaves
  down to exact `S = L`, or does it have a gap at non-zero slider displacements / corner lift?
- **Q4 (Claim C six-ball topology):** Does the parameter domain genuinely define a closed
  6-ball after quotienting by `S_{17} x D_4` and modulo `pi/2` orientations? What happens
  when two sliders swap (cf. `exp-248` where squares 5 and 6 exchanged gives a valid optimal
  packing — is that the same packing up to relabeling, or does it glue two boundary faces)?
- **Q5 (Claim D constant 560):** Is `560(S - L)` rigorously proved uniformly for ALL
  `S in [L, 4.676]` (all 7 steep tilts simultaneously), and does the proof validly rule out
  every path between labeled components (including paths that swap labels of free squares)?
