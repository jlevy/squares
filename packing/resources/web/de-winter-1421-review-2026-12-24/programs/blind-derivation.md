# Blind Derivation for Issue 1421 (Frozen Before the Source Was Cloned)

Lane `lane-r1421`, 2026-12-24 UTC. Written from the issue's text and the reviews on
`main`. The question: from the covering inequality of issue 1399 alone, what can the
reviewer prove at the seven counts by a stretch of his own, so that the review can say how
much of each stated bound is the new step at the walls.

Numbers are in `out/blind.json`, from `r1421_blind.py`.

## 1. What Is Used

Write $\mu$ for the 1399 measure on $B = [0, k]^2$, $k \ge 26$, and $n = k^2 - d$.

- **(i)** $\mu(Q) \ge 1$ for every closed unit square $Q$ inside the open board.
- **(ii)** $\mu(B) = k^2 - \sigma_8$ with $\sigma_8 = 4950281786640/618475290624 = 8.004008\ldots$
- **(iii)** On the centre $C = [12, k - 12]^2$ the measure is plain area: density 1 and no
  line mass. The 1399 review says "a square in the centre sees density 1"; this is to be
  confirmed from the table (K4).
- Near a wall $\mu$ has area densities on cells of side $1/12$ and line densities on the
  integer lines, and the 1399 review found upright squares along the walls with measure
  exactly 1. Nothing is assumed about how the mass of a wall row divides between cells and
  lines.

With (i) and (ii) alone nothing below $k$ follows for $d \ge 9$: a packing of $n$ squares
at side $L < k$, enlarged by $k/L$, gives $n$ disjoint closed unit squares in the open
board, so $n \le k^2 - \sigma_8$, which holds for every $d \ge 9$. Any bound below $k$ at
$k^2 - 9$ needs to know where the measure exceeds what the unit squares use.

## 2. A Uniform Stretch

Enlarge by $\lambda = k/L$. Each enlarged tile $T_i$ has side $\lambda$ and contains the
concentric closed unit square $Q_i$ in its interior; the $Q_i$ are pairwise disjoint.
By (iii), as measures, $\mu \ge \sum_i \mu|_{Q_i} + \mathrm{Leb}|_{C \setminus \bigcup Q_i}$,
so

$$k^2 - \sigma_8 \;\ge\; n + \mathrm{Leb}\Bigl(C \cap \bigcup_i (T_i \setminus Q_i)\Bigr).$$

The second term is at most $(1 - \lambda^{-2})$ times the area of the tiles that meet $C$,
about $(2x/k)(k - 24)^2$ with $x = k - L$. So this argument cannot give more than
$x \approx k(d - \sigma_8)/(2(k - 24)^2)$: $0.25$ at $k = 32$, $d = 9$, against $0.093$
from `T-180` and $0.054$ from `T-462`. **It proves nothing new at any of the seven
counts.** The reason is plain: at $k \le 32$ the centre is at most 8 wide, and a uniform
stretch spends $x$ on the 24 units of wall zone where this argument collects nothing.

## 3. A Stretch of the Middle Only, With No Gain at the Walls

Take de Winter's contraction $\Phi = (F, F)$, $F' = 1 - b - e\,h$, $b = \beta e$, $h$ the
unit trapezoid on $[a_0, k - a_0]$ with ramps of width $w$, as the 1352 review states it,
and move the inset from $10.72$ to $a_0 = 12.72$, so that a tile whose preimage centre is
active in a coordinate has its preimage inside $(12, k - 12)$ in that coordinate.

- **Imported, not re-derived:** Section 3 of the note behind `T-458` (audited once,
  `V3/C2`): for $0 < e \le 0.015$, $0 < \beta \le 0.014$ and
  $\beta > 0.0325/w + e(0.13 + 0.208\beta)$, the preimage $P$ of every unit tile $U$
  contains a closed unit square $Q$ in its interior. That section uses of $h$ only that
  it lies in $[0, 1]$ and is $1/w$-Lipschitz, so it does not depend on the inset.
