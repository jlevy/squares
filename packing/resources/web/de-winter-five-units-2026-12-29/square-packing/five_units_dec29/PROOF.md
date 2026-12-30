# Five units of unused area through side 32

29 December 2026 · Joost de Winter · Computer-assisted proof for review

## Statement

Let $s(n)$ be the minimum side of a square holding $n$ unit squares with disjoint interiors. Rotations are unrestricted and touching is allowed. Set $k=\lfloor\sqrt n\rfloor$ and $K=k+1$. For every integer $6\le k\le31$ and $k^2<n<K^2$,

$$s(n)^2\ \ge\ \min\{K^2,n+5\}.$$

More precisely, if $s(n)<K$, then $s(n)^2>n+5$. The grid gives $s(n)\le K$. There are 939 nonsquares from 36 to 1,000 and a further 23 up to 1,023. Perfect squares are excluded because they fill the board.

**Capacity.** Write $P(L)$ for the maximum number of tiles at side $L$. For $6\le k\le31$,

$$P\left(\sqrt{k^2+6}\right)=k^2.$$

Indeed $\sqrt{k^2+6}<K$. The grid fits. One additional tile would leave exactly five units empty, contradicting the strict conclusion. The same capacity holds throughout $[k,\sqrt{k^2+6}]$. For $k\le L<K$ the minimum unused area $L^2-P(L)$ is at most five exactly when $L\le\sqrt{k^2+5}$. If there are no extra tiles this is immediate. If there are extra tiles their number is below $K^2$ by area and the strict conclusion applies.

These are finite-range assertions. The endpoint in the capacity statement need not be the last side at which the grid is optimal. A lower endpoint by itself does not determine $s(n)$.

## What changes

Hakan Karakuş's [Five units above the area bound](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/papers/five-units-above-the-area-bound.pdf), Corollary 2, already gives the capacity statement for $6\le k\le20$ and $k\ge610$. His [finite tests](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation/five.py) leave 24 cases in rows 21 through 31. Five already clear the threshold with earlier reported results. They are 578 and 843 from [#1290](https://github.com/jlevy/squares/issues/1290), and 731 from [#1344](https://github.com/jlevy/squares/issues/1344) with transfers to 678 and 627. The 19 remaining cases are below. The proof here provides its own finite accounting and does not rely on an unsuccessful test as mathematical evidence.

The comparison includes pending submissions. Each new table uses the earlier area-covering method, with newly optimized weights. The improvement is the completed range and its certificates.

## Why a table proves a bound

Put a nonnegative integrable density on a board of side $L$. Suppose every contained unit square has integral at least one, in every position and orientation, and the total integral is strictly less than $n$. An $n$-packing on that board would have integral at least $n$, since common boundaries have zero area. This is impossible. A smaller board embeds in this board. Compactness of the centers and angles, with non-overlap and containment closed under limits, gives attainment of the infimum. Hence **$s(n)>L$**.

A border step transfers a bound down one row. If $k^2+m$ tiles fit at side $\ell$ with $k\le\ell<k+1$, add $k$ tiles in $[\ell,\ell+1]\times[0,k]$ and $k+1$ tiles in $[0,k+1]\times[\ell,\ell+1]$. This gives $(k+1)^2+m$ tiles at side $\ell+1$. Taking the contrapositive transfers a strict lower endpoint $k+1+r$ to $k+r$. It also transfers a weak endpoint with the corresponding weak inequality. More tiles at the same side cannot be easier.

For a measure with line weights the same counting argument gives $s(n)\ge L$. If the original side were strictly smaller, dilate center coordinates by the ratio of the sides while preserving each tile's size and orientation. Distances from all walls grow. For any pair the projected distance of the centers on a separating axis strictly exceeds the sum of the half-widths after dilation. This makes the closed squares disjoint, so line mass is counted at most once.

## New checks

Each entry below is a strict lower bound. The last column is calculated exactly from the decimal in the second column. All values in that column are positive.

| $n$ | $L$ | Source count | $L^2-n-5$ |
|---:|---:|---:|---:|
| 442 | 21.149 | 442 | 0.280201 |
| 485 | 22.1474 | 485 | 0.50732676 |
| 530 | 23.141 | 530 | 0.505881 |
| 577 | 24.1352 | 577 | 0.50787904 |
| 626 | 25.1298 | 626 | 0.50684804 |
| 677 | 26.1202 | 730 | 0.26484804 |
| 730 | 27.1202 | 730 | 0.50524804 |
| 785 | 28.116 | 785 | 0.509456 |
| 786 | 28.1337 | 786 | 0.50507569 |
| 787 | 28.1473 | 787 | 0.27049729 |
| 842 | 29.112 | 842 | 0.508544 |
| 844 | 29.1424 | 844 | 0.27947776 |
| 901 | 30.1083 | 901 | 0.50972889 |
| 902 | 30.117 | 963 | 0.033689 |
| 903 | 30.1375 | 903 | 0.26890625 |
| 962 | 31.1 | 962 | 0.21 |
| 963 | 31.117 | 963 | 0.267689 |
| 964 | 31.13 | 964 | 0.0769 |
| 965 | 31.145 | 965 | 0.011025 |

The transfer $730\to677$ uses one border, as does $963\to902$. The other 17 rows use their own boards. Two additional boards at 578 and 843 complete the comparison with #1434. The table for 962 alone also proves that $P(k+0.10)=k^2$ for all integers $1\le k\le31$ by 31 minus $k$ border steps and the grid lower bound.

