# De Winter’s Cell-and-Segment Proof of s(952) = 31, Pinned 2026-12-28

This packet retains the folder `s952_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing), Joost
de Winter’s computer-assisted proof that $s(952) = 31$, the case $k = 31$ of
$s(k^2 - 9) = k$, with the repository’s root licence.

Its Frontier key is **[de Winter s952 exact 2026-12-28]**. The author asked for
registration in [jlevy/squares#1490](https://github.com/jlevy/squares/issues/1490); bead
`think-4qxq` owns the import.
The claims below are stated as the source states them.
Nothing here has read the argument, built `verify31.c` or run any program of the source;
the review, the replay and an independent checker are priced on `think-6y7b`.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`591f56ddbdb416f62257b5b25cbd105a5f668aa9`](https://github.com/JoostdeWinter/square-packing/tree/591f56ddbdb416f62257b5b25cbd105a5f668aa9), tree `5695030d230916626ffe38141b4f1c73cbe54c74`, “Add a candidate proof that 952 unit squares need side 31”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-28T21:41:24Z (authored 21:41:15Z), by Joost de Winter, the only commit that touches `s952_proof/` |
| Head when retrieved | The same commit, by `git ls-remote` at 2026-12-29T02:05Z |
| Pin chosen here | The issue links `tree/main/s952_proof`, a branch, and names no commit |
| Retrieved | 2026-12-29T02:05Z: a bare clone and a sparse checkout of the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; the folder has none of its own. `verify31.c` is a modified copy of asa.jp’s `exact/verify_exact.c` and carries asa.jp’s MIT notice, which `rigorous/LICENSE-asa.txt` repeats |
| Pinned subtree | 18 files, 1,243,667 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 17 files, 1,179,898 bytes as published, byte-identical under [`square-packing/`](square-packing/) |
| Request | [#1490](https://github.com/jlevy/squares/issues/1490), opened by the author at 21:50:11Z on 2026-12-28 |

Every line of the folder’s `SHA256SUMS` passes.
The two files of asa.jp’s were compared with
[asa20261224/squares-k2-minus-9](https://github.com/asa20261224/squares-k2-minus-9) at
`fe374ed5898eb224bfd5237345328c46210ced64`, the revision of #1450’s comment:
`rigorous/CORE-PROOF.md` is that repository’s `PROOF.md`, byte for byte, and
`verify31.c` differs from its `exact/verify_exact.c` (384 lines, last changed in
`772582f`) in 307 lines of `diff` output, 465 lines in all.

## Credit and AI Assistance, as the Source States Them

The README says that “GPT-6.3 Astra performed the side-31 search, adapted the checker
and prepared the proof under the direction of Joost de Winter”.
It credits asa.jp with the covering approach, the side-32 table and the base C checker,
and says the search adapted parts of de Winter’s `s58_proof/search/find_weights.cpp`,
made with Claude Opus 5.6. Claude Opus 5.6 (Anthropic) repeated the full calculation on
one core and tested the program with a separately written one.
The README ends: “The work being submitted concerns k = 31. No claim of priority is made
for the general method.”
There is no Lean proof.

## What the Source Claims

**$s(952) = 31$.** Nine squares removed from the 31 × 31 grid give the upper bound.
For the lower bound, `table.txt` (header `FINITE 31 24 16777216`) holds 138,384 area
coefficients on cells of side 1/24 and 5,580 coefficients on segments of the lines
$x = j$ and $y = j$, nonnegative integers over $2^{24}$, extended by the board’s
symmetries. Its total mass is $2299914148327/2415919104$, which is
$952 - 40838681/2415919104$. Every closed unit square in $(0, 31)^2$, at every position
and angle, has mass at least 1, so 952 squares do not fit below side 31. `verify31.c`
decides that over 3,981,312 starting boxes in integer arithmetic, with 493,135,696 bound
evaluations, 154,583,528 accepted boxes, 650,626 excluded by symmetry and none
unresolved; the smallest accepted bound is 87,006 ticks of $1/(576 \cdot 2^{44})$. The
source’s runs took 499 and 495.19 seconds on nine threads (1,923.18 CPU-seconds) and
1,347 seconds on one core.

What is new against asa.jp’s method is the finer mesh and a sharper estimate of the
change of density along a moving edge: `extend/Crossing.md` proves the integrated bound
that `crossings()` in `verify31.c` uses on every tilt interval after the first, and
`extend/CHECK24.md` gives the other changes, the integer allowances (281,088 ticks under
a uniform $2^{20}$) and the last half-angle interval.
With asa.jp’s #1450 ($s(k^2 - 9) = k$ for $k \ge 32$) the README states $s(k^2 - 9) = k$
for every $k \ge 31$, and $s(n) = 31$ for $952 \le n \le 961$.

## What Is Retained

Of the 18 files in the manifest, 17 are retained byte-identical at their upstream paths:
the root `LICENSE`, the README, `SHA256SUMS`, the paper’s LaTeX source, the two notes
under `extend/`, the two logs, `replay.py` and `replay.cmd`, asa.jp’s proof and notice
under `rigorous/`, the table, the tests and `verify31.c`. One is **pinned by digest
only**: `s952_proof/SquareMath-952-Exact.pdf` (63,769 bytes), the rendering of the
retained `SquareMath-952-Exact.tex`.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-s952-exact-2026-12-28 --check`
re-derives the record and the manifest from the retained files.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