- **Gain.** A tile whose preimage centre is active in both coordinates has
  $P \subset (12, k - 12)^2$, so $\mu(P) = \mathrm{area}(P) = \int_U (1 + \rho)$ with
  $1 + \rho = 1/(F'F')$ at the preimage. Every other tile is given $\mu(Q) \ge 1$ and no
  more. Summing, with the $P$ of the first kind disjoint in interior and free of line
  mass, and the $Q$ of the second kind closed and disjoint from everything else:
  $k^2 - \sigma_8 \ge n + \sum_{\text{centre tiles}} \int_U \rho$.
- **Count.** A tile that meets $\Phi(\text{core})$, core
  $= [a_0 + 0.72,\, k - a_0 - 0.72]^2$, is a centre tile. So the sum is at least
  $\int_{\Phi(\text{core})} \rho$ less $\rho_{\max}$ times the uncovered area $L^2 - n$:
  $$k^2 - \sigma_8 - n \;\ge\; c^2 - F_c^2 - (L^2 - n)\bigl((1 - b - e)^{-2} - 1\bigr),$$
  with $c = k - 2a_0 - 1.44$, $F_c = (1 - b)c - e(W - 0.5184/w)$, $W = k - 2a_0 - w$,
  $L = k - e(W + \beta k)$.

**Result (floats, a grid over $w$ and $e$ along the guard):** for $k = 28, 29, 30$ no $w$
with $2a_0 + 2w \le k$ meets the guard at all ($w \le 2.28$ forces $\beta > 0.01425$).
For $k = 31, 32$ parameters exist and none gives a contradiction at $d = 9$ or $10$.
The core is $4.12$ and $5.12$ wide there; roughly $x \approx (d - \sigma_8)/(2c)$, which
is $0.10$ at $k = 32$, $d = 9$, again below `T-180`.

**So the whole of each stated bound, measured from what `main` holds, has to come from
tiles near a wall.** A stretch that credits only the area in the centre does not reach
`main`'s standing value at any of the seven counts.

## 4. Why the Walls Are Hard, and What the Note Must Therefore Establish

For a tile near the bottom wall and away from the corners the stretch acts along the
wall. Two obstacles, both visible without the source:

