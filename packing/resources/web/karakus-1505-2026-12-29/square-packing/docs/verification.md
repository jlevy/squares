# Verifying the results

[Project overview](../README.md) · [Lean library](lean.md) · [Lean proofs](#lean-proofs) · [External computation](#external-computation) · [Continuous integration](../.github/workflows/verify.yml)

## Proof coverage

Each verification note applies to the claim beside it. Two results in the same paper can rely on different arguments. The [projects guide](projects.md) traces cited results, data and code to their sources.

| Description | What establishes the claim |
| --- | --- |
| **Lean** | Lean proves the full stated claim. For a conditional claim, the note specifies the input. |
| **Lean + computation** | Lean proves a deduction. Separate programs check the required inputs, such as geometric inequalities or finite certificates. |
| **Partial Lean** | Lean proves parts of the argument. A mathematical step still relies on a written argument or remains open. The note identifies that step. |
| **Manuscript** | The proof is given in writing. |
| **Computation** | A standalone calculation or exhaustive check establishes the stated result. |

When a proof invokes a **cited theorem**, the note identifies the source and the step it supplies. For example, the [eight-deletion theorem](../SquarePacking/Finite/EightDeletions.lean#L170) combines local checks at sides 17–21 with [cited results](finite-square-packing.md#eight-deletions-from-a-square-grid) at 16 and from 22 onward.

Check what each program contributes. For [narrow rectangles](#narrow-rectangles), the proof needs three inequalities checked over the reals. The 174 numerical examples illustrate the constructions. Removing those examples leaves the proof intact.

A successful CI run records which checks passed. To see what remains to be justified, read the hypotheses of the Lean theorem alongside its verification note. Independent review is a separate question.

## What the proofs use

The [finite cube results](finite-cube-packing.md) illustrate how the pieces fit together. The 16-cube argument combines a Lean deduction about real packings with a kernel check of 194 incidence patterns and external geometric searches. [Lean statement](../SquarePacking/CubePacking/Sixteen.lean) · [Input-by-input guide](../verification/external/sixteen/README.md#what-lean-proves)

| Example | What Lean proves | Other evidence or inputs |
|---|---|---|
| [Half-integer growth](wasted-space.md#the-cost-of-half-a-unit-in-square-packing) | [Matching lower and upper bounds](../SquarePacking/WastedSpace.lean#L81) with exponent $3/5$, also for any fixed nonzero fractional part | The [three-orientation construction](../SquarePacking/WastedSpace/Orientations.lean#L160) supplies the upper bound in Lean. |
| [Energy on straight lines](wasted-space.md#how-much-tilt-must-a-straight-line-see) | [Exceptional width](../SquarePacking/WastedSpace/SharpWaste.lean#L76) for either direction with unrestricted tile orientations, including the [finite bound for capped inclinations](../SquarePacking/WastedSpace/SharpWaste/LineEnergy.lean#L110) | Lean proves the energy constraint independently of any proposed leading coefficient for waste. |
| [Relative waste near the next integer](wasted-space.md#relative-waste-near-the-next-integer) | [Upper bound](../SquarePacking/WastedSpace/BelowInteger/Upper.lean#L114), [lower bound](../SquarePacking/WastedSpace/BelowInteger/Relative.lean#L26) and [relative asymptotic](../SquarePacking/WastedSpace/BelowInteger/Relative.lean#L43) | Lean proves both directions for $0\le r<1$ with $(1-r)k^{3/7}\to\infty$. The number of orientations may grow. The boundary scale is excluded. |
| [Line energy near the next integer](wasted-space.md#how-much-tilt-must-a-straight-line-see) | [Relative energy](../SquarePacking/WastedSpace/BelowInteger/Sections.lean#L39), [tilt moments](../SquarePacking/WastedSpace/BelowInteger/Moments.lean#L73), [paired paths](../SquarePacking/WastedSpace/BelowInteger/ComparisonPairs.lean#L26) and [shared charges](../SquarePacking/WastedSpace/BelowInteger/Contacts.lean#L26) | The [four span tests](../SquarePacking/WastedSpace/BelowInteger/AllSpans.lean#L28) in Lean give the lower coefficient for every packing in the moving range. |
| [Local agreement of tile angles](wasted-space.md#how-closely-must-nearby-tiles-agree) | [Angular distance](../SquarePacking/WastedSpace/SharpWaste/AngleBranch.lean#L25), [local moments](../SquarePacking/WastedSpace/SharpWaste/LocalAngle.lean#L45) and [exceptional area](../SquarePacking/WastedSpace/SharpWaste/Centers.lean#L50) | Lean bounds the angular diameter without a smallness assumption. The signed estimates require a small center tilt and sufficiently little waste in a larger square. |
| [Rotated phase profiles](wasted-space.md#how-much-can-the-phase-change-along-a-rotated-line) | [Total variation and error from line averages](../SquarePacking/WastedSpace/SharpWaste/RotatedProfiles.lean#L72) in both directions | Lean uses the background phase at tile edges. The [transfer estimate](../SquarePacking/WastedSpace/SharpWaste/AffineTransfer.lean#L27) holds at every height. |
| [Affine approximation on a square and its rows](wasted-space.md#when-does-one-affine-phase-fit-every-row) | [Diagonal test](../SquarePacking/WastedSpace/SharpWaste/DiagonalBound.lean#L51), [unit constant](../SquarePacking/WastedSpace/SharpWaste/ConstantProfile.lean#L97) and [affine error](../SquarePacking/WastedSpace/SharpWaste/AffineEstimate.lean#L28) | Lean proves the [finite result](../SquarePacking/WastedSpace/SharpWaste/PackingAffine.lean#L67) for both tile inclinations and smoothed tilt bands, with a common exceptional set. Closeness of the horizontal phase to a constant on the larger square is a hypothesis. |
| [Tilt bands and moments](wasted-space.md#how-much-area-can-a-tilt-band-occupy) | [Tilt counts](../SquarePacking/WastedSpace/SharpWaste/AllTilts.lean#L22), [smoothed tail](../SquarePacking/WastedSpace/SharpWaste/SmoothedTail.lean#L31) and [moments](../SquarePacking/WastedSpace/SharpWaste/TiltBudget.lean#L61) | Lean proves the upper bound for every positive threshold on a square. The [matching constructions](orientations.md#the-upper-tail) cover a smaller range. |
| [Columns and pairs of rows](wasted-space.md#how-does-the-phase-change-along-a-column) | [Both shifts](../SquarePacking/WastedSpace/SharpWaste/StraightRatio.lean#L22) and [row comparison](../SquarePacking/WastedSpace/SharpWaste/SeparatedPairs.lean#L46) | Lean derives [vertical flatness](../SquarePacking/WastedSpace/SharpWaste/MiddleColumns.lean#L21) for the column estimate and [transport between rows](../SquarePacking/WastedSpace/SharpWaste/SlabData.lean#L24) for the pair estimate. The latter assumes horizontally flat centers in a tilt band, bounded separation at a common abscissa and domination of both marginals by area times a constant. |
| [Moving windows](wasted-space.md#how-long-can-a-phase-fit-persist) | [Propagation](../SquarePacking/WastedSpace/SharpWaste/PackingWindow.lean#L25) and [reset accounting](../SquarePacking/WastedSpace/SharpWaste/PackingRestart.lean#L38) | Lean proves the [local residual estimate](../SquarePacking/WastedSpace/SharpWaste/WindowResidual.lean#L57) and derives the tilt condition from [one anchor section and the hole budget](../SquarePacking/WastedSpace/SharpWaste/WindowTilt.lean#L25). The [comparison field](../SquarePacking/WastedSpace/SharpWaste/ComparisonEnds.lean#L69) satisfies the cap on endpoint costs and vanishes in the exterior buffer. |
| [Selection and comparison](wasted-space.md#how-long-can-a-phase-fit-persist) | [Long windows](../SquarePacking/WastedSpace/SharpWaste/LongScale.lean#L104), [short fits](../SquarePacking/WastedSpace/SharpWaste/EligibleRows.lean#L23), [slope agreement](../SquarePacking/WastedSpace/SharpWaste/SelectedSlope.lean#L32) and [selected pieces](../SquarePacking/WastedSpace/SharpWaste/SelectedCount.lean#L51) | Lean bounds exclusions, trims and [local comparison errors](../SquarePacking/WastedSpace/SharpWaste/ComparisonCost.lean#L51) for a weight supported inside the window. |
| [Staggered rows and long contacts](wasted-space.md#how-can-both-directions-share-the-same-waste) | [Disjoint slabs](../SquarePacking/WastedSpace/SharpWaste/Charging/WindowSlabs.lean#L29) and [finite bound for both directions](../SquarePacking/WastedSpace/SharpWaste/Charging/Accuracy.lean#L56) | Lean verifies the [gap geometry](../SquarePacking/WastedSpace/SharpWaste/Charging/GapFamily.lean#L77) and [exclusion of used contacts](../SquarePacking/WastedSpace/SharpWaste/Charging/GapExclusion.lean#L77). The [endpoint estimates](../SquarePacking/WastedSpace/SharpWaste/Charging/Endpoint.lean#L36) and [contact assignments](../SquarePacking/WastedSpace/SharpWaste/Charging/Assigned.lean#L53) supply the row data. |
| [Common variation budget](wasted-space.md#how-can-both-directions-share-the-same-waste) | [Full interval estimate](../SquarePacking/WastedSpace/SharpWaste/Charging/CommonCharge.lean#L56) and [six normalized terms](../SquarePacking/WastedSpace/SharpWaste/Charging/SixTerms.lean#L24) | Lean proves the unweighted bound for [selected families](../SquarePacking/WastedSpace/SharpWaste/Charging/Stage.lean#L24) with disjoint interiors in each direction, scaled anchor and waste bounds, width control and distinct restart entries. The [limit](../SquarePacking/WastedSpace/SharpWaste/Charging/Limit.lean#L40) assumes bounded normalized waste. |
| [Signed returns and the sharp coefficient](wasted-space.md#where-does-the-sharp-coefficient-come-from) | [Energy](../SquarePacking/WastedSpace/SharpWaste/Spans/EnergyBudget.lean#L38), [return](../SquarePacking/WastedSpace/SharpWaste/Spans/JumpBudget.lean#L34), [uniform error](../SquarePacking/WastedSpace/SharpWaste/Spans/ScaleLimit.lean#L29) and [four span tests](../SquarePacking/WastedSpace/SharpWaste/Spans/AllSpans.lean#L83) | **Lean** · [Both asymptotics for fixed $0<r<1$](../SquarePacking/WastedSpace.lean#L105), [half-integer limit](../SquarePacking/WastedSpace.lean#L136) and [numerical enclosure](../SquarePacking/WastedSpace/SharpWaste/Spans/Minimum.lean#L75). The coefficient is explicit. The proof gives no numerical cutoff. |
| [Uniform waste and all limiting values](wasted-space.md#one-formula-across-the-row) | [Closed row](../SquarePacking/WastedSpace/Row.lean#L20), [moving fraction](../SquarePacking/WastedSpace/Row.lean#L29) and [range of limits](../SquarePacking/WastedSpace/Row.lean#L79) | Lean combines the [interval estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/AllSpans.lean#L89) with the [lower bound for every packing that gains a tile](../SquarePacking/WastedSpace/Row/Uniform.lean#L21). The error is additive and uniform for $0\le r\le1$. Both unrestricted packings and [at most four orientations](../SquarePacking/WastedSpace/Row.lean#L87) realize every limit in $[0,2A]$. |
| [Critical scale above an integer](wasted-space.md#just-above-an-integer) | [Upper bound](../SquarePacking/WastedSpace/Transition.lean#L26), [slit estimate](../SquarePacking/WastedSpace/Transition/ClearedSlits.lean#L22), [angular estimate](../SquarePacking/WastedSpace/Transition/AngularBoard.lean#L57) and [common selection](../SquarePacking/WastedSpace/Transition/GeometricSelection.lean#L95) | Lean proves [both limits](../SquarePacking/WastedSpace/Transition.lean#L70) when $r\ge0$ and $rk^{2/5}\to c<\infty$, including $c=A$. The [grid count is exact](../SquarePacking/WastedSpace/Transition.lean#L91) eventually for $c<A$. |
| [Every tile count and the largest jump](adding-squares.md#one-formula-for-every-count) | [Uniform side limits](../SquarePacking/WastedSpace/Row.lean#L39) and [strict comparison](../SquarePacking/WastedSpace/Row.lean#L54) | Lean proves the [lower bound at the optimal side](../SquarePacking/WastedSpace/Row/Inverse.lean#L58), the four-orientation upper bound and the [uniform estimate on later jumps](../SquarePacking/WastedSpace/Row.lean#L48). The additive formula covers both models. The jump comparison is stated for unrestricted packings. |
| [Relative side correction](adding-squares.md#relative-error-near-the-next-grid) | [Trial sides](../SquarePacking/WastedSpace/BelowInteger/Bracket.lean#L30), [inversion](../SquarePacking/WastedSpace/BelowInteger/Side.lean#L26) and [deletion formula](../SquarePacking/WastedSpace/BelowInteger/Deletions.lean#L26) | Lean proves the unrestricted result for $\sqrt n=k+a$, $0<a<1$ and $(1-a)k^{3/7}\to\infty$. For $n=j^2-m$ the conditions are $1\le m\le 2j-2$ and $m/j^{4/7}\to\infty$. |
| [Starting grids for linear additions](adding-squares.md#the-starting-grid-for-linear-additions) | [Side correction](../SquarePacking/WastedSpace/Row.lean#L60), [least grid](../SquarePacking/WastedSpace/Row.lean#L67) and [leading constant](../SquarePacking/WastedSpace/Row.lean#L73) | For $0<\alpha<2$ Lean handles the floor and the strict inequality at every subsequent grid. The coefficient is for unrestricted packings. No external inputs. |
| [Sublinear extra counts](adding-squares.md#the-sharp-coefficient-for-sublinear-counts) | [Diverging scaled shift](../SquarePacking/WastedSpace/Transition.lean#L115), [gap above the area side](../SquarePacking/WastedSpace/Transition.lean#L127) and [increase above the grid](../SquarePacking/WastedSpace/Transition.lean#L138) | Lean bounds the [fraction of unwrapped lines](../SquarePacking/WastedSpace/Transition/FullFraction.lean#L22) and [inverts the waste estimate](../SquarePacking/WastedSpace/Transition/Sublinear.lean#L85) for positive $m=o(k)$, both without restrictions and with at most four orientations. |
| [First extra square](adding-squares.md#the-first-extra-square) | [Uniform grid interval](../SquarePacking/WastedSpace/Transition.lean#L80) and [sharp leading coefficient](../SquarePacking/WastedSpace/Transition.lean#L102) | Lean combines [stability](../SquarePacking/WastedSpace/Transition/Stability.lean#L33) with the [off-slit obstruction](../SquarePacking/WastedSpace/TiltScales/OffSlit.lean#L94) and the [four-orientation upper bound](../SquarePacking/WastedSpace/FourAngles/FirstExtra.lean#L44). No external inputs. |
| [Several extra squares](adding-squares.md#adding-several-squares) | Both bounds of order $k^{-2/5}+m/k$ for $1\le m\le k$ | The [upper bound](../SquarePacking/WastedSpace/OrientationThreshold.lean#L179) uses at most three orientations. [Lower bound in Lean](../SquarePacking/WastedSpace/GridThreshold.lean#L46) · [Paper](../papers/one-more-square-above-a-grid.pdf#page=10) |
| [Uniform additive gap](adding-squares.md#the-uniform-additive-gap) and [one common tilt](adding-squares.md#one-tilt-for-all-large-grids) | Waste just above an integer, both additive gaps, fixed-fraction waste, explicit common angle, cutoff orders and the [parallel-stack lower bound](adding-squares.md#the-limit-of-parallel-stacks) | No external inputs. The [calculator](../verification/external/orientations/README.md#one-common-tilt) evaluates rational examples. |
| [Grid deficiency](grid-deficiency.md) | [Left limit and lower bound](../SquarePacking/Deficiency.lean), [sharp order of $c^\ast(k)$](../SquarePacking/Deficiency/Asymptotics.lean#L33), two-square join and [closed interval of limit points](../SquarePacking/Deficiency/Asymptotics.lean#L58) | The [four-orientation construction](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78) bounds the deletion cost and the normalized sequence in Lean. No external inputs. |
| [Limiting grid deficiency](grid-deficiency.md#the-limiting-grid-deficiency) | Sharp one-sided bounds for the normalized grid and deletion thresholds, eventual failure at coefficient $21$ | [No external inputs for these bounds](#the-limiting-grid-deficiency). The exact limits, mean gap, consecutive ratio and eventual success at $22$ use Hosono’s Theorem 2. |
| [Fixed deletion thresholds](grid-deficiency.md#fixed-deletion-thresholds) | The inverse law, last failure, monotonicity, $K(d+2)>K(d)$ and the general translation rule | [Superadditivity, sharpness and finite bounds](#fixed-deletion-thresholds) use different subsets of the corner, column, packing and small-grid inputs. |
| [General results on fixed deletions](grid-deficiency.md#growth-and-limits-of-the-starting-side) | Growth order, both endpoint identities, convergence equivalence, interval of limit points, large gaps and sparse relative jumps | [Fully in Lean](#fixed-deletion-thresholds) using the ordinary join and the order of $c^\ast(k)$. No external inputs. |
| [Earlier lower bounds](grid-deficiency.md#earlier-lower-bounds) and [signed blocks](grid-deficiency.md#upper-coefficient) | Integer path argument, split contacts, four-wall optimization and signed-block identities | [Recurrence and rational block tests](#deficiency-coefficients). The geometric reductions for the earlier estimates and the proposed upper error term remain manuscript arguments. |
| [Effective deficiency](grid-deficiency.md#an-explicit-deletion-bound-for-every-grid) | Change of projection radius, summation over successive perimeter levels, extension from the initial scale and conversion to a floor | [Exact scalar checks](#effective-deficiency), the cited eight-deletion theorem and the paper’s geometric and analytic reductions. |
| [Twelve steps](grid-deficiency.md#twelve-steps-and-a-reusable-corner) | Removing one tile, restoring the notch, joining and overlapping boards, the sharp envelope gap and the bounds starting at 12, 17, 20 and 22 steps | [Two geometric tests and four rational packings](#twelve-steps) supply the interval inputs. The linear bound from side 21 also uses the 465-tile packing. |
| [Tilted rows](adding-squares.md#tilted-rows-below-three-fifths) | Strip geometry, quarter turn, induction from one period, averaging, strict side and two-orientation waste from explicit inputs. | [Integer recipes, exact layouts and real arithmetic](#tilted-rows) supply the finite periods, the corner at 46, the small boards and the width estimates. |
| [Number of orientations](orientations.md#part-i-how-many-orientations-are-necessary) | Waste orders away from integers, two orientations on both sides of an integer, [exact optima and exceptions to two inclinations](orientations.md#noninteger-optima), [fixed angle lists](orientations.md#a-fixed-set-of-angles), [prescribed deletions](orientations.md#deleting-tiles-from-the-grid), [strict compression](orientations.md#strict-compression), [extra tiles](orientations.md#adding-tiles-to-a-grid) and the [explicit signed margin](adding-squares.md#the-explicit-tile-margin) | The [summed estimate](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L116) requires both slit width and maximum inclination at most $10^{-12}$. [Independent checks](#orientations-and-tilt) test block geometry, signed margins and compression constructions. |
| [Three-orientation upper coefficient](orientations.md#how-close-can-three-orientations-get) | [Explicit construction](../SquarePacking/WastedSpace/ThreeAngles/Upper.lean#L22), [exact factor](../SquarePacking/WastedSpace/ThreeAngles/Coefficient.lean#L21) and [upper limit](../SquarePacking/WastedSpace/ThreeAngles/Limit.lean#L33) | **Lean** · The [comparison with unrestricted waste](../SquarePacking/WastedSpace/ThreeAngles.lean#L22) uses the sharp lower bound for fixed $0<r<1$ and gives no effective cutoff. |
| [Three inclinations at the sharp coefficient](orientations.md#three-tilt-limits) | [Equality in both directions](wasted-space.md#equality-with-three-orientations) and [simultaneous estimates for the six terms](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Charges.lean#L66) | **Lean** · [Necessary condition](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/HighTilt.lean#L26) for approaching the sharp coefficient at fixed fractional part. The [strict gap](orientations.md#three-orientation-gap) rules out such a sequence. |
| [Principal intervals](orientations.md#principal-intervals) | [From variation to a single interval](wasted-space.md#how-a-single-interval-emerges) on typical rows and columns | **Lean** · [Length, mean-square error and energy concentration](../SquarePacking/WastedSpace/SharpWaste/Typical/Intervals.lean#L103) for actual tile inclinations and the smoothed field, under the same near-equality hypothesis. The [same windows](../SquarePacking/WastedSpace/SharpWaste/Gap/Shared.lean#L26) give the six near-equality bounds and detect the high inclination along paths, with separate bounds on [exceptional area and label width](../SquarePacking/WastedSpace/SharpWaste/Gap/Data.lean#L27). The [two sample lines](../SquarePacking/WastedSpace/SharpWaste/Gap/CutChoice.lean#L37) have four units of clearance from high tiles and little high material in wider strips. |
| [Two high intervals](orientations.md#high-intervals) | [Signed shift](../SquarePacking/WastedSpace/SharpWaste/Gap/Clocks.lean#L55) and [short widths](../SquarePacking/WastedSpace/SharpWaste/Gap/ShortSpans.lean#L70) | **Lean** · [Both principal bands](../SquarePacking/WastedSpace/SharpWaste/Gap/PrincipalRuns.lean#L25) on the same near-sharp packing, including [a prescribed step](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshRuns.lean#L34) and [integral errors](../SquarePacking/WastedSpace/SharpWaste/Gap/RunError.lean#L46). [All four finite difference bounds](../SquarePacking/WastedSpace/SharpWaste/Gap/RestartRuns.lean#L48) give local variation bounds [along paths](../SquarePacking/WastedSpace/SharpWaste/Gap/LongBounds.lean#L62) and [across paths](../SquarePacking/WastedSpace/SharpWaste/Gap/RestartLocal.lean#L30). [Projected cells](../SquarePacking/WastedSpace/SharpWaste/Gap/LowProjection.lean#L102) have a low-variation bound. |
| [Sampling a band](orientations.md#high-intervals) | [Common displacement](../SquarePacking/WastedSpace/SharpWaste/Gap/SampleRuns.lean#L30) and [missing blocks](../SquarePacking/WastedSpace/SharpWaste/Gap/MissingBlocks.lean#L58) | **Lean** · [On a near-sharp packing](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledBoards.lean#L24) one grid controls failed observations, short starts and [gains and losses in flow coordinates](../SquarePacking/WastedSpace/SharpWaste/Gap/ChainVariation.lean#L48). [The occupation estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/HistorySequence.lean#L24) covers ordinary steps, changes to the first leaf of each block and [running unions on growth blocks](../SquarePacking/WastedSpace/SharpWaste/Gap/ExpansionBudget.lean#L30). |
| [Phase between observations](orientations.md#high-intervals) | [Phase along paths](../SquarePacking/WastedSpace/SharpWaste/Gap/FlightFamily.lean#L48) and [mean variation](../SquarePacking/WastedSpace/SharpWaste/Gap/TurnBudget.lean#L28) | **Lean** · [Phase prediction on growth blocks](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshTurns.lean#L60) for paths passing the span tests. [The same grid](../SquarePacking/WastedSpace/SharpWaste/Gap/PhaseSample.lean#L29) controls off endpoints and missing strips. Lean [constructs the cover](../SquarePacking/WastedSpace/SharpWaste/Gap/GridPaths.lean#L52), [bounds the width lost at walls and the cut](../SquarePacking/WastedSpace/SharpWaste/Gap/GridTrim.lean#L72) and [sums the clipped inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/GridBalance.lean#L48) for any measurable subsets of the trimmed anchors. [Surviving and returning windows](../SquarePacking/WastedSpace/SharpWaste/Gap/OrdinaryPrice.lean#L138) satisfy a joint cubic variation bound on ordinary blocks, including resets, under explicit scale and error hypotheses. |
| [Returns and missing observations](orientations.md#high-intervals) | [Swept integral on the sampled grid](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledSwept.lean#L39) | **Lean** · Under the stated sampling, strip and mesh bounds, the swept integral is at most $C b^3L^{4/5}$ with $C$ independent of the mesh. The [balance](../SquarePacking/WastedSpace/SharpWaste/Gap/SweptBalance.lean#L51) isolates initial readings at resets and gaps. [Return rectangles](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceReturns.lean#L43) and [transport across gaps](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossReturns.lean#L36) cover all of them. |
| [Local waste](orientations.md#local-waste) | [Retained charges](../SquarePacking/WastedSpace/SharpWaste/Gap/ReservedCharge.lean#L28) and [physical measures](../SquarePacking/WastedSpace/SharpWaste/Gap/CommonReserve.lean#L53) on the same windows | **Lean** · [Finite local inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/LocalWaste.lean#L68) and [relative bound for regions covered by boxes](../SquarePacking/WastedSpace/SharpWaste/Gap/Observation.lean#L59) assuming small profile deviations, variation defects and projected low costs. The [return tests](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceChoice.lean#L27) supply the geometric estimates on the chosen mesh. |
| [Low tilt on bands](orientations.md#low-tilt-bands) | [Band derivative](../SquarePacking/WastedSpace/SharpWaste/Gap/WholeBand.lean#L22) | **Lean** · Uniform over all band locations and both axes for near-sharp packings with at most three orientations. |
| [Full slope on thin strips](orientations.md#full-slope-strips) | [Common selection](../SquarePacking/WastedSpace/SharpWaste/Gap/StripRuns.lean#L48) and [strip estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/StripTolerance.lean#L22) | **Lean** · Uniform over thin unions on the selected outward span, with a fixed buffer factor. |
| [Clean rectangles and curved ends](orientations.md#clean-rectangles) | [Corner inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/CleanRectangle.lean#L24), [area bound](../SquarePacking/WastedSpace/SharpWaste/Gap/PatchFamily.lean#L46) and [trace bound](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnBoxes.lean#L21) | **Lean** · Finite estimates under explicit area, flatness, margin and overlap conditions. The [conversion to mean pair distances](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceCover.lean#L26) allows separate fitted phases in different rectangles. For all three return families, Lean constructs [the rectangles](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceSpacing.lean#L108) and bounds [the area where high occupancy fails](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceHigh.lean#L37). The [common path test](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceChoice.lean#L27) supplies the labels for flatness and the [local waste estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceWaste.lean#L47) from global bounds. |
| [Newly high windows](orientations.md#high-intervals) | [Full pair means at advancing ends](../SquarePacking/WastedSpace/SharpWaste/Gap/EndTraces.lean#L72) | **Lean** · On the same sampling hypotheses, the summed integral in final coordinates is at most $(7+1024S_0)b^3L^{4/5}$ for whole blocks ending before the last observation. [Transport to the original windows](../SquarePacking/WastedSpace/SharpWaste/Gap/EndPrediction.lean#L65) gives a cubic bound plus $4\pi$ times the integrated error in high turns. |
| [First entry on growth blocks](orientations.md#high-intervals) | [Prediction error](../SquarePacking/WastedSpace/SharpWaste/Gap/EntryPrice.lean#L38), [newly occupied width](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshDelay.lean#L36) and [total tested width](../SquarePacking/WastedSpace/SharpWaste/Gap/TestedWidth.lean#L56) | **Lean** · Under the finite sampling bounds, the integrated error in high turns is at most $(1+180S_0)b^3L^{4/5}$. The tested starts on regular growth blocks have total width at most $C(a,S_0)b L^{4/5}$. |
| [Retained windows](orientations.md#high-intervals) | [Regular blocks](../SquarePacking/WastedSpace/SharpWaste/Gap/RegularBlocks.lean#L53), [exclusion losses](../SquarePacking/WastedSpace/SharpWaste/Gap/TestLoss.lean#L33) and [lower bound](../SquarePacking/WastedSpace/SharpWaste/Gap/TestTotal.lean#L103) | **Lean** · At least $S_0 L^{4/5}/64$ of tested width survives on the same mesh. The [finite contradiction](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshConflict.lean#L40) applies for small $b$. |
| [Three-orientation gap](orientations.md#three-orientation-gap) | [Exclusion of sharp sequences](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L29), [strict gap](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L143), [tile gain](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L147) and [outside counts](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L151) | **Lean** · For each fixed $0<r<1$ a fourth orientation gains $\Theta_r(L^{3/5})$ tiles. The relative gap is positive. |
| [Tilt counts and limiting profiles](orientations.md#part-ii-how-many-tiles-must-tilt-and-by-how-much) | Counts with [two or three orientations](orientations.md#counts-with-two-or-three-orientations), required scales [away from integers](orientations.md#how-many-tiles-must-turn), [above a grid](orientations.md#tilted-tiles-above-a-grid) and [under compression](orientations.md#four-simultaneous-tilt-counts), the [fourth inclination](orientations.md#when-a-fourth-inclination-is-necessary), [matching constructions](orientations.md#constructing-the-populations), [simultaneous sharp thresholds](orientations.md#sharp-counts-at-several-thresholds) and the [square-root criterion](orientations.md#prescribing-the-limiting-counts) | The [Lean proofs](orientations.md#verification) include both directions of the profile criterion. No external computation is required. |
| [Covering measures](covering-measures.md) | [Fractional duality and attainment of the cover minimum](../SquarePacking/Covering/Duality.lean), [strict compression](../SquarePacking/Covering/Transfer.lean), [line estimates](../SquarePacking/Covering/Certificate.lean) and [lower bounds on list length](../SquarePacking/Covering/Obstruction.lean) | [Exact examples](../verification/external/covering/README.md) illustrate the bounds. The proofs are independent of the script. |
| [Common orientation lists](covering-measures.md#how-many-angles-must-a-common-list-contain) | [List construction and count](../SquarePacking/Covering/Sparse/Angles.lean), [discrete circle estimate](../SquarePacking/Covering/Sparse/Discrepancy.lean#L42), [band decay](../SquarePacking/Covering/Sparse/Bands.lean#L70) and [matching order](../SquarePacking/Covering/Sparse.lean#L48) assuming the finite-set weighted estimates | **Partial Lean.** The [analytic input](../SquarePacking/Covering/Sparse/Bounded.lean#L24) is proved in the paper. See [scope](#covering-measures). |
| [Bounded savings](covering-measures.md#bounded-savings) | Interior excess, four corner grids, the circle estimate, the phase identity and the deduction from [weighted band estimates](../SquarePacking/Covering/Bounded.lean#L31) | **Partial Lean proof.** The [paper](../papers/bounded-savings-for-square-covering-measures.pdf) proves the analytic estimates for the interval of tilts. See [scope](#covering-measures). |
| [Restricted angles and localization](covering-measures.md#restricted-angles) | [Sharp lower examples and counterexample](../SquarePacking/Covering/Restricted/Strips.lean), [arc excess](../SquarePacking/Covering/Restricted/Arcs.lean) and the deductions from the weighted estimates | **Partial Lean** for the [upper bounds](../SquarePacking/Covering/Restricted/Bounded.lean) and [location of line mass](../SquarePacking/Covering/Sparse/Localization.lean). The lower examples are fully proved. |
| [Directional selectors](covering-measures.md#directional-selectors) | [Reduction by fractional duality](../SquarePacking/Covering/Restricted/Selectors.lean#L98) for a finite measure on selectors | The [power bound](../SquarePacking/Covering/Restricted/Selectors.lean#L151) uses the restricted-angle estimates. Section 21 of the paper chooses the exponent. |
| [Wall construction](covering-measures.md#a-profile-along-one-wall) | [Row identity, greedy schedule, load, height and loss](../SquarePacking/Covering/Wall.lean) in the one-dimensional model | Section 8 of the [paper](../papers/bounded-savings-for-square-covering-measures.pdf) realizes the profile by tiles in the half-plane. |
| [Sharp $25/4$ minimum](wasted-space.md#how-little-can-half-a-unit-cost) | Patch masses, triangle interpolation, wall chords, rectangle bounds, sharpness and the signed shift estimate | Planar Brunn–Minkowski and [the finite and periodic checks](#finite-squares-and-half-integer-rectangles). |
| [Three-term bound](finite-square-packing.md#a-three-term-lower-bound) | Perimeter estimate, reduction to 423 cases, side bound and comparison of suprema | **Partial Lean + computation** · [Geometric inputs, one extended cover and T-180 coefficients](#three-term-bound) |
| [Tapered interpolation](finite-square-packing.md#tapered-interpolation) | Comparison of the two families, band selection, strict updates, affine bound and area intervals | **Partial Lean** · [Base covers, geometric hypotheses and finite checks](#tapered-interpolation) |
| [Five-unit bound](finite-square-packing.md#five-units-above-the-area-bound) | Weighted integral estimates, scalar contradictions, finite and uniform deductions, grid threshold | **Partial Lean + computation** · [Flux, layers, rational tests and cited inputs](#five-units-above-the-area-bound) |
| [Growing correction](finite-square-packing.md#a-growing-area-correction) | Moving cuts, large-waste comparison, inversion, crossover, profile ceilings | **Partial Lean + computation** · [Chord and Fourier estimates, exact checks](#a-growing-area-correction) |
| [43 and 58 squares](finite-square-packing.md#lower-bounds-for-43-and-58-squares) | Strict enlargement with a small rotation, line and selector counting, both budget contradictions | [Two geometric replays per board](#lower-bounds-for-43-and-58-squares) and a comparison with the Lean data |
| [Six deletions](finite-square-packing.md#six-deletions-from-a-square-grid) | Strict enlargement, local symmetries, signed trapezoids, finite selector directions, probe limits, the rectangle construction and the square and cube deductions | [Array checks, exact real inequalities and board replays](#six-deletions). The cube transfer adds the half-strip check. Sides 5–8 use [weighted planes](#weighted-planes). |
| [Seven deletions](finite-square-packing.md#seven-deletions-from-a-square-grid) | Tagged measures, boundary ownership, the strict projection endpoint, compensation and the eight deductions | [Eight finite calculations and real inequalities](#seven-deletions) for interval credits and the local alternatives. The [combined range](../SquarePacking/Finite/SevenDeletions.lean#L77) uses [cited cases from side 15](grid-deficiency.md#guarantees-for-larger-grids). |
| [Eight deletions](finite-square-packing.md#eight-deletions-from-a-square-grid) | Directional selectors, point credits, area and line charges, disjoint counting and the exact intervals at sides 17–21 | [Mass checks, single-tile checks and written rounding estimates](#eight-deletions). The combined range cites results at 16 and from 22 onward. |
| [Grid comparison](wasted-space.md#when-can-a-packing-beat-the-grid) | Exact interval for waste at most five and grid optimality through $x^2=k^2+6$ | [Finite and cited inputs](#five-units-above-the-area-bound) through $k=20$, then the uniform five-unit argument from $k=610$ |
| [Narrow rectangles](square-packing.md#narrow-rectangles) | Both constructions, the unique minimizing slope, the exact height test, the strict width test and the open capacity formula | [Three one-tile inequalities](#narrow-rectangles) for the lower bound. The paper treats uniqueness of the full packing. |
| [Göbel packings](square-packing.md#local-optimality-of-staircase-packings) | Local obstruction with layers, rigidity, counts and continuity | [Construction, incidence and motion checks](../verification/external/planar/goebel.py) |
| [Smaller Göbel packings](goebel-packings.md) | Assembly for 1,309, strict improvement from side 100, standard-strip extensions, the common cutoffs from the finite comparisons and the half-unit saving | [Rational packings and finite comparisons](#smaller-göbel-packings) below side 100 |
| [Changing the outer layer](goebel-packings.md#changing-the-outer-layer) | [Construction for 668](../SquarePacking/Finite/Goebel/Ring.lean#L43), local inequalities and exceptional corners | **Partial Lean** for the [672 upper bound](../SquarePacking/Finite/Goebel/Ring.lean#L115). The paper supplies the [mark cover and area estimates](#changing-the-outer-layer). |
| [One extra tile from grid size 42](adding-squares.md#one-extra-tile-below-the-half-unit-threshold) | [Upright borders](../SquarePacking/Finite/Goebel/Upper.lean#L176) preserve the two orientations and the side increment | [Exact packing of 1,765 squares](../verification/external/goebel/README.md#one-extra-square) |
| [Bounds for every tile count](goebel-packings.md#bounds-for-every-tile-count) | Two and three orientations, the strict half-unit bound from 10,000, the grid corollary and sharpness of both powers | No external inputs |
| [Half-unit bound from 1,948](goebel-packings.md#less-than-half-a-unit-above-the-area-bound) | [Grids, upright extensions and the infinite tail](../SquarePacking/Finite/Goebel/HalfUnit.lean#L31) | [150 layouts and coverage of 1,948 through 9,999](../verification/external/goebel/half-unit/README.md) |
| [Upright squares and diamonds](orientations.md#upright-squares-and-diamonds) | Waste and side comparisons given the geometric estimates | The [working manuscript](../papers/upright-squares-and-diamonds.pdf) derives the fractional-part, patch and transition bounds. |
| [Original corner score](square-packing.md#minimum-side-lengths-from-the-strip-measure) | Arbitrarily small parameters, the cap integral and the strict score comparison | [Support geometry and both shrinkings](../verification/external/planar/contact.py) |
| [Slicing appendix](../SquarePacking/WastedSpace/Slicing.lean) | Six-direction variation, angular energy, the periodic detector and the $25/4$ bound for $k\ge12750$ | [Pair estimates and third-body exclusion](#planar-geometry) |
| [Two-face transfer](../SquarePacking/CubePacking/Transfer.lean) | The orientation check implies the finite deletion bound and the real-side waste comparison. The cap estimate is analytic. | [Exact integer check](../verification/external/two-face/README.md) |
| [Six-face transfer](../SquarePacking/CubePacking/SixFace.lean) | Each accepted tree implies the corresponding wall estimate and deletion bound. | [Two rational checks](../verification/external/six-face/README.md) |
| [Cubic lower limit](cubic-asymptotics.md#a-lower-bound-from-the-planar-coefficient) | The [planar lower bound](../SquarePacking/Deficiency/WallSequence.lean#L66) gives $\liminf D_3(k)/k^{3/8}\ge (39/28)C_\ast$. | [One-plane tree](#finite-transfers-from-the-plane) only |
| [Nine cubic deletions](cubic-asymptotics.md#nine-ten-and-eleven-deletions-from-a-cubic-grid) | [Exact interval](../SquarePacking/CubePacking/NineDeletions.lean#L26) from $k^3-9$ through $k^3$ for $k\ge11$ | [Seven planar deletions](#seven-deletions), cited results from 15 and the [half-strip tree](#finite-transfers-from-the-plane) |
| [Ten cubic deletions](cubic-asymptotics.md#nine-ten-and-eleven-deletions-from-a-cubic-grid) | [Exact interval](../SquarePacking/CubePacking/TenDeletions.lean#L39) from $k^3-10$ through $k^3$ for $k\ge16$ | [Eight planar deletions](#eight-deletions), the cited cases and the [half-strip tree](#finite-transfers-from-the-plane) |
| [Eleven cubic deletions](cubic-asymptotics.md#nine-ten-and-eleven-deletions-from-a-cubic-grid) | [Exact interval](../SquarePacking/CubePacking/ElevenDeletions.lean#L23) from $k^3-11$ through $k^3$ for $k\ge32$ | [asa.jp’s nine-deletion theorem](#grid-deficiency-tables) and the [half-strip tree](#finite-transfers-from-the-plane) |
| [22 cubes](finite-cube-packing.md#why-22-cubes-need-side-three) | Exact minimum side three via the [21-point argument](../SquarePacking/Piercing/Finite.lean) | None |
| [19 cubes](finite-cube-packing.md#why-19-cubes-need-side-three) | The orientation cover implies the [42-mark budget](../SquarePacking/CubePacking/SideThree/Weight.lean) and the minimum side. | [Orientation subdivision](../verification/external/side-three-covers/README.md) |
| [Small cube counts](finite-cube-packing.md#small-counts-and-the-first-cube-beyond-a-grid) | Exact sides for 2–10 cubes and lower bounds for 12, 28 and 65 | Lean checks both the [two-layer packing and the lower bounds](../SquarePacking/CubePacking/SmallCounts.lean). |
| [Piercing and unavoidable sets](unavoidable-sets.md) | The jump from 8 to 11, larger grid bounds, packing transfers and the finite and periodic characterizations of density | The [side-two centre theorem through dimension seven](../SquarePacking/Piercing/Center.lean#L28) uses two external cover checks. |
| [Fractional piercing at side three](unavoidable-sets.md#fractional-piercing-at-side-three) | Both lower bounds, including the moving cubes and all boundary incidences, and left continuity for $L>\sqrt d$ | Only the upper bound of 18 uses the [42-mark orientation check](#fractional-piercing-at-side-three). |
| [Twenty ordinary marks](unavoidable-sets.md#twenty-marks-at-side-three) | Both minima equal 20. Lean handles the slab and layout reduction, escape, inscribed sets, chords and regional coverage from five checked inputs. | [Real inequalities, cell incidences, centre and orientation searches](../verification/external/twenty-marks/README.md#what-lean-proves) |
| [Planar piercing](piercing-density.md#piercing-unit-squares-in-the-plane) | $\rho_2=2/\sqrt3$, the integer-side interior limit, finite bounds, [periodic uniqueness](../SquarePacking/Piercing/Planar.lean#L59) and [optimal disk densities](../SquarePacking/Piercing/Planar/Disk/Annuli.lean) | Lean constructs the [periodic faces](../SquarePacking/Piercing/Planar.lean#L24), proves the induced Euler inequality and verifies the triangle estimates. No external calculations are needed. |
| [Twenty squares from 114 cubes](finite-cube-packing.md#twenty-squares-from-114-cubes) | Physical section areas, square directions, affine supports, the one-cube deduction and the common plane | [Real inequalities and two replays](#square-containing-sections). The external [20-square result](https://squaremath.org/cases/20.html) gives side five from 114 cubes. The [21-square result](https://squaremath.org/cases/21.html) suffices from [115](../SquarePacking/CubePacking/SquareSections.lean#L71). [Planar area](../SquarePacking/CubePacking/SquareSections.lean#L65) suffices from 117. |
| [Weighted planes at sides 4–8](finite-cube-packing.md#weighted-parallel-planes) | A rational cover for a given side implies its entire interval of exact minimum sides | The [external C++ verifier](../verification/external/weighted-planes/README.md) checks the five finite covers. These results are computer-assisted. |
| [Two hypercubes through dimension seven](hypercube-packing.md#two-cubes-through-dimension-seven) | Two finite covers imply the centre theorem and $s_d(n)=2$ for $1\le d\le7$ and $2\le n\le 2^d$ | [Two C++ programs](../verification/external/dimension-seven/README.md) check the allocation and simplex covers. The [uniform bound in all dimensions](../SquarePacking/HypercubePacking/CommonBall.lean#L156) needs neither input. |
| [17 cubes](../verification/external/side-three/proof.md#scope-of-verification) | Motion and cross-edge deductions, vertex interpolation, counting, resolution and the interval $17\le n\le27$ under the local checks | [Subdivisions](../verification/external/side-three-covers/README.md), [oblique coefficients](../verification/external/oblique/README.md), [real inequalities, incidence and orientation tests](../verification/external/side-three/README.md#continuous-reductions) |
| [16 cubes](finite-cube-packing.md#sixteen-cubes-and-the-common-face) | Translation, mark budgets, owner maps, common face, 194 patterns, curve and rectangle contradictions, the [interval through 27](../SquarePacking/CubePacking/Sixteen.lean#L49) and the eleven-deletion bound under the normalized checks | Proposed proof using [shared side-three checks](../verification/external/side-three/README.md#continuous-reductions), [ownership and assignment reductions](../verification/external/sixteen/README.md#from-a-separated-packing-to-the-owner-maps), [point comparisons and interval searches](../verification/external/sixteen/README.md#local-point-lists) |
| [Cubic waste](cubic-asymptotics.md#wasted-volume-at-real-side-lengths) | Upper bound with exponent $3/2$ at every real side $L\ge1$ | The matching lower estimate uses a boundary phase inequality still assumed in Lean. |
| [Cubic deficiency](cubic-asymptotics.md#the-shell-construction-and-strict-compression) | [Upper bound with exponent $11/8$](../SquarePacking/CubePacking/Asymptotics/DeletionUpper.lean#L20) from planar deficiency and shells, and the [earlier staircase bound](../SquarePacking/CubePacking/Asymptotics/Staircase.lean#L73) with exponent $7/5$ | Both upper bounds are unconditional. The [lower bound with exponent $13/12$](cubic-asymptotics.md#local-conservation-and-the-deletion-count) requires a counting estimate. |

## Lean proofs

Run the commands from the repository root with [Elan](https://lean-lang.org/install/) and Python 3.10 or later. The [toolchain](../lean-toolchain) and [manifest](../lake-manifest.json) pin the Lean dependencies.

```sh
lean --run verification/Imports.lean
lake exe cache get
lake build
lake env lean verification/Axioms.lean
lake env lean verification/Signatures.lean
lake env bash verification/replay.sh
```

- [Imports.lean](../verification/Imports.lean) reads the source headers. It checks that the root reaches every project module, that the [finite transfers and certificate checkers](lean.md#following-the-two-cube-transfers) build independently, and that the [two cubic upper bounds](cubic-asymptotics.md#the-shell-construction-and-strict-compression) can each use their own planar proof. It keeps the earlier planar order bounds and the four-orientation construction independent of the sharp lower bound and its consequences. It also checks which side-three subdivisions the 19- and 22-cube proofs can import.
- [Axioms.lean](../verification/Axioms.lean) checks the axiom dependencies of selected theorems against the expected lists.
- [Signatures.lean](../verification/Signatures.lean) uses representative public theorems with their advertised inputs. An added assumption would break the corresponding example.
- [replay.sh](../verification/replay.sh) replays the project modules and Daniel’s vendored staircase and above-integer proofs through Lean’s kernel in fresh processes.

The [replay driver](../verification/replay.py) uses one worker locally. Run `lake env bash verification/replay.sh --jobs 2` to check two modules at a time. Each module must finish in its own Lean process and confirm its name. After a failure the driver waits for the checks already in progress, reports the failed modules and the number left unchecked, and exits with an error.

The [workflow](../.github/workflows/verify.yml) uses two workers by default on pushes and pull requests. Set the repository variable `SQPACK_REPLAY_JOBS` to change this default. Manual runs use the `replay_jobs` selection, from one to four. The job summary lists the module counts, failures and five slowest successful replays. The [resource monitor](../verification/ci_resources.py) reports elapsed time, free disk and runner-wide RAM for setup and build, proof checks and replay. It samples every five seconds and at each phase boundary.

For a smaller build, use `lake build SquarePacking.CubePacking.Finite` for the finite cube results or `lake build SquarePacking.CubePacking.GridCover` for the weighted-plane reduction alone. The [piercing library](../SquarePacking/Piercing.lean) builds with `lake build SquarePacking.Piercing`. The following targets check individual results.

```sh
lake build SquarePacking.Finite
lake build SquarePacking.Deficiency.Asymptotics
lake build SquarePacking.WastedSpace.GridThreshold
lake build SquarePacking.Piercing.Eleven
lake build SquarePacking.Piercing.Steps
lake build SquarePacking.Piercing.Planar
lake build SquarePacking.CubePacking.SmallCounts
lake build SquarePacking.CubePacking.Asymptotics.DeletionUpper
lake build SquarePacking.CubePacking.Asymptotics.Staircase
```

### The limiting grid deficiency

```sh
lake build SquarePacking.Deficiency.SharpLimit
```

The [paper](../papers/the-limiting-grid-deficiency-in-square-packing.pdf) and [Lean guide](lean.md#grid-deficiency) follow the geometric argument. The [signature checks](../verification/Signatures.lean#L5899-L5957) spell out the hypotheses, including the two rounded deletion counts. The [axiom audit](../verification/Axioms.lean#L3598-L3666) checks the Lean dependencies. A hypothesis in a theorem statement is an input even when the axiom audit passes.

The [four-wall argument](../SquarePacking/Deficiency/Wall/Budget.lean#L23) rescales an earlier [inequality for three nonnegative numbers](../SquarePacking/Deficiency/Coefficients/Budget.lean#L19). The [import check](../verification/Imports.lean#L67-L71) verifies that the sharp limit proof is independent of the earlier path, middle-angle and signed-block arguments.

| Claim | Inputs |
| --- | --- |
| $\liminf D(k)/k^{3/8}\ge C_\ast=64/18^{3/8}$ | [Lean proof from strict packings](../SquarePacking/Deficiency/WallSequence.lean#L66), including [ordered covering](../SquarePacking/Deficiency/OrderedCover.lean#L45), [simultaneous area comparison](../SquarePacking/Deficiency/PhysicalWindows.lean#L28) and [jump costs](../SquarePacking/Deficiency/WallSequence/Passage.lean#L32). No script or cited packing estimate. |
| Same lower bound for $c^\ast$, $\limsup K(d)/d^{8/3}\le9/32768$, eventual failure at $21$ | [One-sided bounds](../SquarePacking/Deficiency/SharpLimit/Bounds.lean#L25) and [rounding below the coefficient](../SquarePacking/Deficiency/SharpLimit.lean#L67) in Lean. |
| $\limsup c^\ast(k)/k^{3/8}\le C_\ast$ | [Hosono, Theorem 2 and §10](https://github.com/wand125/square-packing/blob/b4ed315701592dab2b5013aa07f6d749369dcd5d/problems/square-deficiency/PAPER.md) supplies the construction. [Lean](../SquarePacking/Deficiency/SharpLimit/Bounds.lean#L52) assumes the eventual inequality with error at most $B k^{7/20}$ for some fixed $B$ and proves that its normalized error tends to zero. |
| [Limits for the grid and starting side](../SquarePacking/Deficiency/SharpLimit.lean#L27), [consecutive ratio and mean gap](../SquarePacking/Deficiency/SharpLimit.lean#L53), [eventual success at $22$](../SquarePacking/Deficiency/SharpLimit.lean#L77) | Lean deductions with the preceding limsup bound as the explicit hypothesis `upper`. |

### Fractional piercing at side three

Build both lower bounds with `lake build SquarePacking.Piercing.SideThree.FractionalLower`. The theorems `SideThree.lower_one_prism` and `SideThree.lower_two_prisms` give $225/13$ and $52/3$ with no external inputs. [Averaging](../SquarePacking/Piercing/Fractional/Averaging.lean) · [Lower bounds](../SquarePacking/Piercing/SideThree/FractionalLower.lean)

The theorem [`SideThree.orbitGeometry`](../SquarePacking/Piercing/SideThree/Orbits.lean) constructs both families. All cubes fit from a common index onwards. For each fixed point the [eight cases](../SquarePacking/Piercing/SideThree/Orbits/Table.lean) bound the eventual hit counts, with the [eleven-hit estimate](../SquarePacking/Piercing/SideThree/Prisms.lean) on the exceptional boundary. The [centre construction](../SquarePacking/Piercing/SideThree/Orbits/Centre.lean) uses 32 copies of each of two opposite motions about one diagonal. This gives the same bounds as the [paper](../papers/fractional-piercing-at-side-three.pdf) and excludes all centre hits at each fixed vertex for sufficiently small tilts.

The [left-continuity theorem](../SquarePacking/Piercing/Fractional/Continuity.lean) applies in every dimension for $L>\sqrt d$. It translates wall-touching tiles into slightly smaller boxes and passes to a weak limit on their closed neighbourhoods. At side three, `SideThree.eventually_gt_seventeen` gives $\tau_3^\ast(L)>17$ for all $L$ sufficiently close to three from below.

For the interval with both endpoints, build `lake build SquarePacking.Piercing.SideThree`. The upper bound has its own geometric input, supplied by the 42-mark orientation subdivision. Replay it with `bash verification/external/side-three-covers/verify.sh orientation`. The expected count is 2,481 leaves. [Interval theorem](../SquarePacking/Piercing/SideThree.lean) · [Orientation witness](../verification/external/side-three-covers/README.md)

## External computation

The programs below run separately from the kernel. For each mixed proof, check both the Lean deduction and the external inputs it names. The compiled Lean programs use the same arithmetic definitions as the proofs. Their exit status records the result of an execution. It adds no theorem, axiom or global instance to the library.

### Covering measures

The [line checker](../verification/external/covering/README.md#line-certificates) reproduces six certificates and compares the mass with the chord estimate at 860 breakpoints. The [band checker](../verification/external/covering/README.md#wall-schedules-and-bands) tests 30 original and 15 restricted wall schedules, 690 values of the partition, 540 phase shifts for atomic measures, 42 offsets and six short boards. The [list generator](../verification/external/covering/README.md#common-lists) checks nested lists, the two scales and exact displacements. All three scripts use the Python standard library.

```sh
lake build SquarePacking.Covering
python3 -IB verification/external/covering/lines.py
python3 -IB verification/external/covering/bands.py
python3 -IB verification/external/covering/sparse.py
```

**Scope of the bounded-saving proof.** Lean checks the [interior rectangle estimate](../SquarePacking/Covering/Rectangles.lean#L161), the [cut for each pair of grids](../SquarePacking/Covering/Cuts.lean#L170) and the [conversion of integrated chord bounds to moving averages](../SquarePacking/Covering/Period.lean#L160). Given [`BandEstimates`](../SquarePacking/Covering/Bounded.lean#L31), it then bounds the discrepancies, sums them and obtains the bounds for [rectangles](../SquarePacking/Covering/Bounded.lean#L93) and [finite fractional packings on squares](../SquarePacking/Covering/Bounded.lean#L105). The [comparison with grid deficiency](../SquarePacking/Covering/Comparison.lean#L21) works with any uniform saving bound.

The [working paper](../papers/bounded-savings-for-square-covering-measures.pdf) supplies the remaining argument. Section 3 averages the cuts. Sections 5–7 construct the weighted measures, integrate the two signs of each tilt, control the signed first moment by bounded variation and decompose each cut into bands. These steps establish `BandEstimates` for tilts in $[-\pi/6,\pi/6]$. They remain outside Lean. The sample checks exercise the formulas only.

**Common lists.** [`Sparse.Estimates`](../SquarePacking/Covering/Sparse/Bounded.lean#L24) asks for the same weighted bounds at any finite set of sine magnitudes, using only the available pairs of tilts. Section 13 explains why the estimates apply uniformly and groups eleven successive depths. Lean verifies the [two-window comparison](../SquarePacking/Covering/Sparse/Crossing.lean#L28) including atoms, the [choice of both levels](../SquarePacking/Covering/Sparse/Scales.lean#L131) and the [discrepancy bound](../SquarePacking/Covering/Sparse/Bands.lean#L70). From the analytic input Lean derives the saving bound for [all real sides through the horizon](../SquarePacking/Covering/Sparse/Bounded.lean#L72), the [fractional packing consequence](../SquarePacking/Covering/Sparse/Bounded.lean#L77) and the [order of both minima](../SquarePacking/Covering/Sparse.lean#L83). The [exact upright case](../SquarePacking/Covering/Sparse.lean#L100), the lower bound from lines, the nested list and its size are independent of this input.

**Line mass.** Section 14 supplies [`Sparse.LineEstimates`](../SquarePacking/Covering/Sparse/Localization.lean#L34) by averaging the exact atoms and estimating the residual strips. With that input and `Sparse.Estimates`, Lean checks the $R^{-1/47}$ error and [linear mass requirement](../SquarePacking/Covering/Sparse/Localization.lean#L113).

**Restricted angles.** The [line and strip lower bound](../SquarePacking/Covering/Restricted/Strips.lean#L214) at every offset through one half and the [short-board obstruction](../SquarePacking/Covering/Restricted/Strips.lean#L231) require no weighted hypotheses. Section 17 supplies [`Restricted.Estimates`](../SquarePacking/Covering/Restricted/Bounded.lean#L23) for comparable rectangles. Sections 18–20 supply [`Restricted.ArcEstimates`](../SquarePacking/Covering/Restricted/Bounded.lean#L65), including the modified wall profiles, integrated tests on the residual, scale costs and cut averaging. Lean verifies [the arc estimate](../SquarePacking/Covering/Restricted/Arcs.lean#L105) and derives the [matching order](../SquarePacking/Covering/Restricted/Strips.lean#L262) from these inputs. The scripts sample parameter choices. They do not discharge the analytic hypotheses.

**Selectors.** Lean checks the geometric reduction and integrates the claims over an arbitrary finite measure. The [saving estimate](../SquarePacking/Covering/Restricted/Selectors.lean#L127) uses the bound below an integer. Lean checks the deduction when $q^2\le k$ and $\delta k^2\le Mq$. The paper substitutes $q=k^{2/(b+1)}$ and compares exponents for $b>13/3$.

### Orientations and tilt

Run the Lean proofs and the [finite examples](../verification/external/orientations/README.md) separately. The Python scripts require Python 3.10 or later and use only the standard library.

```sh
lake build SquarePacking.Finite.GridCutoffs
lake build SquarePacking.WastedSpace.OrientationThreshold SquarePacking.WastedSpace.TwoOrientations
lake build SquarePacking.WastedSpace.FixedOrientations.Improvement SquarePacking.WastedSpace.TiltCounts
lake build SquarePacking.WastedSpace.Chords SquarePacking.WastedSpace.TwoOrientationLower
lake build SquarePacking.WastedSpace.FourAngles
lake build SquarePacking.WastedSpace.ThreeAngles
lake build SquarePacking.WastedSpace.TwoOrientationAbove SquarePacking.WastedSpace.TwoOrientationBelow
lake build SquarePacking.WastedSpace.TiltScales SquarePacking.WastedSpace.GridThreshold.StrictSign
lake build SquarePacking.WastedSpace.CompressionAngles
lake build SquarePacking.WastedSpace.NonintegerOptima
lake build SquarePacking.WastedSpace.TailProfiles
python3 -IBu verification/external/orientations/block.py
python3 -IBu verification/external/orientations/signed_margin.py
python3 -IBu verification/external/orientations/compression_angles.py
python3 -IBu verification/external/orientations/three_tilt.py
python3 -IBu verification/external/orientations/fixed_tilt.py --test
python3 -IBu verification/external/orientations/four-angle/verify.py
```

The [two-orientation bounds near integers](orientations.md#two-orientations-near-integers) are entirely in Lean. [NearIntegers](../SquarePacking/Finite/Goebel/NearIntegers.lean) constructs packings above and below each grid and at the prescribed shortfall $1/\sqrt k$. [Compression](../SquarePacking/Finite/Goebel/Compression.lean) gives the smaller deletion count when any strict decrease suffices. [TwoOrientations](../SquarePacking/WastedSpace/TwoOrientations.lean) deduces the bound $5L^{2/3}$ at every nonnegative side and checks the construction for exactly $k^2-m$ tiles. The commands for the two asymptotic bounds build all three modules.

Run `lake build SquarePacking.WastedSpace.TiltScales.SimultaneousTails` to build the simultaneous counts on their own. The [simultaneous tail theorems](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean) are entirely in Lean. The kernel checks the construction and necessity for any fixed finite target set, the choice $D\ge2000$ for exactly one extra tile and the unique set of $m-2$ targets for $m\ge3$ orientations.

[TailProfiles](../SquarePacking/WastedSpace/TailProfiles.lean) proves both directions of the [square-root summability criterion](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L56) in Lean. The [localized diagonal estimate](../SquarePacking/WastedSpace/TailProfiles/Diagonal.lean#L28) gives [separated tails and the bound on lower limits](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L37), including along sequences of sides. The [construction](../SquarePacking/WastedSpace/TailProfiles/Realize.lean) gives ordinary limits and, for $K\le1/100$ and $D\ge2000$, exactly $k^2+1$ tiles at $L=k+Dk^{-2/5}$ for all sufficiently large $k$. No external computation is needed. See the [criterion and examples](orientations.md#prescribing-the-limiting-counts).

[FixedOrientations.Improvement](../SquarePacking/WastedSpace/FixedOrientations/Improvement.lean) combines the [signed grid test](../SquarePacking/WastedSpace/OrientationThreshold/Test.lean#L208) and the [inclination gap estimate](../SquarePacking/WastedSpace/FixedOrientations.lean#L74). Lean constructs a smaller packing with at most one tilt in addition to upright for every sufficiently large noninteger side. This proof works for every fixed finite list and is independent of the numerical diamond cutoff.

[NonintegerOptima](../SquarePacking/WastedSpace/NonintegerOptima.lean) is entirely in Lean. The [uniform three-orientation construction](../SquarePacking/WastedSpace/NonintegerOptima/Upper.lean#L106) and the two-orientation waste laws imply the [optimality criterion](../SquarePacking/WastedSpace/NonintegerOptima/Optimal.lean#L49) and [side savings](../SquarePacking/WastedSpace/NonintegerOptima/Savings.lean#L63). For the [count outside two inclinations](../SquarePacking/WastedSpace/NonintegerOptima/Exceptions.lean#L70), Lean proves the [two-inclination obstruction](../SquarePacking/WastedSpace/NonintegerOptima/Height.lean#L182) below the upper integer and uses [three disjoint populations](../SquarePacking/WastedSpace/NonintegerOptima/Above.lean#L65) above the lower integer.

[CompressionAngles](../SquarePacking/WastedSpace/CompressionAngles.lean) proves both deletion bounds for [three](../SquarePacking/WastedSpace/CompressionAngles/Three.lean#L56) and [four](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78) orientations. Lean checks the two wall slopes, placement and tile counts through the [assembled square](../SquarePacking/WastedSpace/CompressionAngles/Square.lean#L23). The [same packing](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33) attains all three bounds for tiles outside short lists of inclinations. The [interval proof](../SquarePacking/WastedSpace/CompressionAngles/Interval.lean#L53) compares the optimal side lengths and bounds the exceptions throughout the interval.

The [explicit three-orientation bound](../SquarePacking/WastedSpace/CompressionAngles/Explicit.lean#L83) is entirely in Lean. For $k\ge12^5$, the proof chooses [one common column tilt](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Tilt.lean), separates the [main tiles](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Block.lean), counts the [side rows](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Sides.lean) and [assembles the strips](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Strips.lean). The [numerical estimate](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Count.lean) uses the [floor-sum inequality](../SquarePacking/WastedSpace/CompressionAngles/Explicit/Floors.lean).

The default runs test 33 whole staircase blocks, 960 signed margins, three normalization identities, [60 compression instances](../verification/external/orientations/README.md#strict-compression) and [five exact examples](../verification/external/orientations/three_tilt.py) of the all-grid bound. The examples are independent of the Lean proofs.

**Three-orientation upper coefficient.** The [construction](../SquarePacking/WastedSpace/ThreeAngles/Upper.lean) uses the same positive tilt on both sides. Lean checks the [constant change of cut per pair](../SquarePacking/WastedSpace/ThreeAngles/Pair.lean#L61), the [scaled reset](../SquarePacking/WastedSpace/ThreeAngles/Train.lean), the [wall at every height](../SquarePacking/WastedSpace/ThreeAngles/Wall.lean#L43) and the [square assembly](../SquarePacking/WastedSpace/ThreeAngles/Board.lean#L26). The error is [uniform for $0\le r\le1-d$](../SquarePacking/WastedSpace/ThreeAngles/Upper.lean#L75) for each $d>0$. Lean checks the [factor and half-integer coefficient](../SquarePacking/WastedSpace/ThreeAngles/Coefficient.lean#L36) by fifth powers. Only the [relative comparison](../SquarePacking/WastedSpace/ThreeAngles.lean#L22) needs the unrestricted lower bound. No external computation is required.

**Four-orientation upper bound.** The [uniform theorem](orientations.md#a-four-orientation-upper-bound) is proved entirely in Lean. In an ordinary layer, each of the $b$ rows starts with $m$ slots. A slot holds a tilted tile or contributes one tile to a column. Lean proves [containment and disjoint interiors](../SquarePacking/WastedSpace/FourAngles/Ordinary.lean#L29) for all $mb$ tiles and bounds the [loss from one step](../SquarePacking/WastedSpace/FourAngles/Loss.lean#L61), including the upright strip. The [paired step](../SquarePacking/WastedSpace/FourAngles/Pair.lean#L37) extends a packing of the remaining region by a right and a left layer.

For $t=1/m$, $m\ge 10^8$, let $p=\sqrt{2t-t^2}$ and $\eta=p^{1/4}$. Starting at $z_0=0$, the pairs change the cut parameter by $z_{i+1}=(1-p^2)z_i+4p+2p^2$. The [first index](../SquarePacking/WastedSpace/FourAngles/Crossing.lean#L35) $J$ with $z_J\ge\eta$ differs from $\eta/(4p)$ by less than one. Given the [starting width interval](../SquarePacking/WastedSpace/FourAngles/Schedule.lean#L26) and height at least $5Jm$, the [ordinary run](../SquarePacking/WastedSpace/FourAngles/OrdinaryRun.lean#L44) costs at most $(2+6\eta)pd$ against the [count target](../SquarePacking/WastedSpace/FourAngles/Count.lean), where $d$ is its rise. For any prefix of $n$ pairs, [the rise differs from $2nm+mpz_n$ by at most four](../SquarePacking/WastedSpace/FourAngles/RunHeight.lean#L24).

For $\eta\le 1/256$, the [reset layers](../SquarePacking/WastedSpace/FourAngles/ResetPacking.lean#L27) and [terminal cap](../SquarePacking/WastedSpace/FourAngles/Cap.lean) restore the starting cut and width interval at a [cost of at most $180m\eta^2$](../SquarePacking/WastedSpace/FourAngles/ResetRun.lean#L41). Lean [repeats the construction](../SquarePacking/WastedSpace/FourAngles/Cycle.lean#L24), then fills the [last strip](../SquarePacking/WastedSpace/FourAngles/FinalStrip.lean). The [complete wall](../SquarePacking/WastedSpace/FourAngles/Wall.lean#L40) loses at most $(2+906\eta)pH+50m$ for every height $H\ge0$ throughout the closed width interval.

The [square assembly](../SquarePacking/WastedSpace/FourAngles/BandHeight.lean#L56) uses the same four orientations at both ends of each band. For $L=k+r$ and $\Delta=1-r$, limiting $m$ to [leave room for the bands](../SquarePacking/WastedSpace/FourAngles/CappedScale.lean#L21) extends the [fixed-fraction estimate](../SquarePacking/WastedSpace/FourAngles/Upper.lean#L22) to $0\le r\le1$. At $L\ge2^{185}$ the [uniform error](../SquarePacking/WastedSpace/FourAngles/Envelope.lean#L67) is at most $29000\Delta^{9/20}L^{11/20}+130\sqrt L$.

For a [prescribed count](orientations.md#upper-bounds-for-every-tile-count) $n$, let $\rho=\lceil\sqrt n\rceil-\sqrt n$. The [trial side](../SquarePacking/WastedSpace/FourAngles/Trial.lean#L60) gives an [additive error](../SquarePacking/WastedSpace/FourAngles/Inverse.lean#L28) of at most $14500\rho^{9/20}n^{-9/40}+65n^{-1/4}$ for $n\ge2^{370}$. The [all-count theorem](../SquarePacking/WastedSpace/FourAngles/Inverse.lean#L105) uses the [three-orientation bound](../SquarePacking/Finite/Goebel/Upper.lean#L162) for smaller counts. Its error $610000n^{-9/40}$ suffices for every $n\ge1$. Lean also proves the [limsup for one extra square](../SquarePacking/WastedSpace/FourAngles/FirstExtra.lean#L68).

The [four-orientation packing](../verification/external/orientations/four-angle/README.md) is a standalone **Computation**. The checker verifies containment and separation for 6,358,077 tiles in two distinct end walls, reuses each wall by a half-turn and accounts for the parallel stacks and corner grid. This proves a finite upper bound on waste at side 1,572,864.5. It gives no optimality or asymptotic guarantee.

### Grid deficiency tables

Run these commands from the repository root with Python 3.

```sh
python3 -IB verification/external/grid-deficiency/figure.py --check
python3 -IB verification/external/steps/verify.py
```

The [table check](../verification/external/grid-deficiency/figure.py) reads the two tile counts for each [grid size](grid-deficiency.md#values-and-bounds-by-grid-size), recomputes the interval for $c^\ast(k)$ and compares the saved plot. It also checks the [thresholds](grid-deficiency.md#fixed-deletion-thresholds) against the finite rows, uniform ranges and two-angle cutoffs. Omit `--check` to redraw the figure. For sides 19–25 it verifies the [seven rational packings](../verification/external/grid-deficiency/README.md) against the counts in the table. The [second command](../verification/external/steps/README.md#finite-inputs) checks the four packings for the increment bounds at sides 13, 18, 21 and 23. Both checks use the same 423- and 510-tile certificates and run offline in CI.

These checks use the cited results as inputs. In particular, the [four marked rows](grid-deficiency.md#reported-equalities) rely on separate submissions. The [nine-deletion argument](https://github.com/asa20261224/squares-k2-minus-9/tree/fe374ed5898eb224bfd5237345328c46210ced64) uses Lean's `native_decide` for finite calculations. Its 26 December 2026 revision starts at 32, improving on 34 in the [original announcement](https://github.com/jlevy/squares/issues/1450). The local workflow does not replay that project.

#### Reconstructing the larger packings

The [optional reconstruction](../verification/external/grid-deficiency/README.md#sources-and-reconstruction) uses SciPy and the Squares Project atlas to find rational coordinates. The [integer checker](../verification/external/steps/verify.py) verifies strict wall clearance and every pair of tiles using the saved coordinates alone. The atlas and solver are needed only to repeat the search.

### Deficiency coefficients

The following checks concern the earlier $8.2172$ manuscript, the proposed $10.6564$ extension and the signed-block error term. The [sharp lower bound](#the-limiting-grid-deficiency) uses none of them.

```sh
lake build SquarePacking.Deficiency.Coefficients SquarePacking.Deficiency.Asymptotics
python3 -IBu verification/external/coefficients/separated.py
python3 -IBu verification/external/coefficients/blocks.py
```

The [verification notes](../verification/external/coefficients/README.md) distinguish the two uses of computation. The lower-bound checker exhausts the steps of a finite recurrence. The upper-bound checker samples individual signed blocks. Neither verifies the asymptotic geometry. In the separated-directions paper both the $8.0436$ elementary estimate and the $8.2172$ recurrence estimate use Appendix P.

For the [middle-angle addendum](../verification/external/coefficients/README.md#middle-angles), Lean verifies the estimate for a split, the summation over distinct endpoints, the two-strip weights and the bound from `JointWalls`. The paper supplies the geometric incidence map, phase estimates and passage to this wall inequality. The improved coefficient is conditional on that argument.

The [interval of limit points](../SquarePacking/Deficiency/Asymptotics.lean#L58) is independent of both coefficient estimates and both Python checks. The [join](../SquarePacking/Deficiency/Coefficients/Join.lean#L52) gives $D(m+n)\le D(m)+D(n)+1$. The [four-orientation bound](../SquarePacking/Deficiency/Asymptotics.lean#L51) supplies the eventual boundedness needed by the [crossing argument](../SquarePacking/Deficiency/Coefficients/Limits.lean#L45).

### Effective deficiency

```sh
lake build SquarePacking.Deficiency.Effective.Bound
python3 -IBu verification/external/effective/verify.py
```

The [all-grid bound](../SquarePacking/Deficiency/Effective/Bound.lean#L104) has three explicit inputs. The earlier [asymptotic lower bound](../SquarePacking/Deficiency.lean#L23) is independent of them.

| Input | Status |
| --- | --- |
| `Eight` | [asa.jp after Poojan Vachharajani](https://github.com/jlevy/squares/issues/1399), [pinned proof](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070). Used as a cited theorem. The external Lean computations are outside this workflow. |
| `Checks` | The [checker](../verification/external/effective/README.md) verifies the rate bounds for $9\le d\le100$ and the triangle bound at $N=4.65$. It uses integers and rational arithmetic. |
| `Reduction` | The [paper](../papers/two-angle-thresholds-for-square-deficiency.pdf) derives the [path inequalities](../SquarePacking/Deficiency/Effective/Levels.lean) and [normalized Fourier estimates](../SquarePacking/Deficiency/Effective/Tail.lean) for a hypothetical compression. These geometric and analytic steps remain unformalized. |

The [nine-deletion theorem](../SquarePacking/Deficiency/Effective/Bound.lean#L45) uses the geometric reduction and one scalar calculation at $4030$. It is independent of `Eight`. The [one-deletion theorem](../SquarePacking/StripMeasure.lean#L71) is already in Lean.

### Fixed deletion thresholds

```sh
lake build SquarePacking.Deficiency.Thresholds
```

The [basic theory](../SquarePacking/Deficiency/Thresholds/Basic.lean) proves that $K(d)$ exists, characterizes it in terms of $s(k^2-d)$ and identifies the [last failure](../SquarePacking/Deficiency/Thresholds/Basic.lean#L104). The [translation rule](../SquarePacking/Deficiency/Thresholds/Propagation.lean#L23) accepts any uniform step bound. Taking the [ordinary join](../SquarePacking/Deficiency/Coefficients/Join.lean#L52) with side one gives $K(d+2)>K(d)$ for $d\ge1$ entirely in Lean.

The [growth law](../SquarePacking/Deficiency/Thresholds/Growth.lean#L127) and [endpoint identities](../SquarePacking/Deficiency/Thresholds/Endpoints.lean) use the two-sided order of $c^\ast$. The [convergence equivalence](../SquarePacking/Deficiency/Thresholds/Limits.lean#L51) uses the ordinary join to [control the difference from the tail minimum](../SquarePacking/Deficiency/Thresholds/Excursions.lean#L79). The [interval of limit points](../SquarePacking/Deficiency/Thresholds/Limits.lean#L92), [additive gap bound](../SquarePacking/Deficiency/Thresholds/Gaps.lean#L75) and [sparsity of relative jumps](../SquarePacking/Deficiency/Thresholds/Jumps.lean#L83) also have no external inputs. The gap limsup uses `EReal` so it may be infinite.

The [quadratic lower bound](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L27) and the [three-orientation lower bound](../SquarePacking/Deficiency/Thresholds/Three.lean#L17) both follow entirely in Lean. The latter uses the [all-grid estimate](orientations.md#strict-compression) at $k=K(d)$ and the fact that $D(k)\ge d+1$. Lean also verifies the [abstract example](../SquarePacking/Deficiency/Thresholds/Example.lean), including subadditivity, order and jumps at powers of eight. For square packings the [consecutive ratio tends to one](../SquarePacking/Deficiency/SharpLimit.lean#L53) using the [cited upper bound](#the-limiting-grid-deficiency), so jumps of any fixed positive relative size occur only finitely often.

The [summation identity](../SquarePacking/Deficiency/Thresholds/GapMean.lean#L45) gives [mean gap $(8/3)b$](../SquarePacking/Deficiency/Thresholds/GapMean.lean#L55) whenever $K(d)/d^{8/3}\to b$. With [Hosono’s upper bound](#the-limiting-grid-deficiency), the [threshold limit](../SquarePacking/Deficiency/SharpLimit.lean#L31) supplies $b=9/32768$, giving $3/4096$ for the mean of the gaps divided individually by $d^{5/3}$.

The [threshold paper](../papers/fixed-deletion-thresholds-in-square-packing.pdf) develops the inverse relation and separates the inputs to the [sharp limit and mean gap](../papers/fixed-deletion-thresholds-in-square-packing.pdf#page=7). Its [finite comparison](../papers/fixed-deletion-thresholds-in-square-packing.pdf#page=6) includes the [three-orientation bound](../papers/how-many-orientations-does-strict-compression-need.pdf#page=13). The [table checker](#grid-deficiency-tables) tests the [four numerical examples](grid-deficiency.md#explicit-bounds-on-the-starting-side) by integer arithmetic. The Lean [lower](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L40) and [upper](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L63) rounding tests distinguish strict and weak inequalities.

| Result | Additional inputs |
| --- | --- |
| [Sharper finite bound using the envelope](../SquarePacking/Deficiency/Thresholds/Excursions.lean#L49) | `CornerTest` and `ChainTest` from the [geometric checks](#twelve-steps). The convergence proof uses the ordinary join instead. |
| [Superadditivity of $K-2$](../SquarePacking/Deficiency/Thresholds/Propagation.lean#L58) | Only `CornerTest` from the [geometric checks](#twelve-steps). |
| [Sharpness at $d=e=1$](../SquarePacking/Deficiency/Thresholds/Finite.lean#L51) | Lean proves $K(1)=2$ by the strip measure. For $K(2)=2$ it uses `CornerTest`, [six deletions](#six-deletions) and the cited [six-square theorem](https://doi.org/10.37236/1631). Indeed $3K(2)-4\le K(6)\le9$ leaves only sides two and three to check. |
| [Four increments](../SquarePacking/Deficiency/Thresholds/Finite.lean#L63) and [multiples of 19](../SquarePacking/Deficiency/Thresholds/Finite.lean#L79) | `CornerTest` and one [strict packing](../verification/external/steps/README.md#finite-inputs) per bound. |
| [General increment](../SquarePacking/Deficiency/Thresholds/Propagation.lean#L39), [58-square implication](../SquarePacking/Deficiency/Thresholds/Finite.lean#L109) and [consequences of $K(9)\le9$](../SquarePacking/Deficiency/Thresholds/Finite.lean#L117) | `CornerTest` and `ChainTest`. The proposed small-case equalities are hypotheses. |
| [Whole blocks of 18 or 19](../SquarePacking/Deficiency/Thresholds/Finite.lean#L85) | Both geometric tests and the packings of 157, 423 and 510 tiles for $d\ge12$. The [table](grid-deficiency.md#fixed-deletion-thresholds) supplies the separate cases $10,11$. |
| [Uniform lower bound](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L51), [lower endpoint](../SquarePacking/Deficiency/Thresholds/Numerical.lean#L41) and [large gaps](../SquarePacking/Deficiency/Thresholds/Numerical.lean#L44) | [Hosono, Theorems 1 and 2](https://github.com/wand125/square-packing/blob/b4ed315701592dab2b5013aa07f6d749369dcd5d/problems/square-deficiency/PAPER.md). The finite bound uses Theorem 1. The other two take the limsup estimate from Theorem 2. |
| [Upper bound with factor $23/2$](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L83) | `Eight`, `Reduction` and `Checks` from [effective deficiency](#effective-deficiency). For $9\le d\le100$ a [direct bound](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L97) uses the path reduction and a single checked rate estimate. |
| [Upper bound with factor $19/2$](../SquarePacking/Deficiency/Thresholds/Explicit.lean#L90) | From $d=101$ the proof uses the Fourier part of `Reduction` and `Tail.Triangle`. It is independent of `Eight` and the finite rate calculations. |
| [Earlier conditional bounds for the upper endpoint](../SquarePacking/Deficiency/Thresholds/Numerical.lean#L70) | Lean checks the conversions from the [earlier estimates](#deficiency-coefficients). The [sharp upper endpoint bound](../SquarePacking/Deficiency/SharpLimit/Bounds.lean#L38) supersedes both and uses neither hypothesis. |

### Twelve steps

```sh
lake build SquarePacking.Deficiency.Steps.Envelope
python3 -IBu verification/external/steps/geometry.py
python3 -IBu verification/external/steps/verify.py
python3 -IBu verification/external/grid-deficiency/figure.py --check
```

The [Lean theorems](../SquarePacking/Deficiency/Steps/Envelope.lean) take the corner projections and the column clearance inequalities as explicit hypotheses. [Z3 checks the inequalities](../verification/external/steps/README.md#geometric-inputs) over the reals. The bound $0\le D(k)-F(k)\le1$ uses no finite packing files. Each numerical interval bound uses one of the [four rational packings](../verification/external/steps/README.md#finite-inputs), checked with integers in Python.

The [22-step bound](../SquarePacking/Deficiency/Steps/Envelope.lean#L113) takes $510\le P(23^-)$ from the [510-tile certificate](../verification/external/grid-deficiency/data/510.txt). The [linear bound from side 21](../SquarePacking/Deficiency/Steps/Envelope.lean#L119) applies it starting at side one. The [table check](#grid-deficiency-tables) verifies the 423- and 465-tile packings for sides 21 and 22.

### Tilted rows

Run from the repository root with Python 3.10 or later and `z3-solver==4.15.4.0` for the second command.

```sh
python3 -IBu verification/external/tilted-rows/certificates.py
python3 -IBu verification/external/tilted-rows/arithmetic.py
python3 -IBu verification/external/tilted-rows/layouts.py --test
python3 -IBu verification/external/tilted-rows/figures.py --check
```

The [integer checker](../verification/external/tilted-rows/certificates.py) supplies the initial strips for [induction](../SquarePacking/Finite/TiltedRows/Repeat.lean#L70), including the common slope $1/5$ from $165$. It also checks every board below $512$ for the waste bound. The [real arithmetic checker](../verification/external/tilted-rows/arithmetic.py) proves the inequalities in [WidthCheck](../SquarePacking/Finite/TiltedRows/Envelope.lean#L120). Lean proves the geometric and averaging arguments and the [final estimate](../SquarePacking/Finite/TiltedRows/Envelope.lean#L146) given these inputs.

The [coordinate checker](../verification/external/tilted-rows/layouts.py) verifies the exceptional overlap at $46$ and tests representative ordinary joins. The figures are regenerated from the same coordinates and compared with the published SVGs. [Proof inputs and CSV export](../verification/external/tilted-rows/)

### Narrow rectangles

```sh
lake build SquarePacking.Finite.Narrow
python3 -m pip install z3-solver==4.15.4.0
python3 -IBu verification/external/narrow/verify.py
python3 -IBu verification/external/narrow/examples.py --check
```

[Lean](../SquarePacking/Finite/Narrow.lean) constructs both packings and proves strict convexity and uniqueness of the minimizing slope directly. The lower bound uses [three local inequalities](../SquarePacking/Finite/Narrow/Variation.lean#L20). The [external check](../verification/external/narrow/README.md) uses exact real arithmetic for these inequalities. The correspondence between the solver formulas and Lean is checked by inspection.

The example script tests 174 layouts numerically and checks the two illustrations. The proof is independent of these examples. Section 7 of the [paper](../papers/unit-squares-in-strips-of-width-below-two.pdf) gives a separate analytic proof of geometric uniqueness when the optimum beats the upright stack.

### Smaller Göbel packings

The [rational certificates](../verification/external/goebel/README.md) specify 180 layouts. Check all 547,129 unit squares, the [24 comparisons](goebel-packings.md#individual-upper-bounds) and the finite family reductions with Python 3.10 or later. The additional half-unit check covers 150 layouts. The last command checks the introductory diagram, the three comparison figures, the outer-layer diagram, the 1,950-tile example and the results table against the formulas and data.

```sh
lake build SquarePacking.Finite.Goebel.Composition SquarePacking.Finite.Goebel.Sharp
lake build SquarePacking.Finite.Goebel.Cutoffs SquarePacking.Finite.Goebel.HalfUnit
lake build SquarePacking.Finite.Goebel.Savings SquarePacking.Finite.Diamonds
python3 -IB verification/external/goebel/verify.py --tiles
python3 -IB verification/external/goebel/half-unit/verify.py --tiles
python3 -B verification/external/goebel/figures.py --check
```

[Goebel.Composition](../SquarePacking/Finite/Goebel/Composition.lean) proves the bound for $m^2+13$ tiles from $m=36$ and the strict comparison for 1,309. Its two inputs are checked by the [unit-square verifier](../verification/external/goebel/unit_squares.py). The unrestricted cutoff also uses 38 other layouts and the [688-square certificate](../verification/external/goebel/README.md#the-unrestricted-packing-at-688). The restricted comparisons use only the 140 rectangle certificates. [Source credits](../verification/external/goebel/README.md#sources-and-licenses)

[Goebel.Bands](../SquarePacking/Finite/Goebel/Bands.lean) checks the interval for a stack, solves the height equation and proves both comparisons of the mean. [Goebel.Average](../SquarePacking/Finite/Goebel/Average.lean) proves the counting bound for one shift shared by every stack height in a band. [Goebel.Assembly](../SquarePacking/Finite/Goebel/Assembly.lean) places those tiles, proves disjointness and joins both bands to a grid.

* **From side 100 onward**, [Goebel.Comparison](../SquarePacking/Finite/Goebel/Comparison.lean) proves strict improvement for every family and its extensions, including the grid case. For standard strips it also turns a mean above $N_m-1$ into a packing of $N_m$ tiles at side $m+13/20$. Both proofs are entirely in Lean.
* **Below side 100**, the checker supplies the packing inputs to [StripChecks](../SquarePacking/Finite/Goebel/Strips.lean#L26) and [CutoffChecks](../SquarePacking/Finite/Goebel/Cutoffs.lean#L34). Lean derives the [standard-strip bounds](../SquarePacking/Finite/Goebel/Strips.lean#L41), their [extension to all earlier strips](../SquarePacking/Finite/Goebel/Strips.lean#L92) and the [common cutoffs](../SquarePacking/Finite/Goebel/Cutoffs.lean#L116) of 586, 1,309 and 1,311. The [checker documentation](../verification/external/goebel/README.md#coverage) maps the inputs to the finite ranges.

For the [general bounds](goebel-packings.md#bounds-for-every-tile-count), building `SquarePacking.Finite.Goebel.Sharp` also builds [Goebel.Variable](../SquarePacking/Finite/Goebel/Variable.lean) and [Goebel.Upper](../SquarePacking/Finite/Goebel/Upper.lean). The former chooses the stack height and tilt. The latter proves `side_two`, `side_half`, `above_grid` and `side_three` for the actual minimum sides. [Goebel.Sharp](../SquarePacking/Finite/Goebel/Sharp.lean) deduces matching lower bounds at $k^2+1$ from the first extra tile. These results require no certificate checks. The separate [half-unit extension](../SquarePacking/Finite/Goebel/HalfUnit.lean#L21) uses the [finite checker](../verification/external/goebel/half-unit/verify.py) to cover 4,059 grid cases and 3,993 strip cases.

[Goebel.Families](../SquarePacking/Finite/Goebel/Families.lean) checks the excess bound for all three count formulas and any number of upright extensions. [Goebel.Savings](../SquarePacking/Finite/Goebel/Savings.lean) proves the [half-unit saving and staircase limit](goebel-packings.md#the-half-unit-saving) with the uniform three-orientation construction. Both results are entirely in Lean.

[Diamonds](../SquarePacking/Finite/Diamonds.lean) constructs the smaller packing from the waste and fractional-part bounds for arbitrary upright–diamond packings. The geometric inputs to those bounds are under review. Its [near-grid result](../SquarePacking/Finite/Diamonds.lean#L106) uses only the general upper bound and area.

### Changing the outer layer

The [ring result](goebel-packings.md#changing-the-outer-layer) has two distinct verification paths.

```sh
lake build SquarePacking.Finite.Goebel.Ring
python3 -IB verification/external/goebel/ring.py
```

* **Construction.** [Construction](../SquarePacking/Finite/Goebel/Ring/Construction.lean) proves containment, pairwise disjoint interiors, the front indices, the total count and the strict side comparison for the whole family. At $(13,18)$, [packing668](../SquarePacking/Finite/Goebel/Ring.lean) gives a packing indexed by 668 tiles at the exact side. The independent [coordinate check](../verification/external/goebel/README.md#the-outer-layer-at-688) verifies both layouts in the figure, including the 108 prescribed positions.
* **Upper bound.** [Local](../SquarePacking/Finite/Goebel/Ring/Local.lean) checks the projection inequalities and the endpoint cases. [Slice](../SquarePacking/Finite/Goebel/Ring/Slice.lean) derives the bound on a tilted square missing a finite row of equally spaced marks, including the case with deleted endpoints. [Marks](../SquarePacking/Finite/Goebel/Ring/Marks.lean) proves that the stated corner conditions allow at most one exceptional square at each corner and counts the tiles from a cover. [Ring](../SquarePacking/Finite/Goebel/Ring.lean) deduces the loss, the cutoff $b\ge9$ and the 672 bound from the cover and the enclosed-area inequality. It derives the vacancy bounds given the exterior-area estimate.

The upper bound is **partially formalized**. The [manuscript](../papers/changing-the-outer-layer-of-a-goebel-square.pdf) supplies the reduction from an arbitrary packing to strict separation, coverage by the indicated marks or corner conditions, and the area arguments for enclosed and crossing tiles. The CSV check establishes only the concrete packings.

### Planar geometry

The [coordinate guide](../verification/external/planar/README.md) gives the witnesses and the correspondence between the real inequalities and the Lean statements. Run these commands with the same Z3 version as CI.

```sh
python3 -m pip install z3-solver==4.15.4.0
python3 -IBu verification/external/planar/goebel.py
python3 -IBu verification/external/planar/contact.py
python3 -IBu verification/external/planar/slicing.py
```

* The [Göbel bound](../SquarePacking/Finite/Goebel.lean) holds for any selection satisfying the local hypotheses. The script identifies the tiles in the full arrangement and checks both motions. Lean proves the [equality constraints](../SquarePacking/Finite/Goebel/Rigidity.lean) and [continuity](../SquarePacking/Finite/Goebel/Motion.lean).
* The [contact-square proof](../SquarePacking/StripMeasure/Contact.lean) integrates the checked profile and bounds the residual score. The concentric shrink loses the boundary atom. The shrink about a vertex retains it and shows the missing edge incidence.
* The [slicing inputs](../SquarePacking/WastedSpace/Slicing/Sites.lean) are `Checks.pair` and `Checks.third`. The script checks the real inequalities for the separators, widths, probes and exclusion of a third body. Lean [assembles arbitrary finite packings](../SquarePacking/WastedSpace/Slicing/Pairs.lean) and derives [both inequalities](../SquarePacking/WastedSpace/Slicing.lean). This argument is independent of the periodic fields below.

### Finite squares and half-integer rectangles

Use Bash, Python 3.10+ and a C++17 compiler with signed `__int128` and the undefined-behavior sanitizer. The [checker](../verification/external/square-packing/README.md) reads local rational witnesses. The separate real-arithmetic checks use Z3. Install the pinned package once in the Python environment used for the checks.

```sh
python3 -m pip install z3-solver==4.15.4.0
python3 -IBu verification/external/square-packing/reduction.py
bash verification/external/square-packing/verify.sh all
```

| To check | Run after `dir=verification/external/square-packing` |
| --- | --- |
| $P(6.5)=36$ | `bash "$dir/verify.sh" finite --n 37` |
| $W(k+1/2)\ge25/4$ for all $k\ge6$ | `bash "$dir/verify.sh" finite --n 37 51 67 85 105 127` and `bash "$dir/verify.sh" half` |
| The finer rectangle bound and $1/(84L)$ gain | `bash "$dir/verify.sh" rectangles` |
| The twelve local boards used for the grid comparison | `bash "$dir/verify.sh" finite --n 37 42 50 51 65 66 67 74 83 84 85 93` |
| All fifteen endpoints in the original table | `bash "$dir/verify.sh" finite` |

A covering measure with mass below $n$ gives $s(n)>L$. The [triangle estimate](../SquarePacking/Finite/Patches/Triangle.lean) takes [planar Brunn–Minkowski](../SquarePacking/Finite/Patches/Triangle.lean#L27) as a hypothesis and applies it to each retained rectangle. It combines the three vertex bounds at a common center. The same proof applies to all 15 finite measures and both periodic arrays. For small wall tilts the [strip estimate](../SquarePacking/Finite/Strips.lean) integrates affine chords. The [external reduction](../verification/external/square-packing/reduction.py) checks the angular bins, clipping, signed cap errors, period indices and supplement multiplicities. The C++ replays traverse the boxes.

Lean reads the same `field16.txt` as the external verifier. It proves the weight on each open mesh cell, the unit lower bound in the central rectangle and the cell bounds for the two wall envelopes. The replay below checks the integer mass sums on sides $16.5$ and $17.5$, the four-supplement overlap, and the exact maximum of the aligned 23-cell sums. [Fine density](../SquarePacking/Finite/FineGrid.lean) · [Cell bounds](../SquarePacking/Finite/FineGrid/Cells.lean) · [Numerical replay](../verification/external/square-packing/CheckFineGrid.lean)

```sh
lake build SquarePacking.Finite.Envelope
lake env lean --run verification/external/square-packing/CheckFineGrid.lean
```

For $L=k+1/2$, `FineGrid.wallGains` takes only $k\ge16$. It bounds the fine mass gained by either signed coordinate clamp by $B|t|$, where $B=649050539567/32000000000$. Each new chord has length at most $|t|$. Wall contact puts the translated square within depth $\sqrt2$, and its tangential projection fits inside a $23/16$ window. Lean integrates the chord bound against the wall profile on that window. [Chord geometry](../SquarePacking/Finite/Clamping/Chords.lean) · [Mass estimate](../SquarePacking/Finite/FineGrid/Shift.lean) · [Wall-gain theorem](../SquarePacking/Finite/FineGrid/Windows.lean)

Between neighboring mesh positions the window integral is a linear interpolation of their aligned sums. Every aligned run on a half-integer board occurs on the 280-cell strip with three interior periods, including runs from the 264-cell board. The kernel checks all 258 aligned sums and checks the 280 cell weights against both coordinate profiles. The separate replay above also finds the exact maximum on each strip. [Period reduction](../SquarePacking/Finite/FineGrid/Periods.lean) · [Kernel certificate](../SquarePacking/Finite/FineGrid/Certificate.lean) · [Interpolation](../SquarePacking/Finite/FineGrid/Windows.lean)

[Patches.gain](../SquarePacking/Finite/Patches.lean) uses the same fine density for coverage and the wall estimate. Lean sums the block masses, counts overlapping supplements, transfers local patch bounds and identifies the fine measure off the mesh lines. The external inputs are `FiniteChecks`, `CoarseChecks` and `FineChecks`. They specify the local triangle or chord witnesses and the correspondence between patches and array cells. The index checks allow arbitrary numbers of complete periods. [Local regions](../SquarePacking/Finite/Periodic.lean) · [Enlargement](../SquarePacking/Finite/Envelope.lean) · [Basic half-integer results](../SquarePacking/Finite/HalfIntegers.lean)

Both implementations export the finite counts, scaled sides and input flags. Compare them from the repository root in Bash.

```sh
set -o pipefail
dir=verification/external/square-packing
python3 "$dir/verify.py" inputs | diff -u "$dir/inputs.txt" -
lake build SquarePacking.Finite.Endpoints
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
```

CI runs the geometric replays with local witness data and compares all 47 rows in a separate job. The grid deduction uses 12 local measures and 32 lower bounds from the survey. The other three boards supply the $k+7/16$ bound at $n=104$ and half-integer exclusions at $n=105,127$. The `inputs` and `all` commands read the survey. [Grid deduction](../SquarePacking/Finite/Grid.lean) · [Survey bounds and their sources](../verification/external/square-packing/data/survey.csv)

### Three-term bound

```sh
lake build SquarePacking.Finite.Simple.Comparison
python3 -IB verification/external/interpolation/simple.py
```

The [packing theorem](../SquarePacking/Finite/Simple.lean#L100) and the [comparison of formulas](../SquarePacking/Finite/Simple/Comparison.lean#L29) have separate inputs. The comparison does not assume any packing theorem.

| Part | Verification |
| --- | --- |
| Small rows | The [row proof](../SquarePacking/Finite/Simple.lean#L68) uses the same [strict waste bound](../SquarePacking/Finite/GridIntervals.lean#L28) as the [grid comparison](#five-units-above-the-area-bound) for $6\le k\le20$. |
| Larger rows | Outside the [five-unit ranges](#five-units-above-the-area-bound), Lean integrates the [perimeter inequality](../SquarePacking/Finite/Simple/Flux.lean#L28) and proves the [finite reduction](../SquarePacking/Finite/Simple/Flux.lean#L50). The [flux input](../SquarePacking/Finite/Simple/Flux.lean#L22) uses the [perimeter and flux estimates](../papers/a-growing-area-correction-for-square-packing.pdf#page=2) and the [product bound for the energy](../papers/a-growing-area-correction-for-square-packing.pdf#page=3). The full list of [inputs](../SquarePacking/Finite/Simple.lean#L52) retains the earlier geometric and computational hypotheses. |
| Remaining counts | [Lean applies the cover or chord](../SquarePacking/Finite/Simple.lean#L34). [The checker](../verification/external/interpolation/simple.py) verifies every rational inequality on all 423 pairs. The profile of side $21.1936$ uses the same [base replay and interpolation hypotheses](#tapered-interpolation) as the other profiles. |
| Comparison with [T-180](https://squaremath.org/result/t-180.html) | **Lean + computation.** The checker tests each affine inequality at both endpoints of all [34 pieces](../verification/external/interpolation/hosono.tsv) and checks $4S^\ast(1)>3$. By affinity these imply the [envelope](../SquarePacking/Finite/Simple/Comparison.lean#L18). Lean proves the strict comparison and the three ties directly from the supremum definition. |

### Tapered interpolation

```sh
lake build SquarePacking.Finite.Interpolation
dir=verification/external/interpolation
python3 -IB "$dir/test_bound.py"
python3 -IB "$dir/verify.py" --geometry
python3 -IB "$dir/geometry.py"
python3 -IB "$dir/five.py"
```

The [Lean proof](../SquarePacking/Finite/Interpolation.lean) takes [one cover and the comparison data for each contraction](../SquarePacking/Finite/Interpolation/Comparison.lean#L92). It proves [the contraction and its inverse](../SquarePacking/Finite/Interpolation/Ramp.lean#L90), [the ramp integrals](../SquarePacking/Finite/Interpolation/Ramp.lean#L156), [existence of the angle](../SquarePacking/Finite/Interpolation/Angle.lean#L26), the [midpoint estimate on a chord](../SquarePacking/Finite/Interpolation/Quadrature.lean#L32), and the [mass bound](../SquarePacking/Finite/Interpolation/Comparison.lean#L140) by disjointness and integration. The [cost comparison](../SquarePacking/Finite/Interpolation/Price.lean#L112) allows the selected bands to change. The [updates](../SquarePacking/Finite/Interpolation/Steps.lean#L83) need no assumption about convergence.

The [external checks](../verification/external/interpolation/README.md#reproduce-the-inputs) rebuild every wall profile, replay the 62 base covers with de Winter’s checker, and test the real algebra in the projections and chords. **The proof is partial in Lean.** The [paper](../papers/tapered-interpolation.pdf) supplies the extension and wall decomposition, the construction of the two maps into a tile’s interior, and the passage from rotation and chord estimates to the measures paying for each cut. These are the remaining steps in constructing `Board.Geometry` for the profiles.

### Five units above the area bound

For $6\le k\le20$, [Lean proves both grid endpoints](../SquarePacking/Finite/GridIntervals.lean#L63) from two sets of inputs. The [original comparison](../SquarePacking/Finite/Grid.lean#L51) for $6\le k\le9$ uses [twelve local measures and 32 cited bounds](../verification/external/square-packing/README.md#local-and-cited-inputs). For $10\le k\le20$, [de Winter’s T-454 and predecessors](https://squaremath.org/result/t-454.html) supply the [cited correction](../SquarePacking/Finite/GridIntervals.lean#L22) through $(k+1)^2-7$ and [six deletions](#six-deletions) handle the last six counts.

For $k\ge610$, [both endpoints](../SquarePacking/Finite/GridIntervals.lean#L87) depend on the uniform argument below. In both ranges the [extra unit of area](../SquarePacking/Finite/GridIntervals.lean#L49) follows in Lean from integrality alone.

```sh
lake build SquarePacking.Finite.GridIntervals
python3 -IB verification/external/interpolation/layers.py
```

The [uniform deduction](../SquarePacking/Finite/FiveUnits.lean#L59) for $k\ge610$ and the [grid threshold](../SquarePacking/Finite/FiveUnits.lean#L111) use [three signed tests](../SquarePacking/Finite/FiveUnits/Rows.lean#L116) and the [geometric reduction](../SquarePacking/Finite/FiveUnits.lean#L21). They are independent of finite interpolation data. The [finite theorem](../SquarePacking/Finite/FiveUnits.lean#L90) also takes [one certificate per count](../SquarePacking/Finite/FiveUnits.lean#L73) in the stated ranges below 610.

| Part | Verification |
| --- | --- |
| Weighted integrals | Lean proves the [linear weight estimate](../SquarePacking/Finite/FiveUnits/Weights.lean#L82) and [signed test](../SquarePacking/Finite/FiveUnits/Weights.lean#L176) from normalized flux and moment hypotheses. It proves the [two layer contradictions](../SquarePacking/Finite/FiveUnits/Layers.lean), the [five triangular rows](../SquarePacking/Finite/FiveUnits/Rows.lean#L28) and the [uniform case split](../SquarePacking/Finite/FiveUnits/Rows.lean#L120). |
| Geometry and analysis | The [common estimates](../papers/a-growing-area-correction-for-square-packing.pdf#page=2) include the localized perimeter charge, arc argument and fluxes through cut tiles. The [five-unit proof](../papers/a-growing-area-correction-for-square-packing.pdf#page=6) derives the layer integrals and envelopes. These steps produce the [analytic inputs](../SquarePacking/Finite/FiveUnits/Rows.lean#L74) and remain outside Lean. The charge uses [two angle thresholds](../papers/two-angle-thresholds-for-square-deficiency.pdf) and its [local checks](../verification/external/effective/README.md). |
| Cited inputs | The signed test uses [Daniel’s one-tile inequality](../vendor/evand/above-int/AboveInt/SignedTileBound.lean#L1836). The final interval $r\ge0.927$ uses [cyanseek’s contraction estimate](https://github.com/jlevy/squares/issues/1379). |
| Exact arithmetic | [`layers.py`](../verification/external/interpolation/layers.py) checks the angular tangents, flux constants and eight signed rows. It bounds the weighted integrals on 384 rational intervals per row. [Details](../verification/external/interpolation/README.md#perimeter-tests) |
| Finite counts | Lean proves the [interval implication](../SquarePacking/Finite/Interpolation.lean#L82) under the interpolation hypotheses above. [`five.py`](../verification/external/interpolation/five.py) checks the ramp, cost, tangent slope and integer endpoints. It also uses [eight deletions](finite-square-packing.md#eight-deletions-from-a-square-grid) and [de Winter’s T-458](https://squaremath.org/result/t-458.html). CI runs this sweep inside `layers.py`, then checks the two perimeter tests on the remaining offsets through $k=624$. |

### A growing area correction

The [strict bound](../SquarePacking/Finite/Growth.lean#L78) and [capped side bound](../SquarePacking/Finite/Growth.lean#L105) take two inputs, [`Reduction`](../SquarePacking/Finite/Growth.lean#L26) and [`Checks`](../SquarePacking/Finite/Growth.lean#L20). Both include the corresponding [five-unit inputs](#five-units-above-the-area-bound). The growing bound is independent of the profile collection.

```sh
dir=verification/external/interpolation
python3 -IB "$dir/growth.py"
python3 -IB "$dir/growth_tail.py"
python3 -IB "$dir/test_bound.py"
```

| Part | Verification |
| --- | --- |
| Waste up to 101 | Lean proves the [right-endpoint estimate with a nonzero start](../SquarePacking/Deficiency/Effective/Budget.lean#L23) and [excludes a path](../SquarePacking/Finite/Growth/Rates.lean#L34) when the right-endpoint sum is too small. [`growth.py`](../verification/external/interpolation/growth.py) checks the scalar inequalities, six intervals for the moving cut and 15,096 terminal cells for the chord tests. |
| Waste at least 101 | Lean uses [monotonicity of the energy estimate](../SquarePacking/Deficiency/Effective/Tail.lean#L101) to reduce the [three comparisons](../SquarePacking/Finite/Growth/Tail.lean#L52) to a single scale. [`growth_tail.py`](../verification/external/interpolation/growth_tail.py) checks 350 cells there. Lean [inverts the two estimates](../SquarePacking/Finite/Growth.lean#L49) for denominators 14 and 11 and proves the [crossover](../SquarePacking/Finite/Growth.lean#L114). |
| Larger scales | The [additional Fourier estimates](../papers/a-growing-area-correction-for-square-packing.pdf#page=18) for denominators $13/2,9/2,3,2$ use the manuscript and 2,070 further cells in the same script. Lean takes [those estimates](../SquarePacking/Finite/Growth/Refinements.lean#L27) as inputs and proves the [successive switches](../SquarePacking/Finite/Growth/Refinements.lean#L59) and the [deletion bound](../SquarePacking/Finite/Growth/Refinements.lean#L88). |
| Manuscript inputs | For $5<E\le101$, the [moving cut and tapered chord tests](../papers/a-growing-area-correction-for-square-packing.pdf#page=10) give the rates used in the [finite check](../papers/a-growing-area-correction-for-square-packing.pdf#page=15). For $E\ge101$, the [large-waste argument](../papers/a-growing-area-correction-for-square-packing.pdf#page=16) adapts [the grid-deficiency Fourier estimate](../papers/two-angle-thresholds-for-square-deficiency.pdf) to a real side. These reductions remain outside Lean. The scripts use rational enclosures for their numerical consequences. |
| Comparison and calculator | Lean proves the [trial and affine ceilings](../SquarePacking/Finite/Interpolation/Ceiling.lean#L18) and the [extension identity](../SquarePacking/Finite/Interpolation/Ceiling.lean#L58). [`test_bound.py`](../verification/external/interpolation/test_bound.py) checks the slopes and cutoffs for all 62 profiles and tests the [combined calculator](../verification/external/interpolation/README.md#calculate-a-lower-bound). Each result uses the inputs of the winning method, including [reported equalities](grid-deficiency.md#reported-equalities) where indicated. |

### Six deletions

Use Python 3.10+, the Python bindings for Z3 and a C++17 compiler supporting signed `__int128` and the undefined-behavior sanitizer. CI installs `z3-solver==4.15.4.0` in Python 3.12. Run these commands from the repository root.

```sh
set -o pipefail
dir=verification/external/six-deletions
python3 -IBu "$dir/all.py"
lake build SquarePacking.CubePacking.SevenDeletions
python3 -IBu "$dir/all.py" --inputs | diff -u "$dir/inputs.txt" -
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
lake env lean --run "$dir/Export.lean" --layout | python3 -IBu "$dir/all.py" --check-layout
lake exe checkSixFace
```

The [full replay](../verification/external/six-deletions/README.md) combines [universal real inequalities](../verification/external/six-deletions/rules.py) with integer subdivisions for the corner, wall and side-nine board. It also runs de Winter’s earlier certificates for sides 10–13. The [Lean export](../verification/external/six-deletions/Export.lean) checks the budgets and [array conditions](../SquarePacking/Finite/SixDeletions/LayoutCheck.lean). The layout comparison covers the 36,104 board and local entries, the four frozen grids, all 32,580 side-nine line entries and all 52,104 selector images.

The last command supplies the half-strip input for the cube corollary at $k\ge9$. To extend the cubic interval to $k\ge5$, also run the [weighted-plane checks](#weighted-planes).

Lean [reduces the local poses](../SquarePacking/Finite/SixDeletions/Reduction.lean), [integrates signed trapezoids](../SquarePacking/Finite/SixDeletions/Trapezoids.lean) and derives `PoseChecks` and `Uniform` from [the replay inputs](../SquarePacking/Finite/SixDeletions/Interpolation.lean). The [external checks](../verification/external/six-deletions/README.md#continuous-placements) supply the interval and trapezoid bounds for each placement region, including triangles and the joint vertical estimate. The [extension theorem](../SquarePacking/Finite/SixDeletions/Extension.lean) applies to every $a,b\ge14$.

For the separate obstruction at sides 6–9, [finite comparisons](../verification/external/six-deletions/obstruction.py) on every rotated probe give the [one-sided limits](../SquarePacking/Finite/SixDeletions/ProbeLimits.lean). The [extension bound](../SquarePacking/Finite/SixDeletions/Obstruction.lean) rules out keeping the prescribed corner weights.

At side nine Lean [proves the finite direction reduction](../SquarePacking/Finite/SixDeletions/Directions.lean) and [constructs a strict cover](../SquarePacking/Finite/SixDeletions/Nine.lean) from the line bounds and paid selector tests. The proof uses the second replay’s threshold of 997,500,000. The stronger replay is an independent check on the same data. Neither the solver nor the C++ executions are replayed by the Lean kernel.

### Lower bounds for 43 and 58 squares

Run from the root with Python 3.10 or later and a C++17 compiler supporting signed 128-bit integers and the undefined-behavior sanitizer. Set `CXX=clang++` if needed.

```sh
set -o pipefail
dir=verification/external/six-deletions/shortened
python3 -IBu "$dir/verify.py" --sanitize
lake build SquarePacking.Finite.SixDeletions.Shortened
lake env lean --run "$dir/Export.lean" | python3 -IBu "$dir/verify.py" --check-layout
```

The [driver](../verification/external/six-deletions/shortened/verify.py) reverses all 57 edits, checks the original digests and computes the new costs. Both C++ implementations then cover the full placement domain. The budget margins are 37 for 43 squares and 48 for 58. The last command compares both meshes, 16,182 horizontal line entries and 38,384 selector images with the Lean decoder. The geometric replays are separate from the side-nine and uniform checks.

[Board.Checked](../SquarePacking/Finite/SixDeletions/Shortened.lean#L42) states the required per-tile estimates. Lean [perturbs a hypothetical smaller packing](../SquarePacking/Finite/SevenDeletions/Tilt.lean#L79) so all closed tiles are disjoint and have positive reduced tilt. It [sums the charges](../SquarePacking/Finite/SixDeletions/Shortened.lean#L54) to deduce the two weak lower bounds. [Weight derivation and source credits](../verification/external/six-deletions/shortened/)

### Seven deletions

The [finite results](finite-square-packing.md#seven-deletions-from-a-square-grid) cover $k^2-7$ tiles for $7\le k\le14$. Each count has its own field. Run the checks from the repository root with GCC, OpenMP and Python 3.

```sh
dir=verification/external/seven-deletions
python3 -m pip install z3-solver==4.15.4.0
python3 -IBu "$dir/geometry.py"
lake build SquarePacking.Finite.SevenDeletions
python3 -IBu "$dir/check.py" --inputs | diff -u "$dir/inputs.txt" -
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
bash "$dir/verify.sh"
```

The comparisons check all eight sizes, thresholds, rounded costs and residual allowances. The last command recomputes the geometric bounds for every board. Append a tile count such as `114` for a single result or `small` for the four strict bounds. [Instructions and source notices](../verification/external/seven-deletions/README.md)

The [Lean proofs](../SquarePacking/Finite/SevenDeletions.lean) handle contact by [one-sided ownership](../SquarePacking/Finite/SevenDeletions/Boundary.lean) for $42$, $57$ and $74$ squares. For $93$ squares, the [endpoint lemma](../SquarePacking/Finite/SevenDeletions/Contact.lean) proves that the mass claimed by several perturbed tiles tends to zero. The field must charge each tilted tile at least $`997\,866\,000`$ ticks, cost at most $`92\,801\,065\,491`$ ticks and give zero mass to each level of an oblique projection. The last property follows because the projection varies with nonzero slope along each parameter line.

[Lines.lean](../SquarePacking/Finite/SevenDeletions/Lines.lean) integrates tagged segments, proves tilted boundary nullity and identifies the claims on ordinary tags. Each correction can use a diameter of the disk with the same mass. The test pays only for whole disks. [Requests.lean](../SquarePacking/Finite/SevenDeletions/Requests.lean) constructs the compensation data at side eleven. The external [geometry checks](../verification/external/seven-deletions/geometry.py) and the subdivision supply the interval bounds and local tests. [check.py](../verification/external/seven-deletions/check.py) checks the graph on 96 marks and all 36 residual group caps, totaling 2,607,456 ticks.

### Eight deletions

The [five local results](finite-square-packing.md#eight-deletions-from-a-square-grid) use two kinds of certificate. Each Lean theorem assumes an exact mass and a lower bound on the charge of a single tilted tile. [Check.lean](../verification/external/eight-deletions/Check.lean) reads the same files as the external verifiers and evaluates the five mass functions.

- **Sides 17 and 18.** Lean proves [the point test](../SquarePacking/Finite/EightDeletions/Selectors.lean#L107), [disjoint selector counting](../SquarePacking/Finite/EightDeletions/Selectors.lean#L161) and the [deductions for 281 and 316 tiles](../SquarePacking/Finite/EightDeletions/Selectors.lean#L200). The [C++ checker](../verification/external/eight-deletions/selectors/README.md) subdivides the center and slope domain into five slope bands, starting with 128,000 and 144,500 boxes respectively. The [interval estimates and rounding analysis](../verification/external/eight-deletions/selectors/PROOF.md) remain outside Lean.
- **Sides 19 through 21.** [Lean](../SquarePacking/Finite/EightDeletions.lean#L125) counts the reflected cell and line charges and gives the deductions for 353, 392 and 433 tiles. The tables use 212,040 weights on a $1/48$ mesh at side 19 and 60,000 and 66,024 on a $1/24$ mesh at sides 20 and 21. The [C checker](../verification/external/eight-deletions/README.md) uses two subdivisions of each board. Both rely on the same [geometric and rounding estimates](../verification/external/eight-deletions/PROOF.md) outside Lean.

Run from the repository root with Python 3.10 or later and C and C++17 compilers supporting signed 128-bit integers. The selector checker also needs POSIX threads.

```sh
dir=verification/external/eight-deletions
bash "$dir/selectors/verify.sh"
python3 -IBu "$dir/verify.py" --all
lake build SquarePacking.Finite.EightDeletions
lake env lean --run "$dir/Check.lean"
```

To check one board, append `17` or `18` to the shell command, or `--side 19`, `--side 20` or `--side 21` to the Python command. The [joint statement for $k\ge16$](../SquarePacking/Finite/EightDeletions.lean#L170) takes the cited cases at 16, 22, 23 and from 24 onward as separate hypotheses.

### Finite transfers from the plane

```sh
lake build SquarePacking.CubePacking.Transfer SquarePacking.CubePacking.WastedVolume
lake exe checkTwoFace

lake build SquarePacking.CubePacking.SixFace
lake build SquarePacking.CubePacking.Asymptotics.DeletionLower
lake exe checkSixFace

lake build SquarePacking.CubePacking.NineDeletions
lake build SquarePacking.CubePacking.TenDeletions
lake build SquarePacking.CubePacking.ElevenDeletions
```

The [two-face checker](../verification/external/two-face/README.md) tests `Dichotomy.Covered` by recursive subdivision. The [six-face checker](../verification/external/six-face/README.md) validates one tree for each `SixFace.Replay` hypothesis. Lean proves the implications for all real orientations. The general hypercube comparison with an unspecified positive constant is independent of these computations.

**Uniform factor and offset.** With `SixFace.Replay .halfStrip`, $k\ge2$ and $c_2^\ast(k)\ge2$, Lean proves [the factor $7/6$](../SquarePacking/CubePacking/SixFace.lean#L138) and [the bound with an additive one](../SquarePacking/CubePacking/SixFace.lean#L148) for every $0<a<7/6$. The planar hypothesis follows from [the two-deletion theorem](../SquarePacking/Deficiency/Thresholds/Finite.lean#L32) with its [separate inputs](#fixed-deletion-thresholds).

**Lower limit.** The [one-plane inequality](../SquarePacking/CubePacking/SixFace.lean#L65) takes `SixFace.Replay .onePlane`. Combining it with the planar lower bound gives [every smaller coefficient for all sufficiently large grids](../SquarePacking/CubePacking/Asymptotics/DeletionLower.lean#L24). Lean states [the lower limit](../SquarePacking/CubePacking/Asymptotics/DeletionLower.lean#L53) in the extended nonnegative reals so the ratio may diverge. No upper estimate is needed.

**Nine, ten and eleven cubic deletions.** For a single side, [the transfer](../SquarePacking/CubePacking/SixFace.lean#L98) uses `SixFace.Replay .halfStrip` and $s(k^2-j)=k$. Lean checks the integer inequality $62d\le75j+44$ and proves the [full interval](../SquarePacking/CubePacking/SixFace.lean#L106) from $k^3-d$ through $k^3$. The same half-strip replay serves all three ranges.

- For $j=7$, [Lean combines](../SquarePacking/Finite/SevenDeletions.lean#L77) the [local checks](#seven-deletions) at 11–14 with [de Winter at 15–18 and Vachharajani from 19](grid-deficiency.md#guarantees-for-larger-grids).
- For $j=8$, the [combined result](../SquarePacking/Finite/EightDeletions.lean#L170) uses the [local checks](#eight-deletions) at 17–21 and the [cited equalities](finite-square-packing.md#combined-range) at 16 and from 22.
- For $j=9$, [the theorem](../SquarePacking/CubePacking/ElevenDeletions.lean#L23) assumes the [external planar result](#grid-deficiency-tables) for all $k\ge32$.

### Side three

For **16 cubes** run the full replay and the continuous reductions. The full replay includes the inherited searches and compares all geometric groups with their recorded outputs. The separate Python checks use `z3-solver==4.15.4.0`, compare point arrays with the actual assignments and check the inequalities used in the reductions. The shorter `new` replay covers the final enumeration and four common-face search groups. [16-cube verification guide](../verification/external/sixteen/README.md)

```sh
lake build SquarePacking.CubePacking.Sixteen
bash verification/external/sixteen/verify.sh all
for test in near tilted centres corners incidence; do
  python3 -IBu "verification/external/side-three/$test.py" || exit 1
done
python3 -IBu verification/external/sixteen/local/run.py

# Just the new enumeration and geometric checks
bash verification/external/sixteen/verify.sh new
```

For **19 cubes** only the orientation subdivision is needed. For **17 cubes** use all five subdivisions, the oblique coefficients and the four groups of geometric searches. Its Lean theorem takes four geometric inputs in addition to six certificate hypotheses. For **22 cubes** the Lean proof suffices. [17-cube theorem](../SquarePacking/CubePacking/Seventeen.lean#L52) · [Certificate hypotheses](../SquarePacking/CubePacking/Seventeen.lean#L25)

```sh
# 19 cubes
bash verification/external/side-three-covers/verify.sh orientation

# 17 cubes, including the orientation check above
bash verification/external/side-three-covers/verify.sh
bash verification/external/oblique/verify.sh
```

The [subdivision guide](../verification/external/side-three-covers/README.md) maps each text witness to a Lean predicate. The [oblique checker](../verification/external/oblique/README.md) evaluates polynomial identities and coefficient bounds. The remaining four groups use the [geometric search guide](../verification/external/side-three/README.md), which lists the thirteen programs, their inputs and expected counts. Use Bash, C++17 with signed `__int128` and the undefined-behaviour sanitizer, and Python 3.9+ for the full run.

```sh
bash verification/external/side-three/verify.sh
python3 -m pip install z3-solver==4.15.4.0
dir=verification/external/side-three
for script in near tilted centres corners incidence; do python3 -IBu "$dir/$script.py" || exit 1; done
# Included in the full sixteen-cube replay above.
bash verification/external/sixteen/verify.sh forced-points
```

CI runs the four interval groups independently. [The continuous checks](../verification/external/side-three/README.md#continuous-reductions) also cover the near-horizontal estimates, signed views, junction cases and arrays passed to the searches. These inputs remain external to the [Lean theorem](../SquarePacking/CubePacking/Seventeen.lean).

### Twenty ordinary marks

The lower proof for the more restrictive family supplies both lower bounds. It uses the six planar tests with two axial intervals, and checks all 4,116 incidences against the [Lean definitions](../SquarePacking/Piercing/SideThree/Twenty/Profiles.lean). The [centre and chord proofs](../SquarePacking/Piercing/SideThree/Twenty/Boxes.lean) reduce the twenty-mark cover to five regions. All orientations in those regions are checked by interval subdivision. [Input table](../verification/external/twenty-marks/inputs.txt) · [Checks for each hypothesis](../verification/external/twenty-marks/README.md#what-lean-proves)

```sh
lake build SquarePacking.Piercing.SideThree.Twenty
python3 -m pip install z3-solver==4.15.4.0
dir=verification/external/twenty-marks
python3 -IBu "$dir/reduction.py"
python3 -IBu "$dir/cells.py"
lake env lean --run "$dir/Export.lean" --cells | python3 -IBu "$dir/cells.py" --compare
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
bash "$dir/verify.sh"
```

### Weighted planes

Run the [weighted-plane verifier](../verification/external/weighted-planes/README.md) with Bash and a C++17 compiler supporting signed `__int128` and the undefined-behaviour sanitizer.

```sh
bash verification/external/weighted-planes/verify.sh
```

To check that the supplied weights, first counts and search boxes agree with the Lean definitions, build the Lean module and compare the export in Bash.

```sh
set -o pipefail
dir=verification/external/weighted-planes
lake build SquarePacking.CubePacking.GridCover
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
```

A clean comparison prints no differences. The [workflow](../.github/workflows/verify.yml) runs the external traversal in its own job and the input comparison in the Lean job. The C++ run contributes to the mathematical argument for these five cases. It does not produce a Lean proof term.

### Square-containing sections

[LocalChecks.oneCube](../SquarePacking/CubePacking/SquareSections/LocalChecks.lean) derives `OneCubeBound` from the phase and box tests. Lean projects the [physical sections](../SquarePacking/CubePacking/SquareSections/Band.lean), integrates [affine supports](../SquarePacking/CubePacking/SquareSections/Supports.lean), applies both [square directions](../SquarePacking/CubePacking/Sections/SquareDirections.lean) and uses the [eight-corner theorem](../SquarePacking/CubePacking/SquareSections/IntegratedArea.lean). The [external inequalities](../verification/external/square-sections/arithmetic.py) check the endpoint fibers, support coefficients, depth estimates and rounding. [Counting](../SquarePacking/CubePacking/SquareSections/Counting.lean) uses one regular offset for every cube and plane.

```sh
set -o pipefail
dir=verification/external/square-sections
python3 -m pip install z3-solver==4.15.4.0
python3 -IBu "$dir/arithmetic.py"
lake build SquarePacking.CubePacking.SquareSections
lake env lean --run "$dir/Export.lean" | diff -u "$dir/weights.txt" -
sh "$dir/verify.sh"
```

Python and sanitized C++ each check 201 near-axis phases and the same 210,793-box tree. The runner compares both outputs in full. The direct comparisons and the interval from 117 use this cube argument. The stronger conclusions with planar inputs are listed individually in the catalog. [Replay and arithmetic](../verification/external/square-sections/README.md) · [Packing conclusions](finite-cube-packing.md#twenty-squares-from-114-cubes)

### Dimension seven

The [two-cube theorem](../SquarePacking/HypercubePacking/Seven.lean#L39) takes `Seven.AllocationCover` and `Seven.SimplexCover` as hypotheses. Lean proves that all the closed cells cover the required domains and that their vertex estimates suffice. The C++ programs perform the two traversals, including the outward-rounded arithmetic on the simplex vertices.

Run the [dimension-seven checks](../verification/external/dimension-seven/README.md) in Bash with the same compiler requirements as for weighted planes.

```sh
set -o pipefail
dir=verification/external/dimension-seven
lake build SquarePacking.HypercubePacking.Seven
lake env lean --run "$dir/Export.lean" | diff -u "$dir/inputs.txt" -
bash "$dir/verify.sh"
```

The input comparison covers the allocation parameters, the 42 initial vertices, the depth budget and the quadratic factor. CI compares both implementations to the same [input file](../verification/external/dimension-seven/inputs.txt). The [arithmetic guide](../verification/external/dimension-seven/arithmetic.md) explains how the C++ leaf tests bound the expressions in Lean.

## Checking a side-three result on its own

Each result has its own import. For instance, `lake build SquarePacking.CubePacking.Nineteen` checks the 19-cube deduction without building the 17-cube assignment proof. Run the orientation check above for its finite input. Use [`SquarePacking.CubePacking.Finite`](../SquarePacking/CubePacking/Finite.lean) for all the finite Lean results together.

| Entry module under `SquarePacking.CubePacking` | Argument | Additional input |
| --- | --- | --- |
| [`TwentyTwo`](../SquarePacking/CubePacking/TwentyTwo.lean) | 21 points pierce every closed tile | None |
| [`Nineteen`](../SquarePacking/CubePacking/Nineteen.lean) | 42 marks of total weight 54 and a 43-mark variant | [Orientation cover](../verification/external/side-three-covers/README.md) |
| [`Seventeen`](../SquarePacking/CubePacking/Seventeen.lean) | Classification of tiles missing the edge midpoints and elimination of assignments | [Finite covers, oblique coefficients, `MotionTest` and `FiveGeometry`](../verification/external/side-three/proof.md#scope-of-verification) |
| [`Sixteen`](../SquarePacking/CubePacking/Sixteen.lean) | Forced common face, incidence exhaustion and the eleven-deletion bound | [Shared paths, assignment and cover checks plus `OwnershipChecks`, `BoardChecks` and `RowChecks`](../verification/external/sixteen/README.md#what-lean-proves) |

The [geometry modules](../SquarePacking/CubePacking/Geometry/) prove statements about orthogonal frames, disks and chords. [SideThree](../SquarePacking/CubePacking/SideThree/) contains the shared marks and their incidence estimates. A declaration’s namespace can differ from its import path. For instance, `SquarePacking.CubePacking.Seventeen.three_le_weight` belongs to [`SideThree.Classification`](../SquarePacking/CubePacking/SideThree/Classification.lean#L98). Its proof applies to a single closed tile.

## Optional generators

The [generator guide](../verification/generators/README.md) lists scripts that produce suggested subdivisions and resolution traces. The verification commands above check the subdivisions and coefficients. The Lean build checks the resolution traces. Running the generators replaces those files and is unnecessary for reproducing the proofs.

## Local links and Lean source references

Run `python3 -IB verification/markdown_links.py` to repeat the [local link check](../verification/markdown_links.py) from CI. It checks relative links, images, section headings and explicit anchors in the repository’s Markdown, including new files that Git does not ignore. It skips vendored and upstream pages and makes no network requests.

For a Lean declaration, link to its first line or the start of its doc comment. For example, [`minimumSide_lower`](../SquarePacking/StripMeasure.lean#L18) links to the comment. Use a code label to check the name as well as the line. A descriptive label such as “side bound” can still land on the wrong declaration after an edit. Use a line range for an excerpt from a proof.

## Markdown math on GitHub

Run `python3 -IB verification/markdown_math.py` to repeat the [formatting check](../verification/markdown_math.py) from CI. It skips vendored files and upstream copies.

Use `$...$` for simple expressions and [GitHub’s protected syntax](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions) for punctuation that Markdown can consume, as in ``$`1\,000`$``. Use `\mathrm{dist}` for upright names and `\lvert`, `\rvert` for absolute values in tables. Put display equations in fenced `math` blocks without dollar signs. Use `\lbrace` and `\rbrace` for visible braces, and `\quad` for a wide space. Keep long formulas in separate blocks when they can stand alone. The checker catches fragile escapes and mismatched environments. It does not render the page.
