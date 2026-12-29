# Fixed-point arithmetic for the new estimates

Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter. These estimates are inherited from the earlier side-30 and side-41 verifier, based on asa.jp’s method.

Use [AllTilts.md](AllTilts.md) for the geometric quantities and [CHECK24.md](CHECK24.md) for the original quadrature and line bounds. Here $Q_b$ means an integer representing a real multiple of $2^{-b}$. Lengths use $Q_{48}$, edge times $Q_{58}$, angle radii $Q_{52}$, area densities $Q_{32}$, and final mass ticks $Q_{44}$ in cell units. Write $\epsilon=2^{-48}$ and $\tau=2^{-58}$. The C code requires 8-bit bytes, 32-bit unsigned integers, signed arithmetic right shifts, signed 128-bit integers and the indicated overflow traps.

## Reference traversal and smooth terms

The cell record stores $g$ and $(P_c-ig)2^{12}$, where $P_c$ is the row primitive in $Q_{32}$ at the left of column $i$. Using the absolute midpoint coordinate in the primitive product adds the integer $ig2^{12}$ before the floor. Subtracting it in the stored record gives exactly the original result. Both $|P_c|$ and $|ig|$ are at most $984\cdot 2^{36}$, so the record fits in 64 bits. The primitive table is freed only after every record is built.

With unsigned edge slope $d$, the ordinary path uses `step` $=\lfloor2^{58}/d\rfloor$. A first crossing at distance at most one cell costs at most $2\tau$ of timing error from the reciprocal and product floors. There are at most 25 crossings of a coordinate and error below $26\tau$ in the reference traversal. `sharp` retains the first-time division and its original guards. The slightly larger reference allowance is included in [CHECK24.md](CHECK24.md).

In `prepare`, each $I_i$ is floored to $Q_{52}$. Adding one to each absolute value in `Ia` bounds $\sum|I_i|$. The two absolute opposing differences together lose at most four units. Adding five before halving in `ib` rounds the halved sum upward. The length `mv-8` is the ceiling of $qh_\theta$ in $Q_{48}$, so `mov` bounds $B$ of [AllTilts.md](AllTilts.md). The terms `3*Ia` and `101*Ia` cover rounding of the translation and angle coefficients. The shifts in the variation expressions are ceilings.

## Width calculation in `crossings`

All quantities here refer to `crossings` after any reversal. We have $1/8\le d\le24$, $0\le a\le24$, $d-m\ge1/16$, $m<0.376$, and $r_X,r_Y<0.876$. Even the smallest coordinate on a later tilt slab exceeds $0.749$. The code uses the following integers.

- `step` and `step1` are the floors of $2^{58}/d$ and $2^{58}/(d-m)$. They are at most $8\cdot2^{58}$ and $16\cdot2^{58}$. Saturation at eight does not lower `step` here.
- The first expanded line has signed distance in $[-r_X,1]$. Its time is the floor of distance times `step`. Adding `step` for later lines costs one extra unit per addition. The expanded length is $d+2r_X<26$ and contains at most 26 integers, so clipping to $[0,1]$ leaves an error at most $27\tau$. Even the last scalar time after the final addition is less than $17\cdot2^{58}$.
- `rho` is $\lfloor(r_X+8\epsilon)\,\text{step}\rfloor+128$, using the real length in the product. Since $r_X+8\epsilon<1$, this bounds $2^{58}(r_X+8\epsilon)/d$ from above. The two shifts and additions defining `av` compute $\lfloor(\lfloor\text{rho}/2^{35}\rfloor+6)/4\rfloor$, capped at $L=2^{22}$. This covers the global half-width in $Q_{22}$.
- `base` and `rise` are the product floors plus one for $(h_X+32\epsilon)\,\text{step1}\,2^{22-59}$ and $m\,\text{step1}\,2^{26-59}$ respectively. These integers are below $2^{25}$ and $2^{28}$. With `vel` representing $v$ in $Q_{20}$, the scalar local width in $Q_{22}$ is
$$
 \text{base}+1+\left\lfloor
       \frac{\text{rise}\cdot\text{vel}}{2^{24}q}\right\rfloor .
$$
  A floor before dividing by the positive integer $q$ gives the same answer. The vector version uses $\lceil\text{rise}/q\rceil$ before the product, which can only increase the result. The only possible shortfall relative to a real reciprocal is from flooring `step1`. The effective numerator $h_X+32\epsilon+mv/q$ is less than one cell since $v<25$. The reciprocal error costs less than $\tau$ before halving, or below $24\tau<\epsilon$ at the numerator. The $32\epsilon$ guard thus more than covers the $16\epsilon$ in (4) of [AllTilts.md](AllTilts.md).
