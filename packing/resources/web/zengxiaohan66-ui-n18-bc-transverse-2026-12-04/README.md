# zengxiaohan66-ui’s 18-Square Transverse B/C Exclusion at ac1d077

This packet retains
[zengxiaohan33/n18-bc-transverse-exclusion](https://github.com/zengxiaohan33/n18-bc-transverse-exclusion/tree/ac1d077c530503332dbf0d5f7151b00cf8d03992)
at `ac1d077c530503332dbf0d5f7151b00cf8d03992` (committed 2026-12-04T08:13:52Z, “Publish
transverse B/C separation exclusion and replay”), which issue
[#1133](https://github.com/jlevy/squares/issues/1133) names.
It was retrieved on 6 December 2026 at 21:13 UTC.

## What the Source Claims

- `PROOF.md` and the scripts under `replay/` claim a conditional local branch exclusion at
  $n = 18$ and fixed container side $L = 4.82287 = 482287/100000$: inside $[0, L]^2$, with
  14 axis-parallel unit squares strictly covering the $4 \times 4$ mark array
  $(t_i, t_j)$ minus $(t_1, t_1)$ and $(t_1, t_2)$ where
  $t_i = 0.99999 + i(L - 2 \cdot 0.99999)/3$, and four clockwise-rotated unit squares
  $A, B, C, D$ with centers within $\pm 0.20$ of $(1.31, 1.39)$, $(2.13, 1.96)$,
  $(1.69, 2.86)$, and $(2.46, 3.51)$ and angles in $[-45^\circ, 0^\circ]$ under transverse
  $B/C$ normal separation, the 16-square `BC` placement is feasible (explicit witness in
  `replay/n18_bc_transverse_witness_BC.json`), while adding `A` (`ABC`, 17 squares),
  adding `D` (`BCD`, 17 squares), or adding both (`ABCD`, 18 squares) is infeasible.
- It is a restricted local branch exclusion, not a bound on $s(18)$, and leaves the
  longitudinal $B/C$ separating-normal family and unrestricted orientations outside its
  scope.

The record registers it as the case exclusion [T-356](../../../frontier/RESULTS.md).

## Credit and AI Assistance

The repository has no attribution file. The GitHub issue submitter is `zengxiaohan66-ui`
while the source repository owner is `zengxiaohan33`. The record credits
`zengxiaohan66-ui` and follows up the handle split and licence under `think-mf48`.
The issue discloses OpenAI Codex assistance.

## Licence

The source states none: there is no licence file, and the README names none.
The author submitted the source to this repository in #1133, so the 37 tracked proof and
replay files are retained under the presumption of permission for a source its author
submits (the owner, 24 October 2026, `think-cnn7`;
[result-import.md, stage 2](../../../campaign/result-import.md#stage-2-retain)).
The licence and repository-owner handle split are followed up on `think-mf48`, which does
not hold the import.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. The scope covers 38 files and 280,288 bytes: 37 files (214,306 bytes)
are retained under [source/](source/), and `n18-bc-transverse-replay.zip` (65,982 bytes,
an archive duplicate of `replay/`) is pinned by SHA-256 digest only under `OR-18`.
[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) is the
manifest and [acquisition/sources.json](acquisition/sources.json) the record.
No program of the source ran in writing the packet.

## Review and Replay

The blind stage 4 review of 6 December 2026,
[review-2026-12-06-zeng-1133-n18-bc.md](../../../../docs/project/reviews/review-2026-12-06-zeng-1133-n18-bc.md),
re-derived every geometric bound and rounding rule from first principles and returned
verdict **PROVED** with no soundness gap. It verified the 16-square `BC` witness in exact
rational arithmetic (rejecting 5/5 mutated controls) and independently proved `BCD`,
`ABCD` (full and four bisected splits), and `ABC` (exhaustive 19-leaf adaptive partition)
infeasible with a clean-room continuous-coordinate SciPy HiGHS MILP relaxed outward by
$+10^{-5}$, while three relaxed negative controls returned feasible and 240 continuous
multi-start optimization runs found zero counterexamples. Those clean-room programs and
receipts are in the
[review packet](../zeng-n18-1133-review-2026-12-06/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
