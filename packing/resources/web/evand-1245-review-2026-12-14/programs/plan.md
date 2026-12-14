# Blind Verification Plan: Issue #1245 (Evan Daniel, Just-Above-Integer Lower Bounds in Lean 4.36.0)

**Frozen:** 2026-12-14 UTC, before inspecting any file of `evand/square-packing`,
`Hakkush-07/square-packing@c2dc5122`, or any linked writeup, Lean module, or CI log.

## 1. Sources Read Before This Freeze

- GitHub issue `jlevy/squares#1245` body and two comments (`programs/issue-1245.json`).
- Repository conventions: `packing/campaign/result-import.md`, `epistemics.md`,
  `packing/frontier/asymptotic-waste-bounds.yaml`, `packing/devtools/lean_closure.py`,
  and prior review packets (`review-2026-12-13-karakus-1228-half-integer.md`,
  `review-2026-12-07-arabese-1143-five-ninths.md`).

No file of the submission repository (`evand/square-packing@dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532`)
or the upstream pin (`Hakkush-07/square-packing@c2dc51229059d76aeb5e8c160b482a58194250c3`)
has been fetched or read.

## 2. Claims Under Review

From `evand/square-packing@dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532` (`lean-above-int/` and
`notes/above-integer-lower-bounds-2026-12-13.md`):

1. **Tier 3 ($k^{-1/2}$ bound):** $\exists c > 0$ such that for all integers $k \ge 1$ and
   $m \ge 1$, $s(k^2 + 1) - k \ge c k^{-1/2}$ and $s(k^2 + m) - k \ge c k^{-1/2}$
   (`AboveInt.exists_minimumSide_extra_sqrt`, `AboveInt.exists_minimumSide_extra_sqrt_of_ge_one`).
2. **Exact grid-optimality corollary:** $\exists c > 0$ such that for all $k \ge 1$ and
   $k \le x < k + c k^{-1/2}$, $N(x) = k^2$ and $W(x) = x^2 - k^2$
   (`AboveInt.exists_packingNumber_eq_sq_just_above_int`).
3. **Combined / rigidity bound:** $\exists c > 0$ such that for all $1 \le m \le k$,
   $s(k^2 + m) - k \ge c \max(k^{-1/2}, m^{3/8} k^{-5/8})$
   (`AboveInt.exists_minimumSide_extra_rigidity`, `AboveInt.exists_minimumSide_extra_combined`).
4. **Explicit sharp signed tile bound and non-Fourier corollary:** For every unit square
   $Q \subset \mathbb{R}^2$ of inclination $\theta \in [0, \pi/4]$ and $\varepsilon \in (0, 1)$,
   $1 - \iint_Q W_\varepsilon(x,y)\,dx\,dy \le \frac{2\varepsilon(\sec\theta - 1)}{(1-\varepsilon)^2}$
   (and $\le 8\varepsilon\theta^2$ for $\varepsilon \le 1/2$), yielding
   $s(k^2 + m) - k \ge c m^{1/3} k^{-2/3}$ without Fourier rigidity
   (`AboveInt.one_sub_integral_extraSquareTest_le`,
   `AboveInt.one_sub_integral_extraSquareTest_le_sq`,
   `AboveInt.exists_minimumSide_extra_coarse`).

Out of scope for `#1245`'s verdict: Comment 1 by `Hakkush-07` (`8be3389`, $k^{-2/5}$),
which is a separate later result requiring its own intake and review; it will be noted as
context only.

## 3. Verification Procedure

1. **Custody and licences:** Clone `--no-checkout` into external scratch space, verify the
   pinned commit SHAs (`dcf08a68...` and `c2dc5122...`), inspect licences (`MIT` and
   `Apache-2.0`), and record SHA-256 digests of all audited files without copying third-party
   code into this repository.
