# Blind Stage 4 Mathematical & Computational Review Plan — Issue #1260 (`Gold14526`)

**Date:** 2026-12-15 UTC  
**Lane:** `r1260` (blind Stage 4 mathematical and computational review, review-only scope)  
**Reviewer:** Gemini, tbd-strong-max, maximum reasoning (distinct system family from the submission's OpenAI ChatGPT/Codex)  
**Repository baseline:** `main` at `9571c6cbfa`  
**Subject:** GitHub issue [#1260](https://github.com/jlevy/squares/issues/1260) by `Gold14526` ("s(28) > 5.74608 by an integer rectangle measure, plus local isolation of the Ellsworth packing: registration request")

## 1. Strict Blindness State at Plan Freeze

At the time of this commit (`plan`), **only** the following have been read:
- `gh issue view 1260` (archived in `programs/issue-1260.json`);
- repository baseline files on `main` (`9571c6cbfa`): `packing/campaign/result-import.md`, `packing/frontier/n-028.md`, `packing/witnesses/known-best/n-028.yaml`, `docs/project/reviews/review-2026-12-13-park-1226-n30-lower.md`, and `#1246`'s $n = 28$ comparison record (`B28_5.74559`).

**Neither `squares28-proof.zip` nor `squares28.pdf` has been downloaded or inspected yet.**

## 2. Claims Under Review (Two Separate Claims)

### Claim A — Unrestricted Lower Bound for $n = 28$
- **Statement:** $s(28) > 35913/6250 = 5.74608$ for 28 unit squares with independent rotations, disjoint interiors, and boundary contact allowed.
- **Comparison against existing records:**
  - `main` verified lower bound (`T-142`, $2297/400 = 5.7425$): $+179/50000 = +0.00358$.
  - `main` reported lower bound (`T-388`, $11490681/2000000 = 5.7453405$): $+1479/2000000 = +0.0007395$.
  - Hosono `T-192` ($1149/200 = 5.745$): $+27/25000 = +0.00108$.
  - Joost de Winter `#1246` (`B28_5.74559`, $574559/100000 = 5.74559$): $+49/100000 = +0.00049$.
- **Declared custody:**
  - `squares28-proof.zip` SHA-256: `57a3a0b09ea1de3113eb4d18f977b99ef7b0db490d2c07545cdbcac1de083415`
  - `n28/lower/rectangles.txt` SHA-256: `b4356e88712c71b77677a7bf20fa42c3714c05d900059d95c72734547bac2dc9`
- **Declared certificate structure:** 3,074 uniform weighted rectangles completed under the 8 symmetries ($D_4$) of $[-0.00054, 5.74554]^2$ (side $35913/6250 = 5.74608$), keeping each distinct image once, yielding 7,068 rectangles of total mass `27.9999756056808` ($< 28$). Every unit square contained in $[-0.00054, 5.74554]^2$ captures mass $\ge 1$; zero-mass edges + compactness of the packing space give strict inequality $s(28) > 35913/6250$.

### Claim B — Local Isolation of David Ellsworth's $n = 28$ Packing
- **Statement:** Exact reconstruction of David Ellsworth's existing upper bound $L_* = 5.8244446166740592969\ldots$ (root of $s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615 = 0$). At fixed side $L_*$, with squares matched by index, the packing is isolated under simultaneous movement of all 28 squares: if each center coordinate changes by at most $0.03$ and each angle change satisfies $|\tan(\delta_i)| \le 0.02$ modulo quarter turns, the only feasible packing is the original.
- **Declared proof artifacts:** `local-proof.md`, `dual.json`, `local.py` (112 wall tests, 378 pairs, 168 nonnegative multiplier rows, contraction in 11 rounds).

## 3. Clean-Room Verification Strategy (Commit 2, Before Reading Any Producer Source Code)

Before reading any `.py` or `.cpp` file in `squares28-proof.zip`, build and freeze independent clean-room checkers and synthetic self-tests:

1. **`programs/r1260_premises.py` (Exact `Fraction` premise & symmetry checker + exact pose-capture probe):**
   - Parse rectangle measure tables (flexible adapter supporting rational/integer/decimal coordinates & masses, without assuming producer code conventions) on any board $[x_{\min}, x_{\max}]^2$.
   - Perform exact $D_4$ symmetry completion around the board center, deduplicating distinct images exactly, verifying every rectangle has positive area, nonnegative weight, and lies strictly/weakly inside the board, and verifying total mass $< 28$ in exact `Fraction` arithmetic.
   - Implement exact `Fraction` Sutherland–Hodgman polygon clipping to compute exact unit-square measure capture $\mu(T(c_x, c_y, t))$ for arbitrary rational poses $(c_x, c_y, t = \tan(\theta/2))$, plus a coordinate-search probe for low-capture poses.
2. **`programs/r1260_cover.cpp` + `programs/r1260_cover.py` (Clean-room C++17 `__int128` whole-board verifier):**
   - Independent whole-board branch-and-bound verifier covering all poses $(c_x, c_y) \in [L/2, L - h(a)]^2$ and $t = \tan(\theta/2) \in [0, \sqrt{2}-1]$ using $D_4$ symmetry of the completed measure.
   - Uses an independently derived exact-integer lower bound on the common region captured by every unit square in a pose box $[x_0, x_1] \times [y_0, y_1] \times [t_0, t_1]$:
     * Exact rational/integer bounds on $\cos\theta, \sin\theta$ over $[t_0, t_1]$.
     * Exact inscribed common square (or exact four-half-plane cut loss upper bound) over all $(x, y, t)$ in the box, with all rounding strictly conservative (inward on captured mass, outward on cut losses, verified in signed `__int128` with explicit overflow guards).
     * Exact integer comparison of the lower bound against threshold $1$ (unit mass) at every leaf, with multi-threaded execution and tamper/mutant flags for negative controls.
3. **`programs/r1260_local.py` (Clean-room exact algebraic / interval verifier for Claim B):**
   - Independently isolate the real root $L_* \approx 5.824444616674059\ldots$ of $P(s) = s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615 = 0$ via exact rational Sturm / sign-change bisection to arbitrary rational interval precision (e.g. $10^{-60}$).
   - Independently verify exact feasibility (all 112 wall inequalities and all 378 pair separating-axis inequalities) of the reconstructed 28-square packing using rigorous rational interval arithmetic (zero unverified floats), and measure identity against `packing/witnesses/known-best/n-028.yaml` (`W-known-best-n028`).
   - Independently verify the simultaneous-motion isolation argument in the claimed box $|\Delta x_i|, |\Delta y_i| \le 0.03$, $|\tan\delta_i| \le 0.02 \pmod{\pi/2}$:
     * Check nonnegativity of all 168 dual multiplier rows and exactness of their linear cancellation of the 84-variable Jacobian (or explicit residual bounds).
     * Check **separating-axis persistence** (whether non-overlap in the entire $0.03 / 0.02$ box forces each contacting pair to use the nominal separating axis rather than switching to one of the other three edge normals — a primary gap-hunt target!).
     * Independently bound all nonlinear (quadratic/trigonometric) remainders over the full neighbourhood using exact rational interval / Lipschitz bounds.
     * Independently verify every contraction round and rigorously verify the tail-to-zero induction (that the contraction factor stays strictly $< 1$ all the way to $(0, 0)$).
4. **`programs/r1260_selftest.py` (Synthetic self-tests `K0a`–`K0g`):**
   - Run before Checker Freeze (Commit 2) on purely synthetic inputs, proving all checkers accept valid synthetic certificates and refuse defective/tampered synthetic certificates.

## 4. Subject Verification, Controls, and Post-Freeze Producer Audit (Commit 3)

After Commit 2 (`checkers`):
1. Download `squares28-proof.zip` and `squares28.pdf` to `/Volumes/spud-ext3/tmp/review-1260/`. Verify exact SHA-256 of the ZIP (`57a3a0b0...`), safe extraction (no symlinks / path traversal), internal SHA-256 manifest, and `n28/lower/rectangles.txt` SHA-256 (`b4356e88...`).
2. **Strictly BEFORE reading any producer `.py` or `.cpp` source code:**
   - Read only the data format of `n28/lower/rectangles.txt`, `dual.json`, and the mathematical prose (`local-proof.md`, `README.md`, `squares28.pdf`) as needed to map data fields.
   - Run clean-room `r1260_premises.py`, `r1260_cover.py`, and `r1260_local.py` on the real submission data.
   - Run all negative and tamper controls (`K1`–`K7` in `programs/controls-plan.json`): scale mass, open side, drop a rectangle, perturb weight to $\ge 28$, corrupt a dual multiplier / relax neighbourhood in Claim B, etc. — every negative control MUST refuse.
3. **Post-clean-room producer audit & isolated offline replays:**
   - Read every producer `.py` and `.cpp` file line-by-line, checking for soundness flaws, overflow hazards, rounding direction errors, axis-switching gaps, or hidden assumptions.
   - Run isolated offline replays (`env -i`, `-EB`, fresh copy outside source tree) of all producer commands:
     * `lower/verify.py -j 4`
     * `lower/verify.py --sanitize` (sample or full within compute budget)
     * `lower/cross.py lower/rectangles.txt 540000 -j 4`
     * `lower/rebuild.py`
     * `lower/controls.py`
     * `local.py`
   - Audit licence notices, credits (`Gold14526`, lineage to Hosono `T-192` and de Winter `#1060` / `#1246`), and AI disclosure.
4. Freeze `frozen/findings.txt`, all machine receipts in `out/*`, and `frozen/findings-frozen-digests.txt` in Commit 3 BEFORE writing the final review document (Commit 4).

## 5. Compute Budget

Target total compute well under 1 CPU-hour (the issue reports ~134 CPU-s + ~204 CPU-s for the two producer checkers and ~1 s for `local.py`). Set `NotificationTimeoutSeconds` on all compute commands and never run multi-hour replays without checking rate first.
