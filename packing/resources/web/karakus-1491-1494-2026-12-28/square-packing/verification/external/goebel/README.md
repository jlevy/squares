# Exact certificates for Göbel packings

[Results and figures](../../../docs/goebel-packings.md) · [Paper](../../../papers/smaller-squares-for-goebel-packings.pdf) · [Lean assembly](../../../SquarePacking/Finite/Goebel/Composition.lean) · [Lean estimates](../../../SquarePacking/Finite/Goebel/Bands.lean) · [Averaging](../../../SquarePacking/Finite/Goebel/Average.lean)

Run from the repository root with Python 3.10 or later. All four programs use only the standard library.

```sh
python3 -IB verification/external/goebel/verify.py --tiles
python3 -IB verification/external/goebel/ring.py
python3 -IB verification/external/goebel/half-unit/verify.py --tiles
python3 -B verification/external/goebel/figures.py --check
```

The first command checks 180 packings with 547,129 squares in total. Omitting the tile flag skips only the individual expansion of the rectangle certificates. The second checks the [two outer-layer layouts](#the-outer-layer-at-688) separately. The third checks [150 more rational packings](half-unit/README.md) for the strict half-unit bound from 1,948 tiles. The last checks the enlarged corner of the first such packing, the [small examples](../../../docs/goebel-packings.md), the three comparison figures, the outer-layer diagram and the [table of 24 bounds](../../../docs/goebel-packings.md#individual-upper-bounds). The examples use the family formulas and share a common scale. Omit the check flag to regenerate the figures and table. The drawings use rounded coordinates.

## Four blocks for 1,309 squares

Put $P=10^{15}$, $f=0.651401$ and $L=36+f$. Each record $[X,Y,T]$ in [blocks.json](data/blocks.json) specifies a unit square centred at $(X/P,Y/P)$ with half-angle tangent $t=T/P$. Its first direction and perpendicular are

```math
u=\left(\frac{1-t^2}{1+t^2},\frac{2t}{1+t^2}\right),\qquad u^\perp=(-u_y,u_x).
```

Reflect the second block across $y=x$ by exchanging its centre coordinates and negating $t$. In these orientations the [checker](unit_squares.py) proves the two local inputs to [Goebel.Composition.Blocks](../../../SquarePacking/Finite/Goebel/Composition.lean). The global board uses the following four pieces, with coordinates measured from the lower left.

| Piece | Horizontal extent | Vertical extent | Count |
| --- | --- | --- | ---: |
| A | $[0,21+f]$ | $[25,L]$ | 237 |
| B | $[24,L]$ | $[0,25+f]$ | 307 |
| C, upright grid | $[0,24]$ | $[0,25]$ | 600 |
| D, upright grid | $[21+f,L]$ | $[25+f,L]$ | 165 |

For a pair with centre difference $p$ and first directions $u,v$, separation along $u$ amounts to

```math
2\lvert p\cdot u\rvert\ge1+\lvert u\cdot v\rvert+\lvert\det(u,v)\rvert.
```

The same right side works for the other three axes. The checker clears denominators and tests all 856,086 pairs. It checks that all half-angle parameters give angles strictly between $-45^\circ$ and $45^\circ$, so counting distinct parameters counts orientations modulo a quarter turn.

The [standalone coordinates](data/packing.csv) give unscaled rational centres and half-angle tangents for every tile on the full board. A second test recovers the vertices, verifies unit lengths and containment, and uses directed edges to separate pairs with overlapping bounding boxes. The checker also requires exact agreement between this file and the block construction.

Given the two block inputs, Lean proves that the pieces fit, that the side is strictly below $19+25/\sqrt2$ and that upright layers give $s(m^2+13)\le m+0.651401$ for every integer $m\ge36$. The coordinate calculations remain external.

## The unrestricted packing at 688

The four staircases with $(a,b)=(13,18)$ have $2\cdot13\cdot14+18^2=688$ tiles. The [certificate](data/n688.pin) gives a packing of this count with

```math
L=\frac{2672688784323165700301}{10^{20}}=26.72688784323165700301<14+9\sqrt2.
```

The main verifier runs [check688.py](check688.py) automatically. To check just this packing, run

```sh
python3 -IB verification/external/goebel/check688.py
```

The header gives the count, side numerator $H$ and scale $D$. Each triple $X,Y,T$ specifies a centre $(X/D,Y/D)$ and half-angle tangent $T/D$. The checker recovers the four vertices using the directions above, tests containment and separates all 236,328 pairs by projecting onto the edge directions of both squares. All comparisons clear positive denominators. The strict side comparison follows from $H>14D$ and $(H-14D)^2<162D^2$.

All angles lie strictly between $-45^\circ$ and $45^\circ$. There are 380 distinct orientations, so the certificate enters only the unrestricted comparison. The [outer-layer restriction](#the-outer-layer-at-688) concerns packings that keep 108 specific positions.

## The outer layer at 688

The [outer-layer comparison](../../../docs/goebel-packings.md#changing-the-outer-layer) uses exact quadratic coordinates. Each row of [centers668.csv](data/centers668.csv) gives a centre measured from the lower left corner, an angle in degrees and a region. For example the first two columns give $x=(x_a+x_b\sqrt2)/2$. The side is $15+8\sqrt2<14+9\sqrt2$.

The [checker](ring.py) reconstructs the layout and requires agreement with the CSV. It builds the 48 staircase positions and the 60 rim positions independently from their defining equations. It checks all four walls and all 222,778 pairs of the 668 squares, and does the same for the 688-square reference layout. The two layouts contain 100 and 120 ring tiles respectively.

For absolute centre differences $u,v$, the largest axis projection is $\max(u,v)$ for the upright axes and $(u+v)/\sqrt2$ for the tilted axes. Two parallel squares need separation at least one along one of their axes. For a mixed pair either set of axes suffices at separation $1/2+1/\sqrt2$. All comparisons reduce to integer signs and squares. Use the command below to regenerate the coordinates on standard output.

```sh
python3 -IB verification/external/goebel/ring.py --csv
```

The [Lean construction](../../../SquarePacking/Finite/Goebel/Ring/Construction.lean) covers the family. The [upper bound](../../../docs/verification.md#changing-the-outer-layer) uses a separate geometric argument.

## Additional comparisons

The 38 [unit-square layouts](data/units.json) are records $[N,W,\mathrm{tiles}]$ with board side $W/P$ and the same scaled integer triples as the two blocks. The checker verifies each layout directly. For example, four layers around the 973-square certificate give $s(1237)\le35.666638353929$.

The other 140 [certificates](witnesses.json) use rational rectangles. A row $[X,Y,C,S,w,h]$ denotes a rectangle with vertex $(X,Y)$ and side vectors $w(C,S)$ and $h(-S,C)$. Coordinates and directions are rational strings. The positive integer edge lengths specify $wh$ unit tiles.

The [verifier](verify.py) clears denominators, checks $C^2+S^2=1$, tests all four corners against the board and separates pairs by projection on edge normals. Touching is allowed. It identifies the four equivalent quarter turns of a direction and checks that the upright orientation occurs. The optional second pass expands individual squares and compares doubled centre projections in neighbouring cells of side two.

The 22 rectangle keys starting with **n**, the four-block construction and the 688-square packing give the rows of [comparison.csv](comparison.csv). The checker reconstructs **n1544** from the recipe on page 3 of the paper. Keys beginning with **t** give two-orientation strip bounds by integer part. The **a**, **l** and **o** entries supply additional comparisons and extensions. For example, **o12** packs 862 tiles at side 29.845140, so one extension gives $s(921)\le30.845140$.

The other displayed catalogue numbers are comparison inputs. At 861 tiles the checker verifies that the [SquareMath bound](https://squaremath.org/cases/861.html) is smaller than the certified side, which in turn is smaller than the Göbel staircase side.

## One extra square

The entry `o39` in [witnesses.json](witnesses.json) gives [one more tile than a square grid](../../../docs/adding-squares.md#one-extra-tile-below-the-half-unit-threshold). The checker verifies the 49 rectangles by exact rational arithmetic, including containment and separation of all 1,176 pairs. It requires exactly $42^2+1=1765$ tiles, the upright direction and one other orientation modulo a quarter turn, and side $1327757/31250=42.488224<42.5$. The `--tiles` option also expands every rectangle into unit squares.

[Lean](../../../SquarePacking/Finite/Goebel/Upper.lean#L176) takes this packing as input and [adds upright layers](../../../SquarePacking/Finite/Goebel/Composition.lean#L111) to obtain the bound at every grid size $k\ge42$.

## Coverage

At integer part $m$, a target of excess $d=N-m^2$ and fractional part $b/\sqrt2-q$ is beaten by a certificate at $k+y$ of excess $e$ when

```math
k\le m,\qquad e\ge d,\qquad 2(q+y)^2<b^2.
```

One layer adds $2m+1$ tiles and preserves the excess. For the restricted-angle bounds we use only the rectangle certificates, which already include the upright angle. For the unrestricted bounds all 180 certificates are available.

The finite test enumerates all bases and their extensions below integer part 100, including longer strips whose true side crosses the next integer. Of 16,254 parameter choices, the grid beats 6,159 and other certificates beat 10,046. The remaining 49 choices give [38 distinct counts](../../../docs/goebel-packings.md#which-counts-remain). The largest are 265 for unextended staircases, 362 for extended staircases and 586 for standard strips. No longer strips remain. Testing smaller positive excesses in those cases adds no counts.

### Inputs to Lean

The checker verifies the finite packing statements used as hypotheses in Lean. For standard strips, `standard_bounds` checks the three fields of [StripChecks](../../../SquarePacking/Finite/Goebel/Strips.lean#L26) at the unextended count $N_m$.

| Integer part $m$ | Orientation budget | Certified side |
| --- | --- | --- |
| 25–32 | Unrestricted | Strictly below $m+1/\sqrt2$ |
| 33–36 | Three | At most $m+0.702259$ |
| 37–99 | Two | At most $m+0.702259$, improving to $m+2/3$ from 52 and $m+13/20$ from 61 |

Lean proves that [extending a strip from $k$ to $m$](../../../SquarePacking/Finite/Goebel/Families.lean#L200) gives at most $N_m$ tiles. The checker independently tests this inequality and the restricted comparisons for every extension below 100.

[CutoffChecks](../../../SquarePacking/Finite/Goebel/Cutoffs.lean#L34) also uses the staircase and longer-strip cases from `cutoffs`. For each base, `SmallCases` asks only about positive excess and integer parts below 100. The checker supplies a smaller packing above 586 tiles and a two-orientation replacement above 1,309 for these two families. Lean handles the grid case and [all sides from 100 onward](../../../SquarePacking/Finite/Goebel/Comparison.lean#L24) directly, then [combines the ranges](../../../SquarePacking/Finite/Goebel/Cutoffs.lean#L116).

Sections 3 and 4 of the paper give the family reductions and the construction for larger sides. Section 5 proves the [half-unit saving](../../../docs/goebel-packings.md#the-half-unit-saving) and the [fixed-angle theorem](../../../docs/orientations.md#a-fixed-set-of-angles). Section 6 gives [bounds for every tile count](../../../docs/goebel-packings.md#bounds-for-every-tile-count). Sections 5 and 6 and the separate result on arbitrary upright squares and diamonds use no finite certificates.

## Sources and licenses

**688 squares.** The [source credit](data/credits688.csv) lists sigmaborov for the merge and polish and [emanuelemiranda](https://www.kaggle.com/datasets/emanuelemiranda/squares-in-squares-verified-packings) for the repair, merge and first publication of the shorter packing. The data come from [goodpjw2008, *Squares in Squares Union and Register Packings*, version 275](https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/275), 24 December 2026, under [CC BY 4.0](../../../LICENSE-CC-BY-4.0).

Joost de Winter posted [Squares-34.zip](https://github.com/user-attachments/files/36808288/Squares-34.zip) in [issue 1432](https://github.com/jlevy/squares/issues/1432). The archive credits Claude Opus 5.6 for preparing the certificates. The checker verifies that [n688.pin](data/n688.pin) matches the unchanged certificate from the archive, using the SHA-256 digest in [Hakan Karakuş’s cutoff comparison](https://github.com/jlevy/squares/issues/1446).

```text
97bf915876181234048358cdc660c98465aa789c394c247ae6f8080949216539
```

**1,309 squares and other comparisons.** The source for both construction blocks and the 38 additional comparisons is [goodpjw2008, *Squares in Squares Union and Register Packings*, version 265](https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/265), 23 December 2026. [credits.csv](data/credits.csv) preserves the origin and credit fields for all 39 source rows. Its side values describe the source layouts. Verification uses the adapted coordinates in this directory.

The 972-square source includes contributions from Venkateshwar Jambula (venkat), Sargis Khachatryan (avazaku), goodpjw2008’s notebook and Malyshev Danil’s Living Atlas. Chris Deotte describes the composition method in the dataset’s fault_dp2.py. The construction reflects and crops the source to give A. Extending the sloping band and the upright regions, reoptimising contacts and reflecting gives B. Other changes include dilation, rounding, conversion to rational half-angle tangents and assembly with the two upright grids.

The source and adapted packing data in [data](data/) are provided under [CC BY 4.0](../../../LICENSE-CC-BY-4.0). The source note records the SHA-256 digest of submission.csv as
```text
425c08afa745ddd848bd17732beb84bcfa60fbdbade1228a234ef14f92b65d09
```

The earlier rectangle constructions are Hakan Karakuş’s. The 1,765-square certificate adapts a [Hajba–Ellsworth layout](https://kingbird.myphotos.cc/packing/square-1765.svg). The [results page](../../../docs/goebel-packings.md#individual-upper-bounds) links the Göbel family formulas and other catalogue comparisons.
