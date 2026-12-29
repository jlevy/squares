# Hakan Karakuş’s Square-Packing Repository at 67b915f

This packet retains part of
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8)
at `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` (committed 2026-12-28T22:39:27Z, “wasted
space leading order term and many more important findings”, one commit past `5debee2`).
Issues [#1491](https://github.com/jlevy/squares/issues/1491),
[#1492](https://github.com/jlevy/squares/issues/1492),
[#1493](https://github.com/jlevy/squares/issues/1493) and
[#1494](https://github.com/jlevy/squares/issues/1494), and the comment of 29 December
2026 on [#1446](https://github.com/jlevy/squares/issues/1446#issuecomment-8168902746),
all pin this commit.
Lane `lane-aq-1229` fetched it at depth one on 29 December 2026 at 02:09 UTC, when it
was the head.

## What the Source Claims

As the issues state them; nothing here has been reviewed or built.

- **#1491 (T-612).** Uniformly for $0 \le r \le 1$,
  $W(k+r) = 2\min\lbrace kr, A(1-r)^{2/5}k^{3/5}\rbrace + o(k^{3/5})$ with
  $A = 10/3^{3/5}$, and consequences: fixed-fraction limits,
  $s(k^2+1)-k \sim Ak^{-2/5}$, the limit set $[0, 2A]$ of $W(L)/L^{3/5}$, four
  orientations needed for the sharp coefficient, and
  $s(n) = \sqrt n + A\rho(n)^{2/5}n^{-1/5} + o(n^{-1/5})$.
  `SquarePacking/WastedSpace/Row.lean` and `SquarePacking/WastedSpace.lean`.
- **#1492 (T-613).** For large $n$, two orientations suffice for an optimum if and only
  if $s(n)$ is an integer, and a large noninteger optimum needs three distinct
  inclinations; sharp orders by orientation count and explicit Q-005 bounds.
  `SquarePacking/WastedSpace/NonintegerOptima/` and the orientation modules.
- **#1493 (T-614).** $s(k^2+1)-k = \Theta(k^{-2/5})$, the grid count on
  $[k, k+ck^{-2/5})$, $s(k^2+m)-k = \Theta(k^{-2/5}+m/k)$ for $1 \le m \le k$, and the
  coefficient $A$ for $m = o(k)$. `GridThreshold.lean`, `OrientationThreshold.lean`,
  `Finite/UniformGap.lean`, `Transition.lean`.
- **#1494 (T-615, T-616).**
  $s(n) \ge \min\lbrace k+1, \sqrt{n+5}, 4+\sqrt{(k-4)^2+m}\rbrace$ for every
  $n \ge 36$, and 229 lower bounds from $n = 315$ to $1014$ by tapered interpolation of
  Joost de Winter’s periodic covers.
  `papers/a-simple-lower-bound-for-square-packing.tex`,
  `SquarePacking/Finite/Simple.lean` (conditional on explicit finite inputs) and
  `verification/external/interpolation/`.
- **#1446, comment of 29 December.** `Family.cutoffs` in
  `SquarePacking/Finite/Goebel/Cutoffs.lean` now states the cutoff 586, with the finite
  comparisons as the hypothesis `CutoffChecks`;
  `verification/external/goebel/data/n688.pin` is the 688-square certificate.

The commit changes 1,488 files (+155,791/−2,709) and holds further results that no issue
reports, held for the owner on `think-mbrl`.

## Credit and AI Assistance

Each issue asks credit for Hakan Karakuş.
#1491 and #1493 name Bui’s and McClenagan’s upper bounds, McClenagan’s alternating
staircases and Evan Daniel’s above-integer results of #1245 (vendored under
`vendor/evand/`); #1492 names Daniel, Erdős and Graham, Bui, McClenagan and Sungjoon
Ryu; #1494 names Joost de Winter’s covers of #1461, his T-454 and earlier bounds, and
Hiroaki Hosono’s interval data.
The README says: “ChatGPT assisted in developing the mathematical arguments.
Codex assisted with the Lean formalization.”
Each issue says ChatGPT for the arguments and Codex for the Lean formalization, #1493
also for the issue and #1494 also for the computations and the issue.

`verification/external/goebel/data/credits688.csv` credits the 688-square certificate to
emanuelemiranda (first published) and sigmaborov (“Certified Contact Polish”), from
goodpjw2008’s Kaggle dataset “Squares in Squares Union and Register Packings”, version
275, CC BY 4.0. Who the record credits for it is the owner’s, on `think-shig` and
`think-5f97` (#1432).

## Licence

Apache-2.0 for the Lean source, scripts and build configuration (`LICENSE`); CC BY 4.0
for the papers, the README and the original Markdown (`LICENSE-CC-BY-4.0`), by Hakan
Karakuş. `verification/external/interpolation/winter/` is de Winter’s, under its own MIT
licence; its 62 witnesses, `src/check.cpp` and `LICENSE` match his manifest
`winter/SHA256SUMS`, which is byte-identical to `lower_bounds_dec26_walls/SHA256SUMS` at
JoostdeWinter/square-packing `d195a287`.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin.
Retained under [square-packing/](square-packing/): 136 files, 3,387,498 bytes, namely
the README, licences and build pins, five guides under `docs/`, the LaTeX of fourteen
papers, the 28 Lean files whose statements the issues link,
`verification/external/interpolation/` whole and four files of
`verification/external/goebel/`. The fourteen PDFs, 4,650,508 bytes, are pinned by
digest only. [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256)
is the manifest and [acquisition/sources.json](acquisition/sources.json) the record.
The rest of the tree, 2,218 Lean files in all, is pinned by the commit: the build is
priced on `think-hxer`. No program of the source ran.

## Checks Made Here

The [intake packet](../karakus-1494-1446-intake-2026-12-29/README.md) holds this lane’s
own programs and receipts: the 688-square certificate decided by both exact routes, and
#1494’s values compared with the record.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