- For the angular derivative of $X(t)$, the four pairs of starting derivatives in the original coordinates are $(0,-S),(C,0),(C-S,C),(-S,C-S)$. The angular derivative of the tangent is $(-d_y,d_x)$. On reversal replace the affine start by its old end and negate its slope. The stored `g0` and `g1` are floors in $Q_{20}$. The interpolation uses the clipped time floored to $Q_{22}$. Time truncation costs at most $6$ units in $Q_{20}$. The two coefficient floors and product floor together cost at most three more units. The rounded vertex and time errors contribute less than one additional unit. Adding $\lfloor 2m\,2^{20}\rfloor+16$ to the absolute rounded derivative covers these errors and variation at most $\sqrt2 q h_\theta$. Thus `vel` is an upper bound and $v<25$.

Take `aw` to be the smaller of `av` and the local estimate, then `rh` the smaller of $L$ and twice `aw`. These are upward estimates for $w,H$ in $Q_{22}$.

## Ordinate and jump lookup

Let `tt` denote the clipped time in $Q_{22}$. The scalar ordinate uses the full $Q_{58}$ time and a $Q_{48}$ product. Its final floor to $Q_{22}$ can cost one unit. The vector ordinate uses the sum of the $Q_{22}$ position floor and the floored product of the $Q_{20}$ signed slope with `tt`. In $Q_{22}$ units the errors are at most $1$ from the start, $4$ from the slope, $24$ from time truncation and $1$ from the product. The earlier $27\tau$ time error, the $26\tau$ assignment displacement and a further $\epsilon$ cell for the reference index cost less than one $Q_{22}$ unit in total.

The radius uses the upward slope `ay` in $Q_{20}$ times `rh`, floored to $Q_{22}$. The term `ryo` covers zero or $r_Y$ as the order of the coordinate changes requires. The extra four units in scalar code or forty in vector code cover the product floor and all ordinate errors above. Call the resulting strictly enlarged radius `dz`. If the estimated ordinate is farther than `dz` from both cell ends, the one central index suffices. Otherwise the maximum required index difference is at most $\lceil\text{dz}/L\rceil$. Clamping the central index to $[0,n-1]$ can only reduce the distance to a valid index.

The tables use radii $0,1,2,4,8,16,32$. Beyond radius one, each larger table takes the maximum of the previous centred entry and the two entries displaced by the previous radius. Clamping a displaced centre to the valid index range preserves the required union. The bound `dz` is below $26L$. For a positive radius the table number is one plus the bit length of $\lfloor(\text{dz}-1)/L\rfloor$, hence at most six. For zero bit length, vector leading-zero count returns 64 and scalar code uses the case `dz<=L` without calling the builtin on zero.

`jump` holds the exact unsigned jump magnitude in $Q_{32}$. `pairs` stores positive and negative maxima separately, each rounded up from $Q_{32}$ to $Q_{24}$ by adding 255 before shifting eight bits. The largest possible jump is 16. Thus each packed field is at most $2^{28}$ and the top sign bit is always clear. The two fields are unpacked before taking any maximum. At line zero, calloc initializes the unused entries to zero. At internal lines every table entry is built before the search begins.

## Angular weighting and signed reduction

The computed $\widehat A$ has absolute error below $100\epsilon$. The assignment and computed-time shifts cost at most $q^2(26+27)\tau$ in the angular coefficient. Together these errors are below $130\epsilon<8q\epsilon$. Thus $qm$ covers them and the smooth change in $A$. Flooring the clipped time once more to $Q_{20}$ and flooring $\widehat A$ to $Q_{20}$ cost at most $q^2+1$ units there. The code adds $q^2+2$, uses an upward $Q_{20}$ value for $m$ and represents the $H/2$ term by $\lceil\text{rh}/8\rceil$ in $Q_{20}$. The result may be capped at $q^2$ since the true absolute angular coefficient is never larger.

For the optional signed reduction in [AllTilts.md](AllTilts.md), write
$$
 D_0=(a+m)h_X+(d+m)h_Y,\quad
 U=(d+m)r_Y+m^2,\quad E=4d(a-m).
$$
The reduction requires $a\ge1$. Compute `u` as the $Q_{16}$ ceiling of $U$, and `d0`, `den` as the $Q_{16}$ floors of $D_0,E$. The unsigned comparison uses `a0=u*u+256` and `a1=d0*den`. The 256 units in $Q_{32}$ suffice since
$$
 4096\epsilon E\,2^{32}\le4096\cdot2304\cdot2^{-16}=144.
$$
Only if `a0<a1` does the code use $\lceil L\,\text{a0}/\text{a1}\rceil$ as `cap`. Otherwise it keeps $L$, including when the denominator floor vanishes. At a lane with `aw>cap` the sign-matching excess `easy` goes into `J` with width `cap` and contributes nothing to `W`. All remaining jump magnitude uses `aw` and the angular coefficient. The joint estimate (1) is the same one used by both line methods.

## Range audit for vector arithmetic

