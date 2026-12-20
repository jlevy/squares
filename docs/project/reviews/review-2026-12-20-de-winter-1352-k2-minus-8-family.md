# Joost de Winter’s Eight-Deletion Shrinkage Family $k - s(k^2 - 8) < 0.95/k$ ($k \ge 10$) and Five Raised Lower Bounds (#1352): Stage 4 Mathematical Review

**Date:** 2026-12-20 UTC. **Subject:** issue
[#1352](https://github.com/jlevy/squares/issues/1352) (“k − s(k² − 8) < 0.95/k for every
k ≥ 10, and raised lower bounds for 833, 891, 892, 952 and 953”, filed
2026-12-20T16:45:09Z by Joost de Winter, `@JoostdeWinter`). It rests on
`eight_deletions_dec20/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f3e1105391d6889626bdf975f6d111bbdcd1a269/eight_deletions_dec20)
at commit `f3e1105391d6889626bdf975f6d111bbdcd1a269` (2026-12-20T16:27:42Z, MIT; `main`
HEAD when fetched):

- `eight_deletions_dec20/` (91 tracked files inside the folder plus root `LICENSE`, Git
  tree `498d1d1dcac6bb8ab25b738f248a2d81a6c823b4`, `89/89` `SHA256SUMS` digests
  verified): manuscript `SquareMath-Eight-Deletions.pdf` and matching TeX source
  `SquareMath-Eight-Deletions.tex`, documentation (`README.md`, `FAST.md`, `Issue.md`),
  tables (`bounds.csv`, `eight.csv`), Python exact-arithmetic drivers (`get_base.py`,
  `verify_files.py`, `tables.py`, `contraction.py`, `from_literal.py`, `controls.py`,
  `verify.py`), accelerated side-23 reference checker (`reference/{run.py, geometry.py,
  sweep.py, filter.cpp, positive.cpp}`), archived logs (`receipts/`), and nine separate
  direct bounds (`area/`, `line/`, `check316.py`, Sections 1 and 9, outside `#1352`).
