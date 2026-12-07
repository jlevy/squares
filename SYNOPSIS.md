# Synopsis: The `s(n)` Program

**Date:** 2026-10-01

**Status:** Living document, revised whenever a result lands.

**Owns:** The single technical account of what this project knows, how it knows it, and
what it is doing next.

**Evidence cutoff:** Includes the independently audited T-060 global proof replay of
2026-09-30 and Session 165’s certified $n = 17$ upper endpoint of 2026-10-01. Earlier
record-state and validation revisions are retained in
[Session 128](packing/campaign/agent-sessions/session-128-research-state-rollup.md).

> Every number here also appears in a schema-validated artifact in this repository, or
> is reproducible by a command given in the text, and the artifact is authoritative
> where the two differ.
> `devtools.check_synopsis` enforces that in the gate.

## The Program at a Glance

$s(n)$ is the side of the smallest square that contains $n$ non-overlapping unit
squares, which may be rotated freely.
The program covers every $n$ and goes into most depth where there is recent progress;
$n = 11$, a central case, is now solved at Walter Trump’s exact algebraic side.

This project works under four independent principles, defined at the top level in
[`README.md`](README.md#operating-principles): **Correctness** (Soundness) owns
mathematical truth and may veto promotion; **Process** (Discipline) owns reproducible
research operations and adds only the controls needed to preserve consequential evidence
and handoffs; **Insight** (Creativity) owns hypotheses and strategy but cannot certify
them; and **Efficiency** (Infrastructure) owns stable, measured throughput without
relaxing mathematical assurance.
These are quality dimensions, not session types.
Routine work chooses a workflow and bounded output; a versioned multi-phase session also
declares one primary focus per phase while the other principles continue to constrain
and contribute to the work.

Those principles govern four capabilities built so far:

1. **Know the frontier.** A schema-validated reported and formal claim register for
   every $n \le 324$, reconciled against a dated named-source inventory, with a
   generated reader-first status view and a local archive of the primary literature.
2. **Inspect, check, and verify witnesses.** One interchange accepts supported decimal,
   rational, and algebraic geometry.
   Decimal data can be inspected or numerically checked under explicit arithmetic;
   rational and certified algebraic witnesses can be verified exactly, including field
   irreducibility and unique-root preconditions.
3. **Search, under an experiment contract.** A hypothesis registry with kill criteria
   written before the run, a metric vector, an accept rule, a declared timebox, and a
   ledger generated from the artifacts rather than typed.
4. **Account for what goes wrong.** A defect log with the same discipline as the
   experiment record, because most soundness failures found so far pointed in the
   *flattering* direction and none was caught by the automated gate.

Capability 2 has two promotion boundaries.
Robust rational promotion is built for suitable decimal center-angle poses and may prove
a slightly weaker upper bound by making its side relaxation explicit.
A generic path that infers contacts and certifies an exact solution at the reported
value is built as generic library components but is not exposed as an arbitrary
`Witness/v2` command; certification may still fail for singular, ambiguous, or
ill-conditioned systems.
[What Is Built](#what-is-built) states, component by component, what runs, what its
output may claim, and what remains engineering or mathematics.
Read it before citing any capability here.

### Results and their significance

The core exposition begins with T-018’s visual proof of $s(11) \ge 3.81$, then explains
the threshold charges and dilation argument that strengthen it.
T-026 established the earlier first-party bound
$s(11) \ge 955000 \cdot \sqrt{518400042893309449}/179696714646249 = 3.8264474\ldots$ at
`V3/C3`. T-033 tightens the same retained family to
$s(11) \ge 955000 \cdot \sqrt{2073600042893309449}/359341754646249 = 3.8269975\ldots$ at
`V3/C3`. The exact value is now $s(11) = T = 3.877083590022814\ldots$: T-060’s
independently replayed global lower bound matches T-011’s exact Trump witness.
The $s(11) > 31/8 = 3.875$ of Marc Leonard Overbeck (Kleddamag) remains the earlier
verified T-037 bound, and Wang and Li’s scaling of its certificate,
$s(11) > 3875000000/999999999$ (T-061), a later historical one.
Future research follows the
[payoff policy](docs/project/handoffs/handoff-2026-09-06-post-381-t2-t10-continuation.md#research-payoff-and-exposition):
prioritize substantial bound improvements and methods or theorems that make them
possible.

The
[September 22 external intake](docs/project/reviews/review-2026-09-22-external-square-certificates-integration.md)
verifies Overbeck’s stronger $s(11) > 3.875$ bound and Tokoharu’s rectangle-density
certificates at $s(26) \ge 5.508$ and $s(29) \ge 5.71$, with pinned sources,
mathematical reviews and complete replays.
These now supply the verified Frontier bounds; the records retain literal source reports
and state the verification methods separately.
The
[complete native n11 decision](docs/project/reviews/review-2026-09-22-native-n11-parent-core.md)
adds a distinct interval coverage method for Overbeck’s strict $3.875$ bound (T-037,
`V3/C3`), with no new bound.
[Part II of the n = 11 series](https://squaremath.org/papers/n11-threshold-bound-review.html)
explains that proof and what it inherits.
The
[R052 review of 25 September](docs/project/reviews/review-2026-09-25-n17-guzhou-r052.md)
verifies Guzhou0806’s strict $s(17) > 231001/50000 = 4.62002$, built with AI assistance
on Overbeck’s `v1.0.0` mixed point/threshold architecture, at `V3/C3`. All four of the
source’s replay modes pass here, but both full sweeps are one event-cell method and the
native interval route refuses the certificate at its engine ceilings, so there is no
method-distinct decision.
It supplied the verified Frontier bound for $n = 17$ from 25 to 27 September, about
$0.000229$ above Overbeck’s $461300/99853$. Overbeck’s `v1.1.0` of 26 September then
proved $s(17) > 232001/50000 = 4.64002$, exactly $0.02$ above R052, on the same author’s
architecture extended with weighted thresholds and pairwise-intersecting winning-subset
rules. Both of its complete checkers pass here and agree on all 2,048 intervals, with a
counting surplus of 5,629 units of $10^{-9}$; they share one event-cell method, and the
native parent-core route cannot yet represent the new features, so it is `V3/C3`, and
its [proof review](docs/project/reviews/review-2026-09-27-n17-kleddamag-4640020.md) is a
separate record. It supplied the verified Frontier bound for $n = 17$ on 27 September.
The same day $s(17) > 466001/100000 = 4.66001$ followed, $0.01999$ above it: Overbeck,
building on Squares Project (Joshua Levy), Mira and Guzhou0806, an exact
weighted-certificate proof over 2,168 orientation intervals on the same two checkers.
Both pass here and agree on every interval, with a counting surplus of 54,340 units of
$10^{-9}$, again at `V3/C3`. It supplied the verified Frontier bound for $n = 17$ from
27 to 29 September; its
[proof review](docs/project/reviews/review-2026-09-27-n17-kleddamag-466001.md) is a
separate record.
Guzhou0806’s R068 of 28 September, continuing that charge with one added
four-site point orbit over 4,991 intervals, proves $s(17) > 116511/25000 = 4.66044$,
exactly $0.00043$ higher; its two checkers’ complete replays pass here and agree with
the published ledgers, at `V3/C3`, and it supplied the verified bound until 5 October
([review](docs/project/reviews/review-2026-09-28-n17-guzhou-r067-r068.md)). R067,
$233009/50000$, was replayed beside it.
Guzhou0806’s R071 of 30 September keeps R068’s charge and rebuilds its cores over 5,114
intervals for $s(17) > 18641771/4000000 = 4.66044275$, $11/4000000$ higher; its complete
replay passed here on 5 October at `V3/C3`, and it supplies the verified bound now,
$0.0151$ below Bidwell’s packing
([review](docs/project/reviews/review-2026-10-05-guzhou-r071.md)). Each now has an entry
in the results register (`T-038` to `T-043`, and `T-093`), which since 29 September 2026
holds every result by others that this record acts on, with the source’s credit beside
this repository’s `V` and `C`.

The same intake took in three more sources.
Evan Daniel’s `evand/square-packing`, building on Sam Burns’s and Gustavo Massaccesi’s
weighted exact-rational covering method, proves $s(32) = 6$ by a zero-margin weighted
closed cover of $[0,6]^2$, at `V3/C3` on complete replays here of its exact checker and
its binary64-enclosure `zmx2`, which share their author, point test and symmetry fold
and differ in how they close germs, and $s(12) \ge 15680/3951$ at `V3/C3`; its
$s(21) \ge 5000/1001$ was superseded by the same author’s mixed covers of 27 September,
weighted points plus mass on interior grid-line segments, which prove $s(21) = 5$ and
$s(45) = 7$, both `V3/C3`. Its case-free proof of Bentz’s $s(13) = 4$ was kernel-checked
in Lean here on 30 September and is recorded under T-006. The rectangle-density
certificates of Hiroaki Hosono (wand125), 44 as of 27 September, 50 standing as of 28
September and raised again on 1 October for $n = 18$ to $95$, built with Tokoharu’s
solver and decided by Tokoharu’s reviewed interval verifier, are verified by complete
replays here at 37 counts (T-045, T-070, T-074) and reported at the others until their
replays run. Hosono’s point-only routes to $s(21) = 5$ and $s(45) = 7$, both verified
here as second certificates, and his $s(50) \ge 37/5$, verified here by a complete
replay, followed on 28 September.
Guzhou0806’s continuation of R052, $s(17) > 4.62003$, superseded by `v1.1.0`, is
retained as a publication record.
The [results register](packing/frontier/RESULTS.md) and the site’s
[results table](https://squaremath.org/results.html) give the credit for each.
The rungs above are the register’s, under the ladder in force since 2026-09-30. Dated
sections further down keep the rungs they were written with;
[`epistemics.md`](epistemics.md#what-changed-on-2026-09-30) says how the two ladders
correspond.

Every result this project has registered, in the reading order its significance scores
set. The full claims, the rationale behind each score, and the next evidence-improving
action for each are in [`frontier/RESULTS.md`](packing/frontier/RESULTS.md); the `V`,
`C` and `S` axes are defined in [`epistemics.md`](epistemics.md).

<!-- BEGIN GENERATED: results-headline (devtools.render_results_headline) -->

| Result | `n` | [`V`](epistemics.md#verification) | [`C`](epistemics.md#confirmation) | [`S`](epistemics.md#significance-and-novelty) | [Novelty](epistemics.md#significance-and-novelty) | What it establishes |
| --- | --- | --- | --- | --- | --- | --- |
| [T-018](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `apparently-novel` | s(11) >= 381/100, by this project’s weighted fractional unavoidable-set certificate at container side 381/100 = 3.81. |
| [T-022](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `apparently-novel` | s(11) >= 38100*sqrt(8100042893309449)/899996306539 = 3.810025723614703, proved by an exact dilation-limit corollary of T-018’s retained certificate. |
| [T-024](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `apparently-novel` | s(11) >= 3175000*sqrt(518400042893309449)/598960960743657 = 3.816609502788862, proved by an exact dilation-limit corollary of T-018’s retained atoms re-certified on a finer direction net. |
| [T-025](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `apparently-novel` | s(11) >= 191/50 = 3.82, by a threshold certificate: 584 point atoms of mass 271052551/31250000 and 320 threshold atoms, every one 2-of-3, of budget 143352577/62500000, on the D4-symmetric site set at shrunken side 9977/10000 and the 181-direction net. |
| [T-026](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `apparently-novel` | s(11) >= 955000*sqrt(518400042893309449)/179696714646249 = 3.826447410572939, proved by an exact dilation-limit corollary of T-025’s threshold certificate re-certified on a finer direction net. |
| [T-037](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `previously-published` | s(11) > 31/8 = 3.875, by Marc Leonard Overbeck’s 11-squares-certified-bound v1.0.2 release of 22 September 2026. |
| [T-060](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S5` | `previously-published` | `s(11) = T = (6u+4)/(1+2u−u²) = 3.8770835900228141773078970601…`, where `u` is the unique root in `(9/25, 37/100)` of `5u⁸−10u⁷−2u⁶+14u⁵+12u⁴−6u³+2u²+2u−1 = 0`. |
| [T-367](packing/frontier/RESULTS.md) | 27 | `V3` | `C3` | `S5` | `previously-published` | `s(27) = 5 + √2/2 ≈ 5.70710678118654752440084436210485…`, closing the open case `n = 27` under unrestricted unit-square packing with independent rotations, disjoint open interiors, and boundary contact allowed. |
| [T-153](packing/frontier/RESULTS.md) | 17 | `V0` | `C1` | `S5` | `previously-published` | Marc Leonard Overbeck (Kleddamag) claims, as a candidate proof, that `s(17) = L = 4.67553009360455095163…`, the side of John Bidwell’s 1998 packing of seventeen unit squares, with the squares closed, independently rotated and allowed to touch. |
| [T-154](packing/frontier/RESULTS.md) | 17 | `V3` | `C1` | `S5` | `previously-published` | Oscar Fitzharding reports a Lean 4 proof that John Bidwell’s 1998 packing of seventeen unit squares is optimal: `s(17) = 4.67553009360455095163…`, T-153’s value L. |
| [T-194](packing/frontier/RESULTS.md) | 19 | `V0` | `C1` | `S5` | `previously-published` | Oscar Fitzharding reports a Lean 4 proof that Robert Wainwright’s 1979 packing of nineteen unit squares is optimal: s(19) = 3 + (4/3)√2 = 4.885618083164126731735584965612…. |
| [T-245](packing/frontier/RESULTS.md) | 12 | `V0` | `C0` | `S5` | `previously-published` | Jatloe reports a Lean 4 proof that twelve unit squares need a square of side 4, so that the 4 x 3 grid is optimal: s(12) = 4. |
| [T-010](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S4` | `apparently-novel` | s(11) >= 2 + 4/sqrt(5), by a source-distinct repair of Stromquist 2003’s Figure 14 point set: the replacement G' = (79/100, 37/20) restores the complete Figure 13 localization, A-triple forcing, repaired unavoidability, and 3+9 capacity chain, certified exactly. |
| [T-017](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S4` | `apparently-novel` | s(12) >= 99/25, by this project’s weighted fractional unavoidable-set certificate at container side 99/25 = 3.96. |
| [T-019](packing/frontier/RESULTS.md) | 17, 18, 19 | `V3` | `C3` | `S4` | `apparently-novel` | s(17) >= 459/100, and s(18) >= 459/100 and s(19) >= 459/100, from this project’s weighted fractional unavoidable-set certificate at container side 459/100 = 4.59. |
| [T-020](packing/frontier/RESULTS.md) | 19, 20, 21 | `V3` | `C3` | `S4` | `apparently-novel` | s(19) >= 24/5, s(20) >= 24/5 and s(21) >= 24/5, from this project’s weighted fractional unavoidable-set certificate at container side 24/5 = 4.80. |
| [T-047](packing/frontier/RESULTS.md) | 11, 26, 27, 28, 29, 30, 31 | `V3` | `C3` | `S4` | `previously-published` | s(11) >= 381/100, s(26) >= 1377/250 and s(29) >= 571/100, by Tokoharu’s rectangle-density certificates of 22 September 2026. |
| [T-051](packing/frontier/RESULTS.md) | 32 | `V3` | `C3` | `S4` | `previously-published` | s(32) = 6: the lower half by Evan Daniel’s weighted closed cover of 26 September 2026, the upper half by the 6 x 6 grid. |
| [T-052](packing/frontier/RESULTS.md) | 21 | `V3` | `C3` | `S4` | `previously-published` | s(21) = 5: the lower half by Evan Daniel’s mixed cover of 27 September 2026, the upper half by the 5 x 5 grid. |
| [T-064](packing/frontier/RESULTS.md) | 33, 46, 61, 78, 97, 118, 141, 166, 193, 222, 253, 286, 321 | `V3` | `C3` | `S4` | `previously-published` | Evan Daniel’s theorem s(k^2 - 3) = k for every integer k >= 6, dated 29 September 2026 by the source and public in its repository on 30 September: the lower half by one family of periodic measures, the upper half by the k x k grid. |
| [T-362](packing/frontier/RESULTS.md) | 53, 55, 56, 57, 58, 93, 132, 133 | `V3` | `C3` | `S4` | `previously-published` | Eight cut-and-insert rectangle-density lower-bound certificates from JoostdeWinter/square-packing (5 December 2026, jlevy/squares#1134) prove strict rational lower bounds across eight counts: s(53) > 76379974997/10000000000 = 7.6379974997, s(55) > 7746685803/1000000000 = 7.746685803, s(56) > 78210490767/10000000000 = 7.8210490767, s(57) > 78873343113/10000000000 = 7.8873343113, s(58) > 7951759/1000000 = 7.951759, s(93) > 49468504101/5000000000 = 9.8937008202, s(132) > 116518905809/10000000000 = 11.6518905809, and s(133) > 116841231317/10000000000 = 11.6841231317. |
| [T-081](packing/frontier/RESULTS.md) | 21, 32, 45, 60, 77, 96, 117, 140, 165, 192, 221, 252, 285, 320 | `V0` | `C1` | `S4` | `previously-published` | Evan Daniel’s theorem s(k^2 - 4) = k for every integer k >= 5, published in his repository on 3 October 2026: the lower half at k = 5, 6 and 7 by his s(21), s(32) and s(45) certificates, and at every k >= 8 by one family of periodic measures; the upper half by the k x k grid. |
| [T-163](packing/frontier/RESULTS.md) | 211, 241, 273, 307 | `V3` | `C1` | `S4` | `previously-published` | Kevin Fang states two theorems, with their proofs, in a note, draft v0.9 of 18 October 2026, published on Zenodo: Theorem 1, s(n^2 - n + 1) < n for every integer n >= 15; and Theorem 2, s(n^2 - n + F(n)) < n with F(n) = 1 + max{p + 2q : 16p + 21q <= n - 15} over integers p, q >= 0. |
| [T-180](packing/frontier/RESULTS.md) | 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323 | `V0` | `C1` | `S4` | `previously-published` | For every non-square integer N >= 49, with k = floor(sqrt(N)), Hiroaki Hosono (wand125) reports s(N) >= a(N) = k + sup{delta in (0, 1] : (k + delta)^2 - 4 S*(delta) < N}, where S*(delta) is the largest of 34 certified savings alpha_i delta + beta_i, exact rationals, over the intervals of delta that contain it. |
| [T-298](packing/frontier/RESULTS.md) | 44, 59, 76, 95, 116, 139, 164, 191, 220, 251, 284, 319 | `V0` | `C1` | `S4` | `previously-published` | Mohsen Khalili and Sara Gharabaghi’s theorem s(k^2 - 5) = k for every integer k >= 7, published on 13 November 2026: the lower half at k = 7, 8 and 9 by the s(44), s(59) and s(76) certificates, and at every k >= 10 by one family of periodic measures; the upper half by the k x k grid. |
| [T-001](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `apparently-novel` | Sixteen points make [0, 4426213/1000000]^2 unavoidable for open squares of side above one, so s(17) >= 4426213/1000000 = 4.426213. |
| [T-002](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `apparently-novel` | s(18) >= 4426213/1000000, by monotonicity from T-001 (a packing of 18 unit squares contains a packing of 17). |
| [T-004](packing/frontier/RESULTS.md) | 46 | `V3` | `C3` | `S3` | `previously-published` | Bentz 2010, Theorem 8: the printed 45-point unavoidable-set argument for s(46) >= 7 is correct as printed, machine-audited in full. |
| [T-006](packing/frontier/RESULTS.md) | 13 | `V3` | `C3` | `S3` | `previously-published` | s(13) = 4 (Bentz 2010, Theorem 9). |
| [T-008](packing/frontier/RESULTS.md) | 46 | `V3` | `C3` | `S3` | `previously-published` | s(46) = 7: the lower half by T-004’s audited unavoidable set, the upper half by the exact 7 x 7 grid packing of 46 squares. |
| [T-009](packing/frontier/RESULTS.md) | 29 | `V3` | `C3` | `S3` | `apparently-novel` | s(29) <= 5.93383346267692918974379895098, by a Krawczyk interval certificate over the retained rational 29-square witness at a declared relaxation of 1e-20. |
| [T-012](packing/frontier/RESULTS.md) | 5 | `V3` | `C3` | `S3` | `apparently-novel` | Goebel’s n = 5 optimal packing is not infinitesimally rigid but is second-order rigid at fixed side: the cone of infinitesimal motions is exactly the middle square’s rotation about its own centre, and that one direction is refused at second order by a verified non-negative self-stress, all exactly over Q(sqrt 2). |
| [T-013](packing/frontier/RESULTS.md) | 40 | `V3` | `C3` | `S3` | `apparently-novel` | Goebel’s n = 40 packing is infinitesimally flexible -- seven verified independent first-order flexes turn the sixteen-square tilted block -- and every retained flex is refused at second order by a verified non-negative self-stress, exactly over Q(sqrt 2), so no first-order argument can establish rigidity here. |
| [T-014](packing/frontier/RESULTS.md) | 5 | `V3` | `C3` | `S3` | `apparently-novel` | For s = 2 + sqrt(2)/2 and Goebel’s labeled pose P0 in C = (R^2 x S^1)^5, P0 is an isolated point of Feas(s) -- closed unit squares in [0, s]^2, pairwise disjoint interiors -- equivalently there is no nonconstant continuous feasible path from P0 and no sequence of distinct feasible poses converging to it; hence the n = 5 optimum is rigid at fixed side in the catalogue’s sense. |
| [T-015](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) >= 22529/5000 = 4.5058, by Massaccesi’s 168-atom fractional unavoidable-set certificate on Burns’s architecture: total mass 203/12 < 17 and mass at least 1 in every closed unit square of [0, 22529/5000]^2, reduced exactly to 181 rational directions and finitely many event cells. |
| [T-016](packing/frontier/RESULTS.md) | 18, 19 | `V3` | `C3` | `S3` | `previously-published` | s(18) >= 22529/5000 and s(19) >= 22529/5000, by monotonicity from T-015 (a packing of n >= 17 unit squares contains a packing of 17). |
| [T-021](packing/frontier/RESULTS.md) | 20, 21 | `V3` | `C3` | `S3` | `apparently-novel` | s(20) >= 97/20 and s(21) >= 97/20, from this project’s weighted fractional unavoidable-set certificate at container side 97/20 = 4.85. |
| [T-023](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S3` | `apparently-novel` | At q = 96/25, if four distinct unit squares have selected strict cores of side B = 9977/10000 containing, respectively, the four closed rational patches in arms.endpoint.footprint_union of the retained exp143 receipt, at most five further unit squares fit. |
| [T-027](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `apparently-novel` | s(18) >= 467/100 = 4.67, from this project’s weighted fractional unavoidable-set certificate at container side 467/100. |
| [T-028](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `apparently-novel` | s(18) >= 187/40 = 4.675, from this project’s weighted fractional unavoidable-set certificate at container side 187/40. |
| [T-029](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `apparently-novel` | s(18) >= 1871/400 = 4.6775, from this project’s weighted fractional unavoidable-set certificate at container side 1871/400. |
| [T-030](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `apparently-novel` | s(18) >= 4679/1000 = 4.679, from this project’s weighted fractional unavoidable-set certificate at container side 4679/1000. |
| [T-032](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) >= 461300/99999 = 4.61304613 …, by Guzhou0806’s R012 parent-angle certificate of 20 September 2026. |
| [T-033](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S3` | `apparently-novel` | s(11) >= 955000*sqrt(2073600042893309449)/359341754646249 = 3.826997548829543624, proved by an exact dilation-limit corollary of T-025’s threshold certificate re-certified on the 2880-step direction net. |
| [T-034](packing/frontier/RESULTS.md) | 21 | `V3` | `C3` | `S3` | `apparently-novel` | s(21) >= 122/25, from this project’s weighted fractional unavoidable-set certificate at container side 122/25 = 4.88. |
| [T-035](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S3` | `apparently-novel` | Every packing of eleven unit squares in a square container, six at orientation 0 and five sharing one orientation modulo pi/2 with half-tangent in [91442076901/250000000000, 73154061521/200000000000] (an interval containing [t* - 10^-6, t* + 10^-6] for Trump’s exact half-tangent t* = 0.365769307604677 …), whose side is at most the rational U_hi of the certificate header (U_hi - U = 2.03e-45), lies, after the quarter turn that puts its tilted centroid in the closed upper-right quadrant and the relabelling that orders each class by x + y/4, strictly within rho = 808514697/200000000000 of Trump’s labelled image (rotation 1, labels [3,4,2,5,0,1,8,10,6,9,7]) in every centre coordinate, with every tilted orientation within 2.0e-6 radians of Trump’s; every other packing in the family has side greater than U_hi. |
| [T-038](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) > 461300/99853 = 4.6197910929 …, by Marc Leonard Overbeck’s 17-squares-certified-bound v1.0.0 release of 21 September 2026. |
| [T-039](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) > 231001/50000 = 4.62002, by Guzhou0806 / N17 project’s R052 release of 25 September 2026. |
| [T-040](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) > 232001/50000 = 4.64002, by Marc Leonard Overbeck’s 17-squares-certified-bound v1.1.0 release of 26 September 2026. |
| [T-041](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) > 466001/100000 = 4.66001, by the bounds/4.66001/ package of Marc Leonard Overbeck’s 17-squares-certified-bound, published untagged on 27 September 2026. |
| [T-043](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S3` | `previously-published` | s(17) > 116511/25000 = 4.66044, by Guzhou0806 / N17 project’s R068 release of 28 September 2026, continuing Marc Leonard Overbeck’s public 4.66001 charge (T-041). |
| [T-044](packing/frontier/RESULTS.md) | 26, 29, 39, 40, 41, 52, 53, 54, 55, 56, 57, 68, 69, 70, 71, 72, 73 | `V3` | `C3` | `S3` | `previously-published` | Ten exact weighted point certificates in wand125/square-packing-bounds, of 22 September 2026, prove s(26) >= 109/20, s(29) >= 557/100, s(39) >= 13/2, s(40) >= 13/2, s(53) >= 369/50, s(55) >= 377/50, s(56) >= 381/50, s(69) >= 841/100, s(70) >= 171/20 and s(72) >= 861/100. |
| [T-045](packing/frontier/RESULTS.md) | 18, 19, 20, 26, 27, 28, 30, 31, 32, 40, 61, 75, 76, 77, 78 | `V3` | `C3` | `S3` | `previously-published` | Twelve rectangle-density certificates in wand125/square-packing-bounds, added on 26 and 27 September 2026, prove s(18) >= 939/200, s(19) >= 963/200, s(20) >= 979/200, s(26) >= 553/100, s(27) >= 28/5, s(30) >= 1173/200, s(31) >= 148/25, s(32) >= 119/20, s(40) >= 1339/200, s(61) >= 199/25, s(75) >= 889/100 and s(78) >= 1791/200. |
| [T-046](packing/frontier/RESULTS.md) | 18, 19, 20, 26, 27, 28, 29, 30, 31, 37, 38, 39, 40, 41, 42, 43, 44, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 86, 88, 89, 90, 91, 94, 95 | `V3` | `C3` | `S3` | `previously-published` | wand125/square-packing-bounds reports one standing rectangle-density certificate for each of 48 counts from n = 18 to n = 95, added or raised between 26 and 28 September 2026. |
| [T-048](packing/frontier/RESULTS.md) | 50, 51 | `V3` | `C3` | `S3` | `previously-published` | s(50) >= 37/5 = 7.4, by Hiroaki Hosono’s mixed rectangle-density certificate of 28 September 2026. |
| [T-049](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S3` | `previously-published` | s(12) >= 15680/3951 = 3.9686155 …, by Evan Daniel’s weighted point certificate, published on 25 August 2026 and first seen here on 27 September. |
| [T-050](packing/frontier/RESULTS.md) | 21 | `V3` | `C3` | `S3` | `previously-published` | s(21) >= 5000/1001 = 4.995004995 …, by Evan Daniel’s weighted point certificate of 23 September 2026. |
| [T-053](packing/frontier/RESULTS.md) | 45 | `V3` | `C3` | `S3` | `previously-published` | s(45) = 7: the lower half by Evan Daniel’s mixed cover of 27 September 2026, the upper half by the 7 x 7 grid. |
| [T-056](packing/frontier/RESULTS.md) | 68, 102, 103, 105, 106, 110, 123, 130, 131, 132, 152, 154, 155, 156, 172, 177, 180, 181, 182, 199, 206, 207, 208, 209, 210, 228, 236, 237, 238, 239, 240, 241, 259, 263, 268, 269, 270, 271, 272, 273, 292, 297, 301, 302, 303, 304, 305, 306, 307 | `V3` | `C3` | `S3` | `previously-published` | For each of 49 counts n from 68 to 307, s(n) is at most the verified upper bound its case record carries, from Francisco Couzo’s packings as published on 27 September 2026. |
| [T-057](packing/frontier/RESULTS.md) | 211 | `V3` | `C3` | `S3` | `previously-published` | s(211) <= 14.99796070496771500150 < 15, by Joost de Winter’s packing of 16 September 2026: 211 unit squares in a square of that side. |
| [T-062](packing/frontier/RESULTS.md) | 60 | `V3` | `C3` | `S3` | `previously-published` | s(60) = 8: the lower half by Evan Daniel’s mixed cover of 28 September 2026, the upper half by the 8 x 8 grid. |
| [T-063](packing/frontier/RESULTS.md) | 61 | `V3` | `C3` | `S3` | `previously-published` | s(61) = 8, as a corollary of s(60) = 8 (T-062), which Evan Daniel published with it on 28 September 2026. |
| [T-066](packing/frontier/RESULTS.md) | 59 | `V3` | `C3` | `S3` | `previously-published` | s(59) = 8: the lower half by Hiroaki Hosono’s mixed cover of 1 October 2026, the upper half by the 8 x 8 grid. |
| [T-067](packing/frontier/RESULTS.md) | 77, 78 | `V3` | `C3` | `S3` | `previously-published` | s(77) = 9: the lower half by Hiroaki Hosono’s mixed cover of 1 October 2026, the upper half by the 9 x 9 grid. |
| [T-068](packing/frontier/RESULTS.md) | 19, 20, 26, 27, 28, 29, 30, 31, 38, 39, 40, 41, 42, 43, 44, 53, 54, 55, 56, 66, 68, 69, 70, 74, 75, 76, 86, 87, 88, 89, 90, 93, 94, 95 | `V3` | `C3` | `S3` | `previously-published` | Thirty-four rectangle-density certificates of wand125/square-packing-bounds, one at each of 34 counts from n = 19 to n = 95, published between 29 September and 1 October 2026, prove the values below. |
| [T-069](packing/frontier/RESULTS.md) | 37, 65, 66, 90, 92 | `V3` | `C3` | `S3` | `previously-published` | Five rectangle densities of wand125/square-packing-bounds, checked at coverage one and published between 29 September and 1 October 2026, prove s(37) >= 161/25 = 6.44, s(65) >= 167/20 = 8.35, s(66) >= 421/50 = 8.42, s(90) >= 48/5 = 9.6 and s(92) >= 969/100 = 9.69. |
| [T-070](packing/frontier/RESULTS.md) | 29, 38, 39, 41, 42, 43, 44, 51, 52, 53, 54, 55, 57, 59, 60, 67, 68, 69, 70, 71, 72, 73, 74, 86, 95 | `V3` | `C3` | `S3` | `previously-published` | Sixteen rectangle-density certificates in wand125/square-packing-bounds, added or raised on 27 and 28 September 2026, prove s(29) >= 579/100, s(38) >= 327/50, s(39) >= 663/100, s(41) >= 1351/200, s(51) >= 2977/400, s(52) >= 1507/200, s(53) >= 1519/200, s(57) >= 1567/200, s(59) >= 198/25, s(67) >= 1691/200, s(69) >= 343/40, s(71) >= 1737/200, s(72) >= 437/50, s(73) >= 439/50, s(86) >= 1871/200 and s(95) >= 49209/5000. |
| [T-071](packing/frontier/RESULTS.md) | 84, 85, 86, 87 | `V3` | `C3` | `S3` | `previously-published` | Two rectangle densities of wand125/square-packing-bounds, checked at coverage one and published on 2 October 2026, prove s(84) >= 47/5 = 9.4 and s(85) >= 471/50 = 9.42. |
| [T-072](packing/frontier/RESULTS.md) | 76 | `V3` | `C3` | `S3` | `previously-published` | s(76) >= 447/50 = 8.94, by a rectangle density of wand125/square-packing-bounds checked at coverage one, published on 2 October 2026. |
| [T-073](packing/frontier/RESULTS.md) | 83, 101, 102, 103, 104, 105 | `V3` | `C3` | `S3` | `previously-published` | Two measures of points, segments and rectangles that wand125/square-packing-bounds published on 2 October 2026 prove s(101) >= 257/25 = 10.28 and s(83) >= 187/20 = 9.35. |
| [T-074](packing/frontier/RESULTS.md) | 19, 20, 26, 27, 28, 29, 30, 31, 38, 39, 40, 41, 42, 43, 44, 53, 54, 55, 56, 57, 58, 68, 69, 70, 74, 75, 88, 89, 93, 94, 95 | `V3` | `C3` | `S3` | `previously-published` | Twenty-nine rectangle-density certificates in wand125/square-packing-bounds, raised or added between 29 September and 1 October 2026, prove s(19) >= 1927/400, s(20) >= 1959/400, s(26) >= 2213/400, s(27) >= 1127/200, s(28) >= 2289/400, s(29) >= 2319/400, s(30) >= 47/8, s(31) >= 2381/400, s(38) >= 1309/200, s(39) >= 1327/200, s(40) >= 67/10, s(41) >= 169/25, s(42) >= 1363/200, s(43) >= 551/80, s(44) >= 2777/400, s(53) >= 3043/400, s(54) >= 3069/400, s(55) >= 617/80, s(56) >= 3113/400, s(68) >= 851/100, s(69) >= 1717/200, s(70) >= 69/8, s(74) >= 3539/400, s(75) >= 89/10, s(88) >= 3791/400, s(89) >= 1913/200, s(93) >= 3889/400, s(94) >= 1961/200 and s(95) >= 49259/5000. |
| [T-075](packing/frontier/RESULTS.md) | 83, 85, 86, 87, 88, 91, 92, 93, 96 | `V3` | `C3` | `S3` | `previously-published` | Six rectangle-density certificates that wand125/square-packing-bounds published on the afternoon of 2 October 2026 prove s(83) >= 937/100 = 9.37, s(85) >= 473/50 = 9.46, s(87) >= 237/25 = 9.48, s(91) >= 97/10 = 9.7, s(92) >= 39/4 = 9.75 and s(96) >= 249/25 = 9.96. |
| [T-076](packing/frontier/RESULTS.md) | 82 | `V3` | `C3` | `S3` | `previously-published` | A measure of points, segments and rectangles that wand125/square-packing-bounds published on 2 October 2026 proves s(82) >= 233/25 = 9.32. |
| [T-077](packing/frontier/RESULTS.md) | 20, 42, 70 | `V3` | `C3` | `S3` | `previously-published` | Three rectangle-density certificates in wand125/square-packing-bounds, raised on 2 October 2026, prove s(20) >= 49/10 = 4.9, s(42) >= 2731/400 = 6.8275 and s(70) >= 3451/400 = 8.6275. |
| [T-079](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S3` | `apparently-novel` | s(12) >= 15680000/3949423 = 3.97020020 …, by re-weighting Evan Daniel’s 1,736 points. |
| [T-080](packing/frontier/RESULTS.md) | 101, 102, 103, 104, 105 | `V3` | `C3` | `S3` | `previously-published` | A measure of points, segments and rectangles that wand125/square-packing-bounds published on 2 October 2026 proves s(101) >= 257/25 = 10.28. |
| [T-082](packing/frontier/RESULTS.md) | 51, 52, 55, 58, 69, 70, 71, 73, 74, 75, 76, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96 | `V3` | `C3` | `S3` | `previously-published` | Twenty-two rectangle densities of wand125/square-packing-bounds, checked at coverage one and published on 3 October 2026, prove s(51) >= 373/50 = 7.46, s(52) >= 151/20 = 7.55, s(55) >= 966/125 = 7.728, s(58) >= 1581/200 = 7.905, s(69) >= 2153/250 = 8.612, s(70) >= 3459/400 = 8.6475, s(71) >= 1741/200 = 8.705, s(73) >= 8809/1000 = 8.809, s(74) >= 3547/400 = 8.8675, s(75) >= 223/25 = 8.92, s(76) >= 224/25 = 8.96, s(86) >= 19/2 = 9.5, s(87) >= 191/20 = 9.55, s(88) >= 48/5 = 9.6, s(89) >= 193/20 = 9.65, s(90) >= 389/40 = 9.725, s(91) >= 39/4 = 9.75, s(92) >= 977/100 = 9.77, s(93) >= 493/50 = 9.86, s(94) >= 248/25 = 9.92, s(95) >= 249/25 = 9.96 and s(96) >= 997/100 = 9.97. |
| [T-083](packing/frontier/RESULTS.md) | 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323 | `V3` | `C3` | `S3` | `previously-published` | For every nonsquare integer 8 <= N <= 324, Karakuş 2026, Corollary 6.2 gives s(N) >= 1/2 + sqrt(N - floor(sqrt(N)) + 1/4), which is strictly above sqrt(N). |
| [T-084](packing/frontier/RESULTS.md) | 8, 15, 24, 35, 48, 63, 80, 99, 120, 143, 168, 195, 224, 255, 288, 323 | `V3` | `C3` | `S3` | `previously-published` | s(k^2 - 1) = k for every integer k >= 3: Karakuş 2026, Corollary 1.2. |
| [T-085](packing/frontier/RESULTS.md) | 10-324 | `V3` | `C3` | `S3` | `previously-published` | Lemma 1 of Nagamochi 2005 -- every square of side in (1, 1.01] inside [0,a] x [0,b] scores more than one against the paper’s unavoidable set -- is false for every container with a > 3 and b > 2. |
| [T-086](packing/frontier/RESULTS.md) | 7, 14, 23, 34, 47, 62, 79, 98, 119, 142, 167, 194, 223, 254, 287, 322 | `V3` | `C3` | `S3` | `previously-published` | s(k^2 - 2) = k for every integer k >= 2: chelokot’s Lean theorem Records.NearSquare.squareMinusTwo_isMinimumSide, kernel-checked here. |
| [T-090](packing/frontier/RESULTS.md) | 42, 43, 44, 51, 56, 57, 67, 69, 72, 75, 84, 86, 88, 93, 94, 95, 96 | `V3` | `C3` | `S3` | `previously-published` | Sixteen rectangle densities of wand125/square-packing-bounds, checked at coverage one and published on 3 and 4 October 2026, prove s(42) >= 2739/400 = 6.8475, s(43) >= 2763/400 = 6.9075, s(44) >= 2789/400 = 6.9725, s(51) >= 747/100 = 7.47, s(56) >= 3121/400 = 7.8025, s(57) >= 3149/400 = 7.8725, s(67) >= 339/40 = 8.475, s(69) >= 431/50 = 8.62, s(72) >= 219/25 = 8.76, s(75) >= 447/50 = 8.94, s(84) >= 3763/400 = 9.4075, s(86) >= 9503/1000 = 9.503, s(88) >= 769/80 = 9.6125, s(93) >= 247/25 = 9.88, s(94) >= 497/50 = 9.94 and s(95) >= 1993/200 = 9.965. |
| [T-091](packing/frontier/RESULTS.md) | 53, 54, 58, 70, 71, 72, 73, 76, 87, 88, 89, 90, 91, 92, 93, 94, 95 | `V3` | `C3` | `S3` | `previously-published` | Twelve rectangle densities of wand125/square-packing-bounds, checked at coverage one and published on 4 October 2026, after those of T-090, prove s(53) >= 3051/400 = 7.6275, s(54) >= 1537/200 = 7.685, s(58) >= 1587/200 = 7.935, s(70) >= 3463/400 = 8.6575, s(71) >= 8721/1000 = 8.721, s(73) >= 8813/1000 = 8.813, s(76) >= 1793/200 = 8.965, s(87) >= 479/50 = 9.58, s(88) >= 481/50 = 9.62, s(90) >= 973/100 = 9.73, s(91) >= 781/80 = 9.7625 and s(94) >= 199/20 = 9.95. |
| [T-092](packing/frontier/RESULTS.md) | 208, 209, 228, 263, 272, 303, 306 | `V3` | `C3` | `S3` | `previously-published` | For seven counts, s(n) is at most the bound certified here from Francisco Couzo’s packing as published on 3 October 2026: s(208) <= 14.926534459703512, s(209) <= 14.953939011860643, s(228) <= 15.604602454552252, s(263) <= 16.742270262031792, s(272) <= 16.968165867864400, s(303) <= 17.924341009860250 and s(306) <= 17.963438139777141. |
| [T-094](packing/frontier/RESULTS.md) | 67, 84 | `V3` | `C3` | `S3` | `previously-published` | Two rectangle densities of wand125/square-packing-bounds, checked at coverage one and published on 5 October 2026, prove s(67) >= 212/25 = 8.48 and s(84) >= 9411/1000 = 9.411. |
| [T-095](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S3` | `previously-published` | s(12) >= 7943/2000 = 3.9715, by squarepacker (Ryu Sungjoon) after Evan Daniel and this project’s Route B (T-079), published on 5 October 2026 as release v1.1 of squarepacker/s12-lower-bound and reported on jlevy/squares#363. |
| [T-096](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 5 October 2026, proves s(18) >= 47/10 = 4.7. |
| [T-097](packing/frontier/RESULTS.md) | 66 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one and published on 5 October 2026, after those of T-094, proves s(66) >= 843/100 = 8.43. |
| [T-099](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(18) >= 588/125 = 4.704. |
| [T-100](packing/frontier/RESULTS.md) | 19 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(19) >= 48229/10000 = 4.8229. |
| [T-102](packing/frontier/RESULTS.md) | 18 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(18) >= 941/200 = 4.705. |
| [T-103](packing/frontier/RESULTS.md) | 19 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(19) >= 193/40 = 4.825. |
| [T-104](packing/frontier/RESULTS.md) | 20 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(20) >= 981/200 = 4.905. |
| [T-105](packing/frontier/RESULTS.md) | 26 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(26) >= 1109/200 = 5.545. |
| [T-106](packing/frontier/RESULTS.md) | 27 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(27) >= 11287/2000 = 5.6435. |
| [T-107](packing/frontier/RESULTS.md) | 28 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(28) >= 1147/200 = 5.735. |
| [T-108](packing/frontier/RESULTS.md) | 29 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(29) >= 581/100 = 5.81. |
| [T-109](packing/frontier/RESULTS.md) | 30 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(30) >= 11767/2000 = 5.8835. |
| [T-110](packing/frontier/RESULTS.md) | 39 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(39) >= 133/20 = 6.65. |
| [T-111](packing/frontier/RESULTS.md) | 41 | `V3` | `C3` | `S3` | `previously-published` | A rectangle density of wand125/square-packing-bounds, checked at coverage one on a net it declares and published on 6 October 2026, proves s(41) >= 271/40 = 6.775. |
| [T-113](packing/frontier/RESULTS.md) | 108, 126, 129, 130, 154, 155, 180, 209, 238, 303 | `V3` | `C3` | `S3` | `previously-published` | Nate Chaoweeraprasit (itsnaka), using SQUISH, establishes s(n) <= S_n for n = 108, 126, 129, 130, 154, 155, 180, 209, 238 and 303 in the ten-packing release submitted on jlevy/squares#401 on 7 October 2026. |
| [T-114](packing/frontier/RESULTS.md) | 153 | `V3` | `C3` | `S3` | `previously-published` | Nate Chaoweeraprasit (itsnaka), using SQUISH, establishes s(153) <= 7250614903299225/562949953421312, about 12.8796793733329640, in the supplement to jlevy/squares#401 on 7 October 2026, about 0.0019874 below the earlier reported upper bound here. |
| [T-115](packing/frontier/RESULTS.md) | 123, 126, 129, 154, 155, 179, 208, 237, 238, 239, 258, 263 | `V3` | `C3` | `S3` | `previously-published` | Nate Chaoweeraprasit (itsnaka), using SQUISH, establishes feasible rational packing upper bounds for n = 123, 126, 129, 154, 155, 179, 208, 237, 238, 239, 258, 263. |
| [T-116](packing/frontier/RESULTS.md) | 88, 108, 179, 180, 199, 207, 236, 263, 302 | `V3` | `C3` | `S3` | `previously-published` | Nine unchanged rational SQUISH packings establish feasible upper bounds at n = 88, 108, 179, 180, 199, 207, 236, 263 and 302. |
| [T-119](packing/frontier/RESULTS.md) | 266, 270, 272 | `V3` | `C3` | `S3` | `previously-published` | Complete rational packings establish s(266)<=16.8230287507564760, s(270)<=16.9378072284460292 and s(272)<=16.9681101457696006. |
| [T-125](packing/frontier/RESULTS.md) | 51, 70, 84, 86, 88, 102, 103, 105, 108, 123, 126, 127, 129, 130, 131, 146, 153, 175, 179, 236, 258, 261, 263, 267, 295 | `V3` | `C3` | `S3` | `previously-published` | Complete independently reviewed exact replay, independently re-implemented, confirms finite feasibility of all 25 rational source certificates. |
| [T-126](packing/frontier/RESULTS.md) | 51 | `V3` | `C3` | `S3` | `previously-published` | Complete independently reviewed exact replay, independently re-implemented, confirms the undilated 51-square construction ceiling s(51) <= (16+5sqrt(2))/3. |
| [T-127](packing/frontier/RESULTS.md) | 88, 108, 123, 129, 130, 153, 154, 179, 180, 199, 207, 208, 209, 236, 237, 238, 239 | `V3` | `C3` | `S3` | `previously-published` | Independently re-implemented exact verification confirms finite feasibility of all seventeen rational source certificates; fourteen strictly improve both prior finite upper lanes. |
| [T-128](packing/frontier/RESULTS.md) | 105, 108, 127, 131, 155, 180, 228, 306 | `V3` | `C3` | `S3` | `previously-published` | Eight complete rational source certificates by Francisco Couzo, reported on jlevy/squares#451, prove finite upper bounds at the exact sides they state: s(105) <= 10.790618268107144505815379335866, s(108) <= 10.904821012320356429055628704222, s(127) <= 11.810878787589179839642367108002, s(131) <= 11.951105389414677460694240669403, s(155) <= 12.95249894401400738196585056694, s(180) <= 13.916993522477832483558124720393, s(228) <= 15.604601475729674284720634102188 and s(306) <= 17.963433717491425739593840075522. |
| [T-130](packing/frontier/RESULTS.md) | 84, 86, 105, 175, 270 | `V3` | `C3` | `S3` | `previously-published` | Five complete rational source certificates by Francisco Couzo, reported in a comment on pull request jlevy/squares#460, prove finite upper bounds at the exact sides they state: s(84) <= 9.697934799014921307163820128651, s(86) <= 9.820535407496742209971278280039, s(105) <= 10.789303783748158831034729697921, s(175) <= 13.767155163542549110085664417048 and s(270) <= 16.9367230228761834072968722597. |
| [T-131](packing/frontier/RESULTS.md) | 132 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate by Evan Daniel, reported on jlevy/squares#465, proves a finite upper bound at the exact side it states: s(132) <= 11.987099332245063227179742877435. |
| [T-132](packing/frontier/RESULTS.md) | 29 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 10 October 2026 and reported on jlevy/squares#446, proves s(29) >= 291/50 = 5.82. |
| [T-133](packing/frontier/RESULTS.md) | 40 | `V3` | `C3` | `S3` | `previously-published` | s(40) > 335427/50000 = 6.70854, by Guzhou0806, published on 10 October 2026 as release n40-670854-20261010 of Guzhou0806/n40-square-packing and reported on jlevy/squares#485. |
| [T-134](packing/frontier/RESULTS.md) | 132, 237, 263, 267, 270, 303 | `V3` | `C3` | `S3` | `previously-published` | Six complete rational source certificates by Francisco Couzo, reported on jlevy/squares#476, prove finite upper bounds at the exact sides they state: s(132) <= 11.986954193640392741450366579623, s(237) <= 15.903670905580623014470917594172, s(263) <= 7488939206954142477014939239/447356905819500000000000000, s(267) <= 16.838815269948262260434481342204, s(270) <= 16.936720031121015799532991452837 and s(303) <= 17.917443925494235891916989336536. |
| [T-135](packing/frontier/RESULTS.md) | 308 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate by Kevin Fang, reported on jlevy/squares#484, proves a finite upper bound at the exact side it states: s(308) <= 496906684150483564257053639569689586211617178631487101147707692165192097/27606985387162255916575391130373464080218179016903156277167119960899584. |
| [T-136](packing/frontier/RESULTS.md) | 131, 153, 154, 207, 209, 232, 236, 237, 259, 263, 269, 270, 292, 302, 303, 305, 307 | `V3` | `C3` | `S3` | `previously-published` | Seventeen complete rational source certificates by Nate Chaoweeraprasit, using SQUISH, reported on jlevy/squares#481, prove finite upper bounds at the exact sides they state: s(131) <= 546262522801617822590053861036247525257980632054448711125685429647597444905863823/45713647219586261662645849733884420493261937951141483500332220381589307940237228, s(153) <= 123797999524180008078530976954463155877532124256188212074430292658566758958161323/9617597300166052747813209874613658336103061290746859396882208758750786210512186, s(154) <= 784162558492446266593660385683137819091796768322490163735346888314210507575675725/60679277154496515024381071712664165344389803410694160363187109568787250164584599, s(207) <= 735531374822863515605402999283143325118010869312518967079087271050773613271161277/49412586952851805135714733794522095254473298746909591292001747563872946931057236, s(209) <= 352086775394428731924221642717430604621536094874634535695725650032320439933977965/23556905311577298619235189039173243928057287546251527278924911938419541052151072, s(232) <= 1114406289130974410117782886660181901248480109604626847722783024235385594726280057/70677745564963034331738560467960182867819656746924792855394670571264398270484380, s(236) <= 50320092412194411351092950431375593124874735166028004482989966459031138777005556/3171976347778525974082487945502584792871670535146640434897907865344648863834385, s(237) <= 985175957045048952983043545219609058238043896611796404750765221827457100311536267/61949105502245043847087036993442184322886619069992659024865961513616685288782651, s(259) <= 341518036803803444006790647841670042984586128471540050420967157601697370040453146/20584066845374091244555983652288807088661645599927706951717180608041569765032899, s(263) <= 432047778146841439029580692611188349728625751403534114235890133210701007973167612458309659642793497978693924904370413739637576535113305805473258454023835719181271711048486015594317660810620737576607410036454490449350514789375965798922408137/25819846521744160772224038706040075666707832377280732314567257517966255239622299571357684220252697011172510448203687628392777898509200720976473115105878476541217151532309155922966611211236819896892204567384190375033297252622850484642835750, s(269) <= 564564911646728951775552019108871435401015878808547246372660532154424222542885997/33403216161756613117962569049021857533205635354720854135770446125559372407730671, s(270) <= 161730688683764189720413661089911172609666557649301664556207086991163746546642589/9553029482827216570142998318928918813620116649281833748281870132253732451342836, s(292) <= 3761323845345218139515171916971344444825061926100378742572376994966931648579540403209467016041816040337818900346425264425539321771370681685330920067362079436395820610782571906200300814877227551992417206915107675733654665670276860831914801/213816326056741634814067355276646187722839206218411265487734233051189296444092664982158379275294035512776959997090425431151515816435932969086410258658043702048010698581133434199424606616799121971830257866615621151317801149797139930258434, s(302) <= 820999445009309740922029456921019877028889439831661589361637087272075109744743203/45937671990376526418357407123080370268809104789707150587775569201223938448317194, s(303) <= 162263195772134120155792974649693427899481189466645405582211912387896660025441601/9058371171012706945350582640902165821875350160207702968863672420698760940328800, s(305) <= 20660996865663684228769265396330188251261172861603842154544163047966189801381587/1150953769306329632110500736581956206891780101292689658665490428813909216741750 and s(307) <= 60196283485579249701801076299725636673865869456384222766836544824201358530035066/3347797278057252711799171413359076616946062908168377655562490378685987266056665. |
| [T-138](packing/frontier/RESULTS.md) | 84, 86, 103, 105, 108, 127, 131, 132, 175, 180, 258, 267, 270, 302, 303, 306 | `V3` | `C3` | `S3` | `previously-published` | Exact rational witnesses derived here from Mishapolk’s decimal centre-and-angle poses, reported on jlevy/squares#470, prove finite upper bounds at the sixteen counts where the side the source prints, rounded up at 12 decimals, is below the case’s ceiling: s(84) <= 9.697934799017, s(86) <= 9.820535407499, s(103) <= 10.679232047362, s(105) <= 10.789303783751, s(108) <= 10.904821012324, s(127) <= 11.810878787590, s(131) <= 11.951105389418, s(132) <= 11.986956226066, s(175) <= 13.767155163551, s(180) <= 13.916993522482, s(258) <= 16.563448002138, s(267) <= 16.838828608296, s(270) <= 16.936723155038, s(302) <= 17.881306218091, s(303) <= 17.920312372919 and s(306) <= 17.963433717497. |
| [T-140](packing/frontier/RESULTS.md) | 132, 175, 209, 237, 270, 305 | `V3` | `C3` | `S3` | `previously-published` | Six complete rational source certificates by Francisco Couzo, reported on jlevy/squares#488, prove finite upper bounds at the exact sides they state: s(132) <= 11.986953587254420950497823747297, s(175) <= 13.767120724692313217301436951952, s(209) <= 14.946223226446451055256712327571, s(237) <= 15.90294960767783168971278840528, s(270) <= 16.929775353541359582336028215624 and s(305) <= 17.951139772206997545942513172626. |
| [T-141](packing/frontier/RESULTS.md) | 132, 308 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates by Evan Daniel, reported on jlevy/squares#489, prove finite upper bounds at the exact sides they state: s(132) <= 11.985680198845808811522231964102 and s(308) <= 17.998269879526255875387992744507. |
| [T-142](packing/frontier/RESULTS.md) | 28 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 10 October 2026 and reported on no issue, proves s(28) >= 2297/400 = 5.7425. |
| [T-143](packing/frontier/RESULTS.md) | 30 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 10 October 2026 and reported on no issue, proves s(30) >= 2357/400 = 5.8925. |
| [T-145](packing/frontier/RESULTS.md) | 40 | `V3` | `C3` | `S3` | `previously-published` | s(40) > 1340000/199529 = 6.715815746082023…, by Guzhou0806, published on 10 October 2026 as release n40-continuous-1340000-199529-20261010 of Guzhou0806/n40-square-packing and reported on jlevy/squares#485. |
| [T-147](packing/frontier/RESULTS.md) | 207 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate by PingYou Ltd, reported on jlevy/squares#503, proves a finite upper bound at the exact side it states: s(207) <= 14.8809603730436756319360591381170501178639, the fraction 148809603730436756319360591381170501178639/10^40 the issue prints. |
| [T-148](packing/frontier/RESULTS.md) | 153 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate by PingYou Ltd, reported on jlevy/squares#504, proves a finite upper bound at the exact side it states: s(153) <= 6435006925203522001385040447/500000000000000000000000000 = 12.870013850407044002770080894. |
| [T-149](packing/frontier/RESULTS.md) | 155, 156, 211 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates by Daniil Ostashev, reported on jlevy/squares#501, prove finite upper bounds at the exact sides they state: s(155) <= 64762127034792280678268012662770039849775757530809316735783064762127034792280678268012662770039849775757530809316735783/5000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(156) <= 8111982883527766297069290937797918339306619994848173142743008111982883527766297069290937797918339306619994848173142743/625000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 and s(211) <= 74981683606681578473292015533873289965462274509366086287257074981683606681578473292015533873289965462274509366086287257/5000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-151](packing/frontier/RESULTS.md) | 176, 181, 238, 239, 270, 271, 272, 304, 305 | `V3` | `C3` | `S3` | `previously-published` | Nine complete rational source certificates by Nate Chaoweeraprasit, using SQUISH, reported on jlevy/squares#500, prove finite upper bounds at the exact sides they state: s(176) <= 305005022674381157367132529416905207296020948646520876053762749858683599318120744/22081242074898135703849455266036121393870562834861102970956326327326447327968587, s(181) <= 249935253501271447722872166122379040683260708184410574609224560771762048914945913/17915453134884420632048333509167003378124582375369499899268894615896769573805255, s(238) <= 516829548917904437965878091074886828293320996185960477809932175908043454736320288/32455795222015655007007970530566514770773816146192500722754413705465356352461141, s(239) <= 957883664741088666359826291012097714608415772761965190010564315177693226164065987/60061263979374471914223634546066156202761470614164034734590750736057272204798672, s(270) <= 761203984658924994781689956746506132479479002945859948235062760911587068049389066/44966630820689093059794938239713705461989197412012889888820554168494459778549053, s(271) <= 226641509159806817533826968807522186618590497703207479506050881660303454046913630/13371877327550822127276902291903146156943895843133007855104572641371568124309293, s(272) <= 1114257766245565718930315998681473968716597475579279287292886911189991499936935381/65677527145799837468063782221943718992249135546143429464936478230690701220023471, s(304) <= 510485576549308947359639122176771480874060688471611521000826585202734096682803420/28471575075230807279259985772792709540176911602103069986239820873572704667056489 and s(305) <= 176574386584524522718242075735181894343653439251445905894414633471908824717084407/9836714596766635588546138051753839920746733217534271639970138607199828771763358. |
| [T-152](packing/frontier/RESULTS.md) | 304, 305 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates by Francisco Couzo, reported on jlevy/squares#506, prove finite upper bounds at the exact sides they state: s(304) <= 17.929565946848500974381965343574 and s(305) <= 17.950466482137712273488570226115. |
| [T-157](packing/frontier/RESULTS.md) | 40 | `V3` | `C3` | `S3` | `previously-published` | s(40) > 3359/500 = 6.718, by Guzhou0806, published on 11 October 2026 as release n40-new-supports-6718-20261011 of Guzhou0806/n40-square-packing and reported on jlevy/squares#485. |
| [T-158](packing/frontier/RESULTS.md) | 175, 232, 264 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates by Daniil Ostashev, reported on jlevy/squares#528, prove finite upper bounds at the exact sides they state: s(175) <= 27528348634973193258855646440084685651524191041221518308579027528348634973193258855646440084685651524191041221518308579/2000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(232) <= 31528348634973193258895646440084685651524191041221518308579031528348634973193258895646440084685651524191041221518308579/2000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 and s(264) <= 167747351323878328426102645873217709808239488409494842884223167747351323878328426102645873217709808239488409494842884223/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-160](packing/frontier/RESULTS.md) | 154 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate by Evan Daniel, reported on jlevy/squares#552, proves a finite upper bound at the exact side it states: s(154) <= 12922566401934059503377267965457/10^30 = 12.922566401934059503377267965457. |
| [T-161](packing/frontier/RESULTS.md) | 156, 176, 237, 271 | `V3` | `C3` | `S3` | `previously-published` | Four complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(156) <= 12.979165853834276453965882038847, s(176) <= 42253500388043689581217825957/3060154296728500000000000000, s(237) <= 15.902947773658185869705573326239 and s(271) <= 16.948992356451205603226618436627. |
| [T-162](packing/frontier/RESULTS.md) | 129, 204, 303 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(129) <= 59350069252022321722894267696423193212052484284509904682889059350069252022321722894267696423193212052484284509904682889/5000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(204) <= 74043316171934782832354950404729823976428779059647971914573074043316171934782832354950404729823976428779059647971914573/5000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 and s(303) <= 179099582910699079815957410813987360800486270805270137352241179099582910699079815957410813987360800486270805270137352241/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-164](packing/frontier/RESULTS.md) | 302 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(302) <= 17.87027538273375975382555057. |
| [T-172](packing/frontier/RESULTS.md) | 154 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(154) <= 12.922499814642397493692375652931. |
| [T-175](packing/frontier/RESULTS.md) | 211, 241, 304 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(211) <= 149936941865832465706359181817612514235389167555807511399813149936941865832465706359181817612514235389167555807511399813/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(241) <= 9991958905656775259135410873409821230409663792812755550161009991958905656775259135410873409821230409663792812755550161/625000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 and s(304) <= 358588555161503499313326522779782297248782400899192783432303585885551615034993133265227797822972487824008991927834323/20000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-176](packing/frontier/RESULTS.md) | 39 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 13 October 2026 and reported on jlevy/squares#446 on 16 October 2026, proves s(39) >= 533/80 = 6.6625. |
| [T-178](packing/frontier/RESULTS.md) | 37 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 13 October 2026 and reported on jlevy/squares#446 on 16 October 2026, proves s(37) >= 2599/400 = 6.4975. |
| [T-179](packing/frontier/RESULTS.md) | 145, 146, 147, 148, 149 | `V3` | `C3` | `S3` | `previously-published` | A measure of points, segments and rectangles that wand125/square-packing published on 13 October 2026, reported on no issue, proves s(145) >= 306/25 = 12.24. |
| [T-181](packing/frontier/RESULTS.md) | 211, 241, 302 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(211) <= 5735936523425659529936799651/382560041700500000000000000, s(241) <= 56654293892568867634658195801/3543746727775500000000000000 and s(302) <= 17.870013850404464344638853539285. |
| [T-182](packing/frontier/RESULTS.md) | 154, 211, 241 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(154) <= 12.921206577132631050071241337979, s(211) <= 14.993558913974006171333205657646 and s(241) <= 15.987117095150238758321758129189. |
| [T-183](packing/frontier/RESULTS.md) | 237 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(237) <= 15.902705057866366799436476453482. |
| [T-184](packing/frontier/RESULTS.md) | 76 | `V3` | `C3` | `S3` | `previously-published` | Benjamin Greff reports s(76) = 9: the lower half by a mixed cover, the upper half by the 9 x 9 grid. |
| [T-189](packing/frontier/RESULTS.md) | 237 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(237) <= 12163897896660350527924222391/764899771970500000000000000. |
| [T-191](packing/frontier/RESULTS.md) | 95, 96 | `V3` | `C3` | `S3` | `previously-published` | Benjamin Greff reports s(95) = 10: the lower half by a mixed cover, the upper half by the 10 x 10 grid. |
| [T-196](packing/frontier/RESULTS.md) | 227, 229, 260 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(227) <= 194547458795865848854407472552117653131825098066089500568310019841668910818842825068644658133972443495777187230686109286929082683273291187074040913251499/12500000000000000000000000000001272204783003459957077568639425038233180795950995922365041743732086145591922059343477256613382050000000000000000000000000; s(229) <= 156501747569482131747919637148801852719869637315233948984618327625011520667543259632677498716011131748832131668750692746335433269145213277034738380207139541/10000000000000000000000000000001737366297119815888250696550926607660931327350731575578989919015034082413286101971092035771621296900000000000000000000000000; s(260) <= 16645778804181379786535601/1000000000000000000000000. |
| [T-197](packing/frontier/RESULTS.md) | 155 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(155) <= 2590452188930112807053435932173/200000000000000000000000000000. |
| [T-205](packing/frontier/RESULTS.md) | 68 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, proves s(68) >= 853/100 = 8.53. |
| [T-206](packing/frontier/RESULTS.md) | 84 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, proves s(84) >= 3769/400 = 9.4225. |
| [T-207](packing/frontier/RESULTS.md) | 85 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, proves s(85) >= 379/40 = 9.475. |
| [T-216](packing/frontier/RESULTS.md) | 108 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, proves s(108) >= 531/50 = 10.62. |
| [T-218](packing/frontier/RESULTS.md) | 236 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(236) <= 15.861934390607358617243798571394. |
| [T-219](packing/frontier/RESULTS.md) | 271 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(271) <= 16.948947733713657510723401112423. |
| [T-220](packing/frontier/RESULTS.md) | 183 | `V3` | `C3` | `S3` | `previously-published` | s(183) <= 13999580178736252502081470897571/1000000000000000000000000000000 = 13.999580178736252502081470897571 < 14, from the original rational certificate, printed safely upward as 13.999580178737. |
| [T-221](packing/frontier/RESULTS.md) | 308 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(308) <= 17.997149121270908735153160752315. |
| [T-222](packing/frontier/RESULTS.md) | 154 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(154) <= 12.921100940761680549856582087576. |
| [T-223](packing/frontier/RESULTS.md) | 204, 260 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates prove finite upper bounds at the exact sides they state: s(204) <= 141654921219558922887849/9565692327860000000000; s(260) <= 146417594016514621500994169/8796093022208000000000000. |
| [T-224](packing/frontier/RESULTS.md) | 270 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(270) <= 16.928162252196750114897964982713. |
| [T-226](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate of issue #670 reports a finite upper-bound improvement at the exact side it states: s(204) <= 45044217780850246618141/3041751595240000000000, below T-186, the case’s house best packing when it was reported. |
| [T-227](packing/frontier/RESULTS.md) | 227, 229 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(227) <= 71427829379429597600111901507/4589408083628500000000000000 and s(229) <= 231170315041711399213831561/14771101209934000000000000. |
| [T-230](packing/frontier/RESULTS.md) | 303 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(303) <= 447744305431858194305431410441/25000000000000000000000000000 = 17.90977221727432777221725641764, 1.86e-4 below T-186, the case’s house best packing when it was reported. |
| [T-232](packing/frontier/RESULTS.md) | 31 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 11 October 2026 and reported on no issue, proves s(31) >= 2391/400 = 5.9775. |
| [T-233](packing/frontier/RESULTS.md) | 19, 20, 26, 27 | `V3` | `C3` | `S3` | `previously-published` | Four rectangle measures of wand125/square-packing, published on 7 and 8 October 2026 and reported in jlevy/squares#446, prove s(19) >= 1931/400 = 4.8275, s(20) >= 393/80 = 4.9125, s(26) >= 1111/200 = 5.555 and s(27) >= 1131/200 = 5.655. |
| [T-237](packing/frontier/RESULTS.md) | 2, 3, 4, 5 | `V3` | `C3` | `S3` | `previously-published` | s(2) = s(3) = s(4) = 2 and s(5) = 2 + 1/√2 = 2.70710678118654752440…, the exact values at the first four counts above one square, which the case records n-002 to n-005 hold on the published proofs, the exact audit and the exact replays their verified bounds cite. |
| [T-240](packing/frontier/RESULTS.md) | 268, 303 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates of issue #763 report finite upper-bound improvements at the exact sides they state: s(268) <= 78645658458105249171306580101/4660659750118000000000000000 = 16.87436171587383, 4.45e-3 below T-174, and s(303) <= 55035101387261868285958438488216555614454417144023299/3073388523105741896887024831655729584500000000000000 = 17.90697823379890, 2.78e-3 below T-239, the case’s house best packings when they were reported; both decimals are the exact sides rounded at 14 places. |
| [T-241](packing/frontier/RESULTS.md) | 304 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(304) <= 42654421699169959072564987841514227093543746926117736119087439/2379353056489745832681562849107891444171481219500000000000000 = 17.92689890339264…, 2.53e-3 below T-186, the case’s house best packing when it was reported. |
| [T-243](packing/frontier/RESULTS.md) | 182 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(182) <= 13.970916436214678735385725854133, 3.17e-3 below T-174, the case’s house best packing when it was reported, and below every report at 182. |
| [T-248](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(299) <= 17.803695435332337695435314533642, 1.92e-2 below the case’s house best packing, the Kingbird catalogue’s 33/2 + √7/2, which is 17.8228756555…, as T-101’s exact ceiling verifies it, and below every report at 299. |
| [T-252](packing/frontier/RESULTS.md) | 44 | `V3` | `C3` | `S3` | `previously-published` | s(44) = 7: the lower half by Mohsen Khalili and Sara Gharabaghi’s closed mixed cover of 26 October 2026, the upper half by the 7 x 7 grid. |
| [T-254](packing/frontier/RESULTS.md) | 130 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(130) <= 466915711841738962256077475351530705109199164124122993/39228601764570445403995003040207131754000000000000000. |
| [T-255](packing/frontier/RESULTS.md) | 260, 307 | `V3` | `C3` | `S3` | `previously-published` | Two complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(260) <= 67077942617632138527571542307/4031481829251000000000000000 and s(307) <= 436081607184993722962197444889181982917255228924685874736959955436771335630565667211324538123/24254714520872479530466069702814569144398684321103594602674239356738890164429000000000000000. |
| [T-256](packing/frontier/RESULTS.md) | 232, 260, 307 | `V3` | `C3` | `S3` | `previously-published` | Three complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(232) <= 7617348902520572307222120733/483283363059000000000000000, s(260) <= 104381051573626493618357957479/6274019722347000000000000000 and s(307) <= 2707897969116659515550794271467451840032974544063449693/150612387934832692306604131393579915999000000000000000. |
| [T-257](packing/frontier/RESULTS.md) | 172, 204, 260, 293 | `V3` | `C3` | `S3` | `previously-published` | Four complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(172) <= 13.617935698381415404117316038995, s(204) <= 14.807627471881579627471866771703, s(260) <= 16.633982502121883982502105249666 and s(293) <= 17.633982502122781982502105147646. |
| [T-258](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(299) <= 17.801238549388584084680137655023. |
| [T-262](packing/frontier/RESULTS.md) | 94 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of kenaznia-doga/s94-lower-bound, published on 3 November 2026 and reported in jlevy/squares#890, proves s(94) >= 1993/200 = 9.965. |
| [T-266](packing/frontier/RESULTS.md) | 94 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of kenaznia-doga/s94-lower-bound-9972, published on 5 November 2026 and reported in jlevy/squares#910, proves s(94) >= 2493/250 = 9.972. |
| [T-267](packing/frontier/RESULTS.md) | 175 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(175) <= 13.764050051543175143919941166751. |
| [T-268](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(204) <= 14.804361383651858725520289874026. |
| [T-269](packing/frontier/RESULTS.md) | 260 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(260) <= 16.633520950888533520950871899666. |
| [T-270](packing/frontier/RESULTS.md) | 268 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(268) <= 16.872499518135030646078935627448. |
| [T-271](packing/frontier/RESULTS.md) | 293 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(293) <= 17.623065212060701770633564247069. |
| [T-272](packing/frontier/RESULTS.md) | 303 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(303) <= 17.901832750854048761575294038467. |
| [T-273](packing/frontier/RESULTS.md) | 304 | `V3` | `C3` | `S3` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(304) <= 17.920944093340242061198022152503. |
| [T-274](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S3` | `previously-published` | s(12) >= 9929/2500 = 3.9716, by unnir (Numaro), published on 8 November 2026 as unnir/s12-lower-bound-3.9716 and reported on jlevy/squares#924. |
| [T-275](packing/frontier/RESULTS.md) | 232 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(232) <= 394035241122043108412978572970258038583458469702883453268952597738311891424180377406102518184422107430133438610138247537599538746159225668902354575633797719931544993978995473927381497135113094792464136949372227007651817413/25000000000000000000000000000001865781696193590277614901165293820091132847308153449514977186151264183668713598455797727017094808719618280759851999489442176824227387612827878807868883530632588700690462072900000000000000000. |
| [T-276](packing/frontier/RESULTS.md) | 268 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(268) <= 210905873722952236034905760696325244271659803434360286045042325621817918037841781834041470885941636042984742791065941455615975519785534492521129846982694500774460821372563389964320042972495553/12499999999999975129058159080855999188136085095192831727990759607627158644296402179626990471366286935091256102905396680271369883096051094562090701673945832959564265216275944900000000000000000. |
| [T-277](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(299) <= 7120401773702096342754592967281230757016830483803152851632588133933118281289482616136465872615357870735152930548574683963962811760970665605528283832840143529598339/399999999999998813176108643858924605486367171198872507435001091151754396322514904585379408344301256195880070191908496990382957782839857114267648100000000000000000. |
| [T-278](packing/frontier/RESULTS.md) | 303 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(303) <= 447544731828911039747777636237071350718715813575203650644682965517518811603884689802495778772042992023292265444653372109230293195215370185029543202786115810159713/24999999999999931932159172221288855294099116562124920847557711161993959344477155085573888905125695641180191552412077693918175854406830032031612900000000000000000. |
| [T-279](packing/frontier/RESULTS.md) | 307 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(307) <= 449480774009684068230455615438457327425493010149518207533311266279067802674440281063163481255147688160512083866164777157380357557984529353435587198614995134515039437077222130568527506328213541414734004764759503110113052197/25000000000000000000000000000007228952143313328760480263137575411212650339400499617794887156550751333176460501119255701638639310978743329054270587917634591387507318688709425989287484853991618028740642800100000000000000000. |
| [T-282](packing/frontier/RESULTS.md) | 172 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(172) <= 1361468985328621177764979119129233399545470048102052769370427095468316966616209445561190527/99999999999999975565390472079391893550713909743544168384530169805329044450000000000000000. |
| [T-284](packing/frontier/RESULTS.md) | 199 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(199) <= 1461468985328621153330369591208625293096183957845596937754957265273646011066209445561190527/99999999999999975565390472079391893550713909743544168384530169805329044450000000000000000. |
| [T-287](packing/frontier/RESULTS.md) | 156 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(156) <= 648852654374852353755125161419320205262325108517519100460480865981265775829850519452615985639917208560652327347262971218877375627787964220161046522562291163679743/49999999999999392625420305980539883800584911892231555650543140676793641372334456399329222570426017863765035947920189744639461855069670803668996512500000000000000. |
| [T-288](packing/frontier/RESULTS.md) | 180 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(180) <= 13915618502789673801411319593348972704354551090059480121116066666851949889445187561808992356520450912006407904602555992109401290151750066450932266398578251434607/999999999999974710179138602699522248600789814759713490659289307032798569908812174743543237716193653229598321881402331814688308092968027698141025000000000000000. |
| [T-289](packing/frontier/RESULTS.md) | 268 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(268) <= 3374405969816890029595865315813073355385774316126106655359677163132152278728954738221415957216840951428886537572102938513013789568473995385585083961052840056882819209506411031278124916066249751265182187057937344073297933957/200000000000000000000000000000012321774630372363696504551975160836113138735413504222550276199944534658022686795601862261432907170509162320345651241894274953313807160507505345076601894112112807932791517632450000000000000000. |
| [T-290](packing/frontier/RESULTS.md) | 269 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(269) <= 422524864498783120504173140778928365461679347447944525737098975743494596211072089947926175707875276664168302257497715408172383643378226127847740006900344064613612022417462526959580596205877980788988926563428153251643/25000000000000000000000000000093860242471779587249869711099254672458047574339986490836196209699830616178807806796543184253415501611719489636237395031003202849963025343610104118983903513732675267204756250000000000000. |
| [T-291](packing/frontier/RESULTS.md) | 179 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(179) <= 347034179002744530398075218946517668924527138547122683783566196531780548050478576352495675182310294643316281540332185320175721456967868250524329416310441587643/24999999999999829830397930553736694219369476762044856389789997579177576728669486454125518820929609640916303077278401098883141137430437769800410000000000000000. |
| [T-292](packing/frontier/RESULTS.md) | 132 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(132) <= 29940120959008518809321792381784194561366154929588804750577800289555120369865408680444352359453817994064394036272845081533643558510907037866820298055603899602933748036672382028267459576409124073981009540056142854406780197934128275523774369426111643883528289742078410057825766433892095556050609840605731079359109/2500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-293](packing/frontier/RESULTS.md) | 157 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(157) <= 129933026113432236413372793549657716631187442425245801744283606793974218710058937592366709087048731338017528033289023283642767554572063457698437749660264199173945900886886411321189343067195192146616036359183804176225069306100476941522988597256113139114360980862141007303341357995510774692842598946408083952550389/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-294](packing/frontier/RESULTS.md) | 179 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(179) <= 1388096037155822502128790515250755112992700071140158603216207237631759847022259162223365161028562708981913500156981545848997786790079746004217653486626222737561559114471095443533640028465316631511517257649915054413876043/100000000000000000000000000000382066398767479260730653096809429923440324843182790249464187167106629590077455771513675657320116033076253416959053569425215538797993845132515219355779258909325190694986680090000000000000000. |
| [T-295](packing/frontier/RESULTS.md) | 237 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(237) <= 7946902790286257950560892592790212320958676854694607924320412173363198622054157973944358922838901462991353136461368499165061680331955164844634344813782108987875995306999995495473410179037/499999999999998167404285406886123034824891787536070549392135121397247758199740083729787990057513880395962253368301469622325141378849372259504489115545014376665503124698090000000000000000. |
| [T-296](packing/frontier/RESULTS.md) | 269 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(269) <= 33798938151710093054326190990128759226406080099603023640667503593581067628398997672158819579510763840330915683734007162670679847964366581256043862753363466086149164130697968789253351957874134586536995206551261829597729/2000000000000000000000000000003270524927539996876886312117909975110943035742448411391690870076303397600521182332022934691169071321994548718280728602306284561243011073401616385179595191435252374325038816200000000000000. |
| [T-297](packing/frontier/RESULTS.md) | 269 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(269) <= 844486503679774317585107924944840911514046390352810484872889230225239253111359589201293736258560538790041827703575563097600734949321301742514066552675399358882567550296990778328354922052489/49999999999999554941040741449920408797906372494862114492551489038797682405469787883155370439039646925857378463717403819287236408489602490010763460626843245006227561308936090000000000000000. |
| [T-299](packing/frontier/RESULTS.md) | 297 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(297) <= 2771789930982648706964773143376521183579542254469769042281514821668318400855235528876372121118923392199805279917691597900244395470466500399244703088837555169406502653157316418063170272472749700766022952357153436794707246798261523123813034222349783199652472152271757293343837277652953159175956044287440349952533/156250000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-300](packing/frontier/RESULTS.md) | 228 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(228) <= 2496128277569880608456232946784067658876105198533881000031076351067767905994143823546978155670208204882752156955406194327585270209774082067458803679745651277953505877007771559713446938963495638598661950372557464105851753/160000000000000000000000000000096624645556343967712787053863023914465696789877534418272517211148459359303353530695729018518107388867387281680255906517187071662554956852110346763759081839945150445043680001000000000000000. |
| [T-301](packing/frontier/RESULTS.md) | 228 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(228) <= 87826822442666945966724255742265945059258773453367852692507450271949865753506031747972123/5631352886223723345791082178378603613520748160915501042314589423455766194455456702791680. |
| [T-302](packing/frontier/RESULTS.md) | 147 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(147) <= 11864804754111373311404579236459661610708446554466063961080880819368560222888047487421179/937851861867402376107974997050677704744266630455345333352649906089505616661381854003200. |
| [T-303](packing/frontier/RESULTS.md) | 90 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(90) <= 4999138583463/500000000000 = 9.998277166926, the side terminating at 12 places, as #989 prints it. |
| [T-304](packing/frontier/RESULTS.md) | 90 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(90) <= 99940387666098521323/10000000000000000000 = 9.9940387666098521323, the side terminating at 19 places; #997 prints it rounded up at 12 places, 9.994038766610. |
| [T-305](packing/frontier/RESULTS.md) | 127 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(127) <= 368804809077457982551017198167347779750094696668821068814871800313247114202264862111075465879336305616808374656763389551386033794503461566463280498575770254175114333271171918646511474353/31249999999979261899021210916765976993221943323624580072898874796714503274737688886542022813067352330315985743578748912216578649229374453938789999255502236591051359160810000000000000000. |
| [T-306](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(204) <= 37006617107763534914381969496642325090313922292189244598162441802514930384141697918601013363876301972168260049832223152529132990760926895687358737464701143836389/2499999999999797653843391556716939166342334689359543674751234334074845094565549368200731770467367112211656055765377908426348009547706423924908102500000000000000. |
| [T-307](packing/frontier/RESULTS.md) | 232 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(232) <= 15.759531627556573, a side that terminates at 15 places; #1001 prints it rounded up at 12 places, 15.759531627557. |
| [T-308](packing/frontier/RESULTS.md) | 264 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(264) <= 1048362974875124931200045135165846110458139868651210718423626556399934406292049263215086241095736335587279162207436980729666772855226622435076783155619594773642655806836365008121431358257863038539839030649644483414811/62500000000000000000000000000050074178554068134084131762011431855803347089522008989856304041359994785280236306057026780627888878608590464729067840121405009311728634559429241152518025000000708874650090000000000000000. |
| [T-309](packing/frontier/RESULTS.md) | 305 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(305) <= 22432202949573659991942173956529152808577153681031809496468978191991097019864450272196946216427200390472679174243901295485002015812113258834366472573101561652792664711496616817728103461/1249999999999997100960847885460054098104996389860412855010210414522198707530904713369930874290708839072633382353381813917631394494089640876600195017526602824665719927690000000000000000. |
| [T-310](packing/frontier/RESULTS.md) | 292 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(292) <= 2147229518882059890086899958250897491556516647879114253409452492578978997444460406318900646134290454180486647268099660700641173206186150228357571901222733525037065479076168514562715678274914005135983284085238970891957/122070312500000000000000000000032025360448157077781662949451003018506027823162801459947296665713761222062709464747072442794623177948994346733238703538899224172481004351278872345115313431726710893086560500000000000000. |
| [T-311](packing/frontier/RESULTS.md) | 292 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(292) <= 33872522175917279266554668306659248043633029180856810473/1925667453806884053962316529711800854170000000000000000. |
| [T-312](packing/frontier/RESULTS.md) | 262 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(262) <= 166996934419035177/10000000000000000 = 16.6996934419035177, the side terminating at 16 places; #1007 prints it rounded up at 12 places, 16.699693441904. |
| [T-313](packing/frontier/RESULTS.md) | 295 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(295) <= 35399386883430443/2000000000000000 = 17.6996934417152215, the side terminating at 16 places; #1007 prints it rounded up at 12 places, 17.699693441716. |
| [T-317](packing/frontier/RESULTS.md) | 210 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(210) <= 14.971214601588191477949459822729. |
| [T-319](packing/frontier/RESULTS.md) | 262 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(262) <= 16.698115018699394428085085691104. |
| [T-320](packing/frontier/RESULTS.md) | 268 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(268) <= 16.871868135102178272291426509416. |
| [T-322](packing/frontier/RESULTS.md) | 272 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(272) <= 16.9655011758302150556586016274. |
| [T-324](packing/frontier/RESULTS.md) | 295 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(295) <= 17.698115018699394428678305824795. |
| [T-327](packing/frontier/RESULTS.md) | 108, 109 | `V3` | `C3` | `S3` | `previously-published` | A rectangle measure of JoostdeWinter/square-packing, published on 17 November 2026 and reported in jlevy/squares#1018, with a one-page rational enlargement, proves s(108) >= 1700799526134255846599/159999384348528500000 = 10.6300379408297…, and so s(109) >= the same, since a packing of 109 squares contains one of 108. |
| [T-328](packing/frontier/RESULTS.md) | 127 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(127) <= 590039784110678470545925017871932135226358204819969425332092601/50000000000000000000000000000000000000000000000000000000000000. |
| [T-331](packing/frontier/RESULTS.md) | 268 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(268) <= 8435006925202232172230076700390296999482947661447087509257467/500000000000000000000000000000000000000000000000000000000000. |
| [T-332](packing/frontier/RESULTS.md) | 270 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(270) <= 16927314216351701364094693919616632628260321141481608494025753/1000000000000000000000000000000000000000000000000000000000000. |
| [T-333](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S3` | `previously-published` | One complete rational certificate proves s(299) <= 17793636991743040580325825384225613703947282755372586749208848013397/1000000000000000000000000000000000000000000000000000000000000000000. |
| [T-335](packing/frontier/RESULTS.md) | 109 | `V3` | `C3` | `S3` | `previously-published` | The canonical rational reading of Samanyu-dev’s public 7 November 2026 packing proves s(109) <= 77048775744870704249016736832610469086415324701767622918617757120832774961909650280840034508088021596621011577705828367416028128550435308160178796822943658853681668010745854836758324550270597468978493787420957347623/7036874417766398006615713414024855066367484336951114500387011858924703216896760814081444756051720693947120279336617047992243690757003605247166108605326334229018965414512158055871100786464723368461728873374141120512. |
| [T-337](packing/frontier/RESULTS.md) | 259 | `V3` | `C3` | `S3` | `previously-published` | One exact rational certificate proves s(259) <= 8295008219614994781143527184138157614865452268963473035780950495090016439229989562287054368276315229730904537926946071561900959/500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, whose side rounds upward to 16.590016439230 at 12 places. |
| [T-343](packing/frontier/RESULTS.md) | 264 | `V3` | `C3` | `S3` | `previously-published` | Doğa Özden reports s(264) <= 52413025953251561123543319189069260371128934510917560364364409813461585167232269243571634089458939746021687638193439792537748709459989314659179367503761312109/3124999999999991273353740028372772249916468315131441015972668196711907312117879501595524371952697210414692126830406844613554507152302090371200200000000000000. |
| [T-344](packing/frontier/RESULTS.md) | 202, 263 | `V3` | `C3` | `S3` | `previously-published` | Complete quadratic configurations prove s(202) <= (1417-19*sqrt(3))/94 = 14.72437270910841841939338850… and s(263) <= (1605-19*sqrt(3))/94 = 16.72437270910841841939338850…. |
| [T-347](packing/frontier/RESULTS.md) | 209 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(209) <= 3735330610314825174168345231607/250000000000000000000000000000 (14.941322441259300696673380926428), rounding upward to 14.9413224412593007 at 16 places and to 14.941322441260 at 12 places as printed on issue 1135. |
| [T-348](packing/frontier/RESULTS.md) | 229 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(229) <= 15649818082209987009755870458561/1000000000000000000000000000000 (15.649818082209987009755870458561), rounding upward to 15.6498180822099871 at 16 places and to 15.649818082210 at 12 places as printed on issue 1135. |
| [T-349](packing/frontier/RESULTS.md) | 234 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(234) <= 1580455497748178104131245456063/100000000000000000000000000000 (15.80455497748178104131245456063), rounding upward to 15.8045549774817811 at 16 places and to 15.804554977482 at 12 places as printed on issue 1135. |
| [T-350](packing/frontier/RESULTS.md) | 240 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(240) <= 3991148396884170024037178446587/250000000000000000000000000000 (15.964593587536680096148713786348), rounding upward to 15.9645935875366801 at 16 places and to 15.964593587537 at 12 places as printed on issue 1135. |
| [T-351](packing/frontier/RESULTS.md) | 261 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(261) <= 16671025212808222243424797933341/1000000000000000000000000000000 (16.671025212808222243424797933341), rounding upward to 16.6710252128082223 at 16 places and to 16.671025212809 at 12 places as printed on issue 1135. |
| [T-352](packing/frontier/RESULTS.md) | 271 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(271) <= 16948940028371125146630101077623/1000000000000000000000000000000 (16.948940028371125146630101077623), rounding upward to 16.9489400283711252 at 16 places and to 16.948940028372 at 12 places as printed on issue 1135. |
| [T-353](packing/frontier/RESULTS.md) | 273 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(273) <= 679124774537204479195882034159/40000000000000000000000000000 (16.978119363430111979897050853975), rounding upward to 16.9781193634301120 at 16 places and to 16.978119363431 at 12 places as printed on issue 1135. |
| [T-354](packing/frontier/RESULTS.md) | 308 | `V3` | `C3` | `S3` | `previously-published` | Evan Daniel’s exact rational certificate proves s(308) <= 17995554047368946461081105844977/1000000000000000000000000000000 (17.995554047368946461081105844977), rounding upward to 17.9955540473689465 at 16 places and to 17.995554047369 at 12 places as printed on issue 1135. |
| [T-357](packing/frontier/RESULTS.md) | 157 | `V3` | `C3` | `S3` | `previously-published` | Joost de Winter’s exact algebraic characterization of 2 December 2026 (JoostdeWinter/square-packing, attachments/exact-157-degree-734.zip) shows that the exact side of the registered 157-square packing T-293 is the 27th of 44 real roots of a primitive irreducible degree-734 integer polynomial P_157(W) (height 780 digits) with full symmetric Galois group S_734, about 12.9933026113432236413372794. |
| [T-365](packing/frontier/RESULTS.md) | 110, 111, 112, 122, 123, 124, 125, 126 | `V3` | `C3` | `S3` | `previously-published` | Eight derived rational lower bounds reported by Jiahao He (Grotex) in jlevy/squares#1116 (28 November 2026), built directly on two registered V3/C3 lower bounds with no new geometric certificate: s(n) >= 1700799526134255846599/159999384348528500000 = 10.6300379408297… for n = 110, 111, 112 by deletion monotonicity from T-327 (s(108) >= 1700799526134255846599/159999384348528500000), and s(n) >= 281/25 = 11.24 for n = 122, 123, 124, 125, 126 by the unconditional one-layer L-extension contrapositive from T-179 (s(145) >= 306/25, using s(122) >= sqrt(122) > 11 so s(145) <= s(122) + 1) together with monotonicity from n = 122 (or equivalently direct L-extension contrapositive from T-179 at n + 23 in {146..149}). |
| [T-370](packing/frontier/RESULTS.md) | 204, 210, 264, 295, 297 | `V3` | `C3` | `S3` | `previously-published` | Complete exact rational configurations prove s(204) <= 14.8024360414613542…, s(210) <= 14.9712106622156906…, s(264) <= 16.7728431526775331…, s(295) <= 17.6980429293570370…, and s(297) <= 17.7394555120035237…. |
| [T-036](packing/frontier/RESULTS.md) | 11 | `V3` | `C2` | `S3` | `apparently-novel` | Every packing of eleven unit squares in a square container, six at orientation 0 and five sharing one orientation modulo pi/2 with half-tangent in [91442076901/250000000000, 73154061521/200000000000] (an interval containing [t* - 10^-6, t* + 10^-6] for Trump’s exact half-tangent t*), has container side at least U = 3.877083590022814 …, the exact side of Trump’s packing, and a packing in the family has side exactly U only if it is a quarter-turn image of Trump’s pose with the squares relabelled within the two classes. |
| [T-112](packing/frontier/RESULTS.md) | 11 | `V3` | `C2` | `S3` | `apparently-novel` | Every packing of eleven unit squares in a square of side T = 3.8770835900228141773…, the least side T-060 proves possible, is Walter Trump’s 1979 packing after one of the eight symmetries of the container and a relabelling of the squares. |
| [T-007](packing/frontier/RESULTS.md) | 4-324 | `V0` | `C1` | `S3` | `previously-published` | For every integer 4 <= N <= 324, Nagamochi 2005, Theorem 2 gives s(N) >= min(ceil(sqrt(N)), sqrt(N - 2*floor(sqrt(N)) + 1) + 1). |
| [T-087](packing/frontier/RESULTS.md) | 37, 61 | `V3` | `C1` | `S3` | `previously-published` | Bašić and Slivková 2018, Theorem 7 with Proposition 8: no more than B(x) unit squares fit in a square of side x, where B(x) counts the points of an equilateral-lattice piercing set, floor(x)(m + 2) plus floor((m + 2)/2) when frac(x) >= 1/2, with m = floor((2/sqrt 3)(x + 1 - 2 sqrt 2)). |
| [T-177](packing/frontier/RESULTS.md) | 44 | `V0` | `C1` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 13 October 2026 and reported on jlevy/squares#446 on 16 October 2026, is reported to prove s(44) >= 2799/400 = 6.9975. |
| [T-192](packing/frontier/RESULTS.md) | 28 | `V0` | `C1` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 15 October 2026 and reported on no issue, is reported to prove s(28) > 1149/200 = 5.745. |
| [T-359](packing/frontier/RESULTS.md) | 83 | `V3` | `C1` | `S3` | `previously-published` | Joost de Winter’s exact algebraic characterization of 2 December 2026 (JoostdeWinter/square-packing, attachments/exact-83-84-86.zip) shows that the exact side of the registered 83-square packing (T-101/T-155, Hajba, Cantrell, Chang, and Ellsworth) is the 27th of 52 real roots of Allen Chang’s primitive irreducible degree-672 integer polynomial P_83(W) (height 724 digits, about 9.63475764863108202926, 9.6348e-20 below the rational house side) with full symmetric Galois group S_672, so the side cannot be written with radicals. |
| [T-360](packing/frontier/RESULTS.md) | 84 | `V3` | `C1` | `S3` | `previously-published` | Joost de Winter’s exact algebraic characterization of 2 December 2026 (JoostdeWinter/square-packing, attachments/exact-83-84-86.zip) shows that the exact side of the registered 84-square packing (T-174, Ryan Xu, refined by Francisco Couzo and PingYou Ltd) is the 5th of 18 real roots of a primitive irreducible degree-640 integer polynomial P_84(W) (height 585 digits, about 9.69793479901492130707, 7.7424e-95 below the rational house side) with full symmetric Galois group S_640, so the side cannot be written with radicals. |
| [T-361](packing/frontier/RESULTS.md) | 86 | `V3` | `C1` | `S3` | `previously-published` | Joost de Winter’s exact algebraic characterization of 2 December 2026 (JoostdeWinter/square-packing, attachments/exact-83-84-86.zip) shows that the exact side of the registered 86-square packing (T-174, Ryan Xu, refined by Francisco Couzo and PingYou Ltd) is the 4th of 20 real roots of a primitive irreducible degree-258 integer polynomial P_86(W) (height 318 digits, about 9.82053540749674220987, 7.8963e-95 below the rational house side) with full symmetric Galois group S_258, so the side cannot be written with radicals. |
| [T-366](packing/frontier/RESULTS.md) | 31 | `V0` | `C1` | `S3` | `previously-published` | A Format M rectangle-measure certificate of wlo2/s31-lower-bound-5978, published on 26 November 2026 and reported in jlevy/squares#1112, reports s(31) >= 2989/500 = 5.978 for unrestricted unit-square packing with independent rotations and pairwise disjoint interiors. |
| [T-144](packing/frontier/RESULTS.md) | 122, 123, 124, 125, 126 | `V0` | `C0` | `S3` | `previously-published` | A measure of points, segments and rectangles that wand125/square-packing published on 10 October 2026, reported on no issue, is reported to prove s(122) >= 563/50 = 11.26. |
| [T-200](packing/frontier/RESULTS.md) | 38 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(38) >= 2631/400 = 6.5775. |
| [T-201](packing/frontier/RESULTS.md) | 40 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(40) >= 1347/200 = 6.735. |
| [T-202](packing/frontier/RESULTS.md) | 41 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(41) >= 2721/400 = 6.8025. |
| [T-203](packing/frontier/RESULTS.md) | 43 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(43) >= 2777/400 = 6.9425. |
| [T-204](packing/frontier/RESULTS.md) | 51 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(51) >= 3011/400 = 7.5275. |
| [T-208](packing/frontier/RESULTS.md) | 86 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(86) >= 3811/400 = 9.5275. |
| [T-209](packing/frontier/RESULTS.md) | 88 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(88) >= 3853/400 = 9.6325. |
| [T-210](packing/frontier/RESULTS.md) | 89 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(89) >= 1937/200 = 9.685. |
| [T-211](packing/frontier/RESULTS.md) | 91 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(91) >= 783/80 = 9.7875. |
| [T-212](packing/frontier/RESULTS.md) | 90 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(90) >= 489/50 = 9.78. |
| [T-213](packing/frontier/RESULTS.md) | 92 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(92) >= 493/50 = 9.86. |
| [T-214](packing/frontier/RESULTS.md) | 106 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(106) >= 10503/1000 = 10.503. |
| [T-215](packing/frontier/RESULTS.md) | 107 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(107) >= 529/50 = 10.58. |
| [T-217](packing/frontier/RESULTS.md) | 110 | `V0` | `C0` | `S3` | `previously-published` | A rectangle measure of wand125/square-packing, published on 16 October 2026 and reported in jlevy/squares#446, is reported to prove s(110) >= 1073/100 = 10.73. |
| [T-236](packing/frontier/RESULTS.md) | 211, 241, 273, 307 | `V0` | `C0` | `S3` | `previously-published` | Evan Daniel reports Lean 4 proofs of Kevin Fang’s Theorems 1 and 2 (T-163), with no hypothesis: theorem1, s(n^2 - n + 1) < n for every integer n >= 15, and theorem2, that n^2 - n + 1 + p + 2q unit squares pack in a square of side below n whenever n >= 15 and 16p + 21q <= n - 15. |
| [T-246](packing/frontier/RESULTS.md) | 29 | `V0` | `C0` | `S3` | `previously-published` | Evan Daniel reports that the side sigma of the best known packing of 29 unit squares, Thomas Schadt’s packing as David Ellsworth improved it, whose exact certificates are T-155 and T-195, is a root of an irreducible integer polynomial p of degree 7213, so that p is its minimal polynomial: sigma = 5.93383346267692918968946061635201913843383418107…, the root of p that the source’s Krawczyk enclosure isolates, and p has a leading coefficient of 325 digits and coefficients of up to 5,074 digits. |
| [T-250](packing/frontier/RESULTS.md) | 33, 46, 61, 78, 97, 118, 141, 166, 193, 222, 253, 286, 321 | `V0` | `C0` | `S3` | `previously-published` | Hiroaki Hosono (wand125) reports a Lean 4 kernel proof of Evan Daniel’s finite premise Valid7, and with Daniel’s reduction a proof that s(k^2 - 3) = k for every integer k >= 6: a formalization of T-064, which this record holds at V3/C3 on two exact checkers of Valid7 and a build here of the reduction. |
| [T-251](packing/frontier/RESULTS.md) | 60, 77, 96, 117, 140, 165, 192, 221, 252, 285, 320 | `V0` | `C0` | `S3` | `previously-published` | Hiroaki Hosono (wand125) reports a Lean 4 kernel proof of Evan Daniel’s finite premise ValidTilt9, and with Daniel’s reduction a proof that s(k^2 - 4) = k for every integer k >= 8: a formalization of T-081 at k >= 8, which this record holds as reported, on two reported runs of ValidTilt9 and a build here of the reduction. |
| [T-003](packing/frontier/RESULTS.md) | 17, 18 | `V3` | `C3` | `S2` | `apparently-novel` | The sixteen-point set’s unavoidability ceiling lies in [4426213/1000000, 4427/1000): certification at the left endpoint, an exact escaping pose at the right, with the top strips’ a + 2b <= 2*sqrt(2) hypothesis identifying the closing mechanism at 753/250 + sqrt(2), inside the bracket. |
| [T-005](packing/frontier/RESULTS.md) | 13 | `V3` | `C3` | `S2` | `apparently-novel` | Bentz 2010, Lemma 10 is false as printed -- the middle replacement point (1, 1.74) is refuted by an exact escape certificate, and the published page image carries the same transposed text -- and true under the corrected reading (1.74, 1), with all three corrected replacement covers certified exactly. |
| [T-011](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S2` | `previously-published` | Trump’s 1979 packing is exactly valid: 11 unit squares in a square of side the published degree-8 algebraic number 3.877083590022814 …, with 14 of 55 pairs in exact zero-separation contact and 20 corner coordinates exactly on the boundary, so s(11) <= that side. |
| [T-031](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S2` | `apparently-novel` | At L = 96/25 and B = 9977/10000 on the 181-direction net (half-tangents k*207107/90000000, k = 0..180), the D4-symmetric point measure of total mass 10868617/1000000 = 10.868617 in cases/n11_corner_class_certificate/certificate.json, the retained exp-220 covering, charges at least 2000013/2000000 to every closed B-square at a net direction whose minimum of x + y is at least 1/2 in each of the four corner frames, decided by the exact event-cell sweep and by the interval branch and bound, which agree at that value. |
| [T-042](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S2` | `previously-published` | s(17) > 233009/50000 = 4.66018, by Guzhou0806 / N17 project’s R067 release of 28 September 2026. |
| [T-054](packing/frontier/RESULTS.md) | 45 | `V3` | `C3` | `S2` | `previously-published` | s(45) = 7 by a second, point-only route: the lower half by Hiroaki Hosono’s point-only measure of 28 September 2026, the upper half by the 7 x 7 grid. |
| [T-055](packing/frontier/RESULTS.md) | 21 | `V3` | `C3` | `S2` | `previously-published` | s(21) = 5 by a second, point-only route: the lower half by Hiroaki Hosono’s point-only measure, completed on 28 September 2026 with a Lean 4 reduction, the upper half by the 5 x 5 grid. |
| [T-058](packing/frontier/RESULTS.md) | 1-100 | `V3` | `C3` | `S2` | `previously-published` | A rectangle-density certificate with core side B = 9977/10000 and the 201-direction net of step D = 83/40000 cannot have mass below n at any side L >= α U, where U is the side of any packing of n unit squares and α = B(1 + D) = 399908091/400000000; if every orientation of that packing lies in the net’s D4 orbit, L >= B U suffices. |
| [T-059](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S2` | `previously-published` | wand125/square-packing-tools reports that its exact general_pose_tree checker reproduces all 12028 per-row core minima of Marc Leonard Overbeck’s n11 certificate, release v1.0.2, with global row minimum 999962528 units and all witnesses replayed. |
| [T-061](packing/frontier/RESULTS.md) | 11 | `V3` | `C3` | `S2` | `previously-published` | s(11) > 3875000000/999999999 = 3.875000003875000003875 …, by Ke Wang and Can Li’s Zenodo record of 29 September 2026, reported on jlevy/squares#247. |
| [T-065](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S2` | `previously-published` | s(17) <= 4.6755300936045509516342148538535054: seventeen unit squares fit in a square of at most that side. |
| [T-078](packing/frontier/RESULTS.md) | 12 | `V3` | `C3` | `S2` | `previously-published` | s(12) >= 31360/7901 = 3.96911783 …, by squarepacker (Ryu Sungjoon) after Evan Daniel, published on 2 October 2026 and reported on jlevy/squares#309. |
| [T-088](packing/frontier/RESULTS.md) | 69 | `V3` | `C3` | `S2` | `previously-published` | s(69) <= 8.82719465572975, by David Ellsworth’s packing of 69 unit squares, certified here exactly. |
| [T-089](packing/frontier/RESULTS.md) | 83, 87 | `V3` | `C3` | `S2` | `previously-published` | s(83) <= 9.63475764863195 and s(87) <= 9.83881526994915, by two packings by Allen Chang, the first optimized by David Ellsworth, certified here exactly. |
| [T-093](packing/frontier/RESULTS.md) | 17 | `V3` | `C3` | `S2` | `previously-published` | s(17) > 18641771/4000000 = 4.66044275, by Guzhou0806 / N17 project’s R071 release of 30 September 2026, on the charge of R068 (T-043). |
| [T-098](packing/frontier/RESULTS.md) | 68, 102, 103, 106, 110, 123, 126, 131, 132, 152, 154, 155, 156, 172, 177, 180, 181, 182, 199, 206, 207, 208, 209, 210, 211, 228, 236, 237, 238, 239, 240, 241, 259, 263, 268, 269, 270, 271, 272, 273, 297, 301, 302, 303, 304, 305, 306, 307 | `V3` | `C3` | `S2` | `previously-published` | For each of 48 counts n from 68 to 307, s(n) <= S', where S’ is the side of an exact rational packing Evan Daniel published on 5 October 2026: this register’s own known-best packing at that count, solved to its exact optimum. |
| [T-101](packing/frontier/RESULTS.md) | 28, 37, 39, 41, 50, 51, 53, 54, 55, 69, 70, 71, 83, 87, 88, 101, 104, 107, 108, 109, 122, 124, 125, 127, 128, 129, 145, 146, 147, 148, 149, 150, 151, 153, 170, 171, 173, 174, 175, 176, 178, 179, 197, 198, 200, 201, 202, 203, 204, 205, 226, 227, 229, 230, 231, 232, 233, 234, 235, 257, 258, 260, 261, 262, 264, 265, 266, 267, 290, 291, 293, 294, 295, 296, 298, 299, 300 | `V3` | `C3` | `S2` | `previously-published` | For each of 77 counts n from 28 to 300, s(n) <= S', where S’ is the side of an exact rational packing Evan Daniel published on 5 October 2026: this register’s own known-best packing at that count, the one the Kingbird catalogue prints, solved to a nearby exact point of minimizing the side. |
| [T-117](packing/frontier/RESULTS.md) | 105, 292 | `V3` | `C3` | `S2` | `previously-published` | Complete exact replay, independently re-implemented, confirms the finite rational upper-bound refinement at n = 105, 292. |
| [T-118](packing/frontier/RESULTS.md) | 68 | `V3` | `C3` | `S2` | `previously-published` | Complete exact replay, reproduced with the producer’s code, confirms the finite rational upper-bound refinement at n = 68. |
| [T-137](packing/frontier/RESULTS.md) | 70 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate by Eric Deleeuw, reported on jlevy/squares#483, proves a finite upper bound at the exact side it states: s(70) <= 8.88096037156625096037155737. |
| [T-139](packing/frontier/RESULTS.md) | 126 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate by Evan Daniel, published in his repository and reported by no issue, proves a finite upper bound at the exact side it states: s(126) <= 11.742640687119285146522492579501. |
| [T-146](packing/frontier/RESULTS.md) | 70, 102, 103, 123, 129, 146, 153, 236, 258, 263, 269, 292, 295, 302, 303 | `V3` | `C3` | `S2` | `previously-published` | Fifteen complete rational certificates from Evan Daniel’s display-regularized record lists, which no issue reports, prove finite upper bounds at their exact sides: s(70) <= 8.880960371555579594785501178639, s(102) <= 10.605828696431578360490734944053, s(103) <= 10.679232047361306442680936279997, s(123) <= 11.591378145497698159550863183468, s(129) <= 11.872029849081179973752429831968, s(146) <= 12.583782277415076881948309755914, s(153) <= 12.872029849081179973762429831968, s(236) <= 15.863955747159267422617702706295, s(258) <= 16.563448002133789379765816191273, s(263) <= 16.733166007899378970679613144039, s(269) <= 16.901513582189132198548012552701, s(292) <= 17.591378145497698159610863183468, s(295) <= 17.704232790736030358056092972112, s(302) <= 17.872029849081179973812429831968 and s(303) <= 17.913065462738532305839753791206. |
| [T-150](packing/frontier/RESULTS.md) | 146, 261 | `V3` | `C3` | `S2` | `previously-published` | Two complete rational source certificates by Robert Barnett, reported on jlevy/squares#505, prove finite upper bounds at the exact sides they state: s(146) <= 116279649124311595126849961042493265136092670741573762928668277775998122712863472766532671969348798419026610394581005669/9240437194455113887096299456817024243377978045957194209468060456305894240222303442118770000000000000000000000000000000 and s(261) <= 281511998443714605777671262552678001053511713995864784318453182156213791529093472577894719178723409384395264262601/16878452773388004800535351238155816857400040173477095354881922318666694517637251382500000000000000000000000000000. |
| [T-159](packing/frontier/RESULTS.md) | 102 | `V3` | `C3` | `S2` | `previously-published` | An exact rational certificate derived here from Rio Calle’s decimal layout of 102 unit squares, reported on jlevy/squares#529, proves a finite upper bound at the side the layout prints: s(102) <= 10.605828696455852. |
| [T-165](packing/frontier/RESULTS.md) | 176 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(176) <= 13.807637226802279523050752140325. |
| [T-167](packing/frontier/RESULTS.md) | 207 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(207) <= 14.880960371558556192074311116. |
| [T-168](packing/frontier/RESULTS.md) | 146 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(146) <= 6291891101975417145956733968525575683386443086533905641519426925380587272252740885402451051/500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-169](packing/frontier/RESULTS.md) | 261 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(261) <= 60221701896183155925623822067552396531186006689382586124901485272245038570679102391768853738640845762968885190194646113914622817225143520151264873514153447594856784993916447668795594139686908064452561271291314933291180992874044736240078222111748672780052136222253269408041817329591669640100566654264077488796569417423990746316944258046820136508658141713282417630107002587683964892225712832132809051198459587754731837534654563549531425572967566922458827712106584551155379606891894276892745499879038466854033251780879739643554702103280446489851484546104056691503474152741213554587705922412237998514260452502621555989906039903465080299767718489292438151410266412241443553912996153501809246611773602786410917605511496451072010703261644140260354724734077108181090405074464644068238476104240402870056122000746777426989961280021283237882422984517186879213359668962009071281220892663202830388800939868731631999073946444449/3610677900079007969706765943565336768719447884288352204035356284560922367257758833639504829783888314773470186559856651703840826986312510315164755650194437807425149383349412670053592606596086384850274071672011088362441130659512400319497229936794767986753014863986710537052753629434552337631447921268887522107208292732259544414433641519431486273344988404799773016119041232200157601295450248940554312915607588240758183597134737218881654441888759199840243417937275746123252418387728815666095108047599852739142587192176714235571601282650194803742120186930924408146376687967975698205674166080147009184200896016800571473933793928015380986107693008261921638483793126847396768411768614291571832645828780798475334365381997818684448262987968974484285109167302223926052090540071153696848666844652463042625831311185308825340533519645238451116030713985979718105294854931486199059291092660241441782826348588921333492299220000000. |
| [T-173](packing/frontier/RESULTS.md) | 153, 207 | `V3` | `C3` | `S2` | `previously-published` | Two complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(153) <= 12.87001385040448 and s(207) <= 14.880960371558. |
| [T-185](packing/frontier/RESULTS.md) | 175 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(175) <= 13.7671190241983642888907662905. |
| [T-187](packing/frontier/RESULTS.md) | 146 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(146) <= 12.583782190151860342292508597077. |
| [T-188](packing/frontier/RESULTS.md) | 211 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(211) <= 14.993549626299421038935530460882. |
| [T-190](packing/frontier/RESULTS.md) | 237 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(237) <= 15.902603638259596880179144254274. |
| [T-193](packing/frontier/RESULTS.md) | 88, 102, 123, 126, 175, 199, 204, 232, 258, 259, 266, 267, 292, 295, 301, 302 | `V3` | `C3` | `S2` | `previously-published` | Evan Daniel’s issue 639 reports exact algebraic sides for the record’s best-known packings at 23 counts. |
| [T-198](packing/frontier/RESULTS.md) | 229 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(229) <= 7825081627429265081627421439843/500000000000000000000000000000. |
| [T-199](packing/frontier/RESULTS.md) | 229 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(229) <= 7825080756947776580756939951343/500000000000000000000000000000. |
| [T-225](packing/frontier/RESULTS.md) | 204, 227, 229, 260 | `V3` | `C3` | `S2` | `previously-published` | Four complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(204) <= 14.808642840591493923068442871459, s(227) <= 15.563625652325149084792443723702, s(229) <= 15.650161513876431064009548865321 and s(260) <= 16.645753250519812194746296653316. |
| [T-228](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate of issue #675 reports a finite upper-bound improvement at the exact side it states: s(204) <= 101859759444979981360793459/6878398651426000000000000, below his #670 (T-226). |
| [T-229](packing/frontier/RESULTS.md) | 105, 204 | `V3` | `C3` | `S2` | `previously-published` | Two complete rational source certificates of issue 719 report finite upper-bound improvements at the exact sides they state: s(105) <= 674331486483935962030285457609/62500000000000000000000000000 and s(204) <= 882663895519250432/59604644775390625, below the case’s house best packing at each when it was reported, T-174 at 105 by 5.18e-12 and T-225 at 204 by 1.006e-8. |
| [T-231](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate of issue 719 reports a finite upper-bound improvement at the exact side it states: s(204) <= 14.808642830513087197802415708703, below T-229, the case’s house best packing when it was registered here, by 1.48e-11, and below T-225, the house when the author claimed it, by 1.01e-8. |
| [T-239](packing/frontier/RESULTS.md) | 303 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate of issue 755 reports a finite upper-bound improvement at the exact side it states: s(303) <= 223872029093440709529093216833/12500000000000000000000000000 = 17.90976232747525676232745734664, 9.89e-6 below T-230, the case’s house best packing when it was reported. |
| [T-242](packing/frontier/RESULTS.md) | 268, 304 | `V3` | `C3` | `S2` | `previously-published` | Two complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(268) <= 16.874361715869345824484822296466, 4.48e-12 below T-240 and 4.45e-3 below T-174, the case’s house best packing when it was reported, and s(304) <= 17.92689890035674158972360842897, 3.04e-9 below T-241 and 2.53e-3 below T-186, the case’s house best packing when it was reported. |
| [T-244](packing/frontier/RESULTS.md) | 172, 263 | `V3` | `C3` | `S2` | `previously-published` | Hyukdong Kim’s issue 804 reports an exact side for the best-known packing at 172 and at 263: each the packing’s side at a stationary (KKT) point of minimizing the side, and a root of an integer polynomial irreducible over Q. |
| [T-247](packing/frontier/RESULTS.md) | 297 | `V3` | `C3` | `S2` | `previously-published` | Hyukdong Kim’s comment of 25 October 2026 on issue 804 reports that the stationary side of the best-known packing at 297 is the only real root of an irreducible degree-21 integer polynomial, which the comment prints, so s(297) <= 17.7404172875438018509758015948842895936406549234461952734252335613502680498177981816058180396096276933…, and attaches an exact configuration at that side under CC0 1.0. |
| [T-263](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(299) <= 17.801238533979062111469738103353397755. |
| [T-264](packing/frontier/RESULTS.md) | 204 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(204) <= 14.807620995585208018039159918. |
| [T-265](packing/frontier/RESULTS.md) | 260 | `V3` | `C3` | `S2` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(260) <= 1045817814143413714427921537528704162855767253933/62872364692131569638734867237718772414897487626, about 16.6339825019226141. |
| [T-283](packing/frontier/RESULTS.md) | 270 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(270) <= 135425188826742430876823392268227093871980696715260327151518120513740712597220590813078171341983823047096309971065862995224792397317215234884511156640568560455084399127260139011043351856299251/7999999999999976123895832717642802188006863272634862077077304085907006310479032815829955835752491752787592111669420691272441400862583642946933891970394272174759098245017349764000000000000000. |
| [T-314](packing/frontier/RESULTS.md) | 147 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(147) <= 12.651043553172632772258400324749. |
| [T-318](packing/frontier/RESULTS.md) | 260 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(260) <= 16.633520939839760712361517061493. |
| [T-323](packing/frontier/RESULTS.md) | 292 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(292) <= 17.590016439230092219882547056721. |
| [T-329](packing/frontier/RESULTS.md) | 127 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(127) <= 5900396863307571/500000000000000 = 11.800793726615142, the exact side #1017 states; its title rounds it up at 12 places as 11.800793726616. |
| [T-334](packing/frontier/RESULTS.md) | 228 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(228) <= 15.59604311663176650670114683218812228, a side that terminates at 35 places. |
| [T-336](packing/frontier/RESULTS.md) | 305 | `V3` | `C3` | `S2` | `previously-published` | One complete rational certificate proves s(305) <= 179457558387415886710583983360138290031648651962347523515443824166144058057388817807/10000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-338](packing/frontier/RESULTS.md) | 90 | `V3` | `C3` | `S2` | `previously-published` | The exact rational certificate proves s(90) <= 283097290828433062400431254317097234439248852683102663418830216278332305959948738073773183281942509413305771080804753939783330863242170157550095973633087579198725959676783372420698609802953140657026017770845629744797804232145558959033371397710077808634454134575706283302518427812327221303833665806574374705101515921453620227217593400189656345684165330864292579767547387692201466190355530349739303723417126974888/28326615239379221810789364416434129669968904915114686353407118880620204374076650817760256940140475028161650688247701507442230362442862468879030277447161537073203535093323841480528455941097931502809848111311591800870227400461072285543158038901167057151654964432810489360950928816799550744689987469637659738662545878209056999259353234520372047980341155930915414876001901644295646775136930961803283801563962353985. |
| [T-339](packing/frontier/RESULTS.md) | 179 | `V3` | `C3` | `S2` | `previously-published` | A complete algebraic certificate proves s(179) <= S, where S = L70 + 5 = L207 - 1, approximately 13.8809603715555795947 . |
| [T-340](packing/frontier/RESULTS.md) | 232 | `V3` | `C3` | `S2` | `previously-published` | The exact rational certificate proves s(232) <= 9270312719729485877929206373413320495989325279994356754585588147902018110587184487947819712951080632778709877682641406525792984329872459482528829890785707061495821652810135547219579412757666012237586186337567217147007172617278098900363758100631329826464590734619989869582960875654445897909426117736054289275225019721874998198402417524487688089553767430972198452589477200328335963025106448602551664593698321331048229820084561043844787089034096067234445374813673746729769564689079169200687625618289234191131919898927220533576604045243998141553076352626536963615334791811819997/588235294117647058823529411764705882352941176470588235294117660139747159257401467336361151193546869151109875535820966285100341240999861309741583087078902320472176017647058823529411764701813789837722598667956670720086238899315152071578554137848370269991690764572029136234457299724620019118270213963949020037979710625751269519498023451143979303872982865313425336527741723515308701458447866907525455056948131000838712795944865753708999227849401207650378790704223290535374100416479150656560741613024941133941238391330897600414405049312657790600260891462129807065622784225881935. |
| [T-355](packing/frontier/RESULTS.md) | 264 | `V3` | `C3` | `S2` | `previously-published` | Joost de Winter’s exact rational certificate (#1127 Part 2, published in JoostdeWinter/square-packing) proves s(264) <= 83860841511300930363919790351832592188547902717167023535503201798017/5000000000000000000000000000000000000000000000000000000000000000000, which terminates at 67 decimal places as 16.7721683022601860727839580703665184377095805434334047071006403596034. |
| [T-363](packing/frontier/RESULTS.md) | 55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261 | `V3` | `C3` | `S2` | `previously-published` | Joost de Winter’s exact algebraic-side bundle of 2 December 2026 (JoostdeWinter/square-packing, attachments/exact-sides-11.zip, Part 1 of issue #1127) provides exact algebraic realizations for eleven existing registered frontier designs at n in {55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261}: exact quadratic closed forms (29 + sqrt(7))/2 at 234 and (15 + sqrt(337))/2 at 261, full number-field witnesses at 206 (degree 56, irreducible mod 29) and 235 (degree 83, irreducible mod 113, matching Ellsworth and Cantrell’s polynomial), a degree-110 irreducible side polynomial and angle-field map at 236, and Chang’s degree-672 root at 83. |
| [T-364](packing/frontier/RESULTS.md) | 261 | `V3` | `C3` | `S2` | `previously-published` | Joost de Winter’s finite-neighborhood geometric proof of 2 December 2026 (JoostdeWinter/square-packing, n261.zip inside attachments/exact-sides-11.zip, Part 1 of issue #1127) establishes that Ryan Xu’s 261-square packing (registered historically as T-174 and realized exactly in Q(sqrt(337)) at S_0 = (15 + sqrt(337))/2 = 16.67877987534290964925. |
| [T-368](packing/frontier/RESULTS.md) | 228 | `V3` | `C3` | `S2` | `previously-published` | The 20 November follow-up to issue #1038 supplies 228 unit squares in a square of exact side S=15+t, where t is the root of t^7+11*t^6-153*t^5-1433*t^4-1250*t^3+4706*t^2-6839*t+2861 in the original certificate’s rational isolating interval. |
| [T-371](packing/frontier/RESULTS.md) | 109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295 | `V3` | `C3` | `S2` | `previously-published` | Joost de Winter’s issue #1061 submission of 21 November 2026 (algebraic-12.zip, using Evan Daniel’s contact solver and number-field reconstruction tooling) provides exact irreducible number-field realizations for eleven existing registered constructions at n in {109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295} — degrees 5 to 12 across the ten low-degree counts and degree 44 at n = 109, with n = 259 retained solely as a dependency — together with three exact algebraic identities between construction sides: L199 = L172 + 1 (degree 5), L268 = L129 + 5 (degree 7), and L292 = L259 + 1 (degree 5). |
| [T-358](packing/frontier/RESULTS.md) | 18 | `V3` | `C2` | `S2` | `previously-published` | zengxiaohan66-ui’s computational case exclusion of 3 December 2026 (zengxiaohan33/n18-at-least-four-tilted) shows that any packing of 18 unit squares with pairwise disjoint interiors in a square of side L <= 60286/12500 = 4.82288 (boundary contact allowed) requires at least four tilted squares, excluding all configurations with 15 or more strictly axis-parallel squares across 161 symmetry-reduced placement classes and 574 OR-Tools CP-SAT integer-relaxation subproblems. |
| [T-261](packing/frontier/RESULTS.md) | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 30, 31, 32, 33, 34, 35, 36, 38, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 52, 53, 54, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 70, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 84, 85, 86, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 104, 107, 109, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 124, 125, 127, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 147, 148, 149, 150, 151, 153, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 173, 175, 176, 178, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 200, 202, 203, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 229, 230, 232, 233, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 258, 260, 261, 264, 265, 267, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 293, 294, 298, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323, 324 | `V3` | `C1` | `S2` | `previously-published` | Evan Daniel reports that 233 source configurations of field degree at most 4 are local minima of the side under the source’s matched-index convention (IsLocalMinPacking: a pose ball, squares matched by index, angles modulo 90 degrees, non-strict), by Theorem C of grade-C.md, a second-order sufficient condition that allows exact flat motions, checked exactly in each configuration’s number field by gradec.py; at 230 and 261 after dropping the 24 rows at each that carry zero force. |
| [T-345](packing/frontier/RESULTS.md) | 18 | `V3` | `C1` | `S2` | `previously-published` | zengxiaohan66-ui’s written proof of 27 November 2026 (zengxiaohan66-ui/square-packing-18-case-exclusion, v0.2) gives a conditional statement about one family of configurations: if a square of side L holds 18 unit squares with pairwise disjoint interiors, 16 of them parallel to the container and each of the other two of reduced tilt in [36°, 45°], then L >= 603/125 = 4.824. |
| [T-356](packing/frontier/RESULTS.md) | 18 | `V3` | `C1` | `S2` | `previously-published` | zengxiaohan66-ui’s restricted branch analysis of 4 December 2026 (zengxiaohan33/n18-bc-transverse-exclusion) gives a conditional local statement at n = 18 and fixed container side L = 4.82287 = 482287/100000: inside [0, L]^2, with 14 axis-parallel unit squares strictly covering the 4 by 4 mark array (t_i, t_j) minus (t_1, t_1) and (t_1, t_2) (where t_i = 0.99999 + i(L - 2 * 0.99999)/3) and four clockwise-rotated unit squares A, B, C, D whose centers lie independently within +-0.20 of (1.31, 1.39), (2.13, 1.96), (1.69, 2.86), and (2.46, 3.51) with angles in [-45°, 0°], requiring B and C to separate along a transverse edge normal (-sin θ_i, cos θ_i) (i in {B, C}, either sign) admits an explicit 16-square BC placement, while adding A alone (17 squares), adding D alone (17 squares), or adding both A and D (18 squares) is infeasible. |
| [T-120](packing/frontier/RESULTS.md) | 102 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports s(102) <= alpha_102, where alpha_102 is the feasible side of the source configuration and the selected root of the degree-8 integer polynomial in reported-catalogue.json, new_form_claims.102, with its retained rational root interval, whose ends agree to 24 places, so s(102) <= 10.607174680176051125342523… The same source asserts that this polynomial is minimal; that additional algebraic assertion has not been independently established here. |
| [T-121](packing/frontier/RESULTS.md) | 106 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports s(106) <= alpha_106, where alpha_106 is the feasible side of the source configuration and the selected root of the degree-32 integer polynomial in reported-catalogue.json, new_form_claims.106, with its retained rational root interval, whose ends agree to 24 places, so s(106) <= 10.822908044132847555086207… The same source asserts that this polynomial is minimal; that additional algebraic assertion has not been independently established here. |
| [T-122](packing/frontier/RESULTS.md) | 152 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports s(152) <= alpha_152, where alpha_152 is the feasible side of the source configuration and the selected root of the degree-40 integer polynomial in reported-catalogue.json, new_form_claims.152, with its retained rational root interval, whose ends agree to 24 places, so s(152) <= 12.830718800976609954865516… The same source asserts that this polynomial is minimal; that additional algebraic assertion has not been independently established here. |
| [T-123](packing/frontier/RESULTS.md) | 177 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports s(177) <= alpha_177, where alpha_177 is the feasible side of the source configuration and the selected root of the degree-32 integer polynomial in reported-catalogue.json, new_form_claims.177, with its retained rational root interval, whose ends agree to 23 places, so s(177) <= 13.82297973416944860009365… The same source asserts that this polynomial is minimal; that additional algebraic assertion has not been independently established here. |
| [T-124](packing/frontier/RESULTS.md) | 1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 20, 21, 22, 23, 24, 25, 28, 30, 31, 32, 33, 34, 35, 36, 42, 43, 44, 45, 46, 47, 48, 49, 56, 57, 58, 59, 60, 61, 62, 63, 64, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323, 324 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports that 178 configurations are non-strict local minima under the source matched-index perturbation convention. |
| [T-234](packing/frontier/RESULTS.md) | 21 | `V0` | `C0` | `S2` | `previously-published` | Hiroaki Hosono (wand125) reports a Lean 4 proof that s(21) = 5 with no hypothesis, a formalization of the point-only route T-055 registers, whose Lean reduction took the capture bound as an assumption. |
| [T-235](packing/frontier/RESULTS.md) | 59 | `V0` | `C0` | `S2` | `previously-published` | Hiroaki Hosono (wand125) reports a Lean 4 kernel proof that s(59) = 8, a formalization of T-066, whose lower half this record holds on a replay of Evan Daniel’s zmx2 over the same cover. |
| [T-238](packing/frontier/RESULTS.md) | 2, 3, 4, 5 | `V0` | `C0` | `S2` | `previously-published` | chelokot reports Lean 4 proofs that s(2) = s(3) = s(4) = 2 and s(5) = 2 + 1/√2 = 2.70710678118654752440…, and Evan Daniel Lean 4 theorems on rectangles from which those values are read at equal sides: a formalization of T-237, the classical values, and the first proof-assistant routes to them the record holds. |
| [T-249](packing/frontier/RESULTS.md) | 12 | `V0` | `C0` | `S2` | `previously-published` | Evan Daniel reports a Lean 4 kernel proof that s(12) >= 15680/3951 = 3.9686155…, a formalization of T-049, which this record holds at V3/C3 on a replay of his arrangement sweep and its own interval coverage of the same certificate. |
| [T-155](packing/frontier/RESULTS.md) | 28, 29, 37, 39, 41, 50, 53, 54, 55, 69, 71, 83, 87, 101, 104, 107, 109, 122, 124, 125, 128, 145, 147, 148, 149, 151, 170, 171, 173, 174, 178, 197, 198, 200, 201, 202, 203, 204, 205, 226, 227, 229, 230, 231, 233, 234, 235, 257, 260, 262, 264, 265, 291, 293, 294, 296, 298, 299, 300 | `V3` | `C3` | `S1` | `apparently-novel` | For each of 59 counts n from 28 to 300, s(n) <= s_n, where s_n is the exact side of a rational packing that this project made from the register’s known-best witness at n with Evan Daniel’s exact solver and regularizer and decided here over Q; at 57 of the counts it is measured here as the witness’s packing, and at n = 204 and 299 that is not decided. |
| [T-156](packing/frontier/RESULTS.md) | 290 | `V3` | `C3` | `S1` | `apparently-novel` | s(290) <= 17.53553390593273762200422181052425, which is 70142135623730950488016887242097/4000000000000000000000000000000 exactly, by monotonicity from T-155 (a packing of 291 unit squares contains a packing of 290): T-155 certifies n = 291 at exactly this side. |
| [T-166](packing/frontier/RESULTS.md) | 153 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(153) <= 12.870013850407034002770080892. |
| [T-170](packing/frontier/RESULTS.md) | 105 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(105) <= 10789303783748158830926836660039617659736218711424421332884365754662904597598593330008796151/1000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-171](packing/frontier/RESULTS.md) | 272 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(272) <= 1696558647483767063575600703342204556962987576825904423514291493830293022275118026464939778830359993334240647227/100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-174](packing/frontier/RESULTS.md) | 68, 70, 84, 86, 88, 102, 103, 105, 108, 110, 123, 126, 127, 129, 130, 131, 132, 146, 153, 155, 156, 172, 175, 176, 179, 180, 181, 182, 199, 204, 206, 207, 208, 209, 210, 211, 228, 232, 236, 237, 238, 239, 240, 241, 258, 259, 261, 263, 264, 266, 267, 268, 269, 270, 271, 272, 273, 292, 295, 297, 301, 302, 303, 304, 305, 306, 307, 308 | `V3` | `C3` | `S1` | `previously-published` | PingYou Ltd’s pull request 574 reports finite upper-bound improvements at 68 counts: sixty-four complete rational source certificates, at 68, 84, 86, 88, 102, 103, 105, 108, 110, 123, 126, 127, 129, 130, 131, 132, 146, 155, 156, 172, 175, 176, 179, 180, 181, 182, 199, 204, 206, 208, 209, 210, 211, 228, 232, 236, 237, 238, 239, 240, 241, 258, 259, 261, 263, 264, 266, 267, 268, 269, 270, 271, 272, 273, 292, 295, 297, 301, 303, 304, 305, 306, 307 and 308, and algebraic ones at 70, 153, 207 and 302. |
| [T-186](packing/frontier/RESULTS.md) | 129, 154, 156, 175, 176, 204, 232, 264, 271, 302, 303, 304 | `V3` | `C3` | `S1` | `previously-published` | Twelve complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(129) <= 593500692520223217223007670039029699948354116213961/50000000000000000000000000000000000000000000000000, s(154) <= 646060328856631552497101463610355043240689434277149/50000000000000000000000000000000000000000000000000, s(156) <= 648958292691713822691804519015415761935309055406679/50000000000000000000000000000000000000000000000000, s(175) <= 6882087158743298314645090738433738429734596852921042192847398468605899002561978177069845581/500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(176) <= 137958723184364072631738953307277133712331066995515103744502117015291642972051776912348029686675350647263/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(204) <= 740433161719347828316145172430104761481126338872178671530915993369069066972891707484286255665843382616078162213/50000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(232) <= 1576417431748659662929018147686747685946919370584208438569479693721179800512385635413969116208071951422158405421/100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(264) <= 838736756619391642122125861799894632619976183429475268094914028891692156889593756790740302236975468449744536043/50000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(271) <= 1694899235645120560305712851306208344982773066757282853717334516897079238059065607134656903415421834818577532691/100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000, s(302) <= 893500692520223217223007670039029699948384116213961/50000000000000000000000000000000000000000000000000, s(303) <= 223874478638373849767708018731100462502930758319276667065271354307189968584331641646777792095999047220400719209/12500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 and s(304) <= 1792942775807517496548703186140836311278604266912137/100000000000000000000000000000000000000000000000000. |
| [T-195](packing/frontier/RESULTS.md) | 29 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(29) <= 24534865107674036688168549876397025785476132874112370099771467927504056975875987776681455985875024244254213572886097261458084288767455559197653938689488649902066228662684853391396663327014033932373723477506069710425226218750526706135891585179797517343019488443339867249715360890013756666854628979176900944993305442261602772842180838440053667420917480395180220066666602334511722453879594972998191138612834034189666510059905050426568116428378640731543810807747891542284864038369907643508459843509205620695587608368557533498173488519528447981793482358600152308521631459565592767014183052501199151931076562879250106887616015278050875978119717926899218680011808702390993996536195830670260972350387443818823426662369027496193945575599138014543670320983369783863929251334778825936608589267984001537304179324158789246196108802236193481133294548709295335474346256527544613659984746868470460857727484675678537346741164019856884567986913934704956927321686209550808604138457927403334411832210594036476801938126308790969489032002021963023705206483679471872149687890566611443899435653214191799667499764111469459385033095127931344323459448933275284125181277683793104256050531452804725334403790564783668180540557925744070464684545649032408833632838438910661813484030778674222303675402958374138153085439248296679730701126691111630742632653637849625799540379878830607499958400806445626950768552900180049729020839822237918053913692758374445410695986201178837254745307861725778970345267181802138568964810374228407899464496680162178116797606104631259924089248154437042373925033307272942769766239315424518195846205980008361535060213644205099149816040655058140387176369175347126651923289738983179736034453072062298517733929444973959326041866213931560671058617171889088120835739271365353588567878531477697526577302776627625153488856099874787185474253160414731224686151501675402728352580934099397733963238715051627968686911414459275184683424784163644191544707377182384601048542578683951517983159198963572073487749781532348390081793066311053790977197895164959450212581707715858563399258411304003599006319077167663800875019623826094756719222309800908141246359094069406089611981416987407570927946930756422932236652442311952880289753229889653917790471125660627044950535988555435869596551538259114765832766790488411832484772360835487671284213135964427186102124863000233796141278872662965770217771690365276248657719966519254396208/4134741101514774825128795556716042227961798785923906182461358460239918424782567413226407211403203065887739199609118084844533471798679416900735032687473222139680760065590940944078234018015370334443128772607933060444000826617769429646882194583220599963273124225726071777932738764595777987721482365783510337019481236506878836287721256689347799807863951388092667648197563925993938390556531505228608954855292930046726399665713751905730833652017210190663827825661322365063724262883246743380492604927786523721825931831886303155063551654710154578169238652367383102078792000130468658641539801741146889224943442810013209072949461457217339392927864030591169892883726839884880594167460487749243589056331690253699842043479578088884954988951340936860924955322743194977380476502898903410854524818203652027795198144692092594657450033887027432586825094110442844464606853681664319033486389387445736214034648895232429305200383123921501470838824817050243022153810427067912956942772219391824845560443747547400843195049198930533146285574982530233459642803642285852596410633979360461440217163898024968451883257550199336829150031495720132797637319132645987063404501212699321705824766887053681261752487880911742084111713948715586118826460029866243412955813075255128613682606937176468037935097555448704569843358216916775243025949351743902174698612665846213152609786378184952030306093106808751354257494437791937397557320503668105995208209305535886191424772995183160168155795973488716123209693421756294653489941963987963470670675939442599780713172144359901210230692152439814696253554319377531586894873990381499235730768339867996867328907448233810242342899234366597370788054658934954410215490093061628299835361415650502735274254384722944822121189889481733221480599225541033150521791602097236911676058943766150551365114305649138572343660857535228979083917905543053139843750484912743933307704134563365828870127440166022411140550453711645377040805715862280799298958039516958431092020836360669755785671136319313346695819974050474113917337370449084604146353831484738751871298385136659525010746969348827942534339711929337559777205045248731333573416596885461197747132145825993130411956264953672744857178743458111168300805276706096833515134514702136577188472029912623847531283031692405241550695989903352952233750694266905747073315282264735651376143483435574343954773982361734961798348911999812513553974602740493739669761924137585813615. |
| [T-259](packing/frontier/RESULTS.md) | 130 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(130) <= 11.902430645982265758612919640554, 2.08e-12 below Francisco Couzo’s certificate of issue 843 (T-254), the same arrangement, and 2.05e-3 below the case’s house best packing when it was reported, T-174. |
| [T-285](packing/frontier/RESULTS.md) | 199 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(199) <= 1461468985328358057514628890087947061618972730200175769881498026931092424681356737007190165664341823168492765447/100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-286](packing/frontier/RESULTS.md) | 172 | `V3` | `C3` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states, a rational with a denominator of 670 digits: s(172) <= 13.61468985328358057514628890087947061618972730200175…, which rounds up to 13.6146898532835806 at 16 places. |
| [T-315](packing/frontier/RESULTS.md) | 156 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(156) <= 12.977053087494616205652876713394. |
| [T-316](packing/frontier/RESULTS.md) | 180 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(180) <= 13.915618502787316117970670866716. |
| [T-321](packing/frontier/RESULTS.md) | 270 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(270) <= 16.928148603339607384058475178539. |
| [T-325](packing/frontier/RESULTS.md) | 299 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(299) <= 17.801004434251766824147518370008. |
| [T-326](packing/frontier/RESULTS.md) | 307 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(307) <= 17.97923096038388460435506303874. |
| [T-330](packing/frontier/RESULTS.md) | 127 | `V3` | `C3` | `S1` | `previously-published` | One complete rational certificate proves s(127) <= 5900396863307481119664515678048233366964863482714849291045437/500000000000000000000000000000000000000000000000000000000000. |
| [T-341](packing/frontier/RESULTS.md) | 127 | `V3` | `C3` | `S1` | `apparently-novel` | The retained rational centre and half-angle certificate proves s(127) <= 11800793726614962238623103308879/1000000000000000000000000000000. |
| [T-342](packing/frontier/RESULTS.md) | 305 | `V3` | `C3` | `S1` | `apparently-novel` | The retained rational centre and half-angle certificate proves s(305) <= 44864389596853971677645995840034572507912162990586880878860956041536014514347204438234416389597/2500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000. |
| [T-346](packing/frontier/RESULTS.md) | 264 | `V3` | `C3` | `S1` | `previously-published` | Kaelan Yim’s exact rational certificate proves s(264) <= 6807010167861674423442345362971581053221927158733622211168271311032793351262153128303086533662058369399648259104636256998830702545905138631936675051617474721861905376727923194865207552939894886961566349184967710495985833524111241755620935531119816657400571907571712660546460968118834519328437522759982209268305523967962643386795593627/405851529990788316287855750663820710924303511084826530844320864044793788842076985315940155655213603754257746597736872717537642737023238479681978701201508517612801030182657926548477475990483695936099700197998668481014258042334682410073019769405068274884152701803588540111292321805113190634680372852175000000000000000000000000000000000. |
| [T-369](packing/frontier/RESULTS.md) | 105, 127, 130, 156, 180, 182, 260, 270, 272, 299, 304, 307, 308 | `V3` | `C3` | `S1` | `previously-published` | Joost de Winter’s 13 exact rational certificates in jlevy/squares#1063 (rational-enclosures.zip, attachment 35205234) prove finite upper bounds s(n) <= S at n = 105, 127, 130, 156, 180, 182, 260, 270, 272, 299, 304, 307 and 308, each formed by uniform center scaling and translation with fixed orientations. |
| [T-253](packing/frontier/RESULTS.md) | 154, 155, 183, 211, 227, 236, 237, 241, 271 | `V0` | `C1` | `S1` | `previously-published` | Nine complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(154) <= 12.9211009407616805497273710781811018832596, s(155) <= 12.9522609446505640351376570514307748530773, s(183) <= 13.9995801787362525019414750957971146726967, s(211) <= 14.993549626299421038785594964633603835513, s(227) <= 15.5636256523251490846368074671935498402163, s(236) <= 15.8619343906073586170851792275034202808198, s(237) <= 15.9026036382595968800201182179071384887302, s(241) <= 15.9871170951502387581618869582526723489714 and s(271) <= 16.9489477337136575105539116351026963841491. |
| [T-260](packing/frontier/RESULTS.md) | 105, 146, 156, 229, 308 | `V0` | `C1` | `S1` | `previously-published` | Five complete rational source certificates of issue 846 report finite upper-bound improvements at the exact sides they state: s(105) <= 10.789303783742975392483567321744, s(146) <= 12.583782190151860342291508597077, s(156) <= 648958292691713822691804519015415761935308555406679/50000000000000000000000000000000000000000000000000, s(229) <= 15.650161513876431064008548865321 and s(308) <= 17.997149121270908735152160752315. |
| [T-280](packing/frontier/RESULTS.md) | 299, 303 | `V0` | `C1` | `S1` | `previously-published` | Two complete rational source certificates report finite upper-bound improvements at the exact sides they state: s(299) <= 49520681639553253091959720304954604907070758384704238109808721459262431205131612278389503816375037/2781903786522383536263046420444731316926020496322871983755429706465280000000000000000000000000000 and s(303) <= 1159243312382833490764400031561352875121611202900949162484560193631809228369410184762453/64755723279645431239980480646475572327964543123998048064000000000000000000000000000000. |
| [T-281](packing/frontier/RESULTS.md) | 130 | `V0` | `C1` | `S1` | `previously-published` | One complete rational source certificate reports a finite upper-bound improvement at the exact side it states: s(130) <= 12971572518503349393832850076636691474305902182478289654941561/1089825507438012248624046765161000000000000000000000000000000, 1.96e-14 below T-259, the house, and the same 12-place print, 11.902430645983. |
| [T-129](packing/frontier/RESULTS.md) | 105, 130, 292 | `V0` | `C0` | `S1` | `previously-published` | Complete author certificate reports at 105, 130 and 292 are retained with matching inputs and separate immutable pins, at the exact sides they state: s(105) <= 10.806077865519704632682966129102, s(130) <= 11.911187706535762355657987890878 and s(292) <= 17.597249391156465040647414499422. |

| Significance | What [`epistemics.md`](epistemics.md#significance-and-novelty) anchors it to |
| --- | --- |
| `S5` | Movement on a central open case or broad external adoption |
| `S4` | A reusable technique, bound family, or resolved disputed value |
| `S3` | A substantive case result or machine audit |
| `S2` | A citable detail that changes no theorem |
| `S1` | Bookkeeping or a routine consequence |

<!-- END GENERATED: results-headline -->

### Research Program Status and Roadmap

This is the current repository-wide roll-up.
The enforced records own the facts: agenda and commitment state lives in the
[agenda records](packing/campaign/agendas/), session accounting in the
[session records](packing/campaign/agent-sessions/README.md), and exploration state in
the [exploration records](packing/campaign/explorations/). The
[`agenda-map.md`](packing/campaign/agenda-map.md) and
[`session-close-report.yaml`](packing/campaign/session-close-report.yaml) are generated
views of those sources, the [generated ledger](packing/campaign/ledger.md) derives
hypothesis status and summarizes experiment verdicts, and the
[frontier register](packing/frontier/results.yaml) owns promoted results.

<!-- BEGIN CURRENT-RESEARCH-STATUS -->

| Record | Total | State |
| --- | ---: | --- |
| Agendas | 43 | 20 active; 16 completed; 6 paused; 1 superseded |
| Commitments | 443 | 233 complete; 65 stopped; 72 blocked; 31 ready; 22 tentative; 20 in progress |
| Sessions | 186 | 105 completed; 81 stopped; all terminal |
| Explorations | 50 | 30 linked to proposed hypotheses; 20 uncodified |
| Hypotheses | 283 | 74 confirmed; 48 refuted; 75 blocked; 24 unresolved; 20 open; 37 open questions; 2 result registered; 2 abandoned; 0 running; 1 exhausted |
| Experiments | 246 | 94 accepted; 53 rejected; 63 unresolved; 12 baseline; 18 blocked; 5 abandoned; 0 in progress; 1 exhausted |
| Frontier results | 371 | 371 registered, 337 by others |

<!-- END CURRENT-RESEARCH-STATUS -->

The agendas divide into six practical eras.
Agendas 001–010 built the campaign record, controls, constructive search, and first
exact-promotion machinery.
Agendas 011–017 made verification and result disposition routine.
Agendas 018–023 tested scaling, restricted covering programs, and the validation loop.
Agendas 024–028 built on the $3.81$ result with adaptive and structural routes.
Agendas 029–033 and 035 developed conditional-owner geometry, T-025/T-026, and the
now-paused incremental follow-ups.
[Agenda 036](packing/campaign/agendas/agenda-036-n11-strategy-reset-roadmap.md) is the
strategy-reset queue, and
[Agenda 037](packing/campaign/agendas/agenda-037-n11-relational-certificate-program.md)
is the relational-certificate queue opened by the overnight review, and
[Agenda 040](packing/campaign/agendas/agenda-040-overnight-lower-bound-loop.md) is the
current overnight lower-bound queue opened by Session 143’s review.
The generated agenda map, not this narrative, summarizes commitment state.

[Session 143](packing/campaign/agent-sessions/session-143-lower-bound-math-review.md) is
the latest terminal closeout: its four research lanes and three adversarial reviews
produced
[X-040](packing/campaign/explorations/X-040-lower-bound-mechanisms-beyond-the-one-body-ceiling.md),
registered H-222 to H-231, opened agenda-040, corrected the Bentz 2016 transcription
(D-505, D-506), and selected BC-361 under `think-pogj` as the next entry; no bound
moved.
[Session 142](packing/campaign/agent-sessions/session-142-stack-correctness.md) is
the preceding terminal closeout: its correctness review replayed all four retained n=18
certificates, repaired the stack in PR 202, and preserved `think-qqzs` as the next
entry. The corrected code passed the full checkpoint; unchanged lower PR heads remain
independently unready.
[Session 141](packing/campaign/agent-sessions/session-141-n100-research.md) closed the
preceding research pass: T-029 retained $s(18) \ge 1871/400$, T-030 retained
$s(18) \ge 4679/1000$, H-218 and H-220 stay unconfirmed, and `think-qqzs` remained the
next entry. [Session 140](packing/campaign/agent-sessions/session-140-lb-survey.md)
closed the stacked-PR survey of $n \le 100$ lower bounds; it retained T-028
$s(18) \ge 187/40$ and does not confirm H-218.
[Session 139](packing/campaign/agent-sessions/session-139-n11-overnight-research.md)
retained T-027 $s(18) \ge 467/100$ after encode-only timed out unresolved.
[Session 138](packing/campaign/agent-sessions/session-138-n11-overnight-review.md) is
the preceding route-selection handoff: PR 193 merged its records as `4ad98e90`,
`think-4woh` is closed, and certification debt now sits under `think-qqzs`. The five
X-037 owner decisions are resolved under [`epistemics.md`](epistemics.md).
`stopped` is not a scientific failure; it includes time limits, guarded refusals,
administrative handoffs, and work deliberately ended after its next evidence was
identified. The late-session arc moved from certificate production and exact dilation
through owner geometry and bounded negative tests, then through the T-025/T-026
publication stack, research-state reconciliation, the CI-efficiency block, and the
overnight n=11 route review.
Use the generated close report for individual session clocks and never add child-session
resource totals to their parent roll-up.

The exploration namespace has deliberate gaps; an absent identifier is not a missing
report.
Some explorations link forward through `proposes`, while others remain uncodified
observations or strategy notes.
The most consequential recent synthesis is X-027’s ceiling for pure point/density
certificates, followed by X-028’s strategy portfolio and the scoped BC303 drafts
X-029–X-031, followed by X-032’s no-target Route S compression contract and X-037’s
ranked relational-certificate slate.
A draft or proposed direction is not a registered hypothesis, and a registered
hypothesis is not a frontier result.

The exact value is now $s(11) = T = 3.877083590022814\ldots$ by T-060 and T-011. Session
152 fully replayed and mathematically reviewed Overbeck’s earlier external certificate,
which closed 95.89% of the gap from T-026 to the Trump upper bound; Wang and Li’s
scaling of it (T-061) then added $3.9 \times 10^{-9}$. Session 153 independently
certifies every one of the 12,028 parent-angle intervals by directed-rounding box
coverage, with no stalled or exhausted boxes.
The event-sweep replay remains C3 by itself; the complete native decision and reviewed
transfer theorem provide method-distinct C4 confirmation of the strict bound.
Research on $s(11)$ lower bounds is now method development only: T-060 settles the
value. The pure point/density ceiling $38200/9977 \approx 3.8288$ lies only about
$0.00236$ above T-026, so additional heavy work for microscopic gains in that language
is paused.
T-033 remains the controlled first-party net-refinement result: it moved T-026
by $0.00055013825660$, but the unchanged family’s ceiling
$955000/249507 \approx 3.82755$ is already below $3.875$ and cannot improve the current
global bound. Changed weights, sites, parent domains, or charge atoms remain separate
hypotheses. H-160/exp-158 and H-162/exp-160 are registered but blocked before target
invocation. H-163 is registered and unresolved via exp-161; its target-blind instrument
merged in PR 182. Encode-only timed out with no JSON. `--search` did not run.
`think-ufmk` registered that experiment; a scientific target still requires the live
`--check`, `--authorize-target exp-161`, and a coverage-encoding search that is not an
admission-control manifest.
The retained source and control work carries no scientific verdict.

BC-339’s W7 pipeline-improvement and W8 reconciliation are complete and certified.
BC-347’s source-bound
[Astra Max mathematical audit](docs/project/reviews/review-2026-09-14-small-n-significant-progress-mathematical-audit.md)
and roadmap integration are also complete and certified; they ran no scientific target
and changed no frontier claim.
BC-346’s
[W10 route-selection review](docs/project/reviews/review-2026-09-14-n11-w10-route-selection.md)
is certified and selected the due BC-340 efficiency checkpoint.
BC-340 is now complete: VE-005 removed repeated whole-corpus parsing from the branch
cost rollup behind an exactly-once load guard and unchanged-output checks.
Its three alternating local pairs reduced the rollup’s median from 47.72 to 2.31
seconds, and the first candidate hosted checks tier passed in 106.38 seconds against the
unchanged 195-second ceiling.
This is validation evidence, not new mathematics.
BC-355 / `think-97we` reconciled the later Pages, Packing, budgeting, and
validation-lane work into one exact-head topology.
[Session 136](packing/campaign/agent-sessions/session-136-ci-topology-reconciliation.md)
stopped after the implementation handoff and
[Session 137](packing/campaign/agent-sessions/session-137-ci-topology-continuation-recovery.md)
recovered it; PR 188 merged as `042e791c` and PR 185 merged as `d7f9d94d`, and
`think-97we` is closed.
What that closure did not carry is the 180-second hosted wall: by owner decision the
pull-request walls are advisory under the open `think-g4n9` until they hold on hosted
runners, so BC-355’s agenda cell still records `in_progress`. The block ran no
scientific target and changed no theorem, hypothesis verdict, n=11 bound, or frontier
record. The order as it stood before T-060 settled $s(11)$, kept as a record, was:

1. BC-361 / `think-pogj` is the active block, opened by Session 143’s review in
   [agenda-040](packing/campaign/agendas/agenda-040-overnight-lower-bound-loop.md).
   Session 144 decides H-223, H-224, and H-225 on the stock instruments under `exp-213`
   to `exp-215`, with the BC-362 Bentz 2016 replay lane beside it.
   BC-357 / `think-qqzs` stays the registered n=6 calibration entry in agenda-037: it
   closes M7’s n=6 point bracket at 299/100 after the G5 site-merge fix and can fill an
   idle slot.
2. BC-354 / `think-0t5y` stopped at Route A’s representation boundary.
   Its source inventories found no complete 80-stratum negative-root producer, matched
   exact baseline, conditional gate, or method-distinct replay.
   No target ran and no physical root closed.
3. BC-343 remains the standing Route S commitment; `think-ufmk` is its sole scientific
   entry, on a fresh planning branch.
   [X-032](packing/campaign/explorations/X-032-route-s-threshold-compression.md) and
   [H-163](packing/campaign/hypotheses/H-163-route-s-threshold-compression.md) freeze
   T-025 as the sole matched control, its exact 119-orbit support universe, and the
   at-most-23 positive-orbit criterion.
   T-026 is only a support-and-rescaling sentinel.
   Session 134’s source-distinct review refused the first admission checkpoint.
   Session 135 then discharged all four retained guards: complete source contents bound
   to a declared Git revision and repository-relative paths, both T-026 sentinels, a
   canonical selection-manifest boundary, and the complete X-032 mutation matrix.
   Its source-distinct re-audit returned ADMIT after one symlink-alias boundary repair.
   PR 182 merged the instrument as `1d9c49c4` from reviewed head `609d7d62` after
   exact-head validation.
   Session 139 registered exp-161 and landed the named producer, which emits no
   candidate. Encode-only timed out unresolved.
   `--search` did not run.
4. Treat A, S, global angular resources, and B as the first advisory tier.
   A is the strongest route to a material $n = 11$ lower bound; S is the best bounded
   deliverable; angular resources offer a cheap optimal-face screen; and B is the
   strongest alternative mechanism after its soundness controls.
5. Retain stronger charge algebra, geometry-dependent budgets, an $n = 12$ exact-value
   program, and orientation structure as second-tier candidates whose first blocks must
   pay for missing premises.
6. Keep constructive search separately budgeted after an oblique proposer control, and
   treat geometric waste accounting as a speculative candidate requiring both a local
   lemma and a non-double-counting global rule.

The detailed
[six-hour execution schedule](docs/project/reviews/review-2026-09-14-n11-post-w5-route-selection.md#six-active-hours-after-this-planning-merge)
originally allocated five sequential merge-bounded blocks.
BC-354 activated that schedule’s guard-refusal branch, so the Route A discriminator no
longer follows it. BC-343’s no-target Route S instrument is admitted and merged.
Its remaining Route S path is the `think-ufmk` planning block, which registered
`exp-161`; the named producer exists and emits no candidate.
Encode-only timed out unresolved.
A later encode still needs a live `--check` and `--authorize-target
exp-161` before `--search`; agenda-037’s relational-certificate queue now runs ahead of
it. Each block starts from the preceding merge on a fresh branch and gets its own
session, bead disposition, validation receipt, and pull request.

The audit’s linear advisory order is A, S, angular resources, B, stronger charge
algebra, geometry-dependent budgets, $n = 12$, C, D, then geometric waste.
That is a readiness-and-information judgment, not a measured probability of success or
an execution decision.

The
[W8 documentation-pass runbook](packing/campaign/documentation-pass.md#synopsis-research-status-roll-up)
defines the cutoff, source precedence, counting rules, conflict handling, and validation
needed to refresh this section.
Together, `packing-ledger check` and `devtools.check_synopsis` derive every row in the
marked table from its owning artifacts and checked generated views, so a later source
change cannot leave a plausible but stale total here.

The roll-up and audit source checkpoint `fa6363b6c2b4c7d7449807c04166e9df94bc7b35`
passed the complete 63-step fast surface at the declared four-CPU reference shape in
459.37 seconds. The following closeout changes only record that gate, advance lifecycle
state, and regenerate derived views; pull-request CI independently validates the
resulting tree.

### Current research readiness

The program has two promoted mathematical outputs: an exactly verified packing that
improves an upper bound, or a proof certificate that improves a lower bound.
Search, refinement, local geometry, component statistics, and visualization are
instruments for producing those outputs.
They do not inherit the status of a bound merely because they run or reveal structure.

The judgments below concern safe research use, not whether code exists.
The detailed implementation statuses remain in [What Is Built](#what-is-built).

<!-- BEGIN CURRENT-RESEARCH-READINESS -->

| Layer | Safe use now | Blocking boundary or next gate | Owner |
| --- | --- | --- | --- |
| Research record and process | Reconstruct hypotheses, experiments, sessions, effort, and known failures | A closed bead or plausible output is not evidence until the artifact, landed tree, and generated views agree | [Ledger](packing/campaign/ledger.md), [defect log](defects.md), and [confidence ladder](packing/campaign/agendas/agenda-001-basin-confidence-ladder.md) |
| Agent loop and throughput | Run bounded phases with declared clocks, checkpoint each result, and select the next dependency-ready bead | Portable recovery and final receipts remain incomplete; wall-clock budgets do not define equal scientific work under load | [Campaign runbook](packing/campaign/README.md), [launch agenda](docs/project/specs/active/plan-2026-08-23-overnight-cartography-run.md#the-autonomous-agent-loop), and [D-126](defects.md) |
| Frontier and literature | Read reported and verified bounds side by side through $n = 324$; reconcile the named public sources and retain conflicts | Most reported records still lack a public formal witness; dated named-source coverage is not universal web completeness | [`frontier/STATUS.md`](packing/frontier/STATUS.md), [`frontier/`](packing/frontier/README.md), and [`resources/`](packing/resources/README.md) |
| Witness inspection and verification | Inspect or numerically check supported decimal geometry; verify rational and certified algebraic witnesses exactly | Generic interval-certification components are built, but the arbitrary-`Witness/v2` public command is not exposed | [Exact layer](#the-exact-layerbuilt) and [capability ladder](#verification-capability-ladder) |
| Numerical refinement | Polish and compare fixed-cell controls above the measured solver floor | A stopped quench is neither certified stationary nor comparable by wall-clock budget under load | [Refinement layer](#the-refinement-layerbuilt-with-a-floor) and [D-021, D-052, D-126](defects.md) |
| Exact local geometry and proof | Run the specialized small-`n`, Trump, and Stromquist checkers; this is the most productive mathematical lane so far | There is no generic proof-synthesis or interval branch-and-bound pipeline | [Proof lane](#the-proof-lanebuilt-and-producing-theorems) |
| Proposal and search | Use the stock annealer for calibration and candidate generation; its two search paths emit exact pair-test work | Pair-budget enforcement, the proposer interface, campaign-wide aggregation, and mechanism-diverse proposers are unbuilt | [Proposer layer](#the-proposer-layerone-instrument-and-the-interface-is-unbuilt) |
| Event capture and replay | Retain and independently replay watched control events | A valid terminal event is an observation, not a connected terminal component | [Map layer](#the-map-layerbuilt-not-admissible) and [confidence ladder](packing/campaign/agendas/agenda-001-basin-confidence-ladder.md) |
| Basin identity, census, and atlas | Use exact $n = 3$ and $n = 4$ models as identity controls | Component counting is not admissible until the $n = 5$ ambiguity is bounded and the classifier is validated successively | [Map layer](#the-map-layerbuilt-not-admissible) and [confidence ladder](packing/campaign/agendas/agenda-001-basin-confidence-ladder.md) |
| Numerical-to-formal promotion | Robustify suitable decimal center-angle poses into explicitly relaxed rational witnesses, infer and assemble a contact system, recover a minimal polynomial under a decidable margin rule, certify a root by Krawczyk, and receive typed failures throughout | The $n = 29$ interval certificate has passed review and now carries the verified upper bound; the tighter reported value remains uncertified. Robust rational promotion certifies parallel projects’ packings at centre dilation 1: Francisco Couzo’s at 49 counts from $n = 68$ to $307$ (T-056) and Joost de Winter’s $s(211) < 15$ (T-057), each certified side within one unit of the last printed place except at $n = 206, 259, 305$, which trailed by 2, 3 and 2 units until Evan Daniel’s exact optima of those packings and 45 others put both upper lanes on one exact side (T-098). Most catalogue decimals remain uncertified | [Promotion pipeline](#the-promotion-pipelinebuilt-end-to-end-with-the-promotion-itself-withheld) |
| Visualization | Inspect the exact $n = 3$ moduli SVG and design evidence-typed views from retained artifacts | The scalable basin atlas and the first $n = 5$ ambiguity view are unbuilt; endpoint rows must not be pictured as components | [Visualization ladder](docs/project/reviews/review-2026-08-23-mathematical-frontier-strategy.md#basin-ontology-and-visualization-ladder) |
| Unattended numerical execution | Run bounded supervised slices and let an agent resume dependency-ready work | The numerical runner remains **NO-GO** until its independent validity, recovery, receipt, and capacity gates pass | [Numeric launch agenda](docs/project/specs/active/plan-2026-08-23-overnight-cartography-run.md#the-numeric-runner-launch-gate) |

Its active confidence ladder has completed the exact and event controls up to the first
nontrivial identity question; the next scientific transition is from specialized $n = 5$
local geometry to a defensible component relation, not to a larger raw census.

#### Refresh rule

Refresh this block whenever a layer’s admissibility or built state changes, the
confidence-ladder head moves, or the numerical launch decision changes.
Take counts and verdicts from the [generated ledger](packing/campaign/ledger.md), cell
order from the
[confidence ladder](packing/campaign/agendas/agenda-001-basin-confidence-ladder.md),
blockers from the [defect log](defects.md), and numeric go/no-go from the
[launch agenda](docs/project/specs/active/plan-2026-08-23-overnight-cartography-run.md).
Do not copy a ready bead, dated throughput, or a candidate mathematical verdict into
this table. Reconcile the table with [What Is Built](#what-is-built) and
[Where This Stands](#where-this-stands), then run
`uv run --frozen python -m devtools.check_synopsis`; the checker keeps the marked block
attached to these canonical owners without freezing its wording.

<!-- END CURRENT-RESEARCH-READINESS -->

The strategy that organises lanes 3 and 4 is stated in
[A Search Philosophy for Square Packing](docs/project/research/research-2026-08-23-search-philosophy-and-landscape-cartography.md):
**a validated map of terminal components is the intended deliverable, and records are
corollaries.** The current endpoint map remains provisional while identity and local
certification are unresolved.
The argument for it, and the measurement registered to kill it if it is wrong, are in
[Theoretical Results](#theoretical-results) and
[The Hypothesis Registry](#the-hypothesis-registry) below.

[Terminology](#terminology) below fixes both the work units—campaign, session, phase,
slice, experiment, round, and run—and the mathematical terms used narrowly here.
Those definitions apply in the campaign artifacts and the beads too, not only here.

### Document Map

The validated [document map](docs/project/document-map.yaml) distinguishes current rules
and synthesis from supporting research, dated records, generated views, and transient
plans. Follow the replacement link instead of using a superseded review or handoff for
current status. Collection rows cover homogeneous typed artifacts without listing every
case or experiment separately.

<!-- BEGIN GENERATED: document-map (devtools.render_document_map) -->

| Document or collection | Role | Authority | Lifecycle | Current replacement |
| --- | --- | --- | --- | --- |
| [wand125’s Fine-Net Certificates for $s(28) \ge 2297/400$ and $s(30) \ge 2357/400$: Mathematical Review](docs/project/reviews/review-2026-11-11-wand125-fine-net-n28-n30.md) | dated review record | record | retained | — |
| [Mathematical Review: wand125’s Fine-Net Lower Bounds at n = 28 and n = 30](docs/project/reviews/review-2026-11-04-wand125-fine-net-n28-n30.md) | dated review record | record | retained | — |
| [Mathematical Review: wand125’s Fine-Net Lower Bound at n = 29](docs/project/reviews/review-2026-11-04-wand125-fine-net-n29.md) | dated review record | record | retained | — |
| [Review: The Validation of Daniel’s Degree-7213 Minimal Polynomial of the s(29) Record Side](docs/project/reviews/review-2026-10-31-evand-s29-minpoly-validation.md) | dated review record | record | retained | — |
| [wand125 Rectangle Certificates of 27 and 28 September: Review of T-046 and Its Census Route](docs/project/reviews/review-2026-10-26-wand125-rectangle-certificates-t046.md) | dated review record | record | retained | — |
| [Feature: The Exact-Side Register](docs/project/specs/active/plan-2026-10-25-exact-side-register.md) | implementation plan | current | transient | — |
| [Feature: Beyond-Horizon Rows Above n = 1024](docs/project/specs/active/plan-2026-10-24-rows-above-1024.md) | implementation plan | current | transient | — |
| [wand125’s Fine-Net Certificate for $s(31) \ge 2391/400$: Mathematical Review](docs/project/reviews/review-2026-10-23-wand125-n31-fine-net.md) | dated review record | record | retained | — |
| [wand125’s Fine-Net Lower Bounds of #446 at n = 19, 20, 26 and 27: Mathematical Review](docs/project/reviews/review-2026-10-23-wand125-446-fine-net.md) | dated review record | record | retained | — |
| [Feature: News Feed of Every Merged Pull Request](docs/project/specs/active/plan-2026-10-23-news-pr-feed.md) | implementation plan | current | transient | — |
| [Soundness Review: wand125’s `sqverify_continuous`, v3 and v4](docs/project/reviews/review-2026-10-23-wand125-sqverify-continuous-soundness.md) | dated review record | record | retained | — |
| [Evan Daniel’s Grade-C Local Minima (Theorem C): Mathematical Review](docs/project/reviews/review-2026-10-23-evand-grade-c-theorem-c.md) | dated review record | record | retained | — |
| [CI and Release Latency Audit, 22 October 2026](docs/project/reviews/review-2026-10-22-ci-release-latency.md) | dated review record | record | retained | — |
| [Contributor Credit Link Audit, 22 October 2026](packing/contributors/reviews/2026-10-22-credit-link-audit.md) | dated review record | record | retained | — |
| [Feature: Site Navigation and Page Hierarchy](docs/project/specs/active/plan-2026-10-22-site-navigation.md) | implementation plan | current | transient | — |
| [Review: Mykhailo Polkovskyi’s Second Certificate at 204, from Issue #719](docs/project/reviews/review-2026-10-23-mishapolk-n204.md) | dated review record | record | retained | — |
| [Feature: Flip Regularization](docs/project/specs/active/plan-2026-10-23-flip-regularization.md) | implementation plan | current | transient | — |
| [Review: Mykhailo Polkovskyi’s Certificates at 105 and 204 from Issue #719 (T-229)](docs/project/reviews/review-2026-10-22-mishapolk-719.md) | dated review record | record | retained | — |
| [Review: Francisco Couzo’s Certificates at 204, 227 and 229 from Issues #670, #672 and #675 (T-226, T-227, T-228)](docs/project/reviews/review-2026-10-22-couzo-670-672-675.md) | dated review record | record | retained | — |
| [Review: Couzo’s s(304) and Daniel’s Descents at 268 and 304](docs/project/reviews/review-2026-10-24-couzo-evand-n268-n304.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s s(182) ≤ 13.970916436215 (Issue 806)](docs/project/reviews/review-2026-10-25-evand-n182.md) | dated review record | record | retained | — |
| [Review: Couzo’s s(130) of Issue #843](docs/project/reviews/review-2026-10-31-couzo-843-130.md) | dated review record | record | retained | — |
| [Review: Couzo’s Certificates at 232, 260 and 307 (a5a5d76 and Issue #844)](docs/project/reviews/review-2026-10-31-couzo-844-232-260-307.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s s(172), s(204), s(260) and s(293) (Issue 845)](docs/project/reviews/review-2026-10-31-daniel-845-172-204-260-293.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s s(299) ≤ 17.801238549389 (Issue 824, Update of 29 October)](docs/project/reviews/review-2026-10-31-daniel-824-299-update.md) | dated review record | record | retained | — |
| [Review: Mykhailo Polkovskyi’s Certificates of 23 October and of Issue #846 (T-253, T-259)](docs/project/reviews/review-2026-10-31-polkovskyi-846-and-23-oct.md) | dated review record | record | retained | — |
| [Review: The Project’s Upper-Bound Candidates at 130, 293 and 307](docs/project/reviews/review-2026-10-31-project-candidates-130-293-307.md) | dated review record | record | retained | — |
| [Profile Coverage and Result-Intake Boundaries, 21 October 2026](docs/project/reviews/review-2026-10-21-profile-coverage.md) | dated review record | record | retained | — |
| [Project PDF Credit Coverage, 21 October 2026](packing/contributors/reviews/2026-10-21-pdf-credit-coverage.md) | dated review record | record | retained | — |
| [Attribution Policy](attribution.md) | artifact and naming conventions | definitive | maintained | — |
| [Person Profiles](packing/contributors/README.md) | component scope and use | current | maintained | — |
| [Site Deployment](docs/project/guides/site-deployment.md) | component scope and use | current | maintained | — |
| [Feature: Square Math Domain and Deployment](docs/project/specs/active/plan-2026-10-22-squaremath-domain.md) | implementation plan | current | transient | — |
| [Feature: Contributor Profiles and Linked Result Credits](docs/project/specs/active/plan-2026-10-10-contributor-profiles.md) | implementation plan | current | transient | — |
| [Review: Evan Daniel’s Certificate at 303 from Issue #728](docs/project/reviews/review-2026-10-22-daniel-728.md) | dated review record | record | retained | — |
| [Review: Amund Kristiansen’s Certificate at 303, from Issue #755](docs/project/reviews/review-2026-10-23-amundsk-n303.md) | dated review record | record | retained | — |
| [Review: Couzo’s s(268) and s(303) of Issue #763](docs/project/reviews/review-2026-10-24-couzo-n268-n303.md) | dated review record | record | retained | — |
| [Kevin Fang’s Theorem A, $c^*(k) < 4\sqrt{2k} + 1$ for Every $k \ge 6$: Mathematical Review](docs/project/reviews/review-2026-10-25-fang-theorem-a.md) | dated review record | record | retained | — |
| [Statement Audit: the Lean Formalization of Twelve-Square Optimality](docs/project/reviews/review-2026-10-25-n12-lean-formalization-statement-audit.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Regularized Views at 204, 227, 229 and 260 (T-225, evand/square-packing@0075967)](docs/project/reviews/review-2026-10-21-evand-regularized-views.md) | dated review record | record | retained | — |
| [Review: Couzo’s 85 Exact Upper-Bound Certificates at 204–998 (Issue #678)](docs/project/reviews/review-2026-10-20-upper-bound-imports-678.md) | dated review record | record | retained | — |
| [Erratum: the 21 October Review of Evan Daniel’s Import at 270](docs/project/reviews/review-2026-10-21-upper-bound-import-703-erratum.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Upper-Bound Import at 270 (#703, T-224, PR #708)](docs/project/reviews/review-2026-10-21-upper-bound-import-703.md) | dated review record | record | retained | — |
| [Review: de Winter’s Exact Upper Bounds at 227, 229 and 260 (Issue #668, T-196)](docs/project/reviews/review-2026-10-20-de-winter-668-upper-bounds.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Upper-Bound Imports of 19 and 20 October (#689, #694)](docs/project/reviews/review-2026-10-20-upper-bound-imports-689-694.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Upper-Bound Imports of 16 to 18 October (#659, #664, #669, #674)](docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md) | dated review record | record | retained | — |
| [Completed n68 Fine-Net Certificate: Mathematical Review](docs/project/reviews/review-2026-10-19-n68-fine-net-mathematics.md) | dated review record | record | retained | — |
| [Fine-Net Mac Arithmetic and Capture Review](docs/project/reviews/review-2026-10-19-fine-net-mac-arithmetic.md) | dated review record | record | retained | — |
| [Completed n84 and n85 Fine-Net Certificates: Mathematical Review](docs/project/reviews/review-2026-10-19-n84-n85-fine-net-mathematics.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Exact Algebraic Sides at Sixteen Counts (#639, T-193)](docs/project/reviews/review-2026-10-16-evand-exact-sides-639.md) | dated review record | record | retained | — |
| [PR #665 Integration Diagnostic and Custody Retention](docs/project/reviews/review-2026-10-19-pr665-integration-diagnostic.md) | dated review record | record | retained | — |
| [PR #671 Integration Review Diagnostic](docs/project/reviews/review-2026-10-19-pr671-integration-diagnostic.md) | dated review record | record | retained | — |
| [Review: PingYou Ltd’s Exact Rational Certificate for s(29) (PR #622)](docs/project/reviews/review-2026-10-16-pingyou-n29.md) | dated review record | record | retained | — |
| [Intake Audit, 18 October 2026](docs/project/reviews/review-2026-10-18-intake-audit.md) | dated review record | record | retained | — |
| [Open Work Review — 18 October 2026](docs/project/reviews/review-2026-10-18-open-work.md) | dated review record | record | retained | — |
| [Intake Evidence, 18 October 2026](packing/campaign/issue-intake/intake-20261018/README.md) | source retention and archive policy | record | retained | — |
| [Incremental Intake Evidence, 19 October 2026](packing/campaign/issue-intake/intake-20261019/README.md) | source retention and archive policy | record | retained | — |
| [Intake Continuation, 19 October 2026: n183 (#680)](packing/campaign/issue-intake/intake-followup-20261019/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/intake-followup-20261019/n183-ledger/README.md) | generated status view | generated | generated | — |
| [n183 Claim Inputs](packing/campaign/issue-intake/intake-followup-20261019/n183-ledger/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261018/README.md) | generated status view | generated | generated | — |
| [Lane Records for the 18 October Ledger](packing/campaign/issue-intake/upper-bounds-20261018/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261019/README.md) | generated status view | generated | generated | — |
| [Lane Records for the 19 October Ledger](packing/campaign/issue-intake/upper-bounds-20261019/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261020/README.md) | generated status view | generated | generated | — |
| [Lane Records for the 20 October Ledger](packing/campaign/issue-intake/upper-bounds-20261020/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261021/README.md) | generated status view | generated | generated | — |
| [Lane Records for the 21 October Ledger](packing/campaign/issue-intake/upper-bounds-20261021/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261022/README.md) | generated status view | generated | generated | — |
| [Lane Records for the 22 October Ledger](packing/campaign/issue-intake/upper-bounds-20261022/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-backlog-20261022/README.md) | generated status view | generated | generated | — |
| [Lane Records for the Backlog Ledger of 22 October](packing/campaign/issue-intake/upper-bounds-backlog-20261022/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue719-20261022/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue732-20261023/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue732-f1ceee4-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue763-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-couzo-964ee2b-notebooks-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-couzo-43f666c-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-evand-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue804-20261025/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue804-297-20261025/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue798-20261024/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue806-20261025/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue819-20261026/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-issue824-20261026/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-843-846-20261031/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-893-895-20261104/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-914-20261105/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-927-931-20261109/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-935-936-20261109/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-938-20261109/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-943-947-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-yim-certificates-20261109/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-939-946-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-941-942-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-954-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-de-winter-132-157-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-959-20261111/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-960-20261111/README.md) | generated status view | generated | generated | — |
| [Lower Bounds of Issues 1039, 1041 and 1042: Report Order](packing/campaign/issue-intake/lower-bounds-de-winter-20261120/README.md) | source retention and archive policy | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-962-20261112/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-967-20261112/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-977-979-20261114/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-983-20261114/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-984-985-20261114/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-989-20261115/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-996-997-20261115/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-992-20261115/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1001-20261116/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1005-1007-20261117/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1015-1020-20261118/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1009-20261117/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1012-20261120/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1021-1022-20261118/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1031-20261120/README.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-1038-20261120/README.md) | generated status view | generated | generated | — |
| [Mathematical Review of the n = 108 Fine-Net Certificate](docs/project/reviews/review-2026-10-18-n108-fine-net-mathematics-max.md) | dated review record | record | retained | — |
| [Mathematical Review of wand125’s n108 Measure Certificate](docs/project/reviews/review-2026-10-18-wand125-n108-certificate-mathematics.md) | dated review record | record | retained | — |
| [Review: The Rational Upper-Bound Imports of 11 to 15 October (#506 to #607)](docs/project/reviews/review-2026-10-16-upper-bound-imports-506-607.md) | dated review record | record | retained | — |
| [Fitzharding’s Lean Proof That s(19) = 3 + 4√2/3: Mathematical Review](docs/project/reviews/review-2026-10-16-fitzharding-n19-lean.md) | dated review record | record | retained | — |
| [Review: The Rational Upper-Bound Imports of 12 to 14 October (#561 to #593)](docs/project/reviews/review-2026-10-14-upper-bound-imports-561-593.md) | dated review record | record | retained | — |
| [Review: PingYou Ltd’s Certificate Refinements of PR #574 (T-174)](docs/project/reviews/review-2026-10-14-upper-bound-imports-574.md) | dated review record | record | retained | — |
| [Review: the 2026-10-14 upper-bound intake ledger](docs/project/reviews/review-2026-10-14-intake-ledger.md) | dated review record | record | retained | — |
| [Mathematical Review: wand125’s Fine-Net Lower Bounds at n = 37, 39 and 44 and the Linear Lower Bound at n = 145](docs/project/reviews/review-2026-10-14-wand125-fine-net-and-linear-lower-bounds.md) | dated review record | record | retained | — |
| [Fang’s Excess Theorem and Direct Certificates: Mathematical Review](docs/project/reviews/review-2026-10-14-fang-excess-theorem-and-direct-certificates.md) | dated review record | record | retained | — |
| [Proof Review: Benjamin Greff’s `s(76) = 9` and `s(95) = 10` by Mixed Covers](docs/project/reviews/review-2026-10-16-greff-k2m5-mixed-covers-76-95.md) | dated review record | record | retained | — |
| [Proof Review: Khalili and Gharabaghi’s `s(44) = 7` by a Closed Mixed Cover](docs/project/reviews/review-2026-10-31-khalili-gharabaghi-s44-mixed-cover.md) | dated review record | record | retained | — |
| [Independent Correctness Review: Khalili and Gharabaghi’s `s(44) = 7`](docs/project/reviews/review-2026-10-31-s44-independent-correctness-pass.md) | dated review record | record | retained | — |
| [Project changelog](CHANGELOG.md) | generated status view | generated | generated | — |
| [Site Changelog Backfill Review](docs/project/reviews/review-2026-10-13-site-changelog-backfill.md) | dated review record | record | retained | — |
| [Feature: Project Changelog and Recent PR Backfill](docs/project/specs/active/plan-2026-10-13-site-changelog.md) | implementation plan | current | transient | — |
| [Mathematical Review: wand125’s Closed-Form Lower Bound s(N) ≥ a(N) for Every Non-Square N ≥ 49](docs/project/reviews/review-2026-10-14-wand125-closed-form-lower-bound.md) | dated review record | record | retained | — |
| [Fitzharding’s Lean Proof of s(17) = L: Mathematical-Correctness Review](docs/project/reviews/review-2026-10-13-fitzharding-n17-mathematical-correctness.md) | dated review record | record | retained | — |
| [Mathematical Review: Overbeck’s Candidate Proof That `s(17) = L`, Correctness Lane](docs/project/reviews/review-2026-10-13-overbeck-n17-mathematical-correctness.md) | dated review record | record | retained | — |
| [Adversarial Review: Fitzharding’s Lean Proof That `s(17) = L`](docs/project/reviews/review-2026-10-13-fitzharding-n17-lean.md) | dated review record | record | retained | — |
| [Source-Build Admission Audit: Fitzharding’s n = 17 Lean Receipts](docs/project/reviews/review-2026-10-15-fitzharding-n17-source-build-admission.md) | dated review record | record | retained | — |
| [Review: Verification Gaps in the Drawn Packings and the Upper-Bound Register](docs/project/reviews/review-2026-10-13-verification-gaps.md) | dated review record | record | retained | — |
| [Overbeck’s Candidate Proof of s(17) = L: Second Adversarial Review](docs/project/reviews/review-2026-10-13-overbeck-n17-candidate-second.md) | dated review record | record | retained | — |
| [Mathematical Review: Kleddamag’s Candidate Proof That `s(17) = L`](docs/project/reviews/review-2026-10-12-kleddamag-n17-candidate.md) | dated review record | record | retained | — |
| [Owner Decisions of 13 October: s(11) Retired, s(17) Suspended, Duplicates Closed](docs/project/reviews/review-2026-10-13-owner-decisions.md) | dated review record | record | retained | — |
| [Bead and Plan Reconciliation, Round 2, 12 October 2026](docs/project/reviews/review-2026-10-12-bead-reconciliation-round-2.md) | dated review record | record | retained | — |
| [Bead and Plan Reconciliation, 10 October 2026](docs/project/reviews/review-2026-10-10-tbd-coordination.md) | dated review record | record | retained | — |
| [Bead Reconciliation, Lane A — 2026-10-10](docs/project/reviews/review-2026-10-10-bead-reconciliation-a.md) | dated review record | record | retained | — |
| [Bead Reconciliation Review: Lane B](docs/project/reviews/review-2026-10-10-bead-reconciliation-b.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Rational Upper-Bound Import of 12 October (#552)](docs/project/reviews/review-2026-10-12-upper-bound-import-552.md) | dated review record | record | retained | — |
| [Review: Daniil Ostashev’s and Rio Calle’s Rational Upper-Bound Imports of 12 October (#528, #529)](docs/project/reviews/review-2026-10-12-upper-bound-imports-528-529.md) | dated review record | record | retained | — |
| [Review: Robert Barnett’s and Daniil Ostashev’s Rational Upper-Bound Imports of 11 October (#505, #501)](docs/project/reviews/review-2026-10-11-upper-bound-imports-505-501.md) | dated review record | record | retained | — |
| [Review: Francisco Couzo’s Eleven Rational Upper-Bound Imports of 11 October (#506)](docs/project/reviews/review-2026-10-11-upper-bound-imports-506.md) | dated review record | record | retained | — |
| [Review: SQUISH’s Fourth Request, Nine Rational Upper-Bound Imports of 11 October (#500)](docs/project/reviews/review-2026-10-11-upper-bound-imports-500.md) | dated review record | record | retained | — |
| [Review: PingYou Ltd’s Two Rational Upper-Bound Imports of 11 October (#503, #504)](docs/project/reviews/review-2026-10-11-upper-bound-imports-503-504.md) | dated review record | record | retained | — |
| [Review: The Verification and Confirmation Rungs of Register Entries T-120 to T-146](docs/project/reviews/review-2026-10-11-recent-register-rungs.md) | dated review record | record | retained | — |
| [The Lean-Backed Claims Against the Rung Predicates: `T-060`, `T-084`, `T-055` and `T-120` to `T-124`](docs/project/reviews/review-2026-10-11-lean-backed-rungs.md) | dated review record | record | retained | — |
| [Significance Scores Wrapped Up: The 48 Drafts Confirmed, Three Scores Changed, and the Working Rules Collected](docs/project/reviews/review-2026-10-11-significance-scores.md) | dated review record | record | retained | — |
| [Guzhou0806’s `s(40) > 3359/500`: Review of the New-Support Density on the Continuous-Pose Kernel](docs/project/reviews/review-2026-10-12-n40-new-supports-6718.md) | dated review record | record | retained | — |
| [Editorial Review: README, Homepage, and About](docs/project/reviews/review-2026-10-11-front-door-prose.md) | dated review record | record | retained | — |
| [Editorial Review: Top-Level Reader Documents and Site Pages](docs/project/reviews/review-2026-10-11-top-level-prose.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Regularized Certificates at Fifteen Counts (T-146)](docs/project/reviews/review-2026-10-10-evand-regularized-certificates.md) | dated review record | record | retained | — |
| [Final Review: Ryu’s $k^{3/8}$ Deficiency Bounds and the Grading of T-128 to T-146](docs/project/reviews/review-2026-10-11-final-asymptotic-and-grading.md) | dated review record | record | retained | — |
| [Final Review of PR 487’s Lower Bounds: `T-133` and `T-145` at `n = 40`, and the Reported `T-132`, `T-142`, `T-143` and `T-144`](docs/project/reviews/review-2026-10-11-final-lower-bounds.md) | dated review record | record | retained | — |
| [Review: Final Mathematical Review of the Upper-Bound Results of PR 487](docs/project/reviews/review-2026-10-11-final-upper-bounds.md) | dated review record | record | retained | — |
| [Review: Two Rational Upper-Bound Imports of 10 October (#488, #489)](docs/project/reviews/review-2026-10-10-upper-bound-imports-488-489.md) | dated review record | record | retained | — |
| [Review: Mishapolk’s Decimal Poses (#470) and Evan Daniel’s n = 126 Certificate](docs/project/reviews/review-2026-10-10-upper-bound-imports-470-and-trio126.md) | dated review record | record | retained | — |
| [Review: Four Rational Upper-Bound Imports of 9 and 10 October (#476, #481, #483, #484)](docs/project/reviews/review-2026-10-10-upper-bound-imports-476-481-483-484.md) | dated review record | record | retained | — |
| [Review: Couzo’s and Daniel’s Rational Refinement Replays (T-128, T-130, T-131)](docs/project/reviews/review-2026-10-10-couzo-daniel-refinement-replays.md) | dated review record | record | retained | — |
| [Guzhou0806’s `s(40) > 1340000/199529`: Review of the Continuous-Pose Kernel on wand125’s `rect_n40_L67`](docs/project/reviews/review-2026-10-10-guzhou-n40-continuous-pose-bound.md) | dated review record | record | retained | — |
| [Guzhou0806’s `s(40) > 335427/50000`: Review of the Clipped-Corner Transfer on wand125’s `rect_n40_L67`](docs/project/reviews/review-2026-10-10-guzhou-n40-clipped-corner-bound.md) | dated review record | record | retained | — |
| [Review: Gupta exact rational refinements, issue #438](docs/project/reviews/review-2026-10-08-gupta-exact-refinements.md) | dated review record | record | retained | — |
| [Review of the ry-xu Rational and Radical Packing Packets](docs/project/reviews/review-2026-10-08-ryxu-rational-radical-packets.md) | dated review record | record | retained | — |
| [n17 Paper Review: Global Optimization and Sum-of-Squares Certificates](docs/project/reviews/review-2026-10-08-n17-global-optimization-and-sos.md) | dated review record | record | retained | — |
| [N17 Merge Readiness Review — October 8, 2026](docs/project/reviews/review-2026-10-08-n17-merge-readiness.md) | dated review record | record | retained | — |
| [Registered Endpoint Frame Refusal](packing/campaign/series/series-000-smoke-and-calibration/results/exp-315-shared-centre-endpoint/README.md) | typed session record | record | retained | — |
| [Fresh Exact Explicit-f1 Endpoint Calibration](packing/campaign/series/series-000-smoke-and-calibration/results/exp-316-shared-centre-explicit-f1/README.md) | typed session record | record | retained | — |
| [n17 Strategy: Shared Geometry, Exact Certificates and SOS](docs/project/reviews/review-2026-10-08-n17-strategy-and-exact-sos.md) | dated review record | record | retained | — |
| [n17 Reported-Pattern Reconciliation](docs/project/reviews/review-2026-10-08-n17-issue-pattern-reconciliation.md) | dated review record | record | retained | — |
| [PR410 Integration Review for the n17 Continuation](docs/project/reviews/review-2026-10-07-n17-pr410-integration.md) | dated review record | record | retained | — |
| [Session186 storage disposition](docs/project/reviews/review-2026-10-07-n17-session-186-storage.md) | dated review record | record | retained | — |
| [n17 Shared-Centre LP Readiness](docs/project/research/research-2026-10-07-n17-shared-centre-lp-readiness.md) | research synthesis | supporting | retained | — |
| [The Filled-End Lemma: Deciding Karimi’s Two-Band L Packings From Their Parameters](docs/project/research/research-2026-11-01-filled-end-lemma.md) | research synthesis | supporting | retained | — |
| [The Filled-End Lemma for Karimi’s Two-Band L Packings: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-01-filled-end-lemma.md) | dated review record | record | retained | — |
| [Assessment: Evan Daniel’s regularization process, and adapting it to every packing n = 1..324](docs/project/research/research-2026-10-11-evand-regularization-assessment.md) | research synthesis | supporting | retained | — |
| [Research: Regularizing Every Known-Best Packing for Display](docs/project/research/research-2026-10-11-regularization-state-and-approach.md) | research synthesis | supporting | retained | — |
| [Evan Daniel’s Regularizer, Vendored](vendor/evand-regularize/README.md) | component scope and use | definitive | maintained | — |
| [Saved-pose incircle discriminator](packing/campaign/series/series-000-smoke-and-calibration/results/exp-312-saved-pose-incircles/README.md) | typed session record | record | retained | — |
| [n17 Owned-Core Guarded Clauses](docs/project/research/research-2026-10-07-n17-owned-core-guarded-clauses.md) | research synthesis | record | retained | — |
| [n17 Case-Preserving Owned-Domain Propagation](docs/project/research/research-2026-10-07-n17-case-preserving-owned-propagation.md) | research synthesis | record | retained | — |
| [n17 Whole-Square Envelope Transfer from n11](docs/project/research/research-2026-10-07-n17-n11-envelope-transfer.md) | research synthesis | record | retained | — |
| [n17 Normalized Contact Rank Filter](docs/project/research/research-2026-10-07-n17-normalized-contact-rank-filter.md) | research synthesis | record | retained | — |
| [n17 Global Wall and Contact Budget](docs/project/research/research-2026-10-07-n17-global-contact-budget.md) | research synthesis | record | retained | — |
| [n17 Two-Child Collective Propagation](docs/project/research/research-2026-10-07-n17-two-child-collective-propagation.md) | research synthesis | record | retained | — |
| [n17 One-Round Owned-Domain Propagation](docs/project/research/research-2026-10-07-n17-one-round-owned-domain-propagation.md) | research synthesis | record | retained | — |
| [n17 Strict-Core Regional Transfer](docs/project/research/research-2026-10-07-n17-strict-core-regional-transfer.md) | research synthesis | record | retained | — |
| [n17 Six-Hour Mathematical and Efficiency Continuation](docs/project/specs/done/plan-2026-10-07-n17-six-hour-continuation.md) | implementation plan | record | retained | — |
| [n17 Session 186 W3 Strategy](docs/project/research/research-2026-10-07-n17-session-186-w3-strategy.md) | research synthesis | record | retained | — |
| [n17 Session186 Performance and Validation Review](docs/project/reviews/review-2026-10-07-n17-session-186-performance.md) | dated review record | record | retained | — |
| [n17 Session186 Implementation Readiness](docs/project/reviews/review-2026-10-07-n17-session-186-readiness.md) | dated review record | record | retained | — |
| [n17 Session 185 Coupling and Replay Progress](docs/project/reviews/review-2026-10-07-n17-session-185-progress.md) | dated review record | record | retained | — |
| [Collective Closed-Row Coverage](packing/campaign/series/series-000-smoke-and-calibration/results/exp-296-collective-row-coverage/README.md) | typed session record | record | retained | — |
| [Direct Regional Closed-Row Coverage](packing/campaign/series/series-000-smoke-and-calibration/results/exp-297-regional-row-coverage/README.md) | typed session record | record | retained | — |
| [Incomplete Matched Coverage Benchmark](packing/campaign/series/series-000-smoke-and-calibration/results/exp-298-coverage-y-prefilter/README.md) | typed session record | record | retained | — |
| [Strict Core Regional Transfer](packing/campaign/series/series-000-smoke-and-calibration/results/exp-299-strict-core-regional-transfer/README.md) | typed session record | record | retained | — |
| [One-Round Regional Propagation: Complete Method Miss](packing/campaign/series/series-000-smoke-and-calibration/results/exp-300-one-round-direct-regional-propagation/README.md) | typed session record | record | retained | — |
| [One-Round Regional Propagation: Complete Method Miss](packing/campaign/series/series-000-smoke-and-calibration/results/exp-301-one-round-fixed-core-regional-propagation/README.md) | typed session record | record | retained | — |
| [Two closed regional collective cases](packing/campaign/series/series-000-smoke-and-calibration/results/exp-302-two-child-collective-propagation/README.md) | typed session record | record | retained | — |
| [Normalized contact rank filter](packing/campaign/series/series-000-smoke-and-calibration/results/exp-303-normalized-contact-rank-filter/README.md) | typed session record | record | retained | — |
| [n11 whole-square envelope windows](packing/campaign/series/series-000-smoke-and-calibration/results/exp-304-n11-envelope-windows/README.md) | typed session record | record | retained | — |
| [Case-preserving owned propagation](packing/campaign/series/series-000-smoke-and-calibration/results/exp-305-case-preserving-owned-propagation/README.md) | typed session record | record | retained | — |
| [Envelope representation discriminator](packing/campaign/series/series-000-smoke-and-calibration/results/exp-306-n11-envelope-representation/README.md) | typed session record | record | retained | — |
| [Same-core guarded clauses](packing/campaign/series/series-000-smoke-and-calibration/results/exp-307-owned-core-guarded-clause/README.md) | typed session record | record | retained | — |
| [Four-corner n11 cardinality relaxation](packing/campaign/series/series-000-smoke-and-calibration/results/exp-308-n11-corner-cardinality/README.md) | typed session record | record | retained | — |
| [Original-cell BB header preflight](packing/campaign/series/series-000-smoke-and-calibration/results/exp-310-bb-header-preflight/README.md) | typed session record | record | retained | — |
| [Joint-certificate metadata relevance](packing/campaign/series/series-000-smoke-and-calibration/results/exp-309-subpattern-relevance/README.md) | typed session record | record | retained | — |
| [Unsampled C2 replay: incomplete monitor stop](packing/campaign/series/series-000-smoke-and-calibration/results/exp-311-c2-full-replay/README.md) | typed session record | record | retained | — |
| [Exact whole-cell octagon convexification](packing/campaign/series/series-000-smoke-and-calibration/results/exp-313-incircle-projection-redundancy/README.md) | typed session record | record | retained | — |
| [Exact whole-cell disk convexification](packing/campaign/series/series-000-smoke-and-calibration/results/exp-314-incircle-disk-projection/README.md) | typed session record | record | retained | — |
| [Two Closed Centre Children](packing/campaign/series/series-000-smoke-and-calibration/results/exp-295-two-center-children/README.md) | typed session record | record | retained | — |
| [n17 Issue Coordination and Certificate Intake](docs/project/reviews/review-2026-10-07-n17-issue-coordination.md) | dated review record | record | retained | — |
| [Exact Replay Stage Attribution](packing/campaign/series/series-000-smoke-and-calibration/results/exp-294-stages-exact-replay/README.md) | typed session record | record | retained | — |
| [Paired Point and Regional Joint Ownership](packing/campaign/series/series-000-smoke-and-calibration/results/exp-293-guard-conditioned-ownership/README.md) | typed session record | record | retained | — |
| [Complete Full-Square SAT Miss](packing/campaign/series/series-000-smoke-and-calibration/results/exp-292-full-square-partner-coupling/README.md) | typed session record | record | retained | — |
| [Complete Partner-Pose Coupling Miss](packing/campaign/series/series-000-smoke-and-calibration/results/exp-291-complete-partner-coupling-amended/README.md) | typed session record | record | retained | — |
| [Complete Partner-Pose Coupling Resource Stop](packing/campaign/series/series-000-smoke-and-calibration/results/exp-289-complete-partner-coupling/README.md) | typed session record | record | retained | — |
| [Matched Exact Replay Diagnostic](packing/campaign/series/series-000-smoke-and-calibration/results/exp-290-matched-exact-replay/README.md) | typed session record | record | retained | — |
| [Full-Square Partner Coupling for the n17 Witness](docs/project/research/research-2026-10-07-n17-full-square-partner-coupling.md) | research synthesis | record | retained | — |
| [Complete Partner-Pose Coupling for the n17 Parent](docs/project/research/research-2026-10-07-n17-complete-partner-coupling.md) | research synthesis | record | retained | — |
| [n17 Four-Hour Coupling and Replay Continuation](docs/project/specs/done/plan-2026-10-07-n17-four-hour-continuation.md) | implementation plan | record | retained | — |
| [n17 W3 Capacity and Route Selection](docs/project/research/research-2026-10-07-n17-w3-capacity-and-route-selection.md) | research synthesis | record | retained | — |
| [Fixed-Angle Feasible-Center Relaxation](packing/campaign/series/series-000-smoke-and-calibration/results/exp-288-pooled-feasible-center/README.md) | research synthesis | record | retained | — |
| [One-Square Pooled Relaxation Witness](packing/campaign/series/series-000-smoke-and-calibration/results/exp-287-pooled-relaxation-witness/README.md) | research synthesis | record | retained | — |
| [Pooled Forbidden Cover](packing/campaign/series/series-000-smoke-and-calibration/results/exp-286-pooled-forbidden-cover/README.md) | research synthesis | record | retained | — |
| [Original-Parent Pooled Four-Case Finite Proof](packing/campaign/series/series-000-smoke-and-calibration/results/exp-285-pooled-parent-center-cases/README.md) | research synthesis | record | retained | — |
| [H293 Conditional-Owned-Hull Trial Custody](packing/campaign/series/series-000-smoke-and-calibration/results/exp-284-parent-guard-native-custody/README.md) | research synthesis | record | retained | — |
| [H293 Conditional-Owned-Hull Trial Custody](packing/campaign/series/series-000-smoke-and-calibration/results/exp-283-parent-guard-owned-hull/README.md) | research synthesis | record | retained | — |
| [n17 Session 184 Progress and Remaining Proof Obligations](docs/project/reviews/review-2026-10-07-n17-session-184-progress.md) | dated review record | record | retained | — |
| [Numeric-Cap First-Round Readiness](packing/campaign/retained/session-184-n17-numeric-cap-readiness/README.md) | typed session record | record | retained | — |
| [Session 184: TailA Dependency Reports](packing/campaign/retained/session-184-tail-a-dependencies/README.md) | typed session record | record | retained | — |
| [Session 184: n11 First-Round Readiness Objects](packing/campaign/retained/session-184-n11-readiness/README.md) | typed session record | record | retained | — |
| [n17 Proof Interfaces and Finite-Angle LP Contract](docs/project/research/research-2026-10-07-n17-proof-interfaces-and-lp-contract.md) | research synthesis | record | retained | — |
| [n17 Ten-Hour Overnight Session](docs/project/specs/done/plan-2026-10-06-n17-ten-hour-session.md) | implementation plan | record | retained | — |
| [Refinement Replay Custody and Worker Admission Review](docs/project/reviews/review-2026-10-07-refinement-custody-closure.md) | dated review record | record | retained | — |
| [Refinement Host Relocation and Rational Feasibility Review](docs/project/reviews/review-2026-10-07-refinement-host-rebind.md) | dated review record | record | retained | — |
| [Published Site URLs](docs/project/site-urls.md) | generated status view | generated | generated | — |
| [Fibonacci Torus: Independent Algebra Audit](docs/project/reviews/review-2026-10-07-fibonacci-torus-algebra.md) | dated review record | record | retained | — |
| [Review: The Fibonacci-Torus Contact Geometry](docs/project/reviews/review-2026-10-07-fibonacci-torus-geometry.md) | dated review record | record | retained | — |
| [Fibonacci Torus Source Review](docs/project/reviews/review-2026-10-07-fibonacci-torus-sources.md) | dated review record | record | retained | — |
| [Fibonacci Torus Research and Audit](docs/project/specs/done/plan-2026-10-07-fibonacci-torus.md) | implementation plan | record | retained | — |
| [Fibonacci Torus Confirmation Checks](packing/cases/fibonacci_torus/README.md) | component scope and use | record | retained | — |
| [Regularized Views Registered as Verified Upper Bounds](packing/cases/regularized_bounds/README.md) | component scope and use | record | retained | — |
| [Regularization Runs for n = 29 on PR #622’s Witness (think-30n2)](packing/cases/regularized_drawings/think-30n2-2026-10-16/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs for 155, 229, 236 and 271 After the 19 October Adoption (think-ip1p)](packing/cases/regularized_drawings/think-ip1p-2026-10-19/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs for 204 and 260 After the 20 October Adoption (think-xu4d)](packing/cases/regularized_drawings/think-xu4d-2026-10-20/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the 22 October Adoption of T-225 (think-ql4v)](packing/cases/regularized_drawings/think-ql4v-2026-10-22/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the 23 October Adoption of T-229 (think-4h23)](packing/cases/regularized_drawings/think-4h23-2026-10-23/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the 23 October Adoption of T-230 (think-icp1)](packing/cases/regularized_drawings/think-icp1-2026-10-23/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the 23 October Adoption of the Algebraic Houses (think-ot5c)](packing/cases/regularized_drawings/think-ot5c-2026-10-23/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of T-239 (think-tqb5)](packing/cases/regularized_drawings/think-tqb5-2026-10-23/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of T-240 (think-bk9r)](packing/cases/regularized_drawings/think-bk9r-2026-10-24/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of T-242 at 304 (think-hx0e)](packing/cases/regularized_drawings/think-hx0e-2026-10-25/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of T-243 at 182 (think-2lzo)](packing/cases/regularized_drawings/think-2lzo-2026-10-25/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoptions of 31 October 2026 (think-3guf)](packing/cases/regularized_drawings/think-3guf-2026-10-31/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of 4 November 2026 (think-ybep)](packing/cases/regularized_drawings/think-ybep-2026-11-04/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of 5 November 2026 (think-o7ly)](packing/cases/regularized_drawings/think-o7ly-2026-11-05/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 914 (think-lrj4)](packing/cases/regularized_drawings/think-lrj4-2026-11-05/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issues 927 to 931 (think-463r)](packing/cases/regularized_drawings/think-463r-2026-11-09/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issues 935 and 936 (think-he66)](packing/cases/regularized_drawings/think-he66-2026-11-09/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 938 (think-1goz)](packing/cases/regularized_drawings/think-1goz-2026-11-09/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issues 943, 944, 945 and 947 (think-xq4o)](packing/cases/regularized_drawings/think-xq4o-2026-11-11/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 954 (think-f65n)](packing/cases/regularized_drawings/think-f65n-2026-11-11/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 962 (think-s418)](packing/cases/regularized_drawings/think-s418-2026-11-12/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 967 (think-n73d)](packing/cases/regularized_drawings/think-n73d-2026-11-12/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 977 (think-g2ax)](packing/cases/regularized_drawings/think-g2ax-2026-11-14/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 983 (think-14i2)](packing/cases/regularized_drawings/think-14i2-2026-11-14/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issues 984 and 985 (think-17ex)](packing/cases/regularized_drawings/think-17ex-2026-11-15/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 989 (think-i8y9)](packing/cases/regularized_drawings/think-i8y9-2026-11-15/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 997 (think-32cl)](packing/cases/regularized_drawings/think-32cl-2026-11-16/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 1001 (think-0y9m)](packing/cases/regularized_drawings/think-0y9m-2026-11-16/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 1009 (think-i38n)](packing/cases/regularized_drawings/think-i38n-2026-11-18/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption at 127 of Issue 1020 (think-zqot)](packing/cases/regularized_drawings/think-zqot-2026-11-18/README.md) | source retention and archive policy | record | retained | — |
| [Strong Drawing Runs for the Issue-1062 Adoption at 232](packing/cases/regularized_drawings/think-eumc-2026-11-21/README.md) | source retention and archive policy | record | retained | — |
| [Strong Drawing Runs for T-344 at 202 and 263](packing/cases/regularized_drawings/think-36ui-2026-11-22/README.md) | source retention and archive policy | record | retained | — |
| [Strong Drawing Runs for T-370 at 204, 210, 295 and 297](packing/cases/regularized_drawings/think-36ui-2026-12-07/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issues 1021, 1022 and 1031 (think-78aj)](packing/cases/regularized_drawings/think-78aj-2026-11-20/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs for the Adoption of Issue 1038 (think-91fu)](packing/cases/regularized_drawings/think-91fu-2026-11-20/README.md) | source retention and archive policy | record | retained | — |
| [Drawing runs for the T-335 adoption at 109](packing/cases/regularized_drawings/think-wvr8-2026-11-21/README.md) | source retention and archive policy | record | retained | — |
| [Drawing runs for the T-336 adoption at 305](packing/cases/regularized_drawings/think-kzwl-2026-11-21/README.md) | source retention and archive policy | record | retained | — |
| [Drawing runs for T-337 at 259](packing/cases/regularized_drawings/think-squj-2026-11-21/README.md) | source retention and archive policy | record | retained | — |
| [Drawing Runs for T-338 and T-339](packing/cases/regularized_drawings/think-zsei-esp4-2026-11-21/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 958 (think-bcfs)](packing/cases/regularized_drawings/think-bcfs-2026-11-11/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 959 (think-89i7)](packing/cases/regularized_drawings/think-89i7-2026-11-12/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of Issue 960 (think-my76)](packing/cases/regularized_drawings/think-my76-2026-11-11/README.md) | source retention and archive policy | record | retained | — |
| [Certificates Below the Houses of 31 October 2026 (think-ruu2)](packing/cases/register_candidates/think-ruu2-2026-10-31/README.md) | source retention and archive policy | record | retained | — |
| [Review code: project candidates at 130, 293 and 307 (think-ruu2)](packing/cases/register_candidates/think-ruu2-2026-10-31/review/code/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption of T-242 at 268 (think-3anz)](packing/cases/regularized_drawings/think-3anz-2026-10-25/README.md) | source retention and archive policy | record | retained | — |
| [Regularization of the Exact Algebraic Houses (think-mbdw)](packing/cases/regularized_drawings/think-mbdw-2026-10-26/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs on the Four Decimal Kingbird Witnesses (think-yk2h)](packing/cases/regularized_drawings/think-yk2h-2026-10-31/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the 24 October Adoption of T-231 (think-h01y)](packing/cases/regularized_drawings/think-h01y-2026-10-24/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs After the Adoption at 172 and 199 (think-8yyy)](packing/cases/regularized_drawings/think-8yyy-2026-11-18/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Bug-Fix Pass (2026-12-07)](packing/cases/regularized_drawings/fix-regularization-2026-12-07/README.md) | source retention and archive policy | record | retained | — |
| [Issue 422 Exact Feasibility Review](docs/project/reviews/review-2026-10-07-squish-second-update-mathematics.md) | dated review record | record | retained | — |
| [Second SQUISH Update: Complete Semantic Binding Review](docs/project/reviews/review-2026-10-07-squish-second-update-semantic-binding.md) | dated review record | record | retained | — |
| [Mathematical review of the SQUISH October 7 follow-up](docs/project/reviews/review-2026-10-07-squish-update-mathematics.md) | dated review record | record | retained | — |
| [SQUISH update: mathematical and semantic binding review](docs/project/reviews/review-2026-10-07-squish-update-semantic-binding.md) | dated review record | record | retained | — |
| [Mathematics Review: Eleven SQUISH Upper-Bound Packings](docs/project/reviews/review-2026-10-06-squish-upper-bound-packings.md) | dated review record | record | retained | — |
| [Correctness and Security Review: SQUISH #401 Import](docs/project/reviews/review-2026-10-06-squish-import-correctness.md) | dated review record | record | retained | — |
| [Session 173: Windows owned-Job supervision](packing/campaign/results/session-173-windows-supervision/README.md) | typed session record | record | retained | — |
| [Windows owned-Job supervision](packing/devtools/windows-supervision.md) | engineering and validation rules | current | maintained | — |
| [Retained n17 diagnostics](packing/devtools/n17-diagnostics.md) | engineering and validation rules | current | maintained | — |
| [The n = 17 Optimality Proof, Explained](docs/project/guides/n17-optimality-explainer.md) | first-principles tutorial | supporting | maintained | — |
| [N11: A Three-Paper Explainer Series](docs/project/specs/done/plan-2026-10-05-n11-explainer-series.md) | implementation plan | record | retained | — |
| [Feature: A Static, Crawlable Site with a Registered URL Scheme](docs/project/specs/done/plan-2026-10-06-site-urls-seo-performance.md) | implementation plan | record | retained | — |
| [Feature: Compact Homepage, Consistent Case Layouts, and Scroll-Aware Navigation](docs/project/specs/active/plan-2026-10-08-site-layout-and-navigation.md) | implementation plan | current | transient | — |
| [Feature: A Shorter Website Development Loop](docs/project/specs/active/plan-2026-10-10-website-development-loop.md) | implementation plan | current | transient | — |
| [Feature: Recent Results on the Results Page](docs/project/specs/active/plan-2026-10-11-results-recent-overview.md) | implementation plan | current | transient | — |
| [Feature: One Documentation Layout Under `docs/project/`](docs/project/specs/active/plan-2026-10-11-documentation-organization.md) | implementation plan | current | transient | — |
| [Proof Review: squarepacker’s k^2 - M(k) >= 0.033 log k](docs/project/reviews/review-2026-10-05-squarepacker-k2-minus-c.md) | dated review record | record | retained | — |
| [Delta Proof Review: Ryu’s k² − M(k) Bound, Version 1.2](docs/project/reviews/review-2026-10-08-squarepacker-k2-minus-c-v12.md) | dated review record | record | retained | — |
| [Review of Ryu’s Quarter-Power and Cube-Root Proof Chains](docs/project/reviews/review-2026-10-08-quarter-cube-proof-chains.md) | dated review record | record | retained | — |
| [Ryu’s Quarter-Power and Cube-Root Deficiency Preprints: Strongest-Tier Stage 4 Review](docs/project/reviews/review-2026-11-02-ryu-quarter-cube-strongest-tier.md) | dated review record | record | retained | — |
| [Hakan Karakuş’s Two Asymptotic Lower Bounds in Lean (#1117): Stage 4 Review](docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md) | dated review record | record | retained | — |
| [Mathematical Review: Ryu’s Upper Bounds of Order k^{3/8} for the Deficiency c*(k)](docs/project/reviews/review-2026-10-10-squarepacker-k2-minus-c-upper.md) | dated review record | record | retained | — |
| [Eleven-Square Threshold-Bound Paper: Exposition Reviews and Their Disposition](docs/project/reviews/review-2026-10-05-n11-threshold-bound-review.md) | dated review record | record | retained | — |
| [Nagamochi’s Lemma 1 Is False: What T-007 Rests On Now](docs/project/reviews/review-2026-10-02-nagamochi-lemma1-karakus.md) | dated review record | record | retained | — |
| [Review: the Machine Check of Karakuş’s Proposition 5.1 (d7f2c6186)](docs/project/reviews/review-2026-10-06-karakus-proposition-5-1-machine-check.md) | dated review record | record | retained | — |
| [Proof Review: wand125’s Point-Only Cover for `s(61) = 8`](docs/project/reviews/review-2026-10-02-wand125-s61-point-cover.md) | dated review record | record | retained | — |
| [Eleven-Square Optimality Proof: The Delta for the Original Contributor](docs/project/reviews/review-2026-10-03-n11-optimality-upstream-delta.md) | dated review record | record | retained | — |
| [Unified adversarial review of the tentative optimality proof for eleven squares](docs/project/reviews/review-2026-10-03-n11-optimality-adversarial-gpt6-pro-unified.md) | dated review record | record | retained | — |
| [Changes in v0.1.4 of the Eleven-Square Optimality Review, for Its W2 Exposition Review](docs/project/reviews/review-2026-10-04-n11-optimality-paper-v0.1.4-changes.md) | dated review record | record | retained | — |
| [Review of the Eleven-Square Optimality Paper, v0.1.6](docs/project/reviews/review-2026-10-07-n11-optimality-paper-guzhou.md) | dated review record | record | retained | — |
| [Statement Audit: the Lean Formalization of Eleven-Square Optimality](docs/project/reviews/review-2026-10-06-n11-lean-formalization-statement-audit.md) | dated review record | record | retained | — |
| [Adversarial Review: the Import of the Lean Formalization of Eleven-Square Optimality](docs/project/reviews/review-2026-10-06-n11-lean-formalization-adversarial.md) | dated review record | record | retained | — |
| [wand125 Certificates of 3 and 4 October: Review of 28 Mixed Rectangle-Measure Bounds From `n = 42` to `n = 95`](docs/project/reviews/review-2026-10-05-wand125-october-4-certificates.md) | dated review record | record | retained | — |
| [wand125 Certificates of 5 October and the Independent Replays: Review of `s(67) ≥ 212/25`, `s(84) ≥ 9411/1000` and the sqverify-fast Route](docs/project/reviews/review-2026-10-05-wand125-october-5-and-independent-replays.md) | dated review record | record | retained | — |
| [Review: Couzo’s Revision of 3 October 2026, Seven Lower Sides From `n = 208` to `306` (T-092)](docs/project/reviews/review-2026-10-05-couzo-6042c56.md) | dated review record | record | retained | — |
| [review-2026-10-06-evand-exact-optima.md](docs/project/reviews/review-2026-10-06-evand-exact-optima.md) | dated review record | record | retained | — |
| [Fix Check: The Review of T-098, Evan Daniel’s Exact Optima](docs/project/reviews/review-2026-10-06-evand-exact-optima-fix-check.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Exact Certificates as Verified Ceilings at 77 Counts (T-118)](docs/project/reviews/review-2026-10-06-evand-exact-ceilings.md) | dated review record | record | retained | — |
| [Fix Check: Evan Daniel’s Exact Certificates as Verified Ceilings (T-118)](docs/project/reviews/review-2026-10-06-evand-exact-ceilings-fix-check.md) | dated review record | record | retained | — |
| [Review: The Uniqueness of Trump’s Eleven-Square Packing (T-102)](docs/project/reviews/review-2026-10-06-n11-uniqueness-adversarial.md) | dated review record | record | retained | — |
| [Fix Check: The Uniqueness of Trump’s Eleven-Square Packing (T-112)](docs/project/reviews/review-2026-10-06-n11-uniqueness-fix-check.md) | dated review record | record | retained | — |
| [Proof Review: Guzhou0806’s R071, `s(17) > 18641771/4000000 = 4.66044275`](docs/project/reviews/review-2026-10-05-guzhou-r071.md) | dated review record | record | retained | — |
| [Review: wand125’s `s(18) ≥ 588/125` and `s(19) ≥ 48229/10000` on Declared Nets (T-099, T-100)](docs/project/reviews/review-2026-10-06-wand125-finer-net-n18-n19.md) | dated review record | record | retained | — |
| [Review: wand125’s Ten Declared-Net Certificates of 6 October (T-108 to T-117)](docs/project/reviews/review-2026-10-06-wand125-check2-ten-certificates.md) | dated review record | record | retained | — |
| [wand125’s `s(18) ≥ 47/10` on a Declared Net and `s(66) ≥ 843/100`: Review of T-096, T-097 and the sqverify-fast Declared-Net Change](docs/project/reviews/review-2026-10-05-wand125-declared-net-n18-n66.md) | dated review record | record | retained | — |
| [sqverify-fast on `main` (`d97758bb…`): Soundness Re-Review of the Declared-Net Change](docs/project/reviews/review-2026-10-06-sqverify-fast-declared-net-soundness.md) | dated review record | record | retained | — |
| [Özden’s s(94) ≥ 1993/200 by a Dilated Measure: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-03-ozden-s94-dilated-measure.md) | dated review record | record | retained | — |
| [Özden’s Certificates for s(299) and s(204): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-04-ozden-893-894-299-204.md) | dated review record | record | retained | — |
| [Kaelan Yim’s Certificate for s(260): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-05-yim-895-260.md) | dated review record | record | retained | — |
| [Özden’s s(94) ≥ 2493/250, Hosono’s Measure Dilated Again: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-05-ozden-s94-9972.md) | dated review record | record | retained | — |
| [Evan Daniel’s Seven Certificates of #914: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-05-evand-914-seven.md) | dated review record | record | retained | — |
| [unnir’s Certificate for s(12) ≥ 9929/2500: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-08-s12-unnir-3.9716.md) | dated review record | record | retained | — |
| [Özden’s Certificates of #935 and #936: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-09-ozden-935-936.md) | dated review record | record | retained | — |
| [Özden’s s(199) Certificate of #938: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-09-ozden-938.md) | dated review record | record | retained | — |
| [Özden’s Certificates of #943, #944, #945 and #947: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-ozden-943-947.md) | dated review record | record | retained | — |
| [Özden’s Five Certificates of #927 to #931: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-09-ozden-927-931-five.md) | dated review record | record | retained | — |
| [Kaelan Yim’s Certificates in vitamoon/vitamoon: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-09-yim-vitamoon.md) | dated review record | record | retained | — |
| [De Winter’s Re-Solved s(199) and s(172), #939 and #946: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-de-winter-939-946.md) | dated review record | record | retained | — |
| [De Winter’s Thirty-Seven Upper Bounds of #941 and #942: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-dewinter-941-942-upper-bounds.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #954: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-ozden-954.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #962: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-12-ozden-962.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #967: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-12-ozden-967.md) | dated review record | record | retained | — |
| [De Winter’s Certificates of #977 and #979: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-14-de-winter-977-979.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #983: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-14-ozden-983.md) | dated review record | record | retained | — |
| [Ono’s Certificates of #984 and #985: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-14-ono-984-985.md) | dated review record | record | retained | — |
| [Polkovskyi’s Thirteen Certificates of #1009: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-17-polkovskyi-1009.md) | dated review record | record | retained | — |
| [The Certificate of #989 by jazivxt: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-15-jazivxt-989.md) | dated review record | record | retained | — |
| [De Winter’s Certificate of #996: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-15-de-winter-996.md) | dated review record | record | retained | — |
| [JoeGun’s Five Certificates of #1001: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-16-joegun-1001.md) | dated review record | record | retained | — |
| [Özden’s and de Winter’s Certificates of #1005, #1006 and #1007: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-17-ozden-de-winter-1005-1007.md) | dated review record | record | retained | — |
| [De Winter’s Three Certificates of s(127), #1015, #1017 and #1020: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-18-de-winter-1015-1017-1020.md) | dated review record | record | retained | — |
| [De Winter’s Three Certificates of s(127), #1015, #1017 and #1020: Stage 4 Review of Record](docs/project/reviews/review-2026-11-18-de-winter-1015-1017-1020-r127b.md) | dated review record | record | retained | — |
| [De Winter’s Rescaled Measure for $s(109) \ge s(108) \ge 10.6300379408$ (#1018): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-18-de-winter-1018.md) | dated review record | record | retained | — |
| [De Winter’s Certificates of s(268) and s(270), #1021 and #1022: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-18-de-winter-1021-1022.md) | dated review record | record | retained | — |
| [De Winter’s Packing for $s(299) \le 17.793636991744$ (#1031): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-18-de-winter-1031.md) | dated review record | record | retained | — |
| [The 259-Square Certificate in #1040: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-21-geiserx-1040-n259.md) | dated review record | record | retained | — |
| [The 202- and 263-Square Certificates in Issue #1037](docs/project/reviews/review-2026-11-22-geiserx-1037-202-263.md) | dated review record | record | retained | — |
| [The Five Remaining Rational Certificates and Degree-70 297-Square Certificate in Issue #1037](docs/project/reviews/review-2026-12-07-de-winter-1037-five-geiserx.md) | dated review record | record | retained | — |
| [De Winter’s n = 90 Follow-Up: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-21-de-winter-997-n90-rational-followup.md) | dated review record | record | retained | — |
| [Independent Review of the Later N228 Degree-Seven Certificate](docs/project/reviews/review-2026-11-22-de-winter-1038-n228-degree-seven.md) | dated review record | record | retained | — |
| [Independent Review of the N179 Algebraic Construction](docs/project/reviews/review-2026-11-21-n179-independent-algebraic-certificate.md) | dated review record | record | retained | — |
| [Mira Cult’s Computer-Assisted Proof of $s(18) = (7+\sqrt7)/2$ (#1050): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-20-mira-1050-n18.md) | dated review record | record | retained | — |
| [zengxiaohan66-ui’s 18-Square Case Exclusion (#1115): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md) | dated review record | record | retained | — |
| [Michael Lingzhi Li’s Computer-Assisted Proof of $s(26) = (7+3\sqrt2)/2$ (#1114): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-02-li-1114-n26.md) | dated review record | record | retained | — |
| [Özden’s s(228) Certificate of #1038: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-20-ozden-1038.md) | dated review record | record | retained | — |
| [de Winter’s Transcription of Kodaj’s s(109) Packing, #1012: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-20-de-winter-1012-n109.md) | dated review record | record | retained | — |
| [De Winter’s Packing for $s(305) \le 17.945755838742$ (#1052): Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-20-de-winter-1052-n305.md) | dated review record | record | retained | — |
| [Stage 4 Review R1 of De Winter’s Integer Octagon Lower-Bound Certificates](docs/project/reviews/review-2026-11-20-de-winter-lower-r1-octagon.md) | dated review record | record | retained | — |
| [wand125’s Linear Certificate for $s(122) \ge 563/50$: Mathematical Review](docs/project/reviews/review-2026-11-18-wand125-linear-n122.md) | dated review record | record | retained | — |
| [The Construction of #992 by Miguel Lara: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-15-lara-992.md) | dated review record | record | retained | — |
| [Proof Review: Khalili and Gharabaghi’s `s(k² − 5) = k` for Every `k ≥ 7`](docs/project/reviews/review-2026-11-14-khalili-gharabaghi-k2m5-973.md) | dated review record | record | retained | — |
| [De Winter’s Packings at 132 and 157: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-dewinter-132-157.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #959: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-12-ozden-959.md) | dated review record | record | retained | — |
| [Özden’s Certificate of #960: Stage 4 Mathematical Review](docs/project/reviews/review-2026-11-11-ozden-960.md) | dated review record | record | retained | — |
| [sqverify-fast Declared Nets: Re-Check of the Fixes for DR-1 to DR-3 (`36b52538a`) and the Proposed Flip](docs/project/reviews/review-2026-10-06-sqverify-fast-declared-net-fix-check.md) | dated review record | record | retained | — |
| [Review: wand125’s Checker on ValidTilt9 (`T-081`), Lane R3](docs/project/reviews/review-2026-10-06-wand125-validtilt9-independent-check.md) | dated review record | record | retained | — |
| [Review of the sqverify-fast format T route: census rows and controls for T-068’s 34 rectangle certificates](docs/project/reviews/review-2026-10-06-sqverify-fast-format-t-route.md) | dated review record | record | retained | — |
| [sqverify-fast Census `--control`: Review of the FC-1 Fix (`9f36ede38`)](docs/project/reviews/review-2026-10-06-sqverify-fast-census-control-fc1.md) | dated review record | record | retained | — |
| [sqverify-fast Census `--control`: Re-check of the FC-1 Fix Response (`f1ddc2379`)](docs/project/reviews/review-2026-10-06-sqverify-fast-census-control-fc1-recheck.md) | dated review record | record | retained | — |
| [Proof Review: squarepacker’s v1.1, `s(12) ≥ 7943/2000 = 3.9715`](docs/project/reviews/review-2026-10-05-s12-v11-certificate.md) | dated review record | record | retained | — |
| [Integration of GPT-6 Pro’s Adversarial Review of the Eleven-Square Optimality Proof](docs/project/reviews/review-2026-10-03-n11-gpt6-pro-review-integration.md) | dated review record | record | retained | — |
| [Eleven-Square Optimality Paper: Adversarial Review](docs/project/reviews/review-2026-10-03-n11-optimality-paper-adversarial.md) | dated review record | record | retained | — |
| [Review: The Site’s Documentation Cards and the Records Behind Them](docs/project/reviews/review-2026-10-01-site-documentation-records.md) | dated review record | record | retained | — |
| [n17 Capture Feasibility by Local Radius](docs/project/reviews/review-2026-10-02-n17-capture-feasibility.md) | dated review record | record | retained | — |
| [n17 Charge-Floor Pilot Review](docs/project/reviews/review-2026-10-02-n17-charge-floor-pilot.md) | dated review record | record | retained | — |
| [n17 Bulk Exclusion Design](docs/project/reviews/review-2026-10-02-n17-bulk-exclusion-design.md) | dated review record | record | retained | — |
| [n17 Widened Projection Theorem, Scope and Instrument](docs/project/reviews/review-2026-10-02-n17-widened-projection-scope.md) | dated review record | record | retained | — |
| [n17 Local Theorem Modulo Sliders — Argument Review and Instrument Recipe](docs/project/reviews/review-2026-10-02-n17-local-theorem-recipe.md) | dated review record | record | retained | — |
| [n17 Local Theorem Modulo Sliders — Independent Review of the H-261 Instrument](docs/project/reviews/review-2026-10-02-n17-local-theorem-instrument.md) | dated review record | record | retained | — |
| [n17 Depth-Width Wall Lemma](docs/project/reviews/review-2026-10-02-n17-depth-width-wall-lemma.md) | dated review record | record | retained | — |
| [n17 Unique-State Capacity-One Cover](docs/project/reviews/review-2026-10-02-n17-unique-state-cover.md) | dated review record | record | retained | — |
| [n17 Kernel Adaptation Specification](docs/project/reviews/review-2026-10-02-n17-kernel-adaptation-spec.md) | dated review record | record | retained | — |
| [n17 Local Half — Composition of the Local Theorem, the Slide Coverage and the Cover](docs/project/reviews/review-2026-10-02-n17-local-half-composition.md) | dated review record | record | retained | — |
| [n17 W7 Closure Review](docs/project/reviews/review-2026-10-02-n17-w7-closure.md) | dated review record | record | retained | — |
| [n17 Branch-and-Bound Certifier Review](docs/project/reviews/review-2026-10-02-n17-branch-and-bound-certifier.md) | dated review record | record | retained | — |
| [n17 Residue Process](docs/project/reviews/review-2026-10-02-n17-residue-process.md) | dated review record | record | retained | — |
| [n17 Capture After the Pilot](docs/project/reviews/review-2026-10-02-n17-capture-after-pilot.md) | dated review record | record | retained | — |
| [n17 Cost Reduction by Pruning](docs/project/reviews/review-2026-10-02-n17-cost-reduction-pruning.md) | dated review record | record | retained | — |
| [n17 Cost Reduction by Performance Engineering](docs/project/reviews/review-2026-10-02-n17-cost-reduction-performance.md) | dated review record | record | retained | — |
| [n17 Verifier Rewrites Review](docs/project/reviews/review-2026-10-03-n17-verifier-rewrites.md) | dated review record | record | retained | — |
| [n17 Local Theorem at a Larger Radius](docs/project/reviews/review-2026-10-03-n17-local-radius.md) | dated review record | record | retained | — |
| [n17 Streamed Kernel Verifier Review](docs/project/reviews/review-2026-10-04-n17-streamed-verifier.md) | dated review record | record | retained | — |
| [n17 Flag 2 Diagnosis](docs/project/reviews/review-2026-10-04-n17-flag2-diagnosis.md) | dated review record | record | retained | — |
| [n17 Capture Route After Pilot 2](docs/project/reviews/review-2026-10-05-n17-capture-r9.md) | dated review record | record | retained | — |
| [Fine inward hull proposals](docs/project/reviews/review-2026-10-07-n17-hull-pull.md) | dated review record | record | retained | — |
| [n17 Stall Classification](docs/project/reviews/review-2026-10-05-n17-stall-classification.md) | dated review record | record | retained | — |
| [exp-252 Factual Review](docs/project/reviews/review-2026-10-05-exp-252-h264.md) | dated review record | record | retained | — |
| [exp-253 Factual Review](docs/project/reviews/review-2026-10-05-exp-253-h274.md) | dated review record | record | retained | — |
| [exp-251 Factual Review](docs/project/reviews/review-2026-10-05-exp-251-h267.md) | dated review record | record | retained | — |
| [exp-257 Factual Review](docs/project/reviews/review-2026-10-06-exp-257-h275.md) | dated review record | record | retained | — |
| [Integrity Ceremony Audit](docs/project/reviews/review-2026-10-03-integrity-ceremony-audit.md) | dated review record | record | retained | — |
| [Session 168 Handoff: Work Stopped Mid-Flight](packing/campaign/explorations/X048-session-168-pilots/handoff/README.md) | research synthesis | record | retained | — |
| [n17 Optimality Route After PR 265](docs/project/reviews/review-2026-10-01-n17-route-after-pr265.md) | dated review record | record | retained | — |
| [X-048 Session 168 Pilots: Receipts](packing/campaign/explorations/X048-session-168-pilots/README.md) | research synthesis | record | retained | — |
| [Session 180: Bounded Producer Memory Investigation](packing/campaign/explorations/X048-session-169-pilots/README.md) | research synthesis | record | retained | — |
| [A bounded residual-compatibility diagnostic](packing/campaign/explorations/X048-session-170-compatibility/README.md) | research synthesis | record | retained | — |
| [Session 171: lazy raw-row support](packing/campaign/explorations/X048-session-171-raw-row-support/README.md) | research synthesis | record | retained | — |
| [D1: lazy raw-piece row support on the frozen B state](packing/campaign/explorations/X048-session-171-raw-row-support/d1-report.md) | research synthesis | record | retained | — |
| [D2: forward checking and MRV on the same raw graph](packing/campaign/explorations/X048-session-171-raw-row-support/d2-report.md) | research synthesis | record | retained | — |
| [Session 172: the frozen raw binary graph supports every row](packing/campaign/explorations/X048-session-172-capacity-support/README.md) | research synthesis | record | retained | — |
| [Fixed-witness half-interval/octagon sensitivity](packing/campaign/explorations/X048-session-174-core-refinement/README.md) | research synthesis | record | retained | — |
| [Enhanced-model replacement supports](packing/campaign/explorations/X048-session-175-enhanced-support/README.md) | research synthesis | record | retained | — |
| [Owner-priority enhanced parent supports](packing/campaign/explorations/X048-session-176-owner-priority/README.md) | research synthesis | record | retained | — |
| [Exact cached collision: agreement, first-use NO-GO](packing/campaign/explorations/X048-session-177-cached-collision/README.md) | research synthesis | record | retained | — |
| [Full-interval augmentation explains 71 of 72 fixed tuple losses](packing/campaign/explorations/X048-session-178-full-core-ablation/README.md) | research synthesis | record | retained | — |
| [Two refined rows preserve all frozen certificates in 2623 atoms](packing/campaign/explorations/X048-session-179-selective-halving/README.md) | research synthesis | record | retained | — |
| [X-048 Session 167 Pilots: Receipts](packing/campaign/explorations/X048-session-167-pilots/README.md) | research synthesis | record | retained | — |
| [X-048 Route Review: Exploratory Receipts](packing/campaign/explorations/X048-route-review/README.md) | research synthesis | record | retained | — |
| [H259 Mixed-Capacity Census: Independent Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-240-n17-mixed-capacity-census/output-review.md) | dated review record | record | retained | — |
| [October 1 Post-optimality Research Findings](docs/project/reviews/review-2026-10-01-post-optimality-morning.md) | dated review record | record | retained | — |
| [H265 Catalogue Polynomial Identity: Independent Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-245-n17-catalogue-polynomial/output-review.md) | dated review record | record | retained | — |
| [H258 Common-Core Stress: Independent Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-242-n17-core-stress/output-review.md) | dated review record | record | retained | — |
| [H260 Closed-Cell Symmetry: Independent Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-241-n17-closed-cell-symmetry/output-review.md) | dated review record | record | retained | — |
| [n17 Symmetry of Closed-Cell Assignment States](docs/project/reviews/review-2026-10-01-n17-closed-cell-symmetry.md) | dated review record | record | retained | — |
| [n17 Mixed-Capacity Centre Cover](docs/project/reviews/review-2026-10-01-n17-mixed-capacity-cover.md) | dated review record | record | retained | — |
| [n12 Weighted Cycles: Exact Inequality and Capture Scope](docs/project/reviews/review-2026-10-01-n12-weighted-cycle-capture.md) | dated review record | record | retained | — |
| [Deterministic n17 Common-Core Stress Certificate](docs/project/reviews/review-2026-10-01-n17-core-stress.md) | dated review record | record | retained | — |
| [Independent Review of the n17 Endpoint Feature Inventory](packing/campaign/series/series-000-smoke-and-calibration/results/exp-239-n17-endpoint-features/output-review.md) | dated review record | record | retained | — |
| [n17 First-Order Branch Inventory and Capture Readiness](docs/project/reviews/review-2026-10-01-n17-first-order-branches.md) | dated review record | record | retained | — |
| [n17 Conditional Minimum Under Directed Projection Branches](docs/project/reviews/review-2026-10-01-n17-projection-branches.md) | dated review record | record | retained | — |
| [Independent Review of exp-236](packing/campaign/series/series-000-smoke-and-calibration/results/exp-236-n17-contact-chart/output-review.md) | dated review record | record | retained | — |
| [Independent Review of the n17 Exact Root Certificate](packing/campaign/series/series-000-smoke-and-calibration/results/exp-237-n17-polynomial-root/output-review.md) | dated review record | record | retained | — |
| [Independent Review of the n17 Endpoint Feasibility Certificate](packing/campaign/series/series-000-smoke-and-calibration/results/exp-238-n17-endpoint-feasibility/output-review.md) | dated review record | record | retained | — |
| [Independent Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-235-n17-rational-upper/output-review.md) | dated review record | record | retained | — |
| [Plan: Transfer Recent Optimality Methods to n = 17 and Other Low Cases](docs/project/specs/done/plan-2026-10-01-post-optimality-w3-session.md) | implementation plan | record | retained | — |
| [Plan: Release Assets on Demand, and One Rule per Date](docs/project/specs/done/plan-2026-10-01-release-assets-on-demand.md) | implementation plan | record | retained | — |
| [N11 Optimality Review — Intuition and Visual Structure](docs/project/reviews/review-2026-09-30-n11-explainer-intuition.md) | dated review record | record | retained | — |
| [Research: Publishing GitHub Work from Codex Cloud](docs/project/research/research-2026-10-07-codex-cloud-github-publication.md) | research synthesis | record | retained | — |
| [Cloud Intake State Checkpoint](docs/project/research/research-2026-10-07-cloud-intake-state-checkpoint.md) | research synthesis | record | retained | — |
| [Research: s(12) Beyond Rescaling](docs/project/research/research-2026-10-02-s12-beyond-rescaling.md) | research synthesis | record | retained | — |
| [Research: Exact Arithmetic and Verifier Performance](docs/project/research/research-2026-09-30-exact-arithmetic-verifier-performance.md) | research synthesis | record | retained | — |
| [Research: Where the Authors’ Measure Checkers Spend Their Time](docs/project/research/research-2026-10-02-author-checker-profile.md) | research synthesis | record | retained | — |
| [Eleven-Square Global Optimality: Source Intake and Verification Handoff](docs/project/reviews/review-2026-09-29-n11-optimality.md) | dated review record | record | retained | — |
| [Eleven-Square Optimality: Census and Capture Ancestry Contract](docs/project/reviews/review-2026-09-29-n11-optimality-census-contract.md) | dated review record | record | retained | — |
| [Eleven-Square Optimality: Expository Simplification Review](docs/project/reviews/review-2026-09-30-n11-expository-simplification.md) | dated review record | record | retained | — |
| [Eleven-Square Optimality Explainer: Mathematical Review](docs/project/reviews/review-2026-09-30-n11-optimality-explainer.md) | dated review record | record | retained | — |
| [N11 Optimality Explainer Citation and Documentation Review](docs/project/reviews/review-2026-09-30-n11-explainer-citations-and-docs.md) | dated review record | record | retained | — |
| [Eleven-Square Explainer: Adversarial Proof Reconciliation](docs/project/reviews/review-2026-09-30-n11-explainer-proof-reconciliation.md) | dated review record | record | retained | — |
| [Plan for Proof-Linked n11 Optimality Illustrations](docs/project/specs/done/plan-2026-09-30-n11-optimality-illustrations.md) | implementation plan | record | retained | — |
| [D-490 PDF Incident: Run 35784981711](packing/campaign/agent-sessions/session-152-validation/pdf-d490-run-35784981711.md) | failure analysis and lessons | record | retained | — |
| [Senior Review of PRs 199–201](docs/project/reviews/review-2026-09-19-pr199-201-correctness.md) | dated review record | record | retained | — |
| [Proof Review: R012 `s(17) >= 461300/99999` and Mira’s `4.613` Certificate](docs/project/reviews/review-2026-09-20-n17-r012-and-mira-4613-proof-review.md) | dated review record | record | retained | — |
| [Review: Derived-Artifact Currency on `main` at `9fe9999d`](docs/project/reviews/review-2026-09-21-derived-artifact-currency.md) | dated review record | record | retained | — |
| [Square-packing workbench](packages/workbench/README.md) | component scope and use | current | maintained | — |
| [The checkers’ probes](packages/workbench/probes/README.md) | component scope and use | supporting | maintained | — |
| [Foundation Benchmark Replay Fixture](packages/workbench/tests/fixtures/benchmark-foundation/README.md) | component scope and use | supporting | maintained | — |
| [Workbench Consumer and Legacy-Task Inventory](docs/project/reviews/review-2026-09-13-workbench-consumer-inventory.md) | dated review record | record | retained | — |
| [The annealing benchmark’s runbook](packing/campaign/results/annealing/README.md) | W6 experiment mechanics | current | maintained | — |
| [Workbench Stack Review and Cleanup Map](docs/project/reviews/review-2026-09-12-workbench-stack-architecture.md) | dated review record | record | retained | — |
| [Feature: Annealing as Search](docs/project/specs/active/plan-2026-09-11-annealing-as-a-search.md) | implementation plan | current | transient | — |
| [Fractional Packing, Duality, and the Next $n=11$ Discriminators](docs/project/research/research-2026-09-10-x027-fractional-duality.md) | research synthesis | record | retained | — |
| [X027: Seven Corner Marks, Contact Components, and Relational Helpers](docs/project/research/research-2026-09-10-x027-structural-helpers.md) | research synthesis | record | retained | — |
| [N11: The Missing Owner-Selection Theorem](docs/project/research/research-2026-09-12-n11-selection-routing-first-principles.md) | research synthesis | record | retained | — |
| [BC303 Literal Parent-Union Mass](docs/project/research/research-2026-09-13-bc303-literal-parent-union-result.md) | research synthesis | record | retained | — |
| [H-161 Literal Parent-Union Result: Independent Audit](docs/project/reviews/review-2026-09-13-bc303-literal-parent-union-result.md) | dated review record | record | retained | — |
| [BC303 T2: From the Accepted Pose Domains to Exact Charge Tests](docs/project/research/research-2026-09-13-bc303-t2-charge-bridge.md) | research synthesis | record | retained | — |
| [Certificate Mechanisms After the $n=11$ Fractional Ceilings](docs/project/research/research-2026-09-10-x027-certificate-mechanisms.md) | research synthesis | record | retained | — |
| [Research: Physics and Simulation Mechanisms for Square Packing](docs/project/research/research-2026-09-09-simulation-mechanisms-for-packing.md) | research synthesis | supporting | maintained | — |
| [Research: Annealing for Square Packing, and How Far It Actually Reaches](docs/project/research/research-2026-09-08-annealing-for-square-packing.md) | research synthesis | supporting | maintained | — |
| [Video Spikes: The Sources, Not the Pages](packing/atlas/known-best/video/spikes/README.md) | component scope and use | supporting | maintained | — |
| [A Pages Preview, Served Locally](packing/strategies/preview/README.md) | component scope and use | supporting | maintained | — |
| [Slideshow candidate v1 — notes](packing/atlas/known-best/video/spikes/v1-slideshow/notes.md) | research synthesis | record | retained | — |
| [Spike v2: animated transitions between consecutive known-best packings](packing/atlas/known-best/video/spikes/v2-transitions/notes.md) | research synthesis | record | retained | — |
| [stats-summary.md](packing/atlas/known-best/video/spikes/v2-transitions/stats-summary.md) | generated status view | record | retained | — |
| [A6 Fixed-Support Dual Admission](packing/cases/n11_fractional_certificate/a6_dual_upper/README.md) | research synthesis | record | retained | — |
| [A6 Scope and Overnight Plan Review](docs/project/reviews/review-2026-09-10-n11-a6-scope-and-plan.md) | dated review record | record | retained | — |
| [N11: Daytime Strategy Blocks and Parallel Explainer Update](docs/project/specs/archive/plan-2026-09-10-n11-daytime-strategy-and-explainer.md) | implementation plan | record | superseded | [`s(11)` — solved](packing/frontier/n-011.md) |
| [Feature: The Workbench, From Spike to Product](docs/project/specs/active/plan-2026-09-11-workbench-from-spike-to-product.md) | implementation plan | current | transient | — |
| [BC329 Target-Free Three-Profile Run Sheet](docs/project/specs/archive/plan-2026-09-13-n11-bc329-three-profile-run-sheet.md) | implementation plan | record | retained | — |
| [PR157 Integrated Calibration Launch Supplement](docs/project/specs/done/plan-2026-09-13-pr157-integrated-calibration-launch-supplement.md) | implementation plan | record | retained | — |
| [BC329 Run-Set Verifier Contract](docs/project/specs/done/plan-2026-09-13-n11-bc329-runset-verifier.md) | implementation plan | record | retained | — |
| [Feature: Video delivery profiles](docs/project/specs/done/plan-2026-09-21-video-delivery-profiles.md) | implementation plan | record | retained | — |
| [Plan: Certify the Reported Upper Bounds, One Validation Block at a Time](docs/project/specs/active/plan-2026-09-22-upper-bound-certification-blocks.md) | implementation plan | current | transient | — |
| [Plan: What R052 and Rung 0 Change at n = 11 and n = 17](docs/project/specs/archive/plan-2026-09-25-after-r052-planning.md) | implementation plan | record | superseded | [Agenda 042: The n11 Settlement Ladder and Low-n Angles](packing/campaign/agendas/agenda-042-overnight-n11-settlement-and-low-n-angles.md) |
| [Plan: An Overnight Queue After s(17) > 4.640020](docs/project/specs/archive/plan-2026-09-27-after-4640020-overnight.md) | implementation plan | record | superseded | [Agenda 042: The n11 Settlement Ladder and Low-n Angles](packing/campaign/agendas/agenda-042-overnight-n11-settlement-and-low-n-angles.md) |
| [Plan: Others’ Results in the Results Register](docs/project/specs/active/plan-2026-09-29-third-party-results-register.md) | implementation plan | current | transient | — |
| [Plan: Revising the Verification and Confirmation Ladders](docs/project/specs/done/plan-2026-09-30-epistemics-ladder-review.md) | implementation plan | record | retained | — |
| [Plan: A Kind for Every Registered Result](docs/project/specs/done/plan-2026-10-01-result-kinds.md) | implementation plan | record | retained | — |
| [Plan: A Workflow Status for Every Result, and No Separate Block for Reported Ones](docs/project/specs/done/plan-2026-10-01-result-status.md) | implementation plan | record | retained | — |
| [Plan: An Independent, Fast Verifier for Measure-Capture Certificates](docs/project/specs/active/plan-2026-10-02-independent-measure-verifier.md) | implementation plan | current | transient | — |
| [Plan: The First Application of the Result Import Process](docs/project/specs/active/plan-2026-10-01-result-import-first-application.md) | implementation plan | current | transient | — |
| [Measure Verifier Milestone C: The Continuous-Angle Family](docs/project/specs/active/plan-2026-10-03-measure-verifier-milestone-c.md) | implementation plan | current | transient | — |
| [Plan: n = 17 Overnight, 5 October 2026](docs/project/specs/done/plan-2026-10-05-n17-overnight.md) | implementation plan | record | retained | — |
| [Feature: A Top-Level Overview Page for the Published Site](docs/project/specs/active/plan-2026-09-29-github-pages-overview.md) | implementation plan | current | transient | — |
| [BC329 Calibration Reader: Source-Distinct Review](docs/project/reviews/review-2026-09-13-n11-bc329-source-distinct-reader.md) | dated review record | record | retained | — |
| [BC329 Reader Repair: Exact-Commit Rereview](docs/project/reviews/review-2026-09-13-n11-bc329-reader-rereview.md) | dated review record | record | retained | — |
| [BC329 Reader F6/F7: Exact-Commit Admission Review](docs/project/reviews/review-2026-09-13-n11-bc329-reader-f6f7-overflow.md) | dated review record | record | retained | — |
| [BC329 Reader F6/F7: Final Exact-Head Review](docs/project/reviews/review-2026-09-13-n11-bc329-reader-f6f7-final.md) | dated review record | record | retained | — |
| [BC329 Topology Coordinator Exact-Head Review](docs/project/reviews/review-2026-09-13-n11-bc329-topology-coordinator-initial.md) | dated review record | record | retained | — |
| [BC329 Coordinator Exact-Head Review](docs/project/reviews/review-2026-09-13-n11-bc329-coordinator-rereview.md) | dated review record | record | retained | — |
| [BC329 Coordinator and Producer Exact-Head Review](docs/project/reviews/review-2026-09-13-n11-bc329-coordinator-final.md) | dated review record | record | retained | — |
| [BC329 Coordinator Arithmetic Repair: Exact-Head Review](docs/project/reviews/review-2026-09-13-n11-bc329-coordinator-arithmetic-final.md) | dated review record | record | retained | — |
| [Independent Operational Review: BC329 Three-Profile Run Sheet](docs/project/reviews/review-2026-09-13-n11-bc329-three-profile-run-sheet.md) | dated review record | record | retained | — |
| [Exact-Head Review: BC329 Run-Set Verifier](docs/project/reviews/review-2026-09-13-n11-bc329-runset-verifier.md) | dated review record | record | retained | — |
| [BC329 Run-Set Verifier: Exact-Head Rereview](docs/project/reviews/review-2026-09-13-n11-bc329-runset-verifier-rereview.md) | dated review record | record | retained | — |
| [BC329 Run-Set Verifier: Independent Exact-Head R3 Review](docs/project/reviews/review-2026-09-13-n11-bc329-runset-verifier-r3-final.md) | dated review record | record | retained | — |
| [PR 156 Integrated Source and BC329 Run-Sheet Review](docs/project/reviews/review-2026-09-13-n11-bc329-integrated-run-sheet.md) | dated review record | record | retained | — |
| [PR 156 Run-Sheet Exact-Diff Rereview](docs/project/reviews/review-2026-09-13-n11-bc329-run-sheet-identity-refusal.md) | dated review record | record | retained | — |
| [PR 156 Run-Sheet Parent-Identity Final Rereview](docs/project/reviews/review-2026-09-13-n11-bc329-run-sheet-parent-final.md) | dated review record | record | retained | — |
| [PR 156 Run-Sheet Flowmark Final Rereview](docs/project/reviews/review-2026-09-13-n11-bc329-run-sheet-flowmark-final.md) | dated review record | record | retained | — |
| [PR156 Native Usage Delta Audit](docs/project/reviews/review-2026-09-13-pr156-usage-delta.md) | dated review record | record | retained | — |
| [Exact Review of the Repaired BC303 T1 Reader](docs/project/reviews/review-2026-09-13-n11-bc303-t1-reader-final-math.md) | dated review record | record | retained | — |
| [N11: Three Overnight Research Blocks After PR139](docs/project/specs/archive/plan-2026-09-10-n11-overnight-three-blocks.md) | implementation plan | record | superseded | [N11: Daytime Strategy Blocks and Parallel Explainer Update](docs/project/specs/archive/plan-2026-09-10-n11-daytime-strategy-and-explainer.md) |
| [Independent Review of the Unit-Parent Centre Bound](docs/project/reviews/review-2026-09-10-n11-parent-centre-independent-review.md) | dated review record | record | retained | — |
| [Independent Review of the Adopted Parent Adapter](docs/project/reviews/review-2026-09-10-n11-parent-adapter-admission.md) | dated review record | record | retained | — |
| [The Retained Point Obstruction in the Individual-Parent Domain](docs/project/reviews/review-2026-09-10-n11-parent-domain-translation.md) | dated review record | record | retained | — |
| [Independent Review of Translated Individual-Parent Realizability](docs/project/reviews/review-2026-09-10-n11-parent-realizability-independent.md) | dated review record | record | retained | — |
| [Independent Admission Review: BC326 Parent-Domain Runner](docs/project/reviews/review-2026-09-10-n11-parent-runner-independent.md) | dated review record | record | retained | — |
| [BC329: Preflight of the 2880-Step Threshold Packet](docs/project/reviews/review-2026-09-10-n11-bc329-packet-preflight.md) | dated review record | record | retained | — |
| [Fixed-Core Packet Calibration: Mathematical and Admission Review](docs/project/reviews/review-2026-09-12-n11-bc329-calibration-design.md) | dated review record | record | retained | — |
| [N11 Strategy Audit for the BC329 Closeout](docs/project/reviews/review-2026-09-12-n11-post-bc329-strategy-audit.md) | dated review record | record | retained | — |
| [Source-Distinct Review of the N11 Owner-Selection Report](docs/project/reviews/review-2026-09-12-n11-selection-routing-first-principles.md) | dated review record | record | retained | — |
| [Independent Review of the BC303 T2 Geometry Reduction](docs/project/reviews/review-2026-09-13-bc303-t2-geometry.md) | dated review record | record | retained | — |
| [Source-Distinct Review of the BC303 T2 Charge Bridge](docs/project/reviews/review-2026-09-13-bc303-t2-charge-bridge.md) | dated review record | record | retained | — |
| [BC303 T2 and H161: The Remaining Global Implication](docs/project/reviews/review-2026-09-13-bc303-t2-global-bridge.md) | dated review record | record | retained | — |
| [BC303 Floor-Normalized T2: Independent Mathematical Review](docs/project/reviews/review-2026-09-13-bc303-floor-normalized-t2-independent.md) | dated review record | record | retained | — |
| [BC303 H-162 Preregistration Mathematical Audit](docs/project/reviews/review-2026-09-13-bc303-h162-preregistration-math.md) | dated review record | record | retained | — |
| [BC303 Parent-Union Lemma: Independent Mathematical Review](docs/project/reviews/review-2026-09-13-bc303-parent-union-math.md) | dated review record | record | retained | — |
| [BC303 T2 Charge Reader: Independent Admission Review](docs/project/reviews/review-2026-09-13-bc303-t2-charge-reader-refusal.md) | dated review record | record | retained | — |
| [BC303 T2 Charge Reader: Independent Readmission](docs/project/reviews/review-2026-09-13-bc303-t2-charge-reader-readmission.md) | dated review record | record | retained | — |
| [H-160 T2 Reader: Integrated-Head Target-Free Admission](docs/project/reviews/review-2026-09-13-bc303-t2-integrated-head-admission.md) | dated review record | record | retained | — |
| [X-030 Final Publication Review at `147ceff6`](docs/project/reviews/review-2026-09-13-x030-publication.md) | dated review record | record | retained | — |
| [Strategic Review of the N11 Daytime Research Frontier](docs/project/reviews/review-2026-09-10-n11-strategy-frontier.md) | dated review record | record | retained | — |
| [N=11 Structural Normal Forms](docs/project/reviews/review-2026-09-10-n11-structural-normal-forms.md) | dated review record | record | retained | — |
| [Independent Review of the N=11 Structural Normal Form](docs/project/reviews/review-2026-09-10-n11-structural-normal-forms-independent.md) | dated review record | record | retained | — |
| [Readiness of the Weighted Five-Site Atom Direction](docs/project/reviews/review-2026-09-10-n11-weighted-five-site-atoms.md) | dated review record | record | retained | — |
| [Exact Threshold-Atom Orbit Admission](packing/cases/n11_fractional_certificate/threshold-atom-orbit-admission.md) | research synthesis | record | retained | — |
| [H157 and Conditional-Claim Review at ee98c4ba](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/h157-independent-review/review.md) | dated review record | record | retained | — |
| [Bounded Review of the H157 Corrections](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/h157-independent-review/correction-review.md) | dated review record | record | retained | — |
| [H-216 n=6 299/100 Freeze Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/h216-n6-299-100-receipt.md) | research synthesis | record | retained | — |
| [H-216 n=6 299/100 Sites2 Freeze Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/h216-n6-299-100-sites2-receipt.md) | research synthesis | record | retained | — |
| [n=12 3969/1000 Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n12-3969-1000-grid-receipt.md) | research synthesis | record | retained | — |
| [n=11 383/100 Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-383-100-grid-receipt.md) | research synthesis | record | retained | — |
| [n=11 383/100 Four-Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-383-100-grid4-receipt.md) | research synthesis | record | retained | — |
| [n=11 383/100 T-025-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-383-100-t025-seed-receipt.md) | research synthesis | record | retained | — |
| [n=11 191/50 Four-Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-191-50-grid4-receipt.md) | research synthesis | record | retained | — |
| [n=11 191/50 Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-191-50-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 191/50 T-025-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-191-50-t025-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 191/50 T-025-Seeded Auto-Plus-60 Window-Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-191-50-t025-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=11 191/50 T-026-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-191-50-t026-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 381/100 T-025-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-381-100-t025-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 77/20 T-025-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-77-20-t025-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 31/8 T-025-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-31-8-t025-auto60-receipt.md) | research synthesis | record | retained | — |
| [n=11 96/25 T-025-Seeded Auto-Plus-60 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n11-96-25-t025-auto60-receipt.md) | research synthesis | record | retained | — |
| [G4 n=11 31/8 Nine-Direction Threshold-Atom Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/g4-n11-31-8-net9/g4-n11-31-8-net9-receipt.md) | research synthesis | record | retained | — |
| [n=12 3969/1000 T-017-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n12-3969-1000-t017-seed-receipt.md) | research synthesis | record | retained | — |
| [n=12 3969/1000 T-017-Seeded Four-Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n12-3969-1000-t017-grid4-receipt.md) | research synthesis | record | retained | — |
| [n=12 397/100 T-017-Seeded Four-Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n12-397-100-t017-grid4-receipt.md) | research synthesis | record | retained | — |
| [n=18 467/100 Auto-Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-467-100-grid-receipt.md) | research synthesis | record | retained | — |
| [n=18 467/100 T-019-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-467-100-t019-seed-receipt.md) | research synthesis | record | retained | — |
| [n=18 117/25 T-019-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-117-25-t019-seed-receipt.md) | research synthesis | record | retained | — |
| [n=18 117/25 T-019-Seeded Window-Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-117-25-t019-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=18 117/25 T-027-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-117-25-t027-seed-receipt.md) | research synthesis | record | retained | — |
| [n=18 47/10 T-019-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-47-10-t019-seed-receipt.md) | research synthesis | record | retained | — |
| [n=18 469/100 T-019-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n18-469-100-t019-seed-receipt.md) | research synthesis | record | retained | — |
| [M3 T-018 Selftest Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/m3-t018-selftest/README.md) | research synthesis | record | retained | — |
| [M3 T-018 9-Direction Search Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/m3-t018-net8/README.md) | research synthesis | record | retained | — |
| [M3 T-018 Selftest After Span-Sweep Encoding](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/m3-t018-selftest-span/README.md) | research synthesis | record | retained | — |
| [n=17 23/5 Grid Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n17-23-5-grid-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n17-23-5-t019-seed-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Window-Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n17-23-5-t019-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Window-6 Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n17-23-5-t019-windows6-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Window-7 Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n17-23-5-t019-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=19 97/20 T-020-Seeded Window-6 Lattice Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/n19-97-20-t020-windows6-receipt.md) | research synthesis | record | retained | — |
| [G4 n=11 191/50 Nine-Direction Threshold-Atom Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/g4-n11-191-50-net9/g4-n11-191-50-net9-receipt.md) | research synthesis | record | retained | — |
| [Exp-161 Blocks 5–7 Command](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/exp-161-block57-command.md) | research synthesis | record | retained | — |
| [Second-Wave Nagamochi-Only Floors](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/second-wave-nagamochi-triage.md) | research synthesis | record | retained | — |
| [Leftover First-Wave Sides](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/leftover-side-ranking.md) | research synthesis | record | retained | — |
| [Session-141 Ranked Covering Queue](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/ranked-queue.md) | research synthesis | record | retained | — |
| [n=18 1871/400 T-028-Seeded Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n18-1871-400-t028-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=18 4679/1000 T-029-Seeded Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n18-4679-1000-t029-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=20 971/200 T-021 Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n20-971-200-t021-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=20 243/50 T-021 Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n20-243-50-t021-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=32 29/5 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n32-29-5-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=31 57/10 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n31-57-10-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=30 559/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n30-559-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=26 513/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n26-513-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [Session-141 Block 4 W5: `think-g4n9` hosted walls](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/w5-think-g4n9-hosted-walls.md) | research synthesis | record | retained | — |
| [n=27 525/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n27-525-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=29 548/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n29-548-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=45 684/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n45-684-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=44 675/100 Seedless Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n44-675-100-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=19 481/100 T-020 Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n19-481-100-t020-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=12 793/200 T-017 Auto Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n12-793-200-t017-auto-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=12 397/100 T-017 Auto Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n12-397-100-t017-auto-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=19 241/50 T-020 Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n19-241-50-t020-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=12 793/200 T-017 Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-039/n12-793-200-t017-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [Bentz 2016 Replay and One-Spare Inventory Receipt (exp-216, exp-217)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/bentz2016-one-spare-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Ceiling-Family Receipt (exp-213)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-213-n17-23-5-receipt.md) | research synthesis | record | retained | — |
| [Exp-214 n=13 399/100 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-214-n13-399-100-receipt.md) | research synthesis | record | retained | — |
| [Exp-215 n=26 53/10 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-215-n26-53-10-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Ceiling-Family Receipt (exp-218)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-218-n17-23-5-receipt.md) | research synthesis | record | retained | — |
| [H-230 Gap-g Wedge Derivation (Session 148, chunk 5)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/h230-gap-wedge-derivation.md) | research synthesis | record | retained | — |
| [H-232 Ring-Centre Derivation (Session 148, chunk 5)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/h232-ring-centre-derivation.md) | research synthesis | record | retained | — |
| [H-232 Ring-Centre Review (Session 148, chunk 5)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/h232-ring-centre-review.md) | research synthesis | record | retained | — |
| [Exp-220 n=11 96/25 Class Re-Freeze Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-220-n11-96-25-class-receipt.md) | research synthesis | record | retained | — |
| [H-222 Registration Review of exp-219 (Session 146, chunk 3)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/h222-registration-review.md) | research synthesis | record | retained | — |
| [n=11 96/25 Corner-Clipped Covering Receipt (exp-219)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-040/exp-219-n11-96-25-clip-receipt.md) | research synthesis | record | retained | — |
| [Bootstrap Receipt: a Fresh Clone Cannot Run the Research Loop (BC-368)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/bootstrap-receipt.md) | research synthesis | record | retained | — |
| [BC-378 / H-240 receipt: n=21, L = 122/25, B = 9977/10000](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-042/exp-229-n21-122-25-receipt.md) | research synthesis | record | retained | — |
| [Deep-Gate Wall Clock Receipt (W5 efficiency block, `think-zmos`)](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/deep-gate-wall-clock-receipt.md) | research synthesis | record | retained | — |
| [Exp-221 n=17 Kleddamag Measure, Read Unrestricted](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-221-n17-kleddamag-unrestricted-receipt.md) | research synthesis | record | retained | — |
| [Exp-222 Re-pricing the n=17 Kleddamag Measure on Its Own Catalogue](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-222-n17-repricing-receipt.md) | research synthesis | record | retained | — |
| [Exp-223 The Grid Escape at n = 12, 20, 21](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-223-grid-escape/exp-223-grid-escape-receipt.md) | research synthesis | record | retained | — |
| [Exp-224 n=19 at Four Times the Budget](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-224-n19-10x/exp-224-n19-10x-receipt.md) | research synthesis | record | retained | — |
| [Exp-225 n=27, n=28 and n=29 at 548/100 by Re-Bumping the n=29 Atoms](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-225-n27-n28-548-100-rebump-receipt.md) | research synthesis | record | retained | — |
| [Exp-226 The `n = 11` Threshold Atoms at the 2880-Step Net](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-041/exp-226-n11-net2880-receipt.md) | research synthesis | record | retained | — |
| [Handoff: the Low-`n` Review, the Efficiency Block, and the 2880 Rung, 22 September 2026](docs/project/handoffs/handoff-2026-09-22-low-n-review-and-the-2880-rung.md) | dated handoff record | record | retained | — |
| [n=20 973/200 T-021-Seeded Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n20-973-200-t021-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=20 973/200 T-021-Seeded Four-Grid Window-7 2400 s Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n20-973-200-t021-grid4-windows7-2400-receipt.md) | research synthesis | record | retained | — |
| [n=21 97/20 T-021-Seeded Auto Window-6 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n21-97-20-t021-auto-windows6-receipt.md) | research synthesis | record | retained | — |
| [n=12 397/100 T-017-Seeded Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n12-397-100-t017-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=17 23/5 T-019-Seeded Four-Grid Window-8 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n17-23-5-t019-grid4-windows8-receipt.md) | research synthesis | record | retained | — |
| [n=19 481/100 T-020-Seeded Auto Window-6 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n19-481-100-t020-auto-windows6-receipt.md) | research synthesis | record | retained | — |
| [n=19 241/50 T-020-Seeded Auto Window-6 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n19-241-50-t020-auto-windows6-receipt.md) | research synthesis | record | retained | — |
| [n=17 461/100 T-019-Seeded Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n17-461-100-t019-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [n=20 971/200 T-021-Seeded Auto Window-6 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n20-971-200-t021-auto-windows6-receipt.md) | research synthesis | record | retained | — |
| [n=12 3969/1000 T-017-Seeded Four-Grid Window-7 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n12-3969-1000-t017-grid4-windows7-receipt.md) | research synthesis | record | retained | — |
| [n=18 187/40 T-027-Seeded Auto Window-5 Covering Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-038/n18-4675-1000-t027-auto-windows5-receipt.md) | research synthesis | record | retained | — |
| [M3 T-018 9-Direction Search After Span-Sweep Encoding](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/m3-t018-net8-span/README.md) | research synthesis | record | retained | — |
| [G4 n=11 191/50 Seventeen-Direction Threshold-Atom Receipt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-037/g4-n11-191-50-net17/g4-n11-191-50-net17-receipt.md) | research synthesis | record | retained | — |
| [Unit-Parent Centre Restriction: Author-Lane Proof Check](docs/project/reviews/review-2026-09-10-n11-parent-centre-author-check.md) | dated review record | record | retained | — |
| [N11 Research: Definitions, Findings, and the Inference Chain](docs/project/research/research-2026-09-09-n11-evidence-and-inference.md) | research synthesis | record | retained | — |
| [Inference Audit: Owner Geometry and Fixed-D Continuation](docs/project/research/research-2026-09-09-n11-inference-audit.md) | research synthesis | record | retained | — |
| [Review of the First-Principles N11 Account](docs/project/reviews/review-2026-09-09-n11-evidence-interpretation.md) | dated review record | record | retained | — |
| [After the Direct Sixth-Site Decision](packing/cases/n11_five_dot_cover/after-direct-family-decision.md) | research synthesis | record | retained | — |
| [Necessary Unit-Parent Centre Restrictions](packing/cases/n11_five_dot_cover/unit-parent-centre-contract.md) | research synthesis | record | retained | — |
| [Fixed Two-Attainer Obstruction: Source Admission](packing/cases/n11_five_dot_cover/two-attainer-source-admission.md) | dated review record | record | retained | — |
| [PR145: Frozen Checkpoint Evidence](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-033/pr145-checkpoint/README.md) | research synthesis | record | retained | — |
| [Direct Sixth-Site Feasibility: Source Admission](packing/cases/n11_five_dot_cover/direct-sixth-site-source-admission.md) | dated review record | record | retained | — |
| [Direct Sixth-Site Feasibility Versus a Bounded Candidate Loop](packing/cases/n11_five_dot_cover/direct-sixth-site-contract.md) | dated review record | record | retained | — |
| [Two-Escape Sixth-Site Screen: Source Admission](packing/cases/n11_five_dot_cover/sixth-site-screen-source-admission.md) | dated review record | record | retained | — |
| [Sixth-Site Feasibility and a Bounded Exact Cutting Loop](packing/cases/n11_five_dot_cover/sixth-site-cutting-contract.md) | dated review record | record | retained | — |
| [Fixed Six-Dot Cover: Source Admission](packing/cases/n11_five_dot_cover/six-dot-source-admission.md) | dated review record | record | retained | — |
| [If the Fixed Six-Dot Test Refutes](packing/cases/n11_five_dot_cover/after-six-dot-refutation-strategy.md) | dated review record | record | retained | — |
| [After exp150: Fixed Six-Dot Cover Contract](packing/cases/n11_five_dot_cover/after-exp150-decision-contract.md) | dated review record | record | retained | — |
| [Saved-Escape Owner Compatibility: Source Admission](packing/cases/n11_five_dot_cover/owner-compatibility-source-admission.md) | dated review record | record | retained | — |
| [Saved-Escape Owner Compatibility: Mathematical Admission Contract](packing/cases/n11_five_dot_cover/owner-compatibility-contract.md) | dated review record | record | retained | — |
| [After exp148: Transport the Witnesses, Then Remove Repeated Preparation](packing/cases/n11_five_dot_cover/after-exp148-strategy.md) | research synthesis | record | retained | — |
| [After exp149: Test the Escape in the Snapped-Core Model](packing/cases/n11_five_dot_cover/after-exp149-strategy.md) | research synthesis | record | retained | — |
| [Selected-Cover Adapter: Source Admission](packing/cases/n11_five_dot_cover/selected-cover-source-admission.md) | dated review record | record | retained | — |
| [Fixed-Pattern Adapter: Source Admission](packing/cases/n11_five_dot_cover/fixed-pattern-source-admission.md) | dated review record | record | retained | — |
| [BC318 Adapter: Mathematical Source Admission](packing/cases/n11_five_dot_cover/wall-containment-source-admission.md) | dated review record | record | retained | — |
| [Math Startup and Layout Stability](packing/benchmarks/math-startup/README.md) | component scope and use | supporting | maintained | — |
| [Math Startup Ideas](packing/benchmarks/math-startup/ideas.md) | implementation plan | supporting | maintained | — |
| [Math Startup Ledger](packing/benchmarks/math-startup/ledger.md) | generated status view | generated | generated | — |
| [Measure-Verifier Performance Campaign](packing/benchmarks/measure-verifier/README.md) | component scope and use | supporting | maintained | — |
| [Idea Board: Measure-Verifier Performance](packing/benchmarks/measure-verifier/ideas.md) | implementation plan | supporting | maintained | — |
| [Edge Classification Removes Most Edge-Length Enclosures](packing/benchmarks/measure-verifier/hypotheses/H-001-edge-classification.md) | implementation plan | supporting | maintained | — |
| [Cheaper Exact Admission Halves a Short Run’s Instructions](packing/benchmarks/measure-verifier/hypotheses/H-002-cheap-admission.md) | implementation plan | supporting | maintained | — |
| [Merged Density Jumps Tighten the Derivative Enclosure](packing/benchmarks/measure-verifier/hypotheses/H-003-merged-jump-segments.md) | implementation plan | supporting | maintained | — |
| [Bounding the First Leg’s Derivative on Its Segment Cuts Nodes](packing/benchmarks/measure-verifier/hypotheses/H-004-path-specific-gradient.md) | implementation plan | supporting | maintained | — |
| [One A-Priori Error Budget Beats Per-Operation Directed Rounding](packing/benchmarks/measure-verifier/hypotheses/H-005-error-budget-arithmetic.md) | implementation plan | supporting | maintained | — |
| [Inheriting the Parent’s Derivative Bound](packing/benchmarks/measure-verifier/hypotheses/H-006-inherited-derivative-bound.md) | implementation plan | supporting | maintained | — |
| [Branch-Free Directed Rounding](packing/benchmarks/measure-verifier/hypotheses/H-007-branch-free-directed-steps.md) | implementation plan | supporting | maintained | — |
| [Baseline: v0 Beside verify.cpp](packing/benchmarks/measure-verifier/experiments/exp-001-baseline-v0-against-verify-cpp.md) | research synthesis | record | retained | — |
| [H-001: Edge Classification](packing/benchmarks/measure-verifier/experiments/exp-002-h001-edge-classification.md) | research synthesis | record | retained | — |
| [H-006: Inherited Derivative Bounds](packing/benchmarks/measure-verifier/experiments/exp-003-h006-inherited-derivative-bound.md) | research synthesis | record | retained | — |
| [H-002: Cheaper Exact Admission](packing/benchmarks/measure-verifier/experiments/exp-004-h002-cheap-admission.md) | research synthesis | record | retained | — |
| [H-007: Branch-Free Directed Steps](packing/benchmarks/measure-verifier/experiments/exp-005-h007-branch-free-directed-steps.md) | research synthesis | record | retained | — |
| [Soundness of sqverify-fast](packing/sqverify_fast/SOUNDNESS.md) | component scope and use | definitive | maintained | — |
| [sqverify-fast](packing/sqverify_fast/README.md) | component scope and use | supporting | maintained | — |
| [n17bb-native](packing/n17bb_native/README.md) | component scope and use | supporting | maintained | — |
| [n17_kernel_verifier: an independent Rust verifier of n = 17 kernel certificates](packing/n17_kernel_verify/README.md) | component scope and use | supporting | maintained | — |
| [Provenance of `n17_kernel_verifier/`](packing/n17_kernel_verify/provenance.md) | component scope and use | supporting | maintained | — |
| [Tests](packing/n17_kernel_verify/testing.md) | component scope and use | supporting | maintained | — |
| [Native n17 Branch-and-Bound Benchmark](packing/benchmarks/n17-bb-native/README.md) | component scope and use | supporting | maintained | — |
| [Milestone A Census](packing/benchmarks/measure-verifier/census/README.md) | generated status view | generated | generated | — |
| [Milestone B Census](packing/benchmarks/measure-verifier/census-mixed/README.md) | generated status view | generated | generated | — |
| [Accepted Mac Checkpoints: n68, n84 and n85](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-lower-bounds-2026-10-16/README.md) | source retention and archive policy | record | retained | — |
| [T-233’s Fine-Net Censuses: Four #446 Certificates](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-lower-bounds-446-release-2026-10-08/README.md) | source retention and archive policy | record | retained | — |
| [T-142’s and T-143’s Fine-Net Censuses: n28 and n30](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-n28-n30-2026-10-10/README.md) | source retention and archive policy | record | retained | — |
| [The n31 Fine-Net Census: mixed_n31_L59775](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-n31-2026-10-11/README.md) | source retention and archive policy | record | retained | — |
| [The n37 and n39 Fine-Net Censuses](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-n37-n39-n44-2026-10-13/README.md) | source retention and archive policy | record | retained | — |
| [T-132’s Fine-Net Census: `mixed_n29_L582`](packing/benchmarks/measure-verifier/census-mixed/wand125-fine-net-n29-2026-10-10/README.md) | source retention and archive policy | record | retained | — |
| [The n94 Dilation Census: mixed_n94_L9965](packing/benchmarks/measure-verifier/census-mixed/ozden-s94-lower-bound-2026-11-03/README.md) | source retention and archive policy | record | retained | — |
| [The n94 Second Dilation Census: mixed_n94_L9972](packing/benchmarks/measure-verifier/census-mixed/ozden-s94-lower-bound-9972-2026-11-05/README.md) | source retention and archive policy | record | retained | — |
| [Census Summary](packing/benchmarks/measure-verifier/census-summary.md) | generated status view | generated | generated | — |
| [Whole `rect_n32_L595`: c2 Against verify.cpp](packing/benchmarks/measure-verifier/experiments/exp-006-whole-certificate-n32.md) | research synthesis | record | retained | — |
| [H-005: One Error Budget per Edge](packing/benchmarks/measure-verifier/experiments/exp-007-h005-error-budget.md) | research synthesis | record | retained | — |
| [H-008: Skipping Hopeless Boxes’ Own Enclosures](packing/benchmarks/measure-verifier/experiments/exp-008-h008-skip-hopeless-own-gradient.md) | research synthesis | record | retained | — |
| [Skipping the Own Derivative Enclosure on Hopeless Boxes](packing/benchmarks/measure-verifier/hypotheses/H-008-skip-hopeless-own-gradient.md) | implementation plan | supporting | maintained | — |
| [Lazy First-Leg Enclosures](packing/benchmarks/measure-verifier/hypotheses/H-009-lazy-first-leg-enclosures.md) | implementation plan | supporting | maintained | — |
| [H-004: First-Leg Enclosures on Every Box](packing/benchmarks/measure-verifier/experiments/exp-009-h004-path-specific-gradient.md) | research synthesis | record | retained | — |
| [H-009: Lazy First-Leg Enclosures](packing/benchmarks/measure-verifier/experiments/exp-010-h009-lazy-first-leg-enclosures.md) | research synthesis | record | retained | — |
| [c2 Beside verify.cpp, Single Directions](packing/benchmarks/measure-verifier/experiments/exp-011-c2-cells-against-verify-cpp.md) | research synthesis | record | retained | — |
| [H-010: Reciprocal Node Placement](packing/benchmarks/measure-verifier/experiments/exp-012-h010-reciprocal-node-placement.md) | research synthesis | record | retained | — |
| [Reciprocals for Node Placement](packing/benchmarks/measure-verifier/hypotheses/H-010-reciprocal-node-placement.md) | implementation plan | supporting | maintained | — |
| [Starting at the Low Side of a Sign-Definite Axis](packing/benchmarks/measure-verifier/hypotheses/H-011-sign-definite-side-start.md) | implementation plan | supporting | maintained | — |
| [Fused First-Leg Enclosures](packing/benchmarks/measure-verifier/hypotheses/H-012-fused-first-leg-enclosures.md) | implementation plan | supporting | maintained | — |
| [H-011: Sign-Definite Side Starts](packing/benchmarks/measure-verifier/experiments/exp-013-h011-sign-definite-side-start.md) | research synthesis | record | retained | — |
| [The Release Audit’s Price](packing/benchmarks/measure-verifier/experiments/exp-014-release-audit-cost.md) | research synthesis | record | retained | — |
| [Milestone B’s Price on Rectangle Certificates](packing/benchmarks/measure-verifier/experiments/exp-015-milestone-b-cost.md) | research synthesis | record | retained | — |
| [H-012: Fused First-Leg Enclosures](packing/benchmarks/measure-verifier/experiments/exp-016-h012-fused-first-leg-enclosures.md) | research synthesis | record | retained | — |
| [The Price of a Fatal NaN](packing/benchmarks/measure-verifier/experiments/exp-017-nan-fatal-cost.md) | research synthesis | record | retained | — |
| [Independence Record for sqverify-fast](packing/sqverify_fast/INDEPENDENCE.md) | research synthesis | record | maintained | — |
| [PR 127 Integration Checkpoint Evidence](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/pr127-checkpoint/README.md) | research synthesis | record | retained | — |
| [Correction: the stacking capacity bound in lane X3’s box sweep is false](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-x3-box-sweep-capacity-correction.md) | dated review record | record | retained | — |
| [Agenda 034, lane A6: structural site placement at L = 153/40, and the certificate that closes the site side](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a6-structural-sites-and-the-depth-one-certificate.md) | research synthesis | record | retained | — |
| [Agenda 034, lane X4: sixteen sectors retain six neutral subclasses](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-x4-sixteen-sectors-and-the-refinement-limit.md) | research synthesis | record | retained | — |
| [Agenda 034, lane T: what the certificate language can and cannot do past 3.82](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-t-theory-cuts-and-routes.md) | research synthesis | record | retained | — |
| [Agenda 034, ceiling reader: an independent exact decision of the 191/50 ceiling family](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/ceiling-reader-191-50.md) | research synthesis | record | retained | — |
| [Agenda 034: reconciliation against the in-flight upstream branches, 2026-09-09](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/reconciliation-upstream-2026-09-09.md) | dated review record | record | retained | — |
| [Agenda 034: reconciliation against PR 142, and why PR 145 was left out, 2026-09-09](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/reconciliation-upstream-142-2026-09-09.md) | dated review record | record | retained | — |
| [Agenda 034, lane E: fixed-site row completion at 61/16 and the 3.82 cutting loop](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-e-lp-runs-61-16-and-191-50.md) | research synthesis | record | retained | — |
| [Agenda 034, lane M0: the exact fixed-support optimum of the 3.82 fractional packing](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-m0-fixed-support-polish-191-50.md) | research synthesis | record | retained | — |
| [Agenda 034, lane A: net refinement, frozen-measure expansion, and the shrink tax on the frozen T-018 atoms](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a-net-refinement-and-shrink-tax.md) | research synthesis | record | retained | — |
| [Agenda 034, lane B: threshold atoms at 191/50](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-b-threshold-atoms-at-191-50.md) | research synthesis | record | retained | — |
| [Agenda 034, lane T2: the cap of the threshold method and the next cut families](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-t2-cap-and-next-cuts.md) | research synthesis | record | retained | — |
| [Agenda 034, lane T2: the plateau reader, exact feasibility of a point dual for the rank-one cut families](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-t2-plateau-reader.md) | research synthesis | record | retained | — |
| [Agenda 034, lane A2: the frozen threshold certificate on finer direction nets](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a2-threshold-certificate-on-finer-nets.md) | research synthesis | record | retained | — |
| [Agenda 034, lane A3: the threshold loop at 383/100, and where it plateaus](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a3-threshold-loop-at-383-100.md) | research synthesis | record | retained | — |
| [Agenda 034, lane X1: corner conditioning is exactly mass-neutral](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-x1-corner-conditioning-is-mass-neutral.md) | research synthesis | record | retained | — |
| [Agenda 034, lane X2: what the single-corner conditional argument already has](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-x2-owner-instrument-survey.md) | research synthesis | record | retained | — |
| [Agenda 034, lane X3: containment atoms on the plateau families, two negatives](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-x3-containment-atoms-do-not-cut.md) | research synthesis | record | retained | — |
| [Agenda 034, lane A4: separating the 1/25-integral dual at 153/40, K4, K5 and K6 with the depth gate bypassed](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a4-separating-the-plateau-dual-at-153-40.md) | research synthesis | record | retained | — |
| [Agenda 034, lane A5: the fixed-support maximum under the atom classes, and how far it is from a cap](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-034/lane-a5-the-fixed-support-maximum-under-the-atom-classes.md) | research synthesis | record | retained | — |
| [PR 127: Research Handoff Review](docs/project/reviews/review-2026-09-08-pr127-research-readiness.md) | dated review record | record | retained | — |
| [Adversarial Review of the Threshold-Certificate Theorem and the 191/50 Candidate](docs/project/reviews/review-2026-09-09-threshold-certificate-theorem.md) | dated review record | record | retained | — |
| [Adversarial Review of the T-025 and T-026 Verifiable Claims](docs/project/reviews/review-2026-09-10-t025-t026-verifiable-claims.md) | dated review record | record | retained | — |
| [Preserved Explainer PDF Comparison: A Page-15 Baseline Shift](docs/project/reviews/review-2026-09-13-explainer-pdf-comparison.md) | dated review record | record | retained | — |
| [Contributed Research Note: Extending the Lower Bound for Eleven Squares](docs/project/reviews/review-2026-09-08-extending-s11-lower-bound-note.md) | dated review record | record | retained | — |
| [Research Throughput and Time-Box Review](docs/project/reviews/review-2026-09-07-research-throughput-and-timeboxes.md) | dated review record | record | retained | — |
| [n = 26: Best-Known Upper-Bound Search](docs/project/research/research-2026-09-07-n26-best-known-audit.md) | research synthesis | supporting | maintained | — |
| [MacIver’s Square-Packing Papers: Source and Method Review](docs/project/reviews/review-2026-09-07-maciver-square-packing.md) | dated review record | record | retained | — |
| [Stromquist’s Twenty-Six-Square Packing](docs/project/research/research-2026-09-07-stromquist-n26-verification.md) | research synthesis | supporting | maintained | — |
| [Stromquist’s `n = 26` Packing: Directions and a Restricted-Family Obstruction](docs/project/reviews/review-2026-09-07-stromquist-n26-directions.md) | dated review record | record | retained | — |
| [Research Strategy and Upstream Reconciliation, September 7](docs/project/reviews/review-2026-09-07-upstream-research-reconciliation.md) | dated review record | record | retained | — |
| [BC-282: Residual Skeleton and a Proposed Translation Fence](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-282-residual-skeleton-design.md) | research synthesis | record | retained | — |
| [BC-282: Independent Skeleton-Design Admission](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-282-residual-skeleton-admission.md) | dated review record | record | retained | — |
| [BC-282: Independent Residual-Domain Inventory](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-282-residual-domain-inventory.md) | dated review record | record | retained | — |
| [BC-282: Inherited Premise Inventory](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-282-inherited-premise-inventory.md) | dated review record | record | retained | — |
| [BC-281: Independent Audit of the Partial Full-Angle Results](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-281-full-angle-independent-review.md) | dated review record | record | retained | — |
| [BC-281: Author’s Partial Full-Angle Exclusion](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-281-full-angle-author.md) | research synthesis | record | retained | — |
| [BC-281: Independent Full-Angle Adversarial Analysis](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-281-full-angle-adversary.md) | research synthesis | record | retained | — |
| [BC-281: Independent Native Protocol and Control Admission](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-281-full-angle-protocol-review.md) | dated review record | record | retained | — |
| [BC-279: Independent Audit of the Two Six-Core Results](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-independent-review.md) | dated review record | record | retained | — |
| [BC-280: Independent Admission of the Full-Angle Release Domain](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-280-full-angle-domain-review.md) | dated review record | record | retained | — |
| [BC-281: Complete Physical-Angle Release Determination](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-281-full-angle-release-protocol.md) | implementation plan | record | retained | — |
| [BC-279: Author Result and Exact Six-Core Control](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-author.md) | research synthesis | record | retained | — |
| [BC-279 Adversary: Six Exact Wall Cores; the Seven-Core Question Remains Open](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-adversary.md) | research synthesis | record | retained | — |
| [BC-280: Full-Angle Signed-Release Domain](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-280-full-angle-release-domain.md) | implementation plan | record | retained | — |
| [BC-278: Boundary-Band Author Result](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-278-boundary-band-author.md) | research synthesis | record | retained | — |
| [Midpoint Allocation: Wall Information Before Further Angle Expansion](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/midpoint-allocation.md) | implementation plan | record | retained | — |
| [BC-279: Maximal Wall-Core Protocol](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-protocol.md) | implementation plan | record | retained | — |
| [BC-279: Independent Mathematical Admission of the Wall Core](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-mathematical-review.md) | dated review record | record | retained | — |
| [BC-279: Independent Wall-Core Predicate and Control Admission](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-279-wall-core-control-review.md) | dated review record | record | retained | — |
| [BC-278: An Exact Obstruction to the Octagon Capacity Method](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-278-boundary-band-adversary.md) | research synthesis | record | retained | — |
| [BC-278: Independent Audit of the Boundary-Band Results](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-278-boundary-band-independent-review.md) | dated review record | record | retained | — |
| [BC-277: Independent Boundary-Band Admission Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-277-boundary-band-domain-review.md) | dated review record | record | retained | — |
| [BC-278: Prospective Boundary-Band Extension Determination](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-278-boundary-band-protocol.md) | implementation plan | record | retained | — |
| [BC-277: A Closed Boundary-Band Compatibility Domain](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-277-boundary-band-domain-design.md) | research synthesis | record | retained | — |
| [BC-271: Comparator Design and the Next Scope Decision](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-271-comparator-design-assessment.md) | implementation plan | record | retained | — |
| [BC-276: Independent Acceptance of the Negative-Slide Exclusion](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-276-negative-slide-independent-review.md) | dated review record | record | retained | — |
| [BC-270: A Parent Compatibility Restriction From the Other Seven Squares](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-270-parent-compatibility-design.md) | research synthesis | record | retained | — |
| [BC-270: Independent Review of the Parent Compatibility Fence](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-270-parent-compatibility-review.md) | dated review record | record | retained | — |
| [BC-276: Negative-Slide Author’s Analytical Exclusion](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-276-negative-slide-author.md) | research synthesis | record | retained | — |
| [BC-276: Independent Negative-Slide Adversary](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-276-negative-slide-adversary.md) | research synthesis | record | retained | — |
| [BC-276: Negative-Slide Domain Preflight](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-276-negative-slide-domain-review.md) | dated review record | record | retained | — |
| [BC-275: First Checkpoint Allocation](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-275-first-checkpoint-allocation.md) | implementation plan | record | retained | — |
| [BC-276: Prospective Negative-Slide Determination](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-276-negative-slide-protocol.md) | implementation plan | record | retained | — |
| [BC-273: Analytical Attempt on the Frozen Middle-Angle Domain](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-analytic-author.md) | research synthesis | record | retained | — |
| [BC-273 — Independent Analytical Adversary](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-analytic-adversary.md) | research synthesis | record | retained | — |
| [BC-273: Independent Acceptance of the Analytical Release Exclusion](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-analytic-independent-review.md) | dated review record | record | retained | — |
| [BC-273: Independent Cap and Scope Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-cap-scope-review.md) | dated review record | record | retained | — |
| [BC-273: Prospective Analytical Release Attempt](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-analytic-release-protocol.md) | implementation plan | record | retained | — |
| [BC-261: Independent Review of the Uniform Leaf Producer](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-261-uniform-leaf-review.md) | dated review record | record | retained | — |
| [BC-273: Independent Review of the Segment 9–10 Release Domain](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-release-domain-independent-review.md) | dated review record | record | retained | — |
| [BC-270 — Capacity Comparison Design and Exact Domain Obstruction](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-270-capacity-comparison-design.md) | research synthesis | record | retained | — |
| [BC-273: A Closed Domain for Releasing Segment 9–10](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-273-release-domain-design.md) | research synthesis | record | retained | — |
| [BC-260 Direct Hybrid Contracts](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-028/bc-260-direct-hybrid-contracts.md) | dated review record | record | retained | — |
| [Stromquist’s 1984 Memos and Systematic Dots Proofs](docs/project/research/research-2026-09-07-stromquist-memos-and-helper-arguments.md) | research synthesis | supporting | maintained | — |
| [Review: Incorporating Stromquist’s Memos and Helper Arguments](docs/project/reviews/review-2026-09-07-stromquist-incorporation.md) | dated review record | record | retained | — |
| [Stromquist’s Helper Arguments and Conditional Dots Certificates](docs/project/reviews/review-2026-09-07-stromquist-helper-arguments.md) | dated review record | supporting | maintained | — |
| [Five-Dot Obstruction for the Six-Square Problem](docs/project/reviews/review-2026-09-07-n6-pure-dots-obstruction.md) | dated review record | record | retained | — |
| [An Explicit Five-Point Piercing Obstruction Near Side Three](docs/project/reviews/review-2026-09-07-n6-quantitative-piercing-bound.md) | dated review record | record | retained | — |
| [Stromquist’s Segment Helper: An Independent Derivation](docs/project/reviews/review-2026-09-07-stromquist-segment-helper.md) | dated review record | record | retained | — |
| [Strategic Mathematical Review: Hybrid Exclusion and Few-Angle Structure at n = 11](docs/project/reviews/review-2026-09-07-n11-hybrid-strategy.md) | dated review record | supporting | maintained | — |
| [Review: Credit-Line Review of the Generated Atlas Records 101–324](docs/project/reviews/review-2026-09-07-atlas-101-324-credit-lines.md) | dated review record | record | retained | — |
| [Validation Efficiency Implementation Review](docs/project/reviews/review-2026-09-06-validation-efficiency-implementation.md) | dated review record | record | retained | — |
| [Validation Efficiency Ideas](packing/benchmarks/validation-efficiency/ideas.md) | implementation plan | supporting | maintained | — |
| [Reuse Float Midpoint-to-Cell Lookup](packing/benchmarks/validation-efficiency/experiments/VE-001-float-oracle.md) | research synthesis | record | retained | — |
| [Reuse Bridge Row Inventory](packing/benchmarks/validation-efficiency/experiments/VE-002-bridge.md) | research synthesis | record | retained | — |
| [Start Exact Verification Earlier](packing/benchmarks/validation-efficiency/experiments/VE-003-checks-start-order.md) | research synthesis | record | retained | — |
| [Start Exact Verification Earlier: Corrected Setup](packing/benchmarks/validation-efficiency/experiments/VE-004-checks-start-order.md) | research synthesis | record | retained | — |
| [Parse the Branch-Cost Corpus Once](packing/benchmarks/validation-efficiency/experiments/VE-005-rollup-corpus-snapshot.md) | research synthesis | record | retained | — |
| [Validation Efficiency Campaign](packing/benchmarks/validation-efficiency/README.md) | component scope and use | supporting | maintained | — |
| [Validation Efficiency Results](packing/benchmarks/validation-efficiency/report.md) | generated status view | generated | generated | — |
| [Gate Cost at the Widened Corpus](packing/benchmarks/gate-cost-at-324/README.md) | research synthesis | record | retained | — |
| [Exhaustive Checkpoint Exploration](docs/project/reviews/review-2026-09-06-validation-exhaustive-cost.md) | dated review record | record | retained | — |
| [Slow-lane and mutation-control inspection](docs/project/reviews/review-2026-09-06-validation-slow-and-controls-cost.md) | dated review record | record | retained | — |
| [Proposal: Testing and CI Performance Guidance](docs/project/reviews/review-2026-09-06-tbd-testing-and-ci-performance-proposal.md) | dated review record | record | retained | — |
| [The Squares Project](README.md) | reader orientation | definitive | maintained | — |
| [Synopsis: The `s(n)` Program](SYNOPSIS.md) | current technical state and terminology | definitive | maintained | — |
| [Tutorial: Square Packing from First Principles](TUTORIAL.md) | first-principles tutorial | supporting | maintained | — |
| [Advanced Tutorial: Square Packing, Search, and Proof](TUTORIAL-ADVANCED.md) | first-principles tutorial | supporting | maintained | — |
| [Feature: Basic and Advanced Square-Packing Tutorials](docs/project/specs/active/plan-2026-10-14-basic-and-advanced-tutorials.md) | implementation plan | current | transient | — |
| [Feature: Predictable CI Feedback and Measured Checkpoints](docs/project/specs/active/plan-2026-10-14-ci-iteration-cost.md) | implementation plan | current | transient | — |
| [Plan and Audit: Verification of Reported Formal Proofs](docs/project/specs/active/plan-2026-10-15-formal-proof-verification-rubric.md) | implementation plan | current | transient | — |
| [Editorial Review: The Basic and Advanced Square-Packing Tutorials](docs/project/reviews/review-2026-10-14-tutorial-split-editorial.md) | dated review record | record | retained | — |
| [Packing Atlas](packing/atlas/README.md) | component scope and use | supporting | maintained | — |
| [Enumerated Contact-Scaffold Atlas](packing/atlas/enumerated/README.md) | component scope and use | supporting | maintained | — |
| [Known-Best Packing Atlas, `n = 1..324`](packing/atlas/known-best/README.md) | component scope and use | supporting | maintained | — |
| [Composite figure playbook](packing/atlas/known-best/figure-playbook.md) | component scope and use | supporting | maintained | — |
| [Design System](packing/devtools/templates/paper-design.md) | component scope and use | supporting | maintained | — |
| [Prospective Packing Atlas, `n = 101..324`](packing/atlas/prospective/README.md) | component scope and use | supporting | maintained | — |
| [Deterministic SVG Gallery](packing/atlas/rendering/README.md) | component scope and use | supporting | maintained | — |
| [Conventions for `packing/`](conventions.md) | artifact and naming conventions | definitive | maintained | — |
| [Epistemics](epistemics.md) | whole-result evidence classifications | definitive | maintained | — |
| [Regularization Policy](docs/project/policies/regularization-policy.md) | component scope and use | definitive | maintained | — |
| [Regularization Process](docs/project/guides/regularization-process.md) | component scope and use | supporting | maintained | — |
| [Operating Rules](operating-rules.md) | how a session is conducted | definitive | maintained | — |
| [Packing Development Guide](development.md) | engineering and validation rules | definitive | maintained | — |
| [The `s(n)` Research Campaign: W6 Runbook](packing/campaign/README.md) | W6 experiment mechanics | definitive | maintained | — |
| [The W8 Documentation Pass: Runbook](packing/campaign/documentation-pass.md) | W8 documentation reconciliation | definitive | maintained | — |
| [The Result Import Process: Runbook](packing/campaign/result-import.md) | importing, validating and rating a result by others | definitive | maintained | — |
| [W9 Remediation Pass](packing/campaign/remediation-pass.md) | systematic defect and issue-backlog remediation | definitive | maintained | — |
| [W10 Review, Planning, and Oversight](packing/campaign/review-planning-oversight.md) | post-agenda disposition, document review, and replanning | definitive | maintained | — |
| [Agent Sessions](packing/campaign/agent-sessions/README.md) | escalated session and recovery contract | definitive | maintained | — |
| [Research Loop Logbook](packing/campaign/research-loop-logbook/README.md) | reader-facing research-run summaries | definitive | maintained | — |
| [Resource Usage](packing/campaign/resource-usage/README.md) | component scope and use | definitive | maintained | — |
| [Idea board — the `s(n)` search campaign](packing/campaign/ideas.md) | hand-maintained registry | definitive | maintained | — |
| [Experiment ledger](packing/campaign/ledger.md) | generated status view | generated | generated | — |
| [Agenda map](packing/campaign/agenda-map.md) | generated status view | generated | generated | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261014/README.md) | generated status view | generated | generated | — |
| [Lane Claim Records Retained for the Ledger](packing/campaign/issue-intake/upper-bounds-20261014/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Independent Review of the n = 90 Follow-Up](packing/campaign/issue-intake/2026-11-21-de-winter-997-n90-followup/review/README.md) | dated review record | record | retained | — |
| [Intake Ledger Review Programs](packing/campaign/issue-intake/upper-bounds-20261014/review/README.md) | dated review record | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-20261016/README.md) | generated status view | generated | generated | — |
| [Lane Claim Records Retained for the Ledger](packing/campaign/issue-intake/upper-bounds-20261016/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [Exact Sides for the 16 October Ledger](packing/campaign/issue-intake/upper-bounds-20261016/review/README.md) | dated review record | record | retained | — |
| [Upper-Bound Reports, Count by Count, in Report Order](packing/campaign/issue-intake/upper-bounds-n29-20261016/README.md) | generated status view | generated | generated | — |
| [Lane Claim Records Retained for the Ledger](packing/campaign/issue-intake/upper-bounds-n29-20261016/lane-claims/README.md) | source retention and archive policy | record | retained | — |
| [series-000 (S0) — smoke and calibration](packing/campaign/series/series-000-smoke-and-calibration/README.md) | series scope and comparability | definitive | maintained | — |
| [Agenda 024 T+0 Dispatch Record](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/launch-t-plus-00.md) | research synthesis | record | retained | — |
| [Agenda 024 Commissioning Gate: Active Minute 15](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/commissioning-gate-minute-015.md) | research synthesis | record | retained | — |
| [Agenda 024 Commissioning Gate: Active Minute 30](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/commissioning-gate-minute-030.md) | research synthesis | record | retained | — |
| [Agenda 024 Commissioning Gate: Active Minute 60](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/commissioning-gate-minute-060.md) | research synthesis | record | retained | — |
| [Agenda 024 Commissioning Gate: Active Minute 90](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/commissioning-gate-minute-090.md) | research synthesis | record | retained | — |
| [Agenda 024 T+2 Commissioning Decision](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/checkpoint-hour-02-decision.md) | research synthesis | record | retained | — |
| [BC-230 Adaptive-Core Theorem and Certificate Contract](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-230-adaptive-core-contract.md) | research synthesis | record | retained | — |
| [BC-230 Adaptive-Core Control Matrix](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-230-control-matrix.md) | research synthesis | record | retained | — |
| [BC-230 Source-Distinct Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-230-source-distinct-review.md) | dated review record | record | retained | — |
| [BC-230 Post-Freeze Control Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-230-postfreeze-control-review.md) | dated review record | record | retained | — |
| [BC-231 First Implementation Slice](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-231-next-phases-slice-01.md) | research synthesis | record | retained | — |
| [BC-231 Slice 01 Independent Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-231-slice-01-independent-review.md) | dated review record | record | retained | — |
| [BC-231 Second Implementation Slice](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-231-next-phases-slice-02.md) | research synthesis | record | retained | — |
| [BC-251 Scalar Readiness Audit](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-251-readiness-audit.md) | dated review record | record | retained | — |
| [BC-232 Retained-State Fractional-Cutting Disposition](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-232-disposition.md) | research synthesis | record | retained | — |
| [BC-232 Leg-02 Microreceipt 001](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-232-leg-02-microreceipt-001.md) | research synthesis | record | retained | — |
| [Agenda 025 T+2-to-T+4 Fractional Manager Gate](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/gate-hour-04.md) | research synthesis | record | retained | — |
| [Agenda 024 BC-220 Integration Decision](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-024/gate-hour-04-decision.md) | research synthesis | record | retained | — |
| [BC-233 Inset-Seed Screen and Released-Support Disposition](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-233-disposition.md) | research synthesis | record | retained | — |
| [Agenda 025 T+2 Commissioning Checkpoint](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/checkpoint-hour-02.md) | research synthesis | record | retained | — |
| [BC-242 Full-Size Density Proof Contract](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-242-full-size-density-proof-contract.md) | research synthesis | record | retained | — |
| [BC-243: A Complete Graph Bound Before More Geometry](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-243-graph-depth-assessment.md) | research synthesis | record | retained | — |
| [BC-245 Typed Stationary-Backbone Theorem Packet](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-245-typed-backbone-theorem-packet.md) | research synthesis | record | retained | — |
| [BC-254: Exact Finite-Support Screen Design](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-support-screen-spec.md) | research synthesis | record | retained | — |
| [BC-254 Control Build: First-Slice Checkpoint](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-support-controls-slice-01.md) | research synthesis | record | retained | — |
| [BC-254 Support Controls: Independent Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-support-controls-independent-review.md) | dated review record | record | retained | — |
| [BC-254: Target-Readiness Build and Source Control](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-target-readiness-slice-02.md) | research synthesis | record | retained | — |
| [BC-254 Target Instrument: Independent Readiness Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-target-readiness-independent-review.md) | dated review record | record | retained | — |
| [BC-254: The Next Exact Discriminator After exp-113](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-post-screen-next-discriminator.md) | research synthesis | record | retained | — |
| [BC-254: Control-Only Pair Separator Build](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-pair-separator-readiness.md) | research synthesis | record | retained | — |
| [BC-254: Independent Pair-Separator Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-254-pair-separator-independent-review.md) | dated review record | record | retained | — |
| [Session 089: Negative-Control Environment Diagnosis](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/session-089-negative-control-environment.md) | research synthesis | record | retained | — |
| [exp-113: Independent Protocol and Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-113-h-099-trump-support-screen/independent-review.md) | dated review record | record | retained | — |
| [exp-114: Independent Receipt-Checker Readiness](packing/campaign/series/series-000-smoke-and-calibration/results/exp-114-h-104-fixed-side-auxiliaries/independent-review.md) | dated review record | record | retained | — |
| [exp-114: Independent Target-Output Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-114-h-104-fixed-side-auxiliaries/target-output-independent-review.md) | dated review record | record | retained | — |
| [exp-115: Independent Pair-Certificate Review](packing/campaign/series/series-000-smoke-and-calibration/results/exp-115-h-105-fixed-candidate-pair-obstruction/independent-review.md) | dated review record | record | retained | — |
| [BC-255 Restricted-Angle Assessment](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-restricted-angle-assessment.md) | research synthesis | record | retained | — |
| [BC-255 Theorem 3 Source Control: First Slice](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-theorem3-source-control-slice-01.md) | research synthesis | record | retained | — |
| [BC-255 Theorem 3 Source-Control Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-theorem3-source-control-independent-review.md) | dated review record | record | retained | — |
| [BC-255: Restricted-Angle Instrument Design](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-angle-instrument-design.md) | research synthesis | record | retained | — |
| [BC-255: A Fixed Obstacle for Conditional Coverage](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-conditional-compatibility-assessment.md) | research synthesis | record | retained | — |
| [BC255 — A Center-Correlated Collision Region](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-center-correlated-collision.md) | research synthesis | record | retained | — |
| [BC-255: Uniform Vertex Displacement Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-center-correlated-review.md) | dated review record | record | retained | — |
| [BC-259: Source Binding for the Seven-Row Support Ceiling](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-259-support-adoption-author.md) | research synthesis | record | retained | — |
| [BC259: Independent Support-ceiling Adoption Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-259-support-adoption-review.md) | dated review record | record | retained | — |
| [BC-259: Positive-Inclusion Adoption Instrument Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-259-adoption-instrument-review.md) | dated review record | record | retained | — |
| [BC265: What the Seven-Box Calibration Unlocks](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-265-calibration-extension-design.md) | research synthesis | record | retained | — |
| [BC-265: Calibration Scope and the Next Discriminator](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-265-calibration-extension-review.md) | dated review record | record | retained | — |
| [BC264: One Finite Kernel Family and Its Verification Cost](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-264-kernel-feature-design.md) | research synthesis | record | retained | — |
| [BC264: Kernel Bound and Feature-Class Acceptance](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-027/bc-264-kernel-acceptance-review.md) | dated review record | record | retained | — |
| [Agenda 030 Results](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/README.md) | research synthesis | record | retained | — |
| [Agenda 030, lane A: Corner and wall structure](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-a-corner-structure.md) | research synthesis | record | retained | — |
| [Agenda 030, lane B: Orientation-class constraints](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-b-angle-classes.md) | research synthesis | record | retained | — |
| [Agenda 030, lane C: The transfer of the s(10) proof](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-c-n10-transfer.md) | research synthesis | record | retained | — |
| [Agenda 030, lane D: Contact lemmas and the closing route](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-d-contacts-and-closing-route.md) | research synthesis | record | retained | — |
| [Agenda 030, lane F: The exactly-eleven plateau at 191/50](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-f-plateau-at-3-82.md) | research synthesis | record | retained | — |
| [Agenda 030, lane E: A robust unavoidable set of at most eleven marks at 96/25](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-e-ownership-set-at-q.md) | research synthesis | record | retained | — |
| [Agenda 030, lane G: What the segment cover and the corner pair localise at 96/25](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/lane-g-anchors-at-q.md) | research synthesis | record | retained | — |
| [Agenda 030, BC-303: Independent replays of the first wave, and the selection](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/bc-303-first-wave-selection.md) | dated review record | record | retained | — |
| [BC-255 Near-Axis Reader Independent Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-near-axis-reader-independent-review.md) | dated review record | record | retained | — |
| [BC-252 — Complete Rows on the Retained Sites](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-025/bc-252-exp116-next-discriminator.md) | research synthesis | record | retained | — |
| [BC-255: Fixed-Side Discriminator Readiness](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-fixed-side-discriminator-readiness.md) | research synthesis | record | retained | — |
| [BC-255: Fixed-Side Discriminator Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-fixed-side-discriminator-independent-review.md) | dated review record | record | retained | — |
| [BC-255: Independent Reader Cold Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/bc-255-independent-reader-cold-review.md) | dated review record | record | retained | — |
| [Agenda 026 T+0 to T+2 Commissioning Checkpoint](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/checkpoint-hour-02.md) | research synthesis | record | retained | — |
| [Agenda 026 T+2 to T+4 Closure Gate](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-026/gate-hour-04.md) | research synthesis | record | retained | — |
| [A Quantitative Local Theorem at Trump’s 11-Square Packing](packing/cases/trump11/isolation-theorem.md) | research synthesis | record | retained | — |
| [Frontier: What Is Known About `s(n)`, Case by Case](packing/frontier/README.md) | frontier semantics and contribution path | definitive | maintained | — |
| [Current Square-Packing Frontier](packing/frontier/STATUS.md) | generated status view | generated | generated | — |
| [Evidence inventory](packing/frontier/INVENTORY.md) | generated status view | generated | generated | — |
| [Results](packing/frontier/RESULTS.md) | generated status view | generated | generated | — |
| [Verifiers](packing/frontier/VERIFIERS.md) | generated status view | generated | generated | — |
| [Where the fractional certificate can still go](packing/frontier/CERTIFICATE-REACH.md) | generated status view | generated | generated | — |
| [Research Resources: Square Packing](packing/resources/README.md) | source retention and archive policy | definitive | maintained | — |
| [Defect log](defects.md) | generated status view | generated | generated | — |
| [FrankenSim probes](packing/frankensim-probe/README.md) | component scope and use | supporting | maintained | — |
| [Research: FrankenSim and the Franken Constellation as a Rust Toolkit for Square Packing](docs/project/research/research-2026-08-22-frankensim-rust-toolkit-for-square-packing.md) | research synthesis | supporting | maintained | — |
| [Research: Infrastructure for Square-Packing Exploration](docs/project/research/research-2026-08-22-infrastructure-for-packing-exploration.md) | research synthesis | supporting | maintained | — |
| [Research: Lean for Square-Packing Proofs and Validation](docs/project/research/research-2026-08-22-lean-for-packing-proofs-and-validation.md) | research synthesis | supporting | maintained | — |
| [Research: Packing 11 Unit Squares in a Square](docs/project/research/research-2026-08-22-packing-11-unit-squares.md) | research synthesis | supporting | maintained | — |
| [Research: Algorithms and Tooling for Square Packing](docs/project/research/research-2026-08-22-square-packing-algorithms-and-tooling.md) | research synthesis | supporting | maintained | — |
| [Research: A Search Philosophy for Square Packing](docs/project/research/research-2026-08-23-search-philosophy-and-landscape-cartography.md) | research synthesis | supporting | maintained | — |
| [Research: Public Sources for Square-Packing Records Beyond `n = 100`](docs/project/research/research-2026-09-07-square-packing-sources-beyond-100.md) | research synthesis | supporting | maintained | — |
| [Review: Loop Speed, Iteration Cost, and What Actually Gates the Research (PR #17)](docs/project/reviews/review-2026-08-23-engineering-loops-and-efficiency.md) | dated review record | record | superseded | [Packing Development Guide](development.md) |
| [Review: The Experiment Loop, the Campaign, and the Consolidation (PR #5)](docs/project/reviews/review-2026-08-23-experiment-loop-and-campaign.md) | dated review record | record | superseded | [The `s(n)` Research Campaign: W6 Runbook](packing/campaign/README.md) |
| [Review: The Mathematical Frontier, Its Gaps, and How to Search It Fast](docs/project/reviews/review-2026-08-23-mathematical-frontier-strategy.md) | dated review record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Response to the PR #15 Review: what it got right, one thing it got wrong, and what is missing](docs/project/reviews/review-2026-08-23-response-to-pr15-review.md) | dated review record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Review: PR #14 and the Executable Square-Packing Research Program](docs/project/reviews/review-2026-08-23-square-packing-program-and-pr14.md) | dated review record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Review: The Tooling Layout, and What It Would Take to Clean Up](docs/project/reviews/review-2026-08-23-tooling-layout.md) | dated review record | record | superseded | [Packing Development Guide](development.md) |
| [Review: The Toolkit Docs and the First Experiment Series](docs/project/reviews/review-2026-08-23-toolkit-docs-and-first-experiments.md) | dated review record | record | superseded | [Experiment ledger](packing/campaign/ledger.md) |
| [Review: `TUTORIAL.md`, Read as Its Declared Audience](docs/project/reviews/review-2026-08-25-tutorial-pedagogy-and-accuracy.md) | dated review record | record | retained | — |
| [Review: `TUTORIAL.md` Soundness, Iteration 2, on the Merged Record](docs/project/reviews/review-2026-08-25-tutorial-soundness-iteration-2.md) | dated review record | record | retained | — |
| [Review: Soundness of the Session-011 Continuation (PR #34)](docs/project/reviews/review-2026-08-25-pr34-soundness-review.md) | dated review record | record | retained | — |
| [Review: PR #44, Constructive Enumeration, and the Known-Best Atlas](docs/project/reviews/review-2026-08-26-pr44-constructive-enumeration-and-known-best-atlas.md) | dated review record | record | retained | — |
| [Verification Determinations for the Agenda-010 Overnight Run](docs/project/reviews/review-2026-08-31-overnight-run-verification-determinations.md) | dated review record | record | retained | — |
| [Review: Square Packing Research-Loop Efficiency](docs/project/reviews/review-2026-08-25-research-loop-efficiency.md) | dated review record | record | retained | — |
| [Review: Agenda 013 First-Wave Efficiency](docs/project/reviews/review-2026-09-01-agenda013-first-wave-efficiency.md) | dated review record | record | retained | — |
| [Review: Agenda 013 Second-Wave Efficiency](docs/project/reviews/review-2026-09-01-agenda013-second-wave-efficiency.md) | dated review record | record | retained | — |
| [Review Packets: Agenda 013 Second Wave](docs/project/reviews/review-2026-09-01-agenda013-second-wave-packets.md) | dated review record | record | retained | — |
| [Independent Review: Agenda 013 Research Lanes](docs/project/reviews/review-2026-09-01-agenda013-independent-lane-review.md) | dated review record | record | retained | — |
| [Review: Agenda 014 First-Wave Efficiency](docs/project/reviews/review-2026-09-02-agenda014-first-wave-efficiency.md) | dated review record | record | retained | — |
| [Review Packets: Agenda 014 First Wave](docs/project/reviews/review-2026-09-02-agenda014-first-wave-packets.md) | dated review record | record | retained | — |
| [Independent Review: Agenda 014 First Wave](docs/project/reviews/review-2026-09-02-agenda014-first-wave-independent-review.md) | dated review record | record | retained | — |
| [Review: Agenda 015 First-Wave Efficiency](docs/project/reviews/review-2026-09-02-agenda015-first-wave-efficiency.md) | dated review record | record | retained | — |
| [Review: Agenda 015 Second-Wave Efficiency](docs/project/reviews/review-2026-09-02-agenda015-second-wave-efficiency.md) | dated review record | record | retained | — |
| [Review Packets: Agenda 015 Second Wave](docs/project/reviews/review-2026-09-02-agenda015-second-wave-packets.md) | dated review record | record | retained | — |
| [Independent Review: Agenda 015 Second Wave](docs/project/reviews/review-2026-09-02-agenda015-second-wave-independent-review.md) | dated review record | record | retained | — |
| [Agenda 015 Ten-Hour Synthesis](docs/project/reviews/review-2026-09-02-agenda015-ten-hour-synthesis.md) | dated review record | record | retained | — |
| [Design Note: `n = 50` Manifest and Sentinel Contract](docs/project/reviews/review-2026-09-02-n50-manifest-and-sentinel-design.md) | dated review record | record | retained | — |
| [Agenda 013 Overnight Synthesis: Controls, Mechanisms, and the Next Research Queue](docs/project/reviews/review-2026-09-01-agenda013-overnight-synthesis.md) | dated review record | record | retained | — |
| [BC-149 — Independent Review of the H-052 Complete Agreement (exp-059)](docs/project/reviews/review-2026-09-03-bc149-h052-agreement-independent-review.md) | dated review record | record | retained | — |
| [BC-152 — Curve Selection Lemma: Source Verification for H-060](docs/project/reviews/review-2026-09-03-bc152-curve-selection-source-verification.md) | dated review record | record | retained | — |
| [H-060 prior-art survey — BC-152 W1/W2 (agenda 016)](docs/project/reviews/review-2026-09-03-bc152-h060-prior-art-survey.md) | dated review record | record | retained | — |
| [BC-152 instrument-readiness review — H-060 half-angle chart (independent)](docs/project/reviews/review-2026-09-03-bc152-n5-rigidity-instrument-readiness.md) | dated review record | record | retained | — |
| [BC-153 — Independent review of the H-060 proof (Goebel `n = 5`, fixed-side local rigidity)](docs/project/reviews/review-2026-09-03-bc153-h060-proof-independent-review.md) | dated review record | record | retained | — |
| [BC-153 — Audit of the T-014 registration against the review that authorised it](docs/project/reviews/review-2026-09-03-bc153-t014-registration-audit.md) | dated review record | record | retained | — |
| [BC-150 — Adoption Packet for the Source-Backed 4.5058 Bound at n = 17--19](docs/project/reviews/review-2026-09-03-bc150-4-5058-adoption-packet.md) | dated review record | record | retained | — |
| [BC-151 — Independent Review of the 4.5058 Adoption Packet](docs/project/reviews/review-2026-09-03-bc151-4-5058-adoption-independent-review.md) | dated review record | record | retained | — |
| [BC-154 — independent review of the W9 disposition for D-044 and D-046](docs/project/reviews/review-2026-09-03-bc154-w9-disposition-d044-d046.md) | dated review record | record | retained | — |
| [BC-158 — factual review of the H-060 / exp-058 records against their sources](docs/project/reviews/review-2026-09-03-bc158-h060-record-factual-review.md) | dated review record | record | retained | — |
| [Adversarial review of PR 78: the `s(11) ≥ 381/100` claim](docs/project/reviews/review-2026-09-04-pr78-s11-adversarial.md) | dated review record | record | retained | — |
| [Review 2026-09-04 — independent verification of T-017 (s(12) ≥ 77/20)](docs/project/reviews/review-2026-09-04-t017-independent-verification.md) | dated review record | record | retained | — |
| [Review 2026-09-04 — Hostile Third-Party Check of the s(11) ≥ 19/5 Package (T-018)](docs/project/reviews/review-2026-09-04-t018-thirdparty-package.md) | dated review record | record | retained | — |
| [Review 2026-09-04 — PR #80, the Stacked Hardening of the s(11) ≥ 381/100 Claim](docs/project/reviews/review-2026-09-04-pr80-stacked-hardening.md) | dated review record | record | retained | — |
| [Adversarial review of the \(s(11)\ge 3.81\) claim](docs/project/reviews/review-2026-09-05-gpt6-pro-adversarial-review.md) | dated review record | record | retained | — |
| [Review: external strategies for pushing the \(s(11)\) lower bound past 3.81](docs/project/reviews/review-2026-09-05-strategy-gpt-56-pro-gemini-grok.md) | dated review record | record | superseded | [X-016 — After 3.81: Two Managers, Six Gates, One Proof Boundary](packing/campaign/explorations/X-016-after-381-two-managers-one-proof-boundary.md) |
| [Adversarial Senior Review of the Agenda 024 Portfolio](docs/project/reviews/review-2026-09-06-agenda024-adversarial-senior-strategy.md) | dated review record | record | superseded | [Handoff: Post-3.81 Portfolio at T+2](docs/project/handoffs/handoff-2026-09-06-post-381-t2-commissioning.md) |
| [Independent Review of the T-022 Exact-Containment Limit](docs/project/reviews/review-2026-09-06-t022-dilation-limit.md) | dated review record | record | retained | — |
| [Independent Review of the Fixed-Weight Core-Shrink Obstruction](docs/project/reviews/review-2026-09-06-core-shrink-obstruction.md) | dated review record | record | retained | — |
| [Research: Adversarial Review of the s(11) ≥ 381/100 Explainer](docs/project/reviews/review-2026-09-06-claude-code-adversarial-review.md) | dated review record | record | retained | — |
| [Published Core Claims: Adversarial Review and Corrections](docs/project/reviews/review-2026-09-06-published-core-claims-adversarial.md) | dated review record | record | retained | — |
| [Research: Comprehensive Review of the n = 17 Record](docs/project/reviews/review-2026-09-07-n17-comprehensive-review.md) | dated review record | record | retained | — |
| [Review of the Paper Font Merge](docs/project/reviews/review-2026-09-08-paper-font-merge.md) | dated review record | record | retained | — |
| [Mathematical Audit of Routes to Significant Progress on Small Square Packings](docs/project/reviews/review-2026-09-14-small-n-significant-progress-mathematical-audit.md) | dated review record | record | retained | — |
| [N11 W10 Route Selection](docs/project/reviews/review-2026-09-14-n11-w10-route-selection.md) | dated review record | record | retained | — |
| [Post-W5 route selection for material small-n progress](docs/project/reviews/review-2026-09-14-n11-post-w5-route-selection.md) | dated review record | record | retained | — |
| [Proof Review: Kleddamag’s `s(17) > 461300/99853`](docs/project/reviews/review-2026-09-21-n17-kleddamag-461300-99853.md) | dated review record | record | retained | — |
| [External Square Certificates: Mathematical and Integration Review](docs/project/reviews/review-2026-09-22-external-square-certificates-integration.md) | dated review record | record | retained | — |
| [Tokoharu Rectangle Densities: Mathematical and Integration Review](docs/project/reviews/review-2026-09-22-tokoharu-density-mathematics.md) | dated review record | record | retained | — |
| [Mathematical Review: Kleddamag’s `s(11) > 31/8`](docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md) | dated review record | record | retained | — |
| [Native Adaptive Parent-Core Verification](docs/project/reviews/review-2026-09-22-native-n11-parent-core.md) | dated review record | record | retained | — |
| [Review of PR 230’s W3 Directions, 23 September 2026](docs/project/reviews/review-2026-09-23-pr230-w3-directions.md) | dated review record | record | retained | — |
| [Review of the Rung-0 Certificate Contract, 23 September 2026](docs/project/reviews/review-2026-09-23-rung0-certificate-contract.md) | dated review record | record | retained | — |
| [Closing BC-241: The Trump Local Theorem After a Full Generator Replay](docs/project/reviews/review-2026-09-24-bc241-closure.md) | dated review record | record | retained | — |
| [Review of the Closed Rung-0 Tree, 24 September 2026](docs/project/reviews/review-2026-09-24-rung0-closed-tree.md) | dated review record | record | retained | — |
| [Review of the n21 Certificate at 122/25, 23 September 2026](docs/project/reviews/review-2026-09-23-n21-122-25-certificate.md) | dated review record | record | retained | — |
| [Proof Review: Guzhou0806’s R052, `s(17) > 231001/50000`](docs/project/reviews/review-2026-09-25-n17-guzhou-r052.md) | dated review record | record | retained | — |
| [Proof Review: Kleddamag’s v1.1.0, `s(17) > 232001/50000`](docs/project/reviews/review-2026-09-27-n17-kleddamag-4640020.md) | dated review record | record | retained | — |
| [Proof Review: Kleddamag’s `s(17) > 466001/100000`](docs/project/reviews/review-2026-09-27-n17-kleddamag-466001.md) | dated review record | record | retained | — |
| [Proof Review: Evan Daniel’s `s(32) = 6`, `s(12) ≥ 15680/3951` and `s(21) ≥ 5000/1001`](docs/project/reviews/review-2026-09-27-evand-s32-s12.md) | dated review record | record | retained | — |
| [Review Addendum: The Ceiling Lemma, the `+0.006` Cap and H-248 in the Post-4.640020 Plan](docs/project/reviews/review-2026-09-27-plan-4640020-lemma-check.md) | dated review record | record | retained | — |
| [wand125 Rectangle Certificates: Does the Reviewed Checker Scale to Side 9?](docs/project/reviews/review-2026-09-27-wand125-rectangle-scaling.md) | dated review record | record | retained | — |
| [wand125 Tools: Mathematical and Admission Review](docs/project/reviews/review-2026-09-29-wand125-tools-mathematics.md) | dated review record | record | retained | — |
| [Native Rectangle-Density Verification Contract](docs/project/reviews/review-2026-09-29-native-rectangle-contract.md) | dated review record | record | retained | — |
| [Rectangle Corner Bound and Pending-Box Review](docs/project/reviews/review-2026-09-29-rectangle-corner-bound.md) | dated review record | record | retained | — |
| [Exact Rectangle Derivative Bound](docs/project/reviews/review-2026-09-30-rectangle-derivative-bound.md) | dated review record | record | retained | — |
| [Validation Parallelism Efficiency Block](docs/project/reviews/review-2026-09-29-validation-parallelism.md) | dated review record | record | retained | — |
| [Verification Tooling and Its Boundaries](docs/project/guides/verification-tooling.md) | component scope and use | record | retained | — |
| [Native Rectangle Verification and wand125 Tools Intake](docs/project/specs/active/plan-2026-09-29-native-rectangle-verification.md) | implementation plan | record | maintained | — |
| [Proof Review: Evan Daniel’s `s(21) = 5` and `s(45) = 7` by Mixed Covers](docs/project/reviews/review-2026-09-28-evand-s21-s45-mixed-covers.md) | dated review record | record | retained | — |
| [Post-optimality W3: First Discriminators](docs/project/reviews/review-2026-10-01-post-optimality-w3-opening.md) | dated review record | record | retained | — |
| [Evan Daniel’s October Proof Pages: Source Coverage and Intake](docs/project/reviews/review-2026-10-01-evand-source-coverage.md) | dated review record | record | retained | — |
| [Evand: Mathematical Review and Transfer to Low-n Research](docs/project/reviews/review-2026-10-01-evand-mathematical-transfer.md) | dated review record | record | retained | — |
| [The Result Import Process: Process Review](docs/project/reviews/review-2026-10-01-result-import-process.md) | dated review record | record | retained | — |
| [Proof Review: The Geometric Premises of Evan Daniel’s `s(60) = 8` and `s(61) = 8`](docs/project/reviews/review-2026-10-02-evand-s60-geometric-premises.md) | dated review record | record | retained | — |
| [Adversarial Review: The Re-Weighted $s(12)$ Certificate](docs/project/reviews/review-2026-10-02-s12-reweighted-certificate.md) | dated review record | record | retained | — |
| [Proof Review: Evan Daniel’s `s(32)` Cover Certified Without the D4 Fold, and What the Checkers Share](docs/project/reviews/review-2026-10-02-evand-s32-no-fold-run.md) | dated review record | record | retained | — |
| [Proof Review: wand125’s `s(59) = 8` and `s(77) = 9` by Mixed Covers](docs/project/reviews/review-2026-10-02-wand125-s59-s77-mixed-covers.md) | dated review record | record | retained | — |
| [wand125 Rectangle Certificates of 1 October: Review of T-068](docs/project/reviews/review-2026-10-02-wand125-rectangle-bounds-t068.md) | dated review record | record | retained | — |
| [wand125 Rectangle Ceiling: Resolution of T-058](docs/project/reviews/review-2026-10-02-wand125-ceiling-resolution.md) | dated review record | record | retained | — |
| [wand125 Mixed Rectangle-Measure Certificates: Review of T-069 and of n = 84, 85](docs/project/reviews/review-2026-10-02-wand125-mixed-rectangle-bounds.md) | dated review record | record | retained | — |
| [wand125 Linear Certificates: Review of `s(101) ≥ 257/25`, `s(83) ≥ 187/20` and the Point-and-Segment Checker, with an Addendum on n = 76](docs/project/reviews/review-2026-10-02-wand125-linear-certificates-and-n76.md) | dated review record | record | retained | — |
| [Green’s DS7 Theorem 9: Review of the Report That Its Unavoidable Set Fails](docs/project/reviews/review-2026-10-02-green-ds7-theorem9.md) | dated review record | record | retained | — |
| [wand125 Certificates of the Afternoon of 2 October: Review of Six Mixed Bounds, the Linear `s(82) ≥ 233/25` and Seven Rectangle Rungs](docs/project/reviews/review-2026-10-02-wand125-afternoon-certificates.md) | dated review record | record | retained | — |
| [Proof Review: squarepacker’s `s(12) ≥ 31360/7901`, Evan Daniel’s Certificate Rescaled by `7902/7901`](docs/project/reviews/review-2026-10-02-s12-rescaled-certificate.md) | dated review record | record | retained | — |
| [Method Review: wand125’s Independent Checker of Valid7 (`T-064`)](docs/project/reviews/review-2026-10-02-valid7-independent-checker.md) | dated review record | record | retained | — |
| [Soundness Review: The Clean-Room Measure Verifier `sqverify-fast`](docs/project/reviews/review-2026-10-03-sqverify-fast-soundness.md) | dated review record | record | retained | — |
| [sqverify-fast: Adversarial Testing and Independence Audit](docs/project/reviews/review-2026-10-03-sqverify-fast-testing-and-independence.md) | dated review record | record | retained | — |
| [wand125 Certificates of 3 October: Review of 22 Mixed Rectangle-Measure Bounds From `n = 51` to `n = 96`](docs/project/reviews/review-2026-10-03-wand125-october-3-certificates.md) | dated review record | record | retained | — |
| [Claim-Chain Review: Evan Daniel’s `s(k² − 4) = k` for Every `k ≥ 5`](docs/project/reviews/review-2026-10-03-evand-k2m4-claim-chain.md) | dated review record | record | retained | — |
| [Evan Daniel’s Square Packing Atlas: Site Review and Import](docs/project/reviews/review-2026-10-05-evand-square-packing-atlas.md) | dated review record | record | retained | — |
| [Mathematics Review: The Catalogue’s September 2026 Packings at `n = 69, 83, 87` (T-088, T-089)](docs/project/reviews/review-2026-10-05-kingbird-intake-n69-n83-n87.md) | dated review record | record | retained | — |
| [Independent Mathematical Review of Issue #680](docs/project/reviews/review-2026-10-19-evand-n183-subgrid.md) | dated review record | record | retained | — |
| [Density Solvers Compared: Tokoharu’s and wand125’s Rectangle-Density Tools Against This Repository’s Certificate Stack](docs/project/reviews/review-2026-09-28-density-solver-comparison.md) | dated review record | record | retained | — |
| [Proof Review: Guzhou0806’s R067 and R068, `s(17) > 233009/50000` and `s(17) > 116511/25000`](docs/project/reviews/review-2026-09-28-n17-guzhou-r067-r068.md) | dated review record | record | retained | — |
| [Proof Review: wand125’s Point-Only Certificates for `s(45) = 7` and `s(21) = 5`](docs/project/reviews/review-2026-09-28-wand125-point-only-s21-s45.md) | dated review record | record | retained | — |
| [wand125 n = 50 Mixed Certificates: The Threshold-One Verifier and the Containment Argument](docs/project/reviews/review-2026-09-28-wand125-n50-mixed-verifier.md) | dated review record | record | retained | — |
| [Mathematics Review: Couzo’s 49 Packings and de Winter’s `s(211) < 15` (T-056, T-057)](docs/project/reviews/review-2026-09-29-issue-227-upper-bound-packings.md) | dated review record | record | retained | — |
| [Review: The Interval Route for T-056 and T-057 (`devtools.upper_bound_intervals`)](docs/project/reviews/review-2026-09-30-interval-route-t056-t057.md) | dated review record | record | retained | — |
| [Mathematical Review: Wang–Li `s(11) > 3875000000/999999999` (issue #247)](docs/project/reviews/review-2026-09-30-issue-247-wang-li-n11.md) | dated review record | record | retained | — |
| [Review: Evan Daniel’s Kernel-Checked `s(13) = 4`, Built Here](docs/project/reviews/review-2026-09-30-lean-s13.md) | dated review record | record | retained | — |
| [The Three-Lane Research Method](docs/project/guides/three-lane-research-method.md) | component scope and use | record | retained | — |
| [Handoff — 2026-09-04, close of the fractional-certificate block](docs/project/handoffs/handoff-2026-09-04-block-close.md) | dated handoff record | record | retained | — |
| [Handoff: Post-3.81 Portfolio at T+2](docs/project/handoffs/handoff-2026-09-06-post-381-t2-commissioning.md) | dated handoff record | record | retained | — |
| [Handoff: the `n = 17` External Intake, 21 September 2026](docs/project/handoffs/handoff-2026-09-21-n17-external-intake.md) | dated handoff record | record | retained | — |
| [Continuation Addendum: Post-3.81 Portfolio, T+2 Through T+10](docs/project/handoffs/handoff-2026-09-06-post-381-t2-t10-continuation.md) | dated handoff record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Self-Contained Package for Third-Party Checking of s(11) ≥ 19/5](packing/cases/n11_fractional_certificate/thirdparty/README.md) | component scope and use | record | retained | — |
| [W3 Lower-Bound Direction Diagnostics](packing/cases/w3_lower_bound_directions/README.md) | component scope and use | record | retained | — |
| [Lean Feasibility Spike for the `s(11) ≥ 381/100` Certificate](packing/cases/n11_fractional_certificate/lean-spike/README.md) | component scope and use | supporting | maintained | — |
| [Proof Card: s(11) ≥ 381/100](packing/cases/n11_fractional_certificate/t-018-proof-card.md) | generated status view | generated | generated | — |
| [T-022 Dilation-Limit Corollary, Derived from T-018](packing/cases/n11_fractional_certificate/t-022-dilation-limit-proof.md) | research synthesis | record | retained | — |
| [T-024 Dilation-Limit Corollary on a Finer Net, Derived from T-018’s Atoms](packing/cases/n11_fractional_certificate/t-024-dilation-limit-proof.md) | research synthesis | record | retained | — |
| [T-025: A Threshold Certificate Proves `s(11) >= 191/50`](packing/cases/n11_threshold_certificate/t-025-threshold-certificate-proof.md) | research synthesis | record | retained | — |
| [T-026 Dilation-Limit Corollary of the Threshold Certificate on a Finer Net](packing/cases/n11_threshold_certificate/t-026-dilation-limit-proof.md) | research synthesis | record | retained | — |
| [T-025 Verifiable Claim: $s(11) \geq 191/50$](packing/cases/n11_threshold_certificate/t-025-verifiable-claim-191-50.md) | generated status view | generated | generated | — |
| [T-026 Verifiable Claim: the Exact Dilation-Limit Bound](packing/cases/n11_threshold_certificate/t-026-verifiable-claim-dilation-limit.md) | generated status view | generated | generated | — |
| [Overnight Decision Review: Independent Coverage and Owner Geometry](packing/cases/n11_five_dot_cover/overnight-strategy-review.md) | research synthesis | record | retained | — |
| [Wall Constructor: Mathematical Admission Addendum](packing/cases/n11_five_dot_cover/wall-constructor-contract.md) | research synthesis | record | retained | — |
| [BC318: Exact Containment Transfer from the Retained Five-Dot Certificate](packing/cases/n11_five_dot_cover/wall-containment-contract.md) | research synthesis | record | retained | — |
| [After the Wall Gain: One Fixed-Pattern Mask Discriminator](packing/cases/n11_five_dot_cover/after-wall-gain-strategy.md) | research synthesis | record | retained | — |
| [Wall Constructor Source Admission](packing/cases/n11_five_dot_cover/wall-source-admission.md) | research synthesis | record | retained | — |
| [Independent Polygon-Union Audit of the Five Dots](packing/cases/n11_five_dot_cover/union-contract.md) | research synthesis | record | retained | — |
| [Prospective Exact Census of Coarse Owner Classes](packing/cases/n11_five_dot_cover/owner-case-census-design.md) | research synthesis | record | retained | — |
| [Verifiable Claim: $s(11) \ge 19/5$](packing/cases/n11_fractional_certificate/t-018-verifiable-claim-19-5.md) | generated status view | generated | generated | — |
| [Verifiable Claim: $s(11) \ge 381/100$](packing/cases/n11_fractional_certificate/t-018-verifiable-claim-381-100.md) | generated status view | generated | generated | — |
| [Handoff: Basin Identity and the Integrated PR Reviews](docs/project/handoffs/handoff-2026-08-23-basin-identity-and-two-reviews.md) | dated handoff record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Handoff: Where the Square-Packing Loop Stands](docs/project/handoffs/handoff-2026-08-23-quench-spine.md) | dated handoff record | record | superseded | [Synopsis: The `s(n)` Program](SYNOPSIS.md) |
| [Postmortem: The Soundness Class, and the Perimeter That Let D-014 Through](docs/project/postmortems/postmortem-2026-08-23-soundness-class.md) | failure analysis and lessons | supporting | maintained | — |
| [Postmortem: Three Catalogue Intakes Nobody Owned](docs/project/postmortems/postmortem-2026-10-05-orphaned-catalogue-intake.md) | failure analysis and lessons | record | retained | — |
| [Postmortem: Results That Landed Without News](docs/project/postmortems/postmortem-2026-10-22-results-without-news.md) | failure analysis and lessons | record | retained | — |
| [Proof Verification Consolidation and Independent n11 Completion](docs/project/specs/active/plan-2026-09-29-proof-verification-consolidation.md) | implementation plan | current | transient | — |
| [n17 Eight-Hour Proof Block](docs/project/specs/future/plan-2026-10-10-n17-eight-hour-proof-block.md) | implementation plan | current | transient | — |
| [n17 Three-Block Session Plan](docs/project/specs/future/plan-2026-10-10-n17-three-block-session.md) | implementation plan | current | transient | — |
| [Feature: Minimal Packing Toolkit](docs/project/specs/paused/plan-2026-08-22-minimal-packing-toolkit.md) | implementation plan | current | transient | — |
| [Feature: Unattended Square-Packing Research Readiness](docs/project/specs/active/plan-2026-08-23-overnight-cartography-run.md) | implementation plan | current | transient | — |
| [Feature: Frontier Assurance and Verification](docs/project/specs/active/plan-2026-08-24-frontier-assurance-and-verification.md) | implementation plan | current | transient | — |
| [Feature: Research-Loop Efficiency Infrastructure](docs/project/specs/active/plan-2026-08-25-research-loop-efficiency-infrastructure.md) | implementation plan | current | transient | — |
| [Overnight Run: Constructive Enumeration Groundwork](docs/project/specs/done/plan-2026-08-26-overnight-constructive-enumeration.md) | implementation plan | record | retained | — |
| [Plan: The Symbolic Promotion Gap, and What a Complete Atlas Would Need](docs/project/specs/done/plan-2026-08-28-symbolic-promotion-and-the-atlas.md) | implementation plan | record | retained | — |
| [Feature: The Numeric–Symbolic Round Trip](docs/project/specs/archive/plan-2026-08-28-numeric-symbolic-round-trip.md) | implementation plan | record | superseded | [Feature: Promotion Pipeline Implementation](docs/project/specs/paused/plan-2026-08-28-promotion-pipeline-implementation.md) |
| [Feature: Promotion Pipeline Implementation](docs/project/specs/paused/plan-2026-08-28-promotion-pipeline-implementation.md) | implementation plan | current | transient | — |
| [Feature: The Interval Certification Bridge](docs/project/specs/done/plan-2026-08-28-interval-certification.md) | implementation plan | record | retained | — |
| [Feature: Gate Validation Speed](docs/project/specs/done/plan-2026-08-29-gate-validation-speed.md) | implementation plan | record | retained | — |
| [Feature: Validation Efficiency and Checkpoints](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md) | implementation plan | current | transient | — |
| [Plan: Research Lanes Beyond 3.81](docs/project/specs/done/plan-2026-09-06-post-381-research-sequence.md) | implementation plan | record | retained | — |
| [Plan: Extend the Known-Best Atlas to `n = 324`, and Draw the Poster](docs/project/specs/active/plan-2026-09-07-atlas-expansion-to-324.md) | implementation plan | current | transient | — |
| [Feature: Math Text Face Integration](docs/project/specs/active/plan-2026-09-07-math-text-face.md) | implementation plan | current | transient | — |
| [Plan: A Video of Every Known-Best Packing, `n = 1..324`](docs/project/specs/active/plan-2026-09-07-known-best-atlas-video.md) | implementation plan | current | transient | — |
| [Feature: Packing Strategies as a Shared Language](docs/project/specs/active/plan-2026-09-09-packing-strategies-as-a-shared-language.md) | implementation plan | current | transient | — |
| [Feature: Deterministic SVG Rendering Toolkit](docs/project/specs/done/plan-2026-08-24-deterministic-svg-rendering-toolkit.md) | implementation plan | record | superseded | [Packing Atlas](packing/atlas/README.md) |
| [Packing Engineering Maturity and Research-Loop Scalability](docs/project/specs/active/plan-2026-08-24-packing-engineering-maturity.md) | implementation plan | record | superseded | [Packing Development Guide](development.md) |
| [Spike: Interactive `n = 5` Motion Lab](docs/project/specs/done/spike-2026-08-25-n5-motion-lab.md) | implementation plan | record | retained | — |
| [Feature: Generalized Square-Packing Motion Lab](docs/project/specs/paused/plan-2026-08-25-generalized-motion-lab.md) | implementation plan | current | transient | — |
| [create-or-update-pr-simple.md](docs/tbd/shortcuts/create-or-update-pr-simple.md) | component scope and use | definitive | maintained | — |
| [create-or-update-pr-with-validation-plan.md](docs/tbd/shortcuts/create-or-update-pr-with-validation-plan.md) | component scope and use | definitive | maintained | — |
| [Change-Scoped Exhaustive Validation](docs/project/reviews/review-2026-09-06-change-scoped-exhaustive-validation.md) | dated review record | record | retained | — |
| [Adjacent Corner Pairs Can Each Have Two Owners](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/adjacent-corner-two-owner-counterexample.md) | research synthesis | record | retained | — |
| [BC-305 Ownership Results](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/bc-305-ownership-results.md) | research synthesis | record | retained | — |
| [Fixed Outer Pairs Exclude Two Distinct Bottom Corner Owners](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/fixed-outer-pairs-bottom-corner-incompatibility.md) | research synthesis | record | retained | — |
| [Independent Review of the New Outer-Segment Constraints](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/new-outer-constraints-review.md) | research synthesis | record | retained | — |
| [Outer-Middle Segment Capacity Is Two](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/outer-middle-capacity-two-proof.md) | research synthesis | record | retained | — |
| [Outer Pair and Two Corner Owners Coexist](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/outer-pair-corner-counterexample.md) | research synthesis | record | retained | — |
| [Exact Outer-Pair Exclusions for a Broad Same-Sign Angle Band](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/outer-pair-equal-angle-and-cell-exclusions.md) | research synthesis | record | retained | — |
| [Review of the Fixed-Angle Outer-Pair Screen](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/outer-pair-screen-contract-review.md) | research synthesis | record | retained | — |
| [The Remaining Eight Segments Have Sharp Capacity Four](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/remaining-eight-segment-capacity-four.md) | research synthesis | record | retained | — |
| [Shared Segments Restrict Separating Supports](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/shared-segment-support-bounds.md) | research synthesis | record | retained | — |
| [A Robust Outer-Corner Incompatibility](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/robust-outer-corner-incompatibility.md) | research synthesis | record | retained | — |
| [Corner-Owner Sector Footprints](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-031/proofs/corner-owner-sector-footprints.md) | research synthesis | record | retained | — |
| [Exact Fractional-Family Screen for Corner Residual Covers](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/dual-salvage-contract.md) | research synthesis | record | retained | — |
| [Endpoint Footprint Proof Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/endpoint-footprint-review.md) | research synthesis | record | retained | — |
| [Generic Owner-Footprint Cover: Sprint Contract](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/owner-footprint-contract.md) | research synthesis | record | retained | — |
| [Owner-Pose Refinement Contract](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/owner-pose-refinement-contract.md) | research synthesis | record | retained | — |
| [Fixed-Four-Corner Cover Transfer Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/fixed-cover-transfer-review.md) | research synthesis | record | retained | — |
| [Point-Extension Lemma](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/point-extension-lemma.md) | research synthesis | record | retained | — |
| [Multiple Owner-Footprint Domain Contract](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/multiple-footprint-domain-contract.md) | research synthesis | record | retained | — |
| [Exp139, Exp140, and Multi-Owner Domain Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/receipts-and-multi-domain-review.md) | research synthesis | record | retained | — |
| [Exp143 Five-Dot Candidate: Mathematical Review](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/proofs/five-dot-transfer-review.md) | research synthesis | record | retained | — |
| [Five Dots Exclude One Four-Owner Branch at $q=3.84$](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/sprint-report.md) | research synthesis | record | retained | — |
| [From One Excluded Branch to a Stronger Eleven-Square Bound](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/gaps-to-global-bound.md) | research synthesis | record | retained | — |
| [n17 W3 Consolidation and Strategy Selection](docs/project/reviews/review-2026-10-06-n17-w3-consolidation.md) | dated review record | record | retained | — |
| [Evan Daniel’s New Arrangements: Independent Replay Review](docs/project/reviews/review-2026-10-08-evand-new-arrangements.md) | dated review record | record | retained | — |
| [Restricted N17 Family Cell Audit](docs/project/research/research-2026-10-09-n17-family-cell-audit.md) | research synthesis | supporting | retained | — |
| [Review of FN-1 Original Compressed Input Custody](docs/project/reviews/review-2026-10-08-fn1-original-input-bindings.md) | dated review record | record | retained | — |
| [Samanyu-dev’s s(109) Packing: Confirming Review of the Exact Import](docs/project/reviews/review-2026-11-21-samanyu-n109-canonical.md) | dated review record | record | retained | — |
| [Review of the Rational Certificate in Issue 1062](docs/project/reviews/review-2026-11-21-de-winter-1062-n232.md) | dated review record | record | retained | — |
| [Independent Review of Özden’s 264-Square Certificate](docs/project/reviews/review-2026-11-23-ozden-1099.md) | dated review record | record | retained | — |
| [Exact 127-Square Regularization Review](docs/project/reviews/review-2026-11-23-squares-project-regularized-n127.md) | dated review record | record | retained | — |
| [Exact 305-Square Regularization Review](docs/project/reviews/review-2026-11-23-squares-project-regularized-n305.md) | dated review record | record | retained | — |
| [Urim’s Packing for $s(6257) \le 79.554974962897$ (#1113): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-02-urim-1113-n6257.md) | dated review record | record | retained | — |
| [Yim’s Certificate for $s(264) \le 16.772168305036$ (vitamoon `d8b6574`): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-02-yim-n264.md) | dated review record | record | retained | — |
| [Evan Daniel’s Eight Certificates of #1135: Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-evand-1135-eight.md) | dated review record | record | retained | — |
| [De Winter’s Certificate for $s(264) \le 16.772168302261$ (#1127 Part 2): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-de-winter-1127-n264.md) | dated review record | record | retained | — |
| [zengxiaohan66-ui’s 18-Square Transverse B/C Exclusion (#1133): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-zeng-1133-n18-bc.md) | dated review record | record | retained | — |
| [wlo2’s Computer-Assisted Proof of $s(31) = 6$ (#1132): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-wlo2-1132-n31.md) | dated review record | record | retained | — |
| [zengxiaohan66-ui’s Four-Tilted-Squares Requirement for $n = 18$ (#1131): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-zeng-1131-n18-four-tilted.md) | dated review record | record | retained | — |
| [De Winter’s Eight Cut-and-Insert Lower Bounds (#1134): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-de-winter-1134-eight-lower.md) | dated review record | record | retained | — |
| [Stage 4 Review: Joost de Winter’s Exact Minimal Side Polynomials and $S_d$ Galois Certificates for $n = 83, 84, 86$ (#1128) and $n = 157$ (#1129)](docs/project/reviews/review-2026-12-06-de-winter-1128-1129-exact-polys.md) | dated review record | record | retained | — |
| [wlo2’s Computer-Assisted Proof of $s(27) = 5+\sqrt2/2$ (#1130): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-wlo2-1130-n27.md) | dated review record | record | retained | — |
| [De Winter’s Exact Sides for Eleven Existing Packings and n = 261 Local Optimality (#1127 Part 1): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-06-de-winter-1127-exact-11.md) | dated review record | record | retained | — |
| [Juneyoung Lee’s HOL Light Formalizations of $s(12) = 4$, $s(10) = 3 + \sqrt{2}/2$, and $s(5) = 2 + \sqrt{2}/2$ (#1142): Stage 4 Review](docs/project/reviews/review-2026-12-07-lee-1142-hol-light.md) | dated review record | record | retained | — |
| [Huilong Bian / ArabesE’s $W(L) \ge c_\delta L^{5/9}$ Asymptotic Waste Lower Bound in Lean 4 (#1143): Stage 4 Review](docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md) | dated review record | record | retained | — |
| [Hakan Karakuş’s Lean 4 Formalization of the Strip-Measure Lower Bound and $s(k^2 - 1) = k$ (T-083 / T-084, #1144): Stage 4 Review](docs/project/reviews/review-2026-12-07-karakus-1144-strip-measure.md) | dated review record | record | retained | — |
| [De Winter’s Exact Algebraic Realizations for Eleven Constructions and Three Side Identities (#1061): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-07-de-winter-1061-exact-constructions.md) | dated review record | record | retained | — |
| [Review of the Thirteen Supplementary Rational Enclosures in Issue 1063](docs/project/reviews/review-2026-12-07-de-winter-1063-enclosures.md) | dated review record | record | retained | — |
| [Jiahao He’s Eight Derived Lower Bounds (#1116): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-07-grotex-1116-derived-lower.md) | dated review record | record | retained | — |
| [wlo2’s Dilated Rectangle-Measure Lower Bound $s(31) \ge 2989/500 = 5.978$ (#1112): Stage 4 Mathematical Review](docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md) | dated review record | record | retained | — |
| [Exact Regularization at 127 Squares](packing/cases/register_candidates/think-4z8z-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Exact Regularization at 305 Squares](packing/cases/register_candidates/think-huum-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Drawing Runs for the Exact 127 and 305 Houses](packing/cases/regularized_drawings/think-huum-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Drawing runs for the T-343 adoption at 264](packing/cases/regularized_drawings/think-w0ca-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Drawing runs for the T-346 adoption at 264](packing/cases/regularized_drawings/think-5wwa-2026-12-02/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Settlement of Issue #1135 (`think-kfx0`, 2026-12-07)](packing/cases/regularized_drawings/think-kfx0-2026-12-07/README.md) | source retention and archive policy | record | retained | — |
| [post-adoption-selection.md](packing/cases/regularized_drawings/think-huum-2026-11-23/post-adoption-selection.md) | source retention and archive policy | record | retained | — |
| [Exact Local Stack at 127](packing/cases/regularized_drawings/think-1po1-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Three Exact Grid Contacts at 259](packing/cases/regularized_drawings/think-q3yr-2026-11-23/README.md) | source retention and archive policy | record | retained | — |
| [Regularization Runs for T-369 Adoption (Issue 1063, 7 December 2026)](packing/cases/regularized_drawings/think-3iqa-2026-12-07/README.md) | source retention and archive policy | record | retained | — |
| `packing/contributors/people/*.md` | hand-maintained registry | record | maintained | — |
| `packing/site-changelog.yaml` | hand-maintained registry | current | maintained | — |
| `packing/benchmarks/math-startup/experiments/*.md` | typed experiment record | record | retained | — |
| `packing/benchmarks/math-startup/explorations/*.md` | typed idea provenance | record | retained | — |
| `packing/benchmarks/math-startup/hypotheses/*.md` | typed hypothesis record | definitive | maintained | — |
| `packing/frontier/n-*.md` | typed case claim register | definitive | maintained | — |
| `packing/campaign/hypotheses/H-*.md` | typed hypothesis record | definitive | maintained | — |
| `packing/campaign/series/*/experiments/exp-*.md` | typed experiment record | record | retained | — |
| `packing/campaign/agent-sessions/session-*.md` | typed session record | record | retained | — |
| `packing/campaign/research-loop-logbook/run-*.md` | typed research-run synopsis | record | retained | — |
| `packing/campaign/agendas/agenda-*.md` | mutable coordination agenda | current | maintained | — |
| `packing/campaign/explorations/X-*.md` | typed idea provenance | record | retained | — |

<!-- END GENERATED: document-map -->

The code that produces the numbers: [`sqpack.verify`](packing/src/sqpack/verify.py)
decides validity exactly,
[`sqpack.research.quench`](packing/src/sqpack/research/quench.py) is the LP-in-cell
quench,
[`cases.trump11.independent_lp_cell`](packing/cases/trump11/independent_lp_cell.py) is a
second, independent implementation of the quench’s linear program, and
[`sqsearch/`](packing/sqsearch/) is the screening annealer.

## Workflow Entry Contracts

A workflow is the purpose-and-output contract for one contiguous phase of agent work.
It is independent of the operating focus: a focus identifies the phase’s primary quality
emphasis, not the only principle that applies.
W6 may run under a Correctness focus while an exact certificate is checked, then enter
another W6 phase under Insight when the same registered question needs a creative
construction. The focus changed; the workflow did not.

Workflow selection should reduce context, not create paperwork.
Routine single-purpose work records four facts where the work is already tracked: the
workflow, bounded objective or question, intended artifact, and focused check.
No `session-NNN` artifact is required.

Use the fuller session contract only when the work crosses multiple workflow or
material-focus phases, continues autonomously beyond an ordinary checkpoint, coordinates
independently tracked delegates, supervises an expensive experiment or proof search, or
needs durable recovery and handoff state.
Each phase in that escalated record begins with its workflow and primary focus;
objective and required inputs; expected durable output and validation command; stopping
condition and fallback; and start and deadline.
Actual outcome and evidence are terminal fields recorded when the phase closes, not
placeholders invented when it opens.
The generated ledger summarizes those versioned sessions; it is not a census of every
routine task.

| ID | Workflow | Enter with | Work boundary | Durable exit | Default handoff |
| --- | --- | --- | --- | --- | --- |
| W1 | `research-survey` | A bounded question, source corpus, and identified coverage gap; or a result reported by others | Survey and source the state of knowledge, and record a reported result as reported; do not run a new experiment or turn untested connections into campaign verdicts | A pinned source packet, stable claim IDs, proof obligations, source notes, explicit conflicts, and unresolved gaps; for a reported result, its register entry at the rungs its evidence derives | W2 audits the claims; W3 may mine supported gaps |
| W2 | `factual-review` | A fixed artifact set, its sources, and the claims to audit | Correctness only; it never changes what the source claims, and writes only the confirmation it produces (replay evidence, the review, the rungs and score they support, and the register entry’s account of them) and an authorized, obvious bounded correction whose evidence and scope are unchanged; do not invent successor theory or redesign the process inside the review | Claim-by-claim dispositions, focused confirmation receipts, unresolved coverage, measured cost, authorized corrections, or defects with exact evidence; for an imported result, its derived rungs and the verified lane | W5 for measured confirmation bottlenecks; required before promoted, novel, disputed, or high-risk claims; otherwise W3 for new hypotheses or W4 for a process failure |
| W3 | `insight-iteration` | Current synopsis, idea board, ledger, negative results, and a sharp frontier | Generate explanations and hypotheses freely; do not certify them or spend an undeclared experiment budget | `X-NNN` reports and candidate `H-NNN` items with mechanism, falsifier, expected information, and limits | Codification, then W6 |
| W4 | `process-review` | Artifacts, beads, logs, checks, and a reconstructability or discipline question | Inspect ownership, handoffs, refusals, and controls; do not substitute process polish for a scientific result | Review findings, beads, and narrowly scoped contract or checker changes | W5 for a measured bottleneck or the next workflow that owns the result |
| W5 | `efficiency-loop` | A measured baseline, profile, target metric, and equivalence or validity guard | Improve time, cost, or throughput under the same regime; never relax correctness or provenance to win | Benchmark record, change or rejection, measured delta, and preserved guards | Return to the originating workflow (W2, W6 or W7) with the measured improvement or rejection; W4 if the process contract is wrong |
| W6 | `research-loop` | A registered hypothesis, fixed criterion, regime, budget, stop rule, and instrument contract | Build or repair the bounded instrument, freeze it before measurement, then use creative effort inside the registered scope to execute the smallest fair test; never change the criterion, suppress a failure, or improvise a replacement hypothesis mid-round | Frozen instrument, `exp-NNN`, raw data or proof record, verdict, regenerated views, and the next bounded question | W2 before promoted or high-risk claims; otherwise W3 or another W6 slice |
| W7 | `pipeline-improvement` | Named packing-research consumers, the smallest reusable capability or cleanup they need, controls or an independent oracle, a budget, and expected comparability impact | Add, strengthen, simplify, or repair only the bounded packing pipeline surface; do not collect a target verdict while it is mutable, optimize an unchanged implementation without a W5 baseline, or generalize beyond named consumers | Code, entry point or refactor; replayable positive and negative controls; exact validation command; cost and complexity receipt; evidence limits; and a readiness or retained-blocker decision | W2 before a new or materially changed trust boundary reaches W6; W5 if measured throughput remains the blocker; otherwise W6 |
| W8 | `documentation-pass` | A period of research that closed several commitments, the artifacts it left, and the reader-facing documents that have not caught up; or a confirmed result that warrants a review paper | Reconcile the root tier — README, tutorial, synopsis, and the conventions they cite — against the artifacts and against each other, or explain a registered result in a paper; correct, cut, reorder and clarify, but never introduce a claim the record does not already carry, and never soften a claim boundary to make a document read better | A checklist run over each root document, every drift either fixed or filed as a defect, generated views regenerated, and an explicit statement of what was checked and what was left; or a review paper with its exposition review | W2 for any claim the pass could not verify against an artifact; otherwise the next owning workflow |
| W9 | `remediation` | A confirmed defect or issue inventory, risk ordering, owning beads, and a bounded repair wave | Triage and repair defects systematically without changing scientific criteria or hiding unresolved evidence; group only compatible work and preserve each item’s independent disposition | Fixed items with regressions, contained items with evidence, rerouted evidence work, explicit blockers, regenerated defect views, and validation receipts | W10 reviews the wave and selects what follows |
| W10 | `review-planning-oversight` | A launch or checkpoint scope, source ideas and H-items, stable evidence, agenda and beads; all writers terminal for full closeout | Assess mathematical directions, codify questions, and select bounded parallel work; at terminal closeout also reconcile every outcome and document impact. Do not execute the selected successors here. | H-linked agenda commitments, priorities, prerequisites, owners and one coordinating next entry; a linked tbd plan may retain rationale. Terminal work additionally records outcomes, dispositions and documentation decisions. | The selected coordinating entry dispatches the owning workflows, including independent BCs in parallel |

### Result Import and Efficient Confirmation

A result published by others enters the record through the
[result import process](packing/campaign/result-import.md), a standard sequence of
phases and not a workflow of its own, from whichever source delivers it: an issue or a
comment, an owner’s message, the Kingbird catalogue or another catalogue, or a watched
repository. An intake pass, run when the owner asks, sweeps every source at once, and
whatever the record defers names the open bead that owns it.
That runbook owns the stages and their exits; this section says what W1 and W2 each
contribute.

W1 turns an incoming result into a reviewable source packet: maintained repository and
license, immutable source identity, precise claim and assumptions, certificate format,
and any supplied verifier.
Check the current register before assigning claim IDs; record explicit mappings when
provisional IDs collide.
Separate source assertions from results already independently confirmed.
Every imported result within the register’s scope receives a claim ID, explicit
verification (`V`), confirmation (`C`), significance (`S`) and novelty assignments under
[Epistemics](epistemics.md).
Record the significance rationale, assessment date and scorer, and explain the evidence
and limitations supporting the verification and confirmation levels.
These assignments are required at import, including when the result remains `V0/C0`;
useful tooling or a promising claim does not earn a higher verification level.
Keep each assignment attached to its precise claim, not to an entire repository or
provider. Its W2 handoff names the proof obligations, existing evidence, missing checks,
and the smallest useful next confirmation.

W2 owns correctness and efficient confirmation.
For each obligation, declare the exact acceptance condition and domain, then use the
smallest relevant check: premise audit, exact control, bounded diagnostic, or complete
replay. Keep independent mathematical review and disjoint tool work in parallel.
Reuse evidence only when its input, source, assumptions and checked scope still apply.
Report what passed, what failed or remains unresolved, which implementation was
independent, and the precise conclusion supported.
A sampled replay, diagnostic frontier, or green software test is not complete coverage.

General slow repository testing is batched at integration or release checkpoints; it is
not part of every W2 iteration.
During confirmation, run checks for the proof, changed verifier, and affected contracts.
Record broader integration debt separately without relabeling a proof-specific result as
repository certification.
Required hosted checks remain in force, but unrelated checks do not block the next
independent review.

At each W2 checkpoint, inspect the cost of obtaining the next useful result.
Separate observed analysis and coordination intervals from validation setup, exact
computation, serialization and worker idle time.
Record elapsed time and CPU or runner cost with source, workload and timing boundaries;
overlapping agent intervals cannot be added to explain wall time.
Missing timings remain unknown.
Retained receipts come before new benchmarks, and profiling overhead is distinguished
from ordinary execution cost.

Delegate a bounded W5 efficiency slice when a declared wall ceiling is missed, repeated
setup or reruns dominate, workers sit idle with queued work, or the cost of a complete
check is unknown and prevents choosing the next slice.
Keep the regular W5 cadence in
[OR-12](operating-rules.md#or-12-one-block-in-four-to-eight-is-an-efficiency-block-and-the-record-says-which);
these triggers need not wait for that cadence.
W2 retains ownership of the claim and can continue independent obligations while W5
measures the bottleneck.
The handoff names a bead, frozen workload, baseline or missing measurement, cost target,
exact correctness guards, wall ceiling, and the owning consumer to return to.
W7 can delegate this measurement while retaining ownership of pipeline readiness.

W5 chooses among less orchestration, stronger bounds, compiled exact kernels, caching,
and bounded parallelism from measurements.
Preserve the exact reference, refusals, provenance and complete-domain acceptance.
Benchmark comparable workloads with repeat samples and spread before claiming a speedup;
report negative results too.
Return a reviewed change or rejection and a reproducible measurement to the owning
workflow. Tool improvements and mathematical confirmation have separate dispositions;
neither silently closes the other’s bead.

The current W5
[validation efficiency and checkpoints plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
reviews ordinary PR feedback, full final checkpoints, detailed timing records, and
coverage-preserving cost reductions.
The [development guide](development.md#validation-loops) owns the current commands,
names, and budget semantics; historical benchmark records remain linked from the plan.

Implementation is an action inside the workflow that owns its promised result, not an
undefined handoff: W1 and W2 can make bounded research corrections, W3 can implement a
bounded exploratory derivation or visualization without spending an undeclared
experiment budget, W4 can make a narrow accepted process correction, W5 can implement a
measured optimization, and W6 can build a one-round instrument that freezes before
measurement. W7 owns reusable packing-pipeline capabilities, targeted refactors,
robustness, visualization infrastructure, and cleanup for named consumers.
W8 owns the reader-facing tier when research has moved past it, and it is a
*reconciliation* workflow rather than an authoring one — its edits answer to the record,
not to taste. Two boundaries make that real.
It may not introduce a claim the artifacts do not already carry: a document that wants
to say something new is asking for W1 or W6, not for a documentation pass.
And it may not resolve a disagreement by choosing the more readable side — where a
document and an artifact conflict and the artifact is not obviously right, the output is
a defect, because a documentation pass that quietly picks a winner is how a wrong claim
becomes the tidy one.
Schedule it after a run that closed several commitments rather than continuously; the
documents are meant to trail the record slightly, and a pass with nothing to reconcile
is a pass that should not have been opened.
Registering a result does not open one: the change that moves the record runs
[New Result Publication](packing/campaign/documentation-pass.md#new-result-publication)
itself. W8 also owns a review paper that explains a confirmed result; the paper states
nothing the register does not hold, and its exposition gets a W2 review.

W9 owns bounded repair waves over confirmed defects and issues.
It does not turn a large backlog into one undifferentiated implementation phase: risk is
ordered first, compatible defects are batched only when they share a trust surface, and
every selected item exits fixed, contained, rerouted, blocked, or obsolete.
W10 owns mathematical portfolio planning at launch and checkpoints, and full closeout
after an agenda or remediation wave.
Its [planning process](packing/campaign/review-planning-oversight.md#one-planning-block)
distills source assessments into H-items, agenda commitments, and beads.
At terminal closeout, the documentation review is a mandatory impact check over the root
documents; W8 owns substantive reconciliation when that check finds real drift.
W10 selects one coordinating entry, which can dispatch independent commitments in
parallel after the planning block closes.

`general-improvement` remains only for repository maintenance outside the packing
pipeline whose output fits none of W1–W10. It must not hide core work or a session
alternating among research, review, and infrastructure; those are separate phases.

### Switching Workflows in One Session

One phase is active at a time per versioned agent session.
Start a new phase when its purpose, primary focus, or bounded slice objective changes.
A focus-only change repeats the workflow name and is a phase boundary, not a workflow
switch. A momentary shift in emphasis is not a phase.
A renewed slice may repeat both workflow and focus, but it must close the prior slice,
change the objective, and state the new fact that justifies another clock.
An orchestrator may switch or renew at a planned checkpoint, after a concrete evidence
checkpoint, on a user request, or because the active premise was falsified.
It closes the old phase first with status, evidence, stop reason, and next action; then
it declares the new workflow, primary focus, objective, expected output, validation,
kill condition, fallback, start, and deadline.
It does not relabel mixed work after the fact.

Sessions 001–008 predate this workflow vocabulary.
Their v2 phase rows are explicit retrospective reconstructions from the durable session
record, not evidence that those workflows, focuses, clocks, or transitions were declared
contemporaneously. Current and future phases are declared before work begins.

The normal research cadence is not a mandate to traverse every workflow:

```
W1 research-survey ──> W2 factual-review ──> W3 insight-iteration
                                               │
                         missing reusable tool v
W4 process-review ──> W7 pipeline-improvement ──> W2 ──> W6 research-loop
        │                    │                              │
        └─ accepted repair ──┘        W5 efficiency-loop ──┘
                         promoted/high-risk result ──> W2 ──> W3

launch/checkpoint ────> W10 review/planning/oversight ──> coordinated parallel work
W1–W9 terminal work ──> W10 terminal closeout ──────────> selected coordinator
confirmed defect wave ──> W9 remediation ────────────────┘

result by others ──> W1 import ──> W2 validate ──> publish ──> answer the author
```

At any checkpoint, the human operator may choose the next phase, narrow the question, or
stop. Long autonomous sessions use the same rule; autonomy changes the duration and
controller, not permission to blur contracts.

### Current Handoff

The prepared
[eight-hour X-052 continuation](docs/project/specs/future/plan-2026-10-10-n17-eight-hour-proof-block.md)
is owned by BC-455 / `think-wnbr` under BC-418. Its
[agenda-046](packing/campaign/agendas/agenda-046-n17-eight-hour-proof-block.md) is
paused pending launch.
Mathematical distance toward a complete proof is the objective: two Astra authors pursue
nonterminal exclusions and capture/terminal mathematics, with independent Astra review.
GPT-6.1 Sol implements the selected proof tools; repeated confirmation receives a
bounded support allocation.
The
[three-block session plan](docs/project/specs/future/plan-2026-10-10-n17-three-block-session.md)
maps two conditional further eight-hour blocks, each replanned from the preceding
block’s evidence and recorded with fresh session clocks.
The next entry is W10 launch selection with real session clocks and resource checks.
No experiment has started under this agenda.

The
[6 October W3 consolidation](docs/project/reviews/review-2026-10-06-n17-w3-consolidation.md)
reconciles the exploration with the results below.
BC-418 (`think-tmz6`) remains the n17 program owner.
The immediate certification handoff is recorded below; subsequent mathematical work
follows the reviewed W3 memo.
It preserves every frozen experimental criterion and the held-control decision; no new
target run or mathematical verdict belongs to that consolidation.
The
[ten-hour launch plan](docs/project/specs/done/plan-2026-10-06-n17-ten-hour-session.md)
selects BC-430 / `think-ipel` under BC-418, with Astra for mathematical strategy and
GPT-6.1 Sol for engineering, review and tracking.
[Session 184](packing/campaign/agent-sessions/session-184-n17-proof-contracts-and-instruments.md)
stopped at16:59:25Z on7October after research ended16:08:33Z. Current-source
certification remains pending; the planned deadline was17:08:33Z. Its official partial
cost receipt ends16:57:26Z with three live sessions, so later publication is outside
that cutoff. The
[final checkpoint summary](packing/campaign/agent-sessions/session-184-final-checkpoint.json)
preserves failed predecessor/push runs and scoped reconciliations.
CI runs beside the research.

The current census is 28,528 states in 3,636 orbits under 72 admissions, with the
endpoint preserved and the distance-2 stratum at 94 orbits (736 states), since
[exp-317](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-317-h341-n17-issue-472-kernel-admission.md)
admitted issue 472’s twelve kernel certificates.
exp-259 confirmed the complete partition of the 58-admission census.
exp-260 completed56numerical evaluations but remains inconclusive.
exp-261 accepted conditional feature forcing; exp-264 accepted the conditional apex
after a serialization-only repair, preserving blocked exp-262. exp-263 accepted one
closed all-owner angular patch.
These results discharge declared local components, not global capture or complete
annulus coverage. The
[proof-interface packet](docs/project/research/research-2026-10-07-n17-proof-interfaces-and-lp-contract.md)
states their premises and the widened-slider gap.
The next slice prepares a current-source full17 endpoint control and an actual
admitted-tail test while Astra develops a structural contact-chain cone.
n11 first-round readiness is a separate known-case control.

Session183 remains the most recent completed session:

[Session 183](packing/campaign/agent-sessions/session-183-n17-draw-31.md) ran the one
state of BC-428’s draw that exp-257 never reached, draw 31, under BC-429 and exp-258,
with exp-257’s recipe unchanged from the clean run worktree at `cebb5d15a`. It stopped
with its resource rollups withheld (`think-h8oz`); the hosted fast run of its close
commit certifies it.

- **Certified residue.** Draw 31 closed in 577 s of wall and passed the standing kernel
  verifier in full in 266 s; `s183-bc429-u31` is admitted, and the census is 36,784
  states in 4,685 orbits under 58 admitted entries, the endpoint surviving.
- **Accepted.** exp-258, on its criterion
  ([exp-258](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-258-h275-n17-draw-31.md)).
  Every one of BC-428’s 31 draws now has a verdict, and 26 of its 29 counted draws
  closed. H-275 remains an open question.

The session before it:

[Session 182](packing/campaign/agent-sessions/session-182-n17-overnight-lanes.md) ran
BC-418’s n17 overnight lanes from the clean run worktree at `cebb5d15a`, admitting each
closure on the standing kernel verifier’s full pass.
It stopped at its deadline, its resource rollups withheld because they carry model
identifiers (`think-h8oz`); a hosted fast gate at `b68744cba` (PR 379) later certified
its handover.

- **Certified residue.** 126,168 states in 15,953 orbits fell to 36,792 states in 4,686
  orbits under 57 admitted entries, the endpoint surviving, counting u29, admitted after
  exp-257’s verdict.
- **Accepted.** H-267 is confirmed: the entries of arity at most seven leave 8,191
  orbits
  ([exp-251](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-251-h267-n17-overnight-flag-certification.md)).
  H-264 and H-274 are accepted
  ([exp-252](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-252-h264-n17-overnight-per-state-price.md),
  [exp-253](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-253-h274-n17-stalls-under-adaptive-rows.md)).
  Each of the three was confirmed with corrections by its W2 review.
  H-275 is accepted on a round stopped by its clock, and its W2 review confirmed it with
  corrections: 24 of 27 counted draws closed, 25 of 28 counting u29
  ([exp-257](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-257-h275-n17-unsampled-strata.md)).
- **Unresolved.** H-273: all 95 distance-2 orbits were searched and none placed
  ([exp-255](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-255-h273-n17-distance-two-survey.md)).
  [exp-254](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-254-h267-n17-second-tranche-flags.md)
  is unresolved for H-267; its eight arity-8 closures count in the census.
- **Held for the owner.** Lane K’s target 2 and BC-426’s two re-runs, closed and
  verified in full but held on BC-423’s control receipt; the branch-and-bound queue,
  stopped as miscalibrated; #360’s merge.

Before it,
[Session 167](packing/campaign/agent-sessions/session-167-n17-parallel-lanes-after-route-review.md)
merged PR 283 onto current main and ran BC-406’s lanes, plus the follow-ups their
results selected.
Every verdict rests on an independent review and a clean committed-tree
run.

- **Accepted.** H-258, the common-core stress, is accepted
  ([exp-242](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-242-h258-n17-core-stress.md)).
  H-265 identifies the certified side with the catalogue’s irreducible degree-18
  polynomial
  ([exp-245](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-245-h265-n17-catalogue-polynomial.md)).
- **Rejected.** H-262: R068’s charge at the cap excludes nothing, and one symmetric
  linear per-cell floor vector leaves at least 30,966 orbits whatever the charge
  ([exp-243](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-243-h262-n17-charge-floor-pilot.md)).
- **Unresolved, each with a stated closing item.** The local minimum modulo sliders is
  certified at radius $1/5000$ over a declared slider box, worst ratio $0.926$, but the
  claim names the whole physical slider domain, and H-268 owes the bound
  ([exp-244](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-244-h261-n17-local-minimum.md)).
  A 24-cell capacity-one cover is certified with 43,593 orbits, against 7.7 million on
  the H259 grid, but the endpoint family realises a second state through an overlapping
  cell
  ([exp-246](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-246-h266-n17-capacity-one-cover.md)).
- **Replanned.** n11’s focused radii were of the n17 scale, so capture is priced as
  logarithmic in the radius
  ([capture review](docs/project/reviews/review-2026-10-02-n17-capture-feasibility.md)).
  The global half’s next engine is isolated sub-pattern exclusion on the minimal cover
  ([design review](docs/project/reviews/review-2026-10-02-n17-bulk-exclusion-design.md)).

No bound, frontier field or open status changed.

[Session186](packing/campaign/agent-sessions/session-186-n17-mathematics-and-efficiency.md)
stopped at 05:59:45Z with current-source certification pending.
Its conditional regional and case restrictions remain scoped; all 95 ordinary
distance-two orbits remain open.
Exp313/314 identify 102/114 proper pair constraints, without solving a shared-centre LP
or proving ordinary exclusions.
C2 FULL replay stopped incomplete on the RSS query guard; no FULL receipt or admission
follows.
The reviewed first-eight shared-centre pilot and PR410 ordinary-container parity
pilot are future work, with separate endpoint and native-adoption controls.

**Selected next entry:** `think-7hy3`, the owed full current-source checkpoint
certification.
Preserve the failed101-step predecessor and61-step push runs, their skips,
the separately passing repairs and all source scopes; no full current-source PASS is
claimed. The coordinator and n17 program remain open while this debt remains.
The reviewed W3 mathematical handoffs stay planned: complete partner-pose coupling
against exp288 and measured same-object exact-replay profiling, with endpoint-family
retention and no automatic target.
Incomplete exp284 geometry remains unusable.

Session 168 ran BC-418’s lanes.
Its record is not yet written and will take session-181 (`think-wcqs`). Hosted
certification of Sessions 166 and 167 passed again on this branch at `c0941ba4e`
(Packing validation run 37247106436).

- **Accepted.** H-266, on the unique-state 24-cell cover
  ([exp-247](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-247-h266-n17-unique-state-cover.md)):
  43,593 orbits, with the family in one state.
  H-268
  ([exp-248](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-248-h268-n17-local-half-composition.md)):
  square 6’s cell bounds every slide inside a widened box $B_W'$, over which the local
  theorem passes. The local half is therefore the capture-target theorem of the
  [composition review](docs/project/reviews/review-2026-10-02-n17-local-half-composition.md).
  H-261 stays unresolved as worded.
- **Admitted.** Four exclusions, each by an independent or standing verifier’s full
  pass. W7 was closed by the kernel and A by an interval branch and bound
  ([exp-249](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-249-h267-n17-first-certified-sub-patterns.md)),
  then flag 3 (SW9, arity 9) and the whole residue state N1
  ([exp-250](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-250-h267-n17-standing-verifier-admissions.md)).
  Their verifier at `25c1cdef6` carried the closed-cover defect class found the same
  day; neither defect was reached on them, and the fixed verifier re-passes both
  ([verifier-rewrites review, §6.2 and §6.5](docs/project/reviews/review-2026-10-03-n17-verifier-rewrites.md#65-re-verification-with-the-fixed-verifier)).
  The certified census is 126,168 states in 15,953 orbits.
  The selector’s finish-stage recheck placed one of its 90 flags (an arity-8 false
  flag), so 87 flags stand uncertified.
  If all of them certify, 2,197 orbits remain.
- **Measured.** The
  [residue survey](packing/campaign/explorations/X048-session-168-pilots/README.md)
  finds no sampled state feasible at the cap; each needs its own failing sub-pattern of
  arity 8 to 15. Flag 2 (arity 9) stalled at 1,152 adaptive rows, and its 2,304-row
  check stopped incomplete at its time ceiling.
  Its [diagnosis](docs/project/reviews/review-2026-10-04-n17-flag2-diagnosis.md) reads
  it as a true pattern held by west-wall row losses.
  Capture pilot 1 met its falsifier, which the
  [after-pilot review](docs/project/reviews/review-2026-10-02-n17-capture-after-pilot.md)
  found producer-limited.
  Pilot 2, with rows allotted by need, met that review’s sharper falsifier at round 17:
  no position contracted.
  Lane R9’s reading is not yet written.
- **Infrastructure.** Standing verifiers gate the census, and the streamed kernel
  verifier (`601bbf110`) is admitted.
  The 92 certificate objects (112,285,110 bytes) are hosted outside Git under OR-18 and
  listed in `packing/hosted/n17-x048-session-168-certificates.yaml`. Their release
  exists and awaits the uploads, which the cloud environment’s egress refused
  (`think-jhgi`). Lanes F1 and F2 wrote the two cost-reduction reviews.

No bound or open status changed.
The frontier page now records H-265’s identity (`think-yjgk`).

In flight under `think-tmz6`:

- R9 and the capture route (`think-g2qn`);
- flag certification (`think-j6qy`);
- the census’s flag list after the recheck, and the residue-universe sweep
  (`think-gygy`, paused at chunk 61 of 848);
- the H-264 pilot (`think-e17c`);
- the compiled checker (`think-ui2y`);
- closing the session (`think-wcqs`).

This branch’s Session 168 is a working label.
Main’s Sessions 168 and 169, below, hold those ids, and the open drafts claim
session-170 to session-180, so its record takes session-181.

#### Session 168: Families, the T-007 Correction and T-087

[Session 168](packing/campaign/agent-sessions/session-168-known-best-families-and-shading.md)
answered the owner’s four questions about the $n = 1..324$ atlas in
[X-049](packing/campaign/explorations/X-049-families-shading-and-the-large-n-limit.md):
the families were never classified by $n - k^2$, light green squares are geometry rather
than arithmetic, an exact regularized layer darkens them on the homepage toggle, and the
pattern set at large $n$ is open.
Its literature lane found Nagamochi 2005’s Lemma 1 false, so T-007 is `V0` and 287 case
records were re-grounded with dated corrections and defect D-516: 233 open floors fell
to Karakuş’s general bound (T-083), $s(k^2-1) = k$ rests on Karakuş (T-084),
$s(k^2-2) = k$ on chelokot’s Lean proof replayed here with an axiom receipt (T-086), and
$n = 37, 61$ on Bašić and Slivková’s piercing bound (T-087). Floors that correct
Nagamochi’s work say so on every surface, as “corrects Nagamochi 2005”. Merged on 3
October 2026 with main’s replayed certificates and covers (T-066 to T-079, and T-062 to
T-064 raised to `V3/C3`), 45 of those floors moved higher, $n = 37$ and $61$ among them,
so T-087 stays registered and holds neither; the second merge that day, with T-080 and
T-081, raised five more at $n = 101$ to 105, and the third, with T-082 and the replays
that raised T-073 and T-076 to `V3/C3`, one more at $n = 82$, so 187 open floors rest on
Karakuş and 219 carry the tag.
Its open item is the owner’s restoring commit for the withheld model labels
(`think-wqfw`); its result identifiers, first T-066 to T-070, then T-080 to T-084 and
then T-082 to T-086, were renumbered T-083 to T-087 when main took T-066 to T-082. The
selected next entry above is unchanged.

#### Session 169: One Record per Line for Retained Results

[Session 169](packing/campaign/agent-sessions/session-169-retained-result-layout.md)
answered the owner’s question whether PR 305 should be 275,273 lines.
Most of it was generated data in indented JSON, one scalar per line, so a shared writer,
`sqpack.retained_json`, now writes retained results one record per line, and PR 305 adds
102,197 lines with no value changed.
PR 323, stacked on it, moves 31 more retained results onto the writer (1,480,449 lines
to 155,443) and adds a check that holds every tracked JSON file over 5,000 lines to the
layout or names its exemption.
Squashing would save 0.5 MB of a 950 MB repository that is 87% PDF, gzip and PNG, so the
history stays, and the repository’s growth is left to four owner decisions.
The selected next entry above is unchanged.

#### Previous: Session 166 n17 Route Review

[Session 166](packing/campaign/agent-sessions/session-166-n17-route-after-pr265.md) ran
a W10 checkpoint on the merged PR 265 record with two Fable extra-high lanes.
The [route review](docs/project/reviews/review-2026-10-01-n17-route-after-pr265.md)
holds the assessment, the evidence status and the reading order for the next agent.
Neither lane found a mathematical error.
In exploratory checks the stalled H258 stress is valid, and the kernel of its 52
positive rows is exactly the six slider and rattler directions, so the local theorem
needs no second-order analysis.
Its first-order radius estimate is $3\times10^{-4}$. The global half has a census and no
exclusions; settled-case cuts alone leave about 7.7 million of the 20,155,518 orbits.
The conditional minimum holds only for sides in $[4.675,4.676]$ and cannot be the
terminal theorem; the morning report and projection review carry dated scope notes.
No bound, frontier field or verdict changed.

Its selected entry was `think-c7kv`, the BC-406 coordinator.
It dispatches three disjoint lanes in parallel: BC-402 repairs the H258 identity proof
(then BC-407 proves H-261, the local minimum modulo the slider cone); BC-408 measures
H-262, the survivors under settled-case cuts and conditional charge floors; and BC-409
identifies the endpoint with the catalogue polynomial (H-265). BC-410 and BC-411, which
now owns the re-scoped `think-11ma`, wait for BC-408. Session 166 stops with hosted
certification pending under `think-od9c`.

#### Previous: Session 165 Post-optimality Overnight

[Session 165](packing/campaign/agent-sessions/session-165-post-optimality-overnight.md)
completed seven independently reviewed n17 rounds: exp-235 through exp-239, exp-240 and
exp-241. The known packing now has a certified exact chart endpoint and an attained
minimum under explicit orientation and directed-projection premises.
The verified outward upper ceiling is 4.6755300936045509516342148538535054; the lower
bound 4.66044 is unchanged.
Unrestricted local and global optimality remain open.
The mixed-capacity cover has 161,100,756 necessary occupancy states; its
closed-assignment D4 quotient has 20,155,518 orbits, with no geometric case excluded.
H258 stopped after three preparation failures without a target stress verdict.
The [morning report](docs/project/reviews/review-2026-10-01-post-optimality-morning.md)
records the mathematics, independent-checker boundaries, costs and remaining gaps.

Session 165 selected `think-11ma`, a small exact geometric-exclusion pilot below the
certified endpoint. Session 166 re-scoped it to a cap at or above the endpoint, as
BC-411.

#### Previous n11 Intake and Verification

**T-060 is machine-checked at `V3/C3/S5` under the current epistemics rubric.** Its
historical `V4/C5` label did not denote human referee confirmation.
The
[Queuingtheorydotcom/11SquaresOptimal](https://github.com/Queuingtheorydotcom/11SquaresOptimal)
proof gives $s(11) = T$, Trump’s exact side.
The [retained packet](packing/resources/web/n11-optimality-2026-09-29/README.md) pins
the source and independent exact replays; the
[review](docs/project/reviews/review-2026-09-29-n11-optimality.md) audits the full
mathematical composition, including all 2,180 exclusions, ten capture nodes, local
isolation, and the exact witness.
The publisher’s four cached final-state digests are stale; our acceptance rests on fresh
source-bound geometry, not those cached results.
On 2026-10-06 the
[Lean 4 formalization](packing/resources/web/queuingtheorydotcom-n11-lean-2026-10-06/README.md)
of the proof, `ElevenSquare.optimality` in Queuingtheorydotcom/11SquaresFormalized,
announced as formalized with Astra and Claude, entered the record as the source’s
reported proof-assistant evidence.
The statement audit reads its theorem as exactly T-060’s claim; the source reports that
its full verification run, resumed from earlier receipts, passed with Lean’s compiler
trusted for 13,308 `native_decide` axioms; and the statement closure and upper half were
built here. It moves no rung until a complete build the record can rest on and a human
expert’s review of the formalization are retained.
T-037’s verified $s(11) > 31/8$ and T-059’s reported row-minimum equality retain their
separate scopes. PR 246 merged with the verified result; the next handoff is a bounded
fresh-ensemble replay entry point.

The n = 11 papers form one series, read in order
([plan](docs/project/specs/done/plan-2026-10-05-n11-explainer-series.md)):
[Part I](https://squaremath.org/papers/n11-lower-bounds-explainer.html), the project’s
lower bounds T-018, T-025 and T-026;
[Part II](https://squaremath.org/papers/n11-threshold-bound-review.html), a review of
Overbeck’s $s(11) > 31/8$ (T-037), its k-of-m charges, shrunken parents with strict
cores and exact sweep
([source](packing/devtools/templates/n11-threshold-bound-review-article.md)); and
[Part III](https://squaremath.org/papers/n11-optimality-review.html), the
[dedicated optimality paper](packing/devtools/templates/n11-optimality-review-article.md),
which explains that complete argument from first principles.
Its
[simplification review](docs/project/reviews/review-2026-09-30-n11-expository-simplification.md)
consolidates the proof dependencies and geometric invariant without removing required
cases, branches or checks.
The [rendered paper](https://squaremath.org/papers/n11-optimality-review.html) and
[PDF](https://squaremath.org/papers/n11-optimality-review.pdf) include the exact center
cover, occupied mask and capture ancestry, with the implementation-sharing and
fresh-replay limits stated beside the verification record.

The following paragraphs retain the previous intake handoff as an execution record.
It placed tooling and efficiency off the proof’s critical path, then assigned
**think-uz2x** to simplification and **think-08pw** to the separate n11 explainer.
The
[Session 164 plan](packing/campaign/agent-sessions/session-164-upstream-merge-and-certification.md)
records parallel lanes, bounded checks and integration debt.

[Session 163](packing/campaign/agent-sessions/session-163-native-bounds-and-census.md)
completed the reviewed rectangle-bound, refinement, and T-059 receipt-admission slices
on PR 246. The merge with `main` and hosted fast-tier certification are complete.
The
[dependency map](docs/project/specs/active/plan-2026-09-29-native-rectangle-verification.md#continuing-work-and-bead-dependencies)
separates these engineering slices from complete certificate replay, global counting,
ceiling repair and accelerated-verifier validation.
These slices do not promote a packing bound.

[Session 162](packing/campaign/agent-sessions/session-162-wand125-tools-intake.md)
initially closed the intake of Hosono’s tools, native rectangle-verifier prototype and
documentation slice with explicit certification debt, since discharged by the hosted
fast checkpoint. The implementation and review are published in
[PR 246](https://github.com/jlevy/squares/pull/246). Required CI and the
certificate-page workflow passed at `c621b845f` and the documentation follow-up
`c5490f783`. The full deferred checkpoint also passed on the unchanged implementation at
`c621b845f`. No complete retained external rectangle certificate has been independently
verified.

**Previous n11 follow-up:** `think-e2ot`, build the bounded fresh-ensemble replay entry
point while preserving the accepted historical evidence.
The later mathematical entry is `think-bmf3`, W7: design and cost a whole-angle
traversal using the measured refinement result, before a complete external rectangle
replay. The
[two-level diagnostic](docs/project/specs/active/plan-2026-09-29-native-rectangle-verification.md#two-level-refinement-result)
evaluated all 268 children and closed 15 of 67 depth-capped parents in 8.994 seconds.
The other 52 parents and 11 originally queued boxes remain outside a complete proof.
The earlier corner comparison’s zero new threshold crossings remains a negative result.
Complete external-certificate coverage remains required before assigning independent
confirmation to that rectangle certificate.
T-059’s complete source-row equality remains open; the identical point certificate’s
global packing proof is already established as T-037 V4/C4. No frontier bound was
promoted.

[Session 151](packing/campaign/agent-sessions/session-151-low-n-review-and-first-party-n17.md)
asked again what improvement is left at low $n$ and moved one bound.
The frozen `T-025` threshold atoms re-certify at the 2880-step net, where the crossing
shrink does not rise, so the dilation-limit supremum rises to
$955000 \cdot \sqrt{2073600042893309449}/359341754646249 = 3.826997548829544$,
$+0.00055$ over `T-026`. Both retention routes accept the frozen bytes and agree at
exactly 1, and the limit record is replayed and written.
Session 151 deliberately left the register entry unwritten, which is why that session
remains stopped with certification debt rather than being rewritten after the fact.
PR 221 later registered the result as T-033; Session 154 reconciles it with the stronger
external $s(11) > 31/8$ bound.
Four cells returned measured negatives with witnesses — the $n = 17$ triples and the
parent-centre restriction are both load-bearing, re-pricing that support is capped at
about $+0.0034$, and the first grid-capable search at $n = 12$, $20$ and $21$ returned
the grid exactly on every run.
Its `X-042` contradicts `X-041` in nine places, and the block corrected itself three
times, including reverting an `H-228` refutation that an adversarial lane caught after
it had been pushed.

[Session 150](packing/campaign/agent-sessions/session-150-n17-consolidation-and-correctness.md)
landed the agenda-040 overnight stack and the n = 17 intake on main, repairing four
confirmed review findings at the integration point rather than after it, and left the
session’s own analysis as records: `X-041`’s ranked slate and the 2026-09-21
derived-artifact currency review.
It also replayed and reviewed a fifth external n = 17 value, Overbeck’s $461300/99853$,
which reproduced byte-identically through both of its own checkers and drew no Blocker
and no High from an adversarial proof review.
That artifact is retained at V4/C3 with C4 blocked, and **no bound moved for it**: the
registered n = 17 lower bound is `T-032` at $461300/99999$.

Three process defects came out of the block and are tracked rather than worked around:
`think-fqut`, where GitHub’s stacked-PR merge orphans declared gate commits;
`think-qsn2`, where `check_session_gate`’s verdict depends on the clone’s fetch depth;
and `think-3umt`, where a record authored terminal can never earn its first receipt.

**[Session 152](packing/campaign/agent-sessions/session-152-external-density-and-n11-review.md)**
retained and reviewed the complete external n11 threshold, rectangle-density and point
certificate packet. Complete source replays and mathematical audits support 19 newly
audited verified-field improvements, and the session corrects n17 to the stronger
Overbeck bound already replayed and reviewed in Session 150, for 20 promotions in all.
The n11 and n17 paired source checkers each share one event-cell method, and the density
global decision remains the source C++ method, so the adopted evidence is stated at C3
rather than C4. The density continuation driver’s wrong-count and stale-side imports are
a High defect in that admission path; the separately checked fixed certificate files
remain valid. The scoped pre-push at clean commit `819ade7` timed out in reachable
behavioral tests with no emitted assertion failure; its retained receipt is diagnostic,
not certification. The closure is certified at reachable branch commit
`819ade7ca8afbe634a6ee54f215f0878f5674031` solely by the
[hosted five-job full gate](https://github.com/jlevy/squares/actions/runs/35784995867).

**[Session 153](packing/campaign/agent-sessions/session-153-native-n11-parent-core.md)**
completed the independent adaptive parent-core audit.
All 12,028 rows certify with the admissible parent-centre domain, strict core
containment, and bounded site and feature tables.
The full proof remains pinned to clean `c183cc9ab`; PR 223’s final records at
`22671c5e6` merged into `main` without changing the 19 frozen proof inputs.
This supplies C4 confirmation by a method independent of the source implementation.

**[Session 154](packing/campaign/agent-sessions/session-154-pr221-pr222-reconciliation.md)**
reconciled PR 221 with the final PR 222 head.
T-033 and its three evidence records remain the retained first-party 2880-step rung,
while the external strict $s(11) > 31/8$ result remains the current case bound and all
twenty promoted fields remain current.
BC-373 is complete on the retained T-033 receipt and full-gate evidence; Session 151
stays stopped as the historical record of its cutoff.

PR 224 is merged.
**[Session 155](packing/campaign/agent-sessions/session-155-w3-proof-directions.md)**
publishes the owner’s W3 frontier review as PR 230: three reviewed explorations, three
diagnostic tools, seven original receipts and 31 shaped idea rows.
It changes no bound or registered hypothesis.
Ordinary PR checks and the exact-head five-job full checkpoint passed.
Session 154’s earlier `think-vx26` selection remains a bounded publication gap: render
T-033’s missing standalone claim document from the retained result and evidence records.
`think-tzg7` owns the frozen producer-provenance limitation, `think-380b` owns the
broader significance rubric, `think-ck07` owns a second complete density-verification
method, and `think-c0xc` owns the continuation-driver admission guard.

**[Session 156](packing/campaign/agent-sessions/session-156-w3-overnight-n11-settlement.md)**
answered that prioritization overnight, stacked on PR 230 as PR 231. Four reviews of
X-043 to X-045 found no fatal error and changed what counts as progress at n11: with
$s(11) > 31/8$ known, closing the gap to Trump’s $U$ is the whole problem, and no
counting certificate can prove equality there.
[X-046](packing/campaign/explorations/X-046-n11-settlement-program.md) therefore lays
out a ladder of restricted-family theorems, and
[X-047](packing/campaign/explorations/X-047-low-n-angles-after-the-parent-core-advance.md)
maps where the additive route dies at each low $n$;
[agenda-042](packing/campaign/agendas/agenda-042-overnight-n11-settlement-and-low-n-angles.md)
registered H-236 to H-241. **One bound moved:** T-034, $s(21) \ge 122/25$, from a
window-free point certificate that a Fable max review accepted on three routes.
At n11, rung 0 of the ladder (Trump globally optimal at its own angle) closed 198 of 256
subtrees on $1.19 \times 10^8$ nodes with every checked certificate accepted and no leaf
below $U$; the tree is about a thousand times X-046’s estimate, so rung 1 needs a
stronger relaxation.
The capture-radius route is exhausted at the BC-199 modulus, and a descent-filtered
census found no third-orientation minimum below Stromquist’s value but two new minima
within $U + 0.02$. The n12 ceiling run ended unsettled, and the ParentClip build never
opened: the harness session quota stopped every agent from about 03:15 to 08:45 PT.
Session 156 is closed and certified by hosted full run 35960673750 at `a08ce5289`.

**[Session 157](packing/campaign/agent-sessions/session-157-n11-rung0-overnight-cpu.md)**
spent one night of CPU on registered work, stacked on PR 231 as PR 233. **Rung 0
closed.** The last 58 subtrees ran with the unchanged frozen instrument and the
independent reader accepted the complete tree: 119,556,859 leaf certificates, three
Trump-degenerate leaves, no unresolved leaf
([exp-232](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-232-h236-rung-zero-closed.md)).
`H-236` is confirmed: at Trump’s own angle, no packing of eleven unit squares beats $U$,
the first optimality statement with an equality case for a family containing Trump’s
packing (Stromquist 2003’s $0^{\circ}$/`45°` bound is an earlier restricted-orientation
statement), pending BC-241 for the local theorem its terminal leaves use.
The n12 cutting loop converged at $11.980175 < 12$, rejecting `H-241`
([exp-233](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-233-h241-n12-ceiling-settles-below-12.md)).
D-508 corrects exp-231’s certificate count, which had included branch nodes.
Hosted full run 36003435328 certified the closed session.

**[Session 158](packing/campaign/agent-sessions/session-158-n11-rung0-lock-in-and-rung1-pilot.md)**
locked in rung 0 and priced rung 1, stacked on PR 233 as PR 234. A Fable max review
accepted the closed tree, and it is registered in two parts: `T-035`, the
machine-verified reduction of every packing in the family to Trump’s ball (`V4/C5`), and
`T-036`, the composed theorem that Trump is optimal at its own angle, with equality only
at Trump (`V3/C2`, the minimum of its parts).
BC-382 closed BC-241 with a full radius-generator replay and a method-distinct control,
so BC-240’s first clause is verified and exact.
The 8 GB certificate tree is archived off-repo with its SHA-256 manifest in the record.
The rung-1 pilot
([exp-234](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-234-h242-rung1-pilot.md))
ran eighteen boxes away from Trump’s tilt: none closed at 150,000 nodes per subtree, and
every one closed about two-thirds of its measure for about four million nodes whatever
its width or tilt. Rung 1’s cost is in the fixed-angle centre enumeration, so a stronger
per-node bound comes before H-112. Hosted full run 36075268969 certified the closed
session.

**[Session 159](packing/campaign/agent-sessions/session-159-n17-guzhou-r052-intake.md)**
took in Guzhou0806’s R052, $s(17) > 231001/50000 = 4.62002$, built on Overbeck’s
architecture. All four of the source’s replay modes pass here, both full sweeps
reproducing its row ledgers exactly, and a Fable max review found no mathematical defect
([review](docs/project/reviews/review-2026-09-25-n17-guzhou-r052.md)). It became the
verified n = 17 lower bound at `V4/C3`, until Overbeck’s `v1.1.0` $232001/50000$
superseded it on 27 September; the native interval route refuses it at its engine
ceilings, so there is no method-distinct decision yet.
A planning block then asked what R052 and the closed rung 0 make possible
([plan](docs/project/specs/archive/plan-2026-09-25-after-r052-planning.md)). At n = 17,
R052’s certificate is nearly saturated, so a first-party increment of $10^{-4}$ is not
worth building; an unreviewed lemma says a triangle-free overlap family of 34 squares at
side $S$ caps every capacity-one certificate at $S$, which a cheap search can price.
At n = 11 the retained trees show the separating-axis LP reaches any target until about
twenty pairs are fixed, so BC-384 waits on a tilt-profile census and a two-class
counting certificate.
Agenda-042 gains BC-386 to BC-391 and H-243 to H-247. Hosted full run 36121001128
certified the closed session.

**The 27 September planning block** (BC-392,
[plan](docs/project/specs/archive/plan-2026-09-27-after-4640020-overnight.md)) followed
Overbeck v1.1.0’s $s(17) > 232001/50000 = 4.640020$ and Hosono’s rectangle certificates
for n = 18 to 78. Every atom of v1.1.0 has capacity one, so the certificate itself
refutes H-243’s $4.63$ family and the ceiling search moves to $4.65$ in clique-weighted
form (H-248); a reweighting of its dictionary is worth of order $10^{-3}$ in charge, an
unmeasured amount of side (the
[lemma check](docs/project/reviews/review-2026-09-27-plan-4640020-lemma-check.md)
withdrew the plan’s $+0.006$ cap).
BC-386 is superseded by BC-393, the same cap lift aimed at v1.1.0 through a
winning-subset atom; BC-391 is superseded by Hosono’s $4.985$. The overnight queue is
BC-390 on eight workers beside rectangle-density ladders at n = 82 and n = 50 (BC-394,
H-250 and H-251) and n = 12 (BC-395, H-249), the rows the external certificates left
weakest; BC-393, BC-388 and BC-387 follow their day builds.
evand/square-packing’s claims ($s(32) = 6$ by a zero-margin closed cover, $s(12) \ge
3.968616$, $s(21) \ge 4.995$), reviewed and registered by other lanes, retarget H-249 to
$3.99$ and add BC-396 (H-252): the same cover carried upward to $n = 45$, side $7$.

[Session 160](packing/campaign/agent-sessions/session-160-n17-4640020-evand-wand125-intake.md)
took in Overbeck’s $s(17) > 232001/50000$ at `V4/C3`, Evan Daniel’s $s(32) = 6$ at
`V4/C1` with $s(12) \ge 15680/3951$ and $s(21) \ge 5000/1001$ at `V4/C3`, and Hosono’s
rectangle bounds for n = 18 to 78, each after a Fable max review, and contained D-509’s
explainer PDF wobble on PR 235.

[Session 161](packing/campaign/agent-sessions/session-161-wand125-update-and-sept-28-intake.md)
took in Hosono’s 28 September update and what it pointed to: Guzhou0806’s
$s(17) > 116511/25000$ (T-043), Evan Daniel’s mixed covers for $s(21) = 5$ and
$s(45) = 7$ (T-052, T-053), Hosono’s point-only routes to both (T-054, T-055) and his
reported $s(50) \ge 37/5$ (T-048), each after a Fable max review, and recorded the
retained `zmx2` run as a second method for $s(32) = 6$ (jlevy/squares#245). It stopped
at 07:12Z with the complete `zm_mixed.py` re-sweeps unfinished, so its handover is
uncertified and named under `think-l6la`.

**Selected next entry at the Session 161 cutoff:** `think-l6la`: the complete
`zm_mixed.py --d4 --cert-mode` re-sweeps for $s(21)$ and $s(45)$, recorded, raising
T-052 and T-053 to `C4`.

**Selected next entry at the Session 160 cutoff:** `think-7c17`, BC-390: the widened n =
11 rung 0 box on eight workers overnight, with BC-394’s rectangle ladders
(`think-pr2b`), the 41 queued replays of Hosono’s certificates and Evan Daniel’s $s(32)$
full sweep on the remaining workers; BC-393 (`think-0rbj`), BC-388 and BC-387 follow
their day builds.

**Selected next entry at the Session 159 cutoff:** `think-amx8`, BC-386, since stopped
in favour of BC-393.

**Selected next entry at the Session 158 cutoff:** `think-ggk5`, BC-384, now blocked on
BC-388 and BC-389.

**Selected next entry at the Session 157 cutoff:** `think-6w2y`, BC-381, the closed-tree
review, fulfilled by Session 158.

**Selected next entry at the Session 156 cutoff:** `think-ie35`, BC-375, finishing rung
0\. Run the 58 wall-cap subtrees with the unchanged Amendment 1 bytes and then the
reader over the whole tree; the index list is in `exp-231`’s retained summary and the
5.5 GB tree sits in the Session 156 worktree’s `attic/rung0/`, outside the record.
Deferred behind it: a stronger per-node relaxation for rung 1, a second-order-exact
isolation theorem (idea 246), `think-m9iz` (ParentClip, for n21 at 4.9 and n18 at 4.70)
and `think-xmm4` (the n12 ceiling with a converged row loop).
The owner’s decision on retiring H-121 as a route, which X-046 recommends, is open.

**Selected next entry at the Session 155 cutoff:** `think-5zjd`, user prioritization of
the shaped W3 candidates from X-043 through X-045, fulfilled by Session 156. Session
153’s earlier `think-d010` publication handoff is fulfilled by PR 223’s merge.

**Selected next entry at the Session 151 cutoff:** `think-gvlg`, registering the
$n = 11$ rung Session 151 left accepted and unregistered.
Its threshold certificate at the 2880-step net is `RETAINABLE` by both retention routes,
which agree at exactly 1, and its dilation-limit record is replayed and written.
That cutoff debt is now discharged by T-033 in PR 221; this paragraph preserves the
selection Session 151 actually made.
`think-zmos`, the W5 efficiency block that was the previous entry, is discharged:
`OR-17`’s `1.38x` turned out to be the hosted runner pool rather than drift, the four CI
jobs are clocked, and the rule’s text is corrected.
The agenda-040 closeout under `OR-11` remains outstanding and is not this entry.

[Session 149](packing/campaign/agent-sessions/session-149-n17-external-intake.md)
adopted $s(17) \ge 461300/99999$ as `T-032` from Guzhou0806’s R012 certificate, with
Mira’s $4613/1000$ beneath it, after four passing replays and a proof review that found
no error. It is the first verified bound at this size that came from outside, and both
certificates descend from this repository’s own `T-019`. The identifier was contended:
pull request 208 claimed `T-031` from the open overnight stack for the $n = 11$ octagon
corner class, the stack merged into `main` first and kept it, and this result took
`T-032` when `main` was merged into the intake branch.

**Selected next entry at that cutoff:** `think-pcd0`, the n = 17 intake: land the
adoption of $s(17) \ge 461300/99999$ as `T-032`. The research entry behind it is BC-357,
closing M7’s n=6 bracket at 299/100 under H-216.

[Session 148](packing/campaign/agent-sessions/session-148-overnight-chunk-5.md), chunk 5
on [PR 209](https://github.com/jlevy/squares/pull/209), stopped at the owner’s request
at 17:02Z with its work captured.
It registered H-232 after an adversarial review: the all-deep corner class at 96/25 is
pinned (occupant cores contain X', at least three non-occupants at depth at least sqrt 2
\- 1 from every wall, at most one in the central 1.84-box), the ring-centre 2-of-3 atom
collects exactly 5/4 against a budget of 1 from the transported 88-family, the maximum,
and the fixed-support screen is the full kill at value 7. The gap-g wedge lemma (BC-364,
H-230) is derived and reaches the 7.11 degree orbit but cuts no weighted pair of the
64-family (CANNOT REACH, unreviewed).
Two partial ports (the corner clip on the threshold routes, the gap_wedge tool) are
retained as patches under results/agenda-040. No bound moved.

**Selected next entry at that cutoff:** `think-n1v2`: resume chunk 5 from the retained
patches and the wedge derivation (its review, exp-221 for H-230 and BC-364’s
disposition, the threshold clip and the gap_wedge port), then H-232’s fixed-support
screen, in Session 149 on the next stacked branch.
BC-357 / H-216 stays the registered n=6 calibration entry in agenda-037.

[Session 147](packing/campaign/agent-sessions/session-147-overnight-chunk-4.md)
completed overnight chunk 4 of agenda-040 in
[PR 208](https://github.com/jlevy/squares/pull/208), stacked on PR 207: T-031 registers
the `exp-220` exclusion of the octagon corner class at 96/25 at the scope Session 146’s
review accepted, V4/C3 on the two gate routes — the exact sweep and the interval branch
and bound are the two internal routes of one gate invocation, so the review counts them
as one confirmation — significance 2, with a case package and a control test that
replays the gate. The overnight loop closed on its clock after four chunks; no bound
moved.

The selected entry at that cutoff was `think-b7pr`, BC-367: the four mixed corner
classes at 96/25 and a second n=26 site set.

[Session 146](packing/campaign/agent-sessions/session-146-overnight-chunk-3.md)
completed overnight chunk 3 of agenda-040 in
[PR 207](https://github.com/jlevy/squares/pull/207), stacked on PR 206. A Fable
registration review of the `exp-219` exclusion returned REGISTER WITH CORRECTIONS with
no soundness defect: the gate replays byte-for-byte, the statement is a theorem about
every packing of eleven unit squares in a square of side 96/25 (some square meets the
open corner triangle x + y < 1/2), and the all-deep class is already outside the point
language (BC-366), so the corner tree cannot close at 96/25 by clipping alone.
The bytes’ unconditional claim string was fixed in the driver, the gate and the readers,
and `exp-220` re-froze the same 680-atom covering under the class claim with both routes
accepting. The ceiling-family fold is retained as `devtools.fold_ceiling_family`. No
bound moved.

The selected entry at that cutoff was `think-b7pr`, BC-367: write the registration entry
at the reviewed scope, then the four mixed corner classes and a second n=26 site set.

[Session 145](packing/campaign/agent-sessions/session-145-overnight-chunk-2.md)
completed overnight chunk 2 of agenda-040 in
[PR 206](https://github.com/jlevy/squares/pull/206), stacked on PR 205. The convex
corner-clip instrument was admitted after an adversarial review, and `exp-219` confirmed
H-222 at its scope: every packing of 11 unit squares in a square of side 96/25 has a
square meeting the open corner triangle x + y < 1/2 at some corner, RETAINABLE under the
corner class hypothesis from both routes at mass 10.868617. That excludes the octagon
class at 3.84; it is not a bound, and the all-deep class is already outside the point
language (BC-366), so the corner tree cannot close at 96/25 by clipping alone.
The three retained replay readers are re-bound to the instrument’s revision with their
determinations reproduced.
The overnight loop closed on its clock after two of four chunks; BC-361, BC-362 and
BC-363 are dispositioned on agenda-040.

The selected entry at that cutoff was `think-b7pr`, BC-367: register the exp-219
conditional exclusion after review, clip the remaining corner-bin classes at 96/25, and
give n=26 a second site set.

[Session 144](packing/campaign/agent-sessions/session-144-overnight-chunk-1.md)
completed overnight chunk 1 of agenda-040 in
[PR 205](https://github.com/jlevy/squares/pull/205), stacked on PR 204. None of the
three stock-instrument determinations reached its target: H-223 and H-224 are unresolved
with their site sets refuted at 15.566 and 17.042 (`exp-214`, `exp-218`), and H-225
stopped on the clock at the 25.000000 plateau (`exp-215`). The BC-362 lane replayed
Bentz 2016 Theorem 11 at the printed constants, retained the one-spare inventory under
`devtools/bentz2016`, and rejected H-226 and H-227 as stated (`exp-216`, `exp-217`);
D-507 corrects the Theorem 9 budget.
No bound moved.

The selected entry at that cutoff was `think-ni3v`, BC-363: the corner-clip instrument
and H-222 at 96/25 in Session 145 under `exp-219`.

[Session 143](packing/campaign/agent-sessions/session-143-lower-bound-math-review.md)
completed the owner-directed deeper mathematical review of the lower-bound routes in
[PR 204](https://github.com/jlevy/squares/pull/204).
[X-040](packing/campaign/explorations/X-040-lower-bound-mechanisms-beyond-the-one-body-ceiling.md)
reads the retained ceiling family as a fractional 8 + 3 packing, shows the corner deep
branches neutral at the target sides, retires the theta screen and the four-wall stress
theorem, identifies the one-spare integer cases 21 and 32, and corrects the Bentz 2016
transcription (D-505, D-506). Ten hypotheses H-222 to H-231 are registered and
[agenda-040](packing/campaign/agendas/agenda-040-overnight-lower-bound-loop.md) carries
the overnight loop; no bound moved.

The selected entry at that cutoff was `think-pogj`, BC-361: decide H-223, H-224, and
H-225 on the stock instruments in Session 144 under `exp-213` to `exp-215`, with the
BC-362 Bentz 2016 replay lane beside it.

[Session 142](packing/campaign/agent-sessions/session-142-stack-correctness.md)
completed the correctness review and bounded pipeline repairs in
[PR 202](https://github.com/jlevy/squares/pull/202). All four retained n=18 certificates
passed both routes, and the corrected code passed the matching fast and deferred
checkpoints.
The original PRs 199–201 remain unchanged and are not independently ready to
merge; landing must retain the corrections at the cumulative tip.
The n=29 candidate remains interval-unresolved and unpromoted.
The owner’s follow-up on 2026-09-19 requires the PR-by-PR landing-readiness block
`think-n3fl`, then the small W7 correctness and efficiency block `think-177v`, before
resuming H-216. The pipeline block includes `think-1i1x` and the publication update
sequence in the
[documentation runbook](packing/campaign/documentation-pass.md#new-result-publication).
The current publication audit is tracked by `think-kq00`.

[Session 141](packing/campaign/agent-sessions/session-141-n100-research.md) closed the
stacked n<100 research loop.
It retained T-029 $s(18) \ge 1871/400$ and T-030 $s(18) \ge 4679/1000$, confirmed H-219
and H-221, and left H-218 and H-220 unconfirmed.
`think-qqzs` was the selected scientific continuation behind those prerequisites until
Session 143; H-216 stays the registered n=6 calibration entry, and the owner’s
2026-09-20 direction runs the overnight lower-bound loop of agenda-040 beside the
landing-readiness and pipeline blocks.
[Session 140](packing/campaign/agent-sessions/session-140-lb-survey.md) closed the
preceding stacked-PR n<=100 survey and retained T-028 $s(18) \ge 187/40$.

[Session 139](packing/campaign/agent-sessions/session-139-n11-overnight-research.md) is
the preceding overnight scientific closeout.
It retained T-027 $s(18) \ge 467/100$, stopped after Route S encode-only timed out
unresolved, and left H-216 open.
[Session 138](packing/campaign/agent-sessions/session-138-n11-overnight-review.md) is
the preceding route-selection handoff.
It reviewed the n=11 record, ranked eight mechanisms that price relations between
squares, subjected them to an independent adversarial review, and measured two.
[X-037](packing/campaign/explorations/X-037-n11-overnight-review-and-route-slate.md)
records the findings at their scope, and
[agenda-037](packing/campaign/agendas/agenda-037-n11-relational-certificate-program.md)
owns the resulting queue.
No bound moved, no covering value was measured above 191/50, and no hypothesis was
registered that night.
The measurements come from scratch lanes and need guarded tools before any of them is
retained.

- **M1 (clique and majority atoms at 153/40).** All 44 heavy cliques of the A6 64-family
  are budget-one threshold atoms.
  Fixed supports fell below 11, but column generation rebuilt a mass-11 family after
  every cut, and the decisive rows-complete LP was blocked by the unretained `sites-1`
  checkpoint.
- **M7 (helper-free point certificates).** n=10 at 37/10 is foreclosed exactly by an
  integer ceiling family.
  The n=6 covering value at 299/100 lies between 83/14 (exact) and 6.006571 (float).
  The two-route gate accepts only crossings weaker than the proved values.

Session 138’s records landed when PR 193 merged as `4ad98e90`; `think-4woh` is closed
and certification debt now sits under `think-qqzs`. The five X-037 owner decisions are
resolved under [`epistemics.md`](epistemics.md): weighted-majority, k-of-S, and floor
atoms are an admitted language (`think-g3j7` still lands a new reader, and does not
mutate T-025/T-026 `verify_claim.py`);
[H-216](packing/campaign/hypotheses/H-216-point-certificate-at-n6-299-100.md) is the n=6
existence determination;
[H-217](packing/campaign/hypotheses/H-217-route-f1-majority-floor-at-153-40.md) is Route
F1, blocked on tools; M6 stays retired with no Route D search hypothesis; SDP is not
admitted and M2 stays retired.

**Selected next entry at that cutoff:** `think-qqzs`, BC-357: close M7’s n=6 bracket at
299/100 under H-216. G1, G2, G3, and G5 are on main.
G4 remains on this bead and is not H-216’s instrument.
[Session 139](packing/campaign/agent-sessions/session-139-n11-overnight-research.md)
stopped after encode-only timed out unresolved and T-027 retained $s(18) \ge 467/100$.
H-216 stays open. `think-qqzs` was the next entry until Session 143 selected BC-361.

BC-358, Route F1 / H-217, is blocked on the `think-g3j7` reader, `think-3xbr`, and
`think-gyzw`. BC-359, the M3 kill test under `think-k4vb`, is tentative.
BC-360 retires M2, M4, M5, M6, and M8 with reasons.
`exp-161` remains Route S in agenda-036.

[Session 137](packing/campaign/agent-sessions/session-137-ci-topology-continuation-recovery.md)
is the preceding terminal handoff and the last pipeline one.
It records the continuation of
[Session 136](packing/campaign/agent-sessions/session-136-ci-topology-reconciliation.md)
by two concurrent Codex threads, their interruption, and the recovery that restored the
160 MiB snapshot cap and committed a repair for the Pages deploy that had not run since
PR 183, pending the first main deploy.
It then took PR 188 to green hosted CI at `be28ad5a`: the suite shards were rebalanced,
and by owner decision the pull-request walls are advisory under `think-g4n9` until they
hold 180 s on hosted runners.
PR 188 merged as `042e791c` and the stacked PR 185 as `d7f9d94d`, and `think-97we` is
closed; BC-355’s cell stays `in_progress` for those advisory walls alone.
Neither stopped CI session changes a mathematical result.

[Session 135](packing/campaign/agent-sessions/session-135-n11-route-s-guard-discharge.md)
remains the latest Route S handoff.
It discharged the four guards retained by
[Session 134](packing/campaign/agent-sessions/session-134-n11-route-s-admission.md):
complete T-025/T-026 contents bound to a declared Git revision and repository-relative
paths, both T-026 sentinels, a canonical source-bound nonempty selection manifest, and
every declared mutation refusal.
A fresh source-distinct audit found one path-alias hole; the repaired symlink refusal
and its regression passed re-audit, so the retained receipt admits the instrument, and
PR 182 merged it as `1d9c49c4` from reviewed head `609d7d62`. No optimizer, candidate,
coverage target, experiment, or scientific verdict was produced.
[X-032](packing/campaign/explorations/X-032-route-s-threshold-compression.md) owns the
source and verdict boundary,
[H-163](packing/campaign/hypotheses/H-163-route-s-threshold-compression.md) owns the
prospective scientific claim, and T-026 is only a support-and-rescaling provenance
sentinel. BC-343 stays open in
[agenda-036](packing/campaign/agendas/agenda-036-n11-strategy-reset-roadmap.md) under
`think-ufmk`.
[Session 139](packing/campaign/agent-sessions/session-139-n11-overnight-research.md)
registered
[exp-161](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-161-h163-route-s-threshold-compression.md)
and ran encode-only; that process timed out unresolved.
`--search` did not run.

BC-340, BC-353, and BC-354 are terminal.
BC-341 remains tentative behind a future W10 reselection and the named Route A
representation gaps, which
[Session 133](packing/campaign/agent-sessions/session-133-n11-route-a-admission.md)
found when it stopped BC-354 at the frozen Route A representation boundary: three source
inventories turned up no complete 80-stratum negative-root producer, seam-safe
shared-parent domain, rows-complete matched baseline, conditional-domain gate, or
independent exact replay.
No target ran, zero of the 16 physical roots closed, and that is not evidence against a
future complete Route A representation.

For the n = 11 Route A/Route S decision, the scientific evidence cutoff remains main
revision `80bcdbb0819504354e1278c37f211dd8cc2158fb`. Later merged campaign, CI and
workbench records are included in the repository-wide roll-up above; none of them
promoted a frontier result at n = 11, so T-026 was then the n = 11 lower-bound frontier.
T-037 and then T-060 have since superseded it.

The older BC329, weighted-atom stages 3–4, and BC303 H-160/H-162 target lanes are
paused. Their admitted implementations, registrations, and controls remain evidence; no
exp-158 or exp-160 target receipt exists, so none carries a scientific verdict.
The current inventory and candidate roadmap are in
[Research Program Status and Roadmap](#research-program-status-and-roadmap).

## Handoff Record

### September 10–13

**New analytical exploration:**
[X-027](packing/campaign/explorations/X-027-stromquist-fractional-and-structural-strategy.md)
connects the Stromquist correspondence with the recent certificate and owner results.
Three cross-reviewed reports derive the full-unit fractional obstruction at
$38200/9977$, a precise interior-duality argument, seven-of-eight corner-mark ownership,
and at most three normalized physical contact components.
A floor-charge example adds an exact abstract expressiveness separation.
These are analytical deductions with explicit scope, not newly registered frontier
results or target measurements.
BC329 remains the direct-bound continuation; small geometric charge and joint-owner
tests are the next new mechanism comparisons.
X-027’s ranked table states their prerequisites and what each outcome would establish.
The exploration and all three reports now define their terminology locally, use KaTeX
notation, and identify their imported premises and supplied results.
[Session126](packing/campaign/agent-sessions/session-126-stromquist-analytical-exploration.md)
retains the analytical work, independent reviews, and validation.

**Weighted atoms now exist in production:**
[Session127](packing/campaign/agent-sessions/session-127-weighted-five-site-atom-admission.md)
implemented the representation and source replay from the first two stages of the
[weighted-atom admission](docs/project/reviews/review-2026-09-10-n11-weighted-five-site-atoms.md).
Its
[review addendum](packing/campaign/agent-sessions/session-127-weighted-five-site-atom-admission.md#review-addendum--september-13-2026)
records the consumer corrections and the remaining validation boundary.
`ThresholdAtom` carries an explicit positive integer token count per distinct site.
Geometry uses one membership rectangle per site; the threshold and resource budget count
tokens. For total token count $A$, threshold $k$, and nonnegative atom weight $w$, the
budget is $w\lfloor A/k\rfloor$. The D4 orbit key preserves each site’s count, and the
inclusion–exclusion expansion runs over labelled tokens.
The retained seven-token, threshold-four motif $(2,2,1,1,1)$ expands over 64 token
subsets with absolute coefficient mass 209, where the same atom read as five sites
reports 9, so the `int64` headroom bound now reads the token count.
All four retained receipts reproduce their declared token total, budget, charge $3/2$
and exact charged-placement lists from family geometry, on rational coordinates up to
965 characters wide.
Replay digests bind the supplied inputs; no retained historical digest authenticates
their pairing. Unweighted admission and publication readers refuse declared weighted
records. The internal interval route supports weighted member counts within its size
limits; that support does not admit certificate coverage.
No hypothesis, experiment or scientific target was registered or run, and the frontier
is unchanged.

**Selected next entry at that cutoff:** `think-8c9e`, the weighted-atom coverage
mechanics. The agreeing direct, event and interval controls on weighted atoms remain,
including the closed-boundary and undercharged-core cases and the interval route’s stall
handling, which is unresolved rather than a refuted atom or a failed budget proof.
Certificate coverage admission stays blocked until they pass, and the paired instrument
with its exact common row and point manifests is tracked separately behind it.
The parallel BC329 lane has completed its bounded fixed-core runner implementation
review in PR156. Its separate calibration instrument, three fresh full-shape host runs
and source-distinct readbacks remain unadmitted and unrun, so BC329 execution remains
blocked. The
[preflight addendum](docs/project/reviews/review-2026-09-10-n11-bc329-packet-preflight.md#stack-review-addendum-2026-09-12)
records the implemented controls and the remaining admission requirements.

**Current combined reader entry:**
[the consolidated PR-series takeaways](docs/project/research/research-2026-09-09-n11-evidence-and-inference.md#12-the-combined-series-takeaways-and-open-comparisons),
with definitions, proof results, scoped negatives and open comparisons in one place.
PR137, PR142, PR145 and PR147 landed together at `1c1db463` on September 10, 2026. PR139
then merged as `3a18a05a`, incorporating that owner strand and contributing T-024–T-026.
At that cutoff the global lower bound was $3.8264474\ldots$; the upper construction is
unchanged at $3.8770835\ldots$. The review corrections preserve the fixed-family scope
of conditional obstructions and the existential owner-selection requirement.
Finite support, net and grid results do not close entire research directions.
The
[review addendum](docs/project/reviews/review-2026-09-09-n11-evidence-interpretation.md#combined-series-review-addendum--september-10-2026)
and [PR139](https://github.com/jlevy/squares/pull/139) carry finalization evidence.
The post-merge daytime checkpoint adds no new global bound or target measurement.
It proves that the translated 88-core obstruction has exact, zero-mismatch individual
unit parents from $3.82345$, and independently verifies the analogous A6 statement from
$3.82845$; contact, ownership and joint feasibility remain separate conditions.
It also retains the fixed-angle adjacent-wall contact normal form, the correction that
an arbitrary tight SAT row need not be physical contact, and the abstract $4/3$
weighted-atom separation.
The parent-domain adapter and production runner passed target-free independent
admission, including deadline, timeout, failed-readback and source-closure adversaries.
Exp156 then completed its sole source-bound run.
The fixed exp151 residual lies inside its necessary parent box, while the first selected
owner, `TR / bottom-left:m1:j7`, is already incompatible under the B-only model after
all 181 frames and literal replay.
The parent-restricted TR set is contained in that B-only set, so parent-domain gain is
impossible there without running the redundant restricted arm.
The frozen protocol did not evaluate `BL`, `BR` or `TL`; a new prospective protocol
would need to skip TR and test those three owners.
This complete old-model finding leaves H-158 unresolved and changes no global bound.
BC329 remains the next direct global-bound target.
BC337 is a secondary parallel lane, blocked on admission of a source-bound half-plane
constructor, exact clipping, bounded runner and independent reader.
It keeps exp151 direction 6 and open residual-centre domain $C^{\circ}$. The control
uses the existing TR centre-space obstacle $P_{TR} + (-R)$ with the same nine other
closed obstacles; the candidate substitutes the exact all-owner-incompatible obstacle
$K_{TR}$ directly, with no second Minkowski expansion.
Thus `U0` and `U1` remove the respective TR obstacles and the same other nine obstacles
from open $C^{\circ}$. The target would accept only exact `area(U1) = 0` with
independent union confirmation; because `U1` remains open, that establishes emptiness.
The [strategy review](docs/project/reviews/review-2026-09-10-n11-strategy-frontier.md)
puts the conditional parent comparison first and one frozen 2880-step core/net packet
next, while multiplicity admission, contact-conditioned domains and mixed angle-profile
charges proceed as separate blocks.
The packet’s
[target-free preflight](docs/project/reviews/review-2026-09-10-n11-bc329-packet-preflight.md)
verifies its exact geometric headroom but identifies two prerequisites: test the raw
least charge against $M/11 = 685457679/687500000$, then normalize by the frozen rule
$\alpha = 1/m$; and admit a bounded fixed-core runner because the existing refinement
CLI runs a different adaptive experiment.
Coverage remains unmeasured, so this is a readiness result rather than a new bound.
The two-attainer target remains preparation.
Historical handoffs below retain their original context.

[Session113](packing/campaign/agent-sessions/session-113-conditional-owner-sprint.md)
closed Agenda032 with [T-023](packing/frontier/RESULTS.md), the five-dot exclusion of
one specified four-owner branch at side $96/25 = 3.84$. The composed result is V3/C3,
significance S3: exact full-net coverage plus audited geometric transfer, with no change
to the global bound.
The
[sprint report](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/sprint-report.md)
explains the full result and next `think-yhw2` selection.
The
[gaps and routes analysis](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-032/gaps-to-global-bound.md)
separates certificate assurance, exhaustive case coverage and stronger geometric
restrictions, including what could improve the bound at a different target side.

[Agenda033](packing/campaign/agendas/agenda-033-overnight-owner-geometry.md) governs the
continuation after T-023. Exp145 independently confirmed all 361 exact zero deficits in
39.06 seconds.
Exp146 then completed all 16 wall-aware owner classes in 25.69 seconds: 12
common footprints strictly enlarged, four were equal and none was impossible.
[H-144](packing/campaign/hypotheses/H-144-wall-aware-owner-footprint-gain.md) is
accepted, but that geometric gain adds no owner selection or global lower bound by
itself.

[Exp147](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-147-wall-owner-containment.md)
completed its bounded component-containment transfer: eight of 128 relations held, it
preserved the two baseline tuple labels, and it certified no additional selection.
This is a negative result for that sufficient transfer, not a physical tuple census.
[PR142](https://github.com/jlevy/squares/pull/142) retains the independently tallied
audit and wall-aware continuation.
The [owner-case design](packing/cases/n11_five_dot_cover/owner-case-census-design.md)
shows why proper containment cannot extend the equal-area coarse patch family;
simultaneous square symmetries give only two geometric owner tuples.
No shared arrangement census has been promoted from this result.
Usage after Session113 is retained in separate, nonoverlapping receipts.

**Math startup release checkpoint.**
[Session 111](packing/campaign/agent-sessions/session-111-font-startup-stability.md)
records the prepared geometry, parameter-first hydration, reload restoration, and the
local browser and PDF evidence for [PR 135](https://github.com/jlevy/squares/pull/135).
PR 135 subsequently landed on `main` at `171bba33`; its post-merge CI, Pages deployment,
live publication checks, and delayed-font smoke test passed, closing the release work
under `think-qcmi`. The research priorities below are unchanged.

**Parallel structural lanes at $n = 11$, first wave terminal.**
[X-021](packing/campaign/explorations/X-021-what-can-be-proved-about-eleven-squares.md)
pursued X-019’s exploration with four Fable lanes in parallel and reports what can be
proved about eleven-square packings today: seven corner and wall lemmas, exact-verified
angle counts at $96/25$ on the rational cell unions specified in H-131 (rounded degree
labels are approximations, not theorem endpoints), Stromquist’s Theorem 3 transported to
$0.68^{\circ}$ bands at $96/25$, the spanning and chain lemmas, a weighted ownership
lemma that would make four-corner containment a theorem from one LP, and a duality lemma
that prices every conditional and capture certificate — including a retained-net cap
below $U$ with the strict endpoint corrected in the handoff review.
It also records what cannot be forced (corner penetration, blocker angles,
positive-length contacts, a bound on orientation classes) and prices the three closing
architectures.
[Agenda 030](packing/campaign/agendas/agenda-030-parallel-structural-lanes-at-n11.md),
epic `think-kbci`, maps eleven research lanes with disjoint deliverables under
BC-292–BC-302. BC-303 selected the continuation and BC-304 has dispositioned every lane,
including the unmet scopes inherited from Agenda 029. H-127–H-134 register the lanes’
claims. The lane reports and every script they ran are retained under
[`results/agenda-030/`](packing/campaign/series/series-000-smoke-and-calibration/results/agenda-030/README.md).
No bound has changed.
The owner started the wave on 2026-09-08: sessions 100 to 104 run BC-294 (the $B = 1$
value and the kill tests), BC-293 (the corner-skeleton measure), BC-295 (the band replay
and widening), BC-297 (the $3.82$ plateau) and BC-302 (the eleven-mark ownership set),
each in its own worktree on `claude/squares-n11-constraints-wl9atd`; `exp-130` was the
next experiment id at launch.
[Session-103](packing/campaign/agent-sessions/session-103-plateau-artefact-at-3-82.md)
is the first terminal lane: the exactly-eleven plateau at $191/50$ is not a Trump-strip
artefact (45 grid-seed sites and 822 of BC-200’s retained sites lie in two or more of
the scaled cores), the general site-invisible-overlap mechanism holds, adding strip
sites left the value at $11.07$ with the generator stopping on its 32-row pricing cap,
and an exact census at the different mass $11.118805$ exceeds one million near-tight
cells with no clustering on Trump’s cores.
This rejects the proposed strip explanation; it does not prove an obstruction at mass
eleven or decide full-dual pricing.
[Session-102](packing/campaign/agent-sessions/session-102-angle-band-theorems-at-q.md)
replayed every count in H-131 exactly and widened the robust end band far past H-130’s
$3^{\circ}$: no packing at $96/25$ has every folded angle in Theorem C’s exact end-cell
union (degree boundaries approximately $10.387466^{\circ}$ and $43.0737^{\circ}$)
(Theorem C, grid 119, mass $11083/1024$), with
$[0^{\circ}, 1.7139^{\circ}] \cup [43.5293^{\circ}, 45^{\circ}]$ the first rung on grid
79; the dual of the band toward $40.19^{\circ}$ puts its weight near the axis, not at
Trump’s angle, and `ceiling.py` decides that none of those duals is a continuum
obstruction, so the band’s true value stays open from below.
[Session-104](packing/campaign/agent-sessions/session-104-ownership-set-at-q.md) met
H-134 in segment form: ten horizontal segments of length $1/10$ centred on Stromquist’s
ten Figure-13 points at $96/25$ are a robust unavoidable set at tolerance $3/500$,
certified by an interval reader over pose space with every one of its 184,756 leaves
re-decided in exact arithmetic, while every point-mark set built from the atom skeleton
has an exact escape; every contained unit square is therefore localised near one of ten
known segments, which is the premise route (a) needed, though not exactly-one ownership.
[Session-101](packing/campaign/agent-sessions/session-101-corner-skeleton-ownership.md)
found H-128 unsuccessful on its tested finite support at $96/25$: the corner-bounded
measure sweeps exactly at mass $11.798$ against $11.262$ free, and the corner atom’s
position, not the bound, is the obstacle on that support.
H-128 remains open over the retained net; it proved the corner-pair form instead, that
every packing at $96/25$ has four distinct squares each containing one of its corner’s
two marks, so the anchor for BC-299 is a corner pair.
[Session-100](packing/campaign/agent-sessions/session-100-duality-kill-tests-and-unit-value.md)
left H-129 undecided: the $B = 1$ family at $96/25$ verifies exactly at $8.918$ on a
203-direction net, with its weight diffuse in angle and mostly outside Trump’s
neighbourhood. The handoff review found a stronger retained control: exp-070’s family
transports by $10000/9977$ to unit squares at side $38200/9977 < 96/25$, preserving
depth one and mass $21342289572/2055263195 \approx 10.3842$. A smaller feasible family
does not certify an upper bound.
The depth polisher will start from that retained control; its missing scratch state is
not a runnable handoff.

[Session117](packing/campaign/agent-sessions/session-117-wall-owner-containment.md)
completed exp147’s bounded containment screen under H-145. All 128 relations completed;
the screen preserved only the two baseline labels and added none.

BC-319 then ran under `think-ykd6`, with
[exp-148](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-148-fixed-five-dot-wall-expansion.md)
registered under H-146. It keeps the five dots fixed, builds a reusable exact witness
bank, and permits one surviving tuple check.
Exp148 retained two exact witnesses before its seed deadline: 49,152 labels rejected,
16,382 nonbaseline labels remaining, no candidate attempted.
H-146 remains unresolved.

[Session120](packing/campaign/agent-sessions/session-120-selected-wall-tuple-execution.md)
continues the published work from
[Session119](packing/campaign/agent-sessions/session-119-selected-wall-tuple-continuation.md).
[Exp-148](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-148-fixed-five-dot-wall-expansion.md)
was partial. The separate
[analytic transport](packing/cases/n11_five_dot_cover/after-exp148-strategy.md) rejects
61,440 labels for fixed D, leaving 4,094 nonbaseline labels.
[Exp-149](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-149-selected-wall-tuple-cover.md)
refutes H-147 at its first required direction: owner-000 has a positive exact uncovered
area and a retained rational strict escape for the selected four-patch relaxation
labelled by tuple $(0,0,0,7)$. This refutes fixed D as a cover of that relaxation, not
the physical tuple. H-146 remains unresolved over other labels.

BC-320 then tested the saved escape and every one-site extension of fixed D on that same
relaxation. Current evidence:
[exp-150](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-150-wall-owner-escape-compatibility.md)
refuted individual-owner exclusion in the unchanged B-core model, with one frame-0
witness in each of four classes;
[exp-151](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-151-selected-six-dot-cover.md)
refuted the fixed sixth site;
[exp-152](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-152-sixth-site-two-core-screen.md)
accepted the necessary two-core screen;
[exp-153](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-153-direct-sixth-site-feasibility.md)
is the completed refutation of every one-site extension of fixed D on the selected
four-patch relaxation.
[exp-154](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-154-h157-sixteen-sector-refinement-limit.md)
refuted `H-157`: six of its eight refined subclasses retain survivor weight ten, while
two improve to $19/2$. The two improved patches intersect their fixed target cores, so
their old positive distance explanation was invalid; the six neutral children retain the
reported positive distance.
The corrected T1 and T2 statements concern the retained finite ray universe and the
fixed patch-only residual domain.
They do not rule out other angular restrictions, stronger domains, changed charges, or
owner-selection routing, and they do not establish that the conditional strategy fails.
Separately, the retrospective
[BC303 T1 literal replay](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-157-bc303-literal-t1-witness.md)
rejects the named bottom-left role-C universal local surplus inequality: one admissible
parent has closed labels $\lbrace 3,4,11,12\rbrace$ and surplus $3/800000 < \epsilon$.
It decides no continuous-domain minimum, T2 forced-type case, global routing, or new
$s(11)$ bound. Exp150’s compatibility result does not establish continuous unit parents
or simultaneous owners, and exp153 does not exclude the physical tuple.

[Session121](packing/campaign/agent-sessions/session-121-owner-core-compatibility.md)
and
[Session122](packing/campaign/agent-sessions/session-122-direct-sixth-site-feasibility.md)
are terminal.
[Session123](packing/campaign/agent-sessions/session-123-evidence-first-interpretation.md)
is terminal.
[Session124](packing/campaign/agent-sessions/session-124-evidence-interpretation-finalization.md)
resumed at 2026-09-10 01:52:40 UTC after the elapsed interruption.
Its interpretation work and the BC-324 audit were subsequently completed and merged
through PR139.

**Historical interpretation selection:** `think-rm3k`, BC-324, is complete.
That factual block defined the terms used in the argument, separated exact computations
from analytic implications, and audited the premises still required for a global result.
The key routing obligation is

$$\forall P\text{ a hypothetical physical packing},\quad
\exists\sigma\text{ a valid owner selection for }P
\text{ whose selected family is excluded}.$$

The record does not prove this statement.
A reviewed two-attainer instrument is source ready but unrun; any future target needs a
separate prospective registration and allocation.
PR145 is ready after matching fast, page and full checkpoint validation.
Historical status at that checkpoint: PR142 and PR137 were ready and unmerged.
Both later landed with PR145/147 at `1c1db463`.

The two-hour sprint in
[Agenda032](packing/campaign/agendas/agenda-032-conditional-owner-sprint.md) is
complete. Exp141 independently confirmed the retained-family negative screens; exp142
completed the one-owner numerical comparison; exp143 found the four-owner five-dot
candidate; exp144 checked those unchanged dots on all 361 canonical orientations.
The footprint-containment and strict-core arguments supply the physical implication
recorded as T-023. BC-316 subsequently completed the independent polygon-union audit in
[exp-145](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-145-independent-five-dot-union.md):
all 361 exact deficits were zero.
The
[saved-escape decision tree](packing/cases/n11_five_dot_cover/after-exp149-strategy.md)
is now a historical decision record: exp150 took its compatible-owner branch, exp151
tested the selected sixth site, and exp153 closed the broader fixed-D-plus-one-site
family on the relaxation.
A global exclusion does not require every raw tuple label to be excluded.
It requires the existential owner-selection routing statement above for every
hypothetical physical packing.
Any next experiment requires a fresh hypothesis or explicitly scoped successor,
prospective criteria, published source, and a separate session usage interval.
The figure and T-023 registration are post-sprint documentation amendments and are not
charged into the frozen session113 receipt through `2026-09-09T05:16:31Z`. The separate
post-sprint usage delta was initially refused for non-monotone wait timing.
The repaired meter retains that tail separately through 07:05:32 UTC, followed by
Session114’s separate receipt through 07:53:52 UTC. The original Session113 receipt is
unchanged.

[PR137](https://github.com/jlevy/squares/pull/137), on
`codex/n11-ownership-continuation`, is ready for review and targets `main`. PR142 stacks
the independent audit and overnight continuation on that milestone.
PRs 116, 121 and 127 have merged; PR127 merged as `6aa9e72c`.
[Session112](packing/campaign/agent-sessions/session-112-ownership-and-pricing.md)
retains the earlier research continuation through `03:18:37Z`; main’s independent font
session111 retains its own identifier and receipt.
[Session110](packing/campaign/agent-sessions/session-110-pr127-handoff-review.md) and
the [handoff review](docs/project/reviews/review-2026-09-08-pr127-research-readiness.md)
preserve the original stack review and its separately tallied cost.

Full-support pricing H-135 remains an unrun reserve under `think-7lp3`. Exp134’s exact
transport control passed with depth one and unchanged mass $21342289572/2055263195$ in
135.91 seconds, but the pricing target was never invoked.
Neither that administrative stop nor the deferred H-125 kernel is a negative scientific
result. The owner-case continuation above takes priority.

**Agenda 028’s restricted-family results.**
[Session 092](packing/campaign/agent-sessions/session-092-hybrid-overnight.md) and
[session 098](packing/campaign/agent-sessions/session-098-residual-skeleton.md) retain
the independently reviewed work published on
[PR 110](https://github.com/jlevy/squares/pull/110). The accepted results include the
guarded central-parent exclusion, the signed short-slide exclusions, partial full-angle
exclusions, exact counterexamples to the proposed disk and octagon capacity-six
shortcuts, and the ten-square residual skeleton’s exact translation-fiber reduction.
They apply only under their declared wall, contact, angle, or skeleton conditions and do
not change the global $n = 11$ bracket.
The matched H-118 coupled-LP comparison and H-120 residual-family determination remain
open, and Agenda 028 stays paused.
Its dated
[strategy review](docs/project/reviews/review-2026-09-07-upstream-research-reconciliation.md)
records the evidence available before Agenda 030; the current selection above governs
new work.

**Agenda 030’s selection, made.**
[Session-107](packing/campaign/agent-sessions/session-107-first-wave-selection.md)
replayed the first wave’s three strongest claims with readers written from their
statements, and all three agree: the segment cover at $96/25$, the corner-pair
containment theorem, and the band exclusion at grid 119. Two corrections came with it:
the segment length threshold is in $(7/100, 8/100]$, and the cover’s certified domain
now closes a far-wall sliver.
BC-303 funds the segment cover toward an ownership argument as the next sustained block,
with the $B = 1$ depth polisher as the efficiency block and the plateau’s full-dual
pricing as its first task; it retains the band ladder as filler and defers the
corner-pair anchored certificate until the restricted fractional packing value is
measured, since X-021’s duality lemma bounds any conditional certificate by it.
Two more lanes ran and were halted by an external usage limit with their mathematics
written and their validation unreached at that handoff:
[session-108](packing/campaign/agent-sessions/session-108-anchors-at-q.md) proves the
grazing localisation of the escape class and records where exactly-one ownership fails
(a segment can be shared, even by separated squares), and
[session-109](packing/campaign/agent-sessions/session-109-corner-class-at-q.md) bounds
the corner class’s surplus exactly at 1.6 to 1.8 per cent of the gap to the certificate
line on its tested support.
Its ratio optimum equals one on site set A; mark banking only proves an upper bound of
one on other supports.
Ratio and slice forms have the same exclusion power.
Run 4 remained partial and run 5 never ran.
The review also retracts lane E’s rounded-cover and enlargement helper claims while
independently confirming E.4. BC-304 now closes the handoff before the funded
continuation, as the owner requested.
The same block repaired the deferred checkpoint (a third label-gated job for the slow
behavioural lane and a declared budget for the escape screen) and amended OR-2, OR-3 and
OR-6.

**Atlas expansion to $n = 324$, owner-directed, beside the research line.**
[The plan](docs/project/specs/active/plan-2026-09-07-atlas-expansion-to-324.md) under
epic `think-0juv` and
[session-099](packing/campaign/agent-sessions/session-099-atlas-expansion-to-324.md)
widened the frontier register and the known-best atlas from $n = 1\ldots 100$ to
$1\ldots 324$, the end of the catalogue’s audited range, on
[PR 111](https://github.com/jlevy/squares/pull/111). The unseen-corpus baseline is
commit `6e21c4ca`; the calibration-only layers stay pinned to the first hundred.
The `known-best-1-324` poster ships beside the untouched 1-100 figure, the prospective
seed is retired to a pointer, and the sweeps tier is re-priced from measurement with two
deferred steps.
PR 111 landed on main at `28696526`. The exact grid replay is also priced
and deferred, with sampled replay retained on every pull request.
The plan still records owner questions about the derived-facts retention route (`D2`)
for the 123 catalogue cases, a caveated $325\ldots 400$ extension, and a 2x poster
raster; merging this research line does not answer those questions or authorize an
extension. PR 116 must obtain its own matching fast and deferred coverage after
integration. This line does not preempt the research selection below.

**Focused parallel strategy prepared.**
[X-018](packing/campaign/explorations/X-018-hybrid-strength-and-angular-release.md)
reviews PR108 and ranks the overnight opportunities: direct compatibility and complete
restricted-family domains first, a bounded contact-release investigation alongside them,
and shared-anchor correlation only on a diagnosed residual.
[Agenda 028](packing/campaign/agendas/agenda-028-hybrid-strength-and-angular-release.md)
owns H-118–121 and BC-269–275 under epic `think-pxv5`; it preserves the X-017 allocation
below and consumes its single BC-261 geometry interface.
Both proposed agendas are paused, with no new target run launched by this planning.
The live task **Squares plan X-016** continues the source H-110 and conditional
compatibility allocation independently; session-091 is already occupied there.

**Independent alternative prepared.**
[X-017](packing/campaign/explorations/X-017-compatibility-and-complete-case-covers.md)
reconciles the contributed research packet with PR105’s committed state at `46f38ab4`.
[Agenda 027](packing/campaign/agendas/agenda-027-compatibility-and-restricted-families.md)
proposes resource-and-anchor and six-plus-five restricted-family pilots, with a separate
pair-kernel discriminator.
It is paused, with no target experiments launched.
Its X-017, H-111–117 and BC-258–268 records and epic `think-sz5t` keep its ownership and
numbering separate from the continuing agenda below.
None of its dependencies requires that run to finish; the original handoff remains the
entry for that run.

The next research phases run in [PR101](https://github.com/jlevy/squares/pull/101) on
`codex/post-381-next-phases`, with the landed PR100 depth fixes and PR98 validation
improvements integrated.
[Session 089](packing/campaign/agent-sessions/session-089-agenda024-next-phases.md)
records live assignments and checkpoints; it was renamed from the branch-local
session-088 to preserve the separate landed efficiency session below.
Coordinator `think-jgnv` owns the integrated research line and its first two-hour
checkpoint.
Source controls have passed; independent review and bounded end-to-end target
work remain distinct.
Supporting fixes stay on this PR.

**Efficiency implementation checkpoint.**
[Session 088](packing/campaign/agent-sessions/session-088-validation-efficiency-checkpoint.md)
records the bounded W5 slice: detailed timing artifacts, two independently guarded
component optimizations, configuration-selection repairs, and integrated fast validation
on main `edccf294` plus the reviewed changes.
Its 62 selected steps passed in 232.89 seconds on the recorded ten-CPU local host with
two outer/two inner workers; this is a dated local measurement.
[PR98](https://github.com/jlevy/squares/pull/98) retains the later hosted results and
the checkpoint status as upstream work is integrated.
The
[W5 plan](docs/project/specs/active/plan-2026-09-06-validation-efficiency-and-checkpoints.md)
links the measured results, retained profile, complete project documentation matrix, and
upstream tbd proposal.
Automatic exhaustive selection and evidence reuse remain planned.

**Research continuation.** The
[T+2-to-T+10 continuation addendum](docs/project/handoffs/handoff-2026-09-06-post-381-t2-t10-continuation.md)
is the cold-review entry point for the partially completed post-T+2 continuation.
The
[Agenda 024 allocation](packing/campaign/agendas/agenda-024-post-381-24h-portfolio.md#current-allocation)
owns prospective priorities.
Its planning block BC-250 links the
[tbd assessment](docs/project/specs/done/plan-2026-09-06-post-381-research-sequence.md)
of both prior reviews, and distills their directions into H-093–103 and the existing
agendas. Coordinator `think-jgnv` next dispatches scalar BC-251, adaptive controls
BC-231, density support BC-254, and restricted assessment BC-255 as capacity and their
readiness conditions permit.
The addendum owns command custody and recovery; no successor experiment started during
the planning block. The user’s credit-interruption amendment excludes unavailable time
from the wall allowance.
The addendum records the accounting boundaries, revised deadlines, and conservative
active-minute position `124:14`, the inherited reference position for this continuation.
Session089 is closed; no current active-time total is inferred from elapsed wall time.
BC-232’s completed recovery produced no row-converged covering; BC-241’s independent
local-scope review was published in `ad600896`. H-092’s fixed-weight refined-core
negative passed independent review and awaits integration under `think-xsma`. The
eventual handoff records the active minute actually reached.
The addendum preserves the first block’s frozen packets and binds the active-time, role,
safety, BC-241, BC-232, BC-243, and gate contracts.
[Agenda 024](packing/campaign/agendas/agenda-024-post-381-24h-portfolio.md) remains its
control plane. It coordinates two disjoint programs: the exact fractional frontier in
[agenda 025](packing/campaign/agendas/agenda-025-adaptive-fractional-frontier.md) and
density, typed stationarity, and Trump capture in
[agenda 026](packing/campaign/agendas/agenda-026-density-stationarity-and-trump-capture.md).

Research and tooling have separate continuation work.
[Session 087](packing/campaign/agent-sessions/session-087-agenda022-continuation.md)
completed Session 086’s `BC-213` rung and accepted `H-062` at bracket width $0.015$.
Session 089 retains the finite-row density candidate, its complete pair exclusion, the
exact-angle auxiliary result, and the next complete-method assessments.

**BC-264’s entry:** `think-mq0d` retains BC-264’s disposition after the completed H114
feature and kernel-contract pricing.
Its immediate prerequisite is the stopped Session097 checkpoint’s operational
certification and draft publication.
Exp129 missed its launch cutoff; its expired allocation cannot authorize a scientific
invocation.

[Session097](packing/campaign/agent-sessions/session-097-kernel-contract-and-feature-pricing.md)
completed that pricing on `codex/n11-kernel-pricing`, following the user’s request to
continue. Independent reviews accept an exact obstruction to cubic center features and
the design of a finite test for one richer family.
Independent source-free code reviews admit its LP proposer and exact reader; all 75
controls passed.
[Exp129](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-129-h125-finite-kernel-obstruction.md)
closed as blocked when protocol admission was incomplete at the September 7, 22:20 UTC
launch cutoff.
The engine push passed, but the protocol records and push checks failed on
a stale round-count control anchor.
No scientific source or packet was constructed, no target solver ran, and no result
directory was created; scientific execution time is zero.
The dependency guard gives no mathematical verdict on H125 or continuum certificate.
Its new checkpoint is separate from the completed eight-active-hour block.

[Session096](packing/campaign/agent-sessions/session-096-stromquist-memos-and-helpers.md)
reviewed Stromquist’s three memos, corrected the paper’s chronology and five case-proof
descriptions, and independently checked a five-dot obstruction and the local segment
helper. Its
[source brief](docs/project/research/research-2026-09-07-stromquist-memos-and-helper-arguments.md)
retains the remaining geometric replay under `think-0krc`; the selected target-research
entry remains BC-264. All 66 full-checkpoint steps passed at `dd92b2a0`.

[Session105](packing/campaign/agent-sessions/session-105-stromquist-n26-verification.md)
follows the author’s clarification about $n=26$. Its
[verification report](docs/project/research/research-2026-09-07-stromquist-n26-verification.md)
checks Stromquist’s historical packing exactly and confirms that Friedman’s current
upper bound is smaller.
A scoped support argument closes rigid central-block rotation with two fixed corner
separations.
Green’s stronger source-reported lower bound is now recorded separately from
the verified one at $n=26\text{–}27$; proof recovery is `think-0x08`, the remaining
source-table audit is `think-4g6w`, and `think-z0fi` implements and controls the
[specified contact-release family](docs/project/reviews/review-2026-09-07-stromquist-n26-directions.md).
The [MacIver review](docs/project/reviews/review-2026-09-07-maciver-square-packing.md)
adds three previously unindexed manuscripts.
His reported lower bound at $4.450208382\ldots$ is below the verified bound at both n17
and n18. The missing computational artifacts remain a source gap; `think-sske` owns
local replay of the center-area and capacity lemmas before adoption.
Exact design controls show potential local cuts, not a new global bound.
This source review does not authorize further kernel research.

[Session106](packing/campaign/agent-sessions/session-106-n26-source-consistency.md)
extends the source-table audit through n324 and corrects 56 additional reported lower
bounds, preserving every verified bound and every upper bound.
The
[dated n26 search](docs/project/research/research-2026-09-07-n26-best-known-audit.md)
finds no smaller packing among the checked public sources; exact normalization shows
that two recent numerical submissions are slightly worse than Friedman.
This is a best-known conclusion with recorded search limits, not a proof of optimality.

The
[Session094 handoff](packing/campaign/agent-sessions/session-094-complete-cover-and-density-controls.md)
was updated after the first result in
[Session095](packing/campaign/agent-sessions/session-095-collision-cover-and-support-ceiling.md).
Exp125 independently certified the entire diagonal compatibility branch, but its axis
representation returned `no_chain`. Exp127’s fixed collision-augmented axis cover also
returned `no_chain`, in 0.25 seconds, without an independent reader.
H124 and restricted H036 remain unresolved; that representation receives no retry or
parameter sweep. BC-259 is complete: exp128 independently bound all 88 source images, 60
placements and eight orbits, verified 41 strict inclusions on seven fixed boxes, and
established the attained support optimum eleven in 1.12 seconds.
H099 is refuted only on that support.
BC-265’s independent designs derive an explicit mass-eleven calibration on the old
support, but a new undercovered pose would reject only that density.
Session097 completed the selected BC-264 pricing and kernel-specific BC-260 review.
Its reviewed source-free instrument targets the fixed family in H125: an exact finite
obstruction would reject that family, while feasibility of the outer LP proves nothing
about a complete kernel.
Exact PSD evidence and complete pair-domain verification remain prerequisites for a
positive continuum certificate at side $96/25$. H101’s stronger common-support
obstruction is a conditional fallback, with no candidate asserted.
Exp129’s blocked, never-invoked outcome is retained in Session097. Any future scientific
attempt needs a fresh bounded allocation and admission; repairing the publication
control does not reopen exp129.
[Session 090](packing/campaign/agent-sessions/session-090-four-hour-research.md), under
`think-9qrx`, completed the user-approved research block after PR 101 merged.
BC-251/exp-116 finished unresolved: no row convergence, and an independently replayed
dual mass of about 10.080180 at depth one, below the obstruction threshold.
No bridge or unchanged retry is selected.
At that earlier checkpoint, BC-243’s uniform control had timed out on three separately
reviewed algorithms.
Session094 later completed all five repaired graph controls and ran exp126 once.
Its graph-only obstruction left H099 unresolved; no retry is open.
BC-255 accepted H-106’s full continuous near-axis ten-point clause through an
independent exact rectangle reader.
H-108 and H-109 also accepted canonical near-45 A3 and A1/A2 forcing through independent
exact replay and a reviewed reflection.
These are restricted-theorem auxiliaries, not a packing bound.
H-110 is accepted through exp-121: the fixed unit square is independently verified to
fit in the actual domain and strictly avoid all twelve marks.
This refutes the unchanged unconditional P12 auxiliary, not H-036. Exp-122 refutes
H-122’s small-diamond conditional cover through an independently checked square.
Exp-123 accepts complete near45 localization through four exact continuous guards and
the reviewed geometric reduction.
The fixed-S H-124 screen found no witness without certifying continuous coverage; the
broader bound is unchanged.
At Session090’s earlier allocation, H-107’s reviewed fixed-site scalar protocol was held
out of that two-hour block under paused `think-7fec`; later-session reconsideration
preserves its unlaunched history.
The freed attention went to a bounded conditional-compatibility assessment from the
accepted A-point lemmas, not an automatic P12 repair.
Full validation of research checkpoint `99a3ad42` passed;
[Session 089](packing/campaign/agent-sessions/session-089-agenda024-next-phases.md)
retains that verdict and the completed experiments, which must not be repeated.
[Agenda 024’s Current Allocation](packing/campaign/agendas/agenda-024-post-381-24h-portfolio.md#current-allocation)
owns the scalar, complete-density and continuous-angle packages, including
independent-review assignments.
Keep these on one integrated successor PR from
`codex/structural-compatibility-continuation`, based on merged PRs 105 and 106. The
earlier BC-215 efficiency work remains available in Agenda 023; this handoff does not
mark it complete or erase its evidence.
`BC-219` was the preflight for Agenda 024’s original launch inputs.
Its completion does not replace the continuation addendum’s current gate contract.

The completed commissioning slice consumed the first two active portfolio hours of the
same roughly 24-active-hour agenda.
It exercised the coordinator, both managers, one floating worker, retained-state resume
and checkpoint seams, the local Trump theorem packet, central integration, and
interruption recovery.
The T+2 integration checkpoint left 22 active portfolio hours; the continuation resumes
those cells without resetting their clocks or budgets.

At the historical `T+0` launch, the only takeable research cells were `BC-230`,
`BC-232`, `BC-233`, `BC-240`, `BC-242`, and `BC-245`. Agenda 024’s current allocation
now governs which cells may run.
The coordinator alone allocates experiment IDs, edits shared or generated records,
integrates manager packets, and moves a gate.
Codex uses `max` reasoning for theorem scope, proof boundaries, mathematical
disposition, and strategic routing; bounded implementation and independent reviews use
`xhigh`, while replay, manifest, formatting, and value checks may use `high` when they
require no mathematical choice.

[Agenda 021](packing/campaign/agendas/agenda-021-three-numbers-and-a-wall.md) supplied
the retained `T-021` result and the 3.82 fractional state used here.
Agenda 022’s Session 087 closed after PR 83 merged and the full gate passed on `main`.
Agenda 024 is a separate portfolio; its active-hour clocks and T+2 disposition do not
resume the completed efficiency block.

PR 93 subsequently landed two operational guards on `main` without changing this
research entry point.
The on-demand [`deep-gate.yml`](.github/workflows/deep-gate.yml) runs the 11 deferred
steps in four jobs against a pull request before merge; because it is advisory, the
post-merge full gate remains the backstop for a pull request that does not request it.
The push-triggered
[`branch-mergeability.yml`](.github/workflows/branch-mergeability.yml) now reports a
branch that cannot be merge-built even when GitHub cannot create its pull-request merge
ref. Its remaining blind spot is an idle branch after `main` moves and before the next
push. Session 087 retains the full-gate evidence from run `34010683180` at `c743d7bb`.

The later upstream efficiency corrections preserve that historical accounting.
Session 087 reduced the then-required CI surface from `1369.60 s` to about `221.70 s`
without removing checks.
Exact-tree reuse is now fail-closed.
A matching successful `packing-required` proof lets the post-merge integration job omit
only explicitly allowlisted tree-pure fast steps; deferred and unclassified steps still
run, and any lookup or proof failure repeats the complete surface.
The work was motivated by the earlier measurement that 20.2 percent of deep-run work
repeated and 92 percent of that repetition came from unchanged trees.
Per-test CPU readings are diagnostic because child costs cannot yet be attributed
reliably; the `12 s` call-wall backstop remains enforced.
[D-472](defects.md) records why one hosted timing sample cannot establish a speedup.
[Development’s validation tiers](development.md#validation-tiers) own the current
configuration and measurements; none of these historical selections supersedes Agenda
024’s allocation.

### Earlier Handoffs

[Open the house rendering of the retained 100-square witness.](packing/atlas/known-best/rendering/n-100.svg)

The renderer’s standing exact-motion control remains independently replayable:

![The final frame of the certified exact five-square trajectory.](packing/atlas/rendering/n5-exact-face-trajectory.svg)

**As of 2026-08-30.**
[agenda-008](packing/campaign/agendas/agenda-008-queue-repair-and-the-discriminating-control.md)
is closed with all four commitments terminal;
[session-045](packing/campaign/agent-sessions/session-045-agenda008-queue-and-identity.md)
then ran nine unplanned phases on `BC-049` at $n = 40$ and carries a handoff at its end
that is the authoritative summary, and
[session-046](packing/campaign/agent-sessions/session-046-gobel-family-constructions.md)
took the cheapest thing that handoff named.
[session-047](packing/campaign/agent-sessions/session-047-assurance-structure-and-what-is-ours.md)
then left the mathematics alone and worked on the record itself: it promoted the three
sizes whose exact certificates were already running in this gate while their records
denied one existed, and filled in the two facts the register could not previously state
— whether anyone here has read an external argument, and what a novelty claim was
searched against.
[session-048](packing/campaign/agent-sessions/session-048-what-every-session-cost.md)
closed the same gap one level up, joining every session to what it cost and finding that
both obvious ways of totalling that were wrong in the flattering direction — see
[Sessions Conducted](#sessions-conducted).
[session-049](packing/campaign/agent-sessions/session-049-reassess-and-first-sequenced-slice.md)
then did three things in one morning: reconciled the queue against the tree (`BC-085`
and `BC-087` had landed while the agenda still advertised both as ready), built the
pre-push floor `BC-086` asked for (`packing-validate --push`, 58s against `--fast`’s
646s), and ran the `BC-088` reassessment whose sequenced plan is
[X-009](packing/campaign/explorations/X-009-where-a-new-packing-is-reachable.md) — then
executed that plan’s first block: **twelve verified ceilings moved off the integer grid
onto exact sides** at $n = 18, 19, 26, 27, 38, 52, 66, 67, 82, 84, 85, 86$, every one
decided by exact sign — ten over $Q(\sqrt{2})$ and the last two over $Q(\sqrt{7})$, the
first exact verification outside $Q(\sqrt{2})$ — from a published rule or a coordinate
lift, about $3.2$ of aggregate gap.
The widest trailing ceiling is now $n = 50$’s $3/7$.

[session-050](packing/campaign/agent-sessions/session-050-exp045-audit-and-acceptance.md)
then performed the independent audit `exp-045` had waited on since registration, built
the `-W` bridge that makes the accepted helpers corroborate the certificate, and
recorded the owner’s acceptance — clearing the gate that held `BC-010` and `BC-029`.

**Queued for the next run:
[agenda-010](packing/campaign/agendas/agenda-010-two-lane-overnight-run.md)** — the
two-lane overnight program from
[X-010](packing/campaign/explorations/X-010-two-lanes-two-ladders.md): nine hours in
blocks of two to three hours, instruments before research in both lanes, a checkpoint
(`BC-098`) resequencing the tentative half mid-run, and the standard unattended rules
stated in the agenda’s own objective.
**The run is live: blocks 1 and 2 are complete** —
[session-054](packing/campaign/agent-sessions/session-054-block1-certifier-and-falsifier.md)
landed the certifier core and the falsifier (`BC-093`, `BC-094`; the session ran as 050
and was renumbered at the merge — the audit session above holds that number), and
[session-051](packing/campaign/agent-sessions/session-051-block2-reprice-and-lp-gate.md)
landed the stage-1 price and the exact-LP measurement (`BC-095`, `BC-096`) — **and the
checkpoint
([session-052](packing/campaign/agent-sessions/session-052-midrun-checkpoint.md)) has
resequenced the tentative half;
[session-053](packing/campaign/agent-sessions/session-053-block3-bentz-machine-check.md)
closed block 3 on `BC-099` under `think-1o1f` with the run’s first research result:
Bentz 2010, Theorem 8 ($s(46) = 7$) machine-certifies as printed** — 92 exact cells over
$Q(\sqrt{2}, \sqrt{3})$, the Lemma 5 threshold by a rigorous rational subdivision bound
of $0.955390$, all 45 points charged — held `unresolved` with `needs_review` under the
unattended rules that night (resolved by the review below), with the $m = 4$ remainder
typed on `think-1o1f` and one candidate printed gap flagged for replay.
The same session absorbed a mid-run merge from `main` (the parallel audit session had
taken `session-050` and `D-404`, so block 1’s record is `session-054` and the
reassessment defects are `D-405`/`D-406`) and root-caused the base branch’s red full
surface to two stacked control defects, `D-407` and `D-408`, both fixed on this branch.
**Block 4 is complete too**
([session-055](packing/campaign/agent-sessions/session-055-block4-h044-verdict.md),
`BC-100`): the `H-044` chunk-expressibility verdict exists as `exp-046`, exploratory by
the hypothesis’s own calibration-only amendment, held `unresolved` with `needs_review`
that night (resolved below) — the criterion is **missed under both denominator
readings** the registered text supports (23/30 = 0.7667 over all records at $n \le 30$;
3/10 = 0.30 over the non-grid sweep records), identically in both bands, every miss
typed and determinate.
The measured mechanism: the lattice grammar expresses the grid stratum completely and
the tilted stratum not at all (flush groups are tangentially slid off the integer
lattice step), so stage-1 over this grammar is a restricted-class instrument —
converging with `BC-095`’s repricing from the price side.
**Block 5 closed
([session-056](packing/campaign/agent-sessions/session-056-block5-bentz13-figure2.md)):
`BC-099`’s own question continued under `think-1o1f`** — the m = 4 foundation layer.
Two results landed on first complete runs, both held that night for review (resolved
below): **Figure 2’s sixteen-point base configuration is machine-certified** (30 exact
rational cells: 4 Lemma 1 corner pentagons, 8 Lemma 4 wall rectangles, 18 Lemma 2
triangles; 16/16 charged), and **Lemma 10 is machine-settled both ways** — the printed
replacement point $(1, 1.74)$ is refuted by an exact escape certificate, and all three
corrected replacement sets ($(1.12, 1)$, $(1.74, 1)$, `(1.87, 0.76)`) certify exactly,
their Lemma 5 quadrilaterals landing inside the very parameter families the paper’s
Section 1 lists. The certifier gained subset semantics, margin and near cells, and the
rational-`a` threshold bound along the way.
**Block 6
([session-057](packing/campaign/agent-sessions/session-057-block6-green-sizes.md),
`BC-101`) then moved the verified lower lane for the first time since 2005:
$s(17) \ge 17/4 = 4.25$ and $s(18) \ge 17/4$, certified exactly** by a sixteen-point
unavoidable set in $[0, 17/4]^2$ (`cases/green17`) — above Nagamochi’s $\approx 4.1623$,
below Green’s unadoptable $\approx 4.4452$ — the cell plan pinned to $17/4$ by an
$11/1000000$ slack, the falsifier corroborating by saturation, and the verdict held that
night for review; the review’s independent audit then showed $17/4$ was the plan’s
ceiling rather than the set’s, and the upgrade below carries the adopted bound.
**The run then discharged the checkpoint’s two authorized fillers and closed early.**
[Session-058](packing/campaign/agent-sessions/session-058-block7-m8-sizing.md)
(`BC-103`) sized the $m = 8$ attempt exactly and parked it: the m = 7 pattern’s ceiling
$7\sqrt{3}/2 + 2\sqrt{2} - 1 \approx 7.8906$ sits below both side 8 and the standing
$7.9282$ at $n = 61$, with the lattice dilemma exact (8 rows overrun the Lemma 2 pitch
cap by $0.0157$; 9 rows overrun the 60-point budget by 7).
[Session-059](packing/campaign/agent-sessions/session-059-block8-tau-star-pilot.md)
(`BC-102`) built the τ* pilot and read the method diagnostic: the eleven-crossing sits
near side $3.83$ (uncertified, typed), so a pure eleven-point set has at most a
$\sim 0.04$-wide window above $2 + 4/\sqrt{5}$ and any ambitious bespoke $s(12)$ bound
forces the threshold/segment/moving-resource machinery.
Everything mathematical from the run was held `unresolved` with `needs_review` overnight
per the unattended rules; the verification review below resolved every hold the same
day.

**As of 2026-08-31, evening.** The owner moved the review from their queue to the
repository’s own rubric — determinations, not deferrals — and
[session-060](packing/campaign/agent-sessions/session-060-verification-review.md) is
running it as `BC-106` under `think-ngf0` in
[agenda-011](packing/campaign/agendas/agenda-011-verification-review.md).
The determinations, each grounded in [conventions.md §4](conventions.md#4-evidence) and
the frontier evidence contract: **Theorem 8’s audit is verified** and fully
machine-checked (`E-bentz46-theorem8-audit`); **the Lemma 10 settlement is verified and
now source-settled** — the published page image itself prints the transposed
$(1, 1.74)$, so the defect is the journal’s, recorded as `defect-found` on
`E-bentz-2010-proof` with the partial Theorem 9 audit in `E-bentz13-figure2-audit`;
**exp-046’s hold is cleared with H-044 undisposed by its own registered amendment** (the
miss is determinate under both readings); **the m = 8 parking statement stands as exact
arithmetic**; **the τ* diagnostic stays uncertified by construction** — final typed
status, nothing pending.
The green17 determination became an upgrade: the independent interval certifier built
for the review (`cases/green17/interval_audit.py` — exhaustive exact integer
branch-and-bound over the full pose space, pair-handoff and wall-tightened discharge
rules, negative controls refuting tampered sets and oversized sides with exact
witnesses) proved the run’s $17/4$ was the cell plan’s ceiling, not the set’s: the same
sixteen points certify at $4426213/1000000 = 4.426213$, the cell certificate was rebuilt
there (right-wall Lemma 4 rectangles replacing the near-slabs), and
**`verified_lower_bound` at $n = 17$ and $n = 18$ moved to $4.426213$ on two independent
formal methods** (`E-green17-sixteen-point-lower`, `E-green17-interval-audit`), the
set’s exact ceiling $753/250 + \sqrt{2} \approx 4.42621356$ bracketed by certification
at $4.426213$ and refutation at $4.427$ and typed as follow-on.
The assembled case is the 2026-08-31 verification review under `docs/project/reviews/`;
the owner reviews the PR as a whole.
Follow-ons stay on their beads (`think-1o1f`, `think-q6vy`, `think-07t7` paused,
`think-0z9b`); `BC-097` and `BC-089`’s remainder remain the sanctioned gate filler.

**Session 061 summary.** The review’s epistemics became infrastructure: verification is
the highest rung supported by the evidence a result cites, regardless of who performed
it; confirmation records what this repository has read, replayed, or established.
[Session 061](packing/campaign/agent-sessions/session-061-epistemics-codification.md)
codified that distinction as `BC-107` under `think-n8vl` in
[agenda-011](packing/campaign/agendas/agenda-011-verification-review.md), a
`pipeline-improvement` slice.
[`epistemics.md`](epistemics.md) at the repository root now owns the four axes —
`V0`–`V5`, `C0`–`C5` with structural promotion checks, anchored significance that never
gates, and a scoped novelty classification — and the results register
([`packing/frontier/results.yaml`](packing/frontier/results.yaml), rendered as
[`RESULTS.md`](packing/frontier/RESULTS.md)) declares the whole results `T-001`–`T-016`,
whose declared rungs `devtools/check_results.py` checks against cited evidence, required
notes, and review metadata on every validation run.
Unsupported promotion and unexplained understatement fail the build.
The register subsumes the review’s determinations (the $s(17)$/`s(18)` upgrade is
`T-001`/`T-002` at `V4`/`C4`) and the legacy first-party theorems (the Stromquist repair
is `T-010`; this document’s own `T-1`–`T-4` below remain declared shorthand).
softschema is upgraded to `0.8.0` across the schema toolchain in the same slice.
The one-shot post-merge check found main’s full surface still red on one negative
control, behind the same mask D-407 named: the worker-snapshot link copy covered the
pruned archive but not the pruned renderings, and the control’s expected message lagged
the ledger’s round count — fixed as `D-409` and `D-410` on this branch, with
`epistemics.md` added to the snapshot’s root documents before the same gap could ship
again. Research follow-ons are unchanged on their beads.

**As of 2026-08-31, late evening — historical agenda-012/013 launch record.**
[X-011](packing/campaign/explorations/X-011-controls-are-not-targets.md) reconciles the
new $n = 17$ weighted certificates, the $n = 68/69$ precision gap, the medium-case
construction ladder, and the opportunity cost of a thirteenth open-ended $n = 5$ round.
[Agenda-012](packing/campaign/agendas/agenda-012-weighted-proof-precision-bridge-and-cross-scale-controls.md)
turns that synthesis into three disjoint first-wave blocks with real beads and 15--30
minute check-in cells: `BC-108` runs an independent-implementation agreement check on
the proposed $4.5058$ certificate while naming shared assumptions; `BC-109` builds the
hash-verified parent-child serialization bridge at $n = 68/69$; and `BC-110` decides
whether $n = 50$ can become the rational exact-promotion control.
They were scheduled to run in parallel, followed by `BC-111`’s bounded checkpoint.
The dependency-linked successors are already filed.
[Agenda-013](packing/campaign/agendas/agenda-013-nine-hour-autonomous-run.md) is the
owner-authorized nine-hour execution graph on one pull request: 150 minutes for those
three first-wave blocks, a 15-minute W5 efficiency checkpoint, 30 minutes for BC-111,
180 minutes for one positive or refusal-path continuation per lane, 30 minutes to
measure throughput again and freeze review packets, 90 minutes for three independent
reviewers, and 45 minutes for synthesis and final validation.
Every wave boundary requires a commit, tbd and generated-view reconciliation, validation
receipt, push, and PR update.
Existing `BC-010` gets one final 90-minute discriminator with a matched $n = 10$
transfer under dedicated bead `think-iivb`. Its first cell freezes both fixtures, the
observable, threshold, and refusal conditions before measurement.
Only a passing transfer may remove `BC-011`’s blocked hold; a refusal stops the
dedicated `BC-011` through `BC-014` chain and parks H-023. Legacy owner `think-1s0h` is
not the queue gate. Those launch instructions are retained as chronology; use the
[Current Handoff](#current-handoff) for the live entry point.

**The parallel recognition slice remains `BC-089` on `think-d0j1`** in
[agenda-009](packing/campaign/agendas/agenda-009-pipeline-hygiene-and-the-search-reassessment.md):
agenda-012 transfers $n = 50$ to `BC-110`, leaving thirteen disjoint cases on BC-089;
$n = 54$ follows only if that result shows nested-radical representation is the next
missing seam. The robust-rational sweep and typed $n = 53$ refusal remain on the parent
bead. `BC-049` on `think-xdly` is the research cell all of the mathematics below sits
under, and it stays open.

**$n = 40$ is infinitesimally flexible**, exactly, over $Q(\sqrt{2})$: seven retained
directions turn the sixteen squares of its tilted block and leave the frame fixed, and
every one is refused at second order by a verified self-stress.
The property stays `undetermined` because an infinitesimal flex is not a motion — the
gaps curve shut at order $t^2$ — so what is settled is that no *first-order* argument
can establish rigidity there.
Getting further needs an instrument this repository does not have: the cone is bounded
to dimension 45 against six dimensions of anything found admissible, and closing that
gap means reasoning about $2^{42}$ corner disjunctions without enumerating them.

The correction underneath it generalized.
Göbel’s published family is *exactly* the best known at $n = 5$, $40$, $65$ and $89$;
all four now have exact constructions here, and the last two turn out to be what their
retained decimal witnesses were all along — agreement to $5 \times 10^{-33}$ identifies
rather than merely permits.
$n = 28$ is the near miss that stops the obvious guess: the family gives it a valid
packing $0.004$ worse than the best known, whose optimum is at algebraic degree 6 and is
not in the family at all.
Take the next slice from [`agenda-map.md`](packing/campaign/agenda-map.md).

`BC-017` delivered its readiness input and stopped there.
The $n = 3$ full-cell control already retained the target-free execution-plan receipt
the commitment asked for, so the slice produced what that receipt authorizes instead: on
the same three-square subject the structural plan reports 4 seated-wall equalities and 8
open-wall inequalities against 2 contact equalities and 1 non-edge inequality, while
`solve_cell` builds 12 containment rows and 3 pair rows — **the same twelve and the same
three**. Every total agrees and every composition does not, so the LP-solve half of the
exit is reachable and `pair_tests` does not transfer between instruments that both
report it.

`BC-019` is closed. The contact-assembly contract is at `contact-assembly-v2-draft` and
carries the clause it never had — **17 certificates and 13 typed limitations** over
$n \le 30$ — with the missing grammar move named rather than guessed: a primitive for
axis-aligned polyominoes that are not a bar, rectangle or corner L. `BC-024` is what
made that safe to say:
[X-008](packing/campaign/explorations/X-008-the-residue-is-axis-aligned.md) measures
that **every** component the grammar cannot express is axis-aligned — every
`other-polyomino` in the corpus has angle exactly zero — so all 295 tilted components
are already covered.
Wall seating splits the residue into two populations with nothing between them: 44
whole-record grid subsets on four walls, 65 corner-seated blocks on two.
`BC-038` is closed and rejected on measured arithmetic — 35 `evaluate_stress` calls
arrive with **eleven** distinct number fields, and `RowJetInventory` refuses a foreign
field by identity, so the floor is a `1.54x` ceiling against an exit wanting five-fold.
`BC-010` and `BC-029` were gated for four days on independent acceptance of `exp-045`’s
preregistered criterion, which an unattended runner may not grant to itself; on
2026-08-31 the owner accepted the round after session-050’s independent audit (findings
and the corroborating `-W` bridge are the experiment record’s Amendment and `D-404`), so
`exp-045` now records `decision: accepted`, `BC-029` is complete, and `BC-010`’s
readiness on the map is genuine.

**$n = 5$ is second-order rigid, and that is a first-party result.**
[X-007](packing/campaign/explorations/X-007-the-n5-optimum-flexes-once-and-that-once-is-shut.md)
settles the question `BC-049` asked, exactly, over $Q(\sqrt{2})$ at Göbel’s construction
rather than at the retained decimal witness — which is $2.4 \times 10^{-30}$ off the
diagonal and so infeasible at the scale a certificate works at.
The cone of infinitesimal motions is exactly the line spanned by rotation of the middle
square; the other fourteen coordinates are pinned by Farkas certificates verified in the
field; and that one direction is refused at second order by a verified self-stress.
This confirms and strengthens the numerical account `BC-069` reached from the promotion
side, including its observation that the contacting corner sits at the midpoint of the
contacted edge — which turns out to be the reason for both the first-order blindness and
the second-order obstruction.

The frontier property stayed `undetermined` then, and the reason is worth carrying
forward: second-order rigidity is not local rigidity, the step that would close the gap
is a curve-selection argument that `X-007` writes out as prose and no replay checks, and
the property enum has no word for what was actually established.
What did change is everything saying why — `verified` rather than `numerically-checked`,
`exact-algebraic` rather than `numerical-multiprecision`, and a first-party evidence id
in place of the screen’s — which takes $n = 5$ out of the assessment tool’s ownership,
so it joins $n = 11$ as left to a stronger argument.
Both `D-354` guards stayed green without being edited, which was the test the change was
held to.

For $n = 5$ that stronger argument arrived on 2026-09-03. `BC-152` wrote the
curve-selection step out in full and checked it against an exact accounting of all 400
local inequalities, `BC-153` reviewed it independently, and the property now reads
`locally-rigid` at fixed side on a second first-party evidence record — see
[`T-014`](#results-established-here).

**Read [`OR-4`](operating-rules.md) before trusting any older queue.** `BC-081` found
that agenda-005 was advertising four commitments as takeable which agenda-006 had
already discharged, and four more blocked on conditions no reader could observe.
That is `D-374`, and the repair is [`agenda-map.md`](packing/campaign/agenda-map.md),
generated from every agenda and drift-checked in `--records` at `0.14s`. It is the queue
now; `BC-010` maps to its dedicated `think-iivb` gate, while `think-1s0h` remains the
broader H-023 research owner.

**The identity question moved twice, and both moves were corrections.**
[X-005](packing/campaign/explorations/X-005-identity-relation-and-its-controls.md) still
declares `contact + closure` the relation the atlas should count, but `D-375` records
that it had scored the atlas’s own relation at the wrong level — both of that relation’s
inputs are canonical under relabelling and `D4` by construction, so it is a quotient
statement, and the $n = 4$ labelled control it was refuted on can refute no
relabelling-invariant relation at all.

[X-006](packing/campaign/explorations/X-006-the-discriminating-control-at-n5.md) then
answers the question this handoff previously posed.
$n = 5$ **does** admit a discriminating control, and it is the pair `D-034` has been
quoting since 2026-08-23 without ever retaining: two endpoints sharing a contact
certificate, differing in geometric key, at a side difference of $8.9 \times 10^{-16}$.
It is retained now, and it discriminates whichever way its component count resolves —
the branch where the count is two refutes `contact + closure` itself.
What it waits on is that count, and `exp-042` already names the missing claim:
`A_to_B_stationary_connection`, first of its eleven declared scope refusals.
`D-034` stays outstanding, and no proof obligation shrank.

Everything below this paragraph is the accumulated record of how the program got here,
not the next action; `agenda-005` is closed and appears in it as history.
Block A is **closed**: `BC-047` under `think-y85e` and `BC-042` under `think-zmh8` both
met their declared exits in
[session 035](packing/campaign/agent-sessions/session-035-agenda005-block-a.md), which
is terminal. Precision is now manufactured in-repository rather than read off a source —
the published $n = 29$ system refines to 1000 declared digits with a reported residual
bound of $1.09829 \times 10^{-1039}$ — and the $n = 29$ contact structure is frozen with
89 incidences, six orientation classes, an empty ambiguity report and $97.5013$ decades
of separation, with the same extractor reproducing the known $n = 11$ structure exactly
under exact arithmetic.
`BC-045` is now closed at all four phases, in
[session 036](packing/campaign/agent-sessions/session-036-block1-interval-operator.md)
and
[session 037](packing/campaign/agent-sessions/session-037-block2-interval-calibration.md),
under [agenda-006](packing/campaign/agendas/agenda-006-overnight-research-blocks.md).
The interval route is built, calibrated against $n = 5$, $n = 10$ and $n = 11$, and run
at $n = 29$, where it certifies $s(29) \le 5.93383346267692918974379895098$ at a
declared relaxation of $10^{-20}$. That certificate is retained `unresolved` with
`needs_review: true` and promotes nothing: it sits $5.23371 \times 10^{-5}$ below the
standing verified ceiling, and whether it moves `verified_upper_bound` is a reviewed
human decision through the evidence contract.
`BC-054` is closed in
[session 038](packing/campaign/agent-sessions/session-038-block3-contact-assembly.md):
contacts now identify which features meet, and assembly turns a structure into equations
that vanish at the packing they came from.
Three findings there went against the promotion spec — counting rows cannot say whether
a system determines the pose, an angle class does not license an angle identity, and
seven of the $n = 29$ squares are reflected and refused by name.
The rank half of the first was later found to be measuring a bug rather than the
packings: see the `BC-059` paragraph below and [D-361](defects.md).
`BC-056` closed that first stretch, and the run then resumed rather than ending: a
review of the commit timestamps showed it had misread its own clock and stopped with
most of its budget unspent ([D-358](defects.md)). `BC-057` is closed in
[session 039](packing/campaign/agent-sessions/session-039-block5-witness-plumbing.md),
which built the interval checker and recorded the $n = 29$ certificate as evidence
without promoting it.
`BC-058` is closed in
[session 040](packing/campaign/agent-sessions/session-040-block6-chirality.md): a pose
is now a centre, an angle **and** a chirality, so the reflected squares are assembled
rather than refused and the $n = 29$ residual falls from $2.0$ to $1.3 \times 10^{-15}$
with the $n = 11$ calibration unmoved.
The feature-renaming cost that commitment was written to weigh was not paid — reflecting
the local axis leaves the corner indices alone.
`BC-059` is closed in
[session 041](packing/campaign/agent-sessions/session-041-block7-collinearity.md), and
the answer was that there were no stationarity conditions to derive.
The shortfall `close` had been reporting — four at $n = 11$, seven at $n = 29$ — was a
bug in assembly rather than a property of the packings: an `edge-edge` contact was
written as one equation where collinearity in the plane is two, which left one square
free to pivot about the shared point and drive its neighbour open at first order.
With both endpoints of the edge on the line the contact Jacobian reaches **full rank at
both sizes** — $34$ of $34$ at $n = 11$ and $88$ of $88$ at $n = 29$ — residuals unmoved
at $8.9 \times 10^{-16}$ and $1.3 \times 10^{-15}$, and `close` now refuses at both.
It is [D-361](defects.md), class `soundness`, direction `conservative`: it made the
pipeline look further from a solvable system than it was.
Göbel’s $n = 5$ has no `edge-edge` contact, is untouched by the repair, and kept a
genuine shortfall of one.
`BC-069` closes it, and the answer corrects the form the pipeline had been promising.
The condition is not first-order: `side_leak` reads $1.00 \times 10^{-16}$ there, so “no
admissible motion decreases the side” is already true and adds a dependent row.
The single free direction is a rotation of the centre square about its own centre, and
the contacts fail along it at $-0.25 t^2$ in both signs — an ordinary second-order
obstruction, so the pose is infinitesimally flexible and second-order rigid, and the
shortfall is a degenerate root rather than an unpinned optimum.
Differentiating the contact map along that direction takes the rank to **16 of 16** with
the residual unmoved at $1.11 \times 10^{-16}$, and each emitted condition expands to
exactly the statement that the contacting corner sits at the **midpoint of the contacted
edge** — an identity of the corner-edge contact type, checked against a midpoint
expression written independently of the derivative.
Both determined sizes are unmoved.
The misnaming is [D-363](defects.md).
`BC-060` is closed in
[session 042](packing/campaign/agent-sessions/session-042-block8-exact-solve.md), with
one answer and one refusal.
At $n = 11$ the promotion spec’s frozen margin rule recovers Trump’s published
degree-eight minimal polynomial from digits alone — $C = 12420$, $B = 36.85$, $M = 200$,
a relative residual of $4.99 \times 10^{-338}$ at $B + M$ still falling to
$3.38 \times 10^{-412}$ at $2B + 2M$ — and discharges it as irreducible over $Q$ with an
isolating interval containing the refined value.
At $n = 29$, on a thousand digits with a reported residual bound of
$1.09829 \times 10^{-1039}$, `pslq` returns **nothing at any degree from 2 through 20**
below a coefficient bound of $10^{22}$: not one degree reached a clause.
The contrast is the finding, because the planning probe on the ~98 serialized digits got
relations at almost every degree from 8 to 21. A search that answers when under-fed and
falls silent when fed properly is evidence about the number, and what it bounds is
concrete: if the Kingbird solution has degree twenty or less, some coefficient of its
minimal polynomial is at least $10^{22}$. That is the measured reason the interval route
carries the $n = 29$ bound.
`BC-065` is closed in
[session 043](packing/campaign/agent-sessions/session-043-block9-degree-bound.md), and
it says how to read that refusal.
Under $u = \tan(\theta/2)$ the published system rationalises over $Q$ into six
polynomials with total degrees $[11, 15, 10, 15, 7, 6]$, so the Bézout bound on the
solution variety is $1{,}039{,}500$: **degree twenty surveyed a corner of the space, not
the space.** Every equation is degree one in $s$, and solving the smallest for it gives
$s$ as a rational function of two half-angles alone, leaving five equations in five
unknowns. Eliminating those is where the exact-algebraic route either succeeds or is
shown to be out of reach at $n = 29$, and it is left to its own budget on `think-obgk`.
The bound reads as “not small” rather than “this large” — Bézout is loose for a
structured system.
The next slice is **`BC-066` under `think-obgk`** — eliminate the five
equations in five half-angles that `BC-065` left, inside a declared cap, because it is
the only remaining block that can change what this run concludes about $n = 29$.
`BC-061`, `BC-069`, `BC-067`, `BC-068`, `BC-062` and `BC-063` follow, with `BC-064`
reserved and last; the ordering and its reasons are the
[continuation schedule](packing/campaign/agendas/agenda-006-overnight-research-blocks.md#the-continuation-schedule),
and
[run-002](packing/campaign/research-loop-logbook/run-002-2026-08-29-overnight-promotion-blocks.md#where-to-resume)
carries what a fresh agent needs that the diff does not show.
[Session 044](packing/campaign/agent-sessions/session-044-agenda006-continuation.md) is
terminal, and closed eleven commitments.

**The next slice is `BC-074` under `think-eb29`, and it is a `documentation-pass`.**
That workflow — W8 — is new, added because this run demonstrated the gap it fills: the
record moved a long way in a day while the front door did not move at all, and nothing
in the gate noticed.
`check_synopsis` binds this document to the artifacts; there is no equivalent for
[`README.md`](README.md) or [`TUTORIAL.md`](TUTORIAL.md), so they drift silently.
Its checklist is the
[documentation-pass runbook](packing/campaign/documentation-pass.md), and its one hard
rule is that it reconciles rather than authors: a claim the record does not already
carry is not a documentation change, and a disagreement the artifacts cannot settle is a
defect rather than a rewrite.
[D-367](defects.md) is what the alternative looks like.

`BC-066` attempted the elimination and reached **a measured wall rather than an
eliminant**, which is the exit that commitment names.
Three `msolve` runs on the six-equation system: over $Q$ in an elimination order, F4 was
OOM-killed at degree 32 after 25m09s with `13.8 GB` resident, having completed degree 31
on a $656126 \times 1670545$ matrix; mod $1073741827$ in the same order the matrix
dimensions were identical degree for degree; and mod the same prime in plain grevlex —
an order of magnitude cheaper per matrix — the pair list still grew monotonically to
21,661 with no basis inside a declared 25-minute cap.
**Neither predicted failure mode is what stopped it.** Coefficients cannot swell over
$F_p$, and the cheapest monomial order did not terminate either, so what the runs
measure is the size of the ideal rather than the arithmetic carried through it.
The claim is narrower than “out of reach”: two threads and 15 GB is not a proof of
intractability.
What it establishes is that the interval route carries the $n = 29$ bound
for a measured reason, and that the next thing to try is a smaller question rather than
a bigger computer.

That is `BC-070`, and its first half has landed.
Homotopy continuation needs no basis at all, and the mixed volume of the Newton
polytopes bounds the isolated solutions at **$15{,}744$** — sixty-six times tighter than
the Bézout bound of $1{,}039{,}500$, computed in nine seconds.
The stable mixed volume is equal to it, so the bound covers every isolated solution
rather than only those in the torus.
So **the Kingbird solution has algebraic degree at most $15{,}744$**. Kingbird’s, not
$s(29)$'s: $s(29)$ is the optimum, Kingbird’s packing is the best known and is not
proved optimal, and the bound gap there is about $0.46$. That is still far beyond what
an integer-relation search can reach, and saying otherwise would overstate it: what it
replaces is an unusable bound with a merely large one, computed from the system rather
than guessed.

`BC-067` closed the exact route’s loop at $n = 11$, where the answer is published.
`discharge` stops at the side, which is a claim about a *number*; the round trip carries
it back to a claim about a *packing* — eleven squares, fourteen touching pairs, valid
under `exact_sign`, and the reconstructed side equal to the field generator **exactly**.
The obstacle is real and $n = 11$ is where it is avoidable: a pose unknown $t_i$ is an
angle and has no representation in $Q(s)$ at all, but Trump’s construction is already
over $Q(u)$ with $u = \tan(a/2)$, so the question reduces to recovering $u$ from $s$.
That recovery is a derivation rather than a search — $Q(s) = Q(u)$, both degree eight,
so writing each $s^i$ in the power basis of $Q(u)$ gives a square rational system with
one solution, and a singular one is refused rather than fitted.
The continuation runs the missing middle layers first, with the efficiency and research
cells deliberately last.
The full ordering for the sessions after it — including which of the two `priority: 0`
commitments goes first and why — is the
[session queue](packing/campaign/agendas/agenda-005-symbolic-promotion-and-identity.md#the-session-queue),
which is the one place that ordering is written down.
The narrative below is historical and its earlier “next bounded slice” pointers are
superseded by this paragraph.

The replan followed a correction recorded in
[X-004](packing/campaign/explorations/X-004-n29-exact-promotion.md).
The retained $n = 29$ SVG does not merely serialize a `FindRoot` result: it publishes
the **complete closed system** — nine slide scalars in closed form and six equations
$f_1 \ldots f_6$ in $\lbrace s, a, b, c, d, i\rbrace$ — **and the layout map**, whose
`<use>` transforms are written symbolically in those same names.
[`cases.kingbird29.verify_svg`](packing/cases/kingbird29/verify_svg.py) had already
transcribed all of it and used it only to evaluate residuals, never to solve.
Solving that same transcription reproduces the record to all fifteen published digits
and reaches a maximum equation residual of $1.11 \times 10^{-1200}$ in about six
seconds. So `BC-042` and `BC-043` gate nothing at $n = 29$; they generalize the route to
sizes with no published system.

That moved the prize onto `BC-045`. Certifying the reported $n = 29$ value would move
`verified_upper_bound` from the Schadt rational to Kingbird’s, closing
$5.23 \times 10^{-5}$. Two routes reach it: `BC-044` recovers a minimal polynomial and
discharges it exactly, which is stronger but of uncertain feasibility — a completed
sweep found no integer relation through degree twenty with coefficients below $10^{22}$
— while `BC-045` needs no polynomial at all.
The robust route was the one with no specification, so that specification now exists.
The witness contract already named `interval-certified` as a method that may carry
`verified`, and the checker is now built: `scalar.kind` gains `interval-enclosure`,
`exact_verify` replays an interval witness instead of raising `checker-not-built`, and
the $n = 29$ certificate is retained as
[`kingbird-n029-2026-interval`](packing/witnesses/kingbird-n029-2026-interval.yaml)
under [`E-n029-interval-certified-upper`](packing/frontier/evidence.yaml).
Recording is not promotion: `verified_upper_bound` has not moved to it.

The standing rule is unchanged and applies to every block: an unattended runner may
apply the accept rule only conservatively.
A round that certifies $n = 29$ is recorded `unresolved` with `needs_review: true`, and
a human makes the accept decision.

PR 45 is merged and
[session 025](packing/campaign/agent-sessions/session-025-pr45-performance-continuation.md)
is terminal.
[Session 026](packing/campaign/agent-sessions/session-026-balanced-research-session-a.md)
is the terminal first-session midpoint in the two-session
[balanced ten-hour agenda](packing/campaign/agendas/agenda-003-balanced-ten-hour-research-program.md).
[Session 027](packing/campaign/agent-sessions/session-027-balanced-research-session-b.md)
stopped on an external provider usage limit after ten of eleven phases, and
[session 028](packing/campaign/agent-sessions/session-028-bc032-n29-promotion-inventory.md)
is the terminal successor that executed its one unexecuted phase.
[Session 029](packing/campaign/agent-sessions/session-029-finish-agenda-003-cycles.md)
closed the remaining agenda-003 commitments on measurement, and
[session 030](packing/campaign/agent-sessions/session-030-work-model-and-cell-collision.md)
re-glossed `BC` as *bounded commitment*, retiring a collision with the
linear-programming sense of `cell`, and made the bead / commitment / phase layering
explicit in the orientation docs.
[Session 031](packing/campaign/agent-sessions/session-031-merge-main-and-land-pr48.md)
merged main and found the merged tree failing two gate steps the pre-merge tree passed,
because the atlas SVG work pushed the negative-control mutation snapshot past its size
cap. That is fixed and pinned, and the gate is green on the merged revision.
[Session 032](packing/campaign/agent-sessions/session-032-block1-missing-mutations.md)
closed agenda-004’s first block: twelve pre-certificate mutations are now enforced on
twelve distinct failure identifiers, so exp-045’s admission gap is closed.
[Session 033](packing/campaign/agent-sessions/session-033-block2-run-exp045.md) ran
exp-045 itself, and
[session 034](packing/campaign/agent-sessions/session-034-block3-guards-and-joins.md) is
the terminal successor: it closed `BC-035` and `BC-041`, adding four guards that did not
exist, each verified to fire rather than merely to pass and each pinned by its own
negative control. Negative controls rise from 76 to 80. The next bounded slice is
`BC-038` under `think-kdil`, the row-jet inventory reuse, which exp-045’s terminal
disposition unfroze.
Both declared determinations report `criterion_met` — canonical pure `-W` is excluded at
A, the interior, and B, and the `-W` coefficients equal the separately derived `+W`
values — and record-and-replay agree.
The round is recorded `unresolved` with `needs_review`, not accepted: an unattended
runner may apply the accept rule only conservatively, and the sixth admission condition,
an independent post-change audit, is outstanding.
The next bounded slice is `BC-035` under `think-cja6`, the pipeline guard consolidation,
because exp-045’s acceptance waits on a human and the mixed and transverse successor
directions have no instrument.
Exactly four distinct reachable failure modes existed, with no slack: a first inventory
counted seven candidates by grepping raise sites, and tracing `proof_core`’s call graph
cut that to three reachable identifiers across four conditions.
The n=29 certificate was also regenerated at the tool’s default precision, closing a gap
between the documented command and the recorded artifact.
Q-BC032-a is answered: the $4.94 \times 10^{-11}$ relaxation is an artifact of the
promotion route, not a property of the pose, and six independently verified promotions
beat the recorded baseline.
`BC-028`’s trigger passed, so its inventory-reuse implementation is ready but sequenced
behind exp-045. The outstanding work is now carried by
[agenda-004](packing/campaign/agendas/agenda-004-guard-repair-and-instrument-unblock.md),
which gives each remaining item its own workflow entry.
`BC-027` is complete.
The $n = 5$ H-023 successor under `BC-029`, `think-whwc`, and `think-1s0h` is no longer
an instrument blocker: exp-045 has run and is terminal — `accepted` since 2026-08-31,
after the independent audit its registration required — excluding canonical pure `-W` at
all three strata while every connectivity, component, isolation and terminality claim
stays refused. CG-010 is structurally complete under `BC-030`; BC-016 is blocked under
`think-3yv8` on retained poses, an executable glued row, symbolic tie labels, and a
receipt checker, while BC-017 under `think-u97a` remains the ready constructive W7 lane.

All $n = 1\ldots 324$ frontier entries now point to normalized witnesses and
deterministic house renderings.
The first hundred are calibration evidence, not an unseen holdout and not a new proof of
optimality; $n = 101\ldots 324$, promoted on 2026-09-07 under the
[expansion plan](docs/project/specs/active/plan-2026-09-07-atlas-expansion-to-324.md)
and frozen at commit `6e21c4ca`, is the unseen corpus a confirmatory run may use once
its instrument and grammar are frozen, and the calibration-only layers stay pinned to
the first hundred. The atlas source inventory retains attributed Kingbird-derived
numerical facts but no raw Kingbird SVG because the review located no express
redistribution terms; that conservative repository policy is not a legal conclusion.
A broad same-angle contact census covers 1,782 of 1,860 non-grid squares, but the
stricter bar/L/rectangle partition establishes 3 of 36 non-grid cases inside its narrow
budget. Two cases are conclusively outside that budget, 23 have no partition in the
registered candidate universe, and eight are search-capped and therefore indeterminate.
Contact components also retain substantial internal sliding freedom, so component count
alone is not a defensible chunk cost.

The target-free contact-scaffold layer now retains 11,013 exact size-five signed-contact
orbits as an abstract, no-geometry atlas.
Its local realization prefilter rejects mixed angle classes before solving and still
omits walls, non-edge separation, container fit, whole-packing feasibility, and
optimality. CG-010 now adds one separate literal axis-aligned three-square structural
cell: all twelve wall decisions, every contact/non-edge pair and oriented axis, the 48
D4-by-relabeling images, a replayable canonical witness, and separate candidate-domain
and executed-work prices.
It performs zero LP solves and contains no geometry.
BC-016 prerequisite instrumentation remains blocked, so the next boundary is BC-017’s
target-free tagged structural execution plan and derived accounting.
Actual numerical compilation remains blocked on unfrozen open-wall, nonedge, and
contact-overlap semantics.
This is not an H-044 verdict or an $n = 11$ run on the inspected calibration corpus.

The H-023 line shows why the distinction matters.
Session 004 used W3 to turn an ambiguous terminal-family observation into the
falsifiable connectivity hypothesis.
Session 009 first used W4 to make basin events and exact identity controls admissible.
W6 then produced exp-033’s exact fixed-angle face and exp-034’s angle-and-slide sheet.
A W2 instrument review found D-194 and D-195 before the next measurement, preventing a
reused contact differential and an invalid alternative-row interpretation from entering
the result.
W6 resumed only after the corrected criterion was frozen; exp-035 then proved
exact first-order directions outside the sheet without proving nonlinear realization.
W3 turned that limitation into exp-036’s registered second-order obstruction, and W6
then excluded the displayed direction from the true tangent cone.
Exp-038 now certifies the complete branchwise linearization-cone inventory and leaves
transverse and mixed nonlinear realization open.
Exp-039 then certifies one connected five-dimensional fixed-angle cell-local LP-optimal
position polytope and twelve exact paths in release classes R1, R2, R3, and R6. Its
positive pathwise first-order stresses do not make the whole polytope stationary or
classify a terminal component.
When the post-round strict gate failed, W4 separated stale controls from an independent
deep-golden solver rejection.
That bounded solver repair was recorded under the owning review phase before W7 existed.
Future packing-pipeline repairs whose promised output is the implementation itself enter
W7; historical phases are not relabelled after the fact.
The current terminal transfer line is owned by `BC-010` under `think-iivb`; `think-1s0h`
retains the broader unresolved H-023 question without gating the agenda.
[Session 015](packing/campaign/agent-sessions/session-015-four-hour-r4-r5-loop.md) is
terminal after reaching its declared eight-phase cap, and
[session 016](packing/campaign/agent-sessions/session-016-final-hour-continuation.md) is
the completed final-hour continuation; it preserved the original deadline without
extending an expired phase or relying on controller memory.
[Session 017](packing/campaign/agent-sessions/session-017-research-loop-efficiency.md)
is the initial W5 efficiency record, and
[session 018](packing/campaign/agent-sessions/session-018-efficiency-plan-refinement.md)
is its measured planning refinement.
[Session 019](packing/campaign/agent-sessions/session-019-native-timing-correction-spike.md)
corrects the Codex timing instrument, freezes both named task trees, and replaces
estimated delay attribution with native per-turn rollups by model and thinking level.
[Session 020](packing/campaign/agent-sessions/session-020-fast-pr-lane-spike.md) acts on
that baseline: the first hosted required surface finishes in 46 seconds, exhaustive
exact work and complete macOS move to direct integration events, and two-worker controls
save 58.22 seconds on the full branch.
[Session 021](packing/campaign/agent-sessions/session-021-pr41-performance-integration.md)
updates that lane onto current main, restores cheap exact guards to required PR
validation, preserves explicit worker caps, and targets PR 45’s measured census tail.
These W5 sessions measure and improve the research and validation loops but do not
supersede session 016’s scientific handoff or authorize exp-045 implementation.
Session 015’s first bounded W6 slice stopped exp-040 unresolved before retained
measurement after independent review found five finite proof-perimeter gaps in the draft
R4/R5 checker. Exp-041 froze the exact five-blocker correction at `e26fae9`, then
rejected its complete-zero-inventory criterion on a new endpoint-only axis without
refuting path feasibility.
Exp-042 corrects that endpoint inventory and meets the full frozen criterion from engine
commit `2980fdc`: six R4/R5 paths, both owner stresses, and twenty semantic controls
pass retained generation and replay.
The result is pathwise first-order only.
Exp-043 then stops its pure `-W` test before retained measurement: the draft checker is
a resume point, but it does not yet derive production rowwise second-order constants,
consume a full exp-034 acceleration witness, or mechanically route the two-scale proof.
The following W7 phases provide a case-free exact-jet helper, complete production row
builders for all six source matrices, normalized nine-row stress evaluation with every
correction column retained, and a formula-derived exp-034 sheet control across both
owner inventories. Focused tests and independent review accept that substrate at
checkpoint `8ee367b` while refusing branch completeness, scale routing, and obstruction.
Exp-044 freezes the separate case-level integration but is terminal unresolved with no
target run or result JSON. The published checkpoints separate helper substrate
`8ee367b`, accepted memoryless design `027349b`, and full-gate pre-terminal state
`3629bf4`. Session 016’s terminal handoff owns the branch, read order, validation, exact
fifteen-record scale inventory, mutation map, and successor artifact paths, so no
controller memory is required.
Session 027’s active BC-017 slice under `think-u97a` builds the admitted target-free
tagged structural plan and exact derived accounting.
It retains `full-cell-execution-semantics-unfrozen` instead of compiling or running a
numerical full-cell solver before returning to the scheduled W5 inventory.
Exp-045 remains a typed instrument blocker with no pure `-W` target data.
The `-W`, mixed-angle, whole-stationary-component, and unequal-side-clearance questions
remain later slices; D-239 is a separate W7 line.
Do not start basin-frequency work or reinterpret exp-035 through exp-040 as a
connectivity proof.

## What Is Built

A documented method here is not necessarily an available one, and implementation status
has three values rather than two.

| Status | Means |
| --- | --- |
| **built** | Exists, runs, and is exercised by `packing-validate` |
| **built, not admissible** | Runs and produces output, but that output cannot yet support the claim it looks like it supports. The blocking defect is named |
| **unbuilt** | Documented, tracked as a bead, and not implemented. No result may assume it |

Most of the risk in this project lives in the middle row, because a component that runs
and prints a plausible number is the shape of every flattering soundness defect logged
here.

### The exact layer—built

| Component | What it does |
| --- | --- |
| [`sqpack.field`](packing/src/sqpack/field.py) | Exact arithmetic in $\mathbb{Q}(\alpha)$: exact zero and sign, modular or complete supported-quartic irreducibility certificates, and Sturm certification that an interval isolates one real root |
| [`sqpack.verify`](packing/src/sqpack/verify.py) | Separating-axis validity generic over scalar type; exact predicates support verification and numerical predicates support checks |
| [`sqpack.witness`](packing/src/sqpack/witness.py) | `Witness/v2` loading, inspection, finite numerical checks, rational/algebraic verification, SVG rendering, and robust rational promotion |
| [`cases.trump11.packing`](packing/cases/trump11/packing.py) | The $n = 11$ witness, exactly, in $\mathbb{Q}(u)$ |
| [`cases.gobel5`](packing/cases/gobel5/) and [`cases.gobel10`](packing/cases/gobel10/) | Exact degree-two constructions and negative controls at $n = 5$ and $n = 10$ |
| [`cases.trump11.derive_field`](packing/cases/trump11/derive_field.py) | Re-derives the degree-8 field from the published polynomial, factors over $\mathbb{Q}$, and selects the root by isolating interval |
| [`cases.trump11.verifier_limits`](packing/cases/trump11/verifier_limits.py) | Demonstrates both float failure modes against the same packing |

[D-053](defects.md) is fixed.
`NumberField` now rejects reducible polynomials, intervals with zero or multiple roots,
and endpoint roots before any sign decision.
It uses an irreducible finite-field reduction when available and a complete
factor-exclusion fallback for monic integer quartics; other inputs fail closed when
neither supported certificate establishes irreducibility.
Exact rational input is the explicit degree-one case.
This makes supported generic algebraic input sound at the field boundary; it does not
infer the correct field or exact geometry from an arbitrary decimal source.

### The refinement layer—built, with a floor

[`sqpack.research.quench`](packing/src/sqpack/research/quench.py) is the LP-in-cell
quench with class bracketing, and
[`cases.trump11.independent_lp_cell`](packing/cases/trump11/independent_lp_cell.py) is
an independent second formulation of the same feasible set.
Both are built and agree to $4.4 \times 10^{-16}$ on Trump’s cell.

Three named limits travel with every number they produce:

- [D-021](defects.md)—the float LP solver has a noise floor of about $10^{-11}$ in the
  side. No numerical comparison may claim a difference finer than that floor.
  The general fix is an **exact LP over certified rational or algebraic coefficients,
  which is unbuilt**; it is purely rational only for rational-coefficient cells.
- [D-052](defects.md)—coordinatewise stopping is not a certified local optimum.
  A quench that stops has stopped; it has not proved stationarity.
- [D-126](defects.md)—the work budget is wall-clock time, so contention changes how many
  LP solves a run performs.
  Price basin experiments by retained work units, not by the clock.

### The proposer layer—one instrument, and the interface is unbuilt

[`sqsearch/`](packing/sqsearch/) is the `f64` screening annealer, and it is the only
proposer the campaign has run.
Uniform multistart draws exist inside the census and the checkers, with the census
declaring its regime; the proposer *interface*—the contract that would make two
proposers comparable—is unbuilt.

The stock annealer now counts and emits every search-side pair evaluation, including
restart initialization, both local scans per move, and final retained-pose screening.
Its CLI still enforces move budgets, and the first downstream quench adapter discards
the all-chain summary, so this is a meter seam rather than an equal-work proposer
interface.

**Unbuilt, and each is a registered hypothesis with nothing behind it yet:** the
proposer interface and pair-budget enforcement (so no two proposers have ever been
compared at equal budget), δ-continuation, angle-class search *as a search*,
neighbour-transfer seeding, MAP-Elites retention, and billiard/inflation.

This is the record-finding lane’s live bottleneck.
The refiner takes the tested proved-control starts to residuals of $10^{-15}$ and leaves
the tested $n = 11$ starts at $6 \times 10^{-2}$, so proposal is where the gap is—and
proposal is the layer with the fewest built parts.

### The map layer—built, not admissible

| Component | Runs | Why its output is not yet the thing it looks like |
| --- | --- | --- |
| [`sqpack.research.canonical`](packing/src/sqpack/research/canonical.py) | yes | Tolerance grouping and exact hash pairs do not form a stable equivalence relation ([D-048](defects.md)); canonicalization is factorial on sparse symmetric endpoints ([D-049](defects.md)) |
| [`sqpack.research.atlas`](packing/src/sqpack/research/atlas.py) | yes | Promotes non-converged stopping points and cannot reconstruct discovery order ([D-050](defects.md)); frequencies merge without regime or identity provenance ([D-051](defects.md)) |
| [`cases.campaign_smoke.basin_events`](packing/cases/campaign_smoke/basin_events.py) | yes | An admissible `BasinEvent/v3` event certifies the producer contract and a terminal outcome, not a terminal component—identity stays blocked ([D-034](defects.md), [D-048](defects.md)). The twelve historical v2 poses remain inadmissible under the since-fixed [D-165](defects.md) |

**`distinct_basins` is a count of endpoint keys, not of connected terminal components.**
The exact $n = 3$ sliding family shows one connected optimal set producing many keys, so
the store can split a single component.
Until [D-034](defects.md) is resolved the discovery curve cannot plateau, the census
cannot saturate, and the rarity premise is **untestable rather than untested**.

Cheap endpoint summaries such as angle signatures and contact counts exist.
Exp-032 now supplies an exact known-answer boundary: complete $n = 3$ and $n = 4$
quotient models may assign components, while unsupported numerical observations remain
unresolved. A scalable retained-pose classifier is still unbuilt, so steering strategies
that depend on sampled component identity or descriptor distances remain unbuilt too.

### The promotion pipeline—built end to end, with the promotion itself withheld

The public `packing-witness promote` command implements **robust rational promotion**
for suitable decimal center-angle poses.
It rationalizes centers and rotations, tries an explicitly bounded dilation, writes
every corner as a rational, and verifies the result exactly before emitting it.
Failure is typed and leaves the source witness unchanged.

The retained Schadt $n = 29$ pose is the regression case.
The source decimal geometry passes its declared 300-digit calculation at tolerance
$10^{-100}$, with thirteen slightly negative best pair gaps hidden by that tolerance.
Robust promotion produces a different, slightly relaxed rational packing at
`2966942899906512939318226046481160904289990651293931822604648091421/500000000000000000000000000000000000000000000000000000000000000000`,
an increase of about $4.93 \times 10^{-31}$ in the container side.
The generic exact verifier and a small independent rational checker both accept all 29
squares and 406 pairs.
This formally proves the weaker upper bound; it does not verify the original decimal
pose, the tighter current Kingbird report, or global optimality.

The **reported-value path** has every component built, and still promotes nothing.

Each component is replayable.
[`promote.contacts`](packing/src/sqpack/promote/contacts.py) infers which features meet
and issues a typed refusal for any incidence it cannot decide rather than choosing one.
[`promote.system`](packing/src/sqpack/promote/system.py) assembles those into equations
that vanish at the packing they came from, one per contact type rather than one per
contact. [`promote.solve`](packing/src/sqpack/promote/solve.py) recovers a minimal
polynomial under a margin rule frozen as a test, because an integer-relation search
given enough digits returns a relation whether or not one exists.
[`promote.krawczyk`](packing/src/sqpack/promote/krawczyk.py) decides existence and
uniqueness over a box with directed rounding, returning `exists` and `unique`
separately, and nothing may be promoted from `exists` alone.
[`promote.roundtrip`](packing/src/sqpack/promote/roundtrip.py) rebuilds the packing from
the recovered field and compares the reconstructed side against the input, which is what
catches a contact structure that is valid but suboptimal.

The contingencies that made this look unbuildable are reported rather than assumed away.
At $n = 29$ the Jacobian turned out well-conditioned enough to contract in two
iterations, which was an open question rather than a given, and the contact Jacobian
reaches full rank at both determined sizes — $34$ of $34$ at $n = 11$ and $88$ of $88$
at $n = 29$. The shortfall that had suggested otherwise was [D-361](defects.md), a bug
in assembly rather than a property of the packings.

**One integration boundary remains.** The public
`packing-witness promote --strategy interval-existence` still raises the typed
`checker-not-built` gap, because the certification that has been done ran through
[`cases.kingbird29.certify_interval`](packing/cases/kingbird29/certify_interval.py), a
case-specific driver over generic library code.
A general path from an arbitrary `Witness/v2` to a certificate is not exposed, and the
typed refusal is the honest answer until it is.

The interval route certifies $s(29) \le 5.93383346267692918974379895098$ at a declared
relaxation of $10^{-20}$. Review adopted that certificate as the case’s
`verified_upper_bound` and as T-009. It remains $9.18974379895098 \times 10^{-15}$ above
the tighter reported value, which is still uncertified at its declared precision.

Exp-033 remains a distinct dedicated result: it bound two retained $n = 5$ float poses
to exact endpoints on one certified fixed-angle optimal face and supplied an exact dual
for that cell. The early quench archives still lack complete centers, and current
`BasinEvent/v3` controls are known-answer material rather than open-case record
candidates. Most public frontier entries still record side values without an imported
geometry witness.

### Verification Capability Ladder

The [verification tooling overview](docs/project/guides/verification-tooling.md) maps
feasible witnesses, point and threshold certificates, adaptive parent cores, rectangle
densities, and mixed covers to their actual checkers and remaining gaps.
Native point and threshold gates have complete distinct coverage methods.
The native rectangle prototype passes a complete analytic control; existing retained
rectangle-bound replays still use Tokoharu’s checker, with independent exact premises
and input binding. Complete native coverage of a retained external rectangle certificate
remains open under
[W7 / think-bmf3](docs/project/specs/active/plan-2026-09-29-native-rectangle-verification.md).
The overview also separates the newer zero-margin mixed covers and modified n50 bundle
from those formats, and distinguishes full replay, partial samples, receipt audits and
formal-kernel evidence.

| Capability | Current state | Boundary |
| --- | --- | --- |
| Inspect or render a supported witness | built and sound | Makes no assurance claim |
| Check decimal geometry with binary64 or multiprecision | built, numerical only | Requires actual precision and tolerance; output is always numerically checked |
| Verify rational witness geometry | built and sound | Proves feasibility and an upper bound, not optimality |
| Verify algebraic-number-field geometry | built and sound for accepted metadata | Constructor proves irreducibility and one isolated real root; caller must still supply the correct field and geometry |
| Import center-angle, center-basis, or corner data | built at `Witness/v2` | A source-specific adapter must resolve the source’s units and coordinate convention without guessing |
| Robustify a suitable decimal center-angle pose | built | May require an explicit side increase and certifies the new rational pose only |
| Certify existence around a well-posed contact solution | generic library components built; arbitrary-`Witness/v2` CLI unexposed | Needs outward-rounded boxes and a well-posed contact system; not guaranteed to succeed or to reach the reported value |
| Infer the correct contact model from arbitrary serialized geometry | mathematically contingent | Ambiguous near-contacts and underdetermined models must remain explicit failures |
| Prove global optimality from a feasible witness | separate mathematics | Requires a matching verified lower bound; no generic witness conversion supplies it |

### The proof lane—built and producing theorems

This is the lane that moved furthest in the recent rounds: it carries formal results,
not only instruments.

| Tool | What it establishes |
| --- | --- |
| [`cases.stromquist.printed_cover`](packing/cases/stromquist/printed_cover.py) | The printed $n = 11$ lower-bound proof is false as printed (exp-016) |
| [`cases.stromquist.repaired_cover`](packing/cases/stromquist/repaired_cover.py) | A source-distinct repair certifies $s(11) \ge 2 + 4/\sqrt{5}$ exactly (**T-4**, exp-017) |
| [`cases.trump11.tangent_cones`](packing/cases/trump11/tangent_cones.py) | Trump’s pose is locally isolated in the anchored chart (exp-013) |
| [`cases.small_n.optimal_moduli`](packing/cases/small_n/optimal_moduli.py) | Exact optimal configuration spaces at $n = 3, 4$ (exp-014, exp-015) |
| [`cases.n5.equal_side_face`](packing/cases/n5/equal_side_face.py) | Two retained equal-side $n = 5$ poses share one exact fixed-angle optimal face (exp-033) |
| [`cases.n5.angle_sheet`](packing/cases/n5/angle_sheet.py) | That face lies in an exact two-parameter angle-and-slide sheet of optima, at side $1 + 5\sqrt{2}/4$, above $s(5)$ (exp-034) |
| [`cases.n5.tangent_cones`](packing/cases/n5/tangent_cones.py) | Complete active first-order systems admit one displayed non-sheet direction (exp-035) |
| [`cases.n5.second_order_obstruction`](packing/cases/n5/second_order_obstruction.py) | That displayed direction is excluded from the true Bouligand tangent cone (exp-036) |
| [`cases.n5.tangent_inventory`](packing/cases/n5/tangent_inventory.py) | Both owner branches have the same complete first-order V-representation at A, the interior, and B (exp-038) |
| [`cases.n5.fixed_angle_polytope`](packing/cases/n5/fixed_angle_polytope.py) | Four release classes have exact paths in one connected five-dimensional cell-local LP-optimal position polytope, with positive pathwise first-order stresses (exp-039) |
| [`sqpack.local_rigidity`](packing/src/sqpack/local_rigidity/instrument.py) | The exact local system behind `T-014`: one injective half-angle chart, all 400 elementary inequalities, and a 128-condition neighbourhood on which the local feasible set is exactly the twenty active rows, carrying `T-012`’s first- and second-order data (exp-058, proof in X-012). It does not decide isolation — `isolation_decided` is false unconditionally — and X-012’s proof, not this package, closes the argument |
| [`cases.kingbird29.verify_svg`](packing/cases/kingbird29/verify_svg.py) | A 160-digit numerical reconstruction of the $n = 29$ SVG, rejecting H-042’s serialization-scoped three-class claim (exp-037). H-024’s formal prerequisite remains unresolved; the SVG is not a formal feasibility or optimality certificate |

**Unbuilt on this lane:** the `PoseBox` scalar and the interval branch-and-bound hook,
LP duals as unavoidable-set generators, and any Lean formalization.

### Compiled acceleration—unbuilt, deliberately

`sqpack-core`, the filtered kernel, the FLINT-backed algebraic scalar, and the language
bindings are all unbuilt.
That is a scheduling decision made by measurement rather than an omission: the current
pipeline is quench-dominated, and moving only the geometry kernel to another language
would not remove the measured LP-solver and wrapper cost.
Direct solver bindings or a compiled batch path may still matter; the phase begins by
re-measuring and builds only what the profile names.

### Reading the gate

`packing-validate` runs the steps registered by its validation table;
`packing-validate --list` prints the authoritative current inventory.
A green gate means every *built* component behaves as its checks describe; it says
nothing about the unbuilt ones, and it does not upgrade an inadmissible output.

**The gate is not environment-independent.** Endpoint identity depends on floating-point
behaviour in a degenerate linear program, so the same seed can reach a different
endpoint under a different toolchain, and a check written around one observed endpoint
can fail elsewhere. Separating portable mathematical predicates from stochastic
characterization is open work ([D-059](defects.md)).

## Terminology

These words are used in a narrow sense throughout this directory, the campaign
artifacts, and the beads.
Three carry controlled multiple senses—**exploration**, **cell**, and **quench**—and for
each, the rule for which form to write is stated with the definition.
Nothing below is a synonym for anything else below.

### Assurance, Methods, and Claims

**Verified means formal throughout this project.** An exact check, rigorous certificate,
or complete proof must decide the scoped claim and discharge its preconditions.
Every finite-precision calculation is **numerically checked**, regardless of its digit
count or tolerance. A source statement not established through either path is
**reported**.

| Assurance | Meaning | Formal conclusion? |
| --- | --- | --- |
| `reported` | A named source states the claim; the record preserves it without endorsement | no |
| `numerically-checked` | A finite calculation checked the declared predicates under recorded arithmetic, precision, rounding, and tolerance | no |
| `verified` | An exact check, rigorous certificate, or complete proof decides the claim and all assumptions are discharged | yes |

Assurance does not encode the method:

| Method | Required record | Assurance it can support |
| --- | --- | --- |
| `numerical-f64` | implementation and tolerance; binary precision is 53 bits | `numerically-checked` |
| `numerical-multiprecision` | implementation, actual decimal digits or binary bits, rounding, and tolerance | `numerically-checked` |
| `interval-certified` | outward-rounding implementation, input boxes, certificate, and replay | `verified` |
| `exact-algebraic` | rational or algebraic representation, field preconditions, certificate, and replay | `verified` |
| `published-proof` | complete source, theorem, scope, pinpoints, and assumptions | external `verified` |
| `proof-audited` | the published-proof record plus an independent audit | `verified` |
| `proof-assistant-checked` | proof object, theorem statement, kernel and toolchain, and replay | `verified`, with the smaller trust kernel named |

“Arbitrary precision” may describe a library; a result states the precision actually
used. `numerical-multiprecision` at 30, 100, or 300 digits remains numerical, and a
tolerance of $10^{-100}$ remains a tolerance.
Conversely, a rigorous interval certificate can be formal without listing one symbolic
coordinate, because outward rounding proves the claim for every point in its enclosure.

Reader views also name **origin** and **independence**. A complete published proof may
be formally valid without a local audit.
Whether anyone here has *read* it is a separate fact and is recorded separately, in
`external_review`: `not-reviewed` when the claim is transcribed and nobody here has
worked through the argument, `informally-verified` when someone here read it and found
no error, `defect-found` when someone here read it and it was wrong.

That field changes no assurance and promotes no method — a published proof proves its
claim whether or not we read it, and reading one is a careful human act, not the machine
check `proof-assistant-checked` names.
What it changes is whether a reader can tell the two apart.
Four of the six external proofs the register carries are `not-reviewed`. The two that
have been read are [Nagamochi 2005], the register’s most load-bearing external argument,
read on 2026-08-30 and recorded `informally-verified`, and [Bentz 2010], recorded
`defect-found` after the machine audit found Lemma 10’s replacement point transposed in
print. The distinction is not hypothetical: [Stromquist 2003]'s $n = 11$ argument needed
a source-distinct repair, which `E-n011-repaired-lower` supplies without repairing the
printed proof. An external certificate and a repository replay remain separate evidence
records. Running the generator’s own checker is not an independent implementation.
A page that says “interval verified” but publishes no certificate or replayable checker
stays reported with a `public-certificate-missing` blocker.

The [evidence inventory](packing/frontier/INVENTORY.md) is the generated roll-up of all
four facts across the register, including which evidence the hundred cases actually lean
on.
That last column is the one worth reading, and it needs its qualifier: the most-cited
record overall is the Kingbird register at 98, which is the catalogue everyone reports
from and is labelled `reported`. The dependency that matters is the most-cited argument
this repository did not produce — `E-nagamochi-lower`, cited by 88 of the hundred cases
and carrying the verified lower bound in 83 of them, the difference being the cases this
project’s own certificates have since taken off it: $n = 11$, $n = 12$, and $n = 17$
through $n = 21$. Being cited that heavily is a reason to open an argument, not a reason
to trust it, so it was read here on 2026-08-30; its record carries what was re-derived
and the four things that were not.

Novelty—whose result this is—is a further separate fact.
Its values differ in what they oblige, which is why each is recorded explicitly rather
than inferred from an absence:

| Novelty | Meaning | What it obliges |
| --- | --- | --- |
| `common-knowledge` | Elementary or folklore, like the area and grid bounds; nobody claims it | No citation is owed |
| `previously-published` | A named prior source established it; this entry reports, confirms, or replays it | Must name `source_key`; any public attributable artifact counts—paper, preprint, record table, or repository |
| `apparently-novel` | First established here and, to the best of this project’s knowledge from the archived corpus and the sources reviewed, not previously published | Must carry `source_reviewed`, dating the assessment. A statement about the search performed, never an assertion of priority |
| `confirmed-novel` | Priority independently established | Reserved; no entry carries it yet |

An entry without the field makes no novelty statement: not yet assessed, or the record
declines one, as exp-014 does for the quotient refinements.
Absence never means “not novel”.
`check_evidence_semantics` enforces the two obligations a machine can check.

Every formal conclusion names its object:

| Claim | Verification establishes | It does not establish |
| --- | --- | --- |
| witness feasibility | The supplied placement contains $n$ non-overlapping unit squares | best-known status or optimality |
| upper bound | $s(n) \le u$, normally from a verified feasible witness | a matching lower bound |
| lower bound | $s(n) \ge l$ under the proof’s stated scope | a construction at $l$ |
| exact value | verified upper and lower bounds coincide exactly | uniqueness or rigidity |
| derived structure | the named property, such as an orientation-class count | feasibility unless that is an explicit prerequisite |

Thus a verified feasible placement is a formal upper bound, not a verified record
optimum. The frontier may call the optimum proved only when its verified lower and upper
lanes meet. “Exact” should qualify the object—exact coordinates, predicate, bound, or
proof step. An exact formulation passed to a floating solver still produces a numerical
result.

### Work Units and Records

**Packing exploration.** The complete self-contained project at `packing/`: research
documents, sources, code, tests, plans, and campaign record.
Write the full phrase when this directory is meant.
Bare *exploration* retains the mathematical meaning under
[The Operations](#the-operations).

**Campaign.** The durable, multi-session square-packing research program under one
registry, evidence contract, and generated record.
This campaign lives in `campaign/` and contains bounded search, proof, validation, and
infrastructure questions.
Basin cartography is its current search objective, not the definition of the whole
program.
A campaign can span many series and agent sessions; neither is a synonym for it.

**Series.** One campaign-wide tooling generation and comparability boundary.
Open a new series when an instrument or regime change makes earlier conclusions unsafe
to compare or carry forward.
Each experiment still records its narrower subject, instrument, and provenance, so
sharing a series does not make unlike result shapes comparable.
The open `series-000` predates strict application of this rule; its
[series note](packing/campaign/series/series-000-smoke-and-calibration/README.md#current-scope-and-safe-reading)
states the safe reading, and `think-i08r` owns the persisted-record migration.

**Agent session.** One bounded interval of orchestrated work.
It may produce zero, one, or many experiments.
Most routine sessions need no separate record; `session-NNN` is the versioned recovery
and handoff artifact used when the escalation criteria apply, not a scientific
measurement.

**Workflow phase.** One contiguous interval inside a versioned agent session with one
workflow, one primary focus, one objective, and one clock.
A focus-only change starts another phase with the same workflow; a changed purpose
starts a phase under a different workflow.

**Focus.** The primary quality dimension emphasized during a phase: correctness,
process, insight, or efficiency.
The other principles still constrain and may contribute to the work.
Focus answers *what quality is being privileged*, while workflow answers *what kind of
result the phase promises*.

**Slice.** The smallest time-bounded action inside a phase.
It ends at a concrete evidence checkpoint and may be renewed only by stating the next
bounded question. A slice is not automatically an experiment; source inspection, a
checker repair, or one proof derivation can each be a slice.
A delegated mechanical slice inherits the coordinating phase unless it opens its own
independently tracked session.

**Hypothesis.** One registered claim stated so it could be wrong, with a criterion,
regime, and instrument.
It persists across sessions and series and may be tested by several experiments.
An open question that cannot yet carry a falsifiable criterion is recorded honestly as
such.

**Experiment.** One durable `exp-NNN` artifact recording one preregistered research
round in exactly one series.
It contains the method, typed results, effort, verdict, and links to raw evidence.
An experiment can aggregate several lower-level runs and is not an agent session.

**Round.** The bounded research work recorded by one experiment.
Use *round* for the act or its place in a sequence and *experiment* for the durable
`exp-NNN` record. They are one-to-one in this campaign; neither means one solver
invocation.

**Run.** One invocation or trial of a tool, solver, or proof checker.
Several seeds or conditions can produce several runs inside one experiment.
`runner.py run` is a command name that sequences experiments; it does not change this
definition.

**Result.** One typed observation inside an experiment—a record score, categorical
determination, paired comparison, or condition comparison.
The verdict applies the preregistered rule to the results; it is not another result
shape.

**Ledger.** A generated view over session, agenda, series, hypothesis, experiment, and
effort artifacts. It summarizes authoritative sources and is never edited by hand.

**Exploration report.** One free-form `X-NNN` idea record from which hypotheses may be
mined. Write the full phrase for the artifact.
It is distinct from both the packing exploration directory and the basin-exploration
operation below.

### The objects

**Configuration.** A placement of all $n$ squares: a centre $(x_i, y_i)$ and an angle
$\theta_i \in [0, \pi/2)$ for each, together with a container side $s$. That is $3n + 1$
real coordinates, 34 at $n = 11$. A configuration is *valid* when the interiors are
pairwise disjoint and all squares lie in $[0, s]^2$; touching is valid.

**Cell**—always a *cell of configuration space*: a choice, for each of the $C(n,2)$
pairs, of one candidate separating axis together with an order (which square is on the
low side). A configuration *lies in* a cell when those choices genuinely separate those
pairs in that order.
Fixing the angles and a cell turns the problem into a linear program; that is
[T-2](#the-cell-decomposition).

**Instance cell**—an $n$ carrying a declared role in the sweep: $n = 10$ positive
control, $n = 11$ target, $n = 12$ open-case calibration, $n = 17$ mechanism-matched
calibration.
A **control cell** is an instance cell whose answer is known before the run,
and a breach of one rejects the round regardless of outcome.

> Three senses collide, and all three appear in this document.
> **Write “cell” for the configuration-space object, “instance cell” for a sweep
> position, and “event cell” for a region of admissible centres—never bare “cell” for
> either of the last two.** In running prose about a round, prefer naming the $n$. The
> three are unrelated objects: one is where the LP is solved, one is what a round is run
> on, and one is where a certificate’s covered mass is constant.

**Basin (point-basin where the distinction matters).** The preimage of one pose returned
by a deterministic quench: the set of configurations the refiner carries to that
numerical endpoint. A point-basin is therefore defined *relative to a specific quench*,
which is why basin identity may not inherit the search’s tuning parameters—a quench that
merged nearby angles would make the word depend on the merge tolerance
([D-020](defects.md)). The current quench gives each terminal pose a reproducible
numerical candidate, but that does not make the terminal set discrete or decide whether
two candidates belong to one connected component.
D-021 bounds error in the scalar side only; it is not a pose- or component-resolution
theorem ([D-039](defects.md)).

**The point-basin exists, but it can be the wrong counted object.** A deterministic
quench returns a pose even when that pose lies on a connected terminal family.
Different neutral coordinates then produce different point-preimages and keys inside one
terminal component. D-034 records why a component census must quotient that family using
independently validated connectivity rather than declare the quench map undefined.

**The ladder.** The proved instances used as controls—`n = 5` and $n = 10$, both
$45^{\circ}$ mechanisms with closed-form optima.
The ladder validates *machinery*: no proved case exercises an irrational oblique angle,
so passing it says nothing about strategy at $n = 11$.

### The weighted-certificate objects

The lower-bound lane has its own vocabulary, and it is narrow in the same way the rest
of this section is. Each term is defined where the conditions themselves are stated, and
[`TUTORIAL.md`](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) develops all
five from first principles.

| Term | Controlled meaning | Where it is defined |
| --- | --- | --- |
| **atom** / **weight** | An exact point of a candidate container $[0, L]^2$, and the nonnegative rational bookkeeping mass assigned to it. An atom has no area, blocks nothing, and is never a packed square | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **atomic measure** / **mass** | The rule assigning a region the sum of the weights of the atoms lying in it, boundary atoms included; a region’s *mass* is what that rule returns. *Atomic* because all of it sits at finitely many points rather than spread over the container | [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **direction net** | The finite set of exact square orientations a certificate checks, carried as rational half-angle tangents and reaching $\pi/4$. The strict shrink condition is what lets a nearby net direction stand in for an unchecked orientation, so the net is not a sample | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **event cell** | One open region of admissible centres, at one net direction, on which the set of atoms a shrunken square covers is constant. A third sense of *cell*, unrelated to the two under [The objects](#the-objects), and never written bare | [`fractional.sweep`](packing/src/sqpack/fractional/sweep.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |
| **weighted fractional unavoidable-set certificate** | A finite weighted atom set whose total mass is below $n$ (`Condition 2`) but whose mass is at least one in every admissible shrunken square (`Condition 5`); with the symmetry, net and shrink conditions it proves $s(n) \ge L$. Burns’s and Massaccesi’s object; the instances here are this project’s | [`fractional.certificate`](packing/src/sqpack/fractional/certificate.py), [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works) |

`Condition 1` to `Condition 5` name the five conditions a certificate must satisfy and
are stated in the module above; they are not the confirmation rungs `C0` to `C5`, which
[`epistemics.md`](epistemics.md) owns.

### The operations

**Quench.** Two senses, both in use, and they do not conflict.
As a *map*, in Stillinger and Weber’s sense: the function sending a configuration to the
local optimum a deterministic refinement carries it to.
As a *component*, [`sqpack.research.quench`](packing/src/sqpack/research/quench.py):
this project’s implementation of that map—solve the LP in the current cell, move the
angles, re-solve, until fixed.
Say “the quench map” where the distinction matters.

**Polish.** Refinement *within* the basin a configuration is already in—driving the side
down to the local optimum without changing which local optimum that is.
This is what the quench does, and all it does.

**Exploration**—without a qualifier, the operation of reaching a different basin.
No amount of polish performs it, and nothing currently in the toolkit does it reliably
at $n = 11$. Write **packing exploration** for the project directory and **exploration
report** for an `X-NNN` artifact.

**Proposer** and **refiner**. The two halves of the loop, named separately because the
measurement that matters is which one is failing.
The proposer emits candidate configurations (today: the `sqsearch` annealer); the
refiner is the quench.
Building a better refiner cannot fix a proposer failure.

**Angle class.** A set of squares constrained to share one angle.
Trump’s packing has two classes at $n = 11$: six squares at $0^{\circ}$, five at
$a^{\ast}$. **Class bracketing** is the angle search that optimises over merged classes
by bracketing rather than by gradient, which is what a corner requires; `class_tol` is
the tolerance that decides which angles merge into one class.

**Corner** (equivalently *kink*). A point where the LP optimum as a function of the
angles has distinct one-sided derivatives, so no method assuming a smooth local model
converges to it. Measured at $n = 11$: $0.1747$ and $0.384$ per radian, through two
independent implementations ([T-3](#the-corner-and-the-method-it-forced)). Not a synonym
for “sharp minimum”—the derivative does not become large, it fails to exist.

**Rigidity.** A packing that has no non-trivial feasible infinitesimal or local motion
under the declared quotient and container condition.
Contact counts and visual pinning are candidates for this property, not proofs; they
require an active-constraint rank or stronger local certificate.
Exp-013 supplies that stronger certificate for Trump’s packing: every complete
branchwise fixed-side linearized cone is zero, and a finite-branch argument proves local
isolation. It does not quantify the neighborhood or prove global optimality.

**Terminal family** (called a *flat basin* in older campaign prose).
A local-optimal terminal set that is not an isolated point.
Its local dimension is the nullity of the appropriate independent active-constraint
Jacobian after quotienting symmetries and accounting for inequalities and stratum
changes. Raw contact counts cannot supply that rank: contacts may be dependent, one
contact description may encode several scalar conditions, and angles and separating
cells may change along a motion.

At $n = 3$, the exact family with centres $(1/2,1/2)$, $(3/2,1/2)$, and $(t,3/2)$ for
$t \in [1/2,3/2]$ proves that terminal continua occur and that the current endpoint key
splits one connected optimum component.
At $n = 5$, exp-033 proves that the two equal-side rows with different geometric keys
share one exact connected fixed-angle LP optimal face.
Its fixed-side active nullity is one in the interior and zero at the two boundary
strata. Exp-034 proves that face lies in a two-parameter angle-and-slide sheet of
orientation-indexed LP optima.
Exp-035 derives the full active first-order systems at both endpoints and one interior
point; every owner branch admits one exact direction outside that sheet.
Exp-036 proves that displayed direction is not a true Bouligand tangent: both possible
nearby owner axes have strict exact second-order obstructions.
Exp-038 certifies the complete branchwise linearization inventory: endpoint quotients
have eight rays, interior quotients have six, and both owner branches coincide.
Transverse and mixed nonlinear realization remains unclassified.
This is not a local-isolation theorem, a proof of a five-dimensional family, or a
classification of the complete nonsmooth stationary component ([D-034](defects.md),
[D-041](defects.md)).

**This distinction should have existed from the first day.** “Rigidity” was treated as
an informal visual property of the target while the census silently assumed every
terminal was isolated.
The exact $n = 3$ control falsifies that assumption directly.
That is a documentation failure before it is a code one, and it is why
[D-034](defects.md) was found by reading a census output rather than by reading the
plan.

### The measurements

**Gap.** Always `best_side − standing_best`, in units of the container side, and always
signed. A *negative* gap from a numerical method is solver noise, never a discovery.

**Standing best.** The best side ever published for that $n$, read from
[`frontier/`](packing/frontier/README.md)—an upper bound, and for the open cases not
known to be optimal.
Distinct from the **analytic optimum**, which exists only where the case is proved.
At $n = 5$ and $n = 10$ they coincide; at $n = 11$ the standing best is Trump’s
construction and the optimum is unknown.

**House best packing**, or *house best* for short (“the house best packing at 204”, “the
house best at 204”). Either form names the packing this project chooses to stand for a
count. Both upper lanes of the case record hold its certificate, its witness is
`packing/witnesses/known-best/n-NNN.yaml`, and the case page, the atlas and every
picture published as the count’s packing show it, regularized where a view improves on
it. By the import runbook’s
[house rule](packing/campaign/result-import.md#the-house-rule), the pass that validates
a smaller packing adopts it, whoever found it, so the house best packing is the smallest
validated packing. The one exception is a count staged in
`select_houses.PENDING_ADOPTION`, where a smaller validated packing waits for one of the
three `STAGING_REASONS`: the pass’s next pull request, regularization runs over the item
cap, or no writer yet for its algebraic side.
On 20 October 2026 nineteen counts are staged, all for want of a writer, 204 among them.
The house best packing also trails the standing best wherever a smaller reported packing
has no certificate through stage 4 yet.
In code and record keys the term is spelled *house*: `devtools.select_houses` derives
each count’s house best packing from the register, `devtools.upper_bound_houses`
rebuilds its witness from the retained certificate, `devtools.adopt_houses` writes it
into the case record, and `select_houses.PENDING_ADOPTION` names each staged count with
the bead that adopts it.
Elsewhere *house* has the same modifier sense of “the project’s own”: the house renderer
(`sqpack.render`) draws every witness.
A **house drawing** is that renderer’s picture of the house best packing as published;
the count’s **default picture** is its regularized view where the
[regularization policy](docs/project/policies/regularization-policy.md#12-the-default-picture)
draws one, and the house drawing everywhere else, turned into its canonical pose by
[flip regularization](docs/project/policies/regularization-policy.md#13-flip-regularization).
The regularization policy’s contact-shading *house rule* (gap $2 \times 10^{-6}$, beside
the workbench’s stage rule) belongs to that renderer and is unrelated to the adoption
rule.

**Polish failure** and **exploration failure.** The decomposition of a gap, and the
campaign’s central diagnostic.
A **polish failure** is a gap that the declared refiner closes, as $n = 10$ was, from
$4.19 \times 10^{-4}$ to $1.33 \times 10^{-15}$. An **exploration-or-model failure** is
a gap that remains after that local procedure, as the tested $n = 11$ starts did, from
$8.85 \times 10^{-2}$ to $6.29 \times 10^{-2}$. Neither numerical behavior proves a
terminal-component relation.
“Right basin” and “wrong basin” require the component evidence tracked by H-021 through
H-023.

**`reached_basin`.** A recorded outcome meaning `best_side − standing_best < 1e-4`. It
is a **numerical proxy** for “found the right combinatorial class”, not evidence of
it—establishing the class means comparing contact graphs.
A round claiming `reached_basin` must say which it means.

**Pair-test.** The budget currency: one evaluation of one pair of squares for overlap.
Machine-independent, unlike wall clock or moves, which is why proposer comparisons are
denominated in it. Tiers S/M/L are $10^9$/`1e11`/`1e13`.

**Assurance.** What the evidence may conclude: reported, numerically checked, or
verified. Assurance is separate from method, actual precision, tolerance, and origin.
The full contract is under
[Assurance, Methods, and Claims](#assurance-methods-and-claims).
**`beat_record: true` requires verified assurance.** A floating LP endpoint is
numerically checked and remains subject to the $10^{-11}$ side floor in
[D-021](defects.md).

### Not used here

Two coinages appear in side work and are deliberately **not** adopted, because the
project already has clearer words for both.

- **“polish gap” / “exploration gap.”** Write **polish failure** and **exploration-or-
  model failure** for the scoped procedure outcome.
  Reserve *right basin* / *wrong basin* for a state supported by a declared
  terminal-component relation.
  A gap is a number; whether it is polish or exploration is a *conclusion about* that
  number, and the two-word compound hides the inference.
  Neither compound occurs anywhere in this directory and neither should start.
- **“the quench” for a fixed-angle solve.** A quench includes its angle half.
  See
  [A cell is not a basin](#a-cell-is-not-a-basin-and-this-trap-has-been-walked-into)—the
  conflation cost a correct finding ([D-029](defects.md)).

### The deliverables, and what each one currently is

These four words name the cartography strategy’s intended outputs.
Two now have code behind them and two do not, and neither pair has yet produced the
object the word promises.
[What Is Built](#what-is-built) is the component-level view.

**Atlas.** The deduplicated store of known basins for an $n$, keyed by canonical basin
identity. The stated deliverable of the cartography strategy.
*Code exists; it stores endpoint keys, which are not certified terminal components.* The
atlas is also the flagship cross-focus instrument: Insight specifies views that could
expose mathematical structure—symmetry orbits, terminal components, contact types,
transitions, continuation across $n$, proposer-conditioned frequency with uncertainty;
Efficiency makes those views responsive and reproducible; Process owns the event and
provenance contract; and Correctness decides which relations are observed, inferred, or
certified.
A visual embedding is never evidence by itself that two basins are adjacent or
that a sampled cluster is a connected component.

**Census.** An enumeration of the basins at one $n$, run to saturation.
*Code exists; saturation is unreachable while the thing being counted is undefined.*

**Descriptors.** Structural coordinates of a packing—contact counts, angle classes,
symmetry—used to steer search toward diversity rather than toward loss.
*Unbuilt, and every steering strategy waits on them.*

**Meter.** The instrument that counts pair-tests, so two proposers can be compared at
equal budget.
*The stock annealer’s search paths are metered; pair-budget enforcement and
campaign-wide stage receipts are unbuilt, so no two proposers have been compared at
equal budget.*

### Identifiers and Control Records

Round and series are defined once under
[Work Units and Records](#work-units-and-records).
Under the current experiment contract, every round tests exactly one registered
hypothesis. The field remains an array for format compatibility; one verdict is never
applied to several claims.

**Agenda.** A mutable priority queue of cells (`BC-001`, …) ordering upcoming work by
dependency and readiness, rendered into the ledger.
It is a coordination artifact, not a second hypothesis registry and not a scheduler.

**Block commitment (`BC`).** One bounded question or deliverable in an agenda, with
entry and exit conditions, an effort estimate, dependencies, and an accountable bead.
Its `hypotheses` field links the scientific questions it serves.
A planning or tool commitment can produce no experiment; a research commitment may
produce several, each with its own registered claim.
Completing a BC settles its declared scope, not the whole H-item or agenda.

**Program and parallel group.** Labels on BC items.
A program groups a continuing research direction; a parallel group identifies work that
can have a separate owner.
A strategic lane is such an assignment, not a new record type.
Actual capacity, dependencies, and shared writes determine which groups run together.

**Planning block.** A W10 commitment that assesses the current questions and selects
future work.
A linked tbd plan retains rationale and alternatives; the H-items and agenda
receive its operational decisions before it closes.
Sessions then record how that work actually ran.

**Defect.** One record in [`defects.yaml`](packing/defects.yaml)—what went wrong, what
caught it, and what now stops it recurring—rendered to [`defects.md`](defects.md).

**Bead.** One tracked work item (`think-xxxx`) in the `tbd` queue; every open defect
carries one.

**Soundness perimeter.** The rule that every component emitting a configuration is
checked by `sqpack` through code it does not share, enforced by
`devtools.check_soundness_perimeter`. A component joins it in the same change that
introduces it—not doing so is how [D-014](defects.md) was possible.

## The Problem

A **packing** of $n$ unit squares in a container square of side $s$ is a placement of
the $n$ squares, each free to translate and rotate, whose interiors are pairwise
disjoint and which all lie inside the container.
$s(n)$ is the infimum of the $s$ for which one exists.
Touching is allowed, and in good packings it is pervasive.

For most $n$ the answer is uninteresting: $s(m^2) = m$ by the grid.
It becomes interesting just above a perfect square, where the leftovers must be tilted
in.

At $n = 11$ Walter Trump’s 1979 construction still supplies the exact upper bound.
T-060’s independently audited global proof supplies the matching lower bound.
The earlier lower-bound program passed Stromquist’s bound on 2026-09-04:

|  | value | source |
| --- | --- | --- |
| Best known packing (upper bound) | $3.877083590022814\ldots$ (exactly $T$) | Walter Trump, 1979; exact witness [T-011](packing/frontier/RESULTS.md) |
| Best certified lower bound | `root(P_trump11, 3.87708359002281417730789706010096) = 3.877083590022814…` (exactly $T$) | Ahmed’s proof, independently replayed and audited here as [T-060](packing/frontier/RESULTS.md), `V3/C3` |
| Bound gap | $0$ | Matching exact lower and upper bounds |

![Walter Trump’s exact eleven-square packing.](packing/atlas/rendering/trump11-overview.svg)

*The exact optimum: a certified degree-8 construction with a matching global lower
bound. The segment and dot contact marks are exact, not tolerance-based visual guesses.*

The value `T-018` displaces is Stromquist’s $2 + 4/\sqrt{5} = 3.788854382\ldots$, stated
in
[Memo III, p. 10](packing/resources/papers/stromquist-1984-packing-unit-squares-inside-squares-iii-cases-through-65-and-gardner-conjecture.pdf)
on November 15, 1984, and published in 2003. The memo states the unrestricted bound
without supplying its proof.
The
[memo review](docs/project/research/research-2026-09-07-stromquist-memos-and-helper-arguments.md)
records the source distinctions and the helper-argument followup.
The current audit found an explicit strict box avoiding all twelve printed Figure 14
points, so the paper’s unavoidability subclaim is false as printed
([D-152](defects.md)). Exp-017 independently certifies the same numerical inequality by
moving only $G=(.8,1.85)$ to the source-distinct $G'=(.79,1.85)$ and replaying the
complete finite cover and capacity argument ([T-010](packing/frontier/RESULTS.md)). The
repaired coordinate and certificate are results of this repository, not claims
attributed to Stromquist.

Trump’s packing is six axis-aligned squares plus a block of five tilted at
$a^{\ast} \approx 40.181937290329714^{\circ}$. The container side is an algebraic number
of degree 8, the root of

```
s⁸ − 20s⁷ + 178s⁶ − 842s⁵ + 1923s⁴ − 496s³ − 6754s² + 12420s − 6865 = 0
```

lying in $[3.87, 3.88]$. Exp-013 exactly certifies every complete branchwise fixed-side
linearized cone and proves the pose locally isolated by a finite-branch subsequence
argument. This qualitative local theorem does not provide an explicit radius or explain
the global search difficulty.

### Why exactness is not optional

Disjoint *interiors* means touching is legal, and record packings touch a great deal.
In Trump’s packing 14 of the 55 pairs are separated by exactly zero, and 20 corner
coordinates lie exactly on the container boundary.

Floating-point evaluation can certify a strict inequality when a sound error bound stays
away from zero. It cannot infer that an unrecognised near-contact is exactly equal to
zero merely because a computed residual is small.
A tolerance-based f64 verifier therefore needs a tolerance to accept Trump’s rounded
algebraic contacts, and that tolerance is a blind spot that also accepts overlaps
smaller than itself; setting it to zero rejects this true packing instead.
Both failure modes are demonstrated by
[`cases.trump11.verifier_limits`](packing/cases/trump11/verifier_limits.py).

The fix is representational rather than numerical: express the configuration in the real
algebraic number field it actually lives in, where equality is decidable.
That is what the exact `sqpack` path does.
A rigorous outward-rounded interval certificate can also be formal; a finite point
evaluation cannot. This is why the campaign permits `beat_record: true` only under
verified assurance.

This is not an abstract concern.
The same failure reappeared *inside the refiner* eight rounds later: an LP solver at its
default tolerance returned a packing violating its own separation constraint, and so a
side below Trump’s ([D-014](defects.md), critical, caught by the pre-registered rule
that beating the record means you have a bug).

## The Lay of the Land, by `n`

Where the program has spent effort, and what came of it.

| $n$ | Status | Standing best | Role here | What has been done |
| --- | --- | --- | --- | --- |
| 5 | proved, $2 + \tfrac{1}{2}\sqrt{2}$ | $2.70710678\ldots$ | positive control | `sqsearch --selftest` recovers it on every run. [exp-007](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-007-quench-bracket-n5.md): the bracketing quench refines annealer output to $2.22 \times 10^{-15}$—the analytic value to machine precision |
| 8 | proved, $3$ | $3$ | census kill line | The $n$ at which [H-011](packing/campaign/hypotheses/H-011-small-n-census.md)’s discovery curve must plateau, or enumeration is abandoned. No rounds |
| **10** | **proved**, $3 + \tfrac{1}{2}\sqrt{2}$ | $3.70710678\ldots$ | **positive control** | Five rounds. The annealer stops $4.19 \times 10^{-4}$ short ([exp-002](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-002-baseline-n10-positive-control.md)); [exp-008](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-008-quench-bracket-n10.md) closes it to $1.33 \times 10^{-15}$; exp-031 returns all four source perturbations within $2.221 \times 10^{-15}$ |
| **11** | **proved**: $s(11) = T = 3.87708359\ldots$ ([T-060](packing/frontier/RESULTS.md)) | $3.87708359\ldots$ (Trump 1979) | **settled target** | The former open-case account is [`n = 11`, End to End](#n--11-end-to-end). Exact verification over $\mathbb{Q}(u)$ (**T-1**); the cell decomposition (**T-2**), corner (**T-3**), and repaired lower-bound certificate (**T-4**); nine rounds. Search remains $\approx 6 \times 10^{-2}$ short, exp-013 proves Trump’s exact pose locally isolated, exp-016 rejects Stromquist’s printed proof, and exp-017 independently restores its numerical bound |
| **12** | open; $4$ believed optimal | $4$ | **open-case calibration** | Two rounds. Returns exactly $4.0$ on all five seeds, which is baseline evidence rather than a known-answer guard. Also where the search and proof lanes are planned to meet |
| 16 | proved, $4$ | $4$ | proved not-below control | The valid replacement for the old $n=12$ guard: any reported side below $4$ is known to be invalid |
| 17 | open | $4.67553009\ldots$ (Bidwell 1998) | mechanism-matched calibration | The nearest case whose record uses genuinely oblique structure—tilts of $0^{\circ}$, $+39.80496^{\circ}$, and $-36.62379^{\circ}$. One round: [exp-011](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-011-h-020-n17.md) reports $5.0$, the trivial $5\times5$ grid, on all five binary64 screening seeds |
| 97 | proved, $10$ | $10$ (grid) | opportunistic slot, closed | Proved on 2026-10-03 as the case $m = 10$ of Evan Daniel’s $s(m^2 - 3) = m$ ([T-064](packing/frontier/RESULTS.md)), his `Valid7` checker replayed in full and his Lean reduction built here; $n = 61$ and $n = 78$, the other two of the slot, were proved on 2026-10-02 by replayed mixed covers. The registered analytic Cleemann-style attempt at $\arctan(3/4)$ was never made |
| 1–324 | 81 proved, 243 open | — | the corpus | One schema-validated artifact per case in [`frontier/`](packing/frontier/README.md); see the [Frontier corpus summary](packing/frontier/README.md#what-the-corpus-shows) for the current aggregate lower-bound counts |

Three facts about this table drive the strategy.

**Every proved control in the ladder is a 45° mechanism.** $n = 5$ and $n = 10$ are
symmetric arrangements that blind search reaches without help.
$n = 11$ needs an oblique core at an irrational angle, which **neither control
exercises**, so the ladder validates *machinery*, not *strategy*. T-060’s later proof of
$s(11)$ is a lower-bound argument, not a search, and does not change this.

**The ladder now discriminates sharply, and the target does not move.** The bracketing
quench takes $n = 5$ and $n = 10$ to machine precision and leaves $n = 11$ essentially
where the annealer put it.
That is the cleanest statement of where the difficulty lives: the refiner is not the
problem.

**$n = 17$ adds one mechanism-matched negative result.** It was the only registered
instance cell testing record-*finding* rather than machinery, and it was the last one
never run.
[exp-011](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-011-h-020-n17.md)
ran it: the annealer reports $5.0$ on all five binary64 screening seeds—the trivial
$5\times5$ grid—against Bidwell’s $4.67553$, a gap of $+0.324$. The retained final
states do not leave the grid basin.

That scopes one failure at a second cell: this implementation, five seeds, and the
registered $10^8$ moves per chain did not reach Bidwell’s oblique record at $n = 17$.
The retained final best does not show which orientations the trajectory visited, and a
single budget cannot establish that no larger budget or related proposer can reach
oblique records as a class
([H-020](packing/campaign/hypotheses/H-020-oblique-record-finding-n17.md)).

## `n = 11`, End to End

This section preserves the former open-case account as of
[Session 156](packing/campaign/agent-sessions/session-156-w3-overnight-n11-settlement.md)
on 2026-09-23. For the settled result, see [T-060](packing/frontier/RESULTS.md) and the
[proof review](docs/project/reviews/review-2026-09-29-n11-optimality.md).
The linked artifacts are authoritative where the historical text and current case record
differ. Claims keep the distinctions [`epistemics.md`](epistemics.md) draws: proved,
machine-verified at a stated `V`/`C` rung, numerically observed, or conjectured.

**As of 2026-09-23, the verified bracket was
$3.875 < s(11) \le 3.87708359002281417\ldots$**, a gap of $0.002083590022814177\ldots$
([`n-011`](packing/frontier/n-011.md)). The lower end is Overbeck’s external
certificate, replayed here by two complete methods; the upper end is Trump’s 1979
packing, verified exactly.
Every first-party counting family is capped below $3.875$, no counting certificate can
reach the upper end, and the first measured step toward settling the value by verified
global optimization built a search tree about a thousand times larger than estimated.

### What a proof has to do

**An upper bound is a witness.** One packing in a container of side $L$ proves
$s(11) \le L$. Trump’s packing, six axis-aligned squares and five sharing a tilt of
about $40.18^{\circ}$, fits at $U = 3.87708359002281417730789706010096\ldots$, the root
of the degree-8 polynomial under [The Problem](#the-problem).
[T-011](packing/frontier/RESULTS.md) verifies it exactly over $\mathbb{Q}(u)$ at
`V4/C3`, and [Why exactness is not optional](#why-exactness-is-not-optional) explains
why its 14 zero-gap contacts put it beyond any floating-point checker.

**A lower bound excludes every packing at some side, and at $n = 11$ only counting
arguments have done that.** A weighted certificate places atoms of total weight below
eleven in the container and shows that every admissible shrunken copy of a unit square
captures weight at least one; disjoint squares capture disjoint weight, so eleven cannot
fit. [The weighted-certificate objects](#the-weighted-certificate-objects) fixes the
terms, and the [tutorial](TUTORIAL.md#how-a-weighted-atomic-lower-bound-proof-works)
proves the point-atom version from first principles.
Two refinements carry the rest of the story:

- **Threshold atoms**, from `T-025` onward, charge a core that captures at least $k$ of
  a finite point set $S$. Disjoint cores divide $S$ between them, so at most
  $\lfloor \lvert S\rvert/k \rfloor$ cores are charged and the atom costs that multiple
  of its weight: a 2-of-3 atom buys two points’ coverage for one point’s budget.
  The charge is not additive in the points a core captures.
- **Parent-core charges**, Overbeck’s form, replace one shrink and one direction net by
  a catalogue of rows.
  Each row fixes a half-angle interval for the parent square, a core direction and a
  core side chosen so that the core fits strictly inside every parent in the interval,
  and the charge is required only at centres a legal parent can occupy
  ([review of Overbeck’s n = 11 proof](docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md)).

**Point certificates have a proved ceiling.** An exact depth-one family of eighty-eight
closed shrunken squares at six net directions, of total weight exactly eleven, shows
that no D4-symmetric point-atom measure of mass below eleven exists at $191/50$ for the
retained shrink; scaled to unit squares, the same family caps the one-body point method
at $38200/9977 \approx 3.8288$ ([`n-011`](packing/frontier/n-011.md)). Threshold charges
are not bound by it: `T-025` proves $191/50$ where point atoms are foreclosed, and
Overbeck’s certificate reaches $3.875$.

**Trump’s pose is machine-verified to be locally optimal, and that says nothing far from
it.**
[Exp-013](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-013-h-026-trump-tangent.md)
certifies all 128 derivative-distinct fixed-side linearized cones to be zero, so the
pose is locally isolated and strictly locally side-optimal.
The BC-240 [isolation theorem](packing/cases/trump11/isolation-theorem.md) quantifies
this in one labelled, anchored 33-coordinate sup-norm chart: within
`ρ_row = 808514697/200000000000 ≈ 0.0040426` of Trump’s pose, the only labelled packing
at side at most $U$ is Trump’s own.
The source-distinct BC-241 review accepted the packet, and a full radius-generator
replay on 2026-09-24 reproduced it value-for-value, with the method-distinct
`capture_radius` control agreeing on every face; its first clause is verified and exact
([BC-241 closure](docs/project/reviews/review-2026-09-24-bc241-closure.md)). It does not
bear on a different contact class.

**Settling $s(11) = U$ is a different kind of statement.** Trump’s packing is feasible
at $U$, so a counting certificate can only exclude sides strictly below $U$. Equality
needs every part of the feasible set $\lbrace S \le U\rbrace$, over eleven centres and
eleven angles, closed by infeasibility, a side inequality, a feasible descent, or
capture in Trump’s ball.
That is verified global optimization
([PR 230 review](docs/project/reviews/review-2026-09-23-pr230-w3-directions.md),
findings 1 and 2). [The Cell Decomposition](#the-cell-decomposition) is why the centres
are the easy half: at fixed angles and separating axes the problem is a linear program,
so the eleven angles are the bottleneck.

### The first-party ladder, and where it stopped

Stromquist’s published $2 + 4/\sqrt{5} = 3.788854\ldots$, independently restored here as
`T-010`, was the bound until 2026-09-04. Every rung of the first-party ladder beyond it
is machine-verified ([results register](packing/frontier/RESULTS.md),
[`n-011`](packing/frontier/n-011.md)):

| Result | Bound | Mechanism | Rung |
| --- | --- | --- | --- |
| `T-018` | $381/100 = 3.81$ | 1,121 point atoms of mass $434547/40000$; least covered mass $4001/4000$ | `V4/C5` |
| `T-022` | $3.810025723614703\ldots$ | exact dilation-limit corollary of `T-018` | `V4/C5` |
| `T-024` | $3.816609502788862\ldots$ | `T-018`’s atoms on the 1440-step net, dilated | `V4/C3` |
| `T-025` | $191/50 = 3.82$ | 584 point atoms and 320 2-of-3 threshold atoms; least charge $100000203/100000000$ | `V4/C5` |
| `T-026` | $3.826447410572939\ldots$ | `T-025`’s atoms on the 1440-step net, dilated | `V4/C5` |
| `T-033` | $3.826997548829543\ldots$ | the same atoms on the 2880-step net, dilated | `V4/C3` |

Together they moved the bound about $+0.038143$ past Stromquist.
By mid-September three ceilings bounded the retained languages, and the verified bound
now sits above all three:

1. **The frozen family’s refinement ceiling**, $955000/249507 \approx 3.82755$. `T-033`
   moved `T-026` by $0.000550$, half of what the previous net doubling bought.
2. **The point-only ceiling**, $38200/9977 \approx 3.8288$, about $0.00236$ above
   `T-026`.
3. **The retained 181-direction fixed-core point model’s packing-side cap**, about
   $3.869$ ([certificate reach](packing/frontier/CERTIFICATE-REACH.md)).

A structural program at $96/25 = 3.84$ split packings by corner class.
It produced two conditional exclusions — `T-023`, one four-owner class, at `V3/C3`, and
`T-031`, the all-free octagon class, at `V4/C3` — and showed the all-deep class to lie
outside the point language, so the corner tree cannot close at that side by clipping
alone. No packing was excluded at $3.84$ unconditionally.

**The owner’s 2026-09-14 strategy reset turned this into policy.**
[Agenda 036](packing/campaign/agendas/agenda-036-n11-strategy-reset-roadmap.md) keeps
paused incremental lanes out of the execution queue unless new evidence changes their
expected value; [Current Handoff](#current-handoff) names them, and Session 156 carried
the hold forward as a stop condition.
The routes chosen after the reset did not move the bound: Route A, a complete physical
corner root at $3.84$, stopped at its representation boundary with no target run, and
Route S’s `exp-161` encode-only run timed out unresolved
([route selection](docs/project/reviews/review-2026-09-14-n11-post-w5-route-selection.md),
[Research Program Status and Roadmap](#research-program-status-and-roadmap)). The
agenda-040 loop registered `T-031` and `H-232` and moved no bound.
At the intake the verified bracket was $3.826997548829543\ldots \le s(11) \le U$, a gap
of about $0.0501$.

### What the external intake changed

**Overbeck’s certificate proves $s(11) > 31/8 = 3.875$.**
[Session 152](packing/campaign/agent-sessions/session-152-external-density-and-n11-review.md)
retained the pinned `v1.0.2` source on 2026-09-22. The container side is $L = 191/50$
and the parent side $A = 764/775$, so the bound is $L/A = 31/8$. 679 site orbits expand
to 5,284 sites, and 350 positive feature orbits to 2,716 physical features of four
kinds: ordinary points, 2-of-3, 2-of-5 and 3-of-5. In units of $10^{-9}$ the budget is
$10{,}999{,}479{,}944$; every core must receive at least $999{,}962{,}528$, so eleven
cores need $107{,}864$ units more than the budget holds.
The 12,028 parent half-angle intervals run from $0$ to $207107/500000$, past
$\tan(\pi/8)$. A 2-of-5 feature costs twice its weight, and the review checked that the
source’s proof and its budget computation both charge it so
([review of Overbeck’s n = 11 proof](docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md)).
The source credits this repository’s `T-026`.

**Which ingredient beat the first-party ceilings is not established.** The threshold
principle was already here, in `T-025` and in
[`sqpack.fractional.threshold`](packing/src/sqpack/fractional/threshold.py).
The certificate changes five-site features, movable supports, the parent-centre
restriction and the adaptive angle catalogue together, and the review states that no
ablation attributes the improvement to any one of them.

**It is verified here in three layers:**

| Layer | What ran | Standing in the record |
| --- | --- | --- |
| Source replay, Session 152 | Both complete source sweeps, Python exact (86,299,918 slabs) and JavaScript BigInt (86,275,862 slabs), with exact premise and boundary controls and a first-party audit of all 48,112 containment inequalities and 12,028 centre envelopes | `V4/C3` by itself: the two scanners implement one event-cell method |
| Native decision, [Session 153](packing/campaign/agent-sessions/session-153-native-n11-parent-core.md) | All 12,028 rows certified by directed-rounding box coverage and direct threshold counting: 136,081,500 boxes, none stalled, 6,197.381 s on two workers, least certified charge exactly $999{,}962{,}528$ ([native review](docs/project/reviews/review-2026-09-22-native-n11-parent-core.md)) | A second complete method; with the first, `V4/C4` for the strict bound |
| Mathematical review | Threshold counting, strict core containment, coverage of every legal centre, exact arithmetic, boundaries and strictness | No blocking mathematical defect |

The case record holds `verified_lower_bound: 31/8` on both evidence entries and states
that this confirms Overbeck’s published bound ([`n-011`](packing/frontier/n-011.md)).
The existing `T-037` registers that published result at `V4/C4`; this review adds no new
result or C5 claim. The certificate closes `95.89%` of the interval from `T-026` to $U$;
the review is explicit that the percentage is not a probability of optimality.

**The other external results bear on $n = 11$ only lightly.** Tokoharu’s
rectangle-density certificate proves the weaker $381/100$ here, fully replayed
([integration review](docs/project/reviews/review-2026-09-22-external-square-certificates-integration.md));
Hosono’s ten point certificates concern other $n$; and Guzhou0806’s R038 scanner enters
only as the pinned lineage of Overbeck’s JavaScript sweep.

**The first-party record was reconciled to it.**
[Session 154](packing/campaign/agent-sessions/session-154-pr221-pr222-reconciliation.md)
kept `T-033` registered at `V4/C3`, rescored from `S5` to `S3` as method and calibration
evidence, and corrected `T-024` from `C4` to `C3`, because a derived dilation claim
takes the minimum rung over its single exact-algebraic derivation.
The integration review’s instruction for research is that a first-party rung below
$3.875$ is controlled evidence or a simpler certificate, not a public lower-bound
advance.

### After the intake: explorations, reviews, and the settlement ladder

**PR 230 published three explorations and moved no bound.**
[Session 155](packing/campaign/agent-sessions/session-155-w3-proof-directions.md)
retained three diagnostic tools, seven receipts and 31 shaped idea rows, and registered
no hypothesis.

- [X-043](packing/campaign/explorations/X-043-new-lower-bound-proof-directions.md) lays
  out six architectures for stronger counting bounds, from charge-deficit counts on a
  certificate’s own low-charge poses and co-designed core menus to group budgets, a
  capture theorem ending in Trump’s ball, a positive-semidefinite kernel, and small
  higher-order exclusions.
  Its token-group spike on Overbeck’s ten 2-of-5 orbits found zero budget saving in all
  four eligible unions.
- [X-044](packing/campaign/explorations/X-044-low-n-certificate-transfer.md) maps what
  transfers between the low open cases, keeps $n = 11$ first and makes $n = 12$ the next
  mathematical target.
- [X-045](packing/campaign/explorations/X-045-n11-global-capture-and-exact-optimality.md)
  aims at the exact value.
  Its **cutoff composition theorem**: given a witness at $U$, attainment, a verified
  $s(11) \ge L$, and every local side minimum with side in $[L, U]$ having side $U$,
  then $s(11) = U$. It proves that there are **finitely many local-minimum side
  values**, since the local minimizers form a semialgebraic set with finitely many
  components on each of which the side is constant, so some cutoff $L < U$ exists, with
  no effective value. Throughout $[31/8, U]$, at most three squares touch any wall.
  An exact audit adds two negatives: Trump’s top-right corner is empty, so an
  all-four-corners premise is false, and Overbeck’s first row already fails at $U$, its
  unchanged core capping that row near $3.8750124$.

**Session 156’s reviews changed what counts as progress.** Four independent reviews of
PR 230 found no fatal error
([PR 230 review](docs/project/reviews/review-2026-09-23-pr230-w3-directions.md)):

1. No counting certificate can prove $s(11) = U$. With $31/8$ known, X-045’s cutoff
   statement is equivalent to $s(11) = U$ rather than a partial result; its operational
   residue is that first-order descent is an admissible leaf.
2. Settling $n = 11$ is verified global optimization, and the angles are the bottleneck;
   the X-045 reviewer proposed a rigorous `H-112` as the first theorem milestone.
3. Overbeck’s certificate has no side headroom.
   Its least core collar $A - B$ is $3.26 \times 10^{-9}$, so the unchanged-core ceiling
   is $31/8 + 10^{-8}$, and 11,981 of its rows attain their minimum at the corner-flush
   parent pose. Any certificate gain at $n = 11$ needs an adaptive parent-core producer
   with 2-of-5 and 3-of-5 features, which the record does not have; the cheapest sound
   next form is `H-155`’s corner two-band count.
   Session 156 records these collar and corner-pose figures as exploratory computations.
4. Frozen-weight low-`n` transfers are arithmetically dead at the old direction nets.
5. The retained evidence is sound: all seven receipts replay to identical exact values.

**X-046 turns settlement into a ladder.**
[X-046](packing/campaign/explorations/X-046-n11-settlement-program.md) finds no
dimension-reduction lemma that is both provable with current tools and strong enough to
remove angle dimensions.
The angle-merging normal form `H-121` is the conjecture in another form, not a lemma on
the way to it. What can be proved is a ladder of restricted-family theorems, each
strengthening Stromquist’s Theorem 3, which puts every packing oriented only at
$0^{\circ}$ and $45^{\circ}$ at side at least $2 + (4/3)\sqrt{2} \approx 3.885618$,
$U + 0.008534$:

| Rung | Family | Angle parameters | Cost as X-046 estimated it |
| --- | --- | --- | --- |
| 0 | six axis squares and five at Trump’s tilt, within $10^{-6}$ in half-tangent (`H-236`) | 0 | one cell tree |
| 1 | six axis squares and five at any common tilt (`H-112`) | 1 | $10^2$–`10³` boxes |
| 2 | axis plus one angle, at every multiplicity | 1 each | eleven rungs like rung 1 |
| 3 | two arbitrary orientations (`H-113`) | 2 | $10^4$–`10⁵` boxes per multiplicity |
| 4 | three orientations, the first rung to meet the far region | 3 | priced by two unmeasured constants |

Each box is decided by replacing every square with its **rotational core**, the
intersection of the square over its angle window, so that each leaf is an exact rational
Farkas or dual certificate with no interval arithmetic inside the linear program.
A full search is priced by two constants: $c$, the side lost per radian of box width by
the relaxation, and $V(\varepsilon)$, the volume of
$\lbrace f \le U + \varepsilon\rbrace$ modulo symmetry.
Until both are measured, X-046 prices “settle by search” as between a week and never.
Its four unretained `f64` probes include one showing that Overbeck’s per-row minimum
charge falls by 68.2% at the axis angle when the container grows to ratio $3.877084$, so
the certificate carries no transferable slack to $U$.

**Three experiments ran the ladder’s first lanes the same night.**

- **[exp-227](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-227-h237-trump-growth-cone-capture-radius.md),
  `H-237`: the growth-cone route cannot beat Trump’s radius.** The exact minimum growth
  of the side over the whole direction sphere is $0.0517714532056682325\ldots$, 4.5
  times the isolation packet’s uniform modulus $\kappa \approx 0.01148$. But an
  exhaustion lemma shows that any certificate bounding each row’s second-order remainder
  separately is capped by the BC-199 weighted modulus, which is where $\rho$ came from;
  the computation confirms it on all 8,448 faces.
  Along the binding direction 36 of 42 rows do not recover at second order, so what
  binds is the remainder model, not the geometry.
  `H-237` is exhausted; its successor is idea 246.
- **[exp-228](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-228-h238-descent-filtered-census.md),
  `H-238`: the census found no third orientation below Stromquist’s value.** 1,000
  jolted starts about Trump’s and Stromquist’s packings were quenched and passed through
  a new [descent filter](packing/src/sqpack/research/descent_filter.py), which rejects
  an endpoint only with an exact rational packing verified at least $10^{-8}$ below it.
  It refuted all 85 quench stops with three or more orientation classes below
  $3.885618$. Two descent-stable minima within $U + 0.02$ are new to the record: a
  two-orientation packing at $0^{\circ}$ and $41.56^{\circ}$ with side $3.8867460286$,
  and a three-orientation packing with no free squares at $3.8943218738$. Only 94
  quenches converged under host load, and the census cannot be replayed bit for bit.
  `H-238` is confirmed at its declared census scope only: numerical observation, not
  proof.
- **[exp-231](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-231-h236-rung-zero-cell-tree.md),
  `H-236`: rung 0 is mostly closed, at a thousand times its estimated cost.** The
  producer [`fixed_angle_tree.py`](packing/cases/trump11/fixed_angle_tree.py) and the
  independent reader
  [`fixed_angle_tree_check.py`](packing/cases/trump11/fixed_angle_tree_check.py) passed
  their controls, among them the $n = 5$ family closing at $s(5) - 10^{-3}$ in 229
  nodes. A W2 review found the certificate contract sound, with one material finding: the
  registered $n = 11$ negative control is met only at producer level
  ([rung-0 review](docs/project/reviews/review-2026-09-23-rung0-certificate-contract.md)).
  In about 6.4 hours of wall, 198 of 256 subtrees closed on $1.19 \times 10^8$ nodes; 58
  remain at the wall cap.
  The reader accepted all 84,777,070 exact leaf certificates and 14,041,104 branch
  nodes, the three Trump-degenerate leaves close through the BC-240 local theorem, and
  no leaf below $U$ has appeared.
  [Exp-232](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-232-h236-rung-zero-closed.md)
  then ran the last 58 with the same bytes, and the reader closed the complete tree:
  119,556,859 leaf certificates and 19,883,887 branch nodes, three Trump-degenerate
  leaves, no unresolved leaf.
  **`H-236` is confirmed**: at Trump’s own angle, within $10^{-6}$ in the half-tangent,
  no packing beats $U$; its terminal leaves use BC-240’s first clause, verified and
  exact since the BC-241 closure.
  After a Fable max review it is registered as `T-035`, the machine-verified reduction
  to the BC-240 ball, and `T-036`, the composed optimality theorem.
  The whole tree cost about $1.7 \times 10^8$ nodes.
  Each added square multiplies the tree by roughly six or seven, so rung 1 is out of
  reach with this relaxation; the lever is a stronger bound per node, not more boxes.

### What worked and what did not

| Item | Outcome | Evidence |
| --- | --- | --- |
| External intake: pin, replay, audit, native re-decision | Worked: two complete methods and a mathematical review in about a day, leaving an $n$-general native parent-core verifier | [review of Overbeck’s n = 11 proof](docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md), [native review](docs/project/reviews/review-2026-09-22-native-n11-parent-core.md) |
| Rung-0 cell tree and independent reader | The instrument worked; the relaxation did not, at about a thousand times the estimated tree | [exp-231](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-231-h236-rung-zero-cell-tree.md), [rung-0 review](docs/project/reviews/review-2026-09-23-rung0-certificate-contract.md) |
| [`capture_radius.py`](packing/cases/trump11/capture_radius.py) | Worked as a tool, reproducing BC-199’s modulus to 32 digits, and proved a negative | [exp-227](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-227-h237-trump-growth-cone-capture-radius.md) |
| Descent filter | Worked: it made the quench census readable and found two new minima | [exp-228](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-228-h238-descent-filtered-census.md) |
| Overbeck’s certificate as slack at $U$; counting as a route to $s(11) = U$ | Did not work: the certificate is corner-pinned with a collar of $3.26 \times 10^{-9}$, and counting cannot exclude the feasible side $U$ | [PR 230 review](docs/project/reviews/review-2026-09-23-pr230-w3-directions.md), [X-046](packing/campaign/explorations/X-046-n11-settlement-program.md) |
| First-party languages: frozen-family refinement, point-only certificates, the corner tree at $96/25$ | Exhausted below the bound, at $3.82755$ and by lemma at $3.8288$; the corner tree cannot close by clipping | [`n-011`](packing/frontier/n-011.md) |
| Routes A and S | Stopped at the representation boundary; encode-only timed out | [Research Program Status and Roadmap](#research-program-status-and-roadmap) |
| X-046’s estimate of $10^3$–`10⁵` LPs per rung-0 box | Wrong by about three orders of magnitude | [exp-231](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-231-h236-rung-zero-cell-tree.md) |
| X-046’s growth floor of $0.0057$ per radian | Used a far-row constant; the corrected floor is $\sigma \ge 0.0111 t$, and a larger ball would shorten the ladder by about three refinement levels per side, not tenfold | [exp-227](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-227-h237-trump-growth-cone-capture-radius.md) |
| Basin-hopping census of verified minima in $(U, U + 0.02)$ | Not runnable as proposed: uniform starts do not reach the region, and the quench’s convergence flag is not local minimality | [X-046](packing/campaign/explorations/X-046-n11-settlement-program.md) |
| X-045’s cutoff framing as two partial results; X-044’s frozen-weight transfers | Overstated, and arithmetically dead at the old nets | [PR 230 review](docs/project/reviews/review-2026-09-23-pr230-w3-directions.md) |

One dependency sits outside the record: the rung-0 tree is 5.5 GB in the Session 156
worktree’s `attic/rung0/`, so resuming it depends on that directory surviving.

### Identified but not pursued

The owner’s 2026-09-14 hold still stands, and the owner’s decision on retiring `H-121`
as a route, which X-046 recommends, is open.
Statuses below are the [ledger](packing/campaign/ledger.md)’s and the
[idea board](packing/campaign/ideas.md)’s; blockers and next steps are those the records
name.

**Registered $n = 11$ hypotheses that are open, blocked or stopped:**

| Hypothesis | Ledger status | What it would establish | Blocker, and the next step the record names |
| --- | --- | --- | --- |
| [H-236](packing/campaign/hypotheses/H-236-n11-fixed-angle-global-optimality-at-trump.md) | confirmed | Trump is globally optimal at its own angle, the first optimality statement with an equality case for a family containing Trump’s packing | 2 |
| [H-239](packing/campaign/hypotheses/H-239-n11-rotational-core-relaxation-constant.md) | open question | Whether a full verified angle search is a bounded program, by measuring $c$ and $V(\varepsilon)$ | 0 |
| [H-112](packing/campaign/hypotheses/H-112-six-axis-five-common-angle-optimum.md) | blocked | Rung 1: any improvement on Trump has a different multiplicity or more orientation classes | 0 |
| [H-113](packing/campaign/hypotheses/H-113-at-most-two-angle-optimum.md) | blocked | Rung 3: Stromquist’s Theorem 3 with $\lbrace 0^{\circ}, 45^{\circ}\rbrace$ replaced by every pair of orientations | 0 |
| [H-155](packing/campaign/hypotheses/H-155-conditional-threshold-cover-on-an-owner-class.md) | blocked | A conditional threshold cover on one owner class: the corner two-band count the PR 230 review calls the cheapest sound next form | 0 |
| [H-103](packing/campaign/hypotheses/H-103-complete-typed-global-capture.md) | open question | Every minimizer captured or excluded by a complete typed cover | 0 |
| [H-117](packing/campaign/hypotheses/H-117-forced-angle-complexity.md) | open question | At most $k < 11$ orientation classes in some minimizer | 0 |
| [H-121](packing/campaign/hypotheses/H-121-axis-plus-one-minimizer.md) | blocked | Reduces the angle dimension to one | 0 |
| [H-120](packing/campaign/hypotheses/H-120-rank-nine-release-exclusion.md) | open question | A closed exclusion of part of Trump’s rank-nine released-segment family | 0 |
| [H-232](packing/campaign/hypotheses/H-232-n11-all-deep-class-ring-centre-atom.md) | blocked | Closes the all-deep corner class at $96/25$ with the ring-centre 2-of-3 atom | 0 |
| [H-163](packing/campaign/hypotheses/H-163-route-s-threshold-compression.md) | unresolved | A much simpler certificate for $3.82$ (Route S) | 1 |
| [H-217](packing/campaign/hypotheses/H-217-route-f1-majority-floor-at-153-40.md) | blocked | Weighted-majority and floor atoms beat ordinary thresholds at $153/40$ (Route F1) | 0 |
| [H-160](packing/campaign/hypotheses/H-160-bc303-t2-charge-filters.md), [H-162](packing/campaign/hypotheses/H-162-bc303-floor-normalized-t2-filter.md) | blocked | Corner-pair owner inequalities at $96/25$ (BC303) | 1 |
| `H-153`, `H-093`, `H-095`, `H-124`, `H-128`, `H-146`, `H-158` | `H-153` open; `H-095` blocked; the rest unresolved | Point-language and $96/25$ structural questions | All posed below $3.875$, so useful only as controls or method evidence |
| [H-231](packing/campaign/hypotheses/H-231-theta-on-pose-cells.md) | open question | An SDP (Lovász theta) occupancy bound on pose cells | 0 |
| [H-237](packing/campaign/hypotheses/H-237-n11-trump-angular-capture-radius.md) | exhausted | A capture ball larger than $\rho$ from the growth cone | 1 |

**Idea-board rows not yet registered**, from X-043, X-045, X-046 and exp-227, with the
older $n = 11$ rows they touch:

| Row | Status | Idea | Blocker or first discriminator |
| --- | --- | --- | --- |
| 246 | shaped | A second-order-exact isolation theorem, enlarging Trump’s ball past the BC-199 modulus | Needs exact row Hessians, a certified cubic remainder and a face-wise enclosure |
| 240 | shaped | The ladder beyond rung 1: axis plus one angle at every multiplicity, then two orientations | Priced by `H-236`’s node count and `H-239`’s constant |
| 239 | shaped | An angle-profile counting certificate excluding angle sets away from Trump’s | Unwritten; the minima at $3.8867$ and $3.8943$ set the sharpness required. Write the profile LP on `T-025`’s atoms and read its dual |
| 204–207 | shaped | Charge-deficit covers and low-charge occupancy; centre-dependent and polygonal cores | Blocked on the missing adaptive parent-core producer; the review reads 204–205 as `H-136`/`H-155` in parent-core language |
| 210–212 | shaped | Geometry-aware trace groups; rectangle-reservoir floors | The spike found zero trace-group saving and the review no headroom; the floors are one-body and share the threshold family’s ceiling |
| 213 | shaped | A coarse class impossible or captured by Trump neighbourhoods | Needs a complete class proof; BC-241 is now closed |
| 214 | shaped | A low-degree PSD kernel on the residual pose domain | Needs an exact PSD certificate that beats a control-strength optimum |
| 215 | shaped | Jointly infeasible pair-compatible triples or quadruples | Needs complete local separation branches; one validated compatible tuple kills it |
| 224 | shaped | An explicit local-minimum cutoff below $U$ | The review: equivalent to the whole problem |
| 225 | shaped | A redesigned mixed certificate at $U$ forcing a role profile | Unpriced: it needs a non-flat, near-tight certificate at $U$, Overbeck’s rows spread only $8.5 \times 10^{-5}$, and X-046 finds no in-repository optimizer for one |
| 226 | shaped | Joint corner and contact information | One complete positive-width two-parent class; X-045 names Trump’s top-right pair as the necessary positive control |
| 227 | shaped | Descent certificates for surviving families | exp-228’s filter is a first instrument, not yet a leaf type in the tree |
| 228–230 | shaped | Charge profiles into charts; critical-value polynomials; a corner-chain alternative | Each needs one complete family; row 230’s all-four-corners premise is already false |
| 231–234 | shaped | Angle-class reduction, sliding assembly covers, angle and position tubes, an exact map of one restricted family | X-046: none removes an angle dimension by proof |
| 50 | raw | Certified restricted-class optimality over an angle sweep, the successor shape to Stromquist’s Theorem 3 that X-046’s ladder takes | The row records it as blocked on the exact LP that is D-021’s named general fix |
| 78 | shaped | The handshake: a conditional certificate at $U - 0.01$ with all squares boxed near Trump | Needs the domain generalisation and a quarter-turn net; time one node first with a coarse net |
| 154 | raw | Iterating support and atoms together | Carried as `think-yc80`; needs lane A4’s gate bypass |

Three directions the PR 230 review lists as missed are not yet rows: symmetry
canonicalization on the cover side of a verified search; a threshold-language ceiling
family near $3.876$, to bound how far counting can reach; and the pruning tests of the
verified-global-optimization literature, from Markót and Csendes’s circle packings to
Montanher and coauthors’ unit squares in a circle.

### The exact `n = 11` result

**Established.** $s(11) = T = 3.877083590022814\ldots$, the exact side of Walter Trump’s
packing. [T-011](packing/frontier/RESULTS.md) verifies the algebraic witness and
[T-060](packing/frontier/RESULTS.md) supplies the matching global lower bound for
arbitrarily rotated unit squares with disjoint interiors and boundary contact allowed.
The latter is Ahmed’s Astra-assisted proof, building on this project and Overbeck,
independently replayed and mathematically audited here at `V3/C3/S5`.

The [proof review](docs/project/reviews/review-2026-09-29-n11-optimality.md) maps the
2,184 canonical patterns, 2,180 exclusions, four symmetric survivors, exact D4 bridge,
complete capture tree and fixed-side local isolation.
The replay uses pinned source inputs and shares the mathematical geometry primitives
disclosed in the review; it is an exact computational proof audit, not a proof-assistant
formalization or a second independent method.
Four final-state digests in the publisher’s cached audits are stale, so those cached
PASS records do not establish the claim; the fresh source-bound replay and final
composition do.

Overbeck’s $s(11) > 31/8$ ([T-037](packing/frontier/RESULTS.md)) remains an earlier,
independently verified lower bound.
The restricted six-plus-five theorem and local Trump theorem
([T-035](packing/frontier/RESULTS.md) and [T-036](packing/frontier/RESULTS.md)) retain
their own scopes. Hosono’s separate ceiling and row-minimum reports
([T-058](packing/frontier/RESULTS.md) and [T-059](packing/frontier/RESULTS.md)) have not
been promoted by T-060’s verification.
Global optimality of the side does not assert uniqueness of the optimal arrangement.
The earlier research program and its unpriced routes are retained in
[X-046](packing/campaign/explorations/X-046-n11-settlement-program.md) as the history of
how the gap was approached before this proof.

## Theoretical Results

Results state their assurance and basis rather than compressing both into a tier name.
`verified` below is formal; numerical rows say `numerically-checked` and name their
method.
A mathematical proof may be external, locally audited, or replayed here, and that
origin remains visible in the frontier evidence.
The results themselves carry the same distinction: T-1 confirms a published
construction, T-2 is elementary and proved in place, and T-3 and T-4 are **apparently
novel**—first established here and, to the best of this project’s knowledge, not
previously published; computer-assisted and not externally peer-reviewed.
[Assurance, Methods, and Claims](#assurance-methods-and-claims) defines the
qualification.

### Results relied on from the literature

Cited near the claims they support in the
[`n = 11` report](docs/project/research/research-2026-08-22-packing-11-unit-squares.md);
listed here so the dependencies of this program are explicit.

- **$s(10) = 3 + \tfrac{1}{2}\sqrt{2}$**, Stromquist 2003, Theorem 1. Ten unavoidable
  points, then case analysis.
  Not pigeonhole alone.
- **The published statement $s(11) \ge 2 + 4/\sqrt{5}$**, Stromquist 2003, Theorem 2.
  D-152 and exp-016 give a strict counterexample to the printed Figure 14 unavoidability
  claim, so the published proof is not relied on as complete.
  The same inequality is established independently as **T-4** below, using H-041’s
  separately preregistered source-distinct repaired point set.
- **$s(11) \le 3.877083590022814\ldots$**, Trump 1979, by construction.
  Every upper bound in this subject is a construction; no non-constructive upper bound
  has ever been obtained.
- **The $0^{\circ}$/`45°` class cannot achieve it.** Stromquist bounds that orientation
  class below at $2 + (4/3)\sqrt{2} \approx 3.885618$, which Trump’s oblique packing
  beats. This makes $n = 11$ the first case where genuinely oblique tilt is proved to
  improve on the $0^{\circ}$/`45°` class, and is the sharpest available statement of why
  the target differs structurally from the ladder.

### Results established here

The authoritative, prioritized list of whole results is now the
[results register](packing/frontier/RESULTS.md)
([`packing/frontier/results.yaml`](packing/frontier/results.yaml)), graded on the
verification and confirmation ladders [`epistemics.md`](epistemics.md) defines and
re-derived by `devtools/check_results.py` on every validation run; the repair below is
registered there as `T-010`, the Trump validity check as `T-011`. This section keeps the
original $n = 11$ statements with their replay commands — the single-digit `T-N` ids are
this document’s declared shorthand, retained where the surrounding prose cites them, and
the structural results `T-2` and `T-3` live only here and in their registry artifacts.

| Id | Statement | Assurance or basis | Where it lives | Reproduce with |
| --- | --- | --- | --- | --- |
| **T-1** | Trump’s 1979 packing is valid: 11 unit squares in a square of side $s$, the degree-8 algebraic number above, with 14 of 55 pairs touching at exactly zero separation and 20 corner coordinates exactly on the boundary | **verified** (`exact-algebraic`; a published construction, confirmed here) | `sqpack` | `uv run --frozen python -m cases.trump11.verify_exact` |
| **T-2** | Fixing every angle and every pair’s separating axis reduces the problem to a **linear program** in the centres and the side. All nonconvexity lives in the angles and in the combinatorial choice of cell | **proved**; instantiated numerically | [R-2](docs/project/reviews/review-2026-08-23-toolkit-docs-and-first-experiments.md#r-2), built as [`sqpack.research.quench`](packing/src/sqpack/research/quench.py) | `uv run --frozen python -m cases.trump11.independent_lp_cell` |
| **T-3** | On Trump’s fixed contact cell, the one-dimensional LP optimum obtained by varying the five tilted squares’ shared angle has a **corner** at the published tilt—distinct one-sided slopes—so a smooth local model is misspecified on that slice | **numerically checked** (`numerical-f64`) | [H-019](packing/campaign/hypotheses/H-019-angle-optimum-is-a-kink.md), confirmed by [exp-010](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-010-angle-kink-n11.md) | `uv run --frozen python -m cases.trump11.independent_lp_cell` |
| **T-4** | The source-distinct replacement $G=(.8,1.85) \to G'=(.79,1.85)$ restores the complete Figure 13 localization, A-triple forcing, repaired Figure 14 unavoidability, and $3+9$ capacity chain, proving $s(11) \ge 2 + 4/\sqrt{5}$ | **verified** (`exact-algebraic`; apparently novel here, not externally peer-reviewed) | [H-041](packing/campaign/hypotheses/H-041-repaired-stromquist-point-set.md), confirmed by [exp-017](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-017-h-041-stromquist-repaired-figure14.md) | `uv run --frozen python -m cases.stromquist.repaired_cover --replay campaign/series/series-000-smoke-and-calibration/results/exp-017-h-041-stromquist-repaired-figure14.json` |

**T-1** is also an independent check of the published record: the 33 digits on the
*Squares in Squares* record page agree with the value computed here from the field.
The 14 zero-gap pairs are precisely the ones a finite point evaluation cannot decide as
exact contacts.

**T-2** originated in the standing review as observation R-2 and has now been
implemented twice, independently—see below for why that matters.

**`T-014`, the newest whole result: Goebel’s $n = 5$ optimum is locally rigid at fixed
side, proved exactly.** For $s = 2 + \sqrt{2}/2$ and Goebel’s labeled pose $P^0$ in
$C = (\mathbb{R}^2 \times S^1)^5$, $P^0$ is an isolated point of `Feas(s)` — closed unit
squares in $[0, s]^2$, pairwise disjoint interiors — equivalently there is no
nonconstant continuous feasible path from $P^0$ and no sequence of distinct feasible
poses converging to it, so the packing is rigid at fixed side in the catalogue’s sense.
The proof is exact over $Q(\sqrt{2})$: one intrinsic half-angle chart, all 400
elementary inequalities classified by exact sign, a neighbourhood cut out by 128 strict
conditions on which the local feasible set is exactly twenty active rows, `T-012`’s
first-order cone and non-negative self-stress transferred to that chart, then
semialgebraic curve selection on the punctured feasible set and an induction on a
putative arc’s Taylor coefficients that the self-stress contradicts at order $2m$. It is
registered at `V3`/`C5` — the exact quantities are machine-confirmed here, the two steps
that close the argument are an audited proof, no instrument decides isolation, and that
`C3` is raised to `C5` by the mapped review artifact below, rather than to `C4` by a
second method — and `apparently-novel` at `S3` on
[`BC-153`](packing/campaign/agendas/agenda-016-results-first-continuation-rigidity-and-remediation.md)’s
independent review, which rebuilt every exact quantity from scratch in code sharing
nothing with the author, replayed the instrument from clean roots, and accepted the
novelty basis: Kingbird asserts the property with no argument, Goebel does not state it,
and Friedman does not annotate it.
**Not claimed:** any isolation radius; rigidity with the container side free, which
[X-007](packing/campaign/explorations/X-007-the-n5-optimum-flexes-once-and-that-once-is-shut.md)
measured to be false; global uniqueness; any other $n = 5$ optimum; applicability of the
Connelly–Whiteley tensegrity theorems as stated; and any novelty of method — the closing
principle is the classical second-order sufficient optimality condition, and the proof
shape is Connelly–Whiteley 1996 Theorem 4.3.1’s. The proof is
[X-012](packing/campaign/explorations/X-012-one-chart-four-hundred-inequalities-and-an-order-2m-contradiction.md),
the round is
[exp-058](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-058-h-060-n5-chart-and-proof.md),
and the review’s six named gaps are listed in that record’s amendment.
None is a condition of the pass, and one of them is the unread printed page of the cited
curve-selection lemma.

**Apparently novel here**, in the qualified sense above: the falsification of
Stromquist’s printed Figure 14 argument and the source-distinct repaired certificate for
$s(11) \ge 2 + 4/\sqrt{5}$ (exp-016, exp-017); the corner at Trump’s cell (T-3,
exp-010); the local-isolation theorem for Trump’s pose (exp-013); and the exact $n = 5$
terminal-family chain—shared optimal face, two-parameter sheet, second-order
obstruction, complete first-order inventory, and connected position polytope (exp-033
through exp-039); and the verified relaxed rational witness at $n = 29$
(E-n029-schadt-rational-upper), a new construction proving a slightly weaker bound than
the reported record.
The $n = 3$ and $n = 4$ quotient classifications are established here with no novelty
claim: the published hard-squares computations cover their labelled and unlabelled
pieces, and the record declines to call the quotient refinements new.
**T-3** was found while building the quench, registered as `H-019` *before* the round
that observed it was recorded, and confirmed as its own round.
Under the directory’s ownership rule the registry artifact decides both; the `T-` ids
here are this document’s shorthand.

## The Cell Decomposition

The result the refiner rests on, stated so it can be checked.

### Setup

Fix $n$ unit squares.
A configuration is

- a **centre** $(x_i, y_i) \in \mathbb{R}^2$ and an **angle** $\theta_i \in [0, \pi/2)$
  for each square $i$, and
- the container side $s$,

so $3n + 1$ real coordinates in all, which is 34 at $n = 11$.

The four corners of square $i$ are
$(x_i, y_i) + R_i\cdot(\pm\tfrac{1}{2}, \pm\tfrac{1}{2})$ where $R_i$ is rotation by
$\theta_i$. Write $o_{ik} \in \mathbb{R}^2$ for the four corner offsets, $k = 1\ldots4$.
**Once $\theta_i$ is fixed the $o_{ik}$ are constants**, and every corner is an affine
function of the centre alone.

Two squares have disjoint interiors exactly when some line separates them, and for
convex polygons it suffices to test lines parallel to their edges.
A square has two distinct edge normals (opposite edges are parallel), so a pair has four
candidate axes; these too are functions of the angles alone.

Define a **cell** of the configuration space to be a choice, for each of the $C(n,2)$
pairs, of one candidate axis together with an order (which square lies on the low side).
A configuration lies in a cell when that axis genuinely separates that pair in that
order.

### Statement

> **T-2.** Fix the angle vector $\theta$ and fix a cell $C$. Then
> 
> ```
> minimise   s
> subject to  the configuration lies in cell C and inside [0, s]²
> ```
> 
> is a linear program in the $2n + 1$ variables $(x_1,\ldots,x_n, y_1,\ldots,y_n, s)$.

### Why

Four observations, each immediate once the angles are fixed.

1. **Corners are affine in the centres.** Corner $k$ of square $i$ is
   $(x_i, y_i) + o_{ik}$ with $o_{ik}$ constant.
2. **Containment is linear.** Each corner must satisfy $0 \le x_i + o_{ik,x} \le s$ and
   $0 \le y_i + o_{ik,y} \le s$. Note that $s$ appears here, and only here, as a
   variable.
3. **Separation along a *fixed* axis is linear.** For axis $\nu$ and order
   `(i before j)`, separation says every corner of $i$ projects at or before every
   corner of $j$:
   $\langle \nu, (x_i,y_i) + o_{ik} \rangle \le \langle \nu, (x_j,y_j) + o_{jl} \rangle$
   for all $k, l$. Since $\nu$ is a constant vector, each is a linear inequality in four
   of the variables.
4. **The objective is linear**, being $s$ itself.

The nonlinearity of the original problem is entirely in two places: the trigonometric
dependence of $o_{ik}$ and $\nu$ on the angles, and the *discrete* choice of cell.
Neither is present once both are fixed.

Note what the statement does **not** claim.
The LP optimises within one cell.
A different cell may have a lower optimum, and finding the best cell is the
combinatorial part of the problem, which none of this makes easy.

### A cell is not a basin, and this trap has been walked into

The statement above fixes the angles and a cell.
A **point-basin** does not: it is the preimage of a quench endpoint, and the quench
moves the angles and may cross cells.
So a configuration can sit at exactly its fixed-angle cell optimum and still be far from
its quench endpoint, with every remaining unit of gap in the angles and none of it in
the centres.

### Nor does a point-basin classify a flat terminal component

The section above separates a fixed-angle cell solve from the full quench.
There is a second separation, discovered later and the harder of the two: the quench
returns a point, while [the terminal optimum need not be isolated](#terminology).

Where the optimum is flat, two quenches into the same connected terminal component can
legitimately stop at different places in it.
Every symptom then mimics a real discovery—distinct coordinates, distinct geometric
keys, two rows in the atlas—while the side agrees exactly and an open stratum can share
one contact graph. Neither the key nor that graph alone decides component identity; wall
strata can change inside the same connected family.
That is [D-034](defects.md), and the shape of the error is the same as the cell/basin
trap: an object that fixes more than the mathematics does, mistaken for the mathematics.

The consequence is a reading that looks safe and is not: **a fixed-angle solve that
stops improving has not converged to a local optimum of the problem—it has run out of
things it is allowed to move.** Watching it flatten and concluding “wrong basin” is
exactly backwards, and it is what the right basin looks like when the residual is
angular.

That is not hypothetical.
Checking exp-001’s polish/exploration split, an agent built a probe doing one LP solve
at fixed angles, called it “the quench”, and retracted a correct finding when it stalled
([D-029](defects.md)). On exp-002’s seed 2:

|  | gap to $s(10) = 3 + \tfrac{1}{2}\sqrt{2}$ |
| --- | ---: |
| annealer output, as found | $+5.6440 \times 10^{-4}$ |
| fixed-angle solve, carried to its cell fixed point | $+5.6440 \times 10^{-4}$—*no improvement at all* |
| `quench_bracket`, with the angle half | $+4.4409 \times 10^{-16}$ |

**“Quench” names all three stages**—solve the cell, re-read the cell to a fixed point,
refine the angles. The cell solve alone is one third of it and answers a different
question. `devtools.check_regressions` pins this discrimination under D-029.

### Two implementations, on purpose

The row count depends on how separation is written, and this directory now has both
forms:

| Implementation | Separation rows per pair | Total rows at $n = 11$ |
| --- | --- | --- |
| [`sqpack.research.quench`](packing/src/sqpack/research/quench.py) | 1, from projected half-extents | small |
| [`cases.trump11.independent_lp_cell`](packing/cases/trump11/independent_lp_cell.py) | 16, one per ordered corner pair | 1,056 = 16 × (11 + 55) |

Both are correct formulations of the same feasible set, and neither shares
constraint-assembly code with the other.
That redundancy is deliberate, and it is the postmortem’s rule **R1**: *a component
checked against its own model of correctness is checked against the thing most likely to
be wrong.* [D-014](defects.md) happened precisely because the quench was validated only
against its own constraint rows.

### The instance: Trump’s cell

`cases.trump11.independent_lp_cell` reads the cell off `sqpack`’s exact
certificate—eleven angles and fifty-five axis choices, and nothing else—rebuilds the LP
from scratch, and solves it.
**The centres are never given to the solver.** They are what it must reconstruct.

```
The cell, read off the exact certificate
  distinct angles:  [0.0, 40.18193729] deg
  tilted squares:   [6, 7, 8, 9, 10]
  axis choices:     55 pairs
  LP shape:         23 variables, 1056 constraints  (= 16 x (11 + 55))

Solving it, without telling the solver where the squares go
  LP optimum        s = 3.8770835900228136
  exact value       s = 3.8770835900228140
  |difference|        = 4.441e-16
  worst centre error  = 1.332e-15
```

`sqpack.quench`’s single-cell solve at the same angles agrees to the digit—`4.441e-16`,
recorded as a mechanism result of
[exp-006](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-006-lp-quench-n5-n10-n11.md).
**The cell containing Trump’s packing, solved as a linear program, is Trump’s packing**,
through two unrelated constraint sets.

### What “exact” does and does not mean here

The formulation is exact; the *build* is not, and conflating the two caused a critical
defect. Three corrections, recorded in the
[plan spec’s revision note](docs/project/specs/paused/plan-2026-08-22-minimal-packing-toolkit.md):

- **A float LP solver does not deliver the cell optimum.** At its default primal
  feasibility tolerance of $10^{-7}$ HiGHS returned a packing violating its own
  separation constraint by $9.876 \times 10^{-8}$, and so a side below Trump’s
  ([D-014](defects.md)). Pinned at the solver’s floor of $10^{-10}$, and with every
  returned solution post-checked against the constraints imposed on it, the residual in
  the side is about $10^{-11}$. That floor is [D-021](defects.md), still open, and eight
  rounds sit on it.
- **The polish step does not produce exact output.** R-2 said it produced rational
  output; HiGHS returns floats.
  Exact output needs an exact LP over the cell’s certified rational or algebraic
  coefficients, which is unbuilt and tracked.
- **A finite-precision LP endpoint remains a numerical result.** Earlier records called
  this precision stage `polished`; that local label was retired because it says neither
  which arithmetic ran nor what precision was achieved.
  The method is `numerical-f64`, its actual tolerance and residual must be recorded, and
  it is only numerically checked.
  Formal promotion requires a separate exact or rigorous certificate that `sqpack` can
  replay.

### Thirty-four dimensions become one

Trump’s packing uses two distinct angles: $0^{\circ}$ on six squares and $a^{\ast}$ on
five. Holding the cell fixed and varying the single free angle gives a function

```
φ(a) = the LP optimum of Trump's cell with the five tilted squares at angle a
```

which is the entire problem, restricted to this cell, in **one** variable.

| $a$ (deg) | $\varphi(a)$ | $\varphi(a) - s^{\ast}$ |
| --- | --- | --- |
| 39.000000 | 3.880706142326 | $+3.623 \times 10^{-3}$ |
| 39.500000 | 3.879169268857 | $+2.086 \times 10^{-3}$ |
| 40.000000 | 3.877638844995 | $+5.553 \times 10^{-4}$ |
| 40.100000 | 3.877333546175 | $+2.500 \times 10^{-4}$ |
| **40.181937** | **3.877083590023** | $-4.441 \times 10^{-16}$ ← Trump |
| 40.300000 | 3.877877577363 | $+7.940 \times 10^{-4}$ |
| 40.500000 | 3.879235737993 | $+2.152 \times 10^{-3}$ |
| 41.000000 | 3.882703521786 | $+5.620 \times 10^{-3}$ |
| 42.000000 | 3.889950463054 | $+1.287 \times 10^{-2}$ |

A 2,001-point scan of $[38^{\circ}, 42^{\circ}]$ puts the minimum at $40.182^{\circ}$,
one grid step ($0.002^{\circ}$) from $a^{\ast}$.

Trump’s angle is not an input to this computation.
It is **the argument that minimises a one-dimensional function anyone can plot.** For
this structured cell, the centre coordinates remain LP variables and only one nonlinear
angle parameter remains.
This demonstrates a useful compression, not a theorem that angle-class count equals the
local dimension of the full packing problem; other records already use more classes, and
each reduction must be derived from its contact structure.

## The Corner, and the Method It Forced

The most useful result the campaign has produced, because it is a full loop: a
measurement, a mechanism, a prediction, and a method built on the prediction that works.

### The measurement

$\varphi$ is not smooth at its minimum.
Measuring one-sided slopes and refining the step:

| $h$ (deg) | left, per deg | right, per deg | left, per rad | right, per rad |
| --- | --- | --- | --- | --- |
| $10^{-2}$ | $3.049623 \times 10^{-3}$ | $6.702833 \times 10^{-3}$ | $0.1747$ | $0.3840$ |
| $10^{-3}$ | $3.049503 \times 10^{-3}$ | $6.700977 \times 10^{-3}$ | $0.1747$ | $0.3839$ |
| $10^{-4}$ | $3.049491 \times 10^{-3}$ | $6.700791 \times 10^{-3}$ | $0.1747$ | $0.3839$ |
| $10^{-5}$ | $3.049490 \times 10^{-3}$ | $6.700772 \times 10^{-3}$ | $0.1747$ | $0.3839$ |

Both converge, and they converge to **different** values, ratio $2.1973$. The derivative
does not vanish at $a^{\ast}$; it jumps.

[exp-010](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-010-angle-kink-n11.md)
measured the same quantity through `sqpack.quench`—a different LP formulation, a
different code path—and recorded $0.1747$ and $0.3841$, ratio $2.198$, stable over five
decades on each side.
Two implementations, one number.

### The mechanism

Where the LP’s optimal basis is locally constant, $\varphi$ is smooth and its derivative
is read off that basis.
A corner occurs where the optimal basis switches as $a$ crosses $a^{\ast}$. Because a
basis is only a subset of the active rows, a basis switch alone does not show that the
full active-contact set changed.
The switch at the minimum establishes a kink in this one-dimensional class-angle
objective.
It does not by itself prove rigidity of the full packing; that requires ruling
out every other feasible motion, not just motion along this slice.

### The prediction, and what it cost to ignore

A kink invalidates derivative-based smooth local models, but does not imply that every
derivative-free method must fail.
In this implementation and from these starts,
[exp-006](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-006-lp-quench-n5-n10-n11.md):
finite-difference descent stalled five orders short, and **Powell and Nelder-Mead both
did worse than descent** ($+1.06 \times 10^{-2}$ and $+3.34 \times 10^{-6}$ against
descent’s $+2.78 \times 10^{-7}$).

### The method, and what it bought

Replace the smooth descent with a **bracketing search over merged angle classes**—a
method that tolerates non-smoothness—and hold everything else fixed.
On the same annealer output:

| $n$ | annealer | + angle descent | + class bracketing |
| ---: | ---: | ---: | ---: |
| 5 | $3.4274 \times 10^{-8}$ | $3.1875 \times 10^{-8}$ | **$2.2204 \times 10^{-15}$** |
| 10 | $5.318 \times 10^{-3}$ | $4.507 \times 10^{-3}$ | **$1.3323 \times 10^{-15}$** |
| 11 | $8.846 \times 10^{-2}$ | $6.999 \times 10^{-2}$ | $6.2894 \times 10^{-2}$ |

Seven orders at $n = 5$ and twelve at $n = 10$, from changing only *how the angle half
searches*. At $n = 5$ both quenches find the same contact structure and the same two
angle classes, so the difference is entirely in whether the search can land on the
corner.

This is strong method-selection evidence, not a convergence theorem.
The successful bracketing run and the failed tested alternatives justify the current
implementation choice;
[H-019](packing/campaign/hypotheses/H-019-angle-optimum-is-a-kink.md) does not prove
that every derivative-free method fails or that bracketing is necessary.

### And what it did not buy

Nothing at $n = 11$. The bracketing quench moves the target from $8.85 \times 10^{-2}$
to $6.29 \times 10^{-2}$
([exp-009](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-009-quench-bracket-n11.md)),
against machine precision on both proved instance cells.
The tested starts remain far from Trump’s construction after the local procedure.
An LP-in-cell solve is local: it returns the best packing in the cell it is given.
That explains the lack of rescue without deciding whether the endpoints belong to a
distinct terminal component.

### Other consequences

- **The refiner is an LP solve per cell**, at solver precision, and it is built.
  That is the campaign’s middle tier, and it is real.
- **Terminal endpoint observations become inspectable.** The free-angle pass removes one
  merge-tolerance artifact and returns a pose with side length good to
  $\approx10^{-11}$, so retained endpoints can be compared and replayed.
  It does not make local minima discrete or define component identity: the exact $n = 3$
  continuum proves that one connected stationary family can produce many endpoint keys.
  A census, atlas, or basin statistic remains inadmissible until the component relation
  is resolved ([D-020](defects.md), [D-034](defects.md)).
- **The search space factorises** into a small continuous part (the angles) and a
  combinatorial part (the cell), which is the premise of
  [H-001](packing/campaign/hypotheses/H-001-angle-class-reduction.md)—now with a
  concrete prior, since the class-constrained search reached the solver floor in **70 LP
  solves** where free descent needed **1,024** and landed five orders worse.
- **Rational-slope tilts would need no number field.** At a Pythagorean angle such as
  $\arctan(3/4)$ every coordinate and the cell optimum are rational, so exact
  verification would be $\mathbb{Q}$-arithmetic at degree 1. Realising that needs the
  exact rational LP, which is unbuilt.

### Reproducing all of it

```bash
cd packing
uv run --frozen python -m cases.trump11.verify_exact
uv run --frozen python -m cases.trump11.independent_lp_cell
uv run --frozen python -m cases.campaign_smoke.quench_experiment
uv run --frozen --group dev packing-validate
```

`cases.trump11.independent_lp_cell` asserts every figure quoted above, including
agreement with `H-019`’s registered slopes, so a change that breaks one fails the gate
rather than silently editing the record.

## The Program So Far

Deliberately historical: it records the order in which things were done and why, because
several decisions were made by measurement and the measurements are why later work is
shaped as it is.

**Establish the frontier, then the mathematics.** The $n \le 100$ corpus was built
first, one validated artifact per case, so that “the standing best” is a fact read from
a file rather than a number retyped into a paragraph.
Retrieving the primary sources corrected the record in ways secondary summaries had not:
one widely-repeated explicit constant appears in no primary paper at all.
That episode is why the grounding rule for every later lane is that nothing enters a
prompt or an artifact unverified.

**Build the exact verifier before the search.** Rigidity means a float check cannot
decide record packings, and the tolerance blind spot is a correctness concern rather
than a rounding one.
`sqpack` was written, validated against Trump’s packing (**T-1**), and given a negative
control demonstrating both float failure modes.

**Price the stack rather than argue it.** The pipeline spans seven orders of magnitude,
from a `0.025 µs` annealer move to a `129 ms` exact verification, and its middle—the LP
quench at `1.28 ms`—is where nearly every planned strategy spends its time, at the same
rate in any language.
So the spine is Python, and compiled code is deferred to a phase scoped by a profile of
a campaign that has actually run.

**Write the search engine; two formulations failed first.** Fixing a container side and
asking whether the squares fit needs an outer loop that decides when an anneal has
failed, and it starts from the trivial grid, which is exactly jammed.
Two versions were built and measured: the first crawled, the second never left the grid
basin ([D-001](defects.md)). The replacement removes the container from the variables,
minimising `required_side + λ·total_overlap` with a linear penalty.

**Run the baseline, and discover the instrument was lying.** A restart cap stopped every
chain before the declared move budget did, so `--budget-moves` was inert and two
strategies compared “at equal budget” would have had unequal work ([D-002](defects.md)).
The tell was that results got *worse* at a larger declared budget.

**Add the method, and find the missing stage.** A standing review audited the toolkit
documents and found that all of them presumed a refinement stage none of them built.
In looking for it, the review found **T-2** and supplied the experimental method the
project lacked: a hypothesis register with kill criteria written before the run, a run
protocol, and a seven-series plan.

**Adopt a strategy, and register the premise so it can fail.** Record packings may be
unusually constrained and may have low hit probability under specified baseline
proposers. If so, scaling the same proposer multiplies effort against the measured
probability. Because the whole strategy rests on that argument, the measurement that
would refute it ([H-012](packing/campaign/hypotheses/H-012-record-basins-are-rare.md))
is registered in the cheapest tier and scheduled early.

*Ask what the premise silently assumes about its denominator.* Optima need not be
isolated: the exact $n = 3$ terminal family proves that one connected optimal component
can produce many endpoint keys.
So the census that is supposed to establish rarity is counting representation-dependent
objects, and the denominator of “rare” is not yet a number ([D-034](defects.md)). The
premise may well be true.
It is not yet *measurable*, which is a stronger objection than doubting it.

**Ask whether the basin has a wall, and get a better question back.**
[exp-005](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-005-basin-entry-n11.md)
started *inside* Trump’s packing and walked outward.
There is no wall to find: the return distance is linear in the perturbation over four
decades with no threshold, and halves when effort is multiplied by ten.
What was measured is the refiner’s convergence rate, not a basin radius.
The sharper result was incidental—started $10^{-5}$ from a configuration that has stood
since 1979, the campaign’s **default annealing schedule wanders off and lands with a
median side gap of $0.27$**, worse than it reaches from cold starts.

**Build the quench, and have it beat the record.** The first working version reported a
side *below* Trump’s. The runbook’s pre-registered rule held—a run that beats the record
has found a bug—and it had ([D-014](defects.md)). The fix pinned the solver tolerance
and post-checks every solution against its own constraints; the postmortem generalised
it into four rules and a soundness perimeter that every configuration- emitting
component now joins.

**Follow the corner.** The quench’s angle half stalled, the reason turned out to be
geometric rather than numerical, and acting on it took the two proved instance cells to
machine precision. That chain runs
[exp-006](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-006-lp-quench-n5-n10-n11.md)
to [H-019](packing/campaign/hypotheses/H-019-angle-optimum-is-a-kink.md) to
[exp-007](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-007-quench-bracket-n5.md)–[exp-010](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-010-angle-kink-n11.md),
and is the campaign working as designed.

### How rounds are run

The full contract is the [runbook](packing/campaign/README.md); the parts that matter
for reading the results below follow.
The four-cell and five-seed rules apply only to numerical pose-search proposer
comparisons. Fractional, theorem, exact-certificate, and review rounds use their own
preregistered criteria and method-specific controls.

- **Assurance, method, and arithmetic are separate.** A result is `reported`,
  `numerically-checked`, or `verified`; only the last is formal.
  The method may be `numerical-f64`, `numerical-multiprecision`, `interval-certified`,
  `exact-algebraic`, or a proof method.
  Numerical results record the precision, rounding policy, tolerance, and observed
  margins actually used.
  Basin or terminal-component identity requires its own evidence.
  **`beat_record: true` may only be written for a verified result.**
- **Five standing instance roles**: $n = 10$ positive control, $n = 11$ target, $n = 12$
  open-case calibration, $n = 16$ proved not-below control, and $n = 17$
  mechanism-matched calibration.
  A guard breach rejects a round regardless of outcome, because it means the instrument
  is wrong rather than the strategy good.
- **Five seeds minimum per cell**, median and min–max range both reported.
  Overlapping ranges mean *no detectable effect*, never “a small win”.
- **Every round declares a timebox before it starts** and every terminal round records
  an `effort` block. `stopped_by` is mandatory; `wall_seconds`, `agent_minutes`, and
  `pair_tests` are recorded when applicable and measured.
  A round that stopped on its `criterion` answered its question; one that stopped on its
  `timebox` did not, and must name where a successor resumes.
- **Three terminal states are distinct**: `rejected` (measured and missed), `abandoned`
  (budget gone, no determination, resumable), `exhausted` (re-running under this regime
  would add nothing).
- **Negative results are kept**, and a defective artifact is corrected by dated
  annotation rather than rewriting.

## The Hypothesis Registry

Each claim or open question is codified as an artifact.
The standing review’s complete H-001 through H-015 block is now in the registry; later
ids carry campaign-native claims and explicit open questions.
The [ledger](packing/campaign/ledger.md) is generated from the artifacts and is the
current view; this section is the reading of it.
Rounds and effort below repeat the ledger’s per-hypothesis totals, which count every
round that names the hypothesis, control roles included.

| Id | Status | Claim, in short | Rounds | Effort |
| --- | --- | --- | --- | --- |
| [H-019](packing/campaign/hypotheses/H-019-angle-optimum-is-a-kink.md) | confirmed | Trump’s tested shared-tilt slice has a corner at the published optimum | 1 | 10m agent |
| [H-002](packing/campaign/hypotheses/H-002-lp-in-cell-polish.md) | refuted | LP-in-cell polish refines *any* annealer output to the analytic value | 5 | 195m agent, 5.1m wall |
| [H-016](packing/campaign/hypotheses/H-016-stock-annealer-reaches-standing-best.md) | refuted | The stock annealer reaches the standing best on every instance cell | 4 | 10.2m wall |
| [H-018](packing/campaign/hypotheses/H-018-basin-entry.md) | refuted | Perturbed starts return to Trump’s packing at least half the time | 1 | 75m agent, 1.3m wall |
| [H-020](packing/campaign/hypotheses/H-020-oblique-record-finding-n17.md) | refuted | The annealer reaches the standing best at $n = 17$, the nearest oblique record | 1 | 6.6m wall |
| [H-001](packing/campaign/hypotheses/H-001-angle-class-reduction.md) | blocked | An angle-class proposer beats free-coordinate annealing | 0 | — |
| [H-003](packing/campaign/hypotheses/H-003-basin-frequency-and-contacts.md) | blocked | Contact count predicts component attraction frequency on held-out data | 0 | — |
| [H-004](packing/campaign/hypotheses/H-004-neighbor-transfer-seeding.md) | blocked | Neighbor-transfer seeds improve paired $n=11$ search | 0 | — |
| [H-005](packing/campaign/hypotheses/H-005-m2-minus-3-construction.md) | blocked | A 3-4-5-tilt construction packs 97 squares below side 10 | 0 | — |
| [H-006](packing/campaign/hypotheses/H-006-lp-dual-unavoidable-sets.md) | blocked | LP dual support yields refinement-stable proof candidates | 0 | — |
| [H-007](packing/campaign/hypotheses/H-007-saturation-curves.md) | blocked | Coverage models predict held-out component discovery | 0 | — |
| [H-008](packing/campaign/hypotheses/H-008-false-basin-rate.md) | blocked | The stronger-verifier rejection rate is measurable across $n$ | 0 | — |
| [H-009](packing/campaign/hypotheses/H-009-symmetry-dedup-ratio.md) | blocked | Symmetry quotienting materially changes endpoint counts | 0 | — |
| [H-010](packing/campaign/hypotheses/H-010-stromquist-triple.md) | refuted | Stromquist’s five-node Theorem 2 mechanism reproduces | 1 | 180m agent, 0.55s wall |
| [H-011](packing/campaign/hypotheses/H-011-small-n-census.md) | blocked | The small-`n` landscape is censusable | 0 | — |
| [H-012](packing/campaign/hypotheses/H-012-record-basins-are-rare.md) | blocked | Record basins are rare in quench measure | 0 | — |
| [H-013](packing/campaign/hypotheses/H-013-delta-continuation.md) | blocked | Delta-continuation improves target-component arrival | 0 | — |
| [H-014](packing/campaign/hypotheses/H-014-superdisk-continuation.md) | blocked | Superdisk continuation imports new square components | 0 | — |
| [H-015](packing/campaign/hypotheses/H-015-map-elites-illumination.md) | blocked | MAP-Elites improves certified component discovery rate | 0 | — |
| [H-017](packing/campaign/hypotheses/H-017-budget-scaling.md) | open | 100× the budget reaches Trump’s basin | 0 | — |
| [H-021](packing/campaign/hypotheses/H-021-endpoint-identifiability.md) | blocked | At least 95% of small-`n` endpoint support is classifiable | 14 | 106m agent, 4.0m wall |
| [H-022](packing/campaign/hypotheses/H-022-trump-local-geometry.md) | open question | What quantitative neighborhood and transferable stress structure follow after exp-013’s local-isolation theorem? | 0 | — |
| [H-023](packing/campaign/hypotheses/H-023-n5-terminal-connectivity.md) | open question | How are the observed $n=5$ endpoint candidates connected after the complete first-order inventory, one obstructed direction, known sheet lifts, and twelve fixed-angle paths? | 12 | 243m agent, 2.5m wall |
| [H-024](packing/campaign/hypotheses/H-024-record-angle-class-count.md) | unresolved | Formally supported record packings through $n=30$ use at most three angle classes; the retained $n=29$ SVG has no formal witness | 1 | 12m agent, 0.158s wall |
| [H-025](packing/campaign/hypotheses/H-025-record-angle-compressibility.md) | blocked | At least 80% of reported record configurations are approximated by three angle classes within $10^{-4}$ side loss | 0 | — |
| [H-026](packing/campaign/hypotheses/H-026-trump-first-order-rigidity.md) | confirmed | Trump has no nonzero direction in any branchwise fixed-side linearized cone | 1 | 100m agent, 57.308s wall |
| [H-027](packing/campaign/hypotheses/H-027-record-angle-cones.md) | blocked | The imported $n=11,17$ record cells have positive class-angle directional cones | 0 | — |
| [H-028](packing/campaign/hypotheses/H-028-reference-cell-angle-sheets.md) | blocked | Each published point is the sole refined local minimum on its declared reference-cell angle sheet, with a boundary margin | 0 | — |
| [H-029](packing/campaign/hypotheses/H-029-adaptive-splitting.md) | blocked | Calibrated adaptive splitting beats restarts on rare target events | 0 | — |
| [H-030](packing/campaign/hypotheses/H-030-public-parent-surgery.md) | blocked | Construction surgery reproduces at least two of six hidden public record improvements | 0 | — |
| [H-031](packing/campaign/hypotheses/H-031-load-guided-block-moves.md) | blocked | LP-load-guided block moves beat coordinate-only moves per pair-test | 0 | — |
| [H-032](packing/campaign/hypotheses/H-032-small-n-optimal-moduli.md) | open question | What are the exact optimal configuration spaces for $n=3\ldots6$, given that $n=3,4$ are solved? | 2 | 35m agent, 1.28s wall |
| [H-033](packing/campaign/hypotheses/H-033-m2-minus-3-at-n61.md) | open question | Can the $m^2-3$ theorem be extended to $s(61)=8$? | 0 | — |
| [H-034](packing/campaign/hypotheses/H-034-fractional-piercing-ceiling.md) | blocked | The fractional piercing value at Trump’s side is greater than ten | 0 | — |
| [H-035](packing/campaign/hypotheses/H-035-asymptotic-primitive-finite-transfer.md) | blocked | Current asymptotic construction primitives improve a finite public parent | 0 | — |
| [H-036](packing/campaign/hypotheses/H-036-robust-restricted-orientation.md) | blocked | Stromquist’s restricted-orientation gap survives a $0.25^{\circ}$ neighborhood | 0 | — |
| [H-037](packing/campaign/hypotheses/H-037-asymptotic-waste-exponent.md) | open question | What is the asymptotic waste exponent between $1/2$ and $3/5$? | 0 | — |
| [H-038](packing/campaign/hypotheses/H-038-record-number-fields.md) | open question | Which exact fields and elimination mechanisms occur in verified records? | 0 | — |
| [H-039](packing/campaign/hypotheses/H-039-s12-proof-frontier.md) | open question | Can the lower bound for $s(12)$ be improved and ultimately closed at four? | 0 | — |
| [H-040](packing/campaign/hypotheses/H-040-active-cell-neighbor-walk.md) | blocked | Active-cell neighbor walks beat multistart in new validated cells per LP solve | 0 | — |
| [H-041](packing/campaign/hypotheses/H-041-repaired-stromquist-point-set.md) | confirmed | Moving Figure 14 point `G.x` from `.8` to `.79` restores the complete lower-bound mechanism | 1 | 90m agent, 0.70s wall |
| [H-042](packing/campaign/hypotheses/H-042-n29-numerical-angle-classes.md) | refuted | The retained $n=29$ SVG serialization has at most three numerical angle classes under the declared 160-digit regime | 1 | 15m agent, 0.165s wall |
| [H-043](packing/campaign/hypotheses/H-043-trump-incidence-rigidity-cores.md) | blocked | Every one of the 128 derivative-distinct fixed-side branches at Trump’s witness has a proper incidence rigidity core | 0 | — |
| [H-044](packing/campaign/hypotheses/H-044-chunk-expressibility-of-records.md) | unresolved | Standing records are already chunk-structured: at most six one-angle bar/L/rectangle groups plus at most two free squares | 1 | 25m agent, 1.1s wall |
| [H-045](packing/campaign/hypotheses/H-045-chunk-grammar-rediscovery.md) | blocked | A grammar frozen on the proved cells ranks the standing best first at $n = 11$ | 0 | — |
| [H-046](packing/campaign/hypotheses/H-046-regular-predecessor-continuation.md) | blocked | A class-angle path runs from Trump’s aligned chunk form to the record without chunk fission | 0 | — |
| [H-047](packing/campaign/hypotheses/H-047-chunk-regular-predecessors.md) | blocked | Rounding a pose to its chunk-regular predecessor and re-quenching returns the pose | 0 | — |
| [H-048](packing/campaign/hypotheses/H-048-glued-screen-fidelity.md) | blocked | The glued-chunk screen keeps the soft-mode winning stratum in its top decile | 0 | — |
| [H-049](packing/campaign/hypotheses/H-049-squeezable-20-in-4x6.md) | blocked | Twenty unit squares pack squeezably in a 4 by 6 rectangle, opening s(90) < 10 via Arslanov’s decomposition | 0 | — |
| [H-050](packing/campaign/hypotheses/H-050-n71-angle-split-load-bearing.md) | blocked | The n = 71 incumbent’s 0.0358-degree angle split survives a bracketed single-angle LP sweep | 0 | — |
| [H-051](packing/campaign/hypotheses/H-051-n68-blinded-surgery-calibration.md) | blocked | A blinded tier-S n = 68 public-parent surgery pilot matches the released child under the frozen grammar | 0 | — |
| [H-052](packing/campaign/hypotheses/H-052-n17-independent-certificate-agreement.md) | confirmed | The fixed retained $n = 17$, $L = 4.5058$ certificate agrees under an independently written exact accumulator | 4 | 304.6m agent + 528.8m wall |
| [H-053](packing/campaign/hypotheses/H-053-unitsquare-rigid-pose-serialization.md) | blocked | Each fixed UnitSquare $n = 68, 69$ parent-child pair admits compatible rigid poses under at least one declared serialization model | 2 | 114m agent + 107.2m wall |
| [H-054](packing/campaign/hypotheses/H-054-n50-exact-rational-reconstruction.md) | unresolved | The reported $n = 50$, $L = 53/7$ construction admits a complete exact rational reconstruction | 2 | 38m agent + 30.0m wall |
| [H-055](packing/campaign/hypotheses/H-055-n54-nested-radical-promotion.md) | blocked | If selected, the $n = 54$ witness admits complete exact promotion in the reported nested-radical field | 0 | — |
| [H-056](packing/campaign/hypotheses/H-056-n39-degree-five-interval-certificate.md) | blocked | If selected, the $n = 39$ witness admits a complete interval certificate tied to the designated degree-five root | 0 | — |
| [H-057](packing/campaign/hypotheses/H-057-n17-parent-bound-parallel-speedup.md) | unresolved | A parent-bound three-process runner preserves exact output and reaches the fixed useful-speedup threshold on three exp-052 ordinals | 1 | — |
| [H-058](packing/campaign/hypotheses/H-058-n68-one-parent-production-serialization.md) | unresolved | One fixed UnitSquare n = 68 parent admits a compatible rigid pose through a complete provenance-bound production adapter | 2 | — |
| [H-059](packing/campaign/hypotheses/H-059-n50-producer-refusal-ordering.md) | confirmed | The frozen n = 50 producer refuses an existing result before every downstream observation and evaluation seam | 1 | — |
| [H-060](packing/campaign/hypotheses/H-060-n5-local-rigidity.md) | confirmed | Goebel’s exact $n = 5$ optimum is locally rigid when the container side is fixed | 1 | 11s wall |
| [H-061](packing/campaign/hypotheses/H-061-n12-first-party-fractional-certificate.md) | result registered | A first-party fractional unavoidable-set certificate at side $19/5$ proves $s(12) \ge 3.8$, the first $n = 12$-specific bound; carried well past its own claim to $393/100$ ([T-017](packing/frontier/RESULTS.md)) and to $s(11) \ge 19/5$ ([T-018](packing/frontier/RESULTS.md)), with the whole ladder retained and verified, and the round that closes the hypothesis is not yet written | 0 | — |
| [H-062](packing/campaign/hypotheses/H-062-n20-covering-wall.md) | confirmed | The $m = 5$ covering wall — the side at which a converged restricted optimum at $n = 20$ first reaches twenty — lies strictly below the ceiling $5B = 4.9885$, and the pre-registered rungs bracket it to within $0.02$; accepted at $[97/20, 973/200]$, width $0.015$, by Agenda 021’s `BC-197` and Agenda 022’s `BC-213` | 2 | 109.8m wall |
| [H-063](packing/campaign/hypotheses/H-063-n11-class-certificate.md) | refuted | A two-cell $\lbrace 0^{\circ}, 45^{\circ}\rbrace$ class certificate refutes the composition $(11, 0)$ at or above Trump’s $3.877084$, and every near-axis class inside $\theta_0$ closes the compositions with at most one tilted square; blocked on the two-threshold program `BC-198` builds | 1 | 27.8m wall |
| [H-064](packing/campaign/hypotheses/H-064-n11-fractional-packing-floor.md) | abandoned | An exact-depth fractional packing at $77/20$ with total weight at least eleven puts $\tau^{\ast}(3.85)$ at or above eleven, so the $n = 11$ certificate ladder’s top lies below $3.85$; registered for `BC-200` | 2 | 96m agent, 175.3m wall |
| [H-065](packing/campaign/hypotheses/H-065-n11-near-tight-cell-census.md) | confirmed | The near-tight cells (mass at most $1 + 1/20$) on the retained $381/100$ certificate are fewer than one fifth of the reachable cells — measured at $0.040754$ by `BC-201`, a fifth of the registered threshold. The clause the claim attached to that number does not follow: the cover is a search, not a check | 1 | 16.1m wall |
| [H-070](packing/campaign/hypotheses/H-070-n11-inset-seed-release.md) | refuted | At side $191/50$, the best eligible inset-screen seed improves exact rational mass after unrestricted release versus an equal-stop unseeded control | 1 | 8.2m wall |
| [H-090](packing/campaign/hypotheses/H-090-n11-fixed-atom-core-shrink.md) | refuted | The fixed T-018 atoms retain enough covered mass after shrinking the core to $99769/100000$ to certify side $3.8100381$; an exact corner witness rejects this side and every core side below $1849127/1853400$, leaving a narrower shrink interval open | 1 | 30s wall |
| [H-091](packing/campaign/hypotheses/H-091-n11-narrow-core-shrink.md) | refuted | Core side $997696/1000000$ retains minimum mass above $M/11$; its measured minimum $96377/100000$ instead supplies an interior witness excluding every fixed-weight core shrink that could beat T-022 using ordinary containment | 1 | 31s wall |
| [H-093](packing/campaign/hypotheses/H-093-n11-scalar-61-16-certificate.md) | unresolved | The retained scalar core and net admit an exact mass-below-eleven certificate at side $61/16$ | 1 | 59.3m wall |
| [H-094](packing/campaign/hypotheses/H-094-n11-weight-and-site-redesign.md) | open question | Which relative weights and site changes improve the fractional certificate beyond the fixed-weight shrink obstruction? | 0 | — |
| [H-095](packing/campaign/hypotheses/H-095-n11-adaptive-core-certificate.md) | blocked | Nonconstant direction-specific cores admit an exact mass-below-eleven certificate at side $61/16$ | 0 | — |
| [H-096](packing/campaign/hypotheses/H-096-n11-angle-cell-kernels.md) | open question | Can whole-angle-cell kernels cover more useful positive mass with a tractable exact verifier? | 0 | — |
| [H-097](packing/campaign/hypotheses/H-097-n11-existential-witness-menus.md) | open question | Can pose-dependent witness choice beat a universal witness while retaining complete pose-box coverage? | 0 | — |
| [H-098](packing/campaign/hypotheses/H-098-n11-segment-measures.md) | open question | Can segment-supported measures improve the bound with exact intersection-length coverage? | 0 | — |
| [H-099](packing/campaign/hypotheses/H-099-trump-d4-finite-support-dual.md) | refuted | Independently source-bound seven-row ceiling and feasible average establish fixed-support optimum11 | 3 | 34s wall |
| [H-100](packing/campaign/hypotheses/H-100-below-trump-area-density.md) | open question | Can a full-size area density give mass below eleven at a side between the retained bound and Trump? | 0 | — |
| [H-101](packing/campaign/hypotheses/H-101-trump-equality-density.md) | open question | Can mass-eleven density at Trump’s side and a complete equality analysis establish uniqueness? | 0 | — |
| [H-102](packing/campaign/hypotheses/H-102-complete-restricted-angle-support-families.md) | open question | Which complete restricted angle or wall-support family yields a useful theorem, starting with H-036? | 0 | — |
| [H-103](packing/campaign/hypotheses/H-103-complete-typed-global-capture.md) | open question | Can a complete typed cover exclude every minimizing branch or place its entire surviving box inside the accepted local Trump neighborhood? | 0 | — |
| [H-104](packing/campaign/hypotheses/H-104-fixed-side-point-cover-auxiliaries.md) | confirmed | The fixed point formulas at side1939/500 satisfy all seven exact0/45-degree auxiliary clauses | 1 | 2s wall |
| [H-105](packing/campaign/hypotheses/H-105-exp113-overweight-pair-obstruction.md) | refuted | Exp113’s fixed weights have an overweight pair with intersecting interiors | 1 | 2s wall |
| [H-106](packing/campaign/hypotheses/H-106-continuous-near-axis-ten-point-cover.md) | confirmed | The unchanged ten-point formulas cover every contained square throughout the full near-axis angle neighborhood at1939/500 | 1 | 0.37s wall |
| [H-107](packing/campaign/hypotheses/H-107-fixed-site-scalar-completion.md) | blocked | The terminal exp-116 sites admit a complete rational cover of mass below eleven at 61/16; its protocol remains unlaunched pending a sufficient allocation | 1 | — |
| [H-108](packing/campaign/hypotheses/H-108-near45-canonical-a3-forcing.md) | confirmed | A contained near-45 square in the canonical region avoiding P10 contains A3 | 1 | 0.67s wall |
| [H-109](packing/campaign/hypotheses/H-109-near45-canonical-a1-a2-forcing.md) | confirmed | A stronger near-45 A1 implication passed independent replay and transfers to A2 by local reflection | 1 | 0.26s wall |
| [H-110](packing/campaign/hypotheses/H-110-fixed-near-axis-p12-escape.md) | confirmed | One independently verified square escapes the unchanged P12 set; this refutes only the unconditional auxiliary cover | 1 | 0.11s wall |
| [H-111](packing/campaign/hypotheses/H-111-resource-anchor-case-exclusion.md) | open question | Can a complete resource-and-anchor case cover exclude eleven squares at side 96/25? | 0 | — |
| [H-112](packing/campaign/hypotheses/H-112-six-axis-five-common-angle-optimum.md) | blocked | Every packing of six axis-aligned squares and five sharing a free actual angle has side at least the Trump side | 0 | — |
| [H-113](packing/campaign/hypotheses/H-113-at-most-two-angle-optimum.md) | blocked | Every packing of eleven squares using at most two actual orientation classes has side at least the Trump side | 0 | — |
| [H-114](packing/campaign/hypotheses/H-114-two-pose-kernel-exclusion.md) | open question | Can a two-pose positive-semidefinite kernel exclude eleven squares at side 96/25? | 0 | — |
| [H-115](packing/campaign/hypotheses/H-115-boundary-null-curved-resources.md) | open question | Can boundary-null curved resources give a useful candidate-led improvement? | 0 | — |
| [H-116](packing/campaign/hypotheses/H-116-expanded-full-size-dual-support.md) | open question | Does support beyond the sixty Trump-D4 placements admit depth-one weight above eleven at the exact Trump side? | 0 | — |
| [H-117](packing/campaign/hypotheses/H-117-forced-angle-complexity.md) | open question | Can minimizing angle complexity be bounded by a complete structural argument, or both near-cluster and dispersed cases be controlled? | 0 | — |
| [H-118](packing/campaign/hypotheses/H-118-capacity-versus-coupled-lp.md) | open question | Can a local capacity exclude a natural target domain that a strong coupled outer LP permits? | 0 | — |
| [H-119](packing/campaign/hypotheses/H-119-shared-anchor-correlation.md) | open question | Can joint capture on one unsplit anchor box beat a sharply certified independent-minimum comparator? | 0 | — |
| [H-120](packing/campaign/hypotheses/H-120-rank-nine-release-exclusion.md) | open question | Can a closed rank-nine release domain below 96/25 be excluded beyond retained local scope? | 0 | — |
| [H-121](packing/campaign/hypotheses/H-121-axis-plus-one-minimizer.md) | blocked | Some global minimizing packing has orientations in the axis-plus-one-angle family | 0 | — |
| [H-122](packing/campaign/hypotheses/H-122-diamond-conditional-nine-point-cover.md) | refuted | One independently checked square avoids all nine marks and the forced diamond; full-square compatibility remains open | 1 | 0.20s wall |
| [H-123](packing/campaign/hypotheses/H-123-near45-coordinate-localization.md) | confirmed | Complete coordinate localization follows from the reviewed reduction and independent four-guard certificate | 1 | 0.21s wall |
| [H-124](packing/campaign/hypotheses/H-124-full-distinguished-square-compatibility.md) | unresolved | Diagonal band certified; original and collision-augmented axis representations returned no_chain without readers | 3 | 2.99s wall |
| [H-125](packing/campaign/hypotheses/H-125-biquadratic-two-pose-kernel.md) | blocked | Fixed eleven-feature kernel; source-free instrument admitted, but exp129 missed its launch cutoff without scientific invocation | 1 | 0s scientific wall |
| [H-126](packing/campaign/hypotheses/H-126-insertion-saturation-corner-structure.md) | open question | Quantitative corner structure from insertion saturation; X-019 and Agenda 029 prepare the unstarted investigation | 0 | Unspent |
| [H-127](packing/campaign/hypotheses/H-127-corner-class-surplus-at-q.md) | blocked | Pricing the four corner blockers’ cores at 96/25 gives a covering surplus; the region-class row generator is not built | 0 | — |
| [H-128](packing/campaign/hypotheses/H-128-corner-skeleton-ownership.md) | unresolved | A valid measure at 96/25 with T-018’s corner atoms at weight 3/20 and mass below 11.15 exists; the unsuccessful finite support does not refute this claim | 1 | 63.5m wall |
| [H-129](packing/campaign/hypotheses/H-129-unit-shrink-fractional-value-near-u.md) | blocked | The unit-square fractional value at 3.87 stays below eleven; a lower family at least eleven obstructs the specified one-body certificate, while a smaller family is inconclusive | 0 | — |
| [H-130](packing/campaign/hypotheses/H-130-robust-end-band-theorem-at-q.md) | confirmed | The exact end-cell union of Theorem C is excluded at 96/25; grid-119 degree boundaries are approximately 10.387466° and 43.0737° | 1 | 37.2m wall |
| [H-131](packing/campaign/hypotheses/H-131-near-axis-counts-at-q.md) | confirmed | The registered exact cell counts replay at 96/25 and U; at q, cells 0–24 contain at most nine squares and cells 0–39 at most ten | 1 | 31.2m wall |
| [H-132](packing/campaign/hypotheses/H-132-rectangle-no-fit-at-q.md) | blocked | Eleven squares do not fit in 3.84 × 3.81; the rectangle centre domain is not built | 0 | — |
| [H-133](packing/campaign/hypotheses/H-133-plateau-site-artefact.md) | open question | Is the exactly-eleven plateau at 191/50 a site artefact of Trump-shaped cores in site-free strips? | 0 | — |
| [H-134](packing/campaign/hypotheses/H-134-eleven-mark-ownership-set.md) | confirmed | A robust unavoidable set of ten horizontal segments exists at 96/25; unique ownership remains a separate question | 1 | 4.2m wall |
| [H-135](packing/campaign/hypotheses/H-135-paired-full-support-pricing.md) | blocked | Full effective dual support exposes a new orbit with paired32 depth at most one and full depth greater than one under one solve | 1 | Unspent |
| [H-136](packing/campaign/hypotheses/H-136-fixed-corner-residual-cover-pilot.md) | confirmed | On the declared 19-by-19 site grid and nine retained directions at side 96/25, the converged numerical covering objective for cores avoiding four fixed flush corner unit squares is more than 4.001 below the matched unrestricted objective | 2 | 5.60s wall |
| [H-137](packing/campaign/hypotheses/H-137-single-owner-dual-salvage.md) | refuted | At least one of sixteen endpoint-footprint classes retains depth-one mass at least ten | 2 | 109.08s wall |
| [H-138](packing/campaign/hypotheses/H-138-four-owner-dual-salvage.md) | refuted | Every four-corner endpoint combination retains depth-one mass at least seven | 1 | shared exp137 |
| [H-139](packing/campaign/hypotheses/H-139-owner-footprint-matched-gain.md) | confirmed | Enlarging an owned point to its endpoint footprint reduces the matched numerical cover mass by more than0.001 | 2 | 40.52s wall |
| [H-140](packing/campaign/hypotheses/H-140-fixed-corner-full-net-cover.md) | refuted | Unchanged rationalized fixed-corner residual weights cover the complete181-direction net | 1 | 18.65s wall |
| [H-141](packing/campaign/hypotheses/H-141-four-owner-footprint-matched-gain.md) | confirmed | Four guaranteed endpoint footprints improve the matched numerical cover beyond four bare owned marks | 1 | 9.12s wall |
| [H-142](packing/campaign/hypotheses/H-142-five-dot-full-net-cover.md) | confirmed | The fixed five-dot four-owner proposal covers all361canonical directions | 1 | 28.95s wall |
| [H-143](packing/campaign/hypotheses/H-143-independent-five-dot-union.md) | confirmed | Independent exact polygon union covers the same contained-core domains in all 361 directions | 1 | All 361 deficits zero; 39.06s process |
| [H-144](packing/campaign/hypotheses/H-144-wall-aware-owner-footprint-gain.md) | confirmed | Container walls strictly enlarge twelve of sixteen coarse owner footprints | 1 | 25.69s wall |
| [H-145](packing/campaign/hypotheses/H-145-wall-owner-containment-expansion.md) | refuted | Wall-aware footprints extend a five-dot exclusion by component containment | 1 | 40.88s wall |
| [H-146](packing/campaign/hypotheses/H-146-fixed-five-dot-wall-expansion.md) | unresolved | The fixed five dots exclude another wall-owner tuple | 1 | 74.03s wall |
| [H-147](packing/campaign/hypotheses/H-147-selected-wall-tuple-cover.md) | refuted | The unchanged five-dot pattern covers the selected wall-owner tuple $(0,0,0,7)$ | 1 | 11.41s wall |
| [H-148](packing/campaign/hypotheses/H-148-wall-owner-escape-compatibility.md) | refuted | At least one selected owner-core class excludes the exact exp149 escape | 1 | Four independently replayed compatible class witnesses; 9.01s |
| [H-149](packing/campaign/hypotheses/H-149-selected-six-dot-cover.md) | refuted | D plus the saved escape centre covers the same selected tuple on all 361 directions | 1 | First deficit at owner-006; 13.45s |
| [H-150](packing/campaign/hypotheses/H-150-sixth-site-two-core-screen.md) | confirmed | One replacement site hits both exact escaping cores | 1 | Nonempty two-dimensional quadrilateral; 9.84s |
| [H-151](packing/campaign/hypotheses/H-151-direct-sixth-site-feasibility.md) | refuted | Some sixth site completes the fixed D cover of the selected tuple | 1 | Exact site region empty after188directions; fixed-D family refuted |
| [H-152](packing/campaign/hypotheses/H-152-threshold-certificate-at-191-50.md) | result registered | Rank-one threshold atoms admit a certificate of budget below eleven at 191/50, where the point atoms provably do not; the frozen family has budget 10.967323 and is registered as [T-025](packing/frontier/RESULTS.md) | 0 | — |
| [H-153](packing/campaign/hypotheses/H-153-reoptimised-certificate-on-a-finer-net.md) | open | Re-optimising the covering LP on a net of 720 or more directions at the sharpened shrink passes a dilation supremum of 3.82 | 0 | — |
| [H-154](packing/campaign/hypotheses/H-154-where-the-point-atom-ceiling-begins.md) | open question | Where does the point-atom ceiling begin in side, and does any weight-eleven family at 191/50 survive a larger shrink? | 0 | — |
| [H-155](packing/campaign/hypotheses/H-155-conditional-threshold-cover-on-an-owner-class.md) | blocked | A conditional threshold certificate of budget below seven exists on an owner class whose residual point cover is stuck at seven or above; the joined domain-restricted gate does not exist yet | 0 | — |
| [H-156](packing/campaign/hypotheses/H-156-threshold-certificate-past-3-82.md) | confirmed | T-026 confirms the finer-net disjunct by proving $s(11) \ge 955000 \cdot \sqrt{518400042893309449}/179696714646249 = 3.8264474\ldots$; the result is now V4/C5 | 1 | 111.9m wall |
| [H-157](packing/campaign/hypotheses/H-157-refined-owner-sector-patch-breaks-neutrality.md) | refuted | Sixteen owner sectors instead of eight fatten every guaranteed patch past the $0.014978$ separating gap, so no neutral class survives the refinement | 1 | exp-154: six of eight refined subclasses still read exactly 10 and two read $19/2$; this refutes the all-subclasses claim, while broader conditioning and changed charges remain open |
| [H-158](packing/campaign/hypotheses/H-158-unit-parent-domain-excludes-saved-residual.md) | unresolved | Exp151’s direction-6 residual fails its own necessary parent box, or one selected owner has a newly replayed positive B-only witness and no positive witness after the complete parent restriction | 1 | exp-156: residual survives; TR is B-only incompatible after 181 frames, making parent gain impossible there; BL, BR and TL were not run; 20.63s external wall |
| [H-159](packing/campaign/hypotheses/H-159-bc303-one-corner-surplus.md) | refuted | Every bottom-left role-C selected core with labels 0 and 15 absent has surplus above the BC303 shared allowance | 1 | exp-157: the disclosed literal parent has labels $\lbrace 3,4,11,12\rbrace$ and exact surplus $3/800000 < \epsilon$; 1.92s replay wall |
| [H-160](packing/campaign/hypotheses/H-160-bc303-t2-charge-filters.md) | blocked | Every frozen BC303 C charge is at least 4524200 and every S first-owner strip charge is at least 4524185 | 1 | exp-158 paused before target invocation; no scientific verdict |
| [H-161](packing/campaign/hypotheses/H-161-bc303-literal-parent-union.md) | refuted | The frozen literal closed Q0 has integer mass $N \ge 4262074$, excluding the named four-corner tuple under the imported BC303 floor | 1 | exp-159: $N=4000015$; neither the four-corner nor one-parent threshold rejects |
| [H-162](packing/campaign/hypotheses/H-162-bc303-floor-normalized-t2-filter.md) | blocked | Frozen BC303 C and S first-owner strip minima are each at least 4524132 | 1 | exp-160 paused without an exp-158 receipt; no scientific verdict |
| [H-163](packing/campaign/hypotheses/H-163-route-s-threshold-compression.md) | unresolved | T-025’s exact support universe admits a certificate with at most 23 positive D4 orbit representatives | 1 | exp-161 encode-only timeout; 180.1m wall |
| [H-201](packing/campaign/hypotheses/H-201-simultaneous-perturbation-move.md) | refuted | A collective move takes n = 17 from the trivial grid to within 0.002 of Bidwell cold, and is inert above n = 26 | 2 | 105.7m wall |
| [H-202](packing/campaign/hypotheses/H-202-wall-pressure-dense-objective.md) | refuted | Isotropic wall pressure optimises a disc, returning exactly 2*sqrt(2) at n = 5, so pressure must be directional | 1 | 39.2m wall |
| [H-203](packing/campaign/hypotheses/H-203-basin-hopping-over-the-lp-quench.md) | confirmed | Basin hopping beats multistart at an equal budget of refined local optima | 1 | 81.2m wall |
| [H-204](packing/campaign/hypotheses/H-204-cooling-schedule-length.md) | refuted | A tenfold anneal length moves three cells of eleven against the six declared | 1 | 71.3m wall |
| [H-205](packing/campaign/hypotheses/H-205-projection-search-reaches-feasibility.md) | unresolved | Every run ends on an exactly feasible packing, 28 of 28 against 0 of 48 for the penalty physics, but only one cell of four comes within a per cent | 1 | 15.6m wall |
| [H-207](packing/campaign/hypotheses/H-207-restarts-beat-schedule.md) | unresolved | restarts beat schedule tuning at equal cost; re-measure before reuse | 1 | 1 round unrecorded |
| [H-208](packing/campaign/hypotheses/H-208-the-drop-decides.md) | blocked | the initial drop decides the answer, not the annealing; no instrument varies the drop at a fixed container | 0 | — |
| [H-209](packing/campaign/hypotheses/H-209-no-parameters-reach-a-record.md) | blocked | no parameter set in the workbench’s own space reaches a record; no instrument sets the force law or step count | 0 | — |
| [H-210](packing/campaign/hypotheses/H-210-no-valid-packing.md) | open | the blind physics never settles to a valid packing; registered from exp-210’s runs, so untested | 0 | — |
| [H-211](packing/campaign/hypotheses/H-211-the-shake-has-a-sweet-spot.md) | open | the shake has a sweet spot, and the shipped value is far below it; registered from exp-208’s table, so untested | 0 | — |
| [H-212](packing/campaign/hypotheses/H-212-the-workbench-physics-as-a-search.md) | open question | what the workbench’s blind physics does, measured as a search; holds the exploratory rounds exp-208 to exp-210 | 3 | 3 rounds unrecorded |
| [H-213](packing/campaign/hypotheses/H-213-adaptive-animate-integration.md) | refuted | Law-driven integration substeps remove Animate’s cap-to-cap contact ringing at the registered transitions while retaining mean motion | 1 | Shared frozen-commit matrix |
| [H-214](packing/campaign/hypotheses/H-214-presets-have-distinct-kinetics.md) | refuted | Rigid has less penetration than soft and sticky gathers more contacts than balanced in every registered solver-transition cell | 1 | 86.689s frozen-commit matrix |
| [H-215](packing/campaign/hypotheses/H-215-kinetics-predict-search-quality.md) | open question | Which headless kinetic measurements, if any, predict that a fixed-budget search setting will produce better valid packings? | 0 | — |
| [H-216](packing/campaign/hypotheses/H-216-point-certificate-at-n6-299-100.md) | open | A helper-free point-atom certificate exists for n=6 at side 299/100 with B = 9977/10000 on the 181-direction net, on some named site set | 0 | — |
| [H-217](packing/campaign/hypotheses/H-217-route-f1-majority-floor-at-153-40.md) | blocked | The rows-complete covering LP with weighted-majority, k-of-S, and floor atoms on arrangement-vertex sites is below 11 at 153/40 | 0 | — |
| [H-218](packing/campaign/hypotheses/H-218-existing-colgen-raises-a-small-n-floor.md) | abandoned | A rows-complete covering of mass strictly below n exists at a container side strictly above the current verified floor for at least one n in {12, 17, 19, 20} | 8 | exp-162 abandoned; exp-164 unresolved at 19.857588; exp-165 unresolved at 19.887914; exp-174 unresolved at 19.111435; exp-175 unresolved at 12.067502; exp-176 unresolved at 12.097146; exp-177 unresolved at 19.224565; exp-178 unresolved at 12.066995 |
| [H-219](packing/campaign/hypotheses/H-219-t028-seeded-colgen-raises-s18.md) | confirmed | A rows-complete covering of mass strictly below 18 exists at a container side in (187/40, 117/25) on a T-028-seeded stock-colgen site set | 1 | T-029 |
| [H-220](packing/campaign/hypotheses/H-220-seedless-colgen-raises-nagamochi-floor.md) | unresolved | A rows-complete covering of mass strictly below n exists at a queued Nagamochi-only side on a seedless stock-colgen site set | 8 | exp-166 unresolved at 29.803318; exp-167 unresolved at 28.331329; exp-168 unresolved at 27.178193; exp-169 unresolved at 25.000000; exp-170 unresolved at 25.000000; exp-171 unresolved, freeze interval-refused; exp-172 unresolved at 42.137360; exp-173 unresolved at 41.236782 |
| [H-221](packing/campaign/hypotheses/H-221-t029-seeded-colgen-raises-s18.md) | confirmed | A rows-complete covering of mass strictly below 18 exists at a container side in (1871/400, 117/25) on a T-029-seeded stock-colgen site set | 1 | T-030 |
| [H-222](packing/campaign/hypotheses/H-222-n11-octagon-class-at-96-25.md) | confirmed | The all-free corner class at n=11, 96/25, d = 1/2 has restricted covering value below 11; blocked on a convex corner-clip domain predicate | 2 | exp-219 accepted |
| [H-223](packing/campaign/hypotheses/H-223-n13-point-covering-at-399-100.md) | unresolved | A point-atom certificate exists at n=13, 399/100 on a window-seeded site set; calibration under s(13) = 4 | 1 | exp-214 unresolved at 15.565562 |
| [H-224](packing/campaign/hypotheses/H-224-n17-ceiling-family-at-23-5.md) | unresolved | A depth-one ceiling family of total 17 exists at n=17, 23/5, closing the fixed-shrink point route there for every site set | 2 | exp-213 unresolved (lost mid-run); exp-218 unresolved at family total 13.999999984 |
| [H-225](packing/campaign/hypotheses/H-225-n26-seeded-certificate-at-53-10.md) | unresolved | A seeded point certificate exists at n=26, 53/10, a first-party floor above Nagamochi’s 5 | 1 | exp-215 unresolved at 25.000000 |
| [H-226](packing/campaign/hypotheses/H-226-n21-one-spare-wall-charge-lemma.md) | refuted | The one-spare wall-charge lemma closes n=21 after the Theorem 11 replay at the printed constant; blocked on the enumeration tool | 1 | exp-216 rejected: 3,461 kill orbits |
| [H-227](packing/campaign/hypotheses/H-227-n32-one-spare-wall-charge-lemma.md) | refuted | The one-spare wall-charge lemma closes n=32; blocked on the same tool | 1 | exp-217 rejected: 11,699 raw kills |
| [H-228](packing/campaign/hypotheses/H-228-n12-unshrunk-covering-at-side-4.md) | blocked | An unshrunk covering below 12 exists at n=12, side 4; blocked on an unshrunk verifier | 0 | — |
| [H-229](packing/campaign/hypotheses/H-229-n11-tilted-anchor-case-at-96-25.md) | blocked | The tilted-anchor case containing the 29° slot has covering value below 10 at 96/25; blocked on the non-convex domain instrument | 0 | — |
| [H-230](packing/campaign/hypotheses/H-230-a6-family-violates-a-gap-wedge-conflict.md) | blocked | A gap-g wall-wedge conflict edge cuts the A6 64-family; blocked on the gap extension and a conflict-edge atom class | 0 | — |
| [H-231](packing/campaign/hypotheses/H-231-theta-on-pose-cells.md) | open question | Theta on a sound pose-cell graph at n=11; stays retired under X-037’s condition | 0 | — |
| [H-232](packing/campaign/hypotheses/H-232-n11-all-deep-class-ring-centre-atom.md) | blocked | The all-deep corner class at n=11, 96/25 has covering value below 7 in the point-plus-2-of-3 language on the box-cut domain; blocked on the box cut, the refund and an exact 2-of-3 reader | 0 | — |
| [H-236](packing/campaign/hypotheses/H-236-n11-fixed-angle-global-optimality-at-trump.md) | confirmed | Trump is globally optimal at its own angle on the 10^-6 half-tangent box; exp-232 closed all 256 subtrees and the reader accepted the whole tree; its local theorem is verified since the BC-241 closure; registered as T-035 and T-036 after the Fable max W2 review | 2 | — |
| [H-237](packing/campaign/hypotheses/H-237-n11-trump-angular-capture-radius.md) | exhausted | The growth-cone route to a sup-norm ball around Trump’s pose larger than the BC-240 radius; capped at the BC-199 modulus by an exhaustion lemma (exp-227) | 1 | — |
| [H-238](packing/campaign/hypotheses/H-238-n11-no-third-class-minimum-below-stromquist.md) | confirmed | No descent-stable census minimum with three or more orientation classes lies below Stromquist’s 3.885618; confirmed at census scope by exp-228, support never proof | 1 | — |
| [H-239](packing/campaign/hypotheses/H-239-n11-rotational-core-relaxation-constant.md) | open question | The rotational-core relaxation constant at generic n11 angle vectors, which prices a full verified search | 0 | — |
| [H-240](packing/campaign/hypotheses/H-240-n21-additive-certificate-at-4-88.md) | confirmed | A window-free point certificate retains s(21) >= 122/25 below mass 21 (exp-229); registered as T-034 after the Fable max W2 review accepted it | 1 | — |
| [H-241](packing/campaign/hypotheses/H-241-n12-additive-route-dead-above-3-9609.md) | refuted | A proved depth-one ceiling of at least 12 at n12, side 39609/10000; exp-233’s row loop converged at 11.980175 < 12 | 2 | — |
| [H-242](packing/campaign/hypotheses/H-242-n11-rung1-pilot-cost-away-from-trump.md) | open question | What the rung-0 cell tree costs on angle boxes away from Trump’s tilt, which prices rung 1 (H-112) | 1 | — |
| [H-243](packing/campaign/hypotheses/H-243-n17-triangle-free-34-family-at-4-63.md) | blocked | A triangle-free overlap family of 34 unit squares fits at side 463/100 (then 465/100), which, if the capacity-one ceiling lemma survives review, caps every point or capacity-one certificate at n17; blocked on the lemma review and the exact checker (BC-387) | 0 | — |
| [H-244](packing/campaign/hypotheses/H-244-n12-triangle-free-24-family-at-3-99.md) | blocked | The n12 sibling of H-243: 24 squares at side 399/100 (then 397/100); blocked on the same instrument | 0 | — |
| [H-245](packing/campaign/hypotheses/H-245-n11-family-side-profile-along-the-tilt.md) | open question | The least side f(θ) along the six-axis plus five-common-angle family at 200 tilts, and the window within 0.01 of U; a pricing measurement that moves no bound | 0 | — |
| [H-246](packing/campaign/hypotheses/H-246-n11-two-class-certificate-closes-a-rung1-box.md) | blocked | A two-class parent-core counting certificate closes the rung-1 box at half-tangent [0.1758, 0.1768] above U; blocked on the producer build (BC-389) | 0 | — |
| [H-247](packing/campaign/hypotheses/H-247-n11-rung0-widened-to-half-width-1e-4.md) | open | Rung 0 widened: H-236’s statement on the half-tangent box of half-width 10^-4 around Trump’s tilt, by the unchanged instrument (BC-390) | 0 | — |
| [H-248](packing/campaign/hypotheses/H-248-n17-clique-weighted-family-at-4-675.md) | blocked | A clique-weighted family of unit squares with fractional stability at least 17 fits at 4675/1000 (then 467/100), capping every capacity-one certificate at n17 under the proved ceiling lemma; the successor of H-243, whose 463/100 Kleddamag v1.1.0 refutes; retargeted 2026-09-27 after Kleddamag’s 4.66001 certificate refuted its first targets, 465/100 and 466/100; blocked on the search driver (BC-387) | 0 | — |
| [H-249](packing/campaign/hypotheses/H-249-n12-rectangle-density-certificate-at-3-99.md) | open | A rectangle-density certificate in tokoharu’s format with mass below 12 at 397/100, then 399/100 (BC-395) | 0 | — |
| [H-250](packing/campaign/hypotheses/H-250-n50-rectangle-density-certificate-at-7-3.md) | open | A rectangle-density certificate with mass below 50 at 73/10, the row Hosono’s ladder left at 1 + √37 (BC-394) | 0 | — |
| [H-251](packing/campaign/hypotheses/H-251-n82-rectangle-density-certificate-at-9-3.md) | open | A rectangle-density certificate with mass below 82 at 93/10, covering n = 82..85 by mass against Nagamochi’s 1 + √(n − 17) (BC-394) | 0 | — |
| [H-252](packing/campaign/hypotheses/H-252-n45-zero-margin-closed-cover-at-7.md) | blocked | Evan Daniel’s zero-margin closed cover carried to k = 7: a cover of [0,7]² with mass below 45, so s(45) = 7; blocked on the intake lane’s review of the s(32) certificate (BC-396) | 0 | — |
| [H-253](packing/campaign/hypotheses/H-253-n17-retained-rational-upper.md) | confirmed | The retained Kleddamag rational reconstruction contains seventeen unit squares at exact side 4675530093604551/1000000000000000 | 1 | 8s wall |
| [H-254](packing/campaign/hypotheses/H-254-n17-contact-chart-fidelity.md) | confirmed | The proposed three-variable endpoint contact chart reproduces the fixed rational n17 witness within exact residual and contact-feature thresholds; the conclusion is fidelity at this relaxed witness only | 1 | 1s wall |
| [H-255](packing/campaign/hypotheses/H-255-n17-exact-polynomial-root.md) | confirmed | Exact existence and uniqueness of the contact-chart root in its fixed rational box; endpoint packing feasibility and capture remain separate | 1 | 1s wall |
| [H-256](packing/campaign/hypotheses/H-256-n17-exact-endpoint-feasibility.md) | confirmed | Exact endpoint packing at the H255 root with fixed interior sliders; all68 wall and136 pair obligations certified; global capture remains open | 1 | 43s wall |
| [H-257](packing/campaign/hypotheses/H-257-n17-endpoint-contact-features.md) | confirmed | Complete exact-root feature inventory, independently audited:168owner-axis options,60active-wall corners,9tangent offsets | 1 | 42s wall |
| [H-258](packing/campaign/hypotheses/H-258-n17-common-core-stress.md) | confirmed | Fixed common-core stress; first-order stationarity in both corner branches, after a polynomial-ring repair of the stalled instrument | 1 | exp-242 accepted: 52 exact identities; six zero and 52 positive weights |
| [H-259](packing/campaign/hypotheses/H-259-n17-mixed-capacity-cover.md) | confirmed | Exact mixed-capacity centre cover and finite occupancy census; no geometric exclusion | 1 | exp-240 accepted: 161,100,756 versus 8,597,496,600 |
| [H-260](packing/campaign/hypotheses/H-260-n17-closed-cell-symmetry.md) | confirmed | Closed-assignment D4 occupancy quotient; no geometric exclusion | 1 | exp-241 accepted: 20,155,518 orbits |
| [H-261](packing/campaign/hypotheses/H-261-n17-local-minimum-modulo-sliders.md) | unresolved | The n17 endpoint is a strict local minimum modulo its slider directions; certified at r = 1/5000 over a declared slider box, but the claim names the whole physical slider domain | 1 | exp-244 unresolved: worst ratio 0.925818 on the declared box; H-268 owes the slide bound |
| [H-262](packing/campaign/hypotheses/H-262-n17-conditional-charge-occupancy-census.md) | refuted | Settled-case cuts and per-cell charge floors leave at most 10^4 of the 20,155,518 occupancy orbits; one symmetric linear floor vector leaves at least 30,966 by theorem | 1 | exp-243 rejected: R068 at U excludes nothing; 7,703,312 orbits survive the cuts |
| [H-263](packing/campaign/hypotheses/H-263-n17-endpoint-adapted-cover.md) | open question | Which closed cover keeps the whole endpoint family inside one occupancy state and leaves the fewest survivors (BC-410) | 0 | — |
| [H-264](packing/campaign/hypotheses/H-264-n17-geometric-exclusion-cost-per-leaf.md) | open question | The cost of one exact geometric exclusion per residue state, on the seed-182 draw of 12 states from the survey’s arity8 frame at a cap above the endpoint; rewritten by Session 182 | 1 | exp-252 accepted, W2 review confirmed with corrections: five of the 10 counted draws closed on the standing verifier’s full pass, four did not |
| [H-265](packing/campaign/hypotheses/H-265-n17-catalogue-polynomial-identity.md) | confirmed | The certified chart endpoint is a root of the catalogue’s irreducible degree-18 polynomial | 1 | exp-245 accepted: identical with unit 1; irreducible over Q |
| [H-266](packing/campaign/hypotheses/H-266-n17-minimal-capacity-one-cover.md) | confirmed | A D4-symmetric capacity-one cover of at most 25 cells holds the endpoint family in one occupancy state; the unique-state 24-cell cover replaces the H259 grid | 2 | exp-247 accepted: 43,593 orbits; unique state, margin 0.002112 |
| [H-267](packing/campaign/hypotheses/H-267-n17-isolated-sub-pattern-residue.md) | confirmed | Isolated sub-pattern certificates of arity at most seven leave at most 10^4 orbits on the H-266 cover; the selector flags 44 classes and projects 5,084 orbits | 5 | exp-251 accepted, W2 review confirmed with corrections: the entries of arity at most seven leave 9,990 orbits, ten under 10^4, without lane K’s target 2 (8,191 after s182-bc427-t6). exp-254 unresolved: BC-425’s eight arity-8 closures admitted, 5,057 certified orbits. exp-256 accepted: BC-427’s s182-bc427-t4 and s182-bc427-t6 admitted, 8,191 orbits under arity-at-most-7 entries |
| [H-268](packing/campaign/hypotheses/H-268-n17-local-theorem-slider-coverage.md) | confirmed | With square 6 in its H-266 cell, the slides of squares 5 and 13 stay inside the box exp-244 certifies; b can go negative, so the local theorem was re-run over the widened box B_W′ | 1 | exp-248 accepted: a ≤ 23/200, z ≥ −49/1000, b ≥ −1.685r; B_W′ worst ratio 0.925931 |
| [H-269](packing/campaign/hypotheses/H-269-periodic-certificates-k2-minus-4-and-5.md) | blocked | A periodic measure of T-064’s form proves $s(k^2-4)=k$ and $s(k^2-5)=k$ for all large $k$; the go/no-go is an exact corner deficit $D>1$ (X-049). Since 3 October 2026 T-081 reports the $d=4$ cell at $D\approx 1.074$, pending its replay (`think-8hk1`); $d=5$ stays open | 0 | — |
| [H-270](packing/campaign/hypotheses/H-270-k2-plus-1-crossover-kearney-shiu-strip.md) | blocked | Some $k$ in 18..41 has a Kearney–Shiu strip packing of $k^2+1$ squares below the plateau $k+5/\sqrt2-3$ (X-049) | 0 | — |
| [H-272](packing/campaign/hypotheses/H-272-symmetric-kingbird-records-reoptimized.md) | blocked | At least 7 of the 68 symmetric Kingbird-derived records re-optimize without symmetry to a verified smaller side (X-049) | 0 | — |
| [H-273](packing/campaign/hypotheses/H-273-n17-distance-two-infeasible-at-cap.md) | unresolved | Each of the 95 distance-2 orbits of the arity8 frame is infeasible at U; a float survey refutes it with one placement and cannot confirm it (Session 182, lane E) | 1 | exp-255 unresolved: no placement in 95 searches, every control placed; closest miss penetration 0.00027 |
| [H-274](packing/campaign/hypotheses/H-274-n17-per-state-closure-under-adaptive-rows.md) | confirmed | At least two of H-264’s four counted stalled draws close under SW9’s adaptive-row recipe, on the standing verifier’s full pass (Session 182) | 1 | exp-253 accepted, W2 review confirmed with corrections: s182-m2784767-sw9 and s182-m2817021-sw9 closed and admitted after the endpoint-state control did not close, then s182-m2878207-sw9 and s182-m3063677-sw9: all four closed |
| [H-275](packing/campaign/hypotheses/H-275-n17-unsampled-strata-per-state-price.md) | open question | The per-state exclusion price, under SW9’s adaptive-row recipe, of residue states drawn from the 21 strata H-264’s seed-182 draw never reached (827 orbits; Session 182) | 2 | exp-257 accepted: 24 of the 27 counted draws closed and were admitted on the standing verifier’s full pass; u6 and u12 at producer fixed points, u15 INCOMPLETE at the ceiling; of the distance-2 draws, u8 closed and was admitted and u1 ended INCOMPLETE at the ceiling; all 19 counted strata have a finished counted draw; u29 verified and admitted after the verdict (25 of 28 counting it); u31 not run, stopped by the session-lease rule; W2 confirmed with corrections; exp-258 accepted: u31 closed and was admitted (26 of 29 counted draws closed across both rounds) |
| [H-276](packing/campaign/hypotheses/H-276-n17-admitted-residue-partition.md) | confirmed | Exact complete current-ledger residue partition | 1 | exp-259 accepted:36784states/4685orbits/58admissions/endpoint survives; no new exclusion |
| [H-277](packing/campaign/hypotheses/H-277-n17-widened-lp-mixed-angle-reconnaissance.md) | unresolved | Frozen mixed-angle numerical challenge of the conditional widened LP | 1 | exp-260 inconclusive: all56 evaluations ran,43 targets have finite positive margins and5 are wholly numerically infeasible; no exact bound |
| [H-278](packing/campaign/hypotheses/H-278-n17-widened-omitted-feature-forcing.md) | confirmed | Exact finite omitted-feature bounds over the widened tube | 1 | exp-261 accepted:1152exact bounds and fresh replay pass; allowance -71/21000; uniform hand bridge has separate scope |
| [H-279](packing/campaign/hypotheses/H-279-n17-widened-apex-position-duals.md) | confirmed | Exact residual and radius checks for the conditional apex bridge | 2 | exp-264 accepted production/fresh replay5.67s; original exp-262 replay refusal preserved; conditional physical-packing bridge |
| [H-280](packing/campaign/hypotheses/H-280-n17-one-all-branch-annulus-patch.md) | confirmed | One exact all-branch annulus patch on a frozen ladder | 1 | exp-263 first2^-20 closed box accepted6.29s, all256 owners; one patch only |
| [H-281](packing/campaign/hypotheses/H-281-n11-first-round-producer-readiness.md) | confirmed | Complete n11 first-round readiness and independent fresh replay; original startup failure retained | 2 | 551.28s combined shell; eleven owners, endpoint12checks; no15-round/n17 verdict |
| [H-282](packing/campaign/hypotheses/H-282-n17-current-source-tail-a.md) | confirmed | Current-source endpoint prefix and one actual-tail closure with full standing admission | 3 | exp266339.78s; exp271180.51s; eightstates/oneorbit removed,59admissions/36776states/4684orbits |
| [H-283](packing/campaign/hypotheses/H-283-n17-continuous-soft-direction-cone.md) | confirmed | Exact continuous negative16 cone times six free angle coordinates | 1 | 6.60s combined exact generation/fresh replay; conditional cone, analytic implication sole-Astra |
| [H-284](packing/campaign/hypotheses/H-284-n17-positive-continuous-cone.md) | confirmed | Positive16 continuous cone via seventeen-row cubic chain | 1 | 92.16s exact generation/fresh replay; conditional domain, endpoint retained |
| [H-285](packing/campaign/hypotheses/H-285-n17-coarse-slider-floor.md) | confirmed | Noncircular coarse square9/11 slider-floor guard | 1 | 1.08s exact generation/fresh replay; actual leaf premises open |
| [H-286](packing/campaign/hypotheses/H-286-n17-saved-prefix-capture-adapter.md) | confirmed | Exact bounds from the actual one-update saved endpoint prefix | 1 | exp272 readiness accepted11.23s; full17endpoint/49zero-containing bounds retained; geometricunresolved, zeroadmission |
| [H-287](packing/campaign/hypotheses/H-287-n17-controlled-tail-replication.md) | confirmed | Unchanged-recipe replication on actual residual orbit3096315 | 1 | exp274accepted554.12s summed supervision; fullstandingadmission removes8states/1orbit;60/36768/4683 current |
| [H-288](packing/campaign/hypotheses/H-288-n17-capture-cap-root-join.md) | confirmed | Frozen rational cap joins full accepted root and outward side enclosure | 1 | exp275 accepted1.21s; exact all-root cap gap≤1e-12; no capture or relabel |
| [H-289](packing/campaign/hypotheses/H-289-n17-numeric-cap-first-round-readiness.md) | confirmed | New full17 numeric-cap seed, one16-owner round and fresh zero-production replay | 1 | exp276 accepted249.36s summed supervision;16updates/17productionchecks/fresh16step; no capture |
| [H-290](packing/campaign/hypotheses/H-290-n17-numeric-checkpoint-capture-readiness.md) | confirmed | Numeric-frame saved16step custody and49 exact root-relative bounds | 1 | Registered600s parent including300s clean child; no exclusion |
| [H-291](packing/campaign/hypotheses/H-291-n17-centered-endpoint-standing-control.md) | confirmed | Exact centered numeric-cap standing endpoint control | 3 | Full independent16step PASS_STALL control; no admission |
| [H-292](packing/campaign/hypotheses/H-292-n17-conditional-owned-hull-gate.md) | confirmed | Exact finite shared-owned-hull gain within accepted parent | 2 | Fixedthreeguards/cleanreconstruction; no propagation or admission |
| [H-293](packing/campaign/hypotheses/H-293-n17-parent-guard-owned-hull-continuation.md) | blocked | One-round parent-aware closed-guard exclusion | 2 | Original283 refusal;284 fresh resource stop; no accepted conditional child |
| [H-294](packing/campaign/hypotheses/H-294-n17-pooled-parent-center-cases.md) | refuted | Pooled original-parent unsplit/four-case conditional exclusion | 1 | Completed20.74s finite criterion-miss; unsplit/allfour unresolved, no284geometry |
| [H-295](packing/campaign/hypotheses/H-295-n17-pooled-forbidden-cover.md) | refuted | Pooled foreign-owned forbidden union on every closed guard piece | 1 | Completed20.73s finite criterion-miss; all18pieces uncovered, no exclusion |
| [H-296](packing/campaign/hypotheses/H-296-n17-pooled-relaxation-witness.md) | refuted | One deterministic exact pooled owned-point relaxation witness | 1 | Completed1.11s containment-only criterion-miss; ownstrict/foreignavoid pass |
| [H-297](packing/campaign/hypotheses/H-297-n17-pooled-feasible-center.md) | confirmed | Wall-first fixed-angle center under pooled owned facts | 1 | Accepted1.12s exact one-square point-relaxation witness; no packing/exclusion |
| [H-298](packing/campaign/hypotheses/H-298-n17-complete-partner-pose-region.md) | refuted | Complete partner-pose nonzero closed region around exp288 | 2 | exp289 guardstop preserved; exp291 completefreshfixedpointmiss, fourladderlevels unstarted |
| [H-299](packing/campaign/hypotheses/H-299-n17-matched-exact-replay-observations.md) | confirmed | Matched full exact replay with boundary-level observations | 1 | exp290retry COMPLETE/matchedfullreplays+16stepobservations; no gain/admission |
| [H-300](packing/campaign/hypotheses/H-300-n17-full-square-partner-region.md) | refuted | Full-square SAT nonzero region around exp288 witness | 1 | exp292completefreshSATmiss/34128minima;15/16negativewitnesses passextactwalls |
| [H-301](packing/campaign/hypotheses/H-301-n17-paired-guard-conditioned-ownership.md) | refuted | Paired point and nonzero regional guard-conditioned ownership | 1 | Complete fresh-matched point miss; regional context skipped by monotonic inclusion |
| [H-302](packing/campaign/hypotheses/H-302-n17-stages-replay-observations.md) | confirmed | Full exact replay with nested stage attribution | 1 | Accepted full same-object mathematical replay and nested stage observations; no speed gain |
| [H-303](packing/campaign/hypotheses/H-303-n17-two-center-children.md) | refuted | Deterministic two closed centre children on the accepted exp293 point context | 1 | Complete fresh-matched point miss; both selected children open, regional skipped |
| [H-304](packing/campaign/hypotheses/H-304-n17-collective-row-coverage.md) | confirmed | One simultaneous collective closed-row restriction | 1 | Accepted fresh exact25/64 half-angle-parameter loss owner18; no point contradiction |
| [H-305](packing/campaign/hypotheses/H-305-regional-row-coverage.md) | refuted | SAME25 closed rows throughout one fixed positive-width guard | 1 | PrimarySAME25miss; narrower22-row regional11/32 implication verified |
| [H-306](packing/campaign/hypotheses/H-306-coverage-y-prefilter.md) | unresolved | Exact closed-Y coverage event prefilter | 1 | Six full parity replays; eight-phase campaign INCOMPLETE after RSS guard timeout; no gain verdict |
| [H-307](packing/campaign/hypotheses/H-307-strict-core-regional-transfer.md) | confirmed | Fixed owned-core transfer to a positive-width guard | 1 | Freshuniform Q0 proof:64quadratics/all992; SAME25 regional at h2^-23 |
| [H-308](packing/campaign/hypotheses/H-308-one-round-direct-regional-propagation.md) | refuted | One-round regional ownership recovery and collective propagation | 1 | Complete wider operator miss; zero additional union loss;73.193s fresh-matched |
| [H-309](packing/campaign/hypotheses/H-309-one-round-fixed-core-regional-propagation.md) | refuted | One-round uniform-core tinyguard sensitivity | 1 | Complete tiny operator miss; zero additional union loss;107.680s fresh-matched |
| [H-310](packing/campaign/hypotheses/H-310-two-child-collective-propagation.md) | confirmed | Two closed regional collective cases with survivor union | 1 | Accepted owner6 additional15/32 parameter loss; both cases open; no guard exclusion |
| [H-311](packing/campaign/hypotheses/H-311-normalized-contact-rank-filter.md) | refuted | Complete95-state normalized contact rank filter | 1 | All95 survive with checked35-clone sets; no ordinary exclusions or census admission |
| [H-312](packing/campaign/hypotheses/H-312-n11-envelope-windows.md) | refuted | Whole-square n11 envelopes in576 closed windows | 1 | Complete95 method miss; maxima6/7, no ordinary exclusion |
| [H-313](packing/campaign/hypotheses/H-313-case-preserving-owned-propagation.md) | refuted | One recovery and collective pass per accepted closed case | 1 | Complete combined miss; verified lower-x owner6 secondary1/64 shrink; both cases open |
| [H-314](packing/campaign/hypotheses/H-314-n11-envelope-representation.md) | unresolved | Wall-coupled upper and optimistic lower whole-cell envelopes | 1 | Incomplete at wall ceiling; no certificate or architecture verdict |
| [H-315](packing/campaign/hypotheses/H-315-owned-core-guarded-clause.md) | confirmed | Same-core exact guarded clauses and endpoint disjointness | 1 | Fresh source-defined clearance checks pass; historical sign error retained explicitly |
| [H-316](packing/campaign/hypotheses/H-316-n11-corner-cardinality.md) | refuted | Correlated four-corner n11 cardinality | 1 | Complete method miss: all95 survive;216 classifications; no ordinary obstruction |
| [H-317](packing/campaign/hypotheses/H-317-subpattern-relevance.md) | confirmed | SciPy-free joint-certificate candidate relevance | 1 | Complete fresh-matched metadata projection: C1 14 orbits/104 states, C2 13/84, overlap 6/40, union 21/148; both zero in the 95-orbit distance-two tail. Potential coverage is not admission |
| [H-318](packing/campaign/hypotheses/H-318-bb-header-preflight.md) | confirmed | Original-cell joint-certificate header preflight | 1 | Both compact headers pass; 4.170 s wall, no FULL tree verification or admission |
| [H-319](packing/campaign/hypotheses/H-319-c2-full-replay.md) | unresolved | Unsampled C2 joint-certificate replay | 1 | Acquisition complete; FULL interrupted by the sampled-RSS query guard after 480.468 s; no FULL verdict or admission |
| [H-320](packing/campaign/hypotheses/H-320-saved-pose-incircles.md) | refuted | Saved-pose incircle discriminator | 1 | All 95 fixed saved poses fail an exact incircle-distance test; no whole-cell exclusion |
| [H-321](packing/campaign/hypotheses/H-321-incircle-projection-redundancy.md) | confirmed | Whole-cell incircle projection redundancy | 1 | Exact P8 diagnostic detects 102 proper pair constraints; no ordinary exclusion or LP result |
| [H-322](packing/campaign/hypotheses/H-322-incircle-disk-projection.md) | confirmed | Exact incircle-disk projection | 1 | Exact disk diagnostic detects 114 proper pair constraints and zero ordinary-impossible pairs |
| [H-323](packing/campaign/hypotheses/H-323-shared-centre-endpoint-control.md) | unresolved | Exact rational endpoint calibration under the originally registered r3 action | 1 | exp315 refused wrong canonical mask before E/D/H; fresh unstarted; prospective f1 correction only |
| [H-324](packing/campaign/hypotheses/H-324-shared-centre-explicit-f1-control.md) | confirmed | Exact endpoint relaxation calibration under separately registered explicit-f1 | 1 | exp316 fresh verification:17cells136pairs810rows34coordinates; no first8 or bound movement |
| [H-325](packing/campaign/hypotheses/H-325-n17-endpoint-state-cap-scan.md) | open | The endpoint’s own occupancy state is excluded at a cap one hundredth below $S^\ast$ | 0 | — |
| [H-326](packing/campaign/hypotheses/H-326-n17-cap-ladder-lower-bound.md) | blocked | $s(17) > S^\ast - 1/100$ by exclusion of every residue orbit at a centred cap | 0 | — |
| [H-327](packing/campaign/hypotheses/H-327-n17-hard-tail-decomposability.md) | open | Most distance-2 residue orbits contain an infeasible sub-pattern of arity at most ten | 0 | — |
| [H-328](packing/campaign/hypotheses/H-328-n17-centre-only-relaxations-are-blind.md) | blocked | Centre-only relaxations exclude no distance-2 orbit; the first-eight LP’s eight survivors are known from the W2 review, pending registration | 0 | — |
| [H-329](packing/campaign/hypotheses/H-329-n17-feature-forced-lp-terminal-certificate.md) | blocked | An exact dual-sheet patch certificate proves the widened projection theorem over the feature-forced angle box | 0 | — |
| [H-330](packing/campaign/hypotheses/H-330-n17-no-mans-land-map.md) | blocked | The gap between exclusion reach and the terminal radius is confined to two directions | 0 | — |
| [H-331](packing/campaign/hypotheses/H-331-n17-b2-branching-on-the-hard-tail.md) | blocked | Learned-weight angle splits bring branch and bound to the hard tail | 0 | — |
| [H-332](packing/campaign/hypotheses/H-332-n17-contributor-admission-throughput.md) | open | The four fully reported contributor certificates replay and admit within bounded resources | 0 | — |
| [H-333](packing/campaign/hypotheses/H-333-n17-lean-hand-lemmas.md) | open question | Which hand lemmas of the n17 proof formalise in Lean within a day each | 0 | — |
| [H-334](packing/campaign/hypotheses/H-334-n17-composition-checker.md) | blocked | A composition checker derives the residue and the theorem from the receipts and refuses every mutant | 0 | — |
| [H-335](packing/campaign/hypotheses/H-335-n17-two-verifier-parity.md) | open | The Rust and Python kernel verifiers agree on every admitted entry and refuse every mutant | 0 | — |
| [H-336](packing/campaign/hypotheses/H-336-n17-fresh-clone-replay.md) | open | Every admitted certificate is hosted and one of each kind replays from a fresh clone | 0 | — |
| [H-337](packing/campaign/hypotheses/H-337-n11-capture-positive-control.md) | open | The repaired n17 capture producer reproduces n11’s contraction from the cells | 0 | — |
| [H-338](packing/campaign/hypotheses/H-338-n17-state-conditioned-charge.md) | open question | Does a charge specialised to one occupancy state exclude it below $S^\ast$ | 0 | — |
| [H-339](packing/campaign/hypotheses/H-339-n17-feature-flip-atlas.md) | blocked | A small feature-flip atlas doubles the terminal region’s radius | 0 | — |
| [H-340](packing/campaign/hypotheses/H-340-n17-per-coordinate-radius-composition.md) | open | The composed local theorem holds with every coordinate at least $1/1216$ | 0 | — |
| [H-341](packing/campaign/hypotheses/H-341-n17-issue-472-kernel-admission.md) | confirmed | Issue 472’s twelve kernel certificates replay in full under a listed verifier with Rust parity and admit | 1 | exp-317 accepted: 12 of 12 full PASS at `3213d651b` with Rust parity, hosted on the ledger’s release; 72 admissions leave 3,636 orbits / 28,528 states, distance-2 at 94 / 736 |
| [H-342](packing/campaign/hypotheses/H-342-n17-kernel-conversion-of-bb-rows.md) | open | The kernel producer closes most issue-413 rows with wall cells that only branch and bound has reached | 0 | — |
| [H-343](packing/campaign/hypotheses/H-343-n17-hard-tail-adaptive-measurement.md) | open | At least half of the distance-2 residue orbits close under the adaptive-row kernel | 0 | — |
| [H-344](packing/campaign/hypotheses/H-344-n17-half-cell-branch-predicates.md) | blocked | Closed half-cell branch predicates close the consistency-limited stalls | 0 | — |
| [H-345](packing/campaign/hypotheses/H-345-n17-cell-seeded-twenty-round-capture.md) | open | Twenty rounds of the repaired capture producer from the family’s cells move something | 0 | — |
| [H-346](packing/campaign/hypotheses/H-346-n17-angle-bb-knuth-estimate.md) | blocked | An angle branch and bound with retained affine LP models prices the outer capture bridge | 0 | — |
| [H-347](packing/campaign/hypotheses/H-347-n17-exact-conversion-allowances.md) | blocked | The capture-to-local conversion allowances are exact and small | 0 | — |
| [H-348](packing/campaign/hypotheses/H-348-n17-second-local-theorem-checker.md) | blocked | A second, LP-free checker reproduces the local theorem’s certificates and refuses mutants | 0 | — |
| [H-349](packing/campaign/hypotheses/H-349-n17-flagged-class-kernel-closure.md) | open | The kernel closes most of the flagged selector classes on no contributor roster | 0 | — |

### Confirmed

**[H-019](packing/campaign/hypotheses/H-019-angle-optimum-is-a-kink.md)—Trump’s tested
shared- tilt slice is non-smooth at the published optimum.** Registered by the runner of
`exp-006` *before* recording that round, because the round measured something `H-002`
did not predict; confirmed by
[exp-010](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-010-angle-kink-n11.md).
Elaborated in [The Corner](#the-corner-and-the-method-it-forced) above.
It is the campaign’s first confirmed claim, and the one that changed a method.

### Refuted, and what each refutation bought

**[H-016](packing/campaign/hypotheses/H-016-stock-annealer-reaches-standing-best.md).**
The null: a serious budget on a general-purpose annealer finds the best known packing.
Within $10^{-4}$ only at $n = 12$. The refutation is not the interesting part—the two
failures were different in kind.
At $n = 10$ later cell polishing showed the candidate had the record’s declared
structure and stopped $4.19 \times 10^{-4}$ short (**polish**); at $n = 11$ it remained
$3.73 \times 10^{-2}$ above Trump and no terminal-component relation was measured.
That operational distinction set the next four rounds without proving a topological one.

**[H-002](packing/campaign/hypotheses/H-002-lp-in-cell-polish.md).** Claimed that
alternating LP solves with local angle moves refines *any* annealer output to the
analytic value. Refuted as stated, and the cell-level split is the result:

| Cell | Round | Outcome |
| --- | --- | --- |
| $n = 5$ | [exp-007](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-007-quench-bracket-n5.md) | **accepted**—`2.22e-15`, machine precision |
| $n = 10$ | [exp-008](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-008-quench-bracket-n10.md) | **accepted**—`1.33e-15`, twelve orders of improvement |
| $n = 11$ | [exp-009](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-009-quench-bracket-n11.md) | **rejected**—`6.29e-02`; tested starts remain far from Trump after the local procedure |
| all three | [exp-006](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-006-lp-quench-n5-n10-n11.md) | **rejected**—the original free-angle descent, 1.1–1.3× everywhere |

The word that failed is *any*. The quench is a **polisher, not a rescue**: it makes the
declared cell optimum reproducible to solver precision, which is an input to the census
and atlas, and it does not lift the burden of finding a competitive region off the
proposer.

**[H-018](packing/campaign/hypotheses/H-018-basin-entry.md).** Predicted an
$\varepsilon$ at which the return rate collapses, which would be the basin’s radius.
Observed rate at the registered $\varepsilon = 10^{-3}$: 0 of 40 in every arm.
The residual scaled approximately linearly with $\varepsilon$ under the tested finite
schedules and decreased with more effort.
That diagnoses incomplete convergence of this refiner; it does not prove an attracting
basin through $\varepsilon = 10^{-1}$, distinguish an isolated endpoint from a terminal
family, or establish component membership for the perturbed trajectories.

### Blocked, and on what

The priority-1 agenda has two independent bottlenecks.
The basin lane is blocked on the measurement system around the quench:
terminal-component identity, endpoint classification, event provenance, coverage
estimation, independent validity, and a named proposer regime.
The proof lane now has both halves of its calibration: exp-016 falsifies Stromquist’s
printed certificate, while exp-017 certifies a complete source-distinct repair.
The same two-sided falsifier/certificate architecture can now target a new lower bound
at $n=12$.

- **[H-011](packing/campaign/hypotheses/H-011-small-n-census.md)** (census at
  $n \le 10$) needs H-021’s classification evidence, event records, and a coverage
  estimator.
- **[H-012](packing/campaign/hypotheses/H-012-record-basins-are-rare.md)** (the premise
  the cartography programme rests on) needs H-011’s machinery plus an explicit $n=11$
  sampling cell. Kill: record-basin probability within ~10× of the modal basin’s, in
  which case the cartography program stands down and the campaign reverts to throughput.
  **Still untested**, which is the largest open question about the strategy.
- **[H-001](packing/campaign/hypotheses/H-001-angle-class-reduction.md)** (angle
  classes) now has a strong prior from `exp-006` but remains unmeasured as a *search*
  claim: the class-constrained arm assumed the answer’s own structure, so it shows the
  angle search method decides the outcome, not that an unguided method would find that
  structure.
- **[H-010](packing/campaign/hypotheses/H-010-stromquist-triple.md)** (Stromquist
  calibration) is terminally refuted by exp-016. An exact strict box avoids every
  printed Figure 14 point, so the five-node conjunction fails at its fourth node.
  The result rejects the published proof as printed, not the numerical lower bound.
- **[H-041](packing/campaign/hypotheses/H-041-repaired-stromquist-point-set.md)** (proof
  repair) is confirmed by exp-017 after moving only `G.x` from `.8` to `.79`. The
  complete exact repair proves the same lower bound with 26 repaired Figure 14 faces and
  thirteen passing mutations; it does not make the published proof correct as printed.

**[H-017](packing/campaign/hypotheses/H-017-budget-scaling.md)** (100× budget) stays
open and demoted behind a short response curve.
It is operationally shaped, and D-044 — the boundary that made it inadmissible
unattended — is repaired against the producer and independently reviewed.
D-044 stands `contained` rather than fixed: the review of 2026-09-03 returned
BOUNDED-CAVEAT, and one clause of the defect’s source finding plus three residuals on
the same archive boundary are named in the record and not closed.
No live round has passed through the repaired boundary, so admitting it unattended is
still a review decision rather than a settled one.

`D-460` is the other entry standing `contained`, and it is a contract gap rather than a
finding: agenda-022’s `BC-206` declared `purpose: research` with no hypothesis, and the
experiment contract requires at least one, so a cell could be drafted, budgeted,
dispatched and completed before anything noticed its output had nowhere to go.
Its hundred minutes and thirteen run blocks are retained as nine covering-value rows and
a run register — the more accurate description, since nothing was pre-registered and so
nothing was tested — but the ledger’s round count and effort attribution do not see
them. The check that would refuse the shape at draft time, rather than at the experiment
record, is named in the entry and not built.

`D-467` stands `outstanding`, and it is the one entry here that no check inside this
repository can close.
Two branches allocated `D-455`, `D-456` and `D-457` to six different defects while both
were open, and the collision repeated one level down at `D-458` when the second branch
merged. `conventions.md` already carries the rule — the later branch takes the next free
ids and moves its references in the same change — which is what was done, twice, and
each renumbered entry says so in its own text rather than only in a commit message.
What is missing is detection: the schema enforces uniqueness *within a file*, which is
exactly the property that still holds on both sides of a collision, so seeing one
requires comparing against the merge base.
That is a merge-time check and it is not built (`think-8bcl`).

The [idea board](packing/campaign/ideas.md) carries the full registered portfolio
alongside raw ideas and dead ends.
The registry artifact, not the review’s historical prose or this summary, owns each
current criterion and kill rule.

The mutable size-by-size run order lives in the
[basin-map confidence ladder](packing/campaign/agendas/agenda-001-basin-confidence-ladder.md),
not in this status document.
It labels every cell as tool validation, measurement validation, or genuine research.
The event-retention controls through $n = 8$ and the bounded $n = 9$ performance cell
are complete. The random-start size ladder stops there.
BC-008’s source-bound $n = 10$ seeded-pose entry point now passes replay and a bounded
run-path smoke test.
Exp-031 completes its four-perturbation known-answer experiment at 4/4 converged,
independently valid, and admissible.
Exp-032 completes BC-009: exact $n = 3$ and $n = 4$ component controls pass while all 16
retained f64 observations remain unresolved.
Exp-033 completes the first bounded BC-010 $n = 5$ connectivity slice: the equal-side
pair shares one exact fixed-angle optimal face.
Exp-034 embeds that face in an exact two-parameter angle-and-slide sheet, but complete
stationary identity and the unequal-side rows remain open.
Exp-035 derives the complete active first-order systems at both endpoints and one
interior point and finds an exact direction outside that sheet in every owner branch;
exp-036 excludes that displayed direction from the true Bouligand tangent cone by exact
second-order inequalities in both owner branches.
Exp-038 completes the first-order inventory with identical owner-branch
V-representations, eight endpoint quotient rays, six interior quotient rays, and both
derived face vectors.
Transverse and mixed nonlinear realization remains open.

## Sessions Conducted

An experiment records what was measured about square packing.
A session records what an agent did for a stretch of hours, and until recently it
recorded that without recording what the stretch cost: phases and outcomes were in one
file while harness measurements were elsewhere, and nothing joined them.
[`session-close-report.yaml`](packing/campaign/session-close-report.yaml) is that join,
one validated entry per session, written by `devtools.close_session --render` from the
session records and the rollups rather than from anybody’s recollection, and
drift-checked in `packing-validate --records`. The tables below are its reader-facing
view.

Two numbers here are easy to get wrong in the same direction, so both are stated.
**A session’s cost is not a share of a log, and the campaign’s cost is not a sum of
sessions.** Several sessions can run inside one harness log, each legitimately declaring
the whole of it; charging it to each of them read as 117.9 hours for a campaign that had
spent 43.7, so every total is taken over distinct rollups and the shared log gets its
own row rather than a footnote.
And a receipt exists on disk whether or not a session claims it, so the ones nobody
claims are counted rather than dropped — the gap between those two rows is coverage, not
rounding. Claude’s branch-aware log totals and Codex’s declared task-tree intervals stay
in separate tables: their units differ, and the same work can appear in both.

<!-- BEGIN GENERATED: session-close-report (devtools.close_session) -->

| Rollups | count | turns | tool calls | errors | one-off code | wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| claimed by a session | 297 | 76,355 | 42,099 | 885 | 6,096 | 646.8 h |
| claimed by none | 205 | 60,906 | 34,967 | 1,212 | 3,203 | 311.81 h |
| **measured** | **502** | **137,261** | **77,066** | **2,097** | **9,299** | **958.61 h** |

| Session | Phases | Rollups | Turns | Tool calls | Errors | Wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [session-045](packing/campaign/agent-sessions/session-045-agenda008-queue-and-identity.md) | 23 | 16 | 1,248 | 765 | 11 | 4.03 h |
| [session-046](packing/campaign/agent-sessions/session-046-gobel-family-constructions.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-047](packing/campaign/agent-sessions/session-047-assurance-structure-and-what-is-ours.md) | 6 | 14 | 1,230 | 841 | 18 | 2.56 h |
| [session-048](packing/campaign/agent-sessions/session-048-what-every-session-cost.md) | 3 | 0 | 0 | 0 | 0 | 0 h |
| [session-049](packing/campaign/agent-sessions/session-049-reassess-and-first-sequenced-slice.md) | 5 | 4 | 615 | 364 | 4 | 1.22 h |
| [session-050](packing/campaign/agent-sessions/session-050-exp045-audit-and-acceptance.md) | 3 | 0 | 0 | 0 | 0 | 0 h |
| [session-051](packing/campaign/agent-sessions/session-051-block2-reprice-and-lp-gate.md) | 2 | 1 | 38 | 28 | 0 | 0.05 h |
| [session-052](packing/campaign/agent-sessions/session-052-midrun-checkpoint.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-053](packing/campaign/agent-sessions/session-053-block3-bentz-machine-check.md) | 2 | 1 | 25 | 15 | 0 | 0.16 h |
| [session-054](packing/campaign/agent-sessions/session-054-block1-certifier-and-falsifier.md) | 2 | 2 | 88 | 64 | 0 | 0.13 h |
| [session-055](packing/campaign/agent-sessions/session-055-block4-h044-verdict.md) | 1 | 1 | 93 | 56 | 0 | 0.16 h |
| [session-056](packing/campaign/agent-sessions/session-056-block5-bentz13-figure2.md) | 2 | 0 | 0 | 0 | 0 | 0 h |
| [session-057](packing/campaign/agent-sessions/session-057-block6-green-sizes.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-058](packing/campaign/agent-sessions/session-058-block7-m8-sizing.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-059](packing/campaign/agent-sessions/session-059-block8-tau-star-pilot.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-060](packing/campaign/agent-sessions/session-060-verification-review.md) | 3 | 0 | 0 | 0 | 0 | 0 h |
| [session-061](packing/campaign/agent-sessions/session-061-epistemics-codification.md) | 2 | 0 | 0 | 0 | 0 | 0 h |
| [session-076](packing/campaign/agent-sessions/session-076-agenda014-first-wave-closeout-and-review.md) | 5 | 6 | 355 | 212 | 1 | 0.5 h |
| [session-077](packing/campaign/agent-sessions/session-077-agenda014-closeout-and-ten-hour-successor.md) | 3 | 3 | 148 | 97 | 0 | 0.22 h |
| [session-079](packing/campaign/agent-sessions/session-079-bc137-n17-sequential-larger-prefix.md) | 3 | 1 | 78 | 46 | 0 | 0.23 h |
| [session-080](packing/campaign/agent-sessions/session-080-bc138-n68-side-semantics-binding.md) | 4 | 1 | 115 | 77 | 1 | 0.28 h |
| [session-081](packing/campaign/agent-sessions/session-081-bc140-target-blind-guard-repairs.md) | 4 | 1 | 87 | 49 | 0 | 0.24 h |
| [session-083](packing/campaign/agent-sessions/session-083-agenda016-ten-hour-coordinator.md) | 3 | 34 | 5,397 | 3,090 | 43 | 15.16 h |
| [session-084](packing/campaign/agent-sessions/session-084-bc148-n17-fresh-successor-completion.md) | 3 | 1 | 329 | 166 | 0 | 2.74 h |
| [session-085](packing/campaign/agent-sessions/session-085-agenda017-continuation-and-efficiency-block.md) | 4 | 23 | 3,244 | 1,801 | 45 | 22.09 h |
| [session-086](packing/campaign/agent-sessions/session-086-agenda021-overnight-pass.md) | 2 | 0 | 0 | 0 | 0 | 0 h |
| [session-087](packing/campaign/agent-sessions/session-087-agenda022-continuation.md) | 2 | 0 | 0 | 0 | 0 | 0 h |
| [session-100](packing/campaign/agent-sessions/session-100-duality-kill-tests-and-unit-value.md) | 1 | 1 | 342 | 113 | 6 | 1.78 h |
| [session-101](packing/campaign/agent-sessions/session-101-corner-skeleton-ownership.md) | 2 | 1 | 273 | 137 | 7 | 1.64 h |
| [session-102](packing/campaign/agent-sessions/session-102-angle-band-theorems-at-q.md) | 2 | 1 | 310 | 106 | 2 | 1.52 h |
| [session-103](packing/campaign/agent-sessions/session-103-plateau-artefact-at-3-82.md) | 1 | 1 | 164 | 63 | 0 | 0.94 h |
| [session-104](packing/campaign/agent-sessions/session-104-ownership-set-at-q.md) | 3 | 1 | 238 | 83 | 1 | 1.38 h |
| [session-107](packing/campaign/agent-sessions/session-107-first-wave-selection.md) | 2 | 1 | 202 | 82 | 0 | 0.58 h |
| [session-108](packing/campaign/agent-sessions/session-108-anchors-at-q.md) | 1 | 1 | 128 | 52 | 0 | 0.57 h |
| [session-109](packing/campaign/agent-sessions/session-109-corner-class-at-q.md) | 1 | 1 | 156 | 67 | 0 | 0.53 h |
| [session-125](packing/campaign/agent-sessions/session-125-past-the-point-atom-ceiling.md) | 4 | 1 | 1,721 | 695 | 16 | 17.59 h |
| [session-127](packing/campaign/agent-sessions/session-127-weighted-five-site-atom-admission.md) | 2 | 5 | 434 | 269 | 5 | 0.54 h |
| [session-143](packing/campaign/agent-sessions/session-143-lower-bound-math-review.md) | 2 | 8 | 772 | 463 | 11 | 2.43 h |
| [session-144](packing/campaign/agent-sessions/session-144-overnight-chunk-1.md) | 1 | 6 | 675 | 392 | 9 | 4.03 h |
| [session-145](packing/campaign/agent-sessions/session-145-overnight-chunk-2.md) | 1 | 4 | 649 | 391 | 6 | 1.54 h |
| [session-146](packing/campaign/agent-sessions/session-146-overnight-chunk-3.md) | 1 | 3 | 283 | 174 | 4 | 0.62 h |
| [session-147](packing/campaign/agent-sessions/session-147-overnight-chunk-4.md) | 1 | 0 | 0 | 0 | 0 | 0 h |
| [session-148](packing/campaign/agent-sessions/session-148-overnight-chunk-5.md) | 1 | 9 | 524 | 296 | 11 | 2.35 h |
| [session-149](packing/campaign/agent-sessions/session-149-n17-external-intake.md) | 3 | 1 | 370 | 185 | 2 | 18.66 h |
| [session-150](packing/campaign/agent-sessions/session-150-n17-consolidation-and-correctness.md) | 4 | 15 | 3,783 | 2,015 | 37 | 17.66 h |
| [session-151](packing/campaign/agent-sessions/session-151-low-n-review-and-first-party-n17.md) | 4 | 12 | 2,714 | 1,602 | 27 | 8.51 h |
| [session-156](packing/campaign/agent-sessions/session-156-w3-overnight-n11-settlement.md) | 5 | 16 | 2,013 | 1,168 | 20 | 11.43 h |
| [session-157](packing/campaign/agent-sessions/session-157-n11-rung0-overnight-cpu.md) | 2 | 0 | 0 | 0 | 0 | 0 h |
| [session-158](packing/campaign/agent-sessions/session-158-n11-rung0-lock-in-and-rung1-pilot.md) | 1 | 5 | 646 | 379 | 3 | 1.89 h |
| [session-159](packing/campaign/agent-sessions/session-159-n17-guzhou-r052-intake.md) | 2 | 6 | 844 | 484 | 10 | 2.34 h |
| [session-160](packing/campaign/agent-sessions/session-160-n17-4640020-evand-wand125-intake.md) | 3 | 28 | 5,648 | 3,354 | 161 | 42.62 h |
| [session-161](packing/campaign/agent-sessions/session-161-wand125-update-and-sept-28-intake.md) | 2 | 10 | 2,617 | 1,468 | 27 | 11.09 h |
| [session-166](packing/campaign/agent-sessions/session-166-n17-route-after-pr265.md) | 2 | 4 | 515 | 342 | 8 | 5.02 h |
| [session-167](packing/campaign/agent-sessions/session-167-n17-parallel-lanes-after-route-review.md) | 2 | 18 | 1,975 | 1,067 | 17 | 12.68 h |
| [session-168](packing/campaign/agent-sessions/session-168-known-best-families-and-shading.md) | 9 | 15 | 3,978 | 2,229 | 20 | 13.73 h |
| [session-169](packing/campaign/agent-sessions/session-169-retained-result-layout.md) | 2 | 5 | 2,749 | 1,627 | 56 | 14.91 h |
| *shared by 56 sessions* | — | 9 | 28,542 | 15,125 | 296 | 398.45 h |

| Codex interval receipt | declaring sessions | model responses | agent time | active union | wall window | live lower bound |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `codex-session-170.yaml` | session-170 | 85 | 0.76 h | 0.67 h | 0.67 h | yes |
| `codex-session-171.yaml` | session-171 | 204 | 1.85 h | 0.98 h | 0.98 h | yes |
| `codex-session-172.yaml` | session-172 | 52 | 0.56 h | 0.28 h | 0.28 h | yes |
| `codex-session-173.yaml` | session-173 | 46 | 0.52 h | 0.26 h | 0.26 h | yes |
| `codex-session-174.yaml` | session-174 | 58 | 0.72 h | 0.36 h | 0.36 h | yes |
| `codex-session-175.yaml` | session-175 | 92 | 0.89 h | 0.45 h | 0.45 h | yes |
| `codex-session-176.yaml` | session-176 | 91 | 0.65 h | 0.32 h | 0.32 h | yes |
| `codex-session-177.yaml` | session-177 | 66 | 0.72 h | 0.36 h | 0.36 h | yes |
| `codex-session-178.yaml` | session-178 | 73 | 0.7 h | 0.35 h | 0.35 h | yes |
| `codex-session-179.yaml` | session-179 | 81 | 0.7 h | 0.35 h | 0.35 h | yes |
| `codex-session-180.yaml` | session-180 | 195 | 1.52 h | 0.99 h | 0.99 h | yes |
| `codex-task-tree-session-062.yaml` | session-062 | 607 | 2.84 h | 1.46 h | 1.46 h | yes |
| `codex-task-tree-session-063.yaml` | session-063 | 441 | 2.08 h | 0.85 h | 0.85 h | yes |
| `codex-task-tree-session-064.yaml` | session-064 | 3,444 | 17.57 h | 9.0 h | 9.0 h | yes |
| `codex-task-tree-session-065.yaml` | session-064, session-065 | 286 | 1.74 h | 1.74 h | 1.99 h | no |
| `codex-task-tree-session-066.yaml` | session-064, session-066 | 106 | 0.64 h | 0.64 h | 1.11 h | no |
| `codex-task-tree-session-067.yaml` | session-064, session-067 | 28 | 0.14 h | 0.14 h | 0.32 h | no |
| `codex-task-tree-session-068.yaml` | session-064, session-068 | 308 | 1.9 h | 1.9 h | 2.67 h | no |
| `codex-task-tree-session-069.yaml` | session-064, session-069 | 190 | 0.8 h | 0.8 h | 1.57 h | no |
| `codex-task-tree-session-070-review.yaml` | session-064, session-070 | 23 | 0.12 h | 0.12 h | 0.42 h | no |
| `codex-task-tree-session-070.yaml` | session-064, session-070 | 114 | 0.52 h | 0.52 h | 2.67 h | no |
| `codex-task-tree-session-071.yaml` | session-071 | 68 | 0.25 h | 0.25 h | 0.25 h | yes |
| `codex-task-tree-session-072.yaml` | session-072 | 1,467 | 8.64 h | 3.65 h | 3.65 h | yes |
| `codex-task-tree-session-073.yaml` | session-072, session-073 | 279 | 1.81 h | 1.81 h | 1.81 h | yes |
| `codex-task-tree-session-074.yaml` | session-072, session-074 | 272 | 1.58 h | 1.58 h | 1.9 h | yes |
| `codex-task-tree-session-075.yaml` | session-072, session-075 | 212 | 1.41 h | 1.41 h | 1.75 h | no |
| `codex-task-tree-session-078.yaml` | session-078, session-082 | 2,401 | 13.41 h | 9.45 h | 10.0 h | yes |
| `codex-task-tree-session-088.yaml` | session-088 | 661 | 3.21 h | 1.43 h | 1.43 h | yes |
| `codex-task-tree-session-089.yaml` | session-089 | 1,185 | 10.21 h | 3.13 h | 3.13 h | yes |
| `codex-task-tree-session-090.yaml` | session-090 | 1,341 | 9.8 h | 3.94 h | 3.95 h | yes |
| `codex-task-tree-session-091.yaml` | session-091 | 553 | 5.05 h | 1.93 h | 1.93 h | yes |
| `codex-task-tree-session-092.yaml` | session-092 | 1,723 | 19.06 h | 7.77 h | 9.72 h | yes |
| `codex-task-tree-session-093.yaml` | session-093 | 673 | 6.07 h | 1.99 h | 1.99 h | yes |
| `codex-task-tree-session-094.yaml` | session-094 | 562 | 4.53 h | 1.82 h | 1.82 h | yes |
| `codex-task-tree-session-095.yaml` | session-095 | 476 | 4.08 h | 1.69 h | 1.69 h | yes |
| `codex-task-tree-session-096.yaml` | session-096 | 520 | 3.79 h | 1.4 h | 1.4 h | yes |
| `codex-task-tree-session-097.yaml` | session-097 | 973 | 7.51 h | 3.69 h | 4.3 h | yes |
| `codex-task-tree-session-098.yaml` | session-098 | 590 | 4.33 h | 3.1 h | 3.15 h | yes |
| `codex-task-tree-session-105.yaml` | session-105 | 667 | 3.77 h | 1.92 h | 1.92 h | yes |
| `codex-task-tree-session-106.yaml` | session-106 | 1,467 | 14.71 h | 8.0 h | 8.0 h | yes |
| `codex-task-tree-session-110.yaml` | session-110 | 1,169 | 7.88 h | 2.96 h | 2.96 h | yes |
| `codex-task-tree-session-111.yaml` | session-111 | 2,798 | 20.24 h | 6.22 h | 6.23 h | yes |
| `codex-task-tree-session-112.yaml` | session-112 | 843 | 7.52 h | 3.78 h | 3.91 h | yes |
| `codex-task-tree-session-113.yaml` | session-113 | 973 | 6.99 h | 1.97 h | 1.97 h | yes |
| `codex-task-tree-session-114.yaml` | session-114 | 330 | 2.25 h | 0.81 h | 0.81 h | yes |
| `codex-task-tree-session-115.yaml` | session-115 | 213 | 19.6 h | 6.7 h | 6.7 h | yes |
| `codex-task-tree-session-116.yaml` | session-116 | 304 | 8.45 h | 0.82 h | 0.82 h | yes |
| `codex-task-tree-session-117.yaml` | session-117 | 371 | 2.16 h | 0.75 h | 0.75 h | yes |
| `codex-task-tree-session-118.yaml` | session-118 | 59 | 0.38 h | 0.16 h | 0.16 h | yes |
| `codex-task-tree-session-119.yaml` | session-119 | 86 | 0.51 h | 0.25 h | 0.25 h | yes |
| `codex-task-tree-session-120.yaml` | session-120 | 96 | 0.68 h | 0.2 h | 0.2 h | yes |
| `codex-task-tree-session-121-compatibility-target.yaml` | session-121 | 115 | 0.52 h | 0.21 h | 0.21 h | yes |
| `codex-task-tree-session-121-six-dot.yaml` | session-121 | 180 | 1.1 h | 0.39 h | 0.39 h | yes |
| `codex-task-tree-session-121-source.yaml` | session-121 | 152 | 1.31 h | 0.45 h | 0.45 h | yes |
| `codex-task-tree-session-121-two-core.yaml` | session-121 | 157 | 1.19 h | 0.41 h | 0.41 h | yes |
| `codex-task-tree-session-122-checkpoint.yaml` | session-122 | 179 | 1.26 h | 0.44 h | 0.44 h | yes |
| `codex-task-tree-session-122-direct-target.yaml` | session-122 | 88 | 0.46 h | 0.15 h | 0.15 h | yes |
| `codex-task-tree-session-122-source.yaml` | session-122 | 101 | 0.89 h | 0.29 h | 0.29 h | yes |
| `codex-task-tree-session-123.yaml` | session-123 | 87 | 18.56 h | 6.18 h | 6.18 h | yes |
| `codex-task-tree-session-124-publication.yaml` | session-124 | 154 | 6.97 h | 0.41 h | 0.41 h | yes |
| `codex-task-tree-session-126.yaml` | session-126 | 576 | 4.31 h | 2.39 h | 2.39 h | yes |
| `codex-task-tree-session-131.yaml` | session-131 | 313 | 1.24 h | 0.75 h | 0.75 h | yes |
| `codex-task-tree-session-132.yaml` | session-132 | 274 | 1.03 h | 0.72 h | 0.72 h | yes |
| `codex-task-tree-session-133.yaml` | session-133 | 101 | 0.37 h | 0.2 h | 13.6 h | yes |
| `codex-task-tree-session-134.yaml` | session-134 | 497 | 4.88 h | 1.21 h | 1.21 h | yes |
| `codex-task-tree-session-135.yaml` | session-135 | 437 | 1.53 h | 0.48 h | 0.48 h | yes |
| `codex-task-tree-session-152.yaml` | session-152 | 2,141 | 12.27 h | 4.31 h | 4.31 h | yes |
| `codex-task-tree-session-153-native-closeout.yaml` | session-153 | 191 | 1.04 h | 1.0 h | 2.91 h | yes |
| `codex-task-tree-session-153-native-draft.yaml` | session-153 | 103 | 0.55 h | 0.53 h | 0.53 h | yes |
| `codex-task-tree-session-153-native-finalization.yaml` | session-153 | 150 | 0.87 h | 0.84 h | 0.84 h | yes |
| `codex-task-tree-session-154-takeover.yaml` | session-154 | 72 | 0.49 h | 0.49 h | 0.49 h | yes |
| `codex-task-tree-session-154.yaml` | session-154 | 358 | 3.03 h | 2.95 h | 3.63 h | yes |
| `codex-task-tree-session-155-creative.yaml` | session-155 | 188 | 1.52 h | 1.49 h | 1.72 h | no |
| `codex-task-tree-session-155-integration.yaml` | session-155 | 634 | 3.31 h | 3.2 h | 3.2 h | yes |
| `codex-task-tree-session-187.yaml` | session-187 | 522 | 2.75 h | 1.63 h | 1.63 h | yes |
| `codex-task-tree-session184-through-20261007T165726Z.yaml` | session-184 | 6,609 | 39.2 h | 9.81 h | 9.81 h | yes |
| `codex-task-tree-session185-final-checkpoint.yaml` | session-185 | 2,405 | 14.34 h | 3.78 h | 3.78 h | yes |
| `codex-task-tree-session186-final-checkpoint.yaml` | session-186 | 4,425 | 21.42 h | 5.83 h | 5.83 h | yes |
| `session-142-stack-correctness.yaml` | session-142 | 1,186 | 5.01 h | 2.29 h | 2.3 h | yes |
| `session-162-codex-task-tree.yaml` | session-162 | 434 | 1.57 h | 0.64 h | 0.64 h | yes |
| `session-163-codex-task-tree.yaml` | session-163 | 763 | 4.27 h | 2.53 h | 2.63 h | yes |
| `session-164-codex-task-tree.yaml` | session-164 | 2,423 | 7.51 h | 2.73 h | 2.74 h | yes |
| `session-165-codex-task-tree.yaml` | session-165 | 2,730 | 13.15 h | 3.96 h | 3.96 h | yes |
| `codex-task-tree-pr137-publication-tail.yaml` | unattributed | 610 | 4.39 h | 1.77 h | 1.82 h | yes |
| `codex-task-tree-pr142-publication-tail.yaml` | unattributed | 136 | 0.87 h | 0.41 h | 0.58 h | yes |
| `codex-task-tree-pr410-preparation-checkpoint.yaml` | unattributed | 459 | 2.3 h | 0.63 h | 0.63 h | yes |
| `codex-task-tree-session184-through-100444.yaml` | unattributed | 2,176 | 11.95 h | 2.94 h | 2.94 h | yes |
| `codex-task-tree-session184-through-121500.yaml` | unattributed | 3,620 | 20.64 h | 5.11 h | 5.11 h | yes |
| `codex-task-tree-session184-through-20261007T141342Z.yaml` | unattributed | 4,891 | 28.9 h | 7.09 h | 7.09 h | yes |
| `codex-task-tree-session185-checkpoint.yaml` | unattributed | 1,321 | 9.23 h | 2.44 h | 2.45 h | yes |
| `codex-task-tree-session186-checkpoint0148.yaml` | unattributed | 1,344 | 6.2 h | 1.63 h | 1.63 h | yes |
| `codex-task-tree-session186-checkpoint0535.yaml` | unattributed | 4,128 | 20.28 h | 5.41 h | 5.41 h | yes |

| Coverage | sessions |
| --- | ---: |
| measured | 130 |
| unmeasured | 56 |
| **total** | **186** |

<!-- END GENERATED: session-close-report -->

Unmeasured sessions include live work awaiting a retained receipt and older closed
sessions whose harness logs were not retained.
Missing measurements are not zero cost.
The Claude rollups no session claims are the delegated half of the same period:
sub-agent logs that survived while the session records that would have claimed them
predate the field. Claude backfill needs only a retained log; Codex interval refresh
needs the root task id and the two declared cutoffs.
The relevant generator writes the receipt, and the entry fills in on the next
`close_session --render`.

## Experiments Conducted

There are 246 rounds registered in `series-000`.

They record 2512.1 agent-minutes and 5883.1 wall-minutes.
These totals exclude four historical annealing rounds with unrecorded timing; their wall
and operator costs are unknown, not zero.
Exp129 closed as blocked without invocation and contributes zero scientific elapsed
time; its source-free development and review costs belong to Session097. Exp-114
completed its one target and independent replay.
Reader development costs are recorded separately from those process times.
Exp-056 stopped at its fixed timebox with a 170-row agreeing prefix and no canonical
result; exp-057 stopped before target access; exp-058 stopped on the review it was
waiting for, which arrived and accepted it.
Exp-058 records no agent-minutes, because the lane that produced its mathematics did not
retain its operator time; the agent-minute total above therefore understates what H-060
has cost. Their instruments are `sqsearch` 0.1.0 (the `f64` screening annealer),
`sqpack.quench` (0.1.0 with angle descent and 0.2.0 with class bracketing), the
high-precision Kingbird SVG reconstruction, the exact Trump linearized-cone checker, the
exact small-moduli checker, the exact Stromquist printed-set falsifier, and the exact
repaired-cover certificate, the exact terminal-component known-answer checker, and the
exact $n = 5$ fixed-angle face, angle-sheet, full-angle tangent, and second-order
obstruction checkers, plus the exact branchwise tangent-inventory checker.
Exp-058 alone used no repository instrument: its numbers come from read-only sympy
scripts retained verbatim in its results record, which is why it is not a receipt.

No record-search round has produced verified assurance, so **no result below claims a
new record**. Exp-012 is an exploratory reconstruction of a published record witness;
its six-class determination leaves H-024 unresolved because the source has no formal
feasibility certificate.
Exp-037 separately rejects H-042’s serialization-scoped three-class claim.
Neither round certifies the source geometry or optimality.

![The high-precision Kingbird packing of twenty-nine unit squares.](packing/atlas/rendering/kingbird29-overview.svg)

*The roughly 100-digit retained `n = 29` witness is evaluated at 160 decimal digits of
working precision and passes all 406 pair checks at tolerance `1e-80`. The figure
therefore says “numerically checked,” not “verified,” “exact,” or “proved optimum.”*

### Roll-up

Every figure is lifted from the round’s frontmatter, which is lifted from the JSONL
archive beside it.

| Round | $n$ | Role | H | Instrument | Headline number | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [exp-001](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-001-baseline-sweep.md) | 10, 11, 12 | sweep | H-016 | annealer | gaps $+4.19 \times 10^{-4}$, $+3.73 \times 10^{-2}$, $0$ | rejected |
| [exp-002](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-002-baseline-n10-positive-control.md) | 10 | positive control | H-016 | annealer | $3.7075262001$, gap $+4.194 \times 10^{-4}$ | rejected |
| [exp-003](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-003-baseline-n11-target.md) | 11 | target | H-016 | annealer | $3.9144165418$, gap $+3.733 \times 10^{-2}$ | rejected |
| [exp-004](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-004-baseline-n12-negative-control.md) | 12 | open-case calibration | H-016 | annealer | exactly $4.0$, all five seeds | accepted |
| [exp-005](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-005-basin-entry-n11.md) | 11 | target | H-018 | annealer | 0/40 returns; `max_dev ≈ 11·ε`, no threshold | rejected |
| [exp-006](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-006-lp-quench-n5-n10-n11.md) | 5, 10, 11 | sweep | H-002 | quench 0.1.0 | 1.1–1.3× only; single cell $4.441 \times 10^{-16}$ | rejected |
| [exp-007](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-007-quench-bracket-n5.md) | 5 | positive control | H-002 | quench 0.2.0 | $3.19 \times 10^{-8} \to 2.2204 \times 10^{-15}$ | **accepted** |
| [exp-008](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-008-quench-bracket-n10.md) | 10 | positive control | H-002 | quench 0.2.0 | $4.507 \times 10^{-3} \to 1.3323 \times 10^{-15}$ | **accepted** |
| [exp-009](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-009-quench-bracket-n11.md) | 11 | target | H-002 | quench 0.2.0 | $6.999 \times 10^{-2} \to 6.2894 \times 10^{-2}$ | rejected |
| [exp-010](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-010-angle-kink-n11.md) | 11 | target | H-019 | quench 0.2.0 | slopes $0.1747$ / $0.3841$, ratio $2.198$ | **accepted** |
| [exp-011](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-011-h-020-n17.md) | 17 | mechanism-matched | H-020 | annealer | reported $5.0$ on all five binary64 search seeds, gap $+3.245 \times 10^{-1}$ | rejected |
| [exp-012](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-012-h-024-n29-angle-classes.md) | 29 | target | H-024 | SVG reconstruction + SAT | six classes numerically; formal prerequisite missing | **unresolved** |
| [exp-013](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-013-h-026-trump-tangent.md) | 11 | target | H-026 | exact branchwise linearization | 128/128 exact zero-cone certificates | **accepted** |
| [exp-014](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-014-h-032-n3-optimal-moduli.md) | 3 | positive control | H-032 | exact configuration space | two labelled circles → one quotient interval | **accepted** |
| [exp-015](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-015-h-032-n4-optimal-moduli.md) | 4 | positive control | H-032 | exact configuration space | 24 labelled points → one quotient point | **accepted** |
| [exp-016](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-016-h-010-stromquist-printed-figure14.md) | 11 | proof calibration | H-010 | exact source-bound falsifier | strict side $1.0001$ box avoids all 12 printed points | **rejected** |
| [exp-017](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-017-h-041-stromquist-repaired-figure14.md) | 11 | proof calibration | H-041 | exact repaired cover | 26-face cover; complete five-node certificate | **accepted** |
| [exp-018](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-018-h-021-n3-basin-event-calibration.md) | 3 | positive control | H-021 | full-pose event replay | 4 valid; 3 producer-converged; 0 admissible | **blocked** |
| [exp-019](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-019-h-021-n4-basin-event-calibration.md) | 4 | positive control | H-021 | full-pose event replay | 4 valid; 2 producer-converged; 0 admissible | **blocked** |
| [exp-020](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-020-h-021-n5-basin-event-calibration.md) | 5 | positive control | H-021 | full-pose event replay | 4 valid; 4 producer-converged; 0 admissible | **blocked** |
| [exp-021](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-021-h-021-n3-basin-event-v3.md) | 3 | positive control | H-021 | BasinEvent/v3 semantic replay | 1 valid; 2,037/2,037 fixed-point evaluations settled; 1 admissible | **baseline** |
| [exp-022](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-022-h-021-n3-basin-event-v3-completion.md) | 3 | positive control | H-021 | BasinEvent/v3 semantic replay | 3 valid; 8,364/8,364 evaluations settled; 3 admissible | **baseline** |
| [exp-023](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-023-h-021-n4-basin-event-v3.md) | 4 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 valid; 3 converged/admissible; one typed unsettled stop | **baseline** |
| [exp-024](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-024-h-021-n4-basin-event-v3-repair.md) | 4 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 valid; 14,301/14,301 evaluations settled; 4 admissible at side 2 | **baseline** |
| [exp-025](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-025-h-021-n5-basin-event-v3.md) | 5 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 valid; 14,219/14,219 evaluations settled; 4 admissible | **baseline** |
| [exp-026](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-026-h-021-n6-basin-event-v3.md) | 6 | positive control | H-021 | BasinEvent/v3 semantic replay | 3 valid/admissible retained; seed 3 crashes before retention | **blocked** |
| [exp-027](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-027-h-021-n6-basin-event-v3-retention.md) | 6 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 retained/valid; 3 admissible; one typed time-budget stop | **baseline** |
| [exp-028](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-028-h-021-n7-basin-event-v3.md) | 7 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 retained/valid; 1 admissible; three typed time-budget stops | **baseline** |
| [exp-029](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-029-h-021-n8-basin-event-v3.md) | 8 | positive control | H-021 | BasinEvent/v3 semantic replay | 4 retained/valid; 1 admissible; one typed unsettled stop and two time-budget stops | **baseline** |
| [exp-030](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-030-h-021-n9-basin-event-v3.md) | 9 | positive control | H-021 | BasinEvent/v3 semantic replay | 1 retained/valid typed time-budget stop; full command 21.36 s | **baseline** |
| [exp-031](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-031-h-002-n10-source-return.md) | 10 | positive control | H-002 | source-bound BasinEvent/v3 replay | 4/4 admissible; max proved-side error $2.221 \times 10^{-15}$ | **baseline** |
| [exp-032](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-032-h-021-terminal-component-controls.md) | 3 | positive control | H-021 | exact component-policy replay | one n=3 interval; one n=4 point; 7/7 false policies rejected | **baseline** |
| [exp-033](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-033-h-023-n5-equal-side-face.md) | 5 | target | H-023 | exact fixed-angle face test | one segment; nullities `0/1/0`; five controls pass | **accepted** |
| [exp-034](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-034-h-023-n5-angle-sheet.md) | 5 | target | H-023 | exact angle-and-slide sheet | dimension at least two; four fixtures and four controls pass | **accepted** |
| [exp-035](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-035-h-023-n5-tangent-cones.md) | 5 | target | H-023 | exact full-angle active systems | non-sheet direction at A/interior/B; six controls pass | **accepted** |
| [exp-036](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-036-h-023-n5-second-order-obstruction.md) | 5 | target | H-023 | exact second-order branch obstruction | displayed direction excluded at A/interior/B; six controls pass | **accepted** |
| [exp-037](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-037-h-042-n29-numerical-angle-classes.md) | 29 | target | H-042 | multiprecision SVG reconstruction | six classes; minimum class gap $0.296067^{\circ}$ | **rejected** |
| [exp-038](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-038-h-023-n5-tangent-inventory.md) | 5 | target | H-023 | exact branchwise linearization-cone inventory | identical owner branches; endpoint/interior rays `8/6/8`; ten controls pass | **accepted** |
| [exp-039](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-039-h-023-n5-fixed-angle-polytope.md) | 5 | target | H-023 | exact fixed-angle optimal-position polytope | dimension 5; 12 sharp paths; ten controls pass | **accepted** |
| [exp-040](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-040-h-023-n5-rotating-release-paths.md) | 5 | target | H-023 | exact rotating-path draft | five audited proof gaps; no retained result | **unresolved** |
| [exp-041](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-041-h-023-n5-rotating-release-proof-perimeter.md) | 5 | target | H-023 | exact rotating-path proof perimeter | endpoint-only axis falsifies complete zero inventory | **rejected** |
| [exp-042](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-042-h-023-n5-endpoint-aware-rotating-paths.md) | 5 | target | H-023 | endpoint-aware exact rotating paths | 6 paths; 6 stresses; 20 controls pass | **accepted** |
| [exp-043](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-043-h-023-n5-minus-w-obstruction.md) | 5 | target | H-023 | exact pure -W second-order test | five instrument blockers; no retained result | **unresolved** |
| [exp-044](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-044-h-023-n5-minus-w-row-jets.md) | 5 | target | H-023 | exact pure -W row-jet test | reviewed row builder; no retained target | **unresolved** |
| [exp-045](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-045-h-023-n5-minus-w-scale-and-controls.md) | 5 | target | H-023 | exact pure -W scale and control test | pure -W excluded at A, interior and B; sign symmetry holds; accepted 2026-08-31 after the independent audit and -W bridge corroboration | **accepted** |
| [exp-046](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-046-h-044-chunk-expressibility-verdict.md) | 11 | target | H-044 | chunk-expressibility verdict at $n \le 30$ | criterion missed under both denominator readings (23/30 and 3/10, both bands); every miss typed; calibration corpus, review resolved 2026-08-31 with H-044 undisposed per its amendment | unresolved |
| [exp-047](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-047-h-053-unitsquare-rigid-pose-serialization.md) | 68 | target | H-053 | binary64 precision-bridge prototype | interval-enclosure and complete-runner guards fire before parent retrieval or target access | blocked |
| [exp-048](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-048-h-054-n50-exact-rational-reconstruction.md) | 50 | target | H-054 | exact-reconstruction admission gate | E1 source semantics absent; no reconstruction, target sample, or result | unresolved |
| [exp-049](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-049-h-052-n17-independent-certificate-agreement.md) | 17 | target | H-052 | exact independent accumulator | 3,920-second timebox; no canonical comparison or checkpoint | unresolved |
| [exp-050](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-050-h-054-n50-source-semantics-e1-localization.md) | 50 | target | H-054 | exact source-semantics intake | E1 reason 3, `attribution-unbound`; zero cells | unresolved |
| [exp-051](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-051-h-053-n68-refusal-localization.md) | 68 | target | H-053 | proof-carrying pose instrument | production `--record` adapter absent; no target access | blocked |
| [exp-052](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-052-h-052-n17-resumable-certificate-agreement.md) | 17 | target | H-052 | resumable exact accumulator | 33/181 contiguous paired rows agree; result incomplete | unresolved |
| [exp-053](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-053-h-057-n17-parent-bound-parallel-speedup.md) | 17 | calibration | H-057 | parent-bound exact parallel profiler | exact serial arm retained; parallel arm invalidated by asymmetric host load; no paired sample | unresolved |
| [exp-054](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-054-h-058-n68-one-parent-production-serialization.md) | 68 | calibration | H-058 | target-blind production adapter | adapter admitted with side semantics still unbound; no source, target sample, or result | unresolved |
| [exp-055](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-055-h-059-n50-producer-refusal-ordering.md) | 50 | calibration | H-059 | producer stage-sentinel harness | prospective existing-result refusal emitted a verified zero-call trace; exp-050 unchanged | **accepted** |
| [exp-056](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-056-h-052-n17-sequential-larger-prefix.md) | 17 | calibration | H-052 | parent-bound child chain over the unchanged exp-052 driver | fixed timebox retained 170/181 contiguous agreeing rows through ordinal 169; canonical result absent | **unresolved** |
| [exp-057](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-057-h-058-n68-one-parent-localization.md) | 68 | calibration | H-058 | side-semantics binding over the unchanged exp-054 adapter | literal point model retained; six-decimal side provenance absent; no target access | **unresolved** |
| [exp-058](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-058-h-060-n5-chart-and-proof.md) | 5 | target | H-060 | scratchpad sympy chart-and-proof replay set, read-only; the W7 instrument and the BC-153 reviewer’s from-scratch sympy reconstruction | all 400 elementary inequalities classified exactly and the 16/64 and 4/6 counts confirmed; `w · q_chart = -2√2 < 0`; the frozen criterion met as written on BC-153’s PASS, so the pose is isolated at fixed side | **accepted** |
| [exp-059](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-059-h-052-n17-fresh-successor-completion.md) | 17 | target | H-052 | fresh successor driver over the frozen exp-056 parent checkpoint and exp-052 chain genesis | all 181 exact direction cells agree; both 181-row manifest summaries byte-identical, every row minimum exactly 1/1, decision derived from the preconditions, mutations and instrument validity | accepted |
| [exp-060](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-060-h-064-n11-fractional-packing-floor.md) | 11 | target | H-064 | cutting-plane loop over exact-depth fractional packings at 191/50, then 77/20 warm-started, the exact vertex check as the separation oracle | downward-safe displays nu*(3.82) >= 9.907905 and nu*(3.85) >= 9.049860, with exact rationals in the summaries; the row loop converged at 3.82 to 11.055617 on 12,761 sites; no family reached eleven, so the claim stays unresolved and the round is resumable from the retained 3.82 state | abandoned |
| [exp-061](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-061-h-062-m5-covering-wall.md) | 20 | target | H-062 | pre-registered bisection of [24/5, 9977/2000], two site sets per rung, refutation on a crossing and confirmation only by a converged row loop | certificates at 97/20 (T-021) and 193/40, walls at 39/8, 979/200 and 997/200, so the m = 5 covering wall is bracketed to width 0.025 against the 0.02 registered; the exactly round 25.000000 at 997/200 is explained by the overlap-strip geometry | unresolved |
| [exp-062](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-062-h-062-m5-midpoint-rung.md) | 20 | target | H-062 | the one remaining pre-registered rung, at the schedule’s own midpoint 973/200, on the same two site-set rules | both constructions wall — the grids at LP round 16 (20.001502, 543 violated) and the certificate-seeded set at round 34 (20.000223, 213 violated) — closing the bracket to [97/20, 973/200], width 0.015, its upper end 0.1235 below the ceiling | accepted |
| [exp-063](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-063-h-065-n11-near-tight-cell-census.md) | 11 | target | H-065 | census the reachable event cells within four margins of covered mass one, per direction, through the same mass grid the retention decision reads | the epsilon = 1/20 tight set is 0.040754 of 567,130,649 reachable cells, a fifth of the registered 0.20 — and still a search rather than a check: positive area, a bounding box equal to the centre domain’s in all 181 directions, 22,132 extended components | accepted |
| [exp-064](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-064-h-063-two-threshold-class-program.md) | 11 | target | H-063 | build X-014’s Lemma 3 as per-direction-class thresholds and run its two pre-registered controls | the nine-point bound is exactly nine, but the two-end-cell class cannot refute (11, 0) at Trump’s side and provably never could: $B(2 + (4/3)\sqrt{2}) = 3.876681$ sits $0.000403$ below the side the control was asked to reach | rejected |
| [exp-070](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-070-h-064-n11-fractional-resume.md) | 11 | target | H-064 | one retained-state, exact-depth fractional cutting leg at side $191/50$ | raised the verified exact lower endpoint to $21342289572/2055263195 \approx 10.384212408377215$; the only row-converged computational upper endpoint remains $11.055616942909783$, and the four-CPU-hour routing gate remains open | abandoned |
| [exp-071](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-071-h-070-n11-inset-seed-release.md) | 11 | target | H-070 | three inset screens followed, when eligible, by matched released-seed and unseeded arms | released and unseeded arms converged after eight rounds to byte-identical candidates of exact mass $11142893/1000000$, missing the strict-improvement criterion | rejected |
| [exp-110](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-110-h-090-core-shrink.md) | 11 | target | H-090 | exact source and smaller-core sweeps on frozen T-018 atoms, with normalization accepted above $M/11$ | minimum $85353/100000$ at an axis-aligned corner cell falls below $434547/440000$; a direct atom sum excludes all core sides below $1849127/1853400$ | rejected |
| [exp-111](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-111-h-091-core-shrink.md) | 11 | target | H-091 | exact fixed-atom replay above exp-110’s corner event, followed by direct witness-event inspection | minimum $96377/100000$ at net direction 97; the witness’s first usable event exceeds the entire ordinary-containment improvement window, closing that fixed-weight route | rejected |
| [exp-113](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-113-h-099-trump-support-screen.md) | 11 | target | H-099 | exact necessary-row ceiling on the frozen Trump D4 support | independently replayed ceiling56/5; complete a.e.-depth still unverified | unresolved |
| [exp-114](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-114-h-104-fixed-side-auxiliaries.md) | 11 | target | H-104 | seven fixed-formula exact-angle auxiliary clauses at1939/500 | all seven clauses hold in the reviewed exact computation and independent input/receipt replay | accepted |
| [exp-115](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-115-h-105-fixed-candidate-pair-obstruction.md) | 11 | target | H-105 | exact overweight-pair obstruction for exp113’s unchanged weights | all 134 eligible pairs have independently checked separating axes | rejected |
| [exp-116](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-116-h-093-scalar-61-16.md) | 11 | target | H-093 | one frozen scalar attempt at side61/16 | all19row solves unconverged; exact dual mass20843712108/2067791663 at depth1 independently reproduced, below11 | unresolved |
| [exp-117](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-117-h-106-continuous-near-axis.md) | 11 | target | H-106 | full near-axis ten-point cover on the fixed grid | independent rectangle reader proves all576closed inequalities; no H036 or packing-bound conclusion | accepted |
| [exp-118](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-118-h-107-fixed-site-completion.md) | 11 | target | H-107 | fixed-site scalar row completion | no target dispatched before launch cutoff; scientific allowances unspent | blocked |
| [exp-119](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-119-h-108-near45-a3-forcing.md) | 11 | target | H-108 | canonical near-45 A3 forcing | independent reader proves all 24 closed inequalities; no localization or H-036 conclusion | accepted |
| [exp-120](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-120-h-109-near45-a1-a2-forcing.md) | 11 | target | H-109 | canonical A1 forcing plus A2 reflection | independent exact A1 replay passed; analytic reflection supplies A2 without another target | accepted |
| [exp-121](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-121-h-110-fixed-p12-escape.md) | 11 | target | H-110 | one frozen rational P12 escape candidate | independent exact reader verifies actual domain and strict avoidance of all twelve marks | accepted |
| [exp-122](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-122-diamond-conditional-cover-screen.md) | 11 | target | H-122 | four fixed-frame diamond-conditioned cover samples | first frame gives an independently verified strict nine-mark and diamond escape; unused frames not run | rejected |
| [exp-123](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-123-near45-localization.md) | 11 | target | H-123 | four continuous localization polynomial guards | independent exact reader checks all four guards and sixteen coefficients; reviewed reduction supplies complete localization | accepted |
| [exp-124](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-124-full-square-compatibility-screen.md) | 11 | target | H-124 | fixed exp122 square and exact45 canonical Q | no witness after837 event cells; witness-only reader not invoked | unresolved |
| [exp-125](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-125-h124-complete-residual-cover.md) | 11 | target | H-124 | Complete residual cover for both whole bands | Diagonal independently certified; axis no_chain without reader | unresolved |
| [exp-126](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-126-h099-complete-graph-candidate.md) | 11 | target | H-099 | Complete graph bound for unchanged56/5 candidate | Reported overweight graph clique; no reader or geometric counterexample | unresolved |
| [exp-127](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-127-h124-collision-augmented-axis-cover.md) | 11 | target | H-124 | Fixed collision-augmented whole-axis cover | Producer no_chain; no independent reader or geometric counterexample | unresolved |
| [exp-128](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-128-h099-seven-row-support-ceiling.md) | 11 | target | H-099 | Fixed seven-row necessary-lower-incidence ceiling | Independently verified ceiling and attained baseline11; whole fixed support settled | rejected |
| [exp-129](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-129-h125-finite-kernel-obstruction.md) | 11 | target | H-125 | Fixed-family finite LP proposer and independent exact objective-bound reader | Launch cutoff missed with protocol admission incomplete; no scientific invocation or H125 verdict | blocked |
| [exp-130](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-130-h130-robust-end-band-at-q.md) | 11 | proof | H-130 | Class program on end-cell unions, composition (11, 0), decided exactly by decide_class_program | Robust end band excluded at 96/25: [0°, 1.7139°] ∪ [43.5293°, 45°] on grid 79, then [0°, 10.3875°] ∪ [43.0737°, 45°] on grid 119 | accepted |
| [exp-131](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-131-h131-near-axis-counts-replay-at-q.md) | 11 | proof | H-131 | Registered replay of the near-axis and near-diagonal count classes through decide_class_program | Every count reproduces exactly: at most nine within 6.4537°, ten within 10.3875°, nine within 2.155° of 45°, ten within 2.44° of 40.19°, ten in [30.01°, 45°] | accepted |
| [exp-132](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-132-h134-segment-mark-cover-at-q.md) | 11 | proof | H-134 | Interval reader over pose space with every certified leaf re-decided exactly; the falsifier engine’s exact escapes for point sets | Ten segments of length 1/10 on Stromquist’s ten points at 96/25 are unavoidable at tolerance 3/500; the independent replay confirms the cover and closes the missing far-wall sliver | accepted |
| [exp-133](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-133-h128-corner-skeleton-verdict-at-q.md) | 11 | proof | H-128 | Column generation with the corner orbit bounded below, swept exactly; the bounded dual’s floor | The tested support is unsuccessful, but its floor of 10.785 is below the 11.15 obstruction threshold; H-128 remains unresolved and the corner-pair theorem survives | unresolved |
| [exp-134](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-134-paired-full-support-pricing.md) | 11 | target | H-135 | One retained-state LP solve with nested paired32 and full rationalised support | Owner reprioritized BC-309 before launch; no LP target invoked; protocol retained pending a fresh forward allocation | blocked |
| [exp-135](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-135-fixed-corner-residual-cover-pilot.md) | 11 | target | H-136 | Matched unrestricted and four-fixed-corner residual covering programs on one 19-by-19 grid and nine retained directions | Global numerical convergence; residual thin-cell separator failure, no paired score | unresolved |
| [exp-136](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-136-repaired-fixed-corner-pilot.md) | 11 | target | H-136 | Matched repaired replay on unchanged support, directions and guards | Both arms converged; matched gap improvement0.1766034327, residual mass7.804878 above7 | accepted |
| [exp-137](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-137-corner-dual-salvage.md) | 11 | target | H-137 | Exact translated-family deletion over16owner classes; shared producer | No endpoint class retains mass10 for the declared source; exp141 independently confirmed; D489 limits source reuse | rejected |
| [exp-138](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-138-four-owner-dual-salvage.md) | 11 | target | H-138 | Separate verdict over65536four-owner classes from exp137 producer | No endpoint combination retains mass7 for the declared source; exp141 confirmed; shared producer charged once | rejected |
| [exp-139](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-139-fixed-corner-full-net-replay.md) | 11 | target | H-140 | Exact full181net replay of unchanged residualatoms fromexp136 | Exact minimum760979/800000; normalized conditional mass31219612/3804895 above7 | rejected |
| [exp-140](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-140-h139-owner-footprint-matched-gain.md) | 11 | target | H-139 | Matched unrestricted/point/triangle/endpoint covers on independent369site support andnine directions | Unrestricted converged; point hit60rounds; area arms unrun | unresolved |
| [exp-141](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-141-independent-dual-salvage-audit.md) | 11 | target | H-137 | Independent exact reconstruction of the exp137 screen | Independent audit verified192masks,147456exactSATchecks and alljoint summaries; confirms negative | rejected |
| [exp-142](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-142-one-owner-completion.md) | 11 | target | H-139 | Fresh one-owner matched comparison with300rounds and12rows per direction | All arms converge; point11.5745 versus endpoint10.3889; gain1.1856 | accepted |
| [exp-143](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-143-h141-four-owner-footprint-matched-gain.md) | 11 | target | H-141 | Four-owner matched point/triangle/endpoint comparison | All arms converge; point9, triangle6, endpoint5; exact full-net replay remains separate | accepted |
| [exp-144](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-144-five-dot-full-net-replay.md) | 11 | target | H-142 | Exact full361replay of unchanged five equal-weight dots | All361directions exactminimum beta; normalized5, selected branch excluded via reviewed transfer | accepted |
| [exp-145](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-145-independent-five-dot-union.md) | 11 | target | H-143 | Independent exact rational polygon inclusion-exclusion | All 361 exact deficits zero; unchanged geometry | accepted |
| [exp-146](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-146-wall-owner-footprints.md) | 11 | target | H-144 | Exact container-clipped support rectangles over every retained frame | Complete16:12 enlarged,4equal,0impossible | accepted |
| [exp-147](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-147-wall-owner-containment.md) | 11 | target | H-145 | Exact 128-slot component containment and union-of-products count | All128 complete; only2baseline tuples;0new | rejected |
| [exp-148](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-148-fixed-five-dot-wall-expansion.md) | 11 | target | H-146 | Nine-seed witness bank and one surviving tuple full-net check | Partial seed bank;49152 labels rejected;no candidate | unresolved |
| [exp-149](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-149-selected-wall-tuple-cover.md) | 11 | target | H-147 | Exact complete-net cover of the selected wall tuple $(0,0,0,7)$ | First direction has exact positive deficit and strict escape | rejected |
| [exp-150](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-150-wall-owner-escape-compatibility.md) | 11 | target | H-148 | Exact compatibility of the saved escape with entire allowed owner cores | Four classes admit individually compatible cores | rejected |
| [exp-151](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-151-selected-six-dot-cover.md) | 11 | target | H-149 | Six fixed dots and four selected wall patches on the full net | Six covered directions then a strict escape at owner-006 | rejected |
| [exp-152](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-152-sixth-site-two-core-screen.md) | 11 | target | H-150 | Exact closed intersection of two escaping cores | Nonempty two-core quadrilateral and verified common site | accepted |
| [exp-153](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-153-direct-sixth-site-feasibility.md) | 11 | target | H-151 | Direct complete-domain support intersection and independent cover confirmation | Empty site region after188directions; no sixth site preserves D | **rejected** |
| [exp-154](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-154-h157-sixteen-sector-refinement-limit.md) | 11 | target | H-157 | Exact sixteen-bin and singleton-ray owner-sector screen of the mass-eleven ceiling family | Six of eight refined subclasses still read survivor weight exactly 10; the two that break read 19/2, not 79/8 | **rejected** |
| [exp-155](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-155-h156-finer-net-threshold-dilation.md) | 11 | target | H-156 | Frozen T-025 atoms on the 1440-step direction net and exact dilation corollary | Proved $s(11) \ge 955000 \cdot \sqrt{518400042893309449}/179696714646249 = 3.8264474\ldots$; the result is now V4/C5 | **accepted** |
| [exp-156](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-156-unit-parent-saved-residual.md) | 11 | target | H-158 | Exact residual parent-box check followed by matched B-only and parent-restricted owner comparisons in TR, BL, BR, TL order | Residual inside parent box; TR / bottom-left:m1:j7 has exact negative B-only maximum after 181 frames, which also precludes parent gain there; BL, BR and TL unrun | unresolved |
| [exp-157](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-157-bc303-literal-t1-witness.md) | 11 | target | H-159 | Retrospective source-bound replay of one disclosed bottom-left role-C parent across all 377 atoms | Labels $\lbrace 3,4,11,12\rbrace$; 19 captured atoms give $S(X)=3/800000 < \epsilon$, rejecting only the named local inequality | rejected |
| [exp-158](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-158-bc303-t2-charge-filters.md) | 11 | target | H-160 | Prospective exact all-chart C and S first-owner charge filters after source and synthetic-control admission | Paused by strategy reset before target invocation; no scientific result | blocked |
| [exp-159](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-159-bc303-literal-parent-union.md) | 11 | target | H-161 | Source-bound exact mass of closed $Q_0=[0,1]^2$ against frozen one-parent and four-corner budgets | $N=4000015$; both tests retain $1048233$ units of slack | rejected |
| [exp-160](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-160-bc303-floor-normalized-t2-filter-analysis.md) | 11 | target | H-162 | Prospective receipt-only comparison of admitted exp-158 C and S-strip minima with 4524132 | Paused without an exp-158 receipt; no comparison or scientific result | blocked |
| [exp-161](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-161-h163-route-s-threshold-compression.md) | 11 | target | H-163 | T-025 U025 reweighting to at most 23 positive D4 orbits | Encode-only timed out with no JSON; no --search | unresolved |
| [exp-162](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-162-h218-stock-colgen-small-n-floors.md) | 20 | target | H-218 | Restricted covering optima at n in {12, 17, 19, 20} on named stock-colgen site sets | Session-140 wall expired; no H-218 RETAINABLE freeze | abandoned |
| [exp-163](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-163-h219-t028-next-rung.md) | 18 | target | H-219 | T-028-seeded covering at 1871/400 | T-029 retained at 1871/400; mass 17.889361 | accepted |
| [exp-164](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-164-h218-n20-971-200-new-four-grid.md) | 20 | target | H-218 | T-021 four-grid plus windows 7 at 971/200 | 19.857588 unconverged below 20; no freeze | unresolved |
| [exp-165](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-165-h218-n20-243-50-four-grid.md) | 20 | target | H-218 | T-021 four-grid plus windows 7 at 243/50 | 19.887914 unconverged below 20; no freeze | unresolved |
| [exp-166](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-166-h220-n32-29-5-seedless-auto-windows5.md) | 32 | target | H-220 | Seedless auto plus windows 5 at 29/5 | 29.803318 unconverged below 32; no freeze | unresolved |
| [exp-167](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-167-h220-n31-57-10-seedless-auto-windows5.md) | 31 | target | H-220 | Seedless auto plus windows 5 at 57/10 | 28.331329 unconverged below 31; no freeze | unresolved |
| [exp-168](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-168-h220-n30-559-100-seedless-auto-windows5.md) | 30 | target | H-220 | Seedless auto plus windows 5 at 559/100 | 27.178193 unconverged below 30; no freeze | unresolved |
| [exp-169](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-169-h220-n26-513-100-seedless-auto-windows5.md) | 26 | target | H-220 | Seedless auto plus windows 5 at 513/100 | 25.000000 unconverged below 26; no freeze | unresolved |
| [exp-170](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-170-h220-n27-525-100-seedless-auto-windows5.md) | 27 | target | H-220 | Seedless auto plus windows 5 at 525/100 | 25.000000 unconverged below 27; no freeze | unresolved |
| [exp-171](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-171-h220-n29-548-100-seedless-auto-windows5.md) | 29 | target | H-220 | Seedless auto plus windows 5 at 548/100 | Freeze mass 26.0409395; interval refused | unresolved |
| [exp-172](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-172-h220-n45-684-100-seedless-auto-windows5.md) | 45 | target | H-220 | Seedless auto plus windows 5 at 684/100 | 42.137360 unconverged below 45; no freeze | unresolved |
| [exp-173](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-173-h220-n44-675-100-seedless-auto-windows5.md) | 44 | target | H-220 | Seedless auto plus windows 5 at 675/100 | 41.236782 unconverged below 44; no freeze | unresolved |
| [exp-174](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-174-h218-n19-481-100-four-grid.md) | 19 | target | H-218 | T-020 four-grid plus windows 7 at 481/100 | 19.111435 unconverged above 19; no freeze | unresolved |
| [exp-175](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-175-h218-n12-793-200-t017-auto.md) | 12 | target | H-218 | T-017 auto plus windows 7 at 793/200 | 12.067502 unconverged above 12; no freeze | unresolved |
| [exp-176](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-176-h218-n12-397-100-t017-auto.md) | 12 | target | H-218 | T-017 auto plus windows 7 at 397/100 | 12.097146 unconverged above 12; no freeze | unresolved |
| [exp-177](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-177-h218-n19-241-50-four-grid.md) | 19 | target | H-218 | T-020 four-grid plus windows 7 at 241/50 | 19.224565 unconverged above 19; no freeze | unresolved |
| [exp-178](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-178-h218-n12-793-200-t017-four-grid.md) | 12 | target | H-218 | T-017 four-grid plus windows 7 at 793/200 | 12.066995 unconverged above 12; no freeze | unresolved |
| [exp-179](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-179-h221-n18-4679-1000-t029-auto.md) | 18 | target | H-221 | T-029 auto plus windows 5 at 4679/1000 | T-030 retained at 4679/1000; mass 17.893403 | accepted |
| [exp-201](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-201-arm-calibration.md) | 18 | control | H-201 | Sparsity of the single-square move set at a trivial grid | At every scale tried no single-square proposal lowers the container side; the grid is a strict local minimum under the whole move set | baseline |
| [exp-202](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-202-round-1-perturbation.md) | 11 | target | H-201 | Gensane’s simultaneous all-square perturbation on the ordinary move menu | Takes n = 17 from exactly 5.0 to within 0.002 of Bidwell cold, and is inert above n = 26 | rejected |
| [exp-203](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-203-round-1-pressure.md) | 11 | target | H-202 | Aggregate wall-pressure term against the plain required-side objective | Isotropic pressure optimises a disc, returning exactly 2*sqrt(2) at n = 5, so pressure must be directional | rejected |
| [exp-204](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-204-basin-hopping.md) | 11 | target | H-203 | Basin hopping against multistart over the LP-in-cell quench | Basin hopping reaches a lower median best side at an equal budget of refined optima | accepted |
| [exp-205](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-205-round-1-schedule.md) | 11 | target | H-204 | Anneal length crossed with move set, two levels each | Both factors move the result and combine; the first factorial crossing found for this problem | rejected |
| [exp-206](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-206-projection-search.md) | 11 | target | H-205 | Divide and concur with relaxed-reflect-reflect over a bounded container | The first search here whose every output is a packing an independent oracle confirms | unresolved |
| [exp-207](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-207-h207-what-restarts-buy.md) | 5 | calibration | H-207 | What a budget of runs buys once runs are repaired to packings | At n = 5 the best of the first 1,000 repaired runs is 0.28% above the record while a single run is worse than the grid, but these are prefix values from one seed stream with no spread, and no schedule was compared at equal cost, so H-207’s criterion was not tested. | unresolved |
| [exp-208](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-208-h211-the-shake-dial.md) | 11 | target | H-212 | The shake dial from level 0 to 10, on repaired runs | At levels 0, 2 and 4 no repaired run in 3,000 beat the grid at n = 5, 10 or 11, and at levels 6, 8 and 10 the best run did in eight of nine cells, the ninth within 5,000 seeds, but each value is one prefix from one seed stream and the page’s own level 3 was not measured on repaired runs. | unresolved |
| [exp-209](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-209-h211-an-unretained-compaction-pass.md) | 11 | target | H-212 | A compaction pass over repaired runs, run inline and not kept | The compaction program, its inputs and its outputs were not kept, so the observation cannot be reproduced and supports no conclusion about whether repaired arrangements are locally compact. | unresolved |
| [exp-210](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-210-h210-blind-runs-are-not-packings.md) | 11 | target | H-212 | Blind runs of the workbench’s physics end with squares overlapping | Every blind run observed ended overlapping, but the snapped control was measured once with a probe variant that was not kept, and neither the trials nor their final poses are in the repository, so the observation cannot be re-checked from it. | unresolved |
| [exp-211](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-211-h213-adaptive-animate-integration.md) | 17, 90 | target | H-213 | Headless raw and presented Animate kinetics across balanced and rigid laws | Every solver-transition group at the frozen commit misses at least one 60 Hz presentation budget; physical tuning remains open | rejected |
| [exp-212](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-212-h214-preset-signatures.md) | 17, 90 | target | H-214 | Preset penetration and contact signatures across both physical solvers | Rigid-versus-soft penetration and sticky-versus-balanced contact order reverse by solver or transition at the frozen commit | rejected |
| [exp-213](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-213-h224-n17-23-5-ceiling-family.md) | 17 | target | H-224 | T-019-seeded ceiling family at 23/5 | lost mid-run before any freeze; round-0 optimum 17.0423 | unresolved |
| [exp-214](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-214-h223-n13-399-100-window-covering.md) | 13 | calibration | H-223 | Window-seeded point covering at 399/100 | restricted optimum 15.5656; accepted family total 85/8 | unresolved |
| [exp-215](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-215-h225-n26-53-10-seeded-covering.md) | 26 | target | H-225 | Window-seeded point covering at 53/10 | deadline inside round 0 at the 25.000000 plateau | unresolved |
| [exp-216](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-216-h226-n21-one-spare-inventory.md) | 21 | target | H-226 | Theorem 11 replay and the one-spare inventory at n=21 | 24 of 24 rows replay; 42,124 orbits, 3,461 kills after propagation | rejected |
| [exp-217](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-217-h227-n32-one-spare-inventory.md) | 32 | target | H-227 | The one-spare inventory at n=32 | 11,699 of 12,100 raw pairs are kills; n=33 control forced | rejected |
| [exp-218](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-218-h224-n17-23-5-ceiling-family-cap32.md) | 17 | target | H-224 | T-019-seeded ceiling family at 23/5, support cap 32 | restricted optimum 17.0423; accepted family total 13.999999984 < 17 | unresolved |
| [exp-219](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-219-h222-n11-96-25-octagon-class.md) | 11 | target | H-222 | Corner-clipped covering at 96/25, d = 1/2 | RETAINABLE UNDER THE CORNER CLASS HYPOTHESIS; mass 10.868617 | accepted |
| [exp-220](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-220-h222-n11-96-25-class-refreeze.md) | 11 | target | H-222 | Re-freeze of the exp-219 class certificate under the class claim strings | RETAINABLE UNDER THE CORNER CLASS HYPOTHESIS; the same 680 atoms; mass 10.868617 | accepted |
| [exp-227](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-227-h237-trump-growth-cone-capture-radius.md) | 11 | target | H-237 | Exact growth cone over 128 branches and 66 faces at Trump’s pose, with the BC-199 modulus as control | Growth minimum 0.05177; route radius capped at the BC-199 modulus by an exhaustion lemma | exhausted |
| [exp-228](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-228-h238-descent-filtered-census.md) | 11 | target | H-238 | Descent-filtered census of 1,000 jolted starts about Trump and Stromquist | No descent-stable three-class minimum below 3.885618; new minima at 3.8867460 and 3.8943219 | accepted |
| [exp-229](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-229-h240-n21-point-certificate-122-25.md) | 21 | target | H-240 | Column generation at side 122/25 on three site sets, then the gate | RETAINABLE on set C; 1,228 atoms; mass 20.145724; registered as T-034 after the W2 review | accepted |
| [exp-230](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-230-h241-n12-additive-ceiling-3-9609.md) | 12 | target | H-241 | Cutting loop with the ceiling check at side 39609/10000, three legs | No proved family at 12 (best 10.704); row objective unsettled near 11.98 | unresolved |
| [exp-231](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-231-h236-rung-zero-cell-tree.md) | 11 | target | H-236 | Rung-0 fixed-angle cell tree with an independent reader on Trump’s half-tangent box | 198 of 256 subtrees closed on 1.19e8 nodes; three Trump-degenerate leaves; no leaf below U | abandoned |
| [exp-232](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-232-h236-rung-zero-closed.md) | 11 | target | H-236 | The 58 remaining rung-0 subtrees, then the independent reader over the complete tree | Closed: 119,556,859 leaf certificates, three Trump-degenerate leaves, no unresolved leaf; registered as T-035 and T-036 after the Fable max W2 review | accepted |
| [exp-233](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-233-h241-n12-ceiling-settles-below-12.md) | 12 | target | H-241 | Warm-started cutting loop at side 39609/10000 with six row rounds and support 192 | Row loop converged at covering value 11.980175 < 12; no family reaches 12 | rejected |
| [exp-234](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-234-h242-rung1-pilot.md) | 11 | target | H-242 | Rung-0 cell tree on eighteen boxes away from Trump’s tilt, 150,000 nodes per subtree | No box closed; about two-thirds closed at about four million nodes each, flat in width and tilt | unresolved |
| [exp-235](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-235-h253-n17-rational-upper.md) | 17 | target | H-253 | Exact replay of the fixed Kleddamag rational source through two local geometry implementations, with source and control agreement | Seventeen unit squares and all 136 pair separations verified at exact side 4675530093604551/1000000000000000; rational upper witness accepted | accepted |
| [exp-236](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-236-h254-n17-contact-chart.md) | 17 | target | H-254 | Exact rational fidelity screen of the frozen three-variable contact chart, including all contacts, reconstructed centres, alternative axes and source feasibility | All 458 frozen comparisons passed with independent receipt review; fidelity at the relaxed rational witness only | accepted |
| [exp-237](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-237-h255-n17-polynomial-root.md) | 17 | target | H-255 | Fixed exact rational contraction certificate for the contact-chart root | Exact contraction, inclusion and domain guards pass both implementations and independent output review; root existence only | accepted |
| [exp-238](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-238-h256-n17-endpoint-feasibility.md) | 17 | target | H-256 | Exact endpoint geometry with fixed centroid sliders | Complete exact endpoint certificate passes independent output review; conditional class minimum attained | accepted |
| [exp-239](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-239-h257-n17-endpoint-features.md) | 17 | target | H-257 | Exact owner-axis and active-wall feature inventory | Allfrozen counts, identities andstrictsigns pass;175interval records independently matched | accepted |
| [exp-240](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-240-h259-n17-mixed-capacity-census.md) | 17 | target | H-259 | Mixed-capacity complete centre cover and exact census | 161,100,756 mixed patterns versus 8,597,496,600 baseline; independent audit | accepted |
| [exp-241](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-241-h260-n17-closed-cell-symmetry.md) | 17 | target | H-260 | Closed-assignment D4 census | 20,155,518 orbits; all eight fixed counts independently agree | accepted |
| [exp-242](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-242-h258-n17-core-stress.md) | 17 | target | H-258 | Polynomial-ring identity proof and 256-bit outward weight bounds for the fixed common-core stress | All 52 identities exact; six zero and 52 positive weights; independent review and clean replay | accepted |
| [exp-243](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-243-h262-n17-charge-floor-pilot.md) | 17 | target | H-262 | One-sided charge-floor pilot on the H259 grid with the s(6) and s(10) cuts | R068 at U excludes nothing: 7,703,312 orbits survive; symmetric ceiling 30,966 | rejected |
| [exp-244](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-244-h261-n17-local-minimum.md) | 17 | target | H-261 | Focused-rectangle ratio test modulo sliders with per-cell affine duals over a declared slider box | All 90 coordinates pass at r = 1/5000, worst 0.925818; the certified box does not cover the claim’s physical slider domain | unresolved |
| [exp-245](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-245-h265-n17-catalogue-polynomial.md) | 17 | target | H-265 | Exact resultant identification of the certified side with the catalogue polynomial | Identical up to unit 1; irreducible; second elimination route agrees | accepted |
| [exp-246](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-246-h266-n17-capacity-one-cover.md) | 17 | target | H-266 | Exact 24-cell D4-symmetric capacity-one cover with the depth-width wall lemma | 346,104 states, 43,593 orbits; the family realises two states through an overlapping side cell | unresolved |
| [exp-247](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-247-h266-n17-unique-state-cover.md) | 17 | target | H-266 | Unique-state 24-cell capacity-one cover with an independent review | 43,593 orbits; family in one unique state, margin 0.002112 | accepted |
| [exp-248](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-248-h268-n17-local-half-composition.md) | 17 | target | H-268 | Exact slide bounds from square 6’s cover cell, and the local theorem over the box they need | Slides certified inside B_W′; the local theorem passes over B_W′ at r = 1/5000, worst 0.925931 | accepted |
| [exp-249](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-249-h267-n17-first-certified-sub-patterns.md) | 17 | target | H-267 | Two flagged sub-patterns certified by two independent provers, each re-proved in full by an independent verifier | W7 and A forbidden at U; 17,690 certified orbits, endpoint surviving | unresolved |
| [exp-250](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-250-h267-n17-standing-verifier-admissions.md) | 17 | target | H-267 | Flag 3 at arity 9 and the residue state N1, closed by the kernel and admitted on the standing verifier’s full pass, nothing re-run | SW9 and N1 forbidden at U; 15,953 certified orbits, endpoint surviving | unresolved |
| [exp-251](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-251-h267-n17-overnight-flag-certification.md) | 17 | target | H-267 | Session 182 lane K: the nine heaviest arity-7 standing flags under SW9’s adaptive-row kernel recipe, each closure admitted on the standing verifier’s full pass | The entries of arity at most seven leave 9,990 orbits, ten under 10^4, without lane K’s target 2; the criterion met; W2 review confirmed with corrections | accepted |
| [exp-252](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-252-h264-n17-overnight-per-state-price.md) | 17 | target | H-264 | Session 182 lane A: H-264’s seed-182 draw of residue states through the 17-owner kernel at 32 bins, each closure admitted on the standing verifier’s full pass | Five of the ten counted draws forbidden at U on the standing verifier’s full pass, the criterion met; W2 review confirmed with corrections; 9,165 certified orbits, endpoint surviving | accepted |
| [exp-253](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-253-h274-n17-stalls-under-adaptive-rows.md) | 17 | target | H-274 | Session 182 BC-424: H-274’s four frozen lane A stalls as whole 17-cell states under SW9’s adaptive-row kernel recipe, each closure admitted on the standing verifier’s full pass | Two of the four frozen stalls forbidden at U on the standing verifier’s full pass (s182-m2784767-sw9, s182-m2817021-sw9), the criterion met, and the other two (s182-m2878207-sw9, s182-m3063677-sw9) admitted after it, all four closed; W2 review confirmed with corrections; 7,307 certified orbits, endpoint surviving | accepted |
| [exp-254](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-254-h267-n17-second-tranche-flags.md) | 17 | target | H-267 | Session 182 BC-425: lane K’s second tranche, the next ten standing flags by projected gain (all arity 8) under the frozen SW9 recipe, each closure admitted on the standing verifier’s full pass | Eight of ten arity-8 flags forbidden at U on the standing verifier’s full pass (s182-bc425-t1, t2, t4, t5, t7, t8, t9, t10), two at the 24-round cap; 5,057 certified orbits, endpoint surviving; arity 8, so H-267 unresolved | unresolved |
| [exp-255](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-255-h273-n17-distance-two-survey.md) | 17 | target | H-273 | Session 182 lane E: every distance-2 orbit of the arity8 frame searched for a float placement at U, ten shards each with the endpoint’s state as its positive control | No placement in 95 searches, every control placed; the closest miss at penetration 0.00027 | unresolved |
| [exp-256](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-256-h267-n17-third-tranche-flags.md) | 17 | target | H-267 | Session 182 BC-427: lane K’s third tranche, the sixteen remaining flags of arity at most seven with the most projected gain, under the frozen SW9 recipe, each closure admitted on the standing verifier’s full pass | Two of the ten targets run closed (s182-bc427-t4, s182-bc427-t6), taking the arity-7 line to 8,191 orbits; eight stalled and targets 11 to 16 were not run | accepted |
| [exp-257](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-257-h275-n17-unsampled-strata.md) | 17 | target | H-275 | Session 182 BC-428: a seeded draw of 31 residue states from the 21 strata H-264’s draw never reached, run whole under SW9’s frozen adaptive-row recipe, each closure admitted only on the standing verifier’s full pass | 24 of the 27 counted draws closed and were admitted on the standing verifier’s full pass; u6 and u12 at producer fixed points, u15 INCOMPLETE at the ceiling; of the distance-2 draws, u8 closed and was admitted and u1 ended INCOMPLETE at the ceiling; all 19 counted strata have a finished counted draw; u29 verified and admitted after the verdict (25 of 28 counting it); u31 not run, stopped by the session-lease rule; W2 confirmed with corrections | accepted |
| [exp-258](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-258-h275-n17-draw-31.md) | 17 | target | H-275 | Session 183 BC-429: BC-428’s unrun draw 31 (mask 6015871, c4/i>=5/d>=8) under SW9’s frozen adaptive-row recipe, its closure admitted only on the standing verifier’s full pass | Draw 31 closed in 577 s of wall and 547 s of process CPU and was admitted on the standing verifier’s full pass (266 s); the census to 36,784 states in 4,685 orbits, the endpoint surviving; every BC-428 draw now has a verdict, 26 of 29 counted draws closed counting exp-257’s | accepted |
| [exp-259](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-259-h276-current-admitted-residue.md) | 17 | calibration | H-276 | Complete current admitted residue partition | Census and full partition agree; preceding publication failure retained | accepted |
| [exp-260](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-260-h277-widened-lp-reconnaissance.md) | 17 | target | H-277 | 48frozen mixed-angle targets and8matched controls | Complete execution; five all-infeasible targets prevent the finite-minimum criterion | unresolved |
| [exp-261](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-261-h278-widened-feature-forcing.md) | 17 | target | H-278 | Complete1152 exact interval bounds and fresh replay | All finite checks and fresh replay pass; analytic bridge separately hand-reviewed | accepted |
| [exp-262](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-262-h279-widened-apex.md) | 17 | target | H-279 | Complete58 signed-position duals and exact apex radii | Arithmetic passes; fresh replay refuses serialized large integers | blocked |
| [exp-263](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-263-h280-one-annulus-patch.md) | 17 | target | H-280 | Frozen five-box ladder and one retained dual, all256 choices | First frozen2^-20 box passes exact production and fresh replay; eta approximately0.000131323483, all256 choices | accepted |
| [exp-264](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-264-h279-apex-replay-repair.md) | 17 | target | H-279 | Unchanged apex contract, repaired exact receipt encoding | Unchanged criterion passes production and fresh replay5.67s; original failure preserved | accepted |
| [exp-265](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-265-h281-n11-first-round-control.md) | 11 | positive_control | H-281 | Pinned case438,one complete11-owner round,exact endpoint and fresh zero-production resume replay | Unsupported --partial startup flag refused before scientific inputs;0.73s logs preserved | blocked |
| [exp-266](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-266-h282-current-tail-a.md) | 17 | target | H-282 | Full17 endpoint prefix before deliberate actual-tailA orbit | Endpointprefix/fresh27-step closure pass; standingexp271 and census admit8states/1orbit | accepted |
| [exp-267](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-267-h283-continuous-soft-direction-cone.md) | 17 | target | H-283 | Exact continuous negative16 cone times six free angular coordinates | Exact generator and fresh replay pass6.60s; conditional punctured cone, endpoint retained | accepted |
| [exp-268](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-268-h281-n11-first-round-relaunch.md) | 11 | positive_control | H-281 | Same first-round contract with corrected CLI invocation | First11-owner round plus fresh11-step/174662event replay passes;551.28s; no new production | accepted |
| [exp-269](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-269-h284-positive-continuous-cone.md) | 17 | target | H-284 | Positive16 continuous cone, seventeen-row cubic chain | Exact finite root/cubic/sign/weight/H/M checks and fresh replay pass92.16s | accepted |
| [exp-270](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-270-h285-coarse-slider-floor.md) | 17 | target | H-285 | Independent coarse-domain root guard and six SAT exclusions | Finite rootguard/all8SAT cases/exactstrictfloor and fresh replay pass1.08s | accepted |
| [exp-271](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-271-h282-tail-a-standing-admission.md) | 17 | target | H-282 | Full standing verification of retained TailA closure | Full standingPASS27steps/1728rows/34452224facetchecks; canonical/source/census joins pass180.51s | accepted |
| [exp-272](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-272-h286-saved-prefix-capture-leaf.md) | 17 | target | H-286 | Saved endpoint prefix intake and exact capture bounds | Readiness accepted11.23s; actualbounds fail local/wide inclusion, no terminal advance | accepted |
| [exp-273](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-273-h282-tail-a-dependency-inventory.md) | 17 | target | H-282 | Two-channel acceptedTailA dependency inventory | Accepted10.49s;3338facts/101931edges; both conservativechannels retain all17, no reduction | accepted |
| [exp-274](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-274-h287-current-tail-replication.md) | 17 | target | H-287 | Controlled unchangedrecipe replication3096315 | Fullfresh+standingPASS; ordinaryadmission60entries/36768states/4683orbits; endpointretained | accepted |
| [exp-275](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-275-h288-capture-cap-root-join.md) | 17 | target | H-288 | Exact frozen numericcap fullroot join | Accepted1.21s; fullroot/capjoin and fresh exactreplay, no capture | accepted |
| [exp-276](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-276-h289-numeric-cap-first-round.md) | 17 | target | H-289 | New numeric-cap full17 cell seed and first16-owner round | Input/full16update round/fresh16step replay pass; readiness only, no terminal | accepted |
| [exp-277](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-277-h290-numeric-checkpoint-capture.md) | 17 | target | H-290 | Numeric-cap saved16step capture consumer | Accepted49bounds/17endpoint retention; all geometry predicates false | accepted |
| [exp-278](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-278-h291-centered-endpoint-standing.md) | 17 | target | H-291 | Centered numeric-cap standing endpoint control | Firstcontrol earlychildrefusal; no complete standing or mathematical verdict | blocked |
| [exp-279](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-279-h291-centered-endpoint-diagnostics.md) | 17 | target | H-291 | Retained child diagnostics | Refused inherited16 vs original48 computationalcapacity; no mathverdict | blocked |
| [exp-280](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-280-h291-centered-endpoint-hull-capacity.md) | 17 | target | H-291 | Supported48 centered standing endpoint control | Acceptedfull16step PASS_STALL/25.1Mfacets; endpointpremise inherited, noadmission | accepted |
| [exp-281](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-281-h292-conditional-owned-hull-gate.md) | 17 | target | H-292 | Finiteowned-hull gain and freshreconstruction | Incomplete1.11s at rational input ceiling; no gains | blocked |
| [exp-282](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-282-h292-conditional-owned-hull-scoped-input.md) | 17 | target | H-292 | Scoped accepted-premise finiteownership replication | Fresh exactconditionalgain+endpoint PASS8.39s; no exclusion | accepted |
| [exp-283](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-283-h293-parent-guard-owned-hull-continuation.md) | 17 | target | H-293 | Parent-aware conditional round from accepted finite gain | Refused8.44s before initialization at centered parent premise-schema join | blocked |
| [exp-284](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-284-h293-parent-guard-native-custody.md) | 17 | target | H-293 | Exact native-path/role custody replication; same one-round recipe | Fresh replay resource stop after complete16 candidate; no accepted child or mathematical verdict | blocked |
| [exp-285](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-285-h294-pooled-parent-center-cases.md) | 17 | target | H-294 | Original-parent pooled finite unsplit/four-case proof | Fresh finite reconstructionPASS; unsplit/allfour unresolved20.74s, no exclusion | rejected |
| [exp-286](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-286-h295-pooled-forbidden-cover.md) | 17 | target | H-295 | Pooled foreign-owned exact forbidden union | Fresh reconstructionPASS; all18pieces uncovered20.73s, no exclusion | rejected |
| [exp-287](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-287-h296-pooled-relaxation-witness.md) | 17 | target | H-296 | One exact square on first pooled-uncovered guard piece | Fresh reconstructionPASS; fixedcandidate missesnumericcontainer only | rejected |
| [exp-288](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-288-h297-pooled-feasible-center.md) | 17 | target | H-297 | Wall-first fixed-angle feasible center | Fresh exact posePASS; centered/ownstrict/foreignavoid allpass | accepted |
| [exp-289](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-289-h298-complete-partner-coupling.md) | 17 | target | H-298 | Exact complete partner-pose coupling | Resource stop before predicate | abandoned |
| [exp-290](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-290-h299-matched-exact-replay.md) | 17 | target | H-299 | Matched NONE/PHASES full exact replay | MatchedfullNONE/PHASESreplays+16steps | accepted |
| [exp-291](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-291-h298-complete-partner-coupling-amended.md) | 17 | target | H-298 | Exact complete coupling; audited input limits | All16partners leavefixedpoint; freshmatchPASS | rejected |
| [exp-292](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-292-h300-full-square-partner-coupling.md) | 17 | target | H-300 | Complete full-square SAT minima | No positivepartner;freshmatchPASS | rejected |
| [exp-293](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-293-h-301-guard-conditioned-ownership.md) | 17 | target | H-301 | Point-first paired guard-conditioned ownership | Fresh complete point miss; all992foreign rows survive, regional unstarted | rejected |
| [exp-294](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-294-h-302-stages-exact-replay.md) | 17 | target | H-302 | Matched full exact replay with STAGES observations | Full mathematical baseline match and16stage boundaries | accepted |
| [exp-295](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-295-h-303-two-center-children.md) | 17 | target | H-303 | Deterministic two closed centre children | Complete fresh-matched miss23.77s; both children open, regional unstarted | rejected |
| [exp-296](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-296-h-304-collective-row-coverage.md) | 17 | target | H-304 | Simultaneous original-owned-set collective row coverage | Fresh-matched exact25/64 half-angle-parameter union loss for owner18; all992 accounted | accepted |
| [exp-297](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-297-h-305-regional-row-coverage.md) | 17 | target | H-305 | Direct positive-width regional SAME25 coverage | Primary miss; fresh22-row regional restriction with11/32 loss | rejected |
| [exp-298](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-298-h-306-coverage-y-prefilter.md) | 17 | target | H-306 | Eight fresh matched coverage replay processes | Six full parity replays; guard stop/no speedup verdict | unresolved |
| [exp-299](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-299-h-307-strict-core-regional-transfer.md) | 17 | target | H-307 | Uniform strict-core regional SAME25 transfer | Matching construction/fresh;64 exact quadratics/full992 | accepted |
| [exp-300](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-300-h-308-one-round-direct-regional-propagation.md) | 17 | target | H-308 | One-round wider regional ownership and collective pass | Complete fresh-matched miss; all16 additional union losses0 | rejected |
| [exp-301](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-301-h-309-one-round-fixed-core-regional-propagation.md) | 17 | target | H-309 | One-round tiny uniform-core regional sensitivity | Complete fresh-matched miss; all16 additional union losses0 | rejected |
| [exp-302](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-302-h-310-two-child-collective-propagation.md) | 17 | target | H-310 | Two closed regional collective cases | Owner6 survivor union[1/16,19/32], additional15/32; both cases open | accepted |
| [exp-303](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-303-h-311-normalized-contact-rank-filter.md) | 17 | target | H-311 | Complete95 normalized contact relaxation | All95 survive; zero obstructions/unresolved; no ordinary exclusion | rejected |
| [exp-304](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-304-h-312-n11-envelope-windows.md) | 17 | target | H-312 | Whole-square envelopes in576 closed31/8 windows | Complete95 fresh-matched miss; maxima6/7 below11 | rejected |
| [exp-305](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-305-h-313-case-preserving-owned-propagation.md) | 17 | target | H-313 | Simultaneous recovery in each closed regional case | Combined additional loss0; lower-x owner6 shrinks1/64 to[3/8,31/64], upper unchanged | rejected |
| [exp-306](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-306-h-314-n11-envelope-representation.md) | 17 | target | H-314 | All 95 states, two 576-window envelope scans | Construction stopped at 120s; no certificate or replay | unresolved |
| [exp-307](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-307-h-315-owned-core-guarded-clause.md) | 17 | target | H-315 | Same-core guarded clauses with exact old-box and endpoint checks | Fresh 64 nonnegative-slack minima pass; historical shorthand sign error retained | accepted |
| [exp-308](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-308-h-316-n11-corner-cardinality.md) | 17 | target | H-316 | Correlated four-corner n11 cardinality across all95 states | Complete fresh method miss;95 survivors,0 obstructions; endpoint retained | rejected |
| [exp-309](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-309-h-317-subpattern-relevance.md) | 17 | target | H-317 | Exact named-D4 subset projection of C1/C2 on the accepted current residue | Fresh-matched potential union 21 orbits/148 states; both candidates match zero distance-two orbits. Metadata only, no proof or admission | accepted |
| [exp-310](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-310-h-318-bb-header-preflight.md) | 17 | target | H-318 | C2-first then C1 original-cell compact-header checks | Both HEADER_ONLY_PASS; no FULL tree verification or admission | accepted |
| [exp-311](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-311-h-319-c2-full-replay.md) | 17 | target | H-319 | Native C2 acquisition and unsampled FULL replay | Acquisition complete; FULL interrupted after 480.468 s by monitor query timeout; no admission | unresolved |
| [exp-312](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-312-h-320-saved-pose-incircles.md) | 17 | target | H-320 | Exact saved-pose incircle distances | All 95 fixed poses fail; 12920 pairs checked per phase; no ordinary exclusion | rejected |
| [exp-313](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-313-h-321-incircle-projection-redundancy.md) | 17 | target | H-321 | Exact whole-cell P8 projection diagnostic | 102 proper pair constraints; fresh payload agreement; no ordinary exclusion | accepted |
| [exp-314](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-314-h-322-incircle-disk-projection.md) | 17 | target | H-322 | Exact whole-cell disk projection diagnostic | 114 proper pair constraints; zero ordinary-impossible pairs; fresh payload agreement | accepted |
| [exp-315](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-315-h-323-shared-centre-endpoint-refusal.md) | 17 | calibration | H-323 | Registered r3 endpoint frame control | Wrong canonical-mask guard refused; E/D/H and fresh unstarted; no mathematical contradiction | unresolved |
| [exp-316](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-316-h-324-shared-centre-explicit-f1.md) | 17 | calibration | H-324 | Fresh exact explicit-f1 endpoint control | All810rows/136pairs verified in both processes; endpoint calibration only | accepted |
| [exp-317](packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-317-h341-n17-issue-472-kernel-admission.md) | 17 | target | H-341 | Issue 472’s twelve kernel certificates: clean listed replay, Rust parity, custody and admission | 12 of 12 admitted; 3,636 orbits / 28,528 states; distance-2 stratum 94 / 736 | accepted |

### Cost and provenance

| Round | Budget | Wall | Agent | Stopped by | Engine commit |
| --- | --- | --- | --- | --- | --- |
| exp-001 | 12e9 moves | 302.4 s | — | criterion | `d6a1057` (**orphaned**) |
| exp-002 | 4e9 moves | 93.5 s | — | criterion | `1e70bc8` |
| exp-003 | 4e9 moves | 107.2 s | — | criterion | `1e70bc8` |
| exp-004 | 4e9 moves | 108.8 s | — | criterion | `1e70bc8` |
| exp-005 | 720 trials | 77.1 s | 75 m | criterion | `8b450a1` |
| exp-006 | 20,135 LP solves | 72.8 s | 115 m | criterion | `8b450a1` |
| exp-007 | 5 seeds, 30 s each | 3.4 s | 25 m | criterion | `8b450a1` |
| exp-008 | 5 seeds, 30 s each | 67.0 s | 20 m | criterion | `8b450a1` |
| exp-009 | 5 seeds, 30 s each | 150.0 s | 30 m | criterion | `8b450a1` |
| exp-010 | 11 probes | 1.0 s | 10 m | criterion | `8b450a1` |
| exp-011 | 4e9 moves | 397.474 s | 0 m | criterion | `60a50cc` |
| exp-012 | one SVG, 406 pairs | 0.158 s | 12 m | criterion | `5384209` |
| exp-013 | 512 raw branches | 57.308 s | 100 m | criterion | `faba023` |
| exp-014 | 64 raw separation branches | 0.63 s | 30 m | criterion | `257cb0d` |
| exp-015 | 4,096 raw separation branches | 0.65 s | 5 m | criterion | `257cb0d` |
| exp-016 | exact printed-set escape + replay | 0.55 s | 180 m | criterion | `178fc6b` |
| exp-017 | exact repaired cover + replay | 0.70 s | 90 m | criterion | `c6d036b` |
| exp-018 | 4 seeds, 10 s each | 10.025 s | 12 m | dependency | `ee3acc1` |
| exp-019 | 4 seeds, 10 s each | 13.322 s | 5 m | dependency | `ee3acc1` |
| exp-020 | 4 seeds, 10 s each | 14.821 s | 5 m | dependency | `ee3acc1` |
| exp-021 | 1 seed, 10 s cap | 1.897 s | 15 m | criterion | `8f20908` |
| exp-022 | 3 seeds, 10 s each | 6.274 s | 6 m | criterion | `8f20908` |
| exp-023 | 4 seeds, 10 s each | 12.506 s | 8 m | criterion | `8f20908` |
| exp-024 | 4 seeds, 10 s each | 16.967 s | 15 m | criterion | `f15d036` |
| exp-025 | 4 seeds, 10 s each | 14.473 s | 5 m | criterion | `5ab8dab` |
| exp-026 | 4 seeds declared; 3 retained | 19.017 s | 5 m | error | `da6bac3` |
| exp-027 | 4 seeds, 10 s each | 34.425 s | 5 m | criterion | `a3be8e4` |
| exp-028 | 4 seeds, 10 s each | 38.628 s | 5 m | criterion | `ce84ef6` |
| exp-029 | 4 seeds, 10 s each | 38.004 s | 5 m | criterion | `69c6008` |
| exp-030 | 1 seed, 20 s | 20.062 s | 5 m | criterion | `56bf66c` |
| exp-031 | 4 seeds, 15 s each | 10.337 s | 5 m | criterion | `dab797c` |
| exp-032 | exact n=3/n=4 models + 7 mutations | 0.92 s | 10 m | criterion | `d3d4ace` |
| exp-033 | one exact common-cell face + five controls | 0.24 s | 15 m | criterion | `26360f1` |
| exp-034 | one exact parameter sheet + four controls | 0.27 s | 10 m | criterion | `329b848` |
| exp-035 | six exact owner matrices + six controls | 0.28 s | 20 m | criterion | `aa63cf4` |
| exp-036 | two exact branch obstructions + six controls | 0.21 s | 20 m | criterion | `f2d2e53` |
| exp-037 | one SVG, 406 pairs | 0.165 s | 15 m | criterion | `5384209` |
| exp-038 | six exact matrices + ten controls | 1.06 s | 30 m | criterion | `b8d0104` |
| exp-039 | one exact polytope + ten controls | 4.047 s | 20 m | criterion | `27b999e` |
| exp-040 | 30m criterion, implementation, and review slice | 12.0 s | 30 m | guard | — |
| exp-041 | one 30-minute correction, measurement, and review slice | 3.234 s | 20 m | criterion | — |
| exp-042 | one 30-minute correction, measurement, and review slice | 26.17 s | 28 m | criterion | `2980fdc` |
| exp-043 | one 30-minute preregistration, implementation, and review slice | 3.071 s | 20 m | guard | — |
| exp-044 | one 30-minute criterion, integration, and review slice | 100.41 s | 30 m | guard | `a5a4ef0` (row builder only) |
| exp-045 | one 105-minute W6 mini-cycle inside agenda-004 block two | 6.64 s | 45 m | criterion | `caffcc3` |
| exp-046 | one 45-minute phase of session-055 (block 4) | 1.1 s | 25 m | criterion | `db0c410a` (atlas input; scorer lands with this round) |
| exp-047 | 115 minutes after target-blind W3; W7 admission first | 1,932 s | 39 m | guard | `d7c94590+sha256-92e7b6e43b8785c0` |
| exp-048 | one 25-minute W7 readiness cell inside BC-110 | 0 s | 8 m | dependency | `d7c94590` |
| exp-049 | 65 minutes 20 seconds | 3,920 s | 65.3333 m | timebox | `d7c94590+sha256-309ec24158f73dd2` |
| exp-050 | 30m source-semantics application cell | 1,800 s | 30 m | criterion | `e21598f6+sha256-fed71cf825906bd0` |
| exp-051 | 75m target-blind W7 instrument wall | 4,500 s | 75 m | guard | `e21598f6+sha256-3d91046ad9d4ea7b` |
| exp-052 | one fixed 75-minute W6 interval | 4,456 s | 74.2667 m | timebox | `e21598f6+sha256-3e5284fd56fd33f7` |
| exp-053 | one 150-minute first-wave lane | 738 s | 107.8333 m | guard | `909efafa+sha256-e31abda6ce13df47` |
| exp-054 | one target-blind 150-minute first-wave lane | 5,940 s | 99 m | criterion | `909efafa+sha256-9b503050115a5a48` |
| exp-055 | one fixed 15-minute W6 cell | 0.72 s | 92 m | criterion | `909efafa+sha256-9c90a04e5691f168` |
| exp-056 | one fixed 356-minute elapsed lease | 21,360 s | — | timebox | `11ce70ee+sha256-f45227508b28f377` |
| exp-057 | one 150-minute target-blind BC-138 lane | 1,000 s | 16.6667 m | guard | `11ce70ee` |
| exp-058 | the 360-minute BC-152 $n = 5$ lane of agenda-016 | 11.33 s | — | criterion | — (no engine; exact sympy replay) |
| exp-059 | one fixed BC-148 process-exclusive lease, 08:58Z–09:58Z | 1991 s | 33 m | criterion | `2796174b` |
| exp-060 | Lane B of Agenda 021, BC-200, one core, 07:39Z–09:15Z | 3960 s | 96 m | timebox | `26e8a6e3` |
| exp-061 | Lane A of Agenda 021, BC-197, one core, 07:53Z–09:21Z | 5000 s | 88 m | guard | `5d07a24a` |
| exp-062 | Lane A of Agenda 022, BC-213, one core nominally and three lanes actually, 17:00Z–17:26Z | 1590 s | 24 m | criterion | `ca51821f` |
| exp-063 | Lane B of Agenda 021, BC-201 re-run, one core, 17:36Z–17:52Z | 967 s | 16 m | criterion | `394a0fee` |
| exp-064 | Lane A of Agenda 021, BC-198, one core shared with two lanes, 18:07Z–18:35Z | 1,665 s | 25 m | criterion | `07155377` |
| exp-070 | one 105-minute retained-state leg; no leg 2 before T+2 | 6560.3 s | — | timebox | `04e6a2ce` |
| exp-071 | three 540-second screens plus, if eligible, two matched 2,520-second arms | 491.5 s | — | criterion | `04e6a2ce` |
| exp-110 | one frozen core side, source replay and candidate replay | 29.86 s | — | criterion | `48a161ba` |
| exp-111 | one frozen core side above the lost corner event, source replay and candidate replay | 30.58 s | — | criterion | `aeb683d5` |
| exp-113 | one 60-second producer and one separate 60-second replay | 28.79 s | — | criterion | `e70458a9` |
| exp-114 | one 10-second producer and one separate 10-second receipt/witness replay | 2.46 s | — | criterion | `e45c8a63` |
| exp-115 | one 30-second producer and one separate 30-second file replay | 1.80 s | — | criterion | `cf299e6c` |
| exp-116 | one 150-minute cooperative scalar invocation; separate exact verification | 3559.45 s | — | saturation | `4d305597` |
| exp-117 | one ten-second producer and one independent ten-second replay; both accepted | 0.37 s | — | criterion | `cf0f4d4c` |
| exp-118 | one 2100-second total target cap and one 1200-second shared verification cap; unlaunched | 0 s | — | dependency | `46f38ab4` |
| exp-119 | one ten-second producer and one independent ten-second reader; both accepted | 0.67 s | — | criterion | `bdc68784` |
| exp-120 | one ten-second producer and one independent ten-second reader; both accepted | 0.26 s | — | criterion | `57ad0dea` |
| exp-121 | one ten-second producer and one independent ten-second reader; both accepted | 0.11 s | — | criterion | `961d9923` |
| exp-122 | one thirty-second producer and conditional ten-second independent reader | 0.20 s | — | criterion | `c4a69e3e` |
| exp-123 | one fifteen-second producer and conditional ten-second independent reader | 0.21 s | — | criterion | `3ea8e346` |
| exp-124 | one thirty-second producer; conditional reader not invoked | 0.84 s | — | criterion | `a75d751a` |
| exp-125 | one producer per band; only diagonal reader invoked | 1.90 s | — | criterion | `7daa7c55` |
| exp-126 | one60-second scientific child; no reader invoked | 4.49 s | — | criterion | `7daa7c55` |
| exp-127 | one120-second scientific child; no reader invoked | 0.25 s | — | criterion | `3bec06e2` |
| exp-128 | one60-second independent checker plus2-second termination grace | 1.12 s | — | criterion | `a94e57fe` |
| exp-129 | one proposer and conditional reader; each TERM at 60 s, KILL up to 2 s later; neither invoked | 0 s scientific | — | dependency (guard) | `d6f0c403` (engine push passed; protocol admission failed) |
| exp-130 | three exact class-program decisions on end-band unions, one worker at load 8 | 2231 s | — | criterion | `f010f32f` |
| exp-131 | eleven replay rows and the nine-point controls, one worker at load 8 | 1870 s | — | criterion | `f010f32f` |
| exp-132 | the interval reader’s cover, exact re-decision of 184,756 leaves and 17,551 discards, 6,000 sampled poses | 253.6 s | — | criterion | `d04205fb` |
| exp-133 | the free, four-bound and priced column-generation measures swept exactly, and the bounded dual’s floor | 3813 s | — | criterion | `22884081` |
| exp-134 | one 30-minute pricing process and two-second TERM grace; uninvoked | — | — | — | `82df41bd` |
| exp-135 | two sequential 120-second arms; stopped at separator guard | 2.54 s | — | guard | `513d3831` |
| exp-136 | same fixed support/directions; repaired separator | 3.06 s | — | criterion | `03d2925e` |
| exp-137 | one exact sharedproducer, five-minute limit | 53.38 s | — | criterion | `223c969d` |
| exp-138 | same producer as137; no duplicatecharge | 0 s | — | criterion | `223c969d` |
| exp-139 | exact181-direction replay | 18.65s wall | — | — | criterion |
| exp-140 | four-arm pilot stopped at point round60 | 15.98s wall | — | — | timebox |
| exp-141 | independent complete receipt audit | 55.70s wall | — | — | criterion |
| exp-142 | completed one-owner comparison | 24.54s wall | — | — | criterion |
| exp-143 | completed four-owner comparison | 9.12s wall | — | — | criterion |
| exp-144 | complete exact five-dot replay | 28.95s wall | — | — | criterion |
| exp-145 | one five-minute guarded replay | 39.06s | — | criterion | `c59d28a7` |
| exp-146 | one five-minute guarded constructor | 25.69s | — | criterion | `91575889` |
| exp-147 | one 120-second external process; 60-second internal guard after input loading | 40.88s | — | criterion | `e72102e1` |
| exp-148 | one five-minute process; shared 240-second internal and 60-second seed guards | 74.03s | — | timebox | `3bbb6987` |
| exp-149 | one five-minute external process; 240-second internal guard after input loading | 11.41s | — | criterion | `5600c0fb` |
| exp-150 | one 120-second external process; 90-second internal guard after input loading | 9.01s | — | criterion | `49b6d6ff` |
| exp-151 | one 300-second external process; 240-second internal guard | 13.45s | — | criterion | `c8cd38da` |
| exp-152 | one 60-second external process; 30-second internal guard | 9.84s | — | criterion | `0a4fe687` |
| exp-153 | one300-second external process; shared240-second internal guard | — | 22.36s | complete negative prefix | criterion |
| exp-154 | under an hour, as registered | 356.1 s | — | criterion | `67ccd16b` |
| exp-155 | retrospective registration of one completed bounded lane; no new target allowance | 6713.2s additive reported | — | criterion | `7ccb679c` |
| exp-156 | one 90-second scientific allowance inside one 120-second supervised process plus two-second grace | 0.4452s scientific | 20.6281s external command wall, including mandatory in-process readback and supervision | criterion | receipt: 8.6396s source replay and 9.0848s pre-readback publication clock; later Astra receipt audit: 9.26s separate review work; H-158 unresolved |
| exp-157 | one fixed disclosed candidate; no search clock | — | 1.92s external replay wall | criterion | source-bound receipt at `81898608`; independent 377-row audit separate |
| exp-158 | one all-chart invocation, at most 30 minutes after controls | — | — | not started | source and control admission pending; no target charge |
| exp-159 | one source-bound literal target invocation; no pose sweep or retry | 0.16s | — | criterion | execution head `f27c8ec7`; independent 377-atom and D4 audit retained |
| exp-160 | one admitted retained exp-158 receipt; zero new charge sweeps | — | — | not started | future receipt-only H-162 comparison; source admission remains separate |
| exp-161 | one overnight target after this registration; 3h once the producer exists | — | 10806s | timebox | encode-only timeout 2026-09-18; no JSON; no --search |
| exp-162 | Session-140 research wall to 06:42Z; one probe family per ranked n | — | 14280s | timebox | leftover n=20 19.910044; leftover n=12 12.091168; T-028 off-sweep |
| exp-163 | Session-141 first leftover n=18 probe | 702s | — | criterion | T-029 RETAINABLE |
| exp-164 | Session-141 n=20 971/200 four-grid plus windows 7 | 2516s | — | timebox | 19.857588 unconverged; no freeze |
| exp-165 | Session-141 n=20 243/50 four-grid plus windows 7 | 1269s | — | timebox | 19.887914 unconverged; no freeze |
| exp-166 | Session-141 n=32 29/5 seedless auto plus windows 5 | 1206s | — | timebox | 29.803318 unconverged; no freeze |
| exp-167 | Session-141 n=31 57/10 seedless auto plus windows 5 | 1285s | — | timebox | 28.331329 unconverged; no freeze |
| exp-168 | Session-141 n=30 559/100 seedless auto plus windows 5 | 1213s | — | timebox | 27.178193 unconverged; no freeze |
| exp-169 | Session-141 n=26 513/100 seedless auto plus windows 5 | 1209s | — | timebox | 25.000000 unconverged; no freeze |
| exp-170 | Session-141 n=27 525/100 seedless auto plus windows 5 | 1201s | — | timebox | 25.000000 unconverged; no freeze |
| exp-171 | Session-141 n=29 548/100 seedless auto plus windows 5 | 1180s | — | criterion | freeze 26.0409395; interval refused |
| exp-172 | Session-141 n=45 684/100 seedless auto plus windows 5 | 1254s | — | timebox | 42.137360 unconverged; no freeze |
| exp-173 | Session-141 n=44 675/100 seedless auto plus windows 5 | 1300s | — | timebox | 41.236782 unconverged; no freeze |
| exp-174 | Session-141 n=19 481/100 T-020 four-grid plus windows 7 | 1285s | — | timebox | 19.111435 unconverged; crossed 19 |
| exp-175 | Session-141 n=12 793/200 T-017 auto plus windows 7 | 1222s | — | timebox | 12.067502 unconverged; crossed 12 |
| exp-176 | Session-141 n=12 397/100 T-017 auto plus windows 7 | 1213s | — | timebox | 12.097146 unconverged; crossed 12 |
| exp-177 | Session-141 n=19 241/50 T-020 four-grid plus windows 7 | 1257s | — | timebox | 19.224565 unconverged; crossed 19 |
| exp-178 | Session-141 n=12 793/200 T-017 four-grid plus windows 7 | 1217s | — | timebox | 12.066995 unconverged; crossed 12 |
| exp-179 | Session-141 n=18 4679/1000 T-029 auto plus windows 5 | 494s | — | criterion | T-030 RETAINABLE |
| exp-201 | 1.25e9 pair tests per chain, 8 chains, 5 seeds | 2681.0 s | 95 m | criterion | `9ae7700` |
| exp-202 | 1.25e9 pair tests per chain, 8 chains, 5 seeds, 11 cells | 3663.0 s | 60 m | criterion | `9ae7700` |
| exp-203 | 400,000 steps per anneal, 5 seeds, 5 cells | 2349.0 s | 25 m | criterion | `9ae7700` |
| exp-204 | 20 refined optima per seed, seeds 1-5 | 4871.0 s | 40 m | criterion | `9ae7700` |
| exp-205 | 1.25e9 pair tests per chain, 8 chains, 5 seeds, 11 cells, two arms | 4281.0 s | 45 m | criterion | `9ae7700` |
| exp-206 | 48 to 95 solver calls per ratchet run, 28 runs over two arms | 937.0 s | 95 m | criterion | `ffa6d01` |
| exp-207 | 900 s harness default, in the recorded command; 39,871 of 40,000 seeds at $n = 5$ | unrecorded | unrecorded | dependency: timing receipt lost (D-067) | `e9d13c1d` (mapped source) |
| exp-208 | 900 s harness default per run, in the recorded command | unrecorded | unrecorded | dependency: timing receipt lost (D-067) | `88d452f1` (mapped source) |
| exp-209 | not recorded | unrecorded | unrecorded | dependency: timing receipt lost (D-067) | `f91fc7d4` (mapped source) |
| exp-210 | 900 s harness default, in the recorded command | unrecorded | unrecorded | dependency: timing receipt lost (D-067) | `d3c3a778` (mapped source) |
| exp-211 | 24 deterministic trajectory cells shared with exp-212 | shared; no duplicate charge | — | criterion | `9cca493c17ab61d5efb3e1032f32c54a9b87320e` |
| exp-212 | 48 deterministic trajectory cells | 86.689 s | — | criterion | `9cca493c17ab61d5efb3e1032f32c54a9b87320e` |
| exp-213 | One run of at most 2400 s, polish, two readers | 1583 s | — | error | `8d8eed3c` |
| exp-214 | One run of at most 2400 s and the gate or the readers | 80 s | — | criterion | `8d8eed3c` |
| exp-215 | One run of at most 3600 s and the gate | 3754 s | — | timebox | `8d8eed3c` |
| exp-216 | One Fable lane, one Opus port, one Fable review | 39 s | — | criterion | `8d8eed3c` |
| exp-217 | Runs beside exp-216 on the same tool | 16 s | — | criterion | `8d8eed3c` |
| exp-218 | One run of at most 2400 s plus polish and two readers | 1639 s | — | criterion | `8d8eed3c` |
| exp-219 | One run of at most 2400 s, then the gate | 307 s | — | criterion | `8f4eca7d` |
| exp-220 | One run of at most 2400 s, then the gate twice | 263 s | — | criterion | `ea7ea453` |
| exp-227 | About four hours of derivation and exact LPs | 446 s | — | criterion | `04e08a00` |
| exp-228 | About three hours; census 41 + 21 min | 3720 s | — | criterion | `84e41069` |
| exp-229 | One or two runs of at most 3,600 s, then the gate | 6414 s | — | criterion | `69dac09a` |
| exp-230 | About 90 minutes per leg; three legs | 9000 s | — | timebox | `69dac09a` |
| exp-231 | 3,300 s frozen run plus two capped resumes | 23827 s | — | timebox | `821b0e30` |
| exp-232 | One night on 9 workers, then the reader | 16764 s | — | criterion | `7b4847aa` |
| exp-233 | 345 minutes on one process | 7941 s | — | criterion | `7b4847aa` |
| exp-234 | 150,000 nodes per subtree, eighteen boxes | 11264 s | — | criterion | `42d52c38` |
| exp-235 | 90 seconds per command; 600 seconds total | 7.91 s | — | criterion | `bacacdd15` |
| exp-236 | 90 seconds; one worker | 1.13 s | — | criterion | `74480b0a` |
| exp-237 | producer90s and checker90s; one worker | 0.76 s | — | criterion | `b3e5e1526`; producer 0.67s, checker 0.09s |
| exp-238 | 180 seconds; one worker | 43.45 s | — | criterion | `f77b3e0a7`; symbolic25.80s, interval and formatting16.42s |
| exp-239 | 180 seconds; one worker | 41.80 s | — | criterion | `b34801483`; symbolic24.51s, interval andformatting16.09s |
| exp-240 | 30 seconds; one worker | 0.35s | — | criterion | Full independent census agreement; geometry exclusions remain open |
| exp-241 | 30 seconds; one worker | 0.14s | — | criterion | IndependentcompleteD4census; no geometricexclusion |
| exp-242 | 300 seconds; one worker | 30.3 s | — | criterion | `2fbf8d293`; clean replay of run-001, identical outputs |
| exp-243 | 900 seconds; two workers | 133 s | — | criterion | `1a8a5e4a5`; one-sided pilot, clean replay identical |
| exp-244 | 600 seconds; one worker | 15.2 s | — | criterion | `e91bd8597`; clean run at 603d5cb3, 93 cells |
| exp-245 | 60 seconds; one worker | 0.75 s | — | criterion | `603d5cb36`; clean run, receipt byte-identical to the lane’s |
| exp-246 | 60 seconds; one worker | 0.77 s | — | criterion | `e1f8b14b4`; clean run at 603d5cb3 |
| exp-247 | 120 seconds; one worker | 1.0 s | — | criterion | `0dabde129`; clean run at 37b5fc2f |
| exp-248 | 900 seconds per run; one worker | 27.4 s | — | criterion | `9c26793c1`; two clean runs at f8c1246b |
| exp-249 | 1800 seconds per run; one worker | 2055.6 s | — | criterion | `15df68ab1`; two clean runs at 15df68ab |
| exp-250 | 7000 seconds per verification; one worker | 836.0 s | — | criterion | `fd2c9602e`; two full verifications, at fd2c9602e and ae4f5fb4 |
| exp-251 | 7,000 s per kernel target and 4,000 s per verification; one worker per job | 9285.0 s | — | criterion | `488c72d77`; lane K’s list ended at 10,173, exp-256’s `s182-bc427-t4` fixed the verdict; W2 review confirmed with corrections |
| exp-252 | 7,000 s per state and 4,000 s per verification, one worker per job | 12041.0 s | — | criterion | `dfd38187c`; five of the ten counted draws closed; W2 review confirmed with corrections |
| exp-253 | 7,000 s per state and for the control, 4,000 s per verification, one worker each | 11768.0 s | — | criterion | `3396efda0`; two of the four frozen states closed, the other two admitted after the verdict; W2 review confirmed with corrections |
| exp-254 | 7,000 s per target and 4,000 s per verification; one worker per job | 7543.0 s | — | criterion | `72c343904`; eight of ten closed and admitted, two at the round cap |
| exp-255 | 3,600 s per shard under a 3,900 s hard timeout, one or two workers | 13549.0 s | — | criterion | `f7b45bdbb`; 95 of 95 orbits searched, none placed |
| exp-256 | 7,000 s per target and 4,000 s per verification; one worker per job, two workers | 11095.0 s | — | criterion | `340e92b84`; two of ten run closed, the arity-7 line to 8,191; targets 11 to 16 not run |
| exp-257 | 7,000 s per state and 4,000 s per verification; one worker per job, two workers | 33313.0 s | — | timebox | `8464ffcfe`; 24 of 27 counted draws closed; u29 admitted after the verdict; resumes at u31 |
| exp-258 | 7,000 s for the state and 4,000 s for its verification; one worker | 850.0 s | — | criterion | `7ea2ee322`; draw 31 closed and admitted; BC-428’s draw list complete |
| exp-259 | 120seconds; oneprocess | 2.232s retained successful phase; failed publication timing unavailable | — | criterion | `68a924c65` |
| exp-260 | 540seconds including controls; oneworker | 8.389s | — | criterion | clean `8f7b60276`; numerical inconclusive |
| exp-261 | 180seconds combined generation/replay | Timed extra replay 0.58s; production/first replay uninstrumented | — | criterion | clean `bd391f851`; finite check and replay pass |
| exp-262 | 180seconds combined generation/replay | 3.87s | — | criterion | clean `513adb1bf`; replay refusal retained |
| exp-263 | 180seconds combined production/replay | 6.29 s | — | criterion | `76e2830b4` |
| exp-264 | 180seconds combined generation/replay | 5.67 s | — | criterion | `76e2830b4` |
| exp-265 | 900s production;300s fresh replay;4096MiB | 0.73 s | — | error | `0fac86f9f` |
| exp-266 | 120s prefix;60s replay;1200s tail;900s fullverify | 339.78s combined shell | — | criterion | clean `65fc5dcbd`;10.87s prefix/223.20s producer+selfcheck/105.71s fresh |
| exp-267 | 180s combined production/fresh replay | 6.60s | — | criterion | clean `65fc5dcbd`; conditional exact cone |
| exp-268 | 900s production;300s fresh replay;4096MiB | 551.28s combined shell | — | criterion | clean `7f5bacffd`;422.24s production/129.04s fresh replay |
| exp-269 | 180s combined generation/fresh replay | 92.16s | — | criterion | clean `11573546d`; conditional positive cone |
| exp-270 | 180s combined generation/fresh replay | 1.08s | — | criterion | clean `549c79b65`; conditional independent coarse-domain floor |
| exp-271 | 900s full standing verifier;4096MiB sampled RSS | 180.51s | — | criterion | clean `11573546d`; standing fullPASS before ordinaryadmission |
| exp-272 | Parent180s including freshchild60s;TERM180/KILL190 | 11.23s | — | Accepted | Actualprefix readiness,49bounds retained; geometricunresolved, zeroadmission |
| exp-273 | One180s combinedinventory+fresh/190KILL;4GiBsampled | 10.49s | — | criterion | clean `3575c02a7`; conservative all17 dependencies, no reduction |
| exp-274 | Prefix120+60;producer1200/fresh900/standing900 | 554.12s summed supervision | — | criterion | clean `3575c02a7`; unchangedrecipe oneorbit fullstandingadmission |
| exp-275 | Combined180s generation+fresh/190KILL | 1.21s | — | criterion | clean `3575c02a7`; fixed numericcap, no capture or relabel |
| exp-276 | Input60s/production900s/fresh300s;4GiBsampled | 249.36s summed supervision | — | criterion | clean `5694a21f7`;175.86083s production/66.47918s fresh; readiness only |
| exp-277 | Parent600s includingclean child300s;4GiBsampled | 164.51s | — | criterion | clean `491782972`;49bounds/17endpoint readiness, geometricunresolved |
| exp-278 | Parent600s includingchild300s;4GiBsampled | 4.32s | — | error | clean `836e919e0`; early childrefusal, detailedcause lost; no mathematicalverdict |
| exp-279 | Parent600s/child300s;4GiBsampled | 4.23s | — | error | clean `06c814112`; retained step0 hull16 vs48refusal |
| exp-280 | Parent600s/child300s;4GiBsampled | 106.49s | — | criterion | clean `90d6e4c94`; full16step PASS_STALL, noadmission |
| exp-281 | Construction60s/fresh60s inside120s;4GiBsampled | 1.11s incomplete | — | Input rational ceiling | No gain evaluation, propagation or mathematical verdict |
| exp-282 | Construction60s/fresh60s inside120s;4GiBsampled | 8.39s | — | Conditionalgain accepted | 3closedpieces/96planes/5newpoints; no propagation or exclusion |
| exp-283 | Production600s/fresh300s inside900s;4GiB sampled | 8.44s | — | error | Clean c785d7156; premise-schema refusal before scientific initialization |
| exp-284 | Production600s/fresh300s inside900s;4GiB sampled | 619.36s | — | timebox | Complete16 candidate; fresh300s source deadline, no accepted conditional child |
| exp-285 | Construction60s/fresh60s inside120s;4GiB sampled | 20.74s | — | criterion | Completed finite criterion-miss; unsplit/allfour unresolved, no284geometry |
| exp-286 | Construction60s/fresh60s inside120s;4GiB sampled perprocess | 20.73s | — | criterion | Completed finite criterion-miss; all18pieces uncovered, no284geometry |
| exp-287 | Construction60s/fresh60s inside120s;4GiB sampled perprocess | 1.11s | — | criterion | Fixedfirstcandidate containment miss; ownstrict/foreignavoid pass |
| exp-288 | Construction60s/fresh60s inside120s;4GiB sampled perprocess | 1.12s | — | criterion | Accepted wall-first one-square relaxation |
| exp-289 | Construction120s/fresh120s inside240s;4GiB perprocess sampled | 3.51s | — | guard | Clean target-source cd82d75f4;64-piece row ceiling; freshunstarted |
| exp-290 | NONE180s/PHASES180s inside370s;4GiB perprocess sampled | 234.14s | — | criterion | Diagnostic equivalence; no optimization gain |
| exp-291 | Construction120s/fresh120s inside240s;4GiB perprocess sampled | 106.93s | — | criterion | Input-only representation amendment; same regional PRIMARY |
| exp-292 | Construction120s/fresh120s inside240s;4GiB perprocess sampled | 106.65s | — | criterion | FullsquareSAT/minimizerwallsecondary; no changedinput/domain |
| exp-293 | Construction180s/fresh180s inside360s;4GiB per process sampled | 151.778s | — | criterion | Fresh complete point miss; regional skipped |
| exp-294 | STAGES180s cooperative;TERM190/KILL200;4GiB per process sampled | 108.621s | — | criterion | Full same-object diagnostic replay; no speed gain |
| exp-295 | Construction180s/fresh180s inside360s;4GiB per process sampled | 23.770s | — | criterion | Source d68a; both point children remain open; regional skipped |
| exp-296 | Construction60s/fresh60s inside120s;4GiB per process sampled | 28.142s | — | criterion | `65dbccbc`; conditional necessary-domain restriction only |
| exp-297 | Construction180s/fresh180s inside360s;4GiB per live process sampled | 233.753s | — | criterion | a01f9adf; primaryMISS, secondary22-row region |
| exp-298 | Eight180s replay leases inside1440s;4GiB per live process sampled | 738.165964s | — | guard | Six complete exact-parity replays; RSS sample timeout; cleanup true; no gain |
| exp-299 | Construction60s/fresh60s inside120s;4GiB per live process sampled | 36.985s | — | criterion | 06168fc3; regional25 transfer; globalscopefalse |
| exp-300 | 180s construction plus180s fresh; outer360s and4GiB per live process | 73.193379s | — | criterion | Complete wider operator miss; old11/32 retained |
| exp-301 | 180s construction plus180s fresh; outer360s and4GiB per live process | 107.680302s | — | criterion | Complete tiny operator miss; old25/64 retained |
| exp-302 | Construction180s/fresh180s inside360s;4GiB sampled per live process | 81.924603s | — | criterion | Fresh case-union restriction only; no guard exclusion |
| exp-303 | Construction120s/fresh60s inside180s;4GiB sampled per live process | 19.484242s | — | criterion | All95 normalized relaxation survivors; no ordinary admission |
| exp-304 | Construction60s/fresh60s inside120s;4GiB sampled per live process | 2.043806s | — | criterion | Complete95 envelope miss; theorem inherited |
| exp-305 | Construction180s/fresh180s inside360s;4GiB sampled per live process | 97.158146s | — | criterion | Verified per-case progress but no combined gain; no per-case fixed-point claim |
| exp-306 | Construction60s/fresh60s inside120s;4GiB sampled per live process | 120.137277s | — | guard | Incomplete construction; no certificate or architecture verdict |
| exp-307 | Construction60s/fresh60s inside120s;4GiB sampled per live process | 10.257994s | — | criterion | Source-defined finite pass; no added loss or global admission |
| exp-308 | Construction60s/fresh60s inside120s;4GiB sampled per live process | 89.487275s | — | criterion | Complete fresh method miss; all95 survive; no census or bound change |
| exp-309 | Construction30s/fresh30s inside60s;4GiB sampled per live process | 3.0044 s | — | criterion | `d91cc22f`; complete metadata projection with matching fresh payload; no admission or speedup claim |
| exp-310 | Two30s header phases inside60s;4GiB sampled per live process | 4.170 s | — | criterion | Both HEADER_ONLY_PASS; no FULL or admission |
| exp-311 | Bounded native acquisition and unsampled FULL replay | 480.468 s FULL | — | guard | Acquisition separately 78.944 s; monitor interruption, no FULL verdict |
| exp-312 | Fixed saved-pose incircle discriminator | 2.058 s | — | criterion | All fixed poses rejected; no ordinary exclusion |
| exp-313 | Exact whole-cell P8 projection diagnostic | 1.458 s | — | criterion | 102 proper pair constraints; diagnostic only |
| exp-314 | Exact whole-cell disk projection diagnostic | 1.752 s | — | criterion | 114 proper pair constraints; diagnostic only |
| exp-315 | Construction120s/fresh120s; outerTERM240/KILL250; sampled4GiB per live process | 2.479017708043102 s | — | guard | `a056038e4`; original r3 frame refused, fresh unstarted |
| exp-316 | Construction120s/fresh120s; outerTERM240/KILL250; sampled4GiB per live process | 4.9302544590318576 s | — | criterion | `0f97f908d`; fresh endpoint calibration, no first8/exclusion/admission |
| exp-317 | One full verification per certificate under each verifier, about 1.9 CPU-hours per Python pass; 5,400 s per verification | 3,337 s | — | criterion | clean `3213d651b`; Rust and forward replay at `6a0499ba4` |

### What the 246 rounds jointly establish

The 246 rounds use 2512.1 agent-minutes and 5883.1 wall-minutes under the campaign’s
retained effort accounting.
The never-invoked exp129 adds no scientific result or execution time.
Exp-114 contributes 2.46 seconds of target/replay effort; its readiness work is recorded
separately in Session089.

**The numerical basin event trust boundary now retains complete declared blocks through
$n = 8$ plus one bounded $n = 9$ performance event; exact component controls pass only
at $n = 3$ and $n = 4$.** Exp-018 through exp-020 retain twelve independently valid
historical v2 poses at $n=3$ through $n=5$, including four at the proved $n=3$ and $n=4$
optima, but D-165 correctly remains recorded on those artifacts.
Exp-021 adds one v3 $n=3$ event whose 2,037 fixed-point evaluations are all retained and
settled, whose pose independently verifies, and whose admissibility claim replays.
Exp-022 completes the four-seed v3 block at 4/4 admissible: three endpoints reach side 2
and one reaches the valid nonoptimal side 2.362735797795. These events are evidence for
the producer contract and terminal outcomes, not terminal-component counts.
Exp-032 freezes the missing evidence rule: the complete exact $n = 3$ quotient is one
interval across four geometric keys and two contact signatures, and the complete exact
$n = 4$ quotient is one point.
All current f64 events remain unresolved because none carries an exact
component-membership witness.
Exp-033 adds the first exact relation between sampled $n = 5$ source poses: after one D4
action and relabelling, two different golden keys share a one-dimensional fixed-angle
optimal face at side $1 + 5\sqrt{2}/4$. It does not assign a full terminal component.
Exp-034 embeds that face in an exact two-parameter angle-and-slide sheet.
Exp-035 then retains six exact active-system matrices across A, the interior, and B and
verifies a non-sheet direction against every row.
Exp-036 proves that displayed direction cannot be a nonlinear path tangent: the only two
nearby pair $(3,4)$ owner-axis branches have exact second-order obstruction margins.
Exp-038 then certifies the complete first-order inventory and both pointed-quotient face
vectors. This strict linearized-versus-true-tangent gap and finite inventory do not
classify transverse or mixed nonlinear realization or assign a component.
Exp-039 exactly continues four release classes through twelve sharp fixed-angle paths in
one connected five-dimensional cell-local LP-optimal position polytope.
Both owner branches carry positive structurally derived first-order stresses on those
paths. This does not make every point of the polytope stationary, certify an A-to-B
stationary path, classify R4, R5, -W, or mixed-angle directions, or assign a terminal
component. Exp-023 reaches proved side 2 on three of four n=4 starts and preserves the
fourth event’s post-check rejection.
That stop exposed D-171: two rows were already outside the screen before an argmax-only
retry. Exp-024 applies one complete offending-set retry and reaches side 2 on all four
starts, with 14,301 of 14,301 evaluations settled and all four events admissible.
Exp-025 extends the unchanged event path to $n=5$: all four starts independently replay,
all 14,219 fixed-point evaluations settle, and the run observes three descriptors at two
nonoptimal side values.
Those descriptors are not component identities, and none of the four starts finds the
proved optimum. Exp-026 then finds the next retention boundary: three $n=6$ events reach
side 3 and replay, but seed 3 fails independent validity and is censored when event
validation raises before writing it.
D-183 now routes independently invalid endpoints through the same atomic retention path
as every other terminal outcome.
Exp-027 retains all four starts: three admissible side-3 events and one independently
valid, non-admissible time-budget stop at side 3.040392660291. The earlier invalid
endpoint does not reproduce because open D-126 makes wall-clock-limited work
load-dependent; neither round supports frequency or component claims.
Exp-028 retains four independently valid $n=7$ outcomes but only one converges; three
carry typed time-budget stops.
This validates the event path at $n=7$ while showing that the ten-second cell is already
too censored for landscape statistics.
Exp-029 retains four independently valid $n=8$ outcomes: one admissible side-3 event,
one typed unsettled cell-cycle stop, and two typed time-budget stops.
Its bounded cost audit measures median four-event independent screening at 0.000684
seconds and canonical key computation at 0.004956 seconds, versus 38.004 seconds of
retained quench wall.
Canonicalization is therefore not yet the event-loop bottleneck at n=8, while the 3/4
typed-stop rate again bars landscape statistics.
Exp-030 retains one independently valid $n=9$ time-budget stop and completes the frozen
command in 21.36 seconds, below its 30-second profile trigger.
Median one-event keying costs 0.001074 seconds versus 20.062 seconds of quench wall, so
canonicalization remains negligible at n=9. This one censored event is a performance
control, not an n=9 landscape sample.
The blind random-start size ladder stops after n=9. A source-bound n=10 entry point now
reconstructs the published Göbel pose from the retained fixture, records its source URL,
replays deterministic perturbations, and retains typed failure.
A one-second smoke run reaches a valid endpoint at the proved side but times out before
producer convergence.
Exp-031 then converges on all four preregistered perturbations: every endpoint validates
and replays, all 6,631 fixed-point evaluations settle, and the maximum proved-side error
is $2.221 \times 10^{-15}$. This is a local known-answer control, not a random-search or
component claim. The exact small-moduli controls remain valid; component identity is the
next blocked layer. The $n=12$ calibration returns exactly $4.0$, but that is not a
known-answer guard. The runner’s full-pose independent verification boundary is repaired
but not closed under [D-044](defects.md): a scored line must carry the pose, `record`
re-checks the archived geometry in a separate process before writing a round, and an
independent review on 2026-09-03 reproduced every refusal.
That review returned BOUNDED-CAVEAT, and the record now names why — the float screen
still demands an exact zero overlap where the source finding asked for an independently
bounded one, and `record` never binds the lines it scores to the bytes the child
verified. A producer-reported overlap scalar still does not close it.

**Trump’s exact pose is locally isolated.** Exp-013 retains all 512 raw active-feature
selections as 128 derivative-distinct matrices.
Every matrix has exact rank 33 and a strictly positive exact $Q(u)$ stress, so every
branchwise fixed-side linearized cone is zero.
A finite-branch subsequence argument upgrades that result to local isolation and strict
local side optimality in the anchored pose–side chart, modulo finite symmetries.
It does not prove global optimality or give an explicit isolation radius.

**Goebel’s $n = 5$ optimum is locally rigid at fixed side, and that is a first-party
result.** Exp-058 registers the BC-152 proof packet: an intrinsic half-angle chart
injective on all of $R^{15}$, all 400 elementary wall-corner and pair inequalities
classified by exact sign (confirming the agenda’s 16/64 and 4/6 counts with no
discrepancy), a neighbourhood cut out by 128 strict sign conditions on which the local
feasible system is exactly the twenty active rows, T-012’s 28 Farkas certificates and
self-stress replaying on the chart with `w · q_chart = -2√2 < 0`, and an order-`2m`
coefficient induction that contradicts a nonconstant analytic feasible arc.
`H-060` is **confirmed** on `BC-153`’s independent review, which returned PASS on
2026-09-03 against a criterion frozen before the target work and met as written: the
reviewer replayed the instrument from clean roots under both interpreters and got this
chart’s neighbourhood back exactly, and rebuilt every exact quantity from scratch in
code sharing nothing with the author before accepting each step from nonisolation to the
second-order contradiction.
What is established, exactly: for $s = 2 + \sqrt{2}/2$ and Goebel’s labeled pose $P^0$
in $C = (\mathbb{R}^2 \times S^1)^5$, $P^0$ is an isolated point of `Feas(s)`, so no
nonconstant continuous feasible path leaves it and no sequence of distinct feasible
poses converges to it — hence rigid at fixed side in the catalogue’s sense.
Registered as `T-014` at `V3`/`C5`, apparently-novel at `S3`: the exact quantities are
machine-confirmed here, the curve-selection lemma and the induction that close the
argument are an audited proof, and no instrument decides isolation — `isolation_decided`
is false unconditionally, by design.
Not claimed: an isolation radius, the side as a variable (false, X-007), global
uniqueness, any other $n = 5$ optimum, applicability of Connelly–Whiteley as stated, or
novelty of method. Exp-034’s two-parameter feasible family is not a counterexample: it
lives at side $1 + 5\sqrt{2}/4$, disjoint from the feasible set at Goebel’s side, and
X-012 runs it as the `C8` control on which the instrument must refuse a receipt.
Six gaps stay named and none is a condition of the pass — the printed BCR page behind
the curve-selection citation is still unread, and the review replaces it with a
derivation from primary-text Basu–Pollack–Roy plus the one-variable Puiseux fact rather
than closing it. The corroborating second-order-sufficiency proof in the packet reaches
the same conclusion from weaker hypotheses and discharges nothing, because acceptance
was preregistered on the curve-selection route.

**The optimal configuration spaces at $n = 3,4$ are now exact controls.** Exp-014 proves
that $F_3(2)$ is two labelled circles, its `S3` quotient is one circle, and its
$D_4 \times S_3$ quotient is an interval whose corner endpoint changes the active
signature and whose midpoint only changes the stabilizer.
Exp-015 proves that $F_4(2)$ is 24 isolated labelled grids and both declared quotients
are one point. Arbitrary rotations add no side-2 configurations in either case.
Generation plus complete replay costs 1.28 wall seconds, so both controls belong in
every gate. H-032 remains open at $n = 5,6$.

**The published $n = 11$ lower-bound proof is false as printed.** Exp-016 exactly
certifies an open box of side $10001/10000$ that fits Stromquist’s claimed container and
strictly avoids all twelve printed Figure 14 points.
This rejects the registered five-node H-010 conjunction but not the numerical lower
bound itself.

**The numerical lower bound now has an independent exact certificate.** Exp-017 moves
only Figure 14 point `G.x` from `.8` to `.79` and exactly certifies the complete
five-node argument. Its 18-cell Figure 13 cover plus four Klein-four-related exceptions,
26-face repaired Figure 14 tiling, exact lemma premises, and $3+9$ count prove
$s(11) \ge 2 + 4/\sqrt{5}$. This source-distinct computer-assisted result is not
attributed to Stromquist, is not externally peer-reviewed, and does not close the gap to
Trump.

**The tested class-bracketing refiner separates the proved controls from the target.**
It takes the tested $n = 5$ and $n = 10$ starts to $10^{-15}$ and leaves the tested
$n = 11$ starts at $6 \times 10^{-2}$. That makes proposer quality the next empirical
bottleneck; it does not certify general local optimality or finish the quench contract
(D-052).

**The $n = 11$ failure is consistent with an exploration problem.** Five annealer seeds
land in a band five times narrower than the remaining gap and the local quench improves
those tested starts by only 1.3×. Starting near Trump’s reference, the default schedule
moves far away; that is refinement evidence, not a certified basin-membership test.

**Two rounds have been re-read by later ones.** `exp-005`’s finite-quench residual is
now scoped to the tested refiner and no longer called component attraction (D-083).
`exp-003`’s $n = 11$ result is therefore a combined proposer/refinement observation, not
a pure basin-finding diagnosis.

### Known defects in the record

The full log is [`defects.md`](defects.md); these are the ones that bear on reading the
table above.

- **`exp-001`’s archive carries no configurations** and its engine commit was orphaned
  by a rebase ([D-006](defects.md), [D-010](defects.md)). Cite `exp-002`–`exp-004` for
  anything configuration-level.
- **`exp-001` and `exp-006` each record a three-cell sweep as one cell**
  ([D-010](defects.md), [D-017](defects.md)—the second a verbatim repeat of the first,
  because the first fix left no regression check).
  Their numbers stand; the ledger’s sweep coverage misreported them until the successor
  rounds split the cells.
- **[D-021](defects.md) is contained.** Floating-point LP refinement has a noise floor
  of about $10^{-11}$ in the side, and eight rounds sit on it.
  Those numerical results may not claim a difference smaller than the floor.
- **[D-403](defects.md) is contained.** The negative controls run only in the full gate,
  and a pull request runs `--fast`, so a branch can be green on every push while its
  controls rot — six of a hundred and fifty were not firing when this was checked.
  A control that does not fire is worse than an absent one, because the suite reports a
  count that reads as coverage.
  The runner is what saves it: an unmatched anchor is reported rather than skipped, and
  “failed, but not with the expected message” is distinguished from a real firing.
  Moving the suite onto the pull-request surface would push that surface past the point
  where it gets run at all, so what is owed is a cheap anchor-resolution check in
  `--records` rather than a faster suite.
- **[D-405](defects.md) and [D-406](defects.md) are the reassessment auditing itself.**
  `BC-088`’s entry sequenced X-009 on an unmeasured gap claim — the measured spread is
  $0.056$–`0.536`, structured by $k = m^2 - n$, and `devtools/gap_ranking.py` now
  carries it — and `BC-092` was stopped on an enumeration price quoted without its
  artifact and against that artifact’s own isomorph-free decision at $n = 5$. X-010
  carries the corrected sequencing input; the repricing is open on the `x-010` beads.

## The Defect Record

Kept with the same discipline as the experiment record, because the aggregate says
things no individual bug report can.
The log contains 523 defects, [one line each](defects.md), generated from `defects.yaml`
and checked in the gate.

| Class | Count | The system … |
| --- | ---: | --- |
| soundness | 109 | asserted something false about the mathematics |
| validity | 128 | was correct, but the measurement did not bear on the question |
| bookkeeping | 196 | recorded something its own evidence contradicts |
| robustness | 71 | did not finish, or finished only by luck |
| performance | 19 | worked, but cost far more than it should |

One entry is filed under a class it only half fits, and the table reads accordingly.
[D-484](defects.md) carries two defects with a single cause: an escape screen that
finished only when the runner was kind, which is `robustness`, and a behavioural lane
that completed but cost 1020.77 s where 718.52 s was available, which is `performance`
in [D-456](defects.md)’s sense.
It is filed as `robustness`, for the half that took `main` red, so the `performance` row
here reads one low. The entry names that call rather than leaving it implicit; the
alternative was two ids sharing every other field.

[D-502](defects.md) remains open: the implicit local pre-push allocation left a costly
partial reachable-test selection serial until its 900-second command cap.
A ten-worker retry completed below that cap under a different `PACK_JOBS` shape, so it
is an observed workaround rather than a controlled speedup or validation of the proposed
cost-aware allocation.
That allocation remains unimplemented and needs measurement.

[D-521](defects.md) is open: a numerical witness receipt records, as its minimum
clearance and pair gap, a value within the check’s tolerance of the minimum rather than
the minimum, so the receipts understate the violations they report.
At $n = 10$ the receipt records 0 where an exact reading of the printed pose finds four
overlaps;
[the verification-gaps review](docs/project/reviews/review-2026-10-13-verification-gaps.md)
found it, and `think-jtot` owns the fix.

Two observations the log exists to make.

**85 of the 109 soundness defects pointed in the *flattering* direction**, where the
error looks like a success.
That is the dangerous class, and it is the majority of it.

**The automated gate has caught eighty-three defects in 523, and no soundness defect
ever.** Every soundness failure was found by a control cell whose answer was known in
advance, a rule written down before the measurement, a generated view contradicting its
source, or someone reading carefully.
Gates confirm what you already thought to check; these were found by devices built to be
*surprised*. Gate-detected entries here are mechanical process, implementation, or
test-validity failures, found by contiguity, integration, mutation-anchor,
reconciliation, or known-answer checks.
The supported distinction is that the gate has never caught the mathematics being wrong.

**[D-490](defects.md) is contained, and it is the log’s cleanest case of a detector that
fired correctly and said nothing usable.** The Pages job draws the explainer to a PDF
twice and requires the two to agree; on 2026-09-10 they did not, by two bytes out of
786119, and the failure line carried those two lengths and nothing else — no object, no
offset, no kind, and both renders discarded.
It also asserted a cause: that something the page draws was unfinished when it was
captured.
A control on one container changed the PDF by 211351 bytes when the print faces
were omitted, while forty complete renders on that host agreed.
That makes the measured missing-face state a poor match for the observed two-byte delta
on that host; it does not identify the runner’s cause or rule out another readiness
failure. The cause stays open under `think-ptit`; the next occurrence will name the
object or outside-object PDF section containing the first difference.

[D-509](defects.md) is open, and it is D-490 again, past the containment D-490 built: PR
235’s `pdf` job failed on a records-only commit with two equal-length draws differing
inside one untyped deflate stream where the page content streams sit.
Locally, five of 104 page loads placed one prepared-math glyph a fifth of a pixel off
the others’ placement and then printed that placement identically, four prints running,
so drawing each load twice cannot see it.
It is contained on both sides.
`--update` publishes only a document two of up to three page loads drew, and refuses
when no two agree. When the first fresh load does not reproduce the stored PDF,
`--check-artifact` draws up to four loads and passes only if one does and the rest drew
a single other document.
A refusal names the moved `Tm` line.
At the local rate that leaves about one run in 110 refused, against one in eleven
before, and the cause stays open under `think-6dle`.

**[D-489](defects.md) is open, and it is the log’s clearest case of a guard that reads
like soundness and acts like a filter.** `devtools/screen_corner_dual_salvage.py`
screens a retained depth-one family against an owner class’s guaranteed patch and reads
the survivor weight as a weak-duality lower bound on that class’s residual cover value.
Its source predicate requires the source receipt’s `failures` to be exactly
`["K3 total weight at least n"]` — the failure a family records when its total weight is
*below* $n$ — so it accepts only a family that falls short of the mass the bound is made
of, and refuses every proved ceiling family.
Exp137 and exp138 deliberately named a source family about $0.6158$ short of eleven;
exp141 independently confirmed their exact negative results on that source.
Those results remain valid.
They do not establish that no other fractional family obstructs the residual problem, or
that a useful conditional cover exists.
The later X1 screen uses a different mass-eleven family and leaves exact survivor mass
ten on four screened single-corner endpoint-patch relaxations.
Its depth-one survivors obstruct a point cover below ten on those particular domains.

The source guard is still a reuse defect: it must be repaired before admitting a valid
mass-eleven source through that CLI, as tracked by `think-rm5c`. That defect and the
change of source do not reverse exp137/138’s scoped arithmetic.
The corrected
[X-026](packing/campaign/explorations/X-026-what-conditioning-does-and-does-not-buy.md)
separates measured neutrality for the endpoint-patch family from the open questions of
physical owner routing, stronger domains and conditional threshold covers.
Neither a universal conditional-method refutation nor equal reach or runtime follows.

**[D-470](defects.md) records a deferred exhaustive test that still asserted the rung
`T-021` displaced.** The full gate caught the stale transcription after the PR 83 merge;
the test now re-derives its values from the moving certificate pointer.
The optional pre-merge deep gate now exercises the deferred surface; the post-merge
exhaustive tier remains the backstop when that gate is not requested.

**[D-471](defects.md) records three further conflicted-branch CI blackouts.** A branch
whose merge ref GitHub cannot synthesize receives no pull-request workflow run.
The push-triggered `git merge-tree` guard now detects that state after every branch
push; an idle branch can still become conflicted when `main` moves underneath it.

**[D-478](defects.md) records a missing witness for BC-206’s reported cutting floor.**
The value near $10.845594$ at side $3.97$ survives only in a text log.
Its generating family is unavailable for replay after the cutting-screen repairs, so it
is qualified as an unreplayed historical report.
`think-aenh` owns recovery or recomputation with a retained exact witness.

The generated log currently has 68 open entries: 41 `outstanding` and 27 `contained`.
The W9 candidate `think-cyko` owns their systematic risk ordering and bounded repair
waves; the synopsis names the cases that matter to current claims rather than pretending
the examples below are the whole backlog.
[D-406](defects.md) waits on the enumeration repricing X-010 filed.
One older entry is worth naming because refusing was the whole of the available fix:
[D-391](defects.md) is the first-order rigidity assessor intersecting a tangent cone
that is a union: two squares meeting at a single corner are held apart by two axes, and
non-overlap asks that *either* keep separating, so the linearized feasible set is a
union of half-spaces and not a polyhedron.
Intersecting them is a subset of every branch, so a pose reads as more rigid than it is.
$n = 5$, the only size this instrument had produced a retained claim about, has no such
pair; Göbel’s $n = 40$ has 42 of its 98 touching pairs, and there the error inverts the
answer rather than merely weakening it.
That pose has an infinitesimal motion — all sixteen squares of its tilted block turning
together, each about its own centre — which gives up one separating axis at 24 of the 42
corner contacts and keeps the other, which is all non-overlap asks.
An assessor that intersects reads those given-up rows as violations and certifies every
one of the 120 coordinates as pinned, reporting a packing rigid that is not.
Removing the defect is what found the witness.
It is still not a *motion*: the gaps curve shut at order $t^2$, so $n = 40$’s record
stays `undetermined` and the catalogue’s annotation stands.

Four agenda-015 review findings are also open.
[D-418](defects.md) records eight declared parser or recursion bounds without the named
exceeding controls BC-140 required.
[D-419](defects.md) stops exp-057 because two six-decimal coordinate rules were applied
to a fourteen-digit release-text side token without source provenance.
[D-420](defects.md) keeps BC-142 partial because its benchmark selection test proves a
bounded inclusion and refusal, not exact reachable-set equivalence.
[D-421](defects.md) records that the wave-efficiency renderer accepts Codex receipts but
not the Claude receipts retained by this bridged wave, so BC-143 keeps a typed
no-change/refusal instead of hand-computing incomparable telemetry.
[D-422](defects.md) began as the snapshot cap refusing all 155 negative controls before
one of them ran, and that half is discharged: pruning four large result files at
`a478744a` took the counted surface from 90,031,065 to 56,219,144 bytes, and the suite
then ran three times on this branch with all 155 controls firing as expected — the first
direct evidence here that the controls catch what they were written for rather than only
that their anchors resolve.
What stays open is the diagnosis that replaced it, and the entry is retitled to it: the
portable fallback still copies untracked build caches into every worker, and the cap is
held by a per-file prune that was never meant to be durable.
The cap itself is checked on the pull-request surface; the cache accounting is checked
by nothing. [D-434](defects.md) is the one an overnight run should know about: the
covering program’s separation oracle scores a placement cell by its centre, while the
exact sweep that decides the certificate scores every cell whose slab meets the
admissible domain — 1.1 to 1.2 per cent more cells away from the axes.
The search therefore optimises against a weaker constraint set than the verifier
enforces, and two $n = 12$ pushes to side $39/10$ converged below twelve and were then
refused on placements they were never shown.
The gap is one-sided, so every accepted certificate stands and
[`T-017`](packing/frontier/RESULTS.md) is untouched; what it costs is candidates.
Hosted CI is now red on that same assertion: the planning branch’s pull-request surface
failed it at 67,173,741 bytes on 2026-09-04 and main’s post-merge run at `9d5eae0f`
fails the same step, so the repair scheduled as BC-168 is what turns the hosted gate
green as well. [D-423](defects.md) records that the lemma closing the Green17 cover
certificate’s top strips is printed non-strict in Stromquist 2003 and Bentz 2010 and
strict in Friedman’s DS7, and that the repository holds all three.
The readings agree everywhere except on the boundary the certificate uses, so the
boundary case is an unrecorded source obligation rather than a settled step.

The W9 remediation lane leaves three open entries of its own, and the reason they are
open is the more useful part.
[D-044](defects.md) and [D-046](defects.md) were marked fixed at 08:25Z on 2026-09-03;
the independent review that was meant to gate that disposition began at 08:46Z and
returned BOUNDED-CAVEAT for both, so both are now `contained`. Both repairs are real and
were reproduced against the code rather than against the record: the producer-side
attack D-044 names is closed, and all twelve of D-046’s clauses are closed, including
the seven guards that turn the suite red only when reverted in a copy.
What holds them back is that both records summarise findings from the PR #14 review, the
repairs were written against the summaries, and four clauses of the source findings
never reached the summaries — the float screen’s exact-zero overlap, pre-run engine
dirtiness, per-cell timebox semantics, and reporting runnable-but-unrun work.
All four are conservative; none flatters a result; none is repaired.
Three undisclosed residuals sit on the same archive boundary and close together with one
receipt written by `execute` and compared by `record`. [D-426](defects.md) is the
finding that review turned up on D-046’s own edge: a control-cell breach is a declared
stop condition that the session does not honour, because `run` resets its failure count
on the breached round and continues on the same suspect instrument.
Nothing has been recorded through any of this — no live round has run, nothing has been
recorded through the unattended runner, and the numerical runner stays **NO-GO**. An
earlier form of that sentence gave the reason as the search engine not being built here;
a release binary was built at `packing/sqsearch/target/release/sqsearch` at 10:30Z on
2026-09-03, nothing has been executed against it, and the conclusion rests on the
absence of a recorded round rather than on the absence of a binary.

[D-427](defects.md) came out of the same day’s work on the control harness and is the
weakest in degree of the three, and the broadest in reach.
`run_one` scores a control on its mutated run alone — non-zero exit plus the expected
string — and never requires the unmutated checker to have been green, so a control can
report a pass over a checker that was already failing for an unrelated reason.
It was demonstrated rather than argued: delete one archived fixture from a worker clone,
and `check_canonical` turns red before any mutation while all four of its controls still
score a pass with empty detail.
`D-413` is the same mechanism having already happened once; its fix pinned a green
baseline for one of the forty distinct control commands, and the general form stayed
open.

[D-428](defects.md) is a record claiming a check that is not there.
The $n = 17$ successor’s `validate_result` rebuilds all 181 hash-chain links from the
two certificate summaries and compares them with the emitted spine, but never compares
that rebuild with the carried boundary it is supposed to terminate on, so a carried row
altered identically in both summaries — with the spine and last row hash recomputed
around it — is accepted.
The round record asserted the stronger claim, that an altered manifest cannot survive;
that holds for the executed admission boundary, which ties the retained prefix to
`exp-056` on disk before assembly, and not for the validator alone.
The published result satisfies the tie and the record has been corrected; the code has
not.

[D-429](defects.md) is a guard that would have fought the formatter forever, recorded
before it ever fired.
Generated blocks inside formatted documents are compared by what a line *says* rather
than by its bytes, so flowmark may own the typography inside them; the fold that makes
that comparison work maps `…` back to `...` but not the space flowmark inserts before
it. No generated cell has carried an ellipsis until the results headline, whose $n = 17$
row does, so the failure has never happened — a render and the formatter would have
rewritten each other on every commit, which is the churn `.flowmarkignore` exists to
stop, reappearing inside a block the formatter is allowed to touch.
The headline works around it locally and the shared fix is deliberately unapplied: a
one-line change to a comparison guard backing several views, made unreviewed at the end
of an unattended session, is the shape of `D-425`.

Two entries were added while planning Agenda 017, both found by re-running what the
record already said.
[D-430](defects.md) is the frontier prose saying sixty-three open cases rest on
Nagamochi’s closed form a day after the 4.5058 adoption made it sixty; the README and
sixty-seven case bodies were corrected, and `check_nagamochi_bounds` refuses any prose
count that disagrees with the case records — which is why the same sixty-seven bodies
now read fifty-eight, `T-020` having taken two more cases off the closed form.
[D-449](defects.md) was the exact sweep reporting, beside the least covered mass, a
witness centre at the midpoint of the attaining event cell, which on most directions
lies outside the admissible domain; the value was right and the point was not a witness.
The witness is now a point of the cell’s intersection with the domain on both routes,
held there on every direction of every retained certificate.
[D-431](defects.md) is open: `T-009`’s significance rationale compares its $n = 29$
interval certificate against a rational certificate on Schadt’s packing rather than
Kingbird’s, and the shipped rational promotion run on the Kingbird witness lands about
$5.4 \times 10^{-20}$ below the interval bound, the opposite of what the rationale says.
Agenda 017’s `BC-165` registers that certificate, rewrites the comparison on one
packing, and takes `T-009` to `C4` through the results checker.
[D-432](defects.md) was found by the same branch’s own pre-push tier: when the change
set touches a file that configures the suite, the tier falls back to the whole suite
under a 900-second cap the full-suite steps no longer use, dies at 84%, and names no
failing test; the step now takes the fast suite’s own budget when its selector expands
to the whole suite, the first commit of the branch that ports PR #80’s findings.

[D-393](defects.md) is the same run being wrong about its own gate.
`D-381` established `--edit` as the pre-push floor, and that floor does not run tests:
the test step is marked `broad`, and dropping `broad` steps is exactly what `--edit`
does. So four pushes went out on a red branch — a stale pin, an undeclared marker, and
[D-392](defects.md), a size cutoff meant for generated blobs that went blind when
`defects.yaml` grew past half a megabyte.
The wake events naming the failed check were delivered six times and read once, after
the fact. The tiers are right; using one of them as though it were the other was not.

[D-398](defects.md) is the record being behind its own toolchain rather than wrong about
it.
$n = 40$, $n = 65$ and $n = 89$ each declared a blocker of kind `mathematics` reading
“No formal certificate currently supports the tighter reported upper bound”, and each
kept its verified ceiling at the integer grid — $7$, $9$, $10$. All three certificates
existed and ran in the gate the whole time: 780 pairs decided by exact sign over
$Q(\sqrt{2})$ at $n = 40$, 2080 at $n = 65$, 3916 at $n = 89$. A feasible packing at
side $s$, decided exactly, is a proof that $s(n) \le s$, so the mathematics the blocker
called missing was done and what was missing was an evidence record naming it.

The promotion is made: all three now cite Göbel’s construction, and the count of cases
whose verified ceiling exceeds their best known falls from 33 to 30. The direction was
conservative — the register understated what it could certify — but the reason nothing
caught it is worth more than the instance.
Every check on a frontier record read that record against its own fields, so none could
see a certificate it had never been told about.
A sweep now runs the other way: each exact verifier declares the sizes it decides, and
each of those must reach an evidence record citing that package — with an undeclared
verifier a refusal rather than a skip, so a new one cannot opt out by staying silent.

The record can also be wrong about itself, and [D-358](defects.md) is this run being so:
an unattended run declared blocks of 150, 180, 180 and 40 minutes and took 31, 42, 29
and 23, because it estimated elapsed time between tool calls instead of reading a clock.
The bookkeeping was the smaller half.
The misreading also supplied a *reason* for stopping early -- that later blocks had
overrun into the slack -- when nothing had overrun and most of the budget was unspent,
which is a constraint the run claimed to meet and in fact a mistake it made.

It said “None automatic” under `regression`, and a day later it happened again
([D-386](defects.md)): a session declared two phases starting an hour and a half after
the clock read. A practice change without a check is not a fix, which is the same lesson
`D-010` and `D-017` record one level down.
The gate now refuses a session that declares a start time later than the moment of
checking, and prints elapsed against budget derived from the record’s own successive
timestamps — the line that would have made this visible while it was happening.

The harness that proves those checks fire has a blind spot of its own.
[D-356](defects.md) records that `run_negative_controls` prunes the literature archive
and the atlas renderings from its snapshot to stay under a portable size cap, so any
check reading one of them fails there on a missing file rather than on the mutation.
Three controls written for the $n = 29$ chain were withdrawn for that reason, and the
guards they would have exercised are asserted directly in their test instead.
[D-357](defects.md) is the companion, and it is a correction: a synopsis control that
failed four times running, including against a clean tree, later fired correctly with
nothing changed, so the standing-failure reading recorded first was wrong and the entry
now says plainly that the trigger is not identified.

A check can also pass for a reason other than the one it states, and this log now has
two of those a day apart.
[D-359](defects.md) recorded that the generated atlas SVG’s coordinate precision was
inherited rather than pinned: `format_svg_number` rendered a scalar at whatever
precision it was last refined to, so `known-best-1-100.svg` carried 27 fractional digits
in a fresh process and 50 once anything had refined the shared field.
The test asserting that the stored PNG was rendered from the current SVG therefore
passed on test ordering, and a genuinely stale PNG would have been indistinguishable
from the passing case.
It is now fixed, and the feared regeneration did not happen: the ambient state came from
`NumberField.decimal` setting the *thread-global* decimal precision and never restoring
it, and the emission is pinned at 28 — the precision every retained figure was already
drawn at — so no stored artifact changed a byte.

Fixing it surfaced the second.
[D-362](defects.md) is open: `validate_translation_only_trajectory` compares two
independently rounded projections of exact algebraic numbers for *exact* equality, and
they agree to about thirty-one digits rather than exactly.
It has never fired wrongly only because nothing had raised the ambient precision before
it ran, which is the same accident D-359 was.
It is left open deliberately: it is what stands between this repository and a principled
emission precision of 32, and that is a decision about what the projection layer
promises rather than a rounding to choose in passing.

A control that does not reach its known answer is the third of these, and it took the
first full strict run in a while to see it.
[D-365](defects.md) records that `check_golden_basins --deep` fails three oracles at
$n = 10$: the quench reaches $3.735634792931$ and refuses to certify convergence, and
anneal-plus-quench lands $2.85 \times 10^{-2}$ above the proved
$s(10) = (6 + \sqrt{2})/2$. Nothing downstream reads the failing value, so no result
rests on it; what is lost is the control itself, at the one size in the ladder where the
answer is proved and the packing is not trivially a grid.
It is proven pre-existing rather than assumed — the identical failures reproduce at the
base commit of the session that found them, in a separate worktree — and it runs only in
the strict tier, which is why a continuation running the fast gate at every checkpoint
never met it.

The gate’s cost is itself a logged defect, and this session added a second one.
[D-366](defects.md) records that the negative-control step now outgrows the 900-second
per-step timeout: nothing is wrong with the controls — run without the cap the suite
completes in `1268s` and all **137** fire — but a step that always times out stops
distinguishing a control that no longer fires from a machine that was busy.
[D-355](defects.md) records that verification runs the whole gate after every change, so
cycle time is set by the slowest full-tier step rather than by what the change can
reach: a two-file edit measured at `979.79s` against the `12.06s` its two affected steps
need, an 82x overrun.
The resolution is not to check less.
The efficiency principle asks for iteration as fast as possible and the standing
asymmetry lets efficiency simplify process but never weaken assurance, so what is owed
is a change-scoped selector that is conservative by construction and can be caught
under-selecting — `think-9qtn`, under BC-084, which carries BC-051’s scope unchanged.
Good coverage and short cycles are a design tension, and resolving it is the design’s
job rather than the operator’s discretion.

A control can also be wrong by being unable to fail.
[D-378](defects.md) records that the declared surviving identity relation,
`contact + closure`, has exactly one distinguishing verdict — `agrees` on the $n = 3$
quotient control — and that this verdict cannot test it.
The record carries one closure set, `closure(G) = [C, G, M]`, and it covers every
stratum that control has, so any faithful implementation returns one there whatever the
certificates say; mutating all four samples to distinct certificates, then to a single
shared one, leaves the answer at one.
That is [D-373](defects.md)’s finding one level down: there the problem was that every
control’s answer is one, here it is that the closure is degenerate, so even a control
whose answer were not one would not separate the relation from a merge-everything one
unless it carried two disjoint closure classes.
None does. It is contained rather than fixed — the relation now reads both halves of its
own definition, and a synthetic two-class control exercises the half no retained control
reaches — because a real fix needs a new exact classification.

A record contract can also be wrong by being unable to say something true.
[D-377](defects.md) records that a delegation which is read-only by construction cannot
be written down while it runs: `packing-ledger check` requires an `in_progress`
delegation to declare a `write_scope`, and the schema requires that scope to be
non-empty. Investigation, review, and audit are exactly the delegations
[`OR-2`](operating-rules.md) says parallelise best, and all three write nothing.
It is contained rather than fixed — such delegations are recorded on completion instead
— because the repair is a decision about the session contract, and an explicit
`read_only` flag is better than permitting an empty list that would be ambiguous between
“writes nothing” and “nobody filled this in”.

121 fixes left no regression check behind.
[D-300](defects.md) remains open: the yielded session id, output, timeout/final poll,
and exit survived, but invalid `gdate` precision left the start and end fields empty, so
[D-202](defects.md), [D-217](defects.md), and `think-b3bm` remain open.
[D-304](defects.md) records a contradictory inequality in McClenagan’s printed Section 3
proof. H-037 repairs that local sign step independently from both the figures and the
source equations; it does not certify the remaining construction.
[D-343](defects.md) records Bui’s printed unbounded replacement instruction.
H-037 keeps the source-forced finite range and replays the resulting exact square count;
the geometric construction and its asymptotic theorem remain open.
[D-344](defects.md), [D-345](defects.md), [D-346](defects.md), and [D-347](defects.md)
record four independent gaps in El Moumni’s printed $n = 7$ proof.
The source-distinct Case 1 branch repair and Figure 4 coordinate prerequisite are exact,
but the printed length remains defective, the cross-section names `o1` where its
premises require `o4`, and the diameter display uses undefined $i$ with only a
separately tagged midpoint candidate.
No surrounding incidence is verified, so the complete source-faithful replay stays
blocked under `think-trkj`.

The entries from D-030 onward sharpen the point rather than softening it.
D-283 remains open in the current robustness inventory.
D-030 and D-031 were caught by proved control cells while structural store checks stayed
green; D-032 and D-033 came from rehearsing recovery paths that had shipped unrun; D-034
found the endpoint-isolation assumption; D-035 found destructive negative-control
residue; D-036 found a timeout reported as convergence; and D-037 separated real census
counts from a checker’s synthetic re-offers.
D-038 separated scalar recognition from an oracle; D-039 separated side precision from
component resolution; D-040 made rarity conditional on a durable `P/Q/E` regime; D-041
rejected rank-free rigidity and dimension claims; and D-042 exposed $n = 12$ as an open
target masquerading as a negative control.

The systematic crosswalk then records every remaining technical finding from the PR #14
review. D-043 closes the archive-before-validation path; D-044 and D-046 repair
independent pose validity and the runner state machine and stay contained on the
residuals their independent review named; D-045 tracks criterion-specific evaluators;
D-047 closes contact-key reflection; D-048 retains unstable tolerance/equality
semantics; D-049 tracks factorial canonicalization; D-050 and D-051 separate observation
promotion from regime-safe merging; D-052 narrows quench stationarity; D-053 now
enforces the generic exact-field preconditions; D-054 separates budgets and final-best
records from trajectory claims; D-055 and D-056 correct the angle and $m^2-3$ theorems;
D-057 scopes H-020; D-058 reconciles the local handover; D-059 keeps the golden
oracle/characterization split open; D-060 restores producer-level strict checks; and
D-061 preserves evidence for unrecognised endpoints.
D-062 catches the executable $n=12$ rejection that survived the first D-042 correction;
D-063 removes a false contrapositive from the rigidity premise; and D-064 keeps a
read-only runner preflight executable inside the gate that mutation-tests it without
opening the gate to live campaign execution.
D-065 removes the last repeated numeric gate claim from the README and reconciles its
remaining qualitative claim to the defect source.

D-066 catches the active baseline script repeating the stale $n=12$ control claim.
D-067 and D-068 restore the omitted eleventh-round wall time and stop calling elapsed
time CPU time; D-069 reconciles H-002 with the four rounds that already measured its
quench; and D-070 restores exp-011’s execution revision and makes future timing and
provenance survive the execute/record boundary.
D-071 remains open because the numerical runner’s generated session report still
overwrites its predecessor; versioned agent-session artifacts now preserve the outer
delegation loop separately.
D-072 closes the two direct runner commands that bypassed the cooperative gate marker,
and D-073 wires those new session artifacts into the filename/id invariant.
D-074 corrects the first D-070 regression claim: receipt parsing alone did not exercise
the terminal artifact mapping, which is now centralized and mutation-tested.
D-075 narrows PR #16’s cross-environment mismatch to what its aggregate output actually
establishes; D-076 keeps the $n=5$ six-of-six observation from deciding among identity,
landscape, stationarity, and numerical explanations; D-077 replaces a stale serial
handoff with current parallel lanes; and D-078/D-079 complete the rank and implication
corrections in that response.
D-080 replaces a vacuous neighbor-transfer target; D-081 keeps a nonempty but
underfilled queue from counting as overnight readiness; D-082 records the second
overgeneralization of H-020; D-083 retracts an attraction claim inferred from a finite-
quench residual; D-084 removes unsupported rigidity and gap-rank facts from the $n=11$
frontier artifact; D-085 freezes living uv commands; and D-086 replaces stale overnight
and handoff state with the current launch agenda.
D-087 separates the angle-class algorithm, corpus law, and single-cell kink claims.
D-088 through D-105 are source, geometry, identity, and hypothesis-design corrections
from the first creativity pass; D-106 and D-107 are the mutation-anchor and synopsis
reconciliation failures its first gate attempts caught.
D-108 through D-119 are the second-pass corrections: the missing piercing paper, false
isostatic and self-stress arguments, fixed-budget and fixed-cell overreach, topology and
fractional-LP mistakes, unsupported novelty, stale registry state, the H-012/H-017
estimand conflation, and an impossible continuity-blind angle-sheet criterion.
D-120 through D-138 record the engineering delta and first post-merge runs:
ulp-sensitive cell selection, gate boundary and skip-contract failures, the per-step
worker cap, bounded portable snapshots, a parallel negative-control race, wall-clock
scientific budgeting, stale review status, the missing targeted edit loop, unbounded
checker children, and a nonunique mutation-control anchor, followed by a lint floor that
accepted type-checker warnings and a fixed-cell solver that does not expose whether it
settled or hit its cap ([D-132](defects.md)), then the search-only determination
vocabulary that could not represent H-024’s missing formal prerequisite, the omitted
$n=29$ source provenance that the falsifier exposed, the roll-up’s obsolete blanket
claim about exploratory record evidence, the distinction between a branch linearization
and a true Bouligand motion, and a certificate replay that did not require one-to-one
branch coverage. The next tranche, D-139 through D-171, records the missing hard-square
topology literature, a stale closed-family contact claim, exact-moduli integration
errors, Stromquist source transcription and proof-chain mistakes, stale campaign effort,
the paper’s extraneous Lemma 4 root, and the escaping Figure 14 box.
D-153 records that the three 1984 memoranda were directly hosted while the source ledger
called them unavailable; D-154 and D-155 close exact-field metadata and cross-platform
record gaps in the first uncommitted H-010 checker.
D-156 through D-158 close tiling-containment, sign-preservation, and provenance-scope
gaps in the H-041 repair checker before any H-041 evidence could land.
D-159 keeps immutable scanned PDFs out of Git’s text-whitespace path while preserving
strict whitespace checks for the associated hand-written reading aids.
D-160 records a D-145 recurrence caught in this round’s own diff: a broad scalar match
attached H-010’s regression text to D-002 before an ID-scoped correction restored both.
D-161 records the stale forty-hypothesis synopsis count exposed when H-041 became the
forty-first artifact; the current consistency check now derives that count from the
registry. D-162 records the first consequence exposed by typed fixed-cell termination: a
deep rebuild reduces the converged totals at $n=3$, $n=4$, and $n=5$, and exposes
unsettled ladder evaluations at $n=9$ and $n=10$. Their full poses remain useful
evidence, but the small-`n` convergence totals must be rebuilt before any such event can
be promoted to a terminal component.
D-163 records the gate failure that first hid that evidence: the historical-regression
step continued after its checker failed and returned the status of a later successful
probe. The step now propagates the checker failure immediately.
D-164 separates one source of the newly visible nonconvergence: a successful HiGHS solve
missed the fixed-cell post-check by about $2 \times 10^{-11}$ beyond its cutoff and was
labeled mathematically infeasible.
Typed outcomes now retain the cause, rows, residuals, retry margins, and actual
solver-call count.
A single retry tightens the complete initial offending set, leaves the
$10^{-10}$ acceptance screen unchanged, restores the proved n=3 and n=10 controls, and
is replayed against the original LP rows.
D-165 records the bounded implementation’s stop condition: initial cell-solve failures
still bypass D-132’s typed result and become dummy objectives inside the angle search.
That code path is now typed, D-168 closes the n=10 cell degeneracy, and BasinEvent/v3
routes every fixed-point evaluation through one audited path.
Exp-021 retains and replays a balanced 2,037-evaluation receipt, so D-165 is fixed; the
older exp-018 through exp-020 artifacts remain correctly blocked under their historical
v2 contract. D-166 removes the resulting false certificate from BasinEvent/v1. Version 2
retains the full stopping event and independent validity screen but marks every current
event promotion-blocked by D-165, and replay refuses a forged admissible flag.
D-167 adds the missing per-event wall time, so subsequent seed blocks and larger $n$
values can be selected from measured throughput rather than command-level guesses.
D-168 separates an equal-objective finite cell closure from a genuinely unresolved
cycle. The n=10 control closes after enumerating at most eight adjacent cells; exp-021
then records the new typed path without rewriting the historical blocked events.
D-169 fixes a second post-check hole found while typing those failures: containment rows
were never replayed.
Every accepted cell now passes the full original LP residual vector.
D-170 gives D-165 its own bead after the defect log was found to reference the unrelated
D-132 tracker; the older bead remains unchanged.
D-171 records why the former argmax-only repair left one n=4 event unsettled: rows 16
and 21 already violated the screen together.
The complete offending-set retry closes the exact regression, and exp-024 completes the
n=4 v3 block at 4/4 admissible without weakening the screen.
D-194 and D-195 record two pre-measurement corrections to exp-035: pair $(0,4)$ is
regenerated at each slide stratum, and pair $(3,4)$ has two owner-axis branches whose
tied support rows are conjunctive within each branch.
The frozen controls now execute and both defects are fixed.
D-196 records the integration recurrence caught before commit when a context-poor edit
briefly changed D-034 instead of D-194. D-197 records the concurrent checkout caught by
the exp-036 commit banner; the isolated checker commit was moved to the campaign branch
and the other branch ref restored before push or target execution.

D-289 through D-293 record the H-043 pilot’s remaining validity, robustness, and
provenance gaps. D-289 covers row-class normalization in the cone oracle; D-290 keeps
certificate replay open; D-291 covers the branch-0 golden’s treatment of valid future
refutations; D-292 keeps regenerated branch indices bound to the retained exp-013
universe; and D-293 keeps provenance self-tests from claiming completeness without exact
mappings.

The generated defect view owns the aggregate counts; this narrative retains the causal
history. The
[postmortem](docs/project/postmortems/postmortem-2026-08-23-soundness-class.md) on D-014
turns this into four rules—oracle coverage through unshared code, tolerances stated
relative to what they govern, a discovery treated as a defect until an independent layer
agrees, and new components inheriting the perimeter—that apply to code not yet written.

## Where This Stands

**As of 2026-09-22 the current state and execution order are the checked
[Research Program Status and Roadmap](#research-program-status-and-roadmap) above.** The
verified external bound is $s(11) > 31/8 = 3.875$; the first-party point and threshold
families below remain historical method evidence, and their ceilings leave no route to
that current bound by net refinement alone.
The owner has selected material bound improvement or proof simplification as the
governing payoff. The historical synthesis below explains how the program reached that
boundary. Its weighted-resource lineage runs through Göbel, Kearney–Shiu, Nagamochi and
Bentz; the recent pure-atomic rational direction-net architecture follows Burns, and the
LP instance and parameter line follows Massaccesi.
This project’s instances and generator moved seven registered cases in one day.
$s(11) \ge 381/100$ is [T-018](packing/frontier/RESULTS.md), improving Stromquist’s
$2 + 4/\sqrt{5}$, stated in 1984 and published in 2003; the recorded search found no
intervening improvement.
[T-022](packing/frontier/RESULTS.md) proves a small exact refinement to
$3.810025723614703\ldots$, and [T-024](packing/frontier/RESULTS.md) re-certifies the
same atoms on a finer direction net and proves $s(11) \ge 3.816609502788862\ldots$; both
use exact dilation-limit arguments.
$s(11) \ge 191/50$ is [T-025](packing/frontier/RESULTS.md), a certificate of a new kind:
threshold atoms, which charge a core holding at least $k$ of a set’s points and cost
only $\lfloor \lvert S\rvert/ k \rfloor$ of the budget, carry the side past the exact
ceiling that the point-atom method provably cannot pass.
[T-026](packing/frontier/RESULTS.md) then re-certifies those atoms on a 1440-step net
and proves $s(11) \ge 3.826447410572939\ldots$ by an exact dilation-limit argument, and
[T-033](packing/frontier/RESULTS.md) repeats that on a 2880-step net for
$s(11) \ge 3.826997548829543\ldots$. T-033 is the strongest retained first-party rung in
this family, while the current verified case bound is the stronger external strict
result $s(11) > 31/8$. “Dilation-limit” describes T-033’s proof construction, not a
weaker theorem or assurance level.
The result retains its historical S5 registration; its current significance is S3 as
method and calibration evidence, while the external certificate supplies the current
case bound. $s(12) \ge 99/25$ is [T-017](packing/frontier/RESULTS.md), proved about
twelve squares rather than inherited from eleven, and reached independently of Evan
Daniel’s stronger $15680/3951$, which was in his repository from 25 August; that is now
the case bound, replayed here on 2026-09-27 ([`n-012`](packing/frontier/n-012.md)).
$s(17) \ge 459/100$, and $n = 18$ and $n = 19$ at the same side without a monotonicity
step, is [T-019](packing/frontier/RESULTS.md) and displaces Massaccesi’s published
$4.5058$ by $0.0842$. $s(19)$, $s(20)$ and $s(21) \ge 24/5$ is
[T-020](packing/frontier/RESULTS.md), which carries $n = 19$ past `T-019` the same
evening and displaces Nagamochi’s 2005 closed form at the other two — $1 + \sqrt{13}$
and $1 + \sqrt{14}$ — by $0.194449$ and $0.058343$. Its $0.21$ at $n = 19$ is the
largest single-case movement in the register, and twenty and twenty-one had never
carried a proved bound of their own.
Between them T-019 and T-020 are the only values in print this project has replaced.
Evan Daniel has since proved $s(21) = 5$ ([`n-021`](packing/frontier/n-021.md)). All
four stand at V4: each was decided twice from frozen bytes by an exact event-cell sweep
and by an interval branch and bound with directed rounding — two routes that share the
certificate and the closed-form conditions but decide Condition 5 by different methods,
which fail differently — agreeing on the least covered mass to the digit.
Three of them stand at C4, and T-018 at C5 — the rung epistemics.md defines as
review-ready, a mapped and non-superseded review artifact, which the adversarial review
of PR 78 supplies. None of the four has been read by anyone outside the project, which
that rung does not ask for; a self-contained package for third-party checking ships at
`packing/cases/n11_fractional_certificate/thirdparty/` so that a stranger can decide the
$19/5$ rung without trusting this repository.

**That lane also has a measured edge, which is the more useful thing to carry.**
$n = 11$ at $3.82$ is closed to both pre-registered routes and the closure was checked
rather than assumed.
The covering LP was run on two independent site sets and both converged to an objective
of exactly $11.000000$ from above, where a certificate needs mass strictly below eleven;
the rejection route was then built and decided exactly, and its maximum pointwise depth
of $1925/1152$ caps the feasible total at $1152/175 = 6.58$ against the eleven a ceiling
needs. Where the two routes fail by an infinitesimal at the same value, neither closes.
That is a limit on the method’s reach at that side, recorded as measurement and not as a
claim about $\tau^{\ast}$.

**The method also has a ceiling that is structural rather than measured, and it
forecloses one of the three cases outright.** No certificate for $n$ can exist at a
container side above $\lceil \sqrt{n} \rceil \cdot B$: a wider container holds
$\lceil \sqrt{n} \rceil^2$ pairwise disjoint axis-parallel $B$-squares, direction $0$ is
always in the net, so `Condition 5` gives each of them mass at least $1$ and the total
passes $n$, which `Condition 2` forbids.
With `Condition 4` bounding $B$ below $1 / (1 + D)$, the ceiling over every shrink a net
admits is $\lceil \sqrt{n} \rceil/ (1 + D)$, and refining the net raises it only as fast
as $D$ falls — about $T / K$, so twice the directions for half the gap, and twice the
cost of every decision taken over them.
Since the grid packing gives $s(n) \le \lceil \sqrt{n} \rceil$ for free, this ceiling
always sits strictly below the trivial upper bound: no single certificate of this shape
certifies the grid value.
For $n = 12$ that bites: the ceiling is $4B = 3.9908$, the conjectured value is $4$, and
$99/25$ has $0.0308$ of runway to the ceiling and that is all there is for one
certificate. What the ceiling does not exclude is a proved family of certificates with
sides tending to $4$ and a limit argument on top of it; whether such a family exists is
a question about the covering value, which nothing here settles.
Nor does it bind a certificate of a different shape.
Evan Daniel’s third-party $s(32) = 6$ is a weighted cover of the closed container
$[0,6]^2$ itself, decided at margin zero by an exact subdivision of pose space rather
than over a direction net, and it certifies the grid value directly
([`n-032`](packing/frontier/n-032.md)). $n = 11$ and $n = 17$ are not foreclosed: their
runways are $0.1808$ and $0.3985$, and both truths sit below their grid bounds.
At $n = 19$, $20$ and $21$ the ceiling is $5B = 4.9885$, so `T-020` has $0.1885$ above
it at twenty and twenty-one; at nineteen the best known packing binds first and the
runway is $0.0856$. $s(21) = 5$ was reached by a mixed cover, a certificate of a
different shape, which puts mass on the grid lines as well as on points.

**Joining that ceiling against the register says the lane has been looking in the wrong
place.** [`CERTIFICATE-REACH.md`](packing/frontier/CERTIFICATE-REACH.md) ranks all 100
cases by the most a certificate could add.
The two this program has spent itself on are near the bottom: $n = 11$ has $+0.0590$ to
its packing-side cap ($+0.0671$ to Trump’s packing itself, which the cap says no
certificate on this net reaches) and $n = 17$ has $+0.0810$. The largest are all just
above a perfect square, where the lower bound is Nagamochi’s closed form and the gap to
the best known packing runs near half a unit — eleven cases above $+0.49$, headed by
$n = 51$ at $+0.5364$, then $68$, $84$, $39$, $86$, $66$, $38$, $83$, $37$, $53$ and
$26$. Two cautions travel with that ranking.
The prize is what the *ceiling* allows; the real limit is the covering value at that
side. 46 values have been reported for the restricted program, at sides $2.99$, $3.81$,
$3.82$, $3.83$, $3.84$, $3.85$, $3.875$, $3.95$, $3.96$, $3.965$, $3.969$, $3.97$,
$3.98$, $3.985$, $3.99$, $4.58$, $4.59$, $4.6$, $4.61$, $4.67$, $4.675$, $4.6775$,
$4.679$, $4.68$, $4.69$, $4.7$, $4.80$, $4.81$, $4.82$, $4.825$, $4.85$, $4.855$,
$4.86$, $4.865$, $4.875$, $4.88$, $4.895$, $4.985$, $5.13$, $5.25$, $5.48$, $5.59$,
$5.7$, $5.8$, $6.75$ and $6.84$ — the first eight reports, not measurements this
repository can reproduce, since no covering-search run log or solver checkpoint was
retained for any of them; the ten added on 2026-09-05 by Agenda 021’s `BC-200` and
`BC-197` and Agenda 022’s `BC-213` and `BC-206` carry run logs; the $2.99$ pair added on
2026-09-18 by session-139 is H-216 calibration at n=6 (covering $6.08216$ and $6.07724$
on two named site sets, both ≥ 6, not a bound); $3.81$ is the session-139 T-025-seeded
auto-plus-60 at 381/100, covering $11.000000$ unconverged on the eleven plateau, site
set refuted, side open; $3.82$ also has the session-139 T-025-seeded auto-plus-60 plus
`--seed-windows 5` at 191/50, covering $11.018646$ converged, closest session-139
point-atom construction, site set refuted; T-026-seeded auto-plus-60 at the same side
converged $11.033743$, worse than the threshold seed; $3.83$ is the session-139 n=11
probes at 383/100, covering $11.192598$ (auto grids), $11.142857$ (four-grid), and
$11.140351$ (T-025-seeded four-grid), all site sets refuted, side open; $3.84$ is the
same T-025-seeded auto-plus-60 construction at 96/25, covering $11.371819$ converged,
site set refuted; $3.85$ also has the session-139 T-025-seeded auto-plus-60 at 77/20,
covering $11.456576$ converged, site set refuted; $3.875$ is the same construction at
31/8, covering $11.561186$ converged, site set refuted, 0.002 below the packing; $3.965$
is the session-141 n=12 T-017-seeded auto plus windows 7 at 793/200, covering
$12.067502$ unconverged, still above twelve, the first first-party covering row at that
side; a session-141 T-017-seeded four-grid plus windows 7 finished at $12.066995$
unconverged, still above twelve; $3.969$ T-017-seeded auto-grid dropped to $12.118036$
unconverged, still above twelve; T-017-seeded four-grid at the same side dropped to
$12.116115$ unconverged; a session-140 leftover T-017-seeded four-grid plus windows 7
finished at $12.091168$ unconverged, still above twelve; $4.6$ is the session-139 n=17
auto-grid probe at 23/5, covering $17.331710$ unconverged, site set refuted, side open;
the T-019-seeded auto grid at the same side dropped to $17.049597$ unconverged, still
above seventeen; T-019-seeded auto plus `--seed-windows 5` dropped to $17.042346$
unconverged; a session-140 T-019-seeded four-grid plus windows 8 finished at $17.120106$
unconverged, still above seventeen; $4.61$ is the session-140 leftover n=17 T-019-seeded
auto plus windows 5 at 461/100, covering $17.195968$ unconverged, one cent above $23/5$;
$4.67$ is the session-139 n=18 auto-grid probe at 467/100, covering $18.000000$
unconverged, cannot confirm; the T-019-seeded auto grid at the same side converged
$17.875567$ with least_covered 1, freeze-then-decide retained `T-027` at
$s(18) \ge 467/100$; $4.675$ is the session-140 T-027-seeded auto plus windows 5 at
187/40, freeze-then-decide retained `T-028` at $s(18) \ge 187/40$; $4.6775$ is the
session-141 leftover T-028-seeded auto plus windows 5 at 1871/400, freeze-then-decide
retained `T-029` at $s(18) \ge 1871/400$; $4.679$ is the session-141 T-029-seeded auto
plus windows 5 at 4679/1000, freeze-then-decide retained `T-030` at
$s(18) \ge 4679/1000$; $4.68$ T-019-seeded auto-grid locked at exact mass $18.000043$
converged, cannot confirm; T-019-seeded auto plus `--seed-windows 5` at $4.68$ locked
$18.000000$ unconverged; T-027-seeded auto at the same side locked $18.000000$
unconverged; $4.69$ T-019-seeded auto-grid locked $18.000000$ unconverged; $4.7$
T-019-seeded auto-grid converged $18.165413$, cannot confirm; retained checkpoint and
frozen-certificate availability differs by row.
$4.81$ is the session-140 n=19 T-020-seeded auto plus windows 6 at 481/100, covering
$19.132115$ unconverged, closer than the same construction at $4.85$ ($19.808958$); a
session-141 T-020-seeded four-grid plus windows 7 finished at $19.111435$ unconverged,
still above nineteen.
$4.82$ is the session-140 leftover n=19 T-020-seeded auto plus windows 6 at 241/50,
covering $19.247109$ unconverged, farther than $4.81$ on the same site set; a
session-141 T-020-seeded four-grid plus windows 7 finished at $19.224565$ unconverged,
still above nineteen.
$4.855$ is the session-140 leftover n=20 T-021-seeded auto plus windows 6 at 971/200,
covering $19.910044$ unconverged, still below 20. $4.86$ is the session-141 n=20
T-021-seeded four-grid plus windows 7 at 243/50, covering $19.887914$ unconverged, still
below 20. $4.88$ is the session-156 n=21 exp-229 trio at 122/25: a T-021-seeded auto
plus windows 6 stopped at its deadline at $20.040960$ unconverged; seedless auto plus
windows 5 converged at $20.131946$, but the interval route stalled on a seam where
window rows sit exactly $B$ apart and refused the freeze, which decides nothing;
seedless auto with no windows converged at $20.145556$, and freeze-then-decide retained
`T-034` at $s(21) \ge 122/25$. $5.13$ is the session-141 n=26 seedless auto plus windows
5 at 513/100, covering $25.000000$ unconverged, still below 26, the first first-party
covering row at that size.
$5.25$ is the session-141 n=27 seedless auto plus windows 5 at 525/100, covering
$25.000000$ unconverged, still below 27, the first first-party covering row at that
size. $5.48$ is the session-141 n=29 seedless auto plus windows 5 at 548/100, covering
$26.040745$ converged with freeze mass $26.0409395$; the interval route refused the
freeze, the first first-party covering row at that size.
$5.59$ is the session-141 n=30 seedless auto plus windows 5 at 559/100, covering
$27.178193$ unconverged, still below 30, the first first-party covering row at that
size. $5.7$ is the session-141 n=31 seedless auto plus windows 5 at 57/10, covering
$28.331329$ unconverged, still below 31, the first first-party covering row at that
size. $5.8$ is the session-141 n=32 seedless auto plus windows 5 at 29/5, covering
$29.803318$ unconverged, still below 32, the first first-party covering row at that
size. $6.75$ is the session-141 n=44 seedless auto plus windows 5 at 675/100, covering
$41.236782$ unconverged, still below 44, the first first-party covering row at that
size. $6.84$ is the session-141 n=45 seedless auto plus windows 5 at 684/100, covering
$42.137360$ unconverged, still below 45, the first first-party covering row at that
size. Several sides are reported more than once from site sets built differently, which
is the point of reporting them that way: at $4.85$ the difference is between a wall and
the certificate `T-021` rests on, at $4.865$ it is two independent walls plus a
session-140 four-grid-plus-windows-7 construction that stopped at $19.930198$
unconverged without crossing, and at $3.97$ it is a converged grid optimum of
$12.364038$ above a cutting-plane row LP of $12.248227$ and a session-140 T-017-seeded
four-grid-plus-windows-7 freeze at $12.133391$, and a session-141 T-017-seeded
auto-plus-windows-7 row at $12.097146$ unconverged, with a historical reported floor of
$10.845594$. That floor cannot currently be replayed because its generating family and
state are missing; [D-478](defects.md) records the evidence gap.

The middle tier is built and works within the explicit boundaries above.
Two instruments now agree on the cell decomposition to $4.4 \times 10^{-16}$ and on the
corner’s slopes to three decimals.
Floating-point LP refinement reaches its declared solver floor on both proved instance
cells.
The current hypothesis-status aggregate is reconciled from the generated ledger in
[Current research readiness](#current-research-readiness), and the campaign has a defect
log that has already predicted a recurrence.

**For record-finding, the bottleneck has moved from polish to proposal.** Nothing in the
current toolkit reaches Trump’s standing side, and the refiner cannot rescue the tested
starts by construction; no sampled $n \ge 5$ full terminal-component relation has been
measured. The named candidates are δ-continuation, angle-class search as a *search*
rather than an assumption, neighbour-transfer seeding, and quality-diversity
retention—none built.

**The cartography premise is still untested, and now blocked on the first nontrivial
component question.** The claim that mapping terminal components is the best route to
records rests on record basins being rare in quench measure, and
[H-012](packing/campaign/hypotheses/H-012-record-basins-are-rare.md) is the measurement
that would refute it.
The independent proof, construction, exact-value, and asymptotic lanes do not depend on
that premise. The quench supplies one needed instrument, and exact $n = 3$/`n = 4`
identity controls now pass, but sampled terminal identity at $n = 5$ is not ready.
What is not settled is what a basin *is*.

[D-034](defects.md) is the open defect that says so.
The exact $n=3$ side-2 sliding family proves that one connected optimal set produces
many geometric keys.
Its open stratum retains one contact certificate, but the wall endpoint has a different
certificate after node attributes were restored; exp-014 fixes the stale closed-family
claim recorded as [D-140](defects.md).
At $n=5$, exp-033 replaces the matching-summary conjecture with a narrow exact result.
After one D4 action and relabelling, four squares coincide and the fifth slides through
an exact side-constant segment in one fixed-angle cell.
An exact dual proves optimality within that cell, while active fixed-side nullity
changes from zero at each endpoint to one in the interior.
Exp-034 proves that exact face lies in a two-parameter angle-and-slide sheet of
orientation-indexed LP optima.
Exp-035 derives both owner-axis first-order systems at the two endpoints and one
interior point and verifies one exact non-sheet direction in each.
Certified nonlinear continuation must still decide whether that direction is a true
motion in the full component; the unequal-side rows still need minimax-clearance bounds.

So `distinct_basins` currently counts family members, the discovery curve cannot
plateau, and H-011’s saturation criterion is unreachable until the definition is fixed.
The three candidate definitions are written up on `think-1s0h`; none is a code tweak,
because this is the deliverable’s own shape.
Until that is settled and the census runs, the cartography program is a well-argued bet
rather than a finding.

The
[mathematical-frontier review](docs/project/reviews/review-2026-08-23-mathematical-frontier-strategy.md)
now keeps several independent routes alive rather than making the census spine the whole
program: Trump’s nonsmooth local geometry, exact small-`n` quotient spaces, held-out
construction surgery, pure-point piercing limits, robust restricted-angle proofs,
$s(12)$, $s(61)$, exact record fields, and the asymptotic waste exponent.

**The small-`n` lane was missing its direct prior art.** [D-139](defects.md) records the
omission. Two primary hard-square configuration-space papers are now archived; the
Plakhta paper remains explicitly publisher-blocked, so no novelty language is permitted
until its scope is checked from a lawful primary copy.

**The first fast rotation is cheap and high-information.** Exp-012 exposed that H-024’s
formal prerequisite was missing, while exp-037 separately rejected the corresponding
numerical claim H-042. Exp-013 confirmed H-026 and locally isolated Trump’s pose, and
exp-014/015 solved the exact $n=3,4$ quotient controls in 1.28 wall seconds.
Exp-033 then certified the $n = 5$ equal-side pair’s exact fixed-angle face in 0.24 wall
seconds of generation plus replay.
Exp-034 through exp-036 then certify an exact angle-and-slide sheet, a non-sheet
first-order direction, and an exact second-order obstruction to that displayed direction
in 0.76 further wall-seconds.
Exp-038 adds the complete branchwise first-order inventory in 1.06 wall-seconds.
Next certify the discovered fixed-angle optimal-position polytope, test transverse and
mixed nonlinear realization, bound clearance between the unequal-side rows, and hide the
UnitSquare $n = 68,69$ children for the first parent-surgery test.
The quantitative Trump successor is an explicit isolation radius or minimal-support
stress analysis, not another rank count.
No hour-scale lane is promoted without a known-answer response, independent validity,
and a result that changes a decision.

**The normal checkpoint and blocking macOS deep golden are green; broader unattended
launch is not yet authorized.** At that checkpoint the tree passed all 31 normal-gate
steps in 97.68 wall-seconds, including seven exact small-`n` replays, 59 pytest
contracts, and all 62 mutation controls.
The gate has since grown to 59 steps, of which the pull-request tier runs 35; the
sentence is dated rather than restated because no check guards this number, so a
current-tense figure here silently goes stale — as it did twice on 2026-09-03, once when
a second step budget landed and once when the results-headline check did.
The first deep regeneration had reproduced one unsettled $n=4$ proposal and an $n=10$
$1.503 \times 10^{-10}$ pair-row residual.
[D-199](defects.md) identifies and fixes the n=10 cause: repairing first-call offenders
49 and 66 exposes previously clean row 61, which a third conservative call settles with
zero all-original-row residual.
All seven ladder rungs now converge at pool widths 10 and 1. [D-203](defects.md)
isolated the remaining n=4 seed-0 stop as a distinct HiGHS status-4 Solve error.
Its retained LP is not malformed or globally ill-conditioned: independent exact
primal/dual certificates prove the finite optimum $2.00103283426408968$, rank 9, and
zero duality gap. The failure is dual-simplex presolve/postsolve instability on a thin
near-degenerate optimal face.
Strict `highs-ipm` solves the identical LP with zero original-row residual; default
tolerances and presolve-off simplex are rejected because their residuals exceed
$10^{-10}$. The status-4-only fallback keeps the same LP, tolerances, four-call cap, and
all-row screen. The bounded seed-0 replay reaches proved side 2 with all 3,692
fixed-point evaluations settled; the independent verifier accepts every square and pair.
The direct blocking macOS deep golden then rebuilds $n=4$ at 4/4 converged and passes
all seven proved ladder rungs.
[D-272](defects.md) records the removal of the temporary expected-failure wrapper after
that recovery, with Linux and macOS green at `b582fe1`. [D-266](defects.md) records a
soundness error caught in the first fallback draft: a primary status 4 followed by IPM
status 2 was briefly promoted to mathematical infeasibility.
The corrected classifier reserves infeasible for a sole primary status-2 receipt and
keeps every mixed-method failure numerical.
[D-260](defects.md) through [D-262](defects.md) record and correct the fixture-capture
hazards found before commit: a cross-wired geometric context, a receipt that initially
defined its own acceptance, and a pytest-only completion claim while static checks were
red. The retained millisecond fixture now exact-rebuilds all LP inputs, rejects the
cross-wire mutation, and either reproduces status 4 or admits only a finite successful
solve whose original-row residuals remain at or below $10^{-10}$. [D-263](defects.md)
records a coordinator recurrence during that reconciliation: a status-only patch again
touched D-034 instead of the named new defect.
The exact named-status audit restored D-034 and closed only D-260 through D-263.
[D-225](defects.md) preserves the decision boundary: a normal no-skip gate and owned
limitations suffice for a checkpoint merge, while unattended execution requires fresh
strict/deep evidence.
It does not turn this repaired small-`n` result into a general producer-health claim.
[D-202](defects.md) separately keeps final-receipt capture open after one delegated long
command terminated without returning its output; the evidentiary rerun used a durable
parent-owned session.
[D-217](defects.md) is the same failure in a local parallel validation wrapper: its
unreceipted result was discarded and rerun directly, while `think-b3bm` still owns the
portable yielded-command and terminal-polling rehearsal.
[D-222](defects.md) records a separate audit-scope violation caught during this merge
review: an explicitly excluded strict run was terminated by exact process group, its
partial output discarded, and `think-ysz2` owns explicit command and wall ceilings for
future bounded delegations.
The repaired small-`n` path no longer blocks the campaign, but unattended numerical work
still lacks a reproducible work-based quench budget ([D-126](defects.md)), a bound
around pure-Python validation workers and the aggregate duration of multi-command steps
([D-239](defects.md)), and portable terminal-receipt discipline for delegated long
commands ([D-202](defects.md)). [D-280](defects.md) records the phase-count cap
exhausting the fast campaign early; its continuation remains open.

**One open measurement defect constrains timing forecasts.** [D-101](defects.md): the
historical exp-007/008 round-level wall times disagree with retained per-call durations.
Price the first maps from raw calls or a current receipt until those aggregates are
reconstructed.

**One contained defect constrains every floating-point LP result.** [D-021](defects.md):
the solver floor is about $10^{-11}$ in the side, so this numerical method cannot
resolve finer. The general fix is an exact LP over certified rational or algebraic
coefficients; the rational special case alone is not a universal remedy.

**The destructive negative-control path is closed.** [D-035](defects.md): `negctl` now
mutates bounded private source snapshots, so a killed control can abandon only temporary
data and cannot leave deliberate sabotage in the checkout.

**Mutation-control timeouts are bounded.** [D-129](defects.md) is fixed: each control
has a finite deadline, runs in its own process group, and is terminated and reaped after
TERM and then KILL if necessary.
This closes that specific gate-stall path; the unattended numerical runner still has the
separate launch requirements above.

**Validation subprocesses now have finite POSIX deadlines.** The shared captured-command
path and quiet Git provenance probes use a 900-second production default, configurable
by CLI or environment, and retain smaller call-site caps.
Timeout and coordinator interruption terminate and reap the registered process groups.
[D-239](defects.md) remains open because pure-Python worker code, aggregate
multi-command duration, detached daemons, and Windows process-tree cleanup are not
bounded by that policy.
A strict gate therefore still needs an independent outer watchdog for unattended use.

**One open defect makes quench evidence load-dependent.** [D-126](defects.md): the
scientific work budget is still wall-clock time, so contention changes the number of LP
solves and probes performed.
Price and compare basin experiments by retained work units; use the wall clock only as a
recorded outer deadline.

**A second contained defect makes the LP count itself unreliable on aborted runs.**
[D-349](defects.md): `_free_sweep` accumulates its own LP count and returns it, and
`quench_bracket` adds that total only on the normal return path, so a sweep that raises
on its wall budget or on an unsettled cell carries the partial count away with it.
The reported `lp_solves` therefore understates any run that stopped inside a free sweep.
The direction is conservative and the fix is deferred because it changes figures already
reported in past rounds, but a per-solve efficiency number computed from a budget-cut
run is too favourable until it lands.
The Motion Lab timeline is what made it visible: it retains one event per solve, so an
aborted sweep has more retained events than the counter describing them.

## References

Primary sources are archived locally under [`resources/`](packing/resources/README.md);
the citation keys below resolve there and in the per-case
[`frontier/`](packing/frontier/README.md) artifacts.
Each entry names what this project relies on it for.

- Stromquist, W. (2003). *Packing 10 or 11 Unit Squares in a Square.* Electronic Journal
  of Combinatorics 10(1), R8. Supplies $s(10)$, states the $s(11)$ lower-bound value,
  and proves the $0^{\circ}$/`45°` class bound.
  Exp-016 refutes its printed unrestricted Figure 14 cover; exp-017 independently
  certifies the same value with a source-distinct repair.
- Trump, W. (1979). The $n = 11$ packing, as published on the *Squares in Squares*
  record page with Ellsworth’s exact solution in the SVG source.
  The standing upper bound.
- Friedman, E. (2009). *Packing Unit Squares in Squares: A Survey and New Results.*
  Electronic Journal of Combinatorics, DS7. The survey the corpus is checked against.
- Erdős, P. and Graham, R. L. (1975). *On Packing Squares with Equal Squares.* The
  asymptotic waste line of work.
- Nagamochi, H. (2005). *Packing Unit Squares in a Rectangle.* The general closed-form
  lower bound used where the register has no stronger formal evidence.
- Montanher, T. et al.
  (2018). *Rigorous Packing of Unit Squares into a Circle.* The only rigorous
  computer-assisted optimality proof for rotatable unit squares in any container, and
  the scope limit on what `sqpack` claims.
- Doye, J. P. K., Miller, M. A. and Wales, D. J. (1999). The Double-Funnel Energy
  Landscape of the 38-Atom Lennard-Jones Cluster.
  The precedent behind the rarity premise.
- Stillinger, F. H. and Weber, T. A. (1982). Hidden Structure in Liquids.
  The decomposition T-2 supplies a cell-exact version of.
- Mouret, J.-B. and Clune, J. (2015). *Illuminating Search Spaces by Mapping Elites.*
  The precedent behind H-015.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
