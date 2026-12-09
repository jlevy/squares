# Joost de Winter’s Wall Extension of T-366, $s(31) > 11956481/2000000 = 5.9782405$ (#1177): Stage 4 Mathematical Review

**Date:** 2026-12-09 UTC. **Subject:** the lower-bound claim of issue
[#1177](https://github.com/jlevy/squares/issues/1177), by Joost de Winter, source
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `db4638ed694dfc9376e94732127ec80571ec5166`, `attachments/n31-wall-extension.zip`
(133,502 bytes, SHA-256
`c5288abb90b299be802a13c3c109aef72aa23f0681dcb4f912a6caf2020b8769`): thirty-one unit
squares with disjoint interiors, each free to rotate, do not fit in the closed square of
side $11956481/2000000$, so $s(31) > 5.9782405$, which is $481/2000000$ above T-366’s
$2989/500$.

**Reviewer:** Claude (Anthropic), an AI reviewer run as the blind Stage 4 mathematical
and computational review lane `r1177` (bead `think-t6c0`), at the tier and reasoning
setting the coordinating session launched it with, which its brief did not state.
The source says its proof search and verification were done by GPT 6.2 (the issue) or
OpenAI Codex (the package README) under Joost de Winter’s direction, a different model
family from this reviewer.
The lane froze its plan and controls, then its clean-room programs, before it opened the
package’s `verify.py` or anything under its `core/`; the digests and the order are in
[`packing/resources/web/de-winter-n31-1177-review-2026-12-09/`](../../../packing/resources/web/de-winter-n31-1177-review-2026-12-09/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound, no gap found.
The new part is decided in full by a clean-room checker; the old part rests on T-366.**

- **The reduction is exhaustive.** A unit square inside the new board is inside the old
  board or crosses one of its walls, and your checker’s centre boxes hold every square
  of the second kind, corner squares and both sides of $\pi/4$ included.
  This review recomputed the premises of all 4,988 jobs in exact rationals: the
  direction, the unit side, the octagon lying inside every square of the angle interval,
  and the centre box.
- **The wall region is decided independently.** A clean-room branch and bound, written
  before your programs were read and sharing nothing with them, proves a capture of at
  least 1 for every wall-crossing square: 12,785 angle intervals covering
  $[0, \tan(\pi/8)]$ with no gap, 6.6 million boxes, 213 CPU-seconds.
  It uses square cores and outward-rounded binary64 where your kernel uses an octagon
  and integer Brunn–Minkowski bounds.
- **Your receipt reproduces.** With the two shipped executables removed, your checker
  recompiled from `gram.cpp` and `small.py` and passed in 37 seconds; the 4,988 rows it
  builds regenerate the digest `b7f925aa…8880`. Their angle intervals cover the range
  exactly on each wall, and each of them maps onto intervals this review decided.
- **The bound is at the limit of this field.** The axis-parallel square in the corner of
  the new board captures exactly $1.0000383374$. On a grid of $10^{-9}$ it first drops
  below 1 at side $5.978240675$, which is $1.75 \times 10^{-7}$ above your claim, so the
  claim takes 99.93% of what T-366’s field can give when embedded concentrically.
- **The raise of the mass is not needed.** The unraised field passes the whole wall
  region too.

No finding is blocking or major.
Three are minor, and all three are about the package, not the proof: `python3 verify.py`
cannot pass as published because `SHA256SUMS` names an `ISSUE.md` the archive lacks
(F1); the archive ships two executables that `SHA256SUMS` does not list and that the
checker would run in place of recompiling (F2); and the 4,988 intervals are published as
a count and a digest, not as a list (F3). Four are notes.

What this review did not do is decide T-366 again.
The bound is conditional on T-366’s coverage of every unit square inside the old board,
which the register holds as machine-replayed here with `sqverify-fast`, the producer’s
verifier.

## Scope

**Read before the plan was frozen:** issue #1177 (it had no comments); from the package
as data, its file list, `README.md`, `SHA256SUMS`,
`certificate/n31-shell-11956481-2000000.json` and the heads of the two licence files;
from this repository, the [T-366 review](review-2026-12-07-wlo2-1112-n31-lower.md) and
its packet README, the head of T-366’s register claim,
[`SOUNDNESS.md`](../../../packing/sqverify_fast/SOUNDNESS.md) lines 16 to 215, and the
plan and clean-room programs of an earlier lane for T-366’s certificate on the unmerged
branch `claude/intake-2026-12-02-review-1112`, which this lane adapted.

**Written and frozen before any source program was opened:** `r1177_common.py`,
`r1177_cover.py`, `r1177_axis.py`, `r1177_bnb.c`, `r1177_decide.py`, `r1177_controls.py`
and `r1177_selftest.py`, tried on synthetic measures and on the retained T-232 candidate
only.

**Read after:** `verify.py`, `core/methods/n31_shell.py`, `weighted_wall.py`,
`family_source.py`, the module-level statements of `boundary_frontier.py`, `small.py`,
`boundary.py`, `check.py`, `bm.py` and `gram.cpp`. Eight programs were written after the
freeze and are marked so in the packet: the refinement driver, the assembly, the ladder,
the corrected axis controls, the corner probe, the two checks of the source’s list, and
a receipt compactor.

**Not read before the findings were frozen:**
[`packing/frontier/n-031.md`](../../../packing/frontier/n-031.md), the register beyond
T-366’s claim, and every earlier review of a de Winter lower-bound package.

## Custody, Licences, and Archive Footprint

| Item | Value |
| --- | --- |
| Archive | 22 members, 133,502 bytes, SHA-256 `c5288abb…8769`, added in commit `db4638ed` of 9 December 2026 |
| `SHA256SUMS` | 17 entries: 16 match, `ISSUE.md` is absent from the archive (F1) |
| Not listed in `SHA256SUMS` | `batch` and `profile` (ELF x86-64 executables), `batch.cpp`, `profile.cpp`, `compile.lock`, all under `core/run/runtime-cache/profile-d119…/` (F2) |
| `sources/n31-wlo2.json.gz` | 32,188 bytes, SHA-256 `d5b8d54a…52d7`, byte-identical to the T-366 candidate this repository retains |
| `sources/n31-hosono.json.gz` | 27,564 bytes, SHA-256 `f42b531f…77f6`, the T-232 candidate; unused by the claimed run |
| Licences | The repository’s `LICENSE` is MIT, copyright 2026 Joost de Winter; the archive carries `sources/LICENSE-wlo2.md` (MIT for data and code, CC BY 4.0 for write-ups) and `sources/HOSONO-LICENSE` |

The archive has no licence file of its own for de Winter’s code, so that code is covered
by the repository’s MIT `LICENSE` and by nothing inside the archive.
This review retains none of the source’s files.
It retains, gzipped, the 4,988-row list that the source’s checker builds and does not
publish (66 KB), which the review’s cover check and mapping read.

## The Argument, Re-Derived

Write $L = 2989/500$, $\eta = 481/4000000$ and $L' = L + 2\eta = 11956481/2000000$. The
old board is $K = [0, L]^2$ with T-366’s density $g$ on it, and the new board is
$K' = [-\eta, L + \eta]^2$, concentric with $K$. The package multiplies every mass by
$\kappa = 10333333333/10333330000$, so the total is $31 - 10^{-9}$.

**Step 1, what T-366 proves.** On its declared net (step $D = 1/14300$, nodes $t_r = rD$
for $r = 0, \dots, 5924$, core $B = 99993/100000$), for every node and every centre
$c \in [\rho(a_r), L - \rho(a_r)]^2$ the closed core $Q_r(c)$ has
$\int_{Q_r(c)} g \ge 1$, where $a_r = \max(0, t_r - D/2)$ and
$\rho(a) = (1 + 2a - a^2)/(2(1 + a^2))$ is the half-width of a unit square at half-angle
tangent $a$. By N1 to N3 of
[`SOUNDNESS.md`](../../../packing/sqverify_fast/SOUNDNESS.md) and the quarter turn,
every closed unit square $S \subset K$ contains such a core, so $\int_S g \ge 1$. The
statement covers squares touching the walls of $K$, since the board is closed.
“Contained within the old board” is therefore exactly the hypothesis under which T-366
may be reused, and multiplying $g$ by $\kappa > 1$ keeps the inequality.

**Step 2, the case split.** A unit square $S \subset K'$ either lies in $K$ or has a
point outside $K$. In the second case fold it (reflect it in the diagonal when its angle
exceeds $\pi/4$; $K$, $K'$ and $g$ are invariant because the embedding is concentric)
and turn it by quarter turns about the common centre until its centre $c$ lies in
$[L/2, \infty)^2$. It still has a point outside $K$, and since
$\rho \le 1/\sqrt 2 < L/2$ that point is beyond the right wall or the top wall.
With $t$ its half-angle tangent, one coordinate of $c$ exceeds $L - \rho(t)$, and both
are at most $L + \eta - \rho(t)$ because $S \subset K'$. A square crossing two walls at
a corner is in this set twice.
No third case exists.

**Step 3, what the source’s checker decides.** For an angle interval
$[a, b] = [\max(0, 83(2j - 1)/(400k)), 83(2j + 1)/(400k)]$ with node $t^* = 83j/(200k)$
(or a rational within a stated distance of it) and a wall (`axis` 0 or 1),
`boundary.header` (`boundary.py` lines 77 to 91) sets the crossing coordinate to
$[L - \rho_{\text{hi}}, L + \eta - \rho(a)]$ and the other to
$[L/2, L + \eta - \rho(a)]$, with $\rho_{\text{hi}} = \rho(b)$, or $707107/10^6$ when
the interval reaches past $\tan(\pi/8)$. The native kernel (`gram.cpp`) then proves that
the octagon
$O = \{\lvert u \rvert + \tau \lvert v \rvert \le 1/2,\ \lvert v \rvert + \tau \lvert u \rvert \le 1/2\}$
in the node’s frame, centred anywhere in that box, has measure at least 1. A unit square
turned by $\delta$ from the node contains $O$ when
$\cos\delta + \sin\delta \le 1 + \tau$, that is $(2z - 2z^2)/(1 + z^2) \le \tau$ with
$z = \tan(\delta/2)$, and the header’s $\tau$ meets this at both ends of every interval
(least slack $8.5 \times 10^{-10}$). The union of the two walls’ boxes over an interval
is the set of Step 2 for squares of that interval.

**Step 4, the cover of the angles.** `boundary.check_cover` requires the accepted
intervals of each wall to cover from $0$ past $\tan(\pi/8)$ with no gap, and the checker
replaces an undecided interval by three of a third the width, up to eight times.

**Step 5, counting and strictness.** Thirty-one interior-disjoint unit squares in $K'$
would each have $\kappa g$-measure at least 1, and $\kappa g$ has no atoms and gives
boundaries measure zero, so the total would be at least 31, above $31 - 10^{-9}$. The
closed board of side $L'$ therefore holds no such packing, and $s(31) > L'$ strictly
because $s(31)$ is attained.

The place an error could hide is Step 2 against Step 3: a square of $K'$ that is not in
$K$ and not in any job’s box.
This review found none, in two ways: it recomputed the boxes of all 4,988 jobs against
Step 2 in exact rationals, and it decided Step 2’s set itself, on its own domain.

## What This Review Decided With Its Own Programs

The review’s own domain is the full-length strip on the right wall: for a bin
$(a, b, t^*, B^*)$,

$$
W = [L - \rho_{\text{hi}},\ L + \eta - \rho(a)] \times [\rho(a) - \eta,\ L + \eta - \rho(a)],
$$

the centres of every folded square of the bin that crosses $x = L$. Under the quarter
turn it is the union of the source’s two walls.
A bin is admissible when $B^*(1 + 2z - z^2)/(1 + z^2) < 1$ at the largest $z$ in the
bin, so that each unit square of the bin contains the core of side $B^*$ at $t^*$. The
strip deliberately includes the centres T-366’s own domain already covers, so the
wall-crossing squares are decided without leaning on T-366.

| Check | Program | Result | Status |
| --- | --- | --- | --- |
| The field | `r1177_decide.py` | 536 rows, 4,244 rectangles after expansion, total $30999999999/1000000000 < 31$ exactly, every row inside $K$, no atoms | decided |
| Wall strips, T-366’s net and core | `r1177_decide.py`, `r1177_bnb.c`, `r1177_axis.py` | 5,467 of 5,925 bins decided; 457 refused for the core $99993/100000$ (bins 0 to 71, 178 to 345, 800 to 1016) with no unit square below 1 at the refusing poses; bin 5924 lies above $\tan(\pi/8)$ and holds no folded square | decided |
| The 457 refused bins, cut finer | `r1177_refine.py` | 7,318 pieces with cores $1 - (\text{width})$, all decided; one piece next to the axis needed two further cuts | decided |
| Cover of the angles | `r1177_assemble.py`, `r1177_cover.py` | 12,785 decided intervals cover $[0, 41422/100000] \supset [0, \sqrt 2 - 1]$ with no gap; least accepted bound $1.00000000017$; 6,612,068 boxes; 213 CPU-seconds | decided |
| The unraised field | same | The whole wall region is decided with $\kappa = 1$ | decided |
| Premises of the source’s jobs | `r1177_source_boxes.py` | 4,988 of 4,988: Pythagorean direction, unit side, octagon inside every square of the interval, centre box containing Step 2’s set | decided |
| Cover of the source’s intervals | `r1177_assemble.py` | Axis 0: 3,484 intervals; axis 1: 1,504; levels $k = 384$ to $2{,}519{,}424$; each axis covers the target with no gap | decided |
| Each source interval’s statement about unit squares | `r1177_assemble.py` | 4,988 of 4,988 lie inside this review’s decided intervals | decided |
| The source kernel’s numeric bounds | `r1177_source_sample.py` | 128 rows at 384 exact poses: no unit-square capture below the row’s bound; tightest at the corner, bound $1.0000066527$ against exact $1.0000383374$ | sampled |
| The source’s receipt | the source’s checker | 4,988 rows, digest `b7f925aa…8880`, `PASS`, 37 seconds | replayed only |

The bound of the branch and bound is rigorous under IEEE-754 binary64 with correctly
rounded $+, -, \times, /$ (each result moved one unit outward) and the stated bound on
the error of the float cosine and sine; every refusal is an exact rational capture.
The axis bins use the vertex argument with exact rationals wherever the float bound is
below the threshold.

## Trust Boundaries

| Component | Decided here independently | Rests on |
| --- | --- | --- |
| Unit squares inside the old board | Nothing: T-366 was not re-decided | T-366’s 5,925-direction `sqverify-fast` replay of 9 December 2026, which is a replay with the producer’s code |
| Unit squares crossing a wall of the old board | In full, clean-room, with a different inner shape and a different bounding method from the source | IEEE-754 arithmetic on this host; `gcc` 13.3 with `-ffp-contract=off` |
| The case split | By argument (Steps 1 and 2), and the source’s boxes against it for all 4,988 jobs | The reading of `gram.cpp` for what its header fields mean |
| The source’s integer kernel | Its premises in full, its bounds on a sample | The source’s own run, reproduced here |

The clean-room programs and the source share no code.
They share the field file, T-366’s net as the review’s default bins, and the theorem.

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a: zero padding, bins 0, 1, 1674, 2962, 5923 (inside T-366’s verified domain) | decided | Decided |
| K0b, K0c: uniform densities $(1 + 10^{-4})/B^2$, $1/B^2$, $(1 - 10^{-6})/B^2$, $99/100$ | decided; not decided; core refused; square refuted | As expected (`selftest.json`; the first density was $1 + 10^{-9}$ in the plan, which a search cannot close) |
| K1: larger sides, bins 0, 1674, 2962, 5923 | side 6 refused; first refusing rung reported | First rung, $\eta \times 101/100$ (side $5.978242905$), already refuted by an exact unit square ($0.99951$); side 6 refuted at all four bins |
| K1 over the whole wall region (after the freeze) | reported | $\eta$ times $101/100$, $102/100$, $105/100$, $11/10$ and $3/2$ each refuted by an exact unit square inside the larger board |
| K1 at the corner (after the freeze) | reported | First side on a grid of $10^{-9}$ where the corner square captures less than 1: $5.978240675$ ($0.99999996$) |
| K1 on the source’s checker | reported | `Unresolved` at $5.978241$ and at $5.978245$ |
| K2a: one of this review’s bins removed (first, middle, last) | gap | Gap reported each time |
| K2b: one of the source’s intervals removed (first, interior, last) or one end moved inward by $1/1007769600000$, each axis | gap | Gap reported each time |
| K3a: every mass times $99/100$ | refused at each bin, a square refuted | A unit square refuted at all four bins ($0.9900$, $0.9994$, $0.9988$, $0.9977$) |
| K3b: every mass times $1 - 3.84 \times 10^{-5}$, so that the corner square captures $1 - 10^{-7}$ | refused | The frozen program refused its own bin (see below); repeated with a corrected bin: refuted, exact $0.9999999$ |
| K3c: the row giving the corner square the most (row 33, $0.3437$) halved | refused | Same defect; repeated: refuted ($0.8282$). A sharper cut of that row by $2.2 \times 10^{-4}$ is refuted too ($0.99996$) |
| K4: 31 squares fit in side 6 | at least 6 of the 36 grid cells below 1; bin 0 refuted | 20 of 36 cells below 1, the corner cell at $0.0044$; the 36 captures sum to the total mass exactly; bin 0 refuted |
| K5: the unraised field | reported | Decided over the whole wall region |
| K6: core $99994/100000$ on T-366’s net | premise refusal | Refused before any search |

Two deviations from the frozen controls plan.
K3b and K3c first ran as a failed control: the frozen `r1177_controls.py` builds a
one-node bin as $[t^* - 10^{-12}, t^* + 10^{-12}]$, the sharp place turned out to be the
axis ($t^* = 0$), and the frozen premise check refuses a bin that starts below 0. Both
were repeated after the freeze with the bin $[0, 10^{-12}]$ by `r1177_controls_axis.py`,
and `controls.json` keeps the failed run.
The plan named bin 5924, which is vacuous on T-366’s net; 5923 was used.

## Findings

**F1 (minor, packaging): `python3 verify.py` cannot pass as published.** `verify.py`
lines 9 to 12 read every file `SHA256SUMS` names, and `SHA256SUMS` names `ISSUE.md`,
which the archive does not contain.
The run stops with `FileNotFoundError` before any check.
The command it would run, `core/methods/n31_shell.py 11956481/2000000 --depth 8 --verify
certificate/n31-shell-11956481-2000000.json`, passes when run directly.

**F2 (minor, custody): the archive ships executables that `SHA256SUMS` does not list and
that the checker would run without recompiling.** `tools_for()` (`weighted_wall.py`
lines 36 and 37) compiles `batch` and `profile` only when they are absent, and both are
in the archive beside their generated C++. An extraction that keeps mode bits therefore
runs the shipped binary, which nothing binds to `gram.cpp`, where the issue says the
replay “recompiles an exact integer kernel”.
This review removed both executables and both generated sources; the regenerated
`batch.cpp` and `profile.cpp` are byte-identical to the shipped ones, and the recompiled
kernel reproduces the digest.

**F3 (minor, receipt): the 4,988 intervals are a count and a digest, not a list.** The
issue’s “expected result with 4,988 checked angle/side intervals” is `wall_checks: 4988`
and one SHA-256 over rows that include the native search’s node, leaf, clip and depth
counters and its least bound.
A reader cannot check the cover of the angles without running the checker, and the
digest would change with any compiler or platform that altered a float proposal inside
the kernel while leaving every verdict intact.
Publishing the list of `(axis, k, j)` would let the cover be checked on its own.

**F4 (note, robustness): the checks that matter are `assert` statements.** The pin of
the base field (`n31_shell.py` line 29), the comparison with the receipt (line 54) and
both conditions of `check_cover` (`boundary.py` lines 102 and 104) vanish under
`python -O` or `PYTHONOPTIMIZE`, and `verify.py` passes the environment on.
`check.py` already has a `require` that raises.

**F5 (note, record): credit and AI disclosure differ between the issue and the README.**
The issue credits “Joost de Winter after wlo2 and Hiroaki Hosono” and names GPT 6.2; the
README credits “Joost de Winter after wlo2, Hiroaki Hosono, Tokoharu, Doğa Özden and
Levy” and names OpenAI Codex.

**F6 (note): the raise of the mass to $31 - 10^{-9}$ does nothing.** It lifts the corner
square from $1.0000380148$ to $1.0000383374$, and the unraised field is decided
everywhere.

**F7 (note, sharpness): the claim is 99.93% of what this field allows.** At the claimed
side the corner square’s margin is $3.8 \times 10^{-5}$ and falls there at about 440 per
unit of padding, because thin dense rectangles of the field sit just inside the far
edges of a unit square placed in the corner.
A larger bound from T-366’s field needs the field changed, not a deeper search.

The frozen `findings.md` in the packet cites `weighted_wall.py` lines 30 to 33 and
`n31_shell.py` lines 30 and 62; the line numbers above are the corrected ones.

## Questions for the Author

1. Would you add `ISSUE.md` to the archive or drop it from `SHA256SUMS`, and either list
   the two executables there or leave them out of the archive, so that
   `python3 verify.py` passes as published and compiles what it runs?
2. Would you publish the list of the 4,988 `(axis, k, j)` rows beside the digest?
3. Which credit line and which AI disclosure should the record carry, the issue’s or the
   README’s?

## Verdict

**Mathematically sound; no gap found.**

- **Decided independently here (clean-room, exact rationals and outward-rounded
  binary64):** the field and its total; the capture of every wall-crossing unit square
  on the raised and on the unraised field; the exact cover of the angles by this
  review’s intervals and by the source’s; the premises of all 4,988 of the source’s
  jobs; every control.
- **Reproduced with the source’s code:** its complete check, 4,988 rows and their
  digest, recompiled from the archived sources.
- **Sampled:** the source kernel’s numeric bounds, at 384 exact poses.
- **Not executed here, resting on the register:** T-366’s coverage of unit squares
  inside the old board.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing.

**Kind:** `lower-bound`, derived from T-366. [epistemics.md](../../../epistemics.md)
gives a derived claim the minimum rung of its inputs and of the derivation.

- **Verification (`V`):** the derivation is a machine certificate that replays (`V3`),
  and T-366 stands at `V3`, so the evidence supports `V3`.
- **Confirmation (`C`):** the derivation is reproduced with the producer’s code and also
  independently re-implemented for the wall region; T-366 is reproduced with the
  producer’s code (`C3`). The evidence supports `C3`, and the sentence that says so
  should name both confirmations and which half sets the rung.

**Significance:** the gain is $481/2000000 = 0.0002405$, which closes 1.1% of the
remaining gap to the upper bound 6, by a technique the register already holds: the
concentric wall-extension reduction of the T-375 family, applied here to T-366’s field
and pushed to that field’s limit.
`S2` fits a small increment by a registered technique; `S3` would match how T-366 and
T-375 were scored. The choice is the owner’s.

**Novelty:** the value is new against the register; the technique is not.

**Credit as the source states it:** Joost de Winter after wlo2 and Hiroaki Hosono
(issue), with Tokoharu, Doğa Özden and Levy added in the README.

## What I Ran

Linux x86-64, four cores, CPython 3.14.7 run with `-I`, `gcc` and `c++` 13.3. The packet
README gives the commands.

| Run | Result | CPU (s) |
| --- | --- | ---: |
| `r1177_selftest.py` (synthetic measures and T-232), twice | 31 of 31 tests pass | 86 |
| First samples on the subject and a rotated-bins trial | Showed the default core refused on 457 bins | 175 |
| `r1177_decide.py`, all 5,925 bins | 5,467 decided, 457 core refusals, 1 vacuous | 161 |
| `r1177_refine.py`, the 457 refused bins | 7,318 pieces decided | 52 |
| `r1177_controls.py` | K1, K2a, K3a, K4, K6 pass; K3b, K3c harness defect | 460 |
| `r1177_controls_axis.py`, `r1177_corner.py`, K0a | Pass | 30 |
| `r1177_ladder.py`, five larger sides | Each refuted | 836 |
| The unraised field, whole region (and two aborted starts) | Decided | 510 |
| The source’s checker: three replays and two larger sides | `PASS` three times, `Unresolved` twice | 200 |
| `r1177_source_sample.py`, `r1177_source_boxes.py`, `r1177_assemble.py` | No violation; 4,988 premises true; cover exact | 30 |

Total: about 2,540 CPU-seconds, 0.7 CPU-hours, against a budget of 10.

## After the Freeze

Written after the findings freeze, reading
[`packing/frontier/n-031.md`](../../../packing/frontier/n-031.md) and the register.

The case $n = 31$ is open, with upper bound 6 and verified lower bound
$2989/500 = 5.978$ (T-366). The other lower bounds the register holds at 31 are below
it: $149447/25000 = 5.97788$ in T-375 and $2391/400 = 5.9775$ in T-232. The claim
exceeds T-366 by $481/2000000 = 0.0002405$, T-375 by $0.0003605$ and T-232 by
$0.0007405$, and would narrow the gap to the upper bound from $0.022$ to $0.0217595$.

One open report at the same count is stronger: issue #1132, by `wlo2`, of 3 December
2026, claims $s(31) = 6$. It is unregistered and its triage is pending, with neither its
proof reviewed nor its 230 CPU-hour replay run here.
If it is confirmed, it supersedes this bound and T-366 together.

A complete `sqverify-fast` run on T-366’s field translated by $\eta$ in a board of side
$L'$ would decide the same statement by the standing route, with no reuse of T-366’s
capture theorem, at about the 9.4 CPU-hours T-366’s own replay took.
This review did not run it.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