### Exact mass and continuum coverage

Each file in `area` has three lines. The header gives $n,V,N,S,D$, with $S=10^9$ and $D=10^{10}$. The board side is $V/S$. The next line gives increasing integer knots $z_0=0,\ldots,z_N=V$, reflected about the midpoint. The last line represents nonnegative densities in units of $1/D$. Fold interval $i$ to $f(i)=\min(i,N-1-i)$. For interval pair $i,j$ set $a=\min(f(i),f(j))$ and $b=\max(f(i),f(j))$. Its integer entry $d_{ij}$ is at zero-based index $b(b+1)/2+a$. The checker sums

$$M=\frac{\sum_{i,j}d_{ij}(z_{i+1}-z_i)(z_{j+1}-z_j)}{DS^2}<n$$

twice, using the full board and folded multiplicities. The exact fractions are in `prices.csv`.

The remaining computer step is the universal lower integral. The code uses the geometric engine of #1290. Reflections put the center in the lower-left half of each coordinate. A swap of coordinates, if needed, brings the angle modulo a quarter turn into $[0,\pi/4]$. The 84 roots use intervals $[(2j-1)/400,(2j+1)/400]$ for $\tan(\theta/2)$, from $j=0$ to 83. They cover $[0,\sqrt2-1]$. Each refinement divides the parameter interval into thirds and retains every child meeting the target. For a lower endpoint $p/q$ clipped to zero the half-span is $(q^2+2pq-p^2)/(2(q^2+p^2))$. This increases over the angle range. The lower center constraint rounds down and the upper one rounds up.

The half-span is at most $\sqrt2/2<3/4$. For $L<22$ it is enough to keep cells beginning at most $L/2+3/4$ from the wall. Otherwise, in each coordinate split center space at 8. Centers up to 8 see only the window $[0,9]$. Larger centers see only $[7,17]$, since $L/2<16$. The high window is translated back by 7. Both mixed windows are checked. Cropping nonnegative integrals is conservative.

For every root the checker subdivides the continuous placement domain. It bounds cell intersections by inward polygons and credits whole cells only on certified enclosure. Shared geometry across translates retains distinct densities and separate pass tests. See [arithmetic](engine/ref/ARITHMETIC.md), [implementation](engine/accelerated/NOTES.md) and [translated boxes](engine/accelerated/TRANSLATIONS.md). All roots must return an affirmative bound at least $2^{48}$ in the checker units. An unresolved box never certifies anything. The wrapper retries an entire root with a finer angular subdivision if necessary.

### Earlier periodic covers

For each historical table the checker reconstructs normalized total $C$, mass $S_1$ of one central strip of width one and mass $P_1$ of a central unit cell. It verifies translation identities on both coordinates including line segments. Inserting $j$ unit periods along both axes yields side $L+j$ and mass $C+2jS_1+j^2P_1$. The original central length is at least $1+\sqrt2$, so every tile projection can be translated by a whole number of periods back into one copy or into the unchanged wall region. [The earlier proof](engine/periodic/PROOF.md) gives the full argument and numerical assumptions, including its floating-point curvature allowance. The new 19 area tables have no line weights and do not require periodicity of the density.

## Exhaustion of the rows

`family.csv` records one justification per nonsquare. `ledger.py` rebuilds it with fractions. Each entry is either an earlier equality at $K$ or an endpoint whose square is strictly larger than $n+5$. This strict test suffices even for an endpoint given with a weak inequality. A reported theorem is used as a premise, independently of its review status.

* At $k=6,7,8$ use [#1325](https://github.com/jlevy/squares/issues/1325) and the earlier exact values for [44](https://squaremath.org/cases/44.html), [59](https://squaremath.org/cases/59.html) and [75](https://squaremath.org/cases/75.html), followed by monotonicity. The five-unit proof does not need the reported equality at 43.
* At $9\le k\le20$ use the strict $49/8$ bound from #1325 and #1344 through $K^2-7$. From $K^2-6$ use the six-deletion result in #1290 and the earlier $s(190)=14$.
* At $21\le k\le31$ the last eight entries per row follow from [#1416](https://github.com/jlevy/squares/issues/1416), [#1405](https://github.com/jlevy/squares/issues/1405) and [#1399](https://github.com/jlevy/squares/issues/1399). Of the remaining 484 entries, 453 use [#1461](https://github.com/jlevy/squares/issues/1461) with whole periods and the border rule. Twelve use the cited individual results below. The new 19 checks finish the proof.

| Source | Counts |
|---|---|
| #1290 | 578, 843 |
| #1344 | 627, 678, 731 |
| [#1494](https://github.com/jlevy/squares/issues/1494) | 531, 679, 680, 845, 846, 908, 971 |

This is a computer-assisted derivation from the listed results. It has not been independently accepted by the project or formalized in Lean. The check of these earlier numerical premises is distinct from a replay of their original proofs.

## Construction and credit

GPT-6.3 Astra (OpenAI) carried out the search, the checks and the draft under Joost de Winter's direction. The initial weights and geometric engines come from de Winter's earlier packages. The search moved cell masses between grids, interpolating by position within each unit period and distance from a wall. It then searched for underweight placements, adjusted densities subject to a total-cost constraint and rounded them to integers. Interpolation and sampling are search heuristics. The proof starts again from the released integer tables. Credit for the earlier theorems remains with their authors.

