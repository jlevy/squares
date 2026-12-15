# Evan Daniel’s Just-Above-Integer Lower Bounds in Lean 4 (#1245): Stage 4 Mathematical Review

**Date:** 2026-12-14 UTC. **Subject:** the claims of issue
[#1245](https://github.com/jlevy/squares/issues/1245) (“Just-above-integer lower bounds
in Lean 4: $s(k^2 + 1) - k \ge c \cdot k^{-1/2}$ and
$s(k^2 + m) - k \ge c \cdot \max(k^{-1/2}, m^{3/8} k^{-5/8})$: registration request”,
filed 2026-12-14T06:44:50Z by `evand`), pinned at
[evand/square-packing@dcf08a68](https://github.com/evand/square-packing/tree/dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532)
(`lean-above-int/` and `notes/above-integer-lower-bounds-2026-12-13.md`), building on
Hakan Karakuş’s Lean 4.36.0 library
[Hakkush-07/square-packing@c2dc5122](https://github.com/Hakkush-07/square-packing/tree/c2dc51229059d76aeb5e8c160b482a58194250c3):

1. **Tier 3 ($k^{-1/2}$ lower bound):** $\exists c > 0$ such that for all integers
   $k \ge 1$ and $m \ge 1$, $s(k^2 + 1) - k \ge c\,k^{-1/2}$ and
   $s(k^2 + m) - k \ge c\,k^{-1/2}$ (`AboveInt.exists_minimumSide_extra_sqrt`,
   `AboveInt.exists_minimumSide_extra_sqrt_of_ge_one`).
2. **Exact grid-optimality corollary:** $\exists c > 0$ such that for every integer
   $k \ge 1$ and every $x \in [k, k + c\,k^{-1/2})$, no packing of $k^2 + 1$ unit
   squares fits in $[0, x]^2$, $N(x) = k^2$, and $W(x) = x^2 - k^2$
   (`AboveInt.exists_packingNumber_eq_sq_just_above_int`).
3. **Combined bound with $m^{3/8} k^{-5/8}$:** $\exists c > 0$ such that for all
   integers $1 \le m \le k$, $s(k^2 + m) - k \ge c\,\max(k^{-1/2}, m^{3/8} k^{-5/8})$
   (`AboveInt.exists_minimumSide_extra_rigidity`,
   `AboveInt.exists_minimumSide_extra_combined`).
4. **Explicit sharp signed tile bound and non-Fourier corollary:** for every unit square
   $Q \subset \mathbb{R}^2$ of inclination $\theta \in [0, \pi/4]$ and every
   $\varepsilon \in [0, 1)$,
   $$1 - \iint_Q W_\varepsilon(x,y)\,dx\,dy \;\le\; \frac{2\varepsilon(\sec\theta - 1)}{(1-\varepsilon)^2},$$
   in particular $\le 8\varepsilon\theta^2$ for $\varepsilon \le 1/2$, giving
   $s(k^2 + m) - k \ge c\,m^{1/3} k^{-2/3}$ without Fourier rigidity
   (`AboveInt.one_sub_integral_extraSquareTest_le`,
   `AboveInt.one_sub_integral_extraSquareTest_le_sq`,
   `AboveInt.exists_minimumSide_extra_coarse`).

| File in `evand/square-packing@dcf08a68` | Bytes | SHA-256 |
| --- | ---: | --- |
| `lean-above-int/AboveInt.lean` | 244 | `e38b878c47439a5552105579413f43898e333a929e745c064011d85a6f3d0415` |
| `lean-above-int/AboveInt/SignedTileBound.lean` | 107,989 | `e5261e614fd63345dc4b1b1222e95488b55264f78483303d9006cf4f3d169e50` |
| `lean-above-int/AboveInt/CoarseAboveInteger.lean` | 14,623 | `8aa488b030c5a571c00201f33cc921a35772e2b6fb4a8c326e658e882b1d2e84` |
| `lean-above-int/AboveInt/RigidityAboveInteger.lean` | 65,684 | `862288b099f2b11bc12136f5c977b398377c5f4e272be75c5429755f06e9c408` |
| `lean-above-int/AboveInt/SlitStability.lean` | 125,021 | `10277d24d3f12e3d0a81709609e6942a2185c4f13a6e60a332d77f8096449546` |
| `lean-above-int/AboveInt/SlitEnergy.lean` | 54,732 | `df51a72a740e52f1c037cf7323c40b2434f26b3fd15499a063765b4182b470c7` |
| `lean-above-int/AboveInt/SqrtAboveInteger.lean` | 49,505 | `89897d2134935c7338e6d4d0e6a322871e840c028a0f00e3d65cf7a44a756f89` |
| `notes/above-integer-lower-bounds-2026-12-13.md` | 17,977 | `e8a05e70454db1571e6cb81b761b171b241d46e835cb27a4803503681e2c5250` |

Full SHA-256 pins for all 13 audited files of `evand@dcf08a68` are retained in
[`out/custody-pins-1245.json`](../../../packing/resources/web/evand-1245-review-2026-12-14/out/custody-pins-1245.json).

**Reviewed at:** `main` at `30d54c2f91`, `evand/square-packing@dcf08a68`, and
`Hakkush-07/square-packing@c2dc5122`.

**Reviewer:** Gemini, strongest tier, high reasoning: an AI reviewer run as a blind
Stage 4 mathematical and computational review lane, prompted independently of any triage
or records lane. Issue #1245 discloses Gemini and Claude assistance, so the reviewer
shares one AI system family with the producer (F4). The lane froze its plan and
controls, then its clean-room checkers, then its findings, before finalizing this
document; all digests are retained in
[`packing/resources/web/evand-1245-review-2026-12-14/`](../../../packing/resources/web/evand-1245-review-2026-12-14/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound; no blocking, major, or minor defect found.
All 12 exported Lean theorem signatures, definitions, static escape-token checks,
explicit inequalities, and mathematical proofs audit clean.
Local Lean 4.36.0 kernel replay did not run on this host (`elan`/`lake`/`lean` absent),
so formal kernel confirmation awaits a follow-up validation run.**

- **Static Lean hygiene and pins:** `AboveInt` spans 7 Lean files (7,308 lines) on
  `leanprover/lean4:v4.36.0` and Mathlib `fc4f59e5` (the same Mathlib pin built and
  bridged for `#1117`). Both our clean-room Lean lexer/scanner (`r1245_lean_audit.py`)
  and `devtools.lean_closure` report zero escape tokens (`sorry`, `admit`, `axiom`,
  `native_decide`, `+native`, `unsafe`, `implemented_by`, `extern`, `partial`,
  `set_option`) across all 7 `AboveInt` modules.
- **Definition fidelity and upstream delta:** Compared against Karakuş’s locally built
  `#1117` pin (`258736fc`), the upstream commit `c2dc5122` adds only two files under
  `SquarePacking/WastedSpace/` (`AboveInteger.lean`, 193 lines, and `BelowInteger.lean`,
  231 lines), modifies zero core definitions (`Packing`, `UnitSquare`, `minimumSide`,
  `packingNumber`, `minimumWaste`), introduces zero escape tokens in `WastedSpace/` or
  `Geometry/`, and passes upstream CI run `49146333564`. All 12 exported signatures
  quantify the existential constant $c > 0$ uniformly before $k$ and $m$.
- **Theorem 1 checked analytically and numerically:** Our clean-room 50-digit interval
  checker (`r1245_analytic_check.py`) certifies $\sec\theta - 1 \le \theta^2$ on
  $[0, \pi/4]$ (maximum ratio $\le 0.6722 < 1$) and refutes negative controls
  (`E-CTRL-4a`, `E-CTRL-4b`, `E-CTRL-5`). Independent exact polygon clipping across
  10,848 poses ($\varepsilon \in [0.002, 0.8]$, $\theta \in [0, \pi/4]$) never exceeds
  $2\varepsilon(\sec\theta - 1)/(1 - \varepsilon)^2$ beyond $6.52 \times 10^{-15}$ float
  rounding and attains ratio $1.000000$ on 31 $(\varepsilon, \theta)$ pairs.
- **Tiers 1–3 proofs re-derived:** The mod-1 multiplicity / corner-cancellation proof of
  Theorem 1, the Type A/B/C unit-cell coarea cutoff preserving non-slit waste $Y$ in
  Theorem 2, and the Tier 3 chain (1-step axis-parallel detour + slit-immune stability
  Lemma 3.1, covered-only smoothing + 2D FTC Sobolev $Z_+ \lesssim Y^2$, fixed-$\tau$
  phase-defect area, and unweighted single diagonal Fourier mode) hold without gap.
- **What remains for formal kernel confirmation (F1, F2):** `evand/square-packing`’s
  `.github/workflows/verify.yml` (run `49229299949`) checks only the legacy `lean/` spot
  target (Lean `v4.33.1`), not `lean-above-int/` (`v4.36.0`), and no build log or
  `#print axioms` artifact is committed in `dcf08a68`. Running `lake build AboveInt` and
  an axiom/replay audit on a Lean 4.36.0 host (~2–3 wall minutes with Mathlib cache)
  will complete `V3/C3` confirmation.

## Claims by Status

| Claim of #1245 | Status | Result |
| --- | --- | --- |
| Sharp signed tile bound $1 - \iint_Q W_\varepsilon \le \frac{2\varepsilon(\sec\theta-1)}{(1-\varepsilon)^2}$ and $\le 8\varepsilon\theta^2$ ($\varepsilon \le 1/2$) | re-derived; interval-certified; probed | holds; max ratio $(\sec\theta-1)/\theta^2 \le 0.6722$; 10,848 poses tested, 31 sharp hits at ratio $1.000000$ |
| Non-Fourier corollary $s(k^2+m) - k \ge c\,m^{1/3}k^{-2/3}$ ($1 \le m \le k$) | re-derived; Lean code read | holds from global balance + Theorem 1 + upstream coarse energy |
| Theorem 2: $m + Y \le K\varepsilon E^{5/3}$ ($E \ge 1$) and $s(k^2+m) - k \ge c\,m^{3/8}k^{-5/8}$ | re-derived; Lean code read | holds; Type A/B/C cell decomposition preserves $-Y_{i,j}$ on every cell |
| Lemma 3.1 & Sobolev bound: $\lvert g_0^+(a) - g_0^+(b)\rvert \le C_1 w_{\mathrm{out}}(p)$ and $Z_+ \le C_2 Y^2$ | re-derived; Lean code read | holds; Lean’s pointwise $8h^2 + 2K_w^2 w_{\mathrm{out}}^2$ bound handles $Y \to 0$ cleanly |
| Theorem 3: $s(k^2+m) - k \ge c\,k^{-1/2}$ ($k, m \ge 1$) and combined $\max(k^{-1/2}, m^{3/8}k^{-5/8})$ | re-derived; exponent algebra decided | holds; crossover at $m = k^{1/3}$ and vs area bound at $m = k^{3/5}$ verified in exact `Fraction` |
| Exact grid-optimality corollary: $N(x) = k^2$, $W(x) = x^2 - k^2$ on $[k, k + c k^{-1/2})$ | re-derived; Lean code read | holds immediately from `exists_minimumSide_extra_sqrt` and `packingNumber_integer_rect` |
| Lean 4.36.0 hygiene (`AboveInt/` and upstream `c2dc5122` closure) | static scan decided; local kernel replay not run | 7 files, 7,308 lines, 0 escape tokens; local `lake build` pending (F1, F2) |

## Scope and Custody

- **Before Commit 1 (`167bac7d`):** Read only GitHub issue #1245 (body and two comments)
  and repository conventions.
  Froze plan and controls `E-CTRL-1..6`.
- **Before Commit 2 (`c8d950ec`):** Wrote and self-tested `r1245_lean_audit.py` and
  `r1245_analytic_check.py` on synthetic controls only; froze digests.
- **Before Commit 3 (`b4a91323`):** Cloned `evand/square-packing` (`dcf08a68`) and
  `Hakkush-07/square-packing` (`c2dc5122`) with `--filter=blob:none --no-checkout` into
  external scratch space, extracted files with `git archive`, verified MIT (`evand`) and
  Apache-2.0 (`Hakkush-07`) licences, ran both clean-room checkers and
  `devtools.lean_closure`, inspected GitHub Actions runs `49229299949` and
  `49146333564`, and audited the writeup and all six `AboveInt/` modules plus upstream
  `AboveInteger.lean`.
- **Never run:** `lake build AboveInt` or `#print axioms` (`elan`/`lake`/`lean` are
  absent on this host).
  No third-party source file is copied into this repository.

## Mathematical Audit

### Theorem 1: Sharp Signed Tile Bound (`SignedTileBound.lean`)

Let
$w_\varepsilon(t) = (1 - \varepsilon)^{-1} \mathbf{1}_{\{\mathrm{fract}(t) \ge \varepsilon\}}$
and $W_\varepsilon(x, y) = w_\varepsilon(x) w_\varepsilon(y)$. For any closed unit
square $Q$ with inclination $\theta \in (0, \pi/4]$, reflection
$x \mapsto 1 + \varepsilon - x$ reduces to signed angle $+\theta$ while preserving
$w_\varepsilon$. Letting $c_Q(u, v) = \#(Q^\circ \cap \pi^{-1}(u, v))$ on
$\mathbb{T}^2 = [0, 1)^2$:

1. **Multiplicity bound:** $c_Q \in \{0, 1, 2\}$ because
   $\mathrm{diam}(Q^\circ) = \sqrt{2}$ and any three distinct points of $\mathbb{Z}^2$
   have a pair at distance $\ge \sqrt{2}$ (an equilateral triangle of side $1$ does not
   embed in $\mathbb{Z}^2$).
2. **Exact identity:** Because $\iint_{\mathbb{T}^2} c_Q = 1$ and
   $\mathrm{Area}(\bar S_\varepsilon) = 2\varepsilon - \varepsilon^2$,
   $$(1 - \varepsilon)^2 \left(1 - \iint_Q W_\varepsilon\right) = \iint_{\bar S_\varepsilon} (c_Q - 1)
   = \int_0^\varepsilon \Phi_x(u)\,du + \int_0^\varepsilon \Phi_y(v)\,dv - \iint_{[0,\varepsilon]^2} (c_Q - 1)\,du\,dv.$$
3. **1D marginals:** With $R = (\cos\theta + \sin\theta)/2$,
   $r = (\cos\theta - \sin\theta)/2$, and $a = R - 1/2 > 0$, we have
   $2R \le \sqrt{2} < 2$ and $R - 1 = (\cos\theta - 1) - r \le -r$. Thus at most two
   integer shifts intersect $[x_Q - R, x_Q + R]$; whenever two do
   ($\lvert u - x_0\rvert_{\mathbb{T}} \le a$), they lie in opposite triangular end
   zones of slope $\pm(\sin\theta\cos\theta)^{-1}$ and sum to the constant
   $L(\theta) = \frac{2a}{\sin\theta\cos\theta} = 1 - \frac{(1-\cos\theta)(1-\sin\theta)}{\sin\theta\cos\theta} \le 1$.
   Where only one shift meets $Q$, the chord has length $\ell \le \sec\theta$, so
   $\Phi_x(u) \le \sec\theta - 1$ everywhere.
4. **Corner cancellation:** The hole set $M_Q \cap [0, \varepsilon]^2$ splits into
   $T_x = \{\lvert u - x_0\rvert_{\mathbb{T}} > a\}$,
   $T_y = \{\lvert v - y_0\rvert_{\mathbb{T}} > a\}$, and the overlap core
   $M_Q^{\mathrm{core}} \subseteq E_x \times E_y$, where
   $E_x = \{u \in [0, \varepsilon] : \lvert u - x_0\rvert_{\mathbb{T}} \le a\}$ is
   strictly disjoint from $\pi_x(T_x)$ (and likewise $E_y$ from $\pi_y(T_y)$). On
   $\pi_x(T_x)$, only one shift hits $Q$ and misses at least one point, so $\ell < 1$,
   $c_Q(u, \cdot) \in \{0, 1\}$, and replacing $\Phi_x(u)$ by $\sec\theta - 1$ saves at
   least $h_{T_x}(u)$. On $E_x \times E_y$, $w_x, w_y \le 2a$ gives
   $w_x w_y \le a(w_x + w_y)$ (from $(2a - w_x)w_y + (2a - w_y)w_x \ge 0$, avoiding
   division by zero), and the saving
   $\sec\theta - L(\theta) = \frac{1 - \cos\theta}{\sin\theta\cos\theta}$ dominates $a$
   because
   $2a\sin\theta\cos\theta = \sin^2\theta\cos\theta - \sin\theta\cos\theta(1-\cos\theta) \le \sin^2\theta = (1-\cos\theta)(1+\cos\theta) \le 2(1-\cos\theta)$.
5. **Quadratic bound:** For $\varepsilon \in [0, 1/2]$, $(1-\varepsilon)^{-2} \le 4$ and
   $\sec\theta - 1 \le \theta^2$ on $[0, \pi/4]$ (verified algebraically via
   $(1 - \theta^2/2)(1 + \theta^2) = 1 + \frac12\theta^2(1 - \theta^2) \ge 1$ and
   independently certified in 50-digit interval arithmetic by
   `r1245_analytic_check.py`).

### Theorem 2: Unit-Cell Coarea Cutoff (`CoarseAboveInteger.lean`, `RigidityAboveInteger.lean`)

Partitioning $D = [0, k + \varepsilon]^2$ into border
$B_\varepsilon = D \setminus [0, k]^2$ and $k^2$ unit cells $C_{i,j}$ preserves
$-Y_{i,j} = -\mathrm{Area}((C_{i,j} \cap U) \setminus S_\varepsilon)$ on all three cell
types:
- Type A (no tile with $\alpha_Q > s$):
  $-\iint_{C_{i,j}\cap U} W_\varepsilon \le -Y_{i,j}$.
- Type B (only tiles with $\alpha_Q > s$ plus uncovered set): since
  $\iint_{C_{i,j}} W_\varepsilon = 1$,
  $\iint_{C_{i,j}\cap\Omega_s}(1 - W_\varepsilon) - \iint_{C_{i,j}\cap U} W_\varepsilon = -\mathrm{Area}(C_{i,j}\cap U) \le -Y_{i,j}$.
- Type C (mixed): $(1 - W_\varepsilon)_+ = \mathbf{1}_{S_\varepsilon}$ contributes at
  most $2\varepsilon$ on $C_{i,j}$ while
  $-\iint_{C_{i,j}\cap U} W_\varepsilon \le -Y_{i,j}$.

Averaging Type C cell counts over $s \in [t/2, t]$ with $t = E^{-2/3}$ via local
orientation stability yields $\#\{\text{Type C}\} \lesssim E/t = E^{5/3}$; pairing with
upstream `exists_realRectangleRigidity` ($\mathcal{A}_{\le t} \lesssim E^{5/3}$) gives
$m + Y \le K\varepsilon E^{5/3}$, and for $E < 1$ Tier 1 already yields
$1 \le m \le 8C\varepsilon$. The small-waste and $\varepsilon > 1/2$ branches in
`exists_minimumSide_extra_rigidity` (`RigidityAboveInteger.lean:1035-1115`) close
cleanly.

### Theorem 3: $k^{-1/2}$ Lower Bound (`SlitStability.lean`, `SlitEnergy.lean`, `SqrtAboveInteger.lean`)

The four-step Tier 3 proof avoids Fejér-kernel small-angle rigidity
(`DiagonalRigidity`):

1. **Slit-immune local orientation stability (`SlitStability.lean`):** With $C_0 = 5000$
   and $g_0^+(Q) = \max(0, \alpha_Q - C_0\varepsilon)$, compactness extracts a
   zero-waste disk tiling limit on $B(0, 10)$ because
   $\mathrm{Area}(B(0, 10) \cap S_{\varepsilon_n}) \le 880\varepsilon_n \to 0$. In the
   axis-parallel limit branch, `axisParallel_detour_longAligned`
   (`SlitStability.lean:1368`) upgrades every shared-segment contact in $B(0, 7)$ to a
   1- or 2-step chain of aligned contacts of length $\ge 1/3$ inside $B(0, 10)$. Any
   step with positive jump in $g_0^+$ has
   $\max(\alpha_1, \alpha_2) > 5000\varepsilon_n$: either the wedge slope exceeds
   $3600\varepsilon_n$ (Case 1, wedge area dominates the slit intersection) or both
   tiles have inclination $> 1400\varepsilon_n$ (Case 2, affine slices cross
   $S_{\varepsilon_n}$ in at most half their length).
2. **Covered-only smoothing and Sobolev bound (`SlitEnergy.lean`):** On
   `covMass >= 1/2`, the quotient rule cancels constant offsets and integrates only over
   the covered union, bounding $\lvert\nabla h\rvert \le C_g w_{\mathrm{out}}$. On
   `covMass < 1/2`, $w_{\mathrm{out}}$ is bounded below by an explicit positive constant
   for small $\varepsilon$. The Lean proof (`SlitEnergy.lean:835-952`) proves the
   unified pointwise estimate $\alpha_Q^2 \le 8 h(p)^2 + 2 K_w^2 w_{\mathrm{out}}(p)^2$
   on every open tile with $\alpha_Q \ge 2 C_0 \varepsilon$, then integrates using 2D
   FTC Sobolev ($\int h^2 \le (\int \lvert\nabla h\rvert)^2$) and
   $\int w_{\mathrm{out}}^2 \le Y \int w_{\mathrm{out}} = D_{10} Y^2$, establishing
   $Z_+ \le C_2 Y^2$ uniformly down to $Y = 0$.
3. **Fixed-$\tau$ defect and unweighted diagonal mode (`SqrtAboveInteger.lean`):**
   Integrating upstream `exists_real_phaseDefect_section_bound` at its fixed constant
   threshold $\delta$ gives
   $\mathrm{Area}(B_x) + \mathrm{Area}(B_y) \lesssim s(E + X + Z_+)$. Integrating
   `planeMode 1 1` ($e^{2\pi i(x+y)}$) over $[0, k+\varepsilon]^2$ gives modulus at most
   $\varepsilon^2$ (since $\int_0^k e^{2\pi i x}\,dx = 0$). Tiles with
   $\alpha_Q < 2C_0\varepsilon \le 1/260$ not wholly inside $B_x$ or $B_y$ satisfy
   $\mathrm{Re}(e^{2\pi i(x_Q+y_Q)}) \ge 1/4$ (`unit_mul_re_ge_quarter`) and
   $\mathrm{diagSinc}(Q) \ge \alpha_Q^2/2$, yielding
   $X \le C_4(\varepsilon^2 + E + s\varepsilon^2(E + X + Z_+) + Z_+)$.
4. **Closing contradiction (`SqrtAboveInteger.lean:622-829`):** Assuming
   $\varepsilon < c k^{-1/2}$ forces $k\varepsilon^2 \le c^2$, absorbs
   $8\varepsilon Z_+ \le Y/2$ so $Y \le 16\varepsilon X$, uses coarse energy
   $X \le 9 C_5 k^2 \varepsilon^2$ to bound $Z_+ \le 2304 C_2 C_5 c^4 X$, absorbs both
   $s\varepsilon^2 X$ and $Z_+$ into $X/2$, giving $X \le 14 C_4 k \varepsilon$ and
   $1 \le m \le 8\varepsilon X \le 112 C_4 c^2 \le 1/2$, contradiction.
   Every constant choice in lines 629–664 is checked explicitly.

## Findings

All five findings are **notes** (zero blocking, major, or minor defects):

- **F1 (note — local Lean replay pending):** `elan`, `lake`, and `lean` are absent on
  this review host, so `lake build AboveInt` did not run locally.
  File a follow-up validation bead (parallel to `#1228`’s `think-iie2`) priced at ~2–3
  wall minutes on a Lean 4.36.0 host with Mathlib cache to build `AboveInt`, check
  `#print axioms`, and run `replayFromImports`.
- **F2 (note — CI scope and retained producer build receipts):**
  `evand/square-packing`’s `.github/workflows/verify.yml` (run `49229299949` on
  `dcf08a68`) tests only the legacy `lean/` spot target (Lean `v4.33.1`), not
  `lean-above-int/` (Lean `v4.36.0`), and no build log or `#print axioms` output file is
  committed in `dcf08a68`. Under
  [`epistemics.md`](../../../epistemics.md#reported-formal-proofs-and-source-builds),
  source-build admission at `V3` requires retained `build_receipt` and `axioms_receipt`
  files. Until local Lean replay runs (or producer build/axiom receipts are committed and
  retained), the formalization claim stands at **`V0/C1`** (`V3/C1` as an audited public
  mathematical proof; target **`V3/C3`** upon local Lean 4.36.0 replay).
- **F3 (note — placement and ineffective constants):** Tiers 2 and 3 carry ineffective
  existential constants from compactness and settle no finite count $n \le 324$. Place
  the entry in
  [`packing/frontier/asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)
  under `lower_bounds`, not in `results.yaml` (`think-kqi1`).
- **F4 (note — AI-system-family overlap and exploratory Section 5):** Issue #1245
  discloses Gemini and Claude assistance; this review lane ran on Gemini, so
  authoring-diversity overlap exists and is disclosed (`epistemics.md`, “The
  Independence Ladder”). Section 5 of the note (`H_\varepsilon`, `[measured]`) is
  explicitly marked exploratory and is not part of the Lean claim.
- **F5 (note — Comment 1 follow-up by Hakan Karakuş):** Comment 1 on #1245
  (`Hakkush-07`, `8be3389`, 2026-12-14T22:13:26Z) reports closing the exponent gap to
  $s(k^2 + 1) - k \asymp k^{-2/5}$ by building directly on Evan Daniel’s signed tile
  bound and slit-stability modules.
  That follow-up is a separate claim requiring its own intake and Stage 4 review; per
  [`epistemics.md`](../../../epistemics.md#significance-and-novelty), later supersession
  does not reduce #1245’s significance score.

## Recommended Registration Metadata

- **Target record:** `packing/frontier/asymptotic-waste-bounds.yaml` (`lower_bounds`);
  do not add to `results.yaml`.
- **Rungs:** `V0/C1` for the unbuilt formalization claim (`V3/C1` as an audited
  mathematical proof); target `V3/C3` once a Lean 4.36.0 replay bead confirms
  `lake build AboveInt`, `#print axioms`, and `replayFromImports`.
- **Significance:** `S4` (reusable sharp signed tile bound and slit-immune Sobolev
  technique establishing the first sub-linear $k^{-1/2}$ / $m^{3/8}k^{-5/8}$ lower-bound
  family and exact grid-optimality interval just above every integer).
- **Follow-up bead:** Local Lean 4.36.0 replay of `evand/square-packing@dcf08a68`
  (`lean-above-int/`), estimated cost ~0.1 CPU-hours (~2–3 min wall with Mathlib cache).

## Questions for the Author

1. Would you consider adding `lean-above-int/` (with `#print axioms` on the 12 exported
   theorems) to `.github/workflows/verify.yml` or committing a clean build/axiom receipt
   beside `lean-above-int/README.md` so third-party audits can inspect a pinned
   execution receipt alongside the source?

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
