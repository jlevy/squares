# Auditing the accelerated verifier

Run `python3 -B verify.py --replay best --fast --jobs 4` from the directory above this one. This checks the strongest decimal endpoints and the exact results from scratch. The ledger, mass inequalities, proof dependencies and witness files are unchanged. The change is in how the area checker establishes coverage over positions and orientations.

## Scope of the changes

* [The main driver](../verify.py) forces whole-domain coverage in accelerated mode. It rejects historical counter matching. The separate [continuation](../CONTINUE.md) explicitly assumes a full prior Step 4 replay. A local journal is used only with the explicit `--resume` switch, including the corresponding Windows menu choices. A case filter still selects only the requested counts and their prerequisites.
* [The batch generator](../full_batch.py) runs multiple complete angle trees in one process. It preserves the original rational center-domain callbacks, including the translated windows. The 84 initial bins, trisection rule, and rational directions come from [the original generator](../ref/upstream/geometry.py). Only board-independent parts of a tree are cached in Python. A batch must return a successful exit status and exactly one answer in order for every requested root. When a depth retry is necessary, the results from the unsuccessful batch are discarded.
* [The batch reader](check.cpp) uses one immutable grid per process and resets direction data for each tree. It includes the original [area routines](../smallhigh/speedup/split.cpp), with the original clipping, integer square root, mass arithmetic and triangular tests. If the accelerated search cannot certify a root, it discards that traversal, restores the original angular radii and runs the original subdivision again on the whole root. A missed threshold or a limit is never a certificate. Strip batches use the original traversal directly.
* [The translation proof](TRANSLATIONS.md) explains how [group.h](group.h) evaluates many center boxes using common unit-density intersection areas. Densities need not repeat. Each box has its own mass and its own test. Only input geometry and original cell identifiers persist between roots. [The single-box search](spatial.h) covers the parts unsuited to sharing and any remaining boxes.
* The exact-value programs, line and selector checks, chord inequalities, periodic-join arithmetic and all endpoint implications keep their original code. The underlying [mathematical proof](../PROOFS.md) and [rounding argument](../ref/ARITHMETIC.md) still apply. The measured full replay includes all of these checks required by the strongest table.
* [Mesh-16](MESH.md) factors out a uniform contribution with exact rationals. A tighter upper coordinate suffices because the separate wall proof and central density cover all poses that meet fewer than two bands. Both complete local runs are logged for [strict](../audit-logs/mesh-strict.log) and [polish](../audit-logs/mesh-polish.log). The complete timing logs also include the endpoint and seam inequalities.

## A sharper common polygon

Let the central angle have half-angle parameter \(t=H/(C+E)\). For a true parameter \(u\) in the same angular bin, the input numerator \(m\) and scale \(A=10^7\) satisfy \(|u-t|\le m/(2A)\). Both parameters are nonnegative. Put \(r=\lfloor At\rfloor/A\). For the angle difference \(\delta\), the half-angle identity gives

\[
 |\sin\delta|\le 2|\tan(\delta/2)|
 =\frac{2|u-t|}{1+ut}
 \le \frac{m/A}{1+r\max(0,r-m/(2A))}.
\]

Round the last expression **up** to a multiple of \(1/A\). This is the new \(\epsilon\) in the two inequalities \(|x|+\epsilon |y|\le1/2\) and \(|y|+\epsilon |x|\le1/2\) in the central tile axes. With \(|\cos\delta|\le1\), every tile in the bin contains that polygon. The integer numerator is at least one and at most the old \(m\), so all magnitude bounds for the original clipping code continue to hold. The center restrictions still come from the original full intervals. No angular domain was narrowed.

## One linear cut at four positions

For a fixed inward rectangle and a box of candidate centers, the set of possible displacements is itself a rectangle. `Single::init` takes the extrema of the same four rounded forms used by `short_clip` over this larger set. In units of \(G=2^{30}\), the threshold remains \(G^2/2-4G\). The shortcut requires each displacement component to have magnitude at most \(2G\). It requires three of the four signed inequalities to hold everywhere and the absolute-value term in the fourth to have fixed sign. Otherwise the ordinary vertex routine is used.

The remaining inequality is \(A x+B y\le K\). Its minimum over the displaced rectangle occurs at the lower endpoint in each coordinate whose coefficient is nonnegative, and the upper endpoint otherwise. If the slack at the minimizing corner for the first center is \(z\), translating the center by \((h,k)\) gives slack \(z+Ah+Bk\). Evaluating the four slacks therefore supplies exactly the data for four applications of the original `twice` area formula. The original signed 64-bit range proof applies also to the two intermediate translations, which are corners of the same box. The support error allowance and the inward rounding are unchanged.

For a spatial split, the two vertices on the cut are common to both children. The parent stores both values together on first use. The other two corners were evaluated at the parent. This uses exactly the index rule in [the split-cache note](../smallhigh/speedup/INHERIT.md). A change of angular node disables vertex reuse.

The sums of squared vertex values help decide whether to split an angle or a position first. If one corner sum including the inherited mass is below the target, the angular switch uses a larger width threshold. This affects the order of work only. Every required child must still pass. The original two-triangle tests or individually proved whole cells determine acceptance in the single-box search.

## Reproducible checks

Run these optional commands from the archive root.

```sh
python3 -B audits/full_crosscheck.py
python3 -B audits/accelerated.py
python3 -B audits/translated_controls.py --sanitize
```

The [tree comparison](../audit-logs/full-crosscheck.log) compares 444 complete serializations against the original generator. The [paired run](../audit-logs/paired-roots.log) covers bins 1, 38 and 78 on nine grids or windows. It uses both batch readers on identical input, alternates the order, and measures user plus system CPU of the checker subprocesses. The [per-grid timings](../timings/paired-roots.csv) exclude Python setup and compilation. Four of the nine inputs are from one large four-window grid, which benefits especially from shared shapes. Use the full replay for the total cost.

The [negative controls](../audit-logs/translated_controls.log) repeat a root around a change of direction and then remove every cell meeting a two-by-two square. A tile at its midpoint lies inside the hole. The checker must reject all 12 damaged inputs, including after reverting to the original search. The paired test also presents a deficient final root after two valid ones. Sanitizer runs test for undefined behavior on these examples. They do not constitute a formal verification of the C++ implementation.
