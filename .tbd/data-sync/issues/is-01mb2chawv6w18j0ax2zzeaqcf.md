---
type: is
id: is-01mb2chawv6w18j0ax2zzeaqcf
title: "Intake #1505: lim c*(k)/k^(3/8) = 64/18^(3/8) (Hakan Karakus, Hakkush-07/square-packing fb09846; the upper bound is Hosono's, #1249); with the watch read of Hakkush-07 at fb09846"
kind: task
status: in_progress
priority: 2
version: 4
delegate: coord-1225
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-30T02:30:15.195Z
updated_at: 2026-12-30T03:18:44.571Z
started_at: 2026-12-30T02:30:20.354Z
---

## Notes

2026-12-30 (coord-1225, from lane-bk-1230's proposal; the work is on draft PR 1507, head 7bd814c602, not merged):

For the coordinator to add with `tbd update think-6eev --notes ...` or by hand; this lane
edited no bead.

## What was done

Lane BK of the intake pass of 30 December 2026 (lane-bk-1230, under think-sy2r and
coord-1225) triaged jlevy/squares#1505 (Hakan Karakuş, "Exact limit of c*(k)/k^(3/8)",
opened 2026-12-29T22:58:45Z, labelled intake, no comments when read) on branch
`lane-bk-1230`, from main 6bccd857cf:

- c2a034a05e intake(think-6eev): retain #1505 at fb09846 and hold it as pending intake A-049
  and A-050
- 621494c738 intake-watch: read Hakkush-07/square-packing through fb09846 (think-6eev)
- c67c2a92fb intake(think-6eev): record that #1505's intake changes no public paper

Results in packing/campaign/result-requests.yaml, none registered:

- `sharp-lower-bound-three-eighths`: liminf D(k)/k^{3/8} >= 64/18^{3/8} and the same for
  c*(k), unconditional, with s(k^2 - floor(21 k^{3/8})) = k eventually. Pending intake
  A-049. Queued on think-6eev.
- `limit-three-eighths`: lim c*(k)/k^{3/8} = lim D(k)/k^{3/8} = 64/18^{3/8}, with
  s(k^2 - floor(22 k^{3/8})) < k eventually, under the hypothesis
  limsup c*(k)/k^{3/8} <= 64/18^{3/8}, which Lean derives from Hosono's Theorem 2.
  Pending intake A-050. Queued on think-6eev.
