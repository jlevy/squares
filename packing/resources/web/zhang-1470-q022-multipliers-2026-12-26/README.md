# YiMing Zhang’s Partial Result on Q-022, Tilings at Small Multipliers (Issue #1470)

YiMing Zhang’s four claims about the strict tiling inequality $s(q^2n) < q\,s(n)$ at
small multipliers, reported in
[jlevy/squares#1470](https://github.com/jlevy/squares/issues/1470) (opened
2026-12-27T04:52:50Z; import bead `think-sb7j`; bibliography key
`[Zhang issue 1470 2026-12-27]`), and the four inputs the issue cites from
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/5debee2a3b81029fbfd02e76bcaa2fa7701f902f)
at commit `5debee2a3b81029fbfd02e76bcaa2fa7701f902f` (26 December 2026), the commit every
one of its links to that repository names.
The packet is named for that commit’s date.

The issue says “The certificate is the argument in this issue. There is no separate
numerical search or machine certificate.” The argument is the issue body, so the issue
as fetched is the source: [acquisition/issue-1470.json](acquisition/issue-1470.json),
the REST response of `GET repos/jlevy/squares/issues/1470` at 07:30:01Z on 27 December
2026, 13,321 bytes, SHA-256
`0e98222d461f1be399b028367880ce55c3de1d48d6043e3ba78334102ce1aec5`.
Its `body`, as UTF-8 without a trailing newline, is 9,006 bytes with SHA-256
`7705beb02a428f0fc30916c487337c0c695030836c6454b5aefe0a6e5c11d1d5`; the body was never
edited (`updated_at` equals `created_at`), the issue had no comment and no label, and a
second fetch after this pass added the `intake` label at 07:39:58Z returned the same
body digest.
The custody of the cited files is in [acquisition/sources.json](acquisition/sources.json)
and their digests in
[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256).
No source program ran here, the Lean file was not built, and nothing in the argument has
been checked.

## What Is Retained

| Path | What it is | How it is held |
| --- | --- | --- |
| `acquisition/issue-1470.json` | The issue as fetched: title, body, author, dates | retained |
| `square-packing/docs/adding-squares.md` | Lines 92 to 115, “The uniform additive gap”, which the issue uses with $\eta = 1$ | retained |
| `square-packing/docs/wasted-space.md` | Lines 96 to 106, the phase bound $W(a,b) \gg \min\{p, p^{3/5}\}$ | retained |
| `square-packing/SquarePacking/WastedSpace/BelowInteger.lean` | Lines 126 to 128, `minimumWaste_below_integer_three_eighths` | retained, not built |
| `square-packing/docs/grid-deficiency.md` | Lines 143 to 153, the deficiency $c^*(k) \asymp k^{3/8}$ | retained |
| `square-packing/README.md`, `square-packing/CITATION.cff` | Authorship, the AI statement and the licence split | retained |
| `LICENSE`, `LICENSE-CC-BY-4.0` | Apache-2.0 and CC BY 4.0 | pinned to the copies in [karakus-asymptotic-lean-2026-11-29](../karakus-asymptotic-lean-2026-11-29/square-packing/) |
| The rest of the tree at `5debee2` | The Lean modules the cited lines link to, and the papers | pinned by the commit only; `think-kp2d` owns that commit’s new results |

The issue also cites Alex Gerko’s preprint, Hexagon `2611.01452v1`, for Proposition 37
(page 33) and Corollary 2 (page 2).
It is a separate source, so it is pinned here by digest and not retained:
<https://hexagonmath.org/pdf/2611.01452v1>, fetched at 07:36:43Z on 27 December 2026,
732,845 bytes, SHA-256
`598b4abe7ec4fd6a437a4623bb5a97b2a979b374b512df21837dcdc0b69effed`, 53 pages, titled
“Wasted area in a square packed with unit squares”. Its landing page
<https://hexagonmath.org/2611.01452v1> gives version 1, created 2026-11-30 and published
2026-12-01, and the licence CC BY 4.0. The record held no copy of this preprint when the
packet was written.
Proposition 37 as printed: for every sufficiently large integer $K$ and every
$0 \le \delta < 1$ there is a packing in the square of side $K - \delta$ with waste at
most $C \max\{\sqrt K, K^{3/5}\delta^{2/5}\}$, and one may take $C = 270624$ for
$K \ge 64^5$.

## Credit as the Source States It

The issue’s credit line is “YiMing Zhang (@arccat-114)”.
Its lineage paragraph reads: “I used Evan Daniel’s question, G-007 and G-008, the work of
Hakan Karakuş and Sungjoon Ryu, and the preprint contributed by Alex Gerko. I am
submitting the maximal-multiplier argument, the multiplier bounds, positive-density
intervals and block characterization as deductions from those inputs.” It says “I have
no claim of priority.” Its AI paragraph reads: “I used OpenAI Codex for the argument,
source checks and independent informal reviews. The reviews share the same model and
published inputs.”

The cited repository’s README and `CITATION.cff` name Hakan Karakuş as its author; the
README says “ChatGPT assisted in developing the mathematical arguments. Codex assisted
with the Lean formalization.” `docs/grid-deficiency.md` credits the $O(k^{3/8})$
constructions to Sungjoon Ryu.
The preprint’s landing page says “Contributed by Alex Gerko”, and its citation note
reads: “Contributor credit: Alex Gerko. Text origin: Primarily AI-generated. Some parts
of this contribution, but not all, have been checked and understood by a human”. The PDF
calls itself an anonymous manuscript.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