- Pinned base reference fetched by `get_base.py` from
  [pj-mathematician/square-packing-proofs](https://github.com/pj-mathematician/square-packing-proofs/tree/e544dcb0c1961ddb24a6e4e19b081b34cacaec2d/k2minus7-family)
  at commit `e544dcb0c1961ddb24a6e4e19b081b34cacaec2d` (`#1331` / `T-443`):
  `FAMILY66P_c22518d8f2f4b052.tar.gz`, `incumbent.board.json`, `PROOF.md`, and
  `REPLAY.md` (`4/4` byte-identical to the retained `T-443` custody digests).

The issue makes three claim groups for unit squares with unrestricted rotations and
disjoint interiors (all inequalities strict):

- **A, five raised strict lower bounds (`k = 29, 30, 31`).** $s(833) > 28.96767$,
  $s(891) > 29.93855$, $s(892) > 29.96988$, $s(952) > 30.94244$, and
  $s(953) > 30.97177$.
- **B, uniform contraction family (`k >= 32`).** For every integer $k \ge 32$ and every
  $8 \le d \le 7 + \lfloor(k - 14)/6\rfloor$,
  $$s(k^2 - d) > k - \frac{d - \sigma}{2(k - 14)}, \qquad \sigma = \frac{2197817169088645079}{312500000000000000},$$
  giving $s(k^2 - 8) > k - 7/(8k)$ (empty area $> 25/4$) and $s(k^2 - 9) > k - 7/(4k)$
  (empty area $> 11/2$) for every $k \ge 32$.
- **C, complete eight-deletion shrinkage family (`k >= 10`).** Combining standing `main`
  lower bounds for $10 \le k \le 29$ (`T-440` / `#1325` and `T-441` / `#1330`, with
  strict upgrades at $k = 19, 20, 21$ in `T-454` / `#1344`) with Claim A ($k = 30, 31$)
  and Claim B ($k \ge 32$), for every integer $k \ge 10$,
  $$0 \le k - s(k^2 - 8) < \frac{0.95}{k},$$ forcing empty area $> 6.1$ for every
  $k \ge 10$, $> 49/8$ for every $k \ge 29$, and $> 25/4$ for every $k \ge 31$.

## Verdict

- **Assurance verdict:** **`V3/C2`** (whole derived theorem; **Significance `S4`**).
- **Confirmation kind:** the side-23 reference cover (`FAMILY66P`) was confirmed,
  reproduced with the producer’s verification code under UBSan (with exact digest parity
  against `#1331` / `T-443`), and every exact rational scalar identity, table row,
  polynomial forward difference, and frontier comparison was independently
  re-implemented in clean-room exact `Fraction` arithmetic.
  The new analytic reduction in Sections 2–8 was audited line by line from first
  principles (`proof-audited`) by Gemini (Antigravity, distinct AI system family from
  both disclosed OpenAI GPT-6.3 Astra and commit trailer Claude Opus 5.5).
- **Why `V3/C2` rather than `V3/C3`:** under `epistemics.md` (Scope and Composition), a
  derived claim takes the minimum rung of its inputs and the derivation itself.
  Every machine-checkable input (`FAMILY66P` side-23 cover, `T-443` periodic board,
  standing `main` bounds for $10 \le k \le 29$, and all exact `Fraction` evaluations in
  `contraction.py` and `from_literal.py`) stands at `V3/C3`. However, the core geometric
  step of `#1352` (Sections 2–8: non-uniform $C^1$ contraction, angle-shifted inscribed
  unit tile, step-crossing decomposition, turning-angle area flux, convex-ramp midpoint
  hinge lemma, chord-shortening logarithmic derivative, and concentric-enlargement slice
  accounting for unused line mass) is a multi-page written real-analysis proof with no
  proof-assistant formalization and no direct shrunk-board geometric coverage
  certificates. Under `epistemics.md` and `devtools/check_results.py`, an audited written
  proof (`method: proof-audited`) supports `V3/C2` (matching `T-448`), not `V3/C3`.
  Reaching `V3/C3` on the derived claims requires either a locally built formalization
  of Sections 2–7 or direct geometric certificates on the shrunk boards.
- **Mathematical soundness:** **ACCEPTED.** Every inequality in Sections 2–8 and Section
  10 was re-derived from first principles and holds rigorously.
  One minor prose slip in Section 4 (line 163, finding **F1**) misstates which point
  shares the side of the jump line with $X_i$, while the stated numerical inequality
  $\lvert X_i - j\rvert < 0.708$ and the crossing strip width $\rho = 0.708 b$ remain
  strictly true.

## Adversarial Mathematical Audit of Sections 2–8

Every step of `SquareMath-Eight-Deletions.tex` (confirmed identical in text and tables
to `SquareMath-Eight-Deletions.pdf`) was re-derived from first principles.

### Section 2: Reference Cover and Non-Uniform Contraction

- **Reference measure.** By `#1331` (`T-443`, `base/PROOF.md` Sections 2–3), for every
  integer $k \ge 22$ the nonnegative $D_4$-symmetric measure $\mu = p\,dx\,dy + \nu$ on
  $B = [0, k]^2$ gives every closed unit square in $B$ mass at least $1$, has total mass
  $k^2 - \sigma$, and carries no point atoms ($\nu$ is 1D Lebesgue measure with
  piecewise-constant tenth-segment densities on horizontal and vertical rails).
- **Area coefficients.** Clean-room exact reconstruction from `incumbent.board.json` and
  `R50Board.lean` confirms $0 \le \text{wall}[0]/u = 13/10^9 \le \dots \le
  \text{wall}[9]/u = 164449189/250000000 \le 1$, central-strip jump total
  $2(1 - \text{wall}[0]/u) = 1.999999974 \le 2$, affine $V$-slope
  $4(1 - \text{wall}[0]/u) = 3.999999948$, central column integral
  $S = k - 13.856049158$, and exact parity of $A(k)$ and $V(k)$ across
  $k \in \{29, 30, 31, 32, 33, 40, 52\}$.
- **Contraction map.** With $a_0 = 10.72$, $2a_0 + 2w \le k$, $0 < e \le 0.015$,
  $0 < \beta \le 0.014$, $b = \beta e$, and $h$ the unit-height trapezoid supported on
  $[a_0, k - a_0]$ with ramps of width $w$, $F'(x) = 1 - b - e h(x) \ge 1 - 0.01521 =
  0.98479 > 0$, so $\Phi = (F, F)$ is a $C^1$ bijection mapping $B$ onto $[0, k - eM]^2$
  with $M = W + \beta k$, $W = k - 21.44 - w$. For any unit tile $U$ with inverse image
  $P = \Phi^{-1}(U)$ and preimage center $X$, half-diagonal $1/\sqrt{2} < 0.708$ gives
  $\lvert v_i - X_i\rvert \le 0.708/(1 - b - e) < 0.72$. Hence $h(X_i) > 0$ forces $P$
  strictly inside the central strip $(10, k - 10)$ in coordinate $i$.

### Section 3: Inscribed Rotated Tile $Q \subset \operatorname{int} P$

- **Orientation existence and constants.** By $D_4$ symmetries commuting with $\Phi$,
  assume $U$ has orientation $\phi \in [0, \pi/4]$. With $H = \max(h(X_x), h(X_y))$,
  $g(\theta) = \theta + \arctan(e \sin\theta(\cos\theta - \sin\theta) H)$ maps $0$ to
  $0$ and $\pi/4$ to $\pi/4$, so IVT yields $\theta \in [0, \pi/4]$ with
  $g(\theta) = \phi$. Exact calculus verifies $s a \le (\sqrt{2} - 1)/2 < 0.208$ and
  $s a^2 = t(1-t)^2/(1+t^2)^{3/2}$ maximized at $1 - 3t - 2t^2 = 0$,
  $t^* \in (0.28077, 0.28078)$, with maximum $< 0.13$.
- **All four normals checked explicitly.** Quarter-turn rotations of $2Q_0$ permute and
  reflect the two profiles $u \mapsto h(X_x \pm u)$, $u \mapsto h(X_y \pm u)$ while
  preserving $H$, $[0, 1]$-boundedness, and the $1/w$-Lipschitz bound — the only
  properties of $h$ used in Section 3.
- **Monotonicity and projection bounds.** $c - s z - s = a(1 - e s^2 H) \ge 0$ holds for
  all $\theta \in [0, \pi/4]$, so $c - sz \ge s \ge 0$ and $s + cz \ge 0$. Every point
  of $2Q_0$ is dominated coordinatewise by the edge $x = (1 - sy)/c$,
  $-a \le y \le B_1 = c + s$, where the uncontracted projection equals $1 + z(y - s)/c$.
  - *Both offsets nonnegative ($0 \le y \le B_1$, $x \ge a$):* Using $(t)_+ \ge t$,
    $D_i(v) \ge 2\int_0^{\min(v,a)/2} (H - u/w)_+\,du \ge \min(v,a)(H - \Delta)_+$ with
    $\Delta = a/(4w)$ holds even when $\Delta \le H < 2\Delta$. When $x$ attains $H$,
    the excess over $1 - b$ is at most $z - e s a (H - \Delta)_+ \le e s a \Delta <
    0.0325 e / w < b$ by guard (1). When $y$ attains $H$, the exact identity
    $y/B_1 - (y - s)/c = s(B_1 - y)/(c B_1) \ge 0$ and $\min(y, a) \ge a y / B_1$ scale
    the same bound by $y/B_1 \in [0, 1]$. (When $y < s$, $(1 - b) z (y - s)/c \le 0$ is
    still bounded above by $z$ and by $(y/B_1) z$.)
  - *Negative offset ($y = -r$, $0 < r \le a$):* Cross-multiplication gives
    $(r + s)(c - s) - r c = s(a - r) \ge 0$, so $1 + z(-r - s)/c \le 1 - z r / a$.
    Multiplying by $(1 - b)$ keeps the positive cross-term $+ b z r / a$. Combining with
    $\lvert D_y(-r)\rvert \le r \min(1, H + \Delta)$ cancels $\pm z r / a$ and leaves
    $1 - b + (r/a)(b z + e s a \Delta + e a c z) < 1$ by guard (1). Dividing by
    $\sqrt{1 + z^2} \ge 1$ preserves $< 1$, establishing
    $\Phi(Q) \subset \operatorname{int} U$ and hence $Q \subset \operatorname{int} P$.

### Section 4: Area Price (Step Crossings and Tile Turning)

- **Step crossings (finding F1 — minor prose slip, inequality intact).** Comparing
  $v = \Phi^{-1}(u)$ and $r = X + u - \Phi(X)$ across an internal unit edge at
  $j \in \{1, \dots, 10\} \cup \{k - 10, \dots, k - 1\}$: because $F'(t) \le 1 - b < 1$
  everywhere, $r_i - X_i$ and $v_i - X_i$ have the same sign with
  $\lvert r_i - X_i\rvert < \lvert v_i - X_i\rvert$. Consequently, when $v_i$ and $r_i$
  straddle $j$, the ordering is $X_i < r_i < j < v_i$ or $v_i < j < r_i < X_i$: $X_i$
  and $v_i$ are on opposite sides of $j$, whereas $X_i$ and $r_i$ are on the *same*
  side. Line 163 writes “$X_i$ and $r_i$ must be on opposite sides, so
  $\lvert X_i - j\rvert \le 0.708$.” The prose clause is reversed, but the bound remains
  strictly true: since $j$ lies between $X_i$ and $v_i$ with
  $\lvert v_i - X_i\rvert < 0.72$, both $X_i$ and $j$ lie in $[0, 10.72]$ (or
  $[k - 10.72, k]$), so $h \equiv 0$ on the closed segment between $X_i$ and $j$. Thus
  $F(j) - F(X_i) = (1 - b)(j - X_i)$ exactly, giving
  $$\lvert X_i - j\rvert = \frac{\lvert F(j) - F(X_i)\rvert}{1 - b} \le \frac{1/\sqrt{2}}{1 - b} < 0.70726 < 0.708$$
  for every $b \le 0.015 \times 0.014 = 0.00021$ (checked exactly in `Fraction`
  arithmetic: $(0.708(1 - b_{\max}))^2 = 0.501053\dots > 1/2$). The identity
  $r_i - j = (u_i - F(j)) + b(X_i - j)$ with opposite signs on $r_i - j$ and
  $u_i - F(j)$ then gives
  $\lvert u_i - F(j)\rvert \le b \lvert X_i - j\rvert < 0.708 b = \rho$. Splitting $v$
  to $(r_x, v_y)$ to $r$ gives at most $\frac{1}{2}\rho V$ on vertical edges and
  $\frac{1}{2}\rho(1 + 2\rho)V$ on horizontal edges (combining equal central jumps so
  every endpoint lies within $10$ of a wall), totaling
  $\rho(1 + \rho) V \le \rho(1 + 2\rho) V$ (equation (2)).
- **Turning flux.** When both coordinates are active, $Q, R \subset (10, k - 10)^2$
  where $p \equiv 1$. When only $x$ is active, direct intersection of the four
  half-planes confirms
  $s_u c_u \ell_u(v) = \min\{s_u, ((c_u + s_u)/2 - \lvert v\rvert)_+\}$,
  $m_u(v) = ((c_u - s_u) - (c_u^2 - s_u^2)\ell_u(v))/2$ on the upper sloping branch,
  $\lvert m_u(v)\rvert \le (c_u - s_u)/2$, and
  $\frac{d}{du}\operatorname{Area}(Q_u \cap \{y \ge v\}) = \ell_u(v) m_u(v)$ on both
  branches. Since $s_\phi \le s + c z \le s(1 + e)$ and $c_\phi \le c_\theta$,
  $\ell_u(v) \le (1 + e)\ell_\phi(v)$ for $u \in [\theta, \phi]$, yielding equation (3)
  with $\ell_\phi(\lvert F(j) - F(X_y)\rvert) \ge \ell_\phi(\lvert j - X_y\rvert)$.

### Section 5: Midpoint Hinge Estimate and Chord Shortening

- **Midpoint estimate (4).** Forming $f_r(x) = \sup_{\lvert d\rvert \le r} f(x + d)$
  extends the height-$1$ plateau by $2r$ (creating a flat plateau of length $2r$ even if
  $f$ had a zero-length plateau) with unchanged convex ramps and at most two downward
  slope jumps $q_1, q_2 \le q$ at $z_1, z_2$. Adding $q_1(x - z_1)_+ + q_2(x - z_2)_+$
  produces a globally convex function $g$. For each hinge and each interval
  $I_i = [a_i, b_i]$ of length $L_i \le \sqrt{2}$, splitting at $z_k$ gives
  $\int_{I_i} (x - z_k)_+\,dx - L_i(m_i - z_k)_+ \le L_i^2/8 \le 1/4$ when
  $z_k \in (a_i, b_i)$ and $0$ otherwise.
  Since the intervals are disjoint, each $z_k$ contributes at most $q/4$, proving
  $\sum_i f(x_i)\lvert I_i\rvert \le \int f + 2r + q/2$.
- **Application to turning area (5).** For $f = h \circ F^{-1}$,
  $f'(u) = h'(x)/(1 - b - e h(x))$ is increasing on both ramps (convex ramps),
  $\int f \le W$, and $q = 1/(w(1 - b - e))$ satisfies $q/2 < 0.51/w$ (checked in
  `contraction.py`). Tilted tiles have no horizontal edges, so their chords on
  $y = F(j)$ have disjoint interiors, with $r = 1/2$, total central-strip jump $\le 2$,
  and factor $2$ for the transposed axis, yielding (5).
- **Chord shortening (6).** On the middle branch $\partial_u \ell_u > 0$. On the sloping
  branch, writing $N = (c_u + s_u)/2 - \lvert v\rvert \in (0, s_u]$,
  $-\partial_u \log \ell_u = \frac{(c_u - s_u)(c_u + s_u)}{s_u c_u} - \frac{c_u - s_u}{2N}
  \le \frac{(c_u - s_u)(c_u/2 + s_u)}{s_u c_u} = \frac{1}{2t} + \frac{1}{2} - t$, which
  decreases in $t = \tan u$. Since $c_u + s_u$ increases, $\ell_u(v)$ stays positive
  throughout $[\theta, \phi]$. Multiplying the bound at $\theta$ by
  $\phi - \theta \le e s a H$ gives
  $e H \frac{(1 - t)^2(1/2 + t)}{1 + t^2} \le \frac{1}{2} e H$ (since
  $\frac{1}{2}(1 + t^2) - (1-t)^2(1/2 + t) = t^2(2 - t) \ge 0$ on $[0, 1]$), yielding
  (6).

### Sections 6 and 7: Unused Line Mass, Total Cost, and Uniform Range (Critical Audit)

Joost de Winter specifically flagged Sections 6 and 7 for careful review.
Every step was verified from first principles and stress-tested at boundary edge cases:

- **Shortened-chord midpoint bound ($r = 1/4$).** Suppose
  $\ell_\phi(v) < \ell_\theta(v)$.
  - On the middle branch at $\theta$:
    $\lvert m_\theta(v)\rvert \le a s / (2c) \le c/8 < 1/4$ (by AM-GM,
    $(c - s)s \le c^2/4$).
  - On a sloping branch at $\theta$ (WLOG $v > 0$): since $c_u - s_u$ decreases and
    $c_u + s_u$ increases, $v$ also lies on the sloping branch at $\phi$. Subtracting
    $s c \ell_\theta = B_1/2 - v$ from
    $s_\phi c_\phi \ell_\phi = (c_\phi + s_\phi)/2 - v$ and using
    $\ell_\phi < \ell_\theta$ and the exact identity
    $(c_\phi + s_\phi - B_1)(c_\phi + s_\phi + B_1) = 2(s_\phi c_\phi - s c)$ gives
    $$\ell_\theta > \frac{(c_\phi + s_\phi - B_1)/2}{s_\phi c_\phi - s c} = \frac{1}{B_1 + c_\phi + s_\phi}.$$
    Writing $\delta_1 = c_\phi + s_\phi - B_1 \in [0, \phi - \theta] \subset [0, e s]$
    and $c^2 - s^2 = a B_1$ gives
    $$m_\theta(v) < \frac{a}{2}\left(1 - \frac{B_1}{2 B_1 + \delta_1}\right) = a\left(\frac{1}{4} + \frac{\delta_1}{4(2 B_1 + \delta_1)}\right) \le a\left(\frac{1}{4} + \frac{e s}{8}\right) \le (1 - s)\left(\frac{1}{4} + \frac{e s}{8}\right) \le \frac{1}{4}$$
    since $B_1 \ge 1$ and $e \le 0.015 < 2$. Meanwhile at $\ell_\theta \le 1/c$,
    $m_\theta(v) \ge -a s / (2c) > -1/4$. Thus $\lvert m_\theta(v)\rvert \le 1/4$.
- **Line window $w_y^*$ and $J_0$.** On each retained row $y \in \frac{1}{10}\mathbb{Z}
  \cap ([0, 10] \cup [k - 10, k])$, if $\lvert x - x'\rvert \le 1.44$ (off tenth
  endpoints), then $\lvert\lfloor 10x\rfloor - \lfloor 10x'\rfloor\rvert < 15.4$, hence
  $\le 15$, so $w_y^*(x) \le w_y(x')$. On the central strip $10 < x < k - 10$
  ($k \ge 29$), every window of radius $15$ contains a full period of $10$ interior
  segments, so $w_y^* \le g_y$; the two transition zones ($j \le 114$ and
  $j \ge 10k - 115$) are disjoint for $k \ge 29$ ($175 > 114$), making the integral
  exact affine $J_{\text{exact}}(k) = J_{\text{exact}}(29) + (k - 29) G_0$ with
  $J_{\text{exact}}(29) = 1213506207533991391/39062500000000000 \approx 31.0657589 > 31$.
- **Single-slice weighted inequality (7) — all cases airtight.** For a strictly
  separated packing on $[0, k - eM]^2$, fix a retained row $y$ and tile $U$ with
  nonempty horizontal slice $P_y$. Since $\lvert y - X_y\rvert < 0.72$, $h(X_y) = 0$ and
  $H = h(X_x)$. By FTC, $u = (1 - b)\lvert P_y\rvert - e\int_{P_y} h$, giving
  $\lvert P_y\rvert - \ell \ge b\lvert P_y\rvert + e\int_{P_y} h - l$ where
  $l = (\ell - u)_+$.
  - *Case $h(X_x) > 0$:* $P_y \subset (10, k - 10)$, so $w_y \ge g_y \ge w_y^*$ on
    $P_y$; multiplying the length inequality by $g_y \ge 0$ directly proves (7)
    regardless of the sign of $e\int_{P_y} h - l$.
  - *Case $h(X_x) = 0$, $P_y$ disjoint from active strip:* Here $H = 0$, so $Q = R$,
    $\phi = \theta$, $l = 0$, $\int_{P_y} h = 0$, and $\lvert P_y\rvert < 1.44$;
    $w_y \ge \sup_{P_y} w_y^*$ on $P_y \setminus Q_y$ pays $b\int_{P_y} w_y^*$.
  - *Case $h(X_x) = 0$, $P_y$ straddling the active boundary $10.72$ (WLOG
    $X_x \le 10.72 < r$):* Again $Q = R$ and $l = 0$. Because both $y$ and $X_y$ lie in
    $[0, 10.72]$ (or $[k - 10.72, k]$), $F(y) - F(X_y) = (1 - b)(y - X_y)$ **exactly**.
    Let $Q_0$ be $U$ shifted to the origin; convexity and $0 \in Q_0$ imply
    $Q_0 \subset \frac{1}{1 - b} Q_0$, so when $Q_y$ is nonempty its right endpoint $q$
    satisfies
    $$q - X_x \le \frac{F(r) - F(X_x)}{1 - b} = (r - X_x) - \frac{e}{1 - b}\int_{10.72}^r h,$$
    hence $r - q > E := e\int_{10.72}^r h$. Since also $r - 10.72 \ge E$, the reserved
    subinterval $A = [r - E, r]$ lies inside $(10.72, r] \cap (P_y \setminus Q_y)$ (and
    likewise when $Q_y = \emptyset$), where $w_y \ge g_y$, paying $g_y E$. The remaining
    set $(P_y \setminus Q_y) \setminus A$ has length at least
    $\lvert P_y\rvert - \ell - E \ge b\lvert P_y\rvert$ and lies within diameter
    $< 1.44$ of all of $P_y$, paying $b\int_{P_y} w_y^*$. (An adversarial boundary
    stress test across `714` straddling slices confirmed zero violations.)
- **Summation, strictness, and uniform quadratic.** Outside $\bigcup P_y$, $b + e < 1$
  and $\operatorname{supp} h \subset (10, k - 10)$ pay both terms.
  Applying (6) and (4) with $f = h$, $q = 1/w$, $r = 1/4$ to the disjoint intervals
  $Q_y$ with $l > 0$ bounds $\sum l \le \frac{1}{2} e(W + 1/2 + 1/(2w))$ per row.
  Doubling for vertical lines, expanding $\int_B p J = (1-b)^2 A - 2(1-b)eWS + e^2 W^2$,
  and combining (2) and (5) matches $n \le k^2 - \sigma - 2eC + e^2 D$ term for term.
  Strictness follows cleanly by decreasing $e$ slightly to $e' < e$ (preserving guard
  (1) and $2e'C - (e')^2 D > d - \sigma$) and scaling tile centers by $L'/L > 1$ at
  fixed unit side lengths, which strictly separates every pair and every wall.
