# zengxiaohan66-ui’s 18-Square Four-Tilted Case Exclusion at a0b24b2

This packet retains
[zengxiaohan33/n18-at-least-four-tilted](https://github.com/zengxiaohan33/n18-at-least-four-tilted/tree/a0b24b275c08f97933ad5fca8af9ec82302e640a)
at `a0b24b275c08f97933ad5fca8af9ec82302e640a` (committed 2026-12-03T07:25:30Z, “Publish
proof, diagrams, and all 574 replay results”), which issue
[#1131](https://github.com/jlevy/squares/issues/1131) names.
It was retrieved on 6 December 2026 at 21:13 UTC.

## What the Source Claims

- Any packing of 18 unit squares with pairwise disjoint interiors in a square of side
  $L \le 60286/12500 = 4.82288$ (boundary contact allowed) requires at least four tilted
  squares, excluding all configurations with 15 or more axis-parallel squares across 161
  symmetry classes and 574 OR-Tools CP-SAT integer-relaxation subproblems.
- Combined with Mats Gustafsson’s 1981 14-flat plus 4-tilted construction at side
  $(7 + \sqrt{7})/2 \approx 4.8228756555$, four tilted squares are necessary and
  sufficient at that side. It is a conditional case exclusion and moves neither bound on
  unrestricted $s(18)$.

The record registers it as the case exclusion [T-358](../../../frontier/RESULTS.md)
(`V3`/`C1`, `S2`).

## Credit and AI Assistance

The repository has no attribution file. Issue #1131 asks to credit `zengxiaohan66-ui`,
while the source repository owner is `zengxiaohan33`. The record credits
`zengxiaohan66-ui` and follows up the handle split and licence under `think-5of4`.
The issue discloses OpenAI Codex assistance.

## Licence

The source states none: there is no licence file, and the README names none.
The author submitted the source to this repository in #1131, so the 22 tracked proof,
census, and replay files are retained under the presumption of permission for a source
its author submits (the owner, 24 October 2026, `think-cnn7`;
[result-import.md, stage 2](../../../campaign/result-import.md#stage-2-retain)).
The licence and repository-owner handle split are followed up on `think-5of4`, which does
not hold the import.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. The scope covers 23 files and 522,811 bytes: 22 files (425,438
bytes) are retained under [source/](source/), and `n18-15flat-complete-replay.zip`
(97,373 bytes, an archive duplicate of the tracked replay scripts and JSONL outputs) is
pinned by SHA-256 digest only under `OR-18`.

## Review and Replay

The blind stage 4 review of 6 December 2026,
[review-2026-12-06-zeng-1131-n18-four-tilted.md](../../../../docs/project/reviews/review-2026-12-06-zeng-1131-n18-four-tilted.md),
verified the geometric reduction, the 4,900 $\to$ 241 $\to$ 161 symmetry census, and 100%
coverage of all 574 leaves with zero soundness gaps; confirmed 135 of 205 stratified
leaves `INFEASIBLE` with a clean-room SciPy HiGHS MILP (0 `FEASIBLE`, 4/4 sharp controls
`FEASIBLE`, leaving 439 leaves un-replayed pending a full solver pass); ran a 600-start
continuous search finding zero counterexamples (bracketing
$4.82288 < s_{15\text{-flat}}(18) \le 243853/50000 = 4.87706$); and confirmed from the
archived literature that no prior proof excluding $\le 3$ tilted squares appears there.
Those clean-room programs and receipts are kept in
[zeng-n18-1131-review-2026-12-06](../zeng-n18-1131-review-2026-12-06/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
