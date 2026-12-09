# Lane r1177: Plan and Controls, Written Before the Source's Programs Were Read

Blind stage 4 review of jlevy/squares issue 1177 (Joost de Winter, 9 December 2026):
thirty-one unit squares with disjoint interiors, each free to rotate, do not fit in the
closed square of side `11956481/2000000`, so `s(31) > 5.9782405`, an extension of T-366
(`s(31) >= 2989/500`) by `481/2000000`.

Subject: `JoostdeWinter/square-packing` at
`db4638ed694dfc9376e94732127ec80571ec5166`, `attachments/n31-wall-extension.zip`,
SHA-256 `c5288abb90b299be802a13c3c109aef72aa23f0681dcb4f912a6caf2020b8769`.

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`.
- On `main` at `ea16b91ba3`: the T-366 review
  (`docs/project/reviews/review-2026-12-07-wlo2-1112-n31-lower.md`) and its packet
  README; the head of T-366's register claim; `packing/sqverify_fast/SOUNDNESS.md` lines
  16 to 215 (the theorem, declared nets, the quarter turn, direction 0).
- On the unmerged branch `claude/intake-2026-12-02-review-1112`: lane r1112's `plan.md`,
  `r1112_bnb.c`, `r1112_common.py`, `r1112_decide.py`, `r1112_axis.py` (this repository's
  own clean-room programs for T-366's certificate, which this lane adapts).
- Issue 1177's body (no comments existed), retained as `issue-1177.json`.
- From the package, as data: the file list, `README.md`, `SHA256SUMS`,
  `certificate/n31-shell-11956481-2000000.json`, the head of `sources/LICENSE-wlo2.md`
  and of the repository's `LICENSE`.

Not read: `verify.py`, anything under `core/` (the checker, its C++ sources and the two
shipped executables), the two candidate files under `sources/` beyond their digests, the
register's case page `n-031.md`, `results.yaml` beyond T-366's claim, the reviews of the
earlier de Winter lower-bound packages.

Facts already visible as data, recorded here so the freeze does not hide them:
`SHA256SUMS` names an `ISSUE.md` the archive does not contain; five files under
`core/run/runtime-cache/profile-…/` (two executables, two C++ sources, a lock file) are
in the archive and not in `SHA256SUMS`; the package carries no list of the 4,988
intervals, only their count and one digest.

## The Statement To Be Tested

Notation: `L = 2989/500`, `eta = 481/4000000`, `L' = L + 2 eta = 11956481/2000000`,
`K = [0, L]^2` the old board with T-366's density `g` on it, `K' = [-eta, L + eta]^2`
the new board, concentric with `K`. The package scales `g` by
`kappa = (31 - 10^-9)/(31 - 10^-5)`.

**What T-366 proves (to be confirmed from the record, not assumed from the issue).** On
its declared net (step `D = 1/14300`, nodes `t_r = r D`, `r = 0..5924`, core
`B = 99993/100000`), for every node `r` and every centre `c` in
`[rho(a_r), L - rho(a_r)]^2` the closed core `Q_r(c)` of side `B` at half-angle tangent
`t_r` has `g`-measure at least 1, where `a_r = max(0, t_r - D/2)` and
`rho(a) = (1 + 2a - a^2)/(2(1 + a^2))`. With N1 to N3 of SOUNDNESS.md, every closed unit
square inside `K` contains such a core, so it has `g`-measure at least 1. That is a
statement about squares inside the closed board `K`, walls included.

**The case split.** A unit square `S` inside `K'` is either inside `K` or not; nothing
else exists. If it is inside `K`, T-366 applies as stated. If not, fold it (diagonal
reflection when its angle exceeds `pi/4`; `K`, `K'` and `g` are invariant because the
embedding is concentric), then turn it by quarter turns about the common centre until a
wall it crosses is the right wall `x = L`. Its half-angle tangent `t` lies in some bin
`[a, b]` with node `t*` and core `B*` (below), its centre `c` satisfies
`L - rho(t) < c_x <= L + eta - rho(t)` and `rho(t) - eta <= c_y <= L + eta - rho(t)`,
and `S` contains the concentric core `Q(t*, B*; c)`. So it suffices that for every bin

    W(bin) = [L - rho_hi(bin), L + eta - rho(a)] x [rho(a) - eta, L + eta - rho(a)]

