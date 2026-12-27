# Global Uniqueness of the Five-Square Packing at $s(5) = 2 + 1/\sqrt{2}$ (Issue #1440): Stage 4 Proof Audit

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1440](https://github.com/jlevy/squares/issues/1440) (Mohsen Karimi, Independent Researcher, Zanjan, Iran, ORCID `0009-0004-1055-8267`, preprint *"Optimality and Uniqueness of the Five-Square Packing via a Central Disk and a Quadrant Pigeonhole"*, 12 pp., SHA-256 `d3a705531f4bbd676697ecdfc7c72fec49cb93b7040d3c9d979101c11868527c`, plus the attached 1-page companion note `Squares-1440.2.pdf`, SHA-256 `6a199d29b4db73dd454262e8b778f53b2ac19d92af0e425c9fcd6668faf64272`, prepared with OpenAI ChatGPT). **Beads:** `think-52j2`, `think-dx1y`, `think-752p`.

**Verdict: accepted (`V3/C2`, `S3`).** Both PDFs were fetched locally and audited line by line. Both proofs are complete, self-contained, and mathematically rigorous, establishing that Göbel's packing of four axis-parallel corner squares and a central $45^\circ$ diamond is the **unique** optimal packing of five unit squares in a square of side $2 + 1/\sqrt{2}$ (extending `n-005.md`'s existing verified local rigidity to global uniqueness).

## Line-by-Line Audit of Both Proofs

### 1. Mohsen Karimi's 12-Page Preprint (`preprints-249708-presentation.pdf`)

- **Lemma 1 & Section 2:** Width $w(n; M) = W(\varphi - \theta) = \Omega(\|\varphi - \theta\|)$, containment $|c_x|, |c_y| \le (L - u)/2$, and triangle inequality on $\|\cdot\|$ verified.
- **Theorem 2 & Proposition 4 (central disk of radius $r \in (0, 4 - 2\sqrt{2})$):** Separating line gives $L \ge G_r(\theta, \omega) = \Omega(\theta) + (2r + W(\omega - \theta))/(\cos\omega + \sin\omega)$.
  - Case I ($\omega \le \theta$): AM–GM yields $G_r \ge 2\sqrt{2r+1} > K_r = 2 + \sqrt{2}r$ since $4(2r+1) - K_r^2 = 2r(r_0 - r) > 0$. Exact.
  - Case II ($\omega \ge \theta$): Substituting $\alpha = \pi/4 - \theta, \beta = \omega - \pi/4$ gives $f(\alpha, \beta) = c_0(\beta) + a(\beta)\cos\alpha + e(\beta)\sin\alpha$ with $a \ge \sqrt{2}, e > 0$, hence $\partial_{\alpha\alpha} f \le -1 < 0$ (strictly concave in $\alpha$). All three endpoints of $J_\beta = [\max(0, -\beta), \pi/4]$ verified: (i) $\alpha = \pi/4$ gives $2r(1 - \cos\beta) \ge 0$ with equality iff $\beta = 0$; (ii) $\alpha = 0$ ($\beta \ge 0$) is strictly positive since $3 > 2\sqrt{2}$; (iii) $\alpha = -\beta$ ($\beta < 0$) reduces to quadratic $2c^2 - (2\sqrt{2} + 2r)c + 2r + 1$ with discriminant $4r(r - r_0) < 0$, strictly positive on $\mathbb{R}$.
  - Equality forces $\theta = 0, \omega = \pi/4$ and corner centers $C = \frac{K_r - 1}{2}(\varepsilon_1, \varepsilon_2)$. Complete and sound.
- **Lemma 5, Lemma 6 & Theorem 7:** Separating-axis theorem on two squares in a common closed quadrant gives $L \ge G_{1/2}(\tau, \tau') \ge 2 + 1/\sqrt{2}$, with equality forcing one square to be the central diamond $\Delta$ and the other its quadrant's corner square $M_\sigma$. By pigeonhole on 5 centers in 4 closed quadrants, one pair forces $L \ge K$ and at equality forces $\Delta$ into the center; the remaining 4 squares avoid the inscribed disk $D_{1/2} \subset \Delta$, so Theorem 2 forces them into the four distinct corners. Complete and sound.

### 2. One-Page Elementary Companion Note (`Squares-1440.2.pdf`)

Eliminates the $r < 4 - 2\sqrt{2}$ restriction entirely with an elementary inscribed-square distance bound:

- **Step 01 (Distance bound):** For a unit square $S$ of center $C$ and span $u = |\cos t| + |\sin t|$, the axis-parallel square $Q$ of side $1/u$ centered at $C$ lies inside $S$: for any $(dx, dy) \in [-1/(2u), 1/(2u)]^2$, $|dx\cos t + dy\sin t| \le u/(2u) = 1/2$ and $|-dx\sin t + dy\cos t| \le 1/2$. If $|P_x - C_x|, |P_y - C_y| \le (L - u)/2$, shifting at most $\frac{1}{2}\max(0, L - u - 1/u)$ per coordinate reaches $Q \subset S$, yielding $\sqrt{2}\,\operatorname{dist}(P, S) \le \max(0, L - u - 1/u) \le \max(0, L - 2)$ via $u + 1/u \ge 2$, with equality at positive distance iff $u = 1$ (axis-parallel) and $|P_x - C_x| = |P_y - C_y| = (L - 1)/2$. Completely airtight.
- **Step 02 (Central disk for all $r > 0$):** Setting $P = (0, 0)$ immediately gives $L \ge 2 + \sqrt{2}r$ for every $r > 0$, with equality iff $S$ is a corner square.
- **Step 03 (Quadrant pigeonhole & uniqueness):** Among 5 centers, two share a closed quadrant; let $S$ have span $u \le v$ of $T$ (center $P$). Both centers lie within $(L - u)/2$ of each axis and share a quadrant, so Step 01 applies with $r = 1/2$ ($D_{1/2}(P) \subset T$), giving $L \ge 2 + 1/\sqrt{2}$. At equality $S$ is axis-parallel, its nearest point to $P$ is a vertex touching $\partial D_{1/2}(P)$ along a diagonal radius (forcing $T$ to be a $45^\circ$ diamond, $v = \sqrt{2}$), coordinate bounds force $C = (a, a)$ and $P = (0, 0)$ after quadrant reflection, and Step 02 forces the remaining four squares into the four distinct corners. Completely airtight.

## Epistemic Rung

`V3/C2`, `S3` (pure analytic hand-audited uniqueness proof, with no proof-assistant formalization yet).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