- `hosono-matching-upper-bound`: Hosono's Theorem 2, which the issue cites. Already held
  as A-024 (#1249). Not queued.

Packet: packing/resources/web/karakus-1505-2026-12-29/ (26 files at the pin, 2,071,350
bytes, plus receipts/lean-closure.json.gz). Q-010 notes A-049 and A-050, and its status
is unchanged. A-046's status note says #1505 supersedes its 8.21721907.

## The Lean statements, read only

Nothing from the repository was built or run.

- `cStar k` = `Nat.findGreatest (fun c => minimumSide (k^2 - c) = k) (k^2)`.
  `packingDeficiency k` = k^2 - `strictPackingNumber k`, where `strictPackingNumber k` is the
  greatest n <= k^2 with `minimumSide n < k`. `packingDeficiency_eq_cStar_add_one`
  (0 < k) gives D = c* + 1. `minimumSide n` is the infimum of sides x >= 0 admitting a
  `Packing (Fin n) x x`: closed unit squares at a real centre and angle, inside
  [0,x]^2, with pairwise disjoint open interiors. These are the issue's definitions and
  A-024's model.
- `WallSequence.critical_le_liminf`: `Wall.critical ≤ liminf (packingDeficiency k / k^(3/8)) atTop`,
  with no hypothesis, where `critical = 64 / 18^(3/8)`. `SharpLimit.grid_liminf` states
  the same for `gridRatio k = cStar k / k^(3/8)`. Because critical > 0, the Mathlib
  liminf junk value does not make these vacuous.
- `SharpLimit.grid_limsup_of_hosono {C} (upper : ∀ᶠ k in atTop, cStar k ≤ 64 * (√2/6)^(3/4) * k^(3/8) + C * k^(7/20))`
  gives `limsup gridRatio atTop ≤ critical`. `hosono_coefficient` proves
  64 (√2/6)^{3/4} = critical. The hypothesis is the one-sided eventual form of A-024's
  Theorem 2 as the record holds it (c*(K) <= 64 (sqrt 2/6)^{3/4} K^{3/8} + O(K^{7/20})),
  so A-024's statement implies it. The step from Hosono's paper's c*(K) to Lean's `cStar`
  is a modelling identification, not a formal one.
- `SharpLimit.grid_limit (upper : limsup gridRatio atTop ≤ critical)` gives
  `Tendsto gridRatio atTop (𝓝 critical)`, and `deficiency_limit` gives the same for D(k).
  The limsup hypothesis would be vacuous if gridRatio were unbounded, but
  `Thresholds.Endpoints.grid_bdd` is proved from the unconditional eventual bound
  gridRatio <= 18000 (`Deficiency.Asymptotics.normalized_eventually_le`, k >= 10000^8).
- `SharpLimit.below (0 ≤ a) (a < critical)` gives
  `∀ᶠ k, minimumSide (k^2 - ⌊a k^(3/8)⌋₊) = k`, unconditionally.
  `SharpLimit.above (upper) (critical < a)` gives `< k`. Signatures.lean instantiates
  these at a = 21 and a = 22 (lines 5928 and 5956), and `critical_between` proves
  21 < critical < 22.
- "For all sufficiently large k" is `∀ᶠ k in atTop` with no threshold named. The source
  confirms the threshold is ineffective: the lower bound is proved by contradiction, and
  docs/grid-deficiency.md asks for effective starting sides as an open question.
- Not in the issue: `threshold_limsup` (limsup K(d)/d^{8/3} <= 9/32768, unconditional) and,
  under `upper`, `threshold_limit`, `threshold_asymptotic` (K(d) ~ (9/32768) d^{8/3}),
  `step_limit` and `gap_mean` (-> 3/4096), for the fixed-deletion thresholds
  K(d) = sInf {k >= 1 : ∀ n >= k, d <= cStar n}.
- Axioms.lean expects [propext, Classical.choice, Quot.sound] for all 149 `SharpLimit`
  and `WallSequence` theorems it prints. This was not run.
- `devtools.lean_closure` on Git objects (receipts/lean-closure.json.gz) found the
  closure of `SquarePacking.Deficiency.SharpLimit`: 1,168 project modules (1,164 under
  SquarePacking/ and four vendored AboveInt modules), 128,118 lines, Mathlib the only
  external root, nothing missing, and no kernel-escape token. None of
  Coefficients.Paths, Charging, Middle or Blocks is in it, as Imports.lean asserts. The
  full SquarePacking root has 2,559 modules and 289,291 lines, also with no escape token.
- The producer's CI run 52629701341 could not be read: the REST API answered HTTP 403
  for a repository this session is not bound to, and so did the web page through the
  proxy.

## Validation

- Claim: the Lean 4.36.0 theorems #1505 links (WallSequence.critical_le_liminf,
  SharpLimit/Bounds.grid_liminf, grid_limsup_of_hosono, SharpLimit.grid_limit,
  deficiency_limit, below and above) check, depend only on propext, Classical.choice and
  Quot.sound (verification/Axioms.lean), and state what A-049 and A-050 say
  (verification/Signatures.lean lines 5899 to 5957).