The eight-lane path is compiled only with the required AVX-512 extensions and unless `Q24_SCALAR` is defined. Its 64-bit lane operations have no automatic signed-overflow checks. The following limits apply even to lanes past the last line. Products in the surrounding signed C expressions also retain GCC overflow and shift traps.

- The precomputed numerator products in `d0`, `u` and `den` are taken in 128 bits. The unscaled products of $Q_{48}$ operands are below $2^{106}$, including the sum in `d0`. We have $U<22$, $D_0<25$ and $E\le2304$. Even including the ceiling in `u`, `u` is below $22\cdot2^{16}$ since $U\le24.376\cdot0.876+0.376^2<21.5$. The full unsigned numerator `a0*L+a1-1` is below $22^2\cdot2^{54}+2^{30}+25\cdot2305\cdot2^{32}<2^{63}$.
- The vector path requires at least six candidate lines, so $d+2r_X\ge5$ and $d>3.24$. The product `step*lane` uses lanes zero through seven, and `step*8` advances the next group. Even after the last advance, a lane is at most 15 line steps beyond the last candidate. Its time is between $-1$ and $1+(0.876+15)/3.24<6$ in real units. Every step product and time addition fits in signed $Q_{58}$. Times are clipped before entering the derivative, ordinate and coefficient calculations.
- The products of either signed $Q_{20}$ slope with `tt` are below $2^{47}$ in absolute value. The absolute velocity with its guard is below $25\cdot2^{20}$. The product of that bound with `rr`, the ceiling of `rise` divided by 24, is below $2^{49}$, since `rr` is below $2^{24}$. The scalar product before division is below $2^{53}$. Both resulting local widths fit in 32 bits even before taking the minimum with `av`.
- `rh*ay` is below $2^{47}$. After the shift and radius guards the result is below $26L$. The ordinate fits in 34 signed bits since the coordinates are below 984 and the time is clipped. The products `n*(lo+lane)`, `n*8` and `z*(n*n)` have sum, including all advances and the ordinate index, below $7\cdot984^2+16\cdot984<2^{23}$. The conversion to signed 32-bit gather offsets is exact.
- In every active lane, the line satisfies $1\le k<n$, the clamped cell index satisfies $0\le j<n$, and $0\le z\le6$. The element index is $(zn+k)n+j<7n^2$. The eight-byte gather scale is the size of one packed pair. The active mask is rebuilt with the low $\min(8,\mathrm{hi}+1-k)$ bits. A masked-off gather has an explicit zero source each time. It does not read the indexed location, and both of its extracted fields are zero. Hence the inactive lane adds zero to both accumulators. Earlier lane sums are retained only in the two accumulators.
- The two angular products are at most $576\cdot2^{20}$ and $576\cdot2^{19}$. Adding the angular guards gives a value below $2^{30}$ before clipping. The product `aw*coeff` is at most $576\cdot2^{42}$, and remains below $2^{52}$ after adding $2^{26}-1$ for upward rounding. The resulting `wc` is at most $576\cdot2^{16}<2^{26}$.
- The two nonnegative magnitude factors in `easy*cap` and `jmp*aw` sum to at most $2^{28}$ before multiplying by their respective widths, each at most $L$. The complete reduction of `sj` is bounded by $26\cdot2^{28}L<2^{55}$. The product `jmp*wc` sums to less than $26\cdot2^{28}\cdot2^{26}<2^{59}$ in `sw`. All partial sums are nonnegative, so lane additions and final reductions satisfy these same bounds.

In the scalar path the raw jump is at most $2^{36}$. The ordinary sum is at most $26\cdot2^{36}L<2^{63}$. The scalar coefficient product rounds up to $Q_{22}$, so `wc` is at most $576L<2^{32}$ and its weighted sum uses 128 bits. In both paths the $J$ contribution is brought to $Q_{90}$ and $W$ to $Q_{78}$ by exact nonnegative left shifts in 128 bits. The vector shifts are $44,38$ from $Q_{46},Q_{40}$ and the scalar shifts are $36,24$ from $Q_{54},Q_{54}$. The two coordinates together have at most 52 lines. After rounding $J$ to $Q_{52}$ and adding one, even the sum for two opposite edges is below $2\cdot52\cdot16\cdot 2^{52}+4<2^{63}$. The final $W$ shift by 34 rounds upward to mass ticks per radian.

## Line functions

`COTREM` uses $12h_\theta^2$ and an upward product of $(h_\theta/\sin\theta_{\min})^2$ with $D_\pm/\sin\theta_{\min}$. Its ratios obey the bounds in [CHECK24.md](CHECK24.md). `TANREM` computes $h_\theta^2(N+4D)/2$ for the respective row of the tangent table using $N$ shifted by 20 and $D$ rounded up to $Q_{22}$. Both include the mixed and rounding guards from the original argument. No vector arithmetic enters the line functions or the mass calculation.