- **A stretched tilted tile is a parallelogram, and it does not contain the unit square
  with the tile's own direction.** For $D = \mathrm{diag}(\lambda, 1)$ and a square $Q$
  turned by $\theta \in (0, \pi/4)$, the corner of $Q$ at polar angle $\theta - 45°$
  leaves $D\,Q$ when moved back; a unit square inside $D\,Q$ has to be turned, by an
  angle of order $(\lambda - 1)\sin\theta\cos\theta$. The issue says so ("turned
  slightly").
- **Line mass across the wall direction gives a single tile nothing.** If the mass of a
  wall row sat on the integer lines perpendicular to the wall, an upright tile stretched
  to width $1 + \varepsilon$ would still meet one such line for most positions and weigh
  exactly 1. The gain exists only on average along the wall. So a per-tile credit for
  "the rest of the tile" can count only what is certainly in the rest: area density, or
  line mass parallel to the wall. For an upright tile the rest is, modulo the period 1,
  the same strip of width $\varepsilon$ whichever unit square is taken out, so the shift
  along the wall cannot move it.

The points the reading must settle, each with a verdict and a line:

1. **The map.** Its definition on the small board; that it is a bijection onto
   $[0, k]^2$; that stretched tiles have disjoint interiors and lie in the board; which
   zones are stretched in which direction, and what happens at the ramps and corners.
2. **The inscribed unit square.** That each stretched tile near a wall contains a
   genuine closed unit square inside the open board, for every direction of the tile
   (after the symmetry reduction, and the reduction itself), for every position along the
   wall, at the ends of the stretched zone where the stretch varies across the tile, and
   near a corner where both coordinates are near a wall. Which angle and which shift, and
   the constants.
3. **Weight at least 1.** That (i) is applied to that square and to nothing else, and
   that the squares of different tiles are disjoint as closed sets, or that the sum is
   arranged so that no line mass is counted twice.
4. **The credit for the rest.** Exactly which part of $\mu$ on $P \setminus Q$ is
   counted. Line mass on a boundary shared by two stretched tiles must not be counted
   for both. If line mass perpendicular to the wall is counted for a single tile, the
   example above is a counterexample to look for.
5. **The cost of the turn.** What is compared with what (the weight of the turned
   square against that of an unturned one, or the area lost), the bound at each height
   above the wall, and the interval proof of the table: which function is bounded, over
   which box of variables, with outward rounding.
6. **The summation.** From per-tile inequalities to a bound on $n$: the uncovered part
   of the small board, the tiles that straddle zones, the corners.
7. **Strictness.** The claims are strict. Either the final inequality has room and the
   bound is its supremum rounded down, or the standard device (lower the parameter and
   enlarge) is spelled out. A packing at side exactly equal to a stated bound must be
   excluded.
8. **The general bounds.** Their derivation from the final inequality for every $k$ in
   the range, the role of $6j \le k - 20$ and $5j \le k - 19$, and why $j$ stands where
   $d - \sigma_8 = j - 0.004\ldots$ would.
9. **The range of $k$.** The covering inequality is for $k \ge 26$ and the pattern needs
   a centre; the smallest side used is 28, whose centre is 4 wide.

## 5. Blind Predictions

| $n$ | $k$ | $d$ | `main` states | `main`'s inequality reaches (B1) | Centre only, 1399 measure (B2) | Claimed | Ceiling (B3) |
| ---: | ---: | ---: | --- | ---: | --- | ---: | ---: |
| 775 | 28 | 9 | 27.892290 (`T-180`) | not stated for $k < 29$ | no admissible parameter | 27.936310 | 27.982025 |
| 832 | 29 | 9 | 28.9340142 (`T-462`) | 28.934014 | no admissible parameter | 28.948510 | 28.982657 |
| 891 | 30 | 9 | 29.9385699 (`T-462`) | 29.938570 | no admissible parameter | 29.954990 | 29.983246 |
| 951 | 31 | 10 | 30.886166 (`T-180`) | 30.913002 | nothing | 30.918410 | 30.967519 |
| 952 | 31 | 9 | 30.9424512 (`T-462`) | 30.942451 | nothing | 30.959440 | 30.983796 |
| 1014 | 32 | 10 | 31.918016 (`T-462`, general statement) | 31.918123 | nothing | 31.925360 | 31.968551 |
| 1015 | 32 | 9 | 31.945689 (`T-462`, general statement) | 31.945818 | nothing | 31.962850 | 31.984311 |

- **B3, the ceiling,** is $k\sqrt{n/(k^2 - \sigma_8)}$: what a uniform stretch would give
  if every stretched tile of side $\lambda$ weighed $\lambda^2$. It is a heuristic limit
  of the method with this measure, not a theorem. A claim above it would be a finding.
  Each claim sits between 15% and 49% of the way from `main`'s value to the ceiling.
- **The effective inset.** Written as $x = (d - \sigma_8)/(2(k - a))$, the seven claims
  have $a = 20.18,\ 19.33,\ 18.94,\ 18.77,\ 18.72,\ 18.63,\ 18.60$. With gain in the
  centre only, $a$ would be near 27. With `T-443`'s measure and de Winter's inequality
  $a$ is near $13.9$, on a deficit $d - \sigma_7$ that is larger by $0.97$.
- **A by-product of B1:** `main`'s inequality gives $s(951) > 30.913002$ at
  $(w, \beta) = (3.679,\ 0.0106858)$, with an exact positive margin, and provably nothing
  above $30.913004$. `main` states only `T-180` there.
- **The issue's comparison column** is `main`'s value at 832, 891 and 952. At 775 and 951
  it is a row of issue 1290 that `main` does not hold, and at 1014 and 1015 it is the
  unchecked claim of issue 1402.
- **The general bounds** (K2): the first applies at 891, 952, 1014 and 1015 and the
  second at 1014 and 1015; each is below the claim at its count, by $4 \times 10^{-4}$ to
  $2.9 \times 10^{-3}$. Neither applies at 775, 832 or 951.
