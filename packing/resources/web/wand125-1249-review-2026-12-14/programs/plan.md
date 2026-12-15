# Blind Verification Plan: Issue #1249 (wand125, Deficiency Upper Bound $c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$)

**Frozen:** 2026-12-14 UTC, before inspecting any file of `wand125/square-packing`, the
`square-deficiency-v1` release tarball/PDF, `PAPER.md`, or any Python/C++ verification script.

## 1. Sources Read Before This Freeze

- GitHub issue `jlevy/squares#1249` body and one comment (`programs/issue-1249.json`).
- Repository conventions and existing deficiency ledger: `packing/campaign/result-import.md`,
  `epistemics.md`, `packing/frontier/asymptotic-waste-bounds.yaml`,
  `packing/cases/asymptotic/deficiency_family.py`.

No file of `wand125/square-packing@b4ed315701592dab2b5013aa07f6d749369dcd5d` or release
`square-deficiency-v1` has been fetched or read.

## 2. Claims Under Review

From `wand125/square-packing@b4ed315701592dab2b5013aa07f6d749369dcd5d`
(`problems/square-deficiency/`) and release `square-deficiency-v1`:

1. **Theorem 1 (Uniform bound for every integer $K \ge 2$):** There exists a packing of
   $K^2 - C$ unit squares in a square of side strictly less than $K$, with
   $0 < C < 25 K^{3/8}$. Consequently,
   $$c^*(K) \le \lceil 25 K^{3/8} \rceil - 2 \qquad (\forall K \in \mathbb{Z},\; K \ge 2).$$
2. **Coverage partition:**
   - $2 \le K \le 32$: covered by an axis-aligned grid.
   - $33 \le K \le 2^{92}$: covered by 2,778 intervals verified in exact arithmetic.
   - $K > 2^{92}$: covered by an analytic argument in the manuscript.
3. **Theorem 2 (Asymptotic bound):**
   $$c^*(K) \le 64 (\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20}),$$
   with leading constant $64 (\sqrt{2}/6)^{3/4} \approx 21.649745$.
4. **Comparison against Ryu v1.1 (#486):** Uniform coefficient 25 is ~38.5% smaller than
   Ryu's smallest $K^{3/8}$ tier coefficient (40.62 from $K = 3.4 \times 10^{26}$).

## 3. Verification Procedure

1. **Clean-room pre-inspection checkers (Commit 2, before reading manuscript or code):**
   - Exact integer verification of the $(K-1)\times(K-1)$ grid range ($2 \le K \le 32$ and
     exact maximum $K$ where $2K - 1 < 25 K^{3/8}$).
   - Exact algebraic verification of the ceiling-minus-two implication
     $C < 25 K^{3/8} \implies c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$, including exact-integer
     cases where $K = m^8$ ($25 K^{3/8} = 25 m^3 \in \mathbb{Z}$).
   - 50-digit rigorous interval verification of $64 (\sqrt{2}/6)^{3/4}$, relative reduction
     vs Ryu's 40.62 and 42.09, and exact integer comparison of $\lceil 25 K^{3/8} \rceil - 2$
     against every row of `asymptotic-waste-bounds.yaml`'s `deficiency_upper_bounds` (Fang
     T-163, Ryu Thm 1.3/1.4, Daniel $4\lceil\sqrt{2K-7}\rceil-1$, Fang Thm A
     $\lceil\sqrt{32K}\rceil$, Ryu Thm 1.2 $K^{2/5}$, Ryu Thm 1.6 certificates, Ryu v1.0 and
     v1.1 $K^{3/8}$ tiers) with exact crossover points and proved tail lemmas.
   - Clean-room exact rational Separating Axis Theorem (SAT) unit-square packing verifier
     (accepts arbitrary center coordinates and rational $(\cos\theta, \sin\theta)$ or
     rational-angle / interval boxes, checks containment inside $[0, S]^2$ with $S < K$ and
     pairwise disjoint open interiors, plus 5 negative controls).
2. **Custody and licences:** Clone `--no-checkout` of `wand125/square-packing` at
   `b4ed315701592dab2b5013aa07f6d749369dcd5d`, download `square-deficiency-v1` release
   assets into external scratch space, check release checksums against git blobs, and record
   licences and SHA-256 digests.
3. **Line-by-line mathematical audit (Commit 3):**
   - Re-derive every geometric lemma in `PAPER.md` (bands, two-block end split differing by
     one level, rotation into three trapezoids, containment in $S < K$, pairwise interior
     disjointness, exact square count $N = K^2 - C$).
   - Check every rounding (`floor`, `ceil`), edge case ($K = 2, 3, \dots, 32, 33$, boundary
     $K = 2^{92}$, $K = 2^{92}+1$, $K = 256$), and sign in the $K > 2^{92}$ analytic proof.
   - Re-derive Theorem 2's $64 (\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20})$ constant and error
     exponent $7/20$.
4. **Independent clean-room interval & packing verification (Commit 3, before reading
   `verify.py` or C++ source):**
   - Write an independent verifier directly from the mathematical lemmas of `PAPER.md` to
     check all 2,778 intervals (partition completeness across $[33, 2^{92}]$, zero gaps, and
     every geometric/deficit inequality in exact integer/rational arithmetic) AND
     independently construct and SAT-verify explicit unit-square packings for a broad set of
     small, medium, and boundary $K$ (plus negative controls).
5. **Source-code audit and replay (after freezing independent findings):**
   - Read `verify.py` and the C++/GMP code; audit for subtle mismatches with `PAPER.md`.
   - Replay both `python3 -IS verify.py` and the C++/GMP verifier in isolated scratch space.

## 4. Decision Criteria

- **Accept (mathematically sound, no blocking defect):** Every geometric lemma, the
  $2 \le K \le 32$ grid check, all 2,778 exact intervals covering $33 \le K \le 2^{92}$, the
  analytic tail proof for $K > 2^{92}$, and Theorem 2's asymptotic derivation all hold with
  zero gaps, AND independent SAT checks confirm valid unit-square packings strictly inside
  side $< K$ with $C < 25 K^{3/8}$, while all negative controls are refused.
- **Defect-open / Refuted:** Any gap in interval coverage, any unproved or false geometric
  inequality, any edge-case failure ($K = 2, 3, \dots$, $K = 33$, $K = 2^{92}$), any
  overlapping/out-of-box square in an explicit construction, or any broken inequality in
  $K > 2^{92}$ or Theorem 2.
- **Epistemics & placement:**
  - `packing/frontier/asymptotic-waste-bounds.yaml` under `deficiency_upper_bounds`.
  - Check whether `results.yaml` applies: expected NO because for every $K \le 18$
    ($n \le 324$), $\lceil 25 K^{3/8} \rceil - 2$ is weaker than existing atlas bounds
    (and even weaker than the $(K-1)\times(K-1)$ grid $2K - 2$).
  - Rung rule (`epistemics.md`): Theorem 1 rests on both exact finite interval verification
    ($33 \le K \le 2^{92}$) and an unformalized analytic proof ($K > 2^{92}$ plus geometric
    lemmas), so whole-theorem confirmation by one AI review + independent finite replay is
    `V3/C1` (with `C3`-grade independent exact confirmation of the finite 2,778-interval
    component and explicit SAT packings stated beside the rung, matching Ryu's `k2-minus-c`
    and Fang's Theorem A precedent).
