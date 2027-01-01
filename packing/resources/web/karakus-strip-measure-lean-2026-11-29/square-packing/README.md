# Square Packing

*Hakan Karakuş*

Start with a $k\times k$ grid of unit squares. How much area must go to waste if the side grows by half a unit? How many tiles must come out before the side can shrink at all? A third result bounds the side needed for any nonsquare number of tiles from eight onwards. In all three problems the tiles may be rearranged and rotated independently. Their boundaries may touch and their interiors are disjoint.

## The cost of half a unit in square packing

```math
W\left(k+\tfrac{1}{2}\right) = \Theta\left(k^{3/5}\right) \qquad (k\to\infty)
```

$W(x)$ is the least area left uncovered by a packing of unit squares in a square of side $x$. The Lean proof gives $W(k+\tfrac12)\ge c k^{3/5}$ for an absolute $c>0$ and every positive integer $k$. Independent constructions of Bui and McClenagan give the matching upper bound $W(x)=O(x^{3/5})$ for all sufficiently large real $x$. [Bui’s construction](https://arxiv.org/abs/2508.04603v2) · [McClenagan’s construction](https://arxiv.org/abs/2602.01484)

![As the side length grows from 2 to 4, navy unit squares fit inside a yellow square. The graph beside the packing traces the wasted area, which drops to zero at each integer.](docs/assets/packing-sweep.gif)

As $x$ grows, the wasted area rises until more tiles fit and the graph drops. The moving dot leaves a small yellow square on the graph at each half-integer, $x=2.5$ and $x=3.5$. The last tilted arrangement in the animation is Walter Trump’s packing of eleven squares. [Trump’s construction](https://trump.de/square-packing/index.htm)

Half-integer sides attain the worst-case order of growth. Roth and Vaughan proved a lower bound of order $k^{1/2}$ on this sequence in 1978. Chung and Graham’s Challenge 3 asks whether that exponent can be raised by a fixed $\varepsilon>0$. The theorem answers it with $\varepsilon=1/10$. [Roth and Vaughan](https://doi.org/10.1016/0097-3165(78)90005-5) · [Chung and Graham, §5](https://fanchung.ucsd.edu/wp/spacking.pdf#page=12)

[Paper](papers/the-cost-of-half-a-unit-in-square-packing.pdf) · [LaTeX source](papers/the-cost-of-half-a-unit-in-square-packing.tex) · [Proof overview](docs/wasted-space.md) · [Lean theorem](SquarePacking/WastedSpace.lean#L18)

## The cost of shrinking a perfectly tiled square

```math
c^{\ast}(k) = \Theta\left(k^{3/8}\right) \qquad (k\to\infty)
```

$c^{\ast}(k)+1$ is the minimum number of tiles that must be removed from a $k\times k$ grid before the rest fit in a strictly smaller square. The Lean proof gives $c^{\ast}(k)\ge c k^{3/8}$ for an absolute $c>0$ and all sufficiently large integers $k$. Ryu constructed packings giving the matching upper bound. [Ryu’s construction](https://doi.org/10.5281/zenodo.23278927)

![Four tiles fade one by one from a 3-by-3 grid. The center tile turns and the four corner tiles slide inward as the boundary shrinks.](docs/assets/shrinking-square.gif)

After three deletions, the six remaining unit squares still need side $3$. After the fourth, the remaining five fit at side $2+1/\sqrt{2}$. Thus $c^{\ast}(3)=3$. [Six-square theorem](https://doi.org/10.37236/1631) · [Five-square packing](https://erich-friedman.github.io/papers/squares/squares.html)

This threshold also measures the jump in wasted space. As $x$ approaches a positive integer $k$ from below, $W(x)$ tends to $c^{\ast}(k)+1$. At $k$ the grid fills the square and $W(k)=0$.

A horizontal cut through opposite sides of a tile uses at least one unit of width. On a line of width strictly less than $k$, at most $k-1$ such cuts can fit side by side. The proof counts this deficit across many heights and uses the first paper’s estimates on tile inclinations to obtain $k\le C E^{8/3}$, where $E$ is the number of missing tiles. [Horizontal-chord count](SquarePacking/Deficiency/ChordCounting.lean#L162) · [Height estimate](SquarePacking/Deficiency/CompressionNecessity.lean#L112) · [Shared rigidity estimate](SquarePacking/Fourier/IntegerRigidity.lean#L13) · [Deduction of the exponent](SquarePacking/Deficiency/Compression.lean#L82)

[Paper](papers/the-cost-of-shrinking-a-perfectly-tiled-square.pdf) · [LaTeX source](papers/the-cost-of-shrinking-a-perfectly-tiled-square.tex) · [Lean lower bound](SquarePacking/Deficiency.lean#L23) · [Lean left-limit theorem](SquarePacking/Deficiency.lean#L32)

## Minimum side lengths from the strip measure

```math
s(k^2-1)=k \qquad (k\ge 2)
```

Let $s(N)$ be the smallest side length of a square that can contain $N$ unit squares. Removing one tile from a $k\times k$ grid still leaves a packing that needs side length $k$, even after rearranging the tiles. For every nonsquare integer $N\ge8$, the same strip measure gives an explicit improvement over the area bound.

```math
s(N)\ \ge\ \frac12+\sqrt{N-\lfloor\sqrt N\rfloor+\frac14}\ >\ \sqrt N.
```

For an $a\times b$ rectangle, the measure counts ordinary area between heights $1$ and $b-1$, and half the length along each of those two lines. At heights $4/5$ and $b-4/5$, each point with integer abscissa strictly between $0$ and $a$ has mass $1/2$. A packing that fits in a rectangle strictly smaller in both directions can be enlarged slightly. Each tile interior then has mass greater than one, so the number of tiles is strictly less than the total mass. [Strip measure](SquarePacking/StripMeasure/Measure.lean#L29) · [Mass of one tile](SquarePacking/StripMeasure/Measure.lean#L77) · [Rectangle theorem](SquarePacking/StripMeasure/Rectangle.lean#L69)

[Paper](papers/strip-measure.pdf) · [arXiv](https://arxiv.org/abs/2609.37410) · [Lean theorems](SquarePacking/StripMeasure.lean)

## Theorems

```lean
import SquarePacking
```

The three groups of results are in `SquarePacking.WastedSpace`, `SquarePacking.Deficiency`, and `SquarePacking.StripMeasure`. Write $\lVert x\rVert=\min_{n\in\mathbb Z}\lvert x-n\rvert$ for the distance to the nearest integer. Its Lean name is `SquarePacking.integerDistance`. [Packing model](SquarePacking/Geometry/Basic.lean#L29) · [Containment and disjointness](SquarePacking/Geometry/Basic.lean#L155) · [Definition of waste](SquarePacking/Geometry/Basic.lean#L241)

| Statement | Lean declaration |
| --- | --- |
| One absolute $c>0$ gives $W(k+1/2)\ge c k^{3/5}$ for every $k\in\mathbb N$. | [halfInteger_three_fifths](SquarePacking/WastedSpace.lean#L18) |
| For every real $x>0$, put $p=x\lVert x\rVert$. Then $W(x)\ge c\min(p,p^{3/5})$ with one absolute $c>0$. The same constant works in the corresponding rectangle bound. | [uniformWaste_three_fifths](SquarePacking/WastedSpace.lean#L29) |
| For each fixed $0<r<1$, there is a $c_r>0$ such that $W(k+r)\ge c_r k^{3/5}$ for all sufficiently large integers $k$. | [minimumWaste_fixed_fraction_three_fifths](SquarePacking/WastedSpace.lean#L41) |
| There is an absolute $c>0$ such that $c^{\ast}(k)\ge c k^{3/8}$ for all sufficiently large integers $k$. | [cStar_three_eighths](SquarePacking/Deficiency.lean#L23) |
| At each positive integer $k$, the left limit of $W(x)$ equals $c^{\ast}(k)+1$. | [tendsto_minimumWaste_left_cStar](SquarePacking/Deficiency.lean#L32) |
| For nonsquare $N\ge8$, $s(N)\ge\frac12+\sqrt{N-\lfloor\sqrt N\rfloor+\frac14}>\sqrt N$. | [minimumSide_lower](SquarePacking/StripMeasure.lean#L18) |
| For every integer $k\ge2$, $s(k^2-1)=k$. | [minimumSide_sq_sub_one](SquarePacking/StripMeasure.lean#L70) |

## Papers and citations

For a mathematical result, cite the corresponding paper. The BibTeX keys are `karakus2026halfunit` for half-integer waste, `karakus2026shrinking` for the deletion threshold, and `karakus2026stripmeasure` for the strip measure. [BibTeX for the papers](papers/citations.bib)

For the Lean formalization, cite *Square Packing* using GitHub’s **Cite this repository** button. [Software citation](CITATION.cff)

To typeset the two manuscripts with LaTeX sources, run the following command from `papers/`.

```sh
latexmk -pdf the-cost-of-half-a-unit-in-square-packing.tex the-cost-of-shrinking-a-perfectly-tiled-square.tex
```

## Verify the proofs

With Elan installed, run these commands from the repository root. The toolchain and dependency manifest pin the versions used for verification. [Install Elan](https://lean-lang.org/install/)

```sh
lake exe cache get
lake build
lake env lean verification/Axioms.lean
lake env bash verification/replay.sh
```

The first command downloads precompiled mathlib dependencies. The build compiles the project from source. The axiom check verifies that the public results and the strip-measure estimates listed in the audit depend only on `propext`, `Classical.choice`, and `Quot.sound`. The last command runs Lean's kernel replay for each project module in a separate process. The root import `import SquarePacking` provides the theorems listed above. [Axiom checks](verification/Axioms.lean) · [Kernel replay](verification/replay.sh) · [Verification workflow](.github/workflows/verify.yml)

ChatGPT assisted in developing the mathematical argument. Codex assisted with the Lean formalization.

## Licenses

The Lean source, verification scripts, and build configuration are licensed under the [Apache License 2.0](LICENSE).

Hakan Karakuş licenses the three manuscripts and their included sources, this README, the proof overview, and the original figures and animations under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0).
