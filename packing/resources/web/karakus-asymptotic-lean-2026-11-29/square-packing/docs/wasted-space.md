# Why half-integer squares waste area

How much space can you save by tilting unit squares? In a square of side $s=k+\tfrac12$, the ordinary $k$-by-$k$ grid leaves $s^2-k^2=k+\tfrac14$ units of area uncovered. If $N(x)$ is the largest number of tiles that fit in a square of side $x$, allowing each tile its own position and angle, then the least uncovered area is $W(x)=x^2-N(x)$. The half-integer theorem gives $W(k+\tfrac12)\ge c\,k^{3/5}$ for one absolute $c>0$ and every integer $k\ge 1$. [Packing and minimum waste in Lean](../SquarePacking/Geometry/Basic.lean#L241) · [Half-integer theorem](../SquarePacking/WastedSpace.lean#L18)

Roth and Vaughan proved a square-root lower bound on this sequence. Chung and Graham’s Challenge 3 asked whether the exponent could exceed $1/2$ by a fixed amount. The theorem gives an improvement of $1/10$. [Roth and Vaughan](https://doi.org/10.1016/0097-3165(78)90005-5) · [Chung and Graham, §5](https://fanchung.ucsd.edu/wp/spacking.pdf#page=12)

## Four copies create a seam

Start with any packing of $n$ unit squares in a square of side $s$. Translate it into each of the four quadrants of a square of side $2s=2k+1$. The horizontal line halfway up the larger square is now a seam. Tile edges can lie on it. Every tile interior lies entirely above or below it.

<img src="assets/four-copy-seam.png" width="480" alt="Four copies of a packing of side 4½ in a square of side 9. The blue line at height 4½ touches tile edges across the full width.">

In the picture $k=4$, so the seam is at height $4+\tfrac12$ in a square of side $9$. For any $k$, the doubled packing has waste

$$
E=(2k+1)^2-4n=4(s^2-n).
$$

This is a nonnegative integer congruent to $1$ modulo $4$, so $E\ge 1$. We will bound the length of the seam in terms of $E$. [Four-copy construction](../SquarePacking/WastedSpace/Seam.lean#L87) · [Seam and waste identities](../SquarePacking/WastedSpace/Seam.lean#L132)

## From the seam to the exponent

Give an aligned grid with vertical offset $t$ the phase $e^{2\pi i t}$. Shifting it up by a whole unit leaves the phase unchanged. Shifting it by half a unit reverses its sign. The proof defines a phase for tilted tiles as well. Outside tile interiors its value at height $y$ is $e^{2\pi i y}$. An integer grid below the packing supplies incoming phase $1$, and the entire seam has phase $e^{2\pi i s}=-1$. The change has magnitude $2$ across a width of $2k+1$. [Phase on a seam](../SquarePacking/WastedSpace/Seam.lean#L59)

For each tile $Q$ in the doubled packing, let $\iota_Q$ be the angle between one of its sides and the nearest coordinate axis. Write $A(u)$ for the sum of $\iota_Q^2$ over tiles with $\iota_Q\le u$. Below, $X\lesssim Y$ means $X\le C Y$ for an absolute constant $C$.

**Transport controls the width.** Follow the vertical phase along paths from the grid below to the seam. The endpoints of paths that encounter too much local waste or too steep a tilt occupy a total length of at most $CE/\tau$ on the seam. On the remaining paths the gaps and the squared tilts control the change in phase. Summing across the seam gives

$$
2k+1\lesssim \frac{E}{\tau}+A(K\tau)
\qquad (0<\tau\le\tau_0),
$$

where $K,\tau_0>0$ are absolute constants. With a fixed cutoff, the coarse bound $\sum_Q\iota_Q^2\lesssim E^2$ gives $2k+1\lesssim E^2$ and recovers the square-root exponent. [Transport at a prescribed height](../SquarePacking/Transport/SectionDefect.lean#L29) · [Estimate for this seam](../SquarePacking/WastedSpace/HalfInteger.lean#L103)

**A Fourier estimate controls the small tilts.** On a slightly tilted tile, the proof predicts both the horizontal and the vertical phase. A product of Fejér kernels detects where the two predictions hold together. Estimating its integral from the geometry and from its Fourier coefficients gives, for every packing in an integer-sided rectangle with waste $E\ge 1$,

$$
A(E^{-2/3})\lesssim E^{5/3}.
$$

For large $E$, the Fourier estimate for $A(T/E)/E^2$ has three competing error terms of orders $1/T$, $T^2/E$, and $T^5/E^2$. Choosing $T=E^{1/3}$ makes all three of order $1/T$. The angle cutoff is then $T/E=E^{-2/3}$, and multiplying the estimate by $E^2$ gives $E^2/T=E^{5/3}$. [Parameter choices and explicit error bounds](../SquarePacking/Fourier/RigidityParameters.lean#L25) · [Small-angle rigidity](../SquarePacking/Fourier/IntegerRigidity.lean#L13)

Choose $\tau=c_0 E^{-2/3}$ with $0<c_0\le\min\{\tau_0,1/K\}$. Then $E/\tau=c_0^{-1}E^{5/3}$ and $K\tau\le E^{-2/3}$, so the Fourier estimate bounds the second term by the same order. We obtain

$$
2k+1\lesssim E^{5/3}
\quad\Longrightarrow\quad
s^2-n=\frac{E}{4}\gtrsim (2k+1)^{3/5}.
$$

This holds for every original packing, including one with the largest possible $n$. Its waste is $W(s)$. Bui and McClenagan give constructions with $W(x)=O(x^{3/5})$ for all sufficiently large $x$. Combining their upper bound with the formalized lower bound gives the sharp order $W(k+\tfrac12)=\Theta(k^{3/5})$. [Half-integer deduction in Lean](../SquarePacking/WastedSpace/HalfInteger.lean#L83) · [Bui](https://arxiv.org/abs/2508.04603v2) · [McClenagan](https://arxiv.org/abs/2602.01484)

## Between integers

In a rectangle of width $a$ and height $b$, extend the packing with aligned grids anchored at its four corners. The phase difference from bottom to top has magnitude $2\sin(\pi\lVert b\rVert)$, where $\lVert b\rVert$ is the distance to the nearest integer. This mismatch acts across width $a$. The left and right edges give the same estimate with $a$ and $b$ exchanged. For a rectangular packing of waste $E$, the two estimates give

$$
P=\max\{a\lVert b\rVert,b\lVert a\rVert\}\lesssim E+E^{5/3}.
$$

When $E\le1$ this gives $E\gtrsim P$, and when $E\ge1$ it gives $E\gtrsim P^{3/5}$. [Exterior grids](../SquarePacking/Geometry/RealExteriorGrid.lean#L164) · [Boundary estimate](../SquarePacking/WastedSpace/BoundaryCost.lean#L23)

For a square, $a=b=x$, so $P=p=x\lVert x\rVert$. Taking an optimal packing gives one absolute $c>0$ such that for every real $x>0$,

$$
W(x)\ge c\min\{p,p^{3/5}\}.
$$

For $x=k+r$ with fixed $0<r<1$, the distance to the nearest integer stays equal to $\min(r,1-r)$, giving $W(k+r)\ge c_r k^{3/5}$ for all sufficiently large $k$. [Uniform theorem](../SquarePacking/WastedSpace.lean#L29) · [Fixed fractional part](../SquarePacking/WastedSpace.lean#L41)

The linear branch is visible just above an integer. Take $x=k+1/k^2$ with $k\ge 3$. A grid of $k^2$ tiles fits, and $x^2<k^2+1$ rules out one more tile by area alone. Thus $W(x)=2/k+1/k^4$, while $p=1/k+1/k^4$. Here the waste is of order $p$.

[Full paper](../papers/the-cost-of-half-a-unit-in-square-packing.pdf) · [Repository and verification commands](../README.md#verify-the-proofs)
