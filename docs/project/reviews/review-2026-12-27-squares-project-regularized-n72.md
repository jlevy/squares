# Exact 72-Square Regularization Review

**Reviewer:** AI agent (Claude), a tbd-strong sub-agent at that tier’s configured
reasoning setting.
It is the import lane lane-ac-1227 (think-vaoh) itself, not a separate
lane blind to the registration, so this is a confirming review and discloses that
overlap. It ran only the repository’s maintained tools and wrote no program of its own.

**Verdict:** accepted, no finding blocking.
The certificate proves $s(72) \le 1799912572716001991838837223701/(2 \times 10^{29})$, a
new upper bound $3.684 \times 10^{-14}$ below T-532, and it is T-532’s packing
regularized.

## The Claim

T-533 states one finite upper bound: 72 unit squares fit in a square of side
$S = 1799912572716001991838837223701/(2 \times 10^{29}) = 8.99956286358000995919\ldots$
It claims no local minimality, no rigidity and no optimality.

## From the Certificate to the Bound

The certificate,
[`n-072.cert`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert),
is Evan Daniel’s native format: a header line `72 S`, then one line `x y t` a square,
each a rational. Square $i$ has centre $(x_i, y_i)$ and orientation
$(c_i, s_i) = ((1 - t_i^2)/(1 + t_i^2),
2t_i/(1 + t_i^2))$, a rational unit vector, so its four vertices are rational.
The packing is feasible at $S$ if every vertex lies in $[0, S]^2$ and every pair of
squares has a separating axis among the four edge normals of the two squares, which for
two convex polygons is equivalent to interior-disjointness.
Every quantity is rational, so both tests are exact decisions over $\mathbb{Q}$ with no
rounding.

The two maintained routes decide exactly those tests: `sqpack.witness.exact_verify` and
`devtools.check_rational_witness_independent`, both in Python’s `Fraction`. The replay
receipt,
[`exact-certification-n072.json.xz`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/receipts/exact-certification-n072.json.xz),
has the positive accepted on both over all 2,556 unordered pairs, with the least wall
clearance $1/(2 \times 10^{20})$ and the least pair gap about $1.0 \times 10^{-20}$ on
both, and the duplicated square and the square moved outside the box refused on both.
The six sharp controls,
[`sharp-controls-n072.json`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/receipts/sharp-controls-n072.json),
take the side, the tightest pair and the near walls to exact contact and $10^{-30}$ past
it, and all eleven rows come out as expected on both routes, so neither route accepts a
packing past contact.
The run’s report also records the third exact route, `devtools.check_half_angle_area`,
accepting the view.

**Trust boundary.** Both routes and the producing run share certificate parsing,
half-angle conversion, `Fraction` arithmetic and the separating-axis method, and the
producing run used both routes itself.
So the replay is reproduced with the producer’s code, not independently re-implemented.
The half-angle area route decides overlap by exact clipped areas instead, and shares
only the parsing.

## Against T-532: Option D

Under the owner’s option D of 17 November 2026 (think-b0w5), a re-solve of a standing
packing is a new result only if its side is below the predecessor shrunk until its
squares first touch.
[`contraction-n072.json`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/measure/contraction-n072.json)
reads T-532 through its packet’s custody and contracts it by $6.281246 \times 10^{-40}$,
pair 3 and 15 binding, as the T-532 review’s finding F5 measured.
T-533 lies $368373008132315466855554773/10^{40} \approx 3.683730 \times 10^{-14}$ below
T-532, about $5.86 \times 10^{25}$ times that margin, and `within_margin` is false.
It is a new result.

The ratio is large only because T-532 is already at first contact, not because the gain
is: the gain is less than one unit of the 12-place print, and all three sides, T-532’s,
the KKT minimum’s and this one’s, print 8.999562863581.

## Monotonicity and Priority

$s(n) \le s(n + 1)$, so a ceiling at 73 at or below $S$ would already prove this bound.
The verified upper bound at 73 is the $9 \times 9$ grid’s 9, above $S$, so the bound is
new. No certificate in the record states this side: the rational appears only in the run
that made it, in the notes that queued it for registration, and in this registration.
No `first_certified_in` applies.

## Identity and Credit

[`identity-n072.json`](../../../packing/cases/register_candidates/think-vaoh-2026-12-27/measure/identity-n072.json)
pairs the 72 centres one to one with T-532’s under the identity: 5 squares move beyond
$10^{-9}$, 2 beyond $10^{-3}$, 1 beyond $10^{-1}$, by at most 0.2656. The 32 tilted
squares keep their angles within $10^{-4}$ degrees, and the square T-532 turns by under
$10^{-3}$ degrees is axis-aligned here.
It is T-532’s packing, so the `regularizations` item naming T-532 is right: the packing
keeps Ender Bailey’s credit, after Joost de Winter and jazivxt as T-532 gives it, and
the project is credited with the regularization, made with Evan Daniel’s MIT-licensed
solver and regularizer at `675a5ea`.

## Findings

- **N1 (note).** The run’s report measures identity for its same-side view, not for the
  solved view registered here; the registration measured the solved view itself with
  `devtools.measure_identity`, and its item cites that receipt.
  Nothing to fix.
- **N2 (note).** The certificate carries about $10^{-20}$ of padding, wall and pair,
  about $9.0 \times 10^{-20}$ above the KKT minimum’s side.
  A later certificate of the same minimum with less padding would be within this
  certificate’s own margin, and a restatement under option D.
- **N3 (note).** This review is not blind: it was written by the lane that registered
  the result. The import runbook asks for a separate lane at the strongest tier; the
  coordinator may run one, and it would replace or confirm this record.

The draft significance, S1, is kept: a re-solve of the house inside its 12-place print,
as T-341 is.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