- Run: in a clean container, `lake exe cache get` (Mathlib
  fc4f59e577feb1a4956671bc04ac18aaaf8cd842 by lake-manifest.json), then
  `lake build SquarePacking.Deficiency.SharpLimit`; for the full check, `lake build`,
  `lake env lean verification/Axioms.lean`, `lake env lean verification/Signatures.lean`,
  `lean --run verification/Imports.lean` and `lake env bash verification/replay.sh --jobs 2`.
  Retain the build receipt, the axioms receipt and the replay log in the packet or a
  review packet.
- Cost, an estimate: nothing was run. The #1117 review built 94 modules of this library
  in 6 min 47 s of build CPU, about 4.3 s a module (think-hxer). At that rate the
  SharpLimit target's 1,168 modules take about 85 CPU-minutes. The new modules are
  measure-theoretic analysis and may be slower, so the estimate is 1 to 2 CPU-hours,
  plus the Mathlib cache fetch. The full library (2,559 modules) is about 3 CPU-hours to
  build, and replay.sh re-checks each module in a fresh process, about as much again: 4
  to 6 CPU-hours for full verification, with about 6 GB of disk.
- Budget status: held. Even the SharpLimit target alone is above this pass's 30
  CPU-minute cap. Everything is within the owner's 40 CPU-hour item cap. The rule that a
  source's Lean project is never built as delivered in an intake pass also applies.
- Shared build: fb09846 changes only seven existing Lean files (two under
  WastedSpace/SharpWaste/, two under CubePacking/, three under Deficiency/Thresholds),
  and Axioms.lean and Signatures.lean only gain lines. One build at fb09846 would
  therefore also cover #1491 to #1494's statements, if think-hxer were re-pinned (owner
  question 3).
- Done when: the receipts are retained and A-049 and A-050 cite them; the stage 4 review
  is separate.

## Questions for the owner

1. **Registration.** Should A-049 and A-050 get results.yaml entries? This is the same
   open decision recorded for #1491 to #1493 on think-5u5y and think-mbrl, and it needs
   think-kqi1's universal-scope design. Until then they stay pending intake, as A-046 and
   A-047 do.
2. **Review and build beads.** Should a stage 4 review bead be opened at the strongest
   tier, and a build-and-replay bead? The review would cover the manuscript, the
   ordered-cover and wall-cost argument, and the statement audit, including whether
   `upper` follows from A-024 as reviewed. The build would use the Validation block
   above. The lane opened neither, because the brief did not allow bead edits.
3. **One build or two.** Should think-hxer (67b915f) be re-pinned to fb09846, so that one
   build covers #1491 to #1494 and #1505?
4. **The unmentioned K(d) statements.** Should limsup K(d)/d^{8/3} <= 9/32768
   (unconditional) and K(d) ~ (9/32768) d^{8/3} (under `upper`) join think-mbrl's
   fixed-deletion thresholds or be held on think-6eev? The fixed-deletion-thresholds
   paper was also revised in this commit (187 lines changed).
5. **A-046 (think-c2ve).** #1505 supersedes its liminf D(k)/k^{3/8} >= 8.21721907. Its
   signed-block bound D(k) <= (64/18^{3/8}) k^{3/8} + O(k^{1/3}), with partial Lean only,
   would give `upper` without Hosono if it held. It is unreviewed and not used by #1505.
   Should A-046 be split or retired once A-049 is reviewed?
6. **Credit on A-050.** The issue asks credit for Karakuş for the lower bound and for
   Hosono for the upper bound. The A-050 row lists Karakuş as its author and names
   Hosono's Theorem 2 (A-024) as its hypothesis. Should a registered limit credit both?
7. **#1494's premise moved.** fb09846 folds "Five units above the area bound" into "A
   growing area correction for square packing", and the revised simple-lower-bound paper
   behind T-584 now cites Theorem 1 of the latter. This bears on think-mbrl's held
   imports.
8. **The acknowledgement.** The draft at
   /tmp/claude-0/s/284238112650/scratchpad/pass-1230/bk-ack-1505.md asks the author two
   questions for information only: an explicit starting k, and the scope of CI run
   52629701341. Should they be kept?
