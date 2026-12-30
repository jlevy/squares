# Ten deletions at side 40

For freely rotated unit squares with disjoint interiors, **$s(1590)=40$**. Monotonicity then gives $s(n)=40$ for every $1590\le n\le1600$. Only the lower endpoint needs a new proof.

Removing ten tiles from the $40\times40$ grid gives the upper bound. The lower bound is computer-assisted. The proof uses a single finite measure on the open board and has no periodic continuation step. No Lean formalization is claimed.

## Lower bound

Suppose a packing existed in a square of side $l<40$. Dilate the entire packing about the board center by any factor strictly between $1$ and $40/l$. In each enlarged square put the concentric unit square in the same orientation. The resulting **closed** unit squares are pairwise disjoint and lie strictly inside the open side-40 board. This step handles line mass even when tiles in the original packing touched.

Define a measure $\mu$ by [side40.txt](side40.txt). Each entry is a nonnegative density in units of $2^{-32}$. On one quadrant, the first 480 rows specify area densities of cells of side $1/24$. The next 20 rows specify length densities on consecutive $1/24$ segments on lines $x=1,\ldots,20$. Reflect across both midlines and exchange coordinates. Apart from zero-mass endpoints, the central line occurs once for each direction. Write $A$ for the sum of area entries, $B$ for the sum of line entries and $Z$ for the sum of the last row. The total is

$$
 \mu(D)=\frac{4A+96(2B-Z)}{576\cdot2^{32}}=
 \frac{54631577338267}{34359738368}
 =1590-\frac{406666853}{34359738368}<1590.
$$

The single computer-assisted inequality is $\mu(Q)\ge1$ for every closed unit square $Q$ strictly inside the board. The verified lower bound on $\mu(Q)-1$ is positive. Add the inequalities for the disjoint squares. They require $\mu(D)\ge1590$, which contradicts the exact total. This proves the claimed equality.

## What the computation covers

The two midline reflections and a possible transposition put the center in the lower-left quadrant and the tilt between zero and $45^\circ$. The checker uses the two minima of the axis-aligned bounding box, measured in grid cells, and $u=\tan(\theta/2)$. It covers the starting domain by $480^2$ pairs of unit coordinate intervals and 27 angular intervals of width $1/64$, clipping the last at an upper enclosure of $\sqrt2-1$. This gives 6,220,800 starting boxes, including positions outside the feasible set. Each box is discarded by a necessary containment condition, proved by a rigorous bound on its entire range, or covered by children. The special small-angle bounds include the upright limit.

The argument for [the underlying checker](rigorous/CORE-PROOF.md) is by asa.jp. The [mesh and arithmetic changes](extend/CHECK24.md), [tilted squares](extend/AllTilts.md), [small tilts](extend/SmallTilt.md) and [rounding analysis](extend/Arithmetic.md) specify the bounds implemented by this version. All the previous worst-case side limits still hold since $40\le41$. Run with the overflow and shift traps enforced by the launcher.

## Reproduce

Use Python 3.9 or later and 64-bit GCC with OpenMP, arithmetic right shifts and signed 128-bit integers. On Windows, use a 64-bit MinGW-w64 GCC on PATH and `py -3` in place of `python` if necessary. The double-click launcher invokes the same check. No optimization software or network access is required.

```sh
python -IB replay.py --threads 4
```

Wait for the final PASS line. The first run checked 476,948,018 boxes, accepted 241,358,891 leaves and left no open boxes. Its least accepted bound was 24,376 ticks in units of $1/(576\cdot2^{44})$. The counts can differ on the scalar path. The native run took about 47 CPU minutes on the test machine. The optional `--scalar` flag disables the vector estimates. The `--mass-only` flag checks table structure, file identity, symmetry and mass. That option skips geometry. The included logs are records of runs and are never inputs to the proof.

## Checks by a second AI model

Claude Opus 5.6 (Anthropic) repeated the full calculation on 29 December 2026 on one core with GCC 13.3.0 and the overflow and shift traps. It took 21 minutes. Every row gave the same counts as in [search-replay.log](search-replay.log), with zero open boxes. A separately written program, which clips a square to every cell, also searched for unit squares with mass below 1. In 18,092 searches with 5.2 million positions the lowest mass was 1 + 2.00 · 10⁻⁵. This search uses ordinary floating-point numbers. It supports the program and is not part of the proof.

## Credit and scope

The original covering method and checker are by asa.jp. The earlier finite-table refinements are from Joost de Winter's [side-30 and side-41 submission](https://github.com/jlevy/squares/issues/1496). GPT-6.3 Astra (OpenAI) did the new search and the first verification under Joost de Winter's direction. [Changes.md](Changes.md) specifies how to compare the sources and identifies the starting table.

The new mathematical contribution here is the side-40 certificate. Together with [side 41](https://github.com/jlevy/squares/issues/1496) and [asa.jp's theorem from side 42 onward](https://github.com/asa20261224/squares-k2-minus-10) (T-555), it yields $s(k^2-10)=k$ for every integer $k\ge40$. The new proof alone needs neither earlier equality. There is no claim that 40 is the least possible cutoff.