- **Uniform range $k \ge 32$.** With $w = 4$, $\beta = 0.010$, and
  $e = (d - \sigma)/(2(k - 14)M)$ for $8 \le d \le 7 + \lfloor(k - 14)/6\rfloor$,
  $\sigma > 7$ yields $e M < 1/12$, so $e < 1/(12 M(32)) \approx 0.01211 < 0.015$. In
  $C(k) - (k - 14)M(k)$, the $(1 + \beta) k^2$ leading terms cancel identically, making
  $P(k) = 24 M(C - (k - 14)M) - D$ an exact quadratic in $k$. Clean-room exact
  `Fraction` evaluation confirms $P(32) \approx 121.5508 > 0$,
  $\Delta P(32) \approx 97.0713 > 0$, $\Delta^2 P(32) \approx 20.2829 > 0$, and exact
  agreement across $k = 32..100$. Monotonicity of $k/(k - 14)$ at $k = 32$ then yields
  $s(k^2 - 8) > k - 7/(8k)$ ($30.9435 < 31.5$) and $s(k^2 - 9) > k - 7/(4k)$
  ($62.9435 < 63.0$) for every $k \ge 32$.

## Clean-Room Verification Against Standing `main`

- **Five raised strict lower bounds vs.
  standing `main` upper bounds (`0` contradictions).** Checked against the published
  `n = 325..1024` witness manifest (`corpus/n-325-1024/witnesses/v1/manifest.json`,
  SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`):

| $n$ | $k$ | $d$ | Previous LB (source) | New strict LB | Gain | Standing UB | $L^2 - n$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 833 | 29 | 8 | `28.9674` (`T-441` / `#1330`) | `> 28.96767` | `+0.00027` | `29` | `6.1259052289` |
| 891 | 30 | 9 | `29.934959854` (`#1290`) | `> 29.93855` | `+0.003590146` | `30` | `5.3167761025` |
| 892 | 30 | 8 | `29.958600909` (`#1290`) | `> 29.96988` | `+0.011279091` | `30` | `6.1937072144` |
| 952 | 31 | 9 | `30.93787802` (`#1290`) | `> 30.94244` | `+0.00456198` | `31` | `5.4345931536` |
| 953 | 31 | 8 | `30.960449313` (`#1290`) | `> 30.97177` | `+0.011320687` | `31` | `6.2505369329` |

- **`eight.csv` ($10 \le k \le 31$) and independence from `#1351`.** All 22 rows of
  `eight.csv` were verified in exact `Fraction` arithmetic (`k*(k - L)` and `L^2 - n`
  match every column, max `k*(k - L) = 0.946 < 0.95` at $k = 22$, min empty area
  `6.109849 > 6.1` at $k = 22$, `0` upper-bound contradictions).
  Crucially, even if all smaller bounds from `eight_deletions_dec20`
  ($k = 11, 12, 13, 14, 18$, tracked outside `#1352`) are replaced by standing `main`
  (`T-440` `#1325` and `T-441` `#1330`), the range $10 \le k \le 29$ **already**
  satisfies $k(k - L) \le 0.946 < 0.95$ (specifically `0.940656` at $k = 11$, `0.809661`
  at $k = 12$, `0.742766` at $k = 13$, `0.674866` at $k = 14$, `0.468` at $k = 18$, and
  `0.9454` at $k = 29$). Thus `#1352`’s family theorem $k - s(k^2 - 8) < 0.95/k$ for all
  $k \ge 10$ is completely independent of the nine smaller bounds.

## Non-Blocking Findings

- **F1 (Minor prose slip in Section 4, line 163 — non-blocking).** Line 163 states “In a
  crossing $X_i$ and $r_i$ must be on opposite sides, so
  $\lvert X_i - j\rvert \le 0.708$.” As shown above, $X_i$ and $v_i$ lie on opposite
  sides of $j$ while $X_i$ and $r_i$ lie on the same side.
  Replacing the sentence with “In a crossing $X_i$ and $v_i$ lie on opposite sides of
  $j$, so
  $\lvert X_i - j\rvert = \lvert F(j) - F(X_i)\rvert/(1 - b) \le (1/\sqrt{2})/(1 - b) < 0.708$”
  closes the prose slip with zero change to any constant, equation, or code.
- **F2 (AI-authorship disclosure mismatch — non-blocking).** Issue `#1352`, `README.md`,
  and `SquareMath-Eight-Deletions.tex` credit `GPT-6.3 Astra`, while commit
  `f3e1105391d6` carries `Co-Authored-By: Claude Opus 5.5` (same pattern noted in
  `#1325`, `#1330`, `#1344`). Does not affect mathematical validity or reviewer
  independence (Gemini is distinct from both families).
- **F3 (Shared directory with nine smaller bounds — informational).** The upstream
  folder `eight_deletions_dec20/` also bundles 9 direct area/line certificates
  (`112, 113, 135, 136, 160, 161, 187, 188, 316`; Sections 1 and 9). Those are outside
  `#1352` and are not required for `#1352`’s claims.

## Replay Receipts and Negative Controls

Host: Apple M1 Pro (`arm64` macOS, Apple clang 21.0.0, Python 3.14.7, NumPy 2.5.2).

- **Build check
  (`-Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all -O3 -UNDEBUG`):** `0`
  compiler warnings on `reference/filter.cpp` and `reference/positive.cpp`.
- **Fast contraction & literal replay (`verify.py --n 833 891 892 952 953`):**
  `COMPLETE 3.22 s` (`89/89` `SHA256SUMS`, `tables.py`, `contraction.py`, and
  `from_literal.py` against `R50Board.lean` SHA-256 `2005e9a60549c4d0...` all PASS).
  Exact margins (`contraction.py` / `from_literal.py`): `833` (`1.475e-4` / `1.576e-4`),
  `892` (`1.244e-4` / `1.318e-4`), `953` (`7.085e-5` / `7.645e-5`), `891` (`2.927e-4` /
  `3.091e-4`), `952` (`1.775e-4` / `1.898e-4`). Diagnostic `controls.py`: PASS
  (`576,000` projected points, max doubled projection `0.9999989596`, `14,626` shortened
  chords, `2,390` inactive centers reaching active strip).
- **Full side-23 reference replay under UBSan
  (`verify.py --reference --sanitize --jobs 8`):** `COMPLETE 298.15 s` wall (`297.74 s`
  reference run; `651.91 s` user + `14.35 s` sys = `666.26 CPU s` = `11.10 CPU-min`),
  `0` UBSan violations, `83/83` archive sources verified, built-in negative control
  refused at the exact 38-digit witness.
  **100% SHA-256 parity with `#1331` (`T-443`) retained receipts:**
  - `SEED_PRICES.json`:
    `b37e4d478391ff14d541af61e7b5c3dd676e26b5d420131a6ca77a0d2e5ddcb6`
  - `NEAR_EXTERNAL.json`:
    `0129c26f5e2b59ccdbf811d4c1d67a298122844e768e52525feed9eed3964f67` (`5,649`
    controls, `67,540,255` fitted addresses, `1,688,506,375` Bernstein ranks,
    `2,152,642` exact restorations, `48,400` upright prices, `820` ties)
  - All 7 `sweep_*_*.json` digests and all 3 collar meshes (`21,099,530` vertices total)
    identical to `T-443`.
  - All `1,289,408` terminal positive-angle origins freshly repriced under UBSan
    (`53,955,892` boxes, `0` holes).
- **Independent negative / mutant controls (8/8 rejected):**
  - `1352-M1` (`SIG` perturbed by `-0.0004`, inflating reference mass): `5/5` finite
    counts rejected by `contraction.py`.
  - `1352-M2` & `1352-M2b` (`L` raised by `+0.00005` / `+0.00006` at $n = 953$):
    rejected by both `contraction.py` (`margin = -0.00164`) and `from_literal.py`.
  - `1352-M3` (perturbing uniform threshold from $k = 32$ to $k = 31$ for $d = 9$,
    $\alpha = 7/4$): rejected (`31*(9 - SIG) >= 2*(7/4)*(31 - 14)`).
  - `1352-M4` (1-byte bit flip in `base/incumbent.board.json`): rejected by SHA-256
    assertion in `contraction.py`.
  - `1352-M5a` & `1352-M5b` (attenuating $G_0$ by `10%`, and lowering $\beta$ from
    `0.00888` to `0.00800` at $n = 953$): rejected (`margin = -0.00276` and guard (1)
    assertion failure).
  - `1352-M6` (UBSan `reference/positive.cpp` with `wide_high.board` rail weights
    attenuated by `5%` on chart 0): rejected with `9,295` `OPEN` holes vs.
    `0` holes on the unmutated control (`11,881` origins).

## Custody Digests

Commit `f3e1105391d6889626bdf975f6d111bbdcd1a269`, subtree `eight_deletions_dec20/` Git
tree `498d1d1dcac6bb8ab25b738f248a2d81a6c823b4` (`91` subtree files plus root MIT
`LICENSE`, `89/89` `SHA256SUMS` verified; full digests in staged `custody.json` outside
Git under OR-18):

- `LICENSE`: `324f918c18cdddf7` · `SHA256SUMS`: `b655c70694865def` · `eight.csv`:
  `72c526d67b285cfc` · `bounds.csv`: `377319dc4ac692aa`
- `SquareMath-Eight-Deletions.pdf`: `55209d5c8a6d8c34` ·
  `SquareMath-Eight-Deletions.tex`: `ee5673298a370d37`
- `contraction.py`: `25480281a8a4f58c` · `from_literal.py`: `8c2f48d10d2d9315` ·
  `verify.py`: `98fc7fa24c0a5e48` · `get_base.py`: `9284f36b1c40ed2d`
- `reference/run.py`: `c86957a9a3d8ce17` · `reference/filter.cpp`: `bcb4c7551b215308` ·
  `reference/positive.cpp`: `3cb943ca13cae7fc` · `reference/geometry.py`:
  `6a51350816f599d2` · `reference/sweep.py`: `d07db1cf843f9f3e`
- Pinned `#1331` base files (`4/4` byte-identical to `T-443` custody):
  `FAMILY66P_c22518d8f2f4b052.tar.gz` (`c22518d8f2f4b052`), `incumbent.board.json`
  (`923dac7316257cad`), `PROOF.md` (`f90994a1c6687d81`), `REPLAY.md`
  (`6b02efeef3326d5f`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
