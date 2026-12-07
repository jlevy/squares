# zengxiaohan66-ui’s 18-Square Case Exclusion at 096d5e4

This packet retains
[zengxiaohan66-ui/square-packing-18-case-exclusion](https://github.com/zengxiaohan66-ui/square-packing-18-case-exclusion/tree/096d5e4aa92c365dabb3c4efbfbc0aa8972573b6)
at `096d5e4aa92c365dabb3c4efbfbc0aa8972573b6` (committed 2026-11-27T17:09:23Z, “Publish
v0.2 proof and verifier”, the repository’s one commit), which issue
[#1115](https://github.com/jlevy/squares/issues/1115) names.
It was retrieved on 2 December 2026 at 09:08 UTC, when that commit was still the head.

## What the Source Claims

- `proof.md` proves a conditional statement: if a square of side $L$ holds 18 unit
  squares with pairwise disjoint interiors, 16 of them parallel to the container and
  each of the other two of reduced tilt in $[36°, 45°]$, then $L \ge 603/125 = 4.824$.
  Reduced tilt is the least angle between an edge direction of the square and one of
  the container; the two tilts may differ and boundary contact is allowed.
  `proof.pdf` is its typeset copy, and `n18-proof-geometry.pdf` and `.png` its figure.
- `verify.py` asserts eight affine rational inequalities across $4.82 \le L < 4.824$
  and enumerates the 45 unordered pairs of gaps. `replay.txt` is the author’s run. The
  README says the geometric argument is in `proof.md`, not in the script.
- The statement is about one family of configurations. It is not a bound on $s(18)$,
  and it excludes no packing this record holds: both known 18-square packings at side
  $(7+\sqrt7)/2$ have 8 or 6 tilted squares, at $24.2952°$.

The record registers it as the case exclusion [T-345](../../../frontier/RESULTS.md).

## Credit and AI Assistance

The repository has no attribution file. The issue gives the name for credit as
`zengxiaohan66-ui`, and the record credits that handle. `proof.md` and the issue say a
language model assisted with the derivation and the checker; no model is named.
The source names the classical point method, Friedman’s survey and issue #1050 as
related work.

## Licence

The source states none: there is no licence file, and the README names none.
The author submitted the source to this repository in #1115, so all eight files, which
are the author’s own, are retained under the presumption of permission for a source its
author submits (the owner, 24 October 2026, `think-cnn7`;
[result-import.md, stage 2](../../../campaign/result-import.md#stage-2-retain)). The
exact licence is asked of the author in the reply on #1115 and followed up on
`think-4m4e`, which does not hold the import.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. The scope is the whole tree, 8 files and 921,100 bytes, all retained
under [source/](source/) and none pinned by digest only.
[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) is the
manifest and [acquisition/sources.json](acquisition/sources.json) the record. The seven
digests of the source’s own `SHA256SUMS` match its files.
No program of the source ran in writing the packet.

## Review and Replay

The blind stage 4 review of 2 December 2026,
[review-2026-12-02-zeng-1115-n18-case.md](../../../../docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md),
re-derived the proof and found no gap. It ran `verify.py` from its own clone at the pin,
as published and under mutation, and wrote its own lemma tests, reduced-problem solver
and counterexample search. Those programs and receipts are in the
[review packet](../zeng-n18-1115-review-2026-12-02/README.md), which copies none of the
source’s files.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