2. **Lean escape, manifest, and import-closure audit:** Run our clean-room Lean static
   scanner (committed in Commit 2) and cross-check with `devtools.lean_closure` across all
   modules in `lean-above-int/` and across the upstream delta between the audited `#1117` pin
   (`258736fc`) and `c2dc5122`. Verify zero `sorry`, `admit`, `axiom`, `native_decide`,
   `+native`, `reduceBool`, `reduceNat`, `trustCompiler`, `unsafe`, `implemented_by`,
   `extern`, `partial`, `set_option` overrides, or hidden non-standard axioms.
3. **Definition and statement fidelity audit:** Inspect every public definition (`Packing`,
   `minimumSide`, `packingNumber`, `minimumWaste`, `W_\varepsilon`) and all 12 exported
   theorem signatures. Verify that the Lean definitions faithfully represent $s(n)$, $N(x)$,
   and $W(x)$ in this repository and that existential quantifiers ($c > 0$ uniform in $k, m$,
   not depending on $k$ or $m$) are ordered correctly.
4. **Independent algebraic, interval, and numerical checks:**
   - Certify $\frac{2\varepsilon(\sec\theta - 1)}{(1-\varepsilon)^2} \le 8\varepsilon\theta^2$
     for $\theta \in [0, \pi/4]$, $\varepsilon \in (0, 1/2]$ in rigorous interval arithmetic.
   - Check exponent-balancing algebra across Tiers 1, 2, 3 and crossover points against
     the area bound $m/k$ and Karakuş's $k^{3/5}$ regime.
   - After reading the exact formula for $W_\varepsilon(x,y)$, independently evaluate
     $1 - \iint_Q W_\varepsilon(x,y)\,dx\,dy$ over dense grids and extremal poses (including
     $\theta \in [0, \pi/4]$, $\varepsilon \in (0, 1)$, and arbitrary translations) to test
     the sharp bound and check tightness.
5. **Line-by-line mathematical audit:** Read `notes/above-integer-lower-bounds-2026-12-13.md`
   and all 6 Lean modules under `AboveInt/` plus upstream `AboveInteger.lean` and any
   modified upstream files. Verify every lemma, case split, sign, constant, coarea cutoff,
   slit-immune orientation stability step, covered-only smoothing, stopped-flow phase defect,
   and single diagonal Fourier mode deduction.
6. **Build receipts and local replay status:** Check whether build/axiom logs or GitHub
   Actions CI receipts exist for `dcf08a68...`. Note that `elan`/`lake`/`lean` are absent on
   this host (confirmed before freeze); do not install multi-GB Lean toolchains onto `/`.
   Document the absence of local Lean kernel replay explicitly and specify a follow-up
   validation bead.

## 4. Decision Criteria

- **Accept (mathematically sound, no blocking defect):** Every audited definition matches
  $s(n), N(x), W(x)$; all 12 theorem signatures have sound quantifier order and non-vacuous
  hypotheses; zero kernel escapes in `AboveInt/` and its upstream import closure; the
  explicit signed tile bound holds in interval/numerical tests and by proof; every step of
  Tiers 1–3 holds mathematically with no gap.
- **Defect-open / Refuted:** Any blocking gap in the mathematical proof or Lean statement
  (vacuous hypothesis, swapped quantifiers, unproved axiom/`sorry`, false inequality in
  $W_\varepsilon$ tile bound, or definition mismatch with $s(n)$).
- **Epistemics & placement:**
  - `V`/`C` rungs follow `epistemics.md` strictly: without a local Lean build here, `C` is
    at most `C1` (audited read); `V` is `V3` only if a complete retained producer build and
    axiom receipt exists and is audited (per `epistemics.md`, "Reported Formal Proofs and
    Source Builds"), otherwise `V0` until a build receipt is retained or replayed locally
    (target `V3/C3` upon local Lean 4.36.0 replay + axiom check).
  - Placement: `packing/frontier/asymptotic-waste-bounds.yaml` (check schema for `lower_bounds`
    vs `related_results`); NOT in `results.yaml` because ineffective constants settle no
    finite count $n \le 324$ (`think-kqi1`).