every centre `c` in `W(bin)` has `kappa * g(Q(t*, B*; c)) >= 1`, where `rho_hi(bin)` is
`rho(b)` when `b <= sqrt 2 - 1` and `70711/100000 > 1/sqrt 2` otherwise. This domain
deliberately includes the centres `c_x` in `[L - rho_hi, L - rho(a)]` that T-366's own
domain already covers, so that the wall-crossing squares are decided here without
leaning on T-366 at all; T-366 is then needed only for squares inside `K`.

The reduction is where an error would hide, so the review states, after reading the
source, (i) which placements the source's checker decides, (ii) which it hands to T-366,
and (iii) whether the union is every unit square inside `K'`: in particular squares
crossing two walls at a corner, squares at angles on both sides of `pi/4`, all four
walls, and squares that cross a wall of `K` by less than the checker's resolution.

**Bins.** A bin is `(a, b, t*, B*)` in exact rationals with `0 <= a <= t* <= b`,
`a <= sqrt 2 - 1`, and `B*(1 + 2z - z^2)/(1 + z^2) < 1` at
`z = max((t* - a)/(1 + a t*), (b - t*)/(1 + b t*))`, `z <= sqrt 2 - 1`; then a unit
square with half-angle tangent in `[a, b]` contains the concentric core of side `B*` at
`t*` (N3, sharp form). The default bins are T-366's own net and core. A bin whose domain
the default core cannot decide may be split into sub-bins with larger cores; the set of
bins used must cover `[0, sqrt 2 - 1]`, which `r1177_cover.py` decides in exact
rationals.

**Total weight.** `kappa * (31 - 10^-5) = 31 - 10^-9 < 31` in exact rationals; rectangle
measure gives the boundaries of the squares measure zero, so 31 squares with disjoint
interiors would need total at least 31. Exclusion of the closed board of side `L'`
gives the strict `s(31) > L'` because `s(31)` is attained.

## What Decides It

Clean-room programs, adapted from lane r1112's (the precedent the brief names), sharing
no code with the source or with `sqverify-fast`:

- `r1177_common.py`: format M in exact rationals, the `D_4` expansion, bins and their
  premises, the exact capture of a rotated square at a rational pose (polygon clipping).
- `r1177_axis.py`: bins whose node is `t* = 0`, by the vertex argument on the rectangle
  `W(bin)` (the capture is bilinear between events), every vertex evaluated in exact
  rationals.
- `r1177_bnb.c` driven by `r1177_decide.py`: bins with `t* > 0`, a branch and bound on
  boxes of centres covering `W(bin)`, binary64 with every operation rounded outward; a
  candidate below the threshold is evaluated in exact rationals, and only an exact value
  below the threshold is a refusal of the core. A refused core is then tested as a unit
  square at a rational tangent of the bin and an admissible centre: an exact unit-square
  capture below 1 inside `K'` refutes the source's statement, anything else leaves the
  bin UNDECIDED for the default core and a candidate for splitting.
- `r1177_cover.py`: whether a list of closed rational intervals covers a target interval,
  exactly, reporting every gap.

Verdicts per bin: `DECIDED`, `REFUSED_CORE` (exact core witness), `REFUTED_SQUARE`
(exact unit-square witness inside `K'`), `UNDECIDED` (depth, box budget or time).

Order of work: (1) this plan and `controls-plan.json` frozen and pushed; (2) the
programs written, tried on synthetic measures and on the T-232 candidate `main` retains,
frozen and pushed; (3) only then the source's programs are read, its `verify.py`
replayed in an empty scratch directory with the shipped executables removed, and its
4,988 intervals extracted; (4) the clean-room decision of all bins, the exact cover
check of the source's intervals, and the mapping of each source interval onto decided
bins; (5) controls; (6) findings frozen; (7) the review, the packet README, the
document-map and SYNOPSIS rows. No registry record is written.

**Evidential status words used in the review:** *decided* (this lane's programs proved
it over the whole stated set), *sampled* (proved on a stated subset), *replayed only*
(the source's program reproduced its own receipt here), *read only*.

## Budget

At most 10 CPU-hours: the clean-room decision of all bins up to 6; the source's replay
up to 1.5; controls up to 1.5; the rest 1. No single computation over 30 minutes unless
its measured rate shows it finishes inside the budget. What does not fit is reported
undecided or as a stated sample, never as a verdict on the whole.

## Controls

`controls-plan.json` lists each with its expected verdict, written before any run.
Must-refuse controls fail on an always-accepting checker, must-accept ones on an
always-refusing checker; probes have no expected verdict and are reported as facts.
