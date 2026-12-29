# Reusing evaluations at a spatial split

The implementation in [split.cpp](split.cpp) starts from [the integer checker](../../smallgrid/speed/integer.cpp), which applies the same geometric argument as the de Winter reference [quick.cpp](../../ref/quick.cpp). The immediate-parent cache described here replaces only the vertex hash table in item 1 of [the optimization notes](../../smallgrid/speed/SPEED.md). The remaining arithmetic and geometric routines stay unchanged. The optional [batch wrapper](batch_split.cpp) reads multiple trees as in [the batch notes](../BATCH.md).

One recursion node checks a centre rectangle, one angle bin and a list of cell indices. Each pending cell receives six signed 32-bit slots unique to this node and cell. A small centre rectangle is one whose two side lengths are at most G/8. The first four slots then receive the same four values that would be computed without a cache, each equal to the integer square root rounded down of the certified mass at one corner. A mass of zero gives value zero. The existing check bounds the integer mass by 5 × 2⁴⁸. Its square root is below 2²⁶, so −1 can mark an uncomputed value. The other two slots start with this mark.

When a small rectangle splits into two centre rectangles, two corners of each child are parent corners and the other two are on the cut. Number the corners by the sum of a horizontal bit (right = 1) and a vertical bit (top = 2). For a cut perpendicular to the horizontal axis use mask 1 and for the other axis use mask 2. In the left or lower child, each corner whose mask bit is clear keeps the corresponding parent coordinate. In the right or upper child, each corner whose mask bit is set keeps the corresponding parent coordinate. The four corners that are kept use the first four slots at their own indices. The remaining corners use slot 4 or 5 in the parent, selected by their position on the cut. Both children share exactly the same integer cut coordinate. Each missing value is computed when first needed. If the first child skips a cell then the second child can still compute its value.

Positions of reused corners agree in both coordinates. The child receives each cell index and its saved values together. A spatial split leaves the direction unchanged. In particular, any nested angular recursion restores the original direction before the next spatial sibling runs. A failure in a descendant returns immediately. Angle changes, root nodes and children of a large box always use mask 0, which suppresses cache reads and updates. Thus every reuse has the same cell index, the same position and the same angular node as a fresh calculation would have.

Each live depth owns a separate list reserved for all cells received at that depth. Child insertions leave the parent's list intact. A descendant can update only two initially marked slots of the immediate parent, never the slots of an older ancestor. The next node at a depth clears its list before filling it again. Batch input clears direction data and counters before processing another root. Each new root starts with mask 0. No prior root can supply a cached value.

## Checks and timing

We compared the new batch-compatible binary in its single-root mode with the previous integer checker on one worker. Compilation used C++17 at optimization level 3, without fast-math. The node count, leaf count, clip count, maximum traversal depth, least accepted lower integer and angular split count agreed exactly on each sampled root. The times below sum the child processes' user and system CPU seconds, excluding compilation and Python input generation, on a shared machine. The sample uses the witnesses available during development. Subsequent improvements may replace some witnesses in the final bundle. The results quantify these runs only.

For each of five complete grid checks we used angle roots 0, 5, 15, 25, 36, 50, 63, 74, 82 and 83 with the saved depths. Each pair of binaries received identical input, in shuffled order. The two programs each counted 1,120,098,656 clip requests.

| Count | Nodes | Prior CPU seconds | Split cache CPU seconds |
|---:|---:|---:|---:|
| 216 | 740,649 | 1.2120 | 1.2161 |
| 258 | 1,205,994 | 2.9956 | 2.4475 |
| 264 | 1,948,279 | 5.8682 | 5.0967 |
| 306 | 1,622,055 | 3.7715 | 3.2716 |
| 313 | 2,189,774 | 5.8388 | 4.8009 |
| Total | 7,706,751 | 19.6861 | 16.8329 |

The split cache reduced CPU time by 14.49% on this sample. For the batch path, seven additional strip checks at 19, 42, 94, 124, 258, 303 and 316 ran with the optimized build and again with undefined-behaviour diagnostics enabled. Each build matched the stored node count, leaf count and least accepted bound on all 1,176 roots.

The supplemental sample used five roots (0, 15, 36, 63 and 83) on each of the full grids at 325 and 402 and three periodic fields used at 330, 349 and 993. The fields at the time of testing were `CQP288000000-7-12w0.022-11400-158-26`, `ES814000000-6-u42-14000-100-27-1500-1` and `CY2500P571999980-6-u43-12700-135-28`. We repeated these 25 comparisons with the order of each pair reversed. Measurements varied across runs. The first set took 8.4286 seconds on the prior build and 8.4555 seconds on the split cache. The second set took 8.4172 and 7.3039 seconds, respectively. Across all 100 paired comparisons including the five-grid sample above, we observed 36.5319 seconds on the prior build and 32.5923 seconds on the split cache, a 10.78% reduction. Each build processed a total of 21,093,681 nodes over these runs. Numerical agreement is a diagnostic. The verification still derives the geometric mass bounds from the rational witnesses.

The SHA-256 digest of the tested `split.cpp` is `e72b7f505fe4449b6e96e420c8db0c3d25263eb5bb59297550b3ef1d4090f274`. The tested `batch_split.cpp` digest is `0e2d78d04133233a1cfb3374c70c2536deadd75891939028a169371a5c28a948`.
